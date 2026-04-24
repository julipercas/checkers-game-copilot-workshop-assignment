/**
 * Main game logic for checkers.
 * Handles user interactions and game flow.
 */

const Game = {
    // Current game state
    state: null,
    
    // Currently selected piece position [row, col] or null
    selectedPiece: null,
    
    // Whether we're in the middle of a multi-jump sequence
    inJumpSequence: false,
    
    // Valid moves for selected piece
    validMoves: [],
    
    // Whether a jump is mandatory
    mandatoryJump: false,
    
    // Prevent interactions during animations
    isAnimating: false,

    /**
     * Initialize the game.
     * Called on page load.
     */
    async init() {
        // TODO: Implement - setup event listeners and load game
        UI.createBoard();
        this.setupEventListeners();
        await this.loadGame();
    },

    /**
     * Set up event listeners for board interactions.
     */
    setupEventListeners() {
        // TODO: Implement - click handlers for board squares
        const boardEl = document.getElementById('board');
        if (boardEl) {
            boardEl.addEventListener('click', (e) => this.handleBoardClick(e));
        }

        const newGameBtn = document.getElementById('new-game-btn');
        if (newGameBtn) {
            newGameBtn.addEventListener('click', () => this.handleNewGame());
        }
    },

    /**
     * Load current game state from server.
     */
    async loadGame() {
        // TODO: Implement - fetch and render game state
        try {
            this.state = await API.fetchGameState();
            UI.renderBoard(this.state);
            UI.updateGameInfo(this.state);
            
            if (this.state.game_over) {
                UI.showGameOver(this.state.winner);
            }
        } catch (error) {
            UI.showError('Failed to load game');
            console.error(error);
        }
    },

    /**
     * Handle click on board square.
     * @param {Event} e - Click event
     */
    async handleBoardClick(e) {
        // TODO: Implement - piece selection and move logic
        if (this.isAnimating || (this.state && this.state.game_over)) {
            return;
        }

        const square = e.target.closest('.square');
        if (!square) return;

        const row = parseInt(square.dataset.row);
        const col = parseInt(square.dataset.col);

        // Check if clicking on a move indicator (valid destination)
        if (this.selectedPiece && this.isValidDestination(row, col)) {
            await this.executeMove(row, col);
            return;
        }

        // Check if clicking on own piece
        const piece = this.state.board[row][col];
        if (piece && this.isOwnPiece(piece)) {
            // In jump sequence, can only continue with same piece
            if (this.inJumpSequence) {
                const [jumpRow, jumpCol] = this.selectedPiece;
                if (row !== jumpRow || col !== jumpCol) {
                    UI.showError('Must continue jumping with same piece');
                    return;
                }
            }
            await this.selectPiece(row, col);
        } else if (this.selectedPiece) {
            // Clicked elsewhere, deselect if not in jump sequence
            if (!this.inJumpSequence) {
                this.deselectPiece();
            }
        }
    },

    /**
     * Select a piece and show its valid moves.
     * @param {number} row - Row index
     * @param {number} col - Column index
     */
    async selectPiece(row, col) {
        // TODO: Implement - highlight piece and fetch valid moves
        try {
            const moveData = await API.getValidMoves(row, col);
            
            this.selectedPiece = [row, col];
            this.validMoves = moveData.moves;
            this.mandatoryJump = moveData.mandatory_jump;
            
            UI.highlightPiece(row, col);
            UI.showValidMoves(this.validMoves, this.mandatoryJump);
        } catch (error) {
            UI.showError('Failed to get moves');
            console.error(error);
        }
    },

    /**
     * Deselect the currently selected piece.
     */
    deselectPiece() {
        this.selectedPiece = null;
        this.validMoves = [];
        this.mandatoryJump = false;
        UI.clearHighlight();
        UI.clearValidMoves();
    },

    /**
     * Execute a move to the given destination.
     * @param {number} toRow - Destination row
     * @param {number} toCol - Destination column
     */
    async executeMove(toRow, toCol) {
        // TODO: Implement - send move to server and update UI
        if (!this.selectedPiece) return;

        const [fromRow, fromCol] = this.selectedPiece;
        
        try {
            this.isAnimating = true;
            
            // Animate the move
            await UI.animateMove([fromRow, fromCol], [toRow, toCol]);
            
            // Send to server
            const result = await API.makeMove([fromRow, fromCol], [toRow, toCol]);
            
            // Update state
            this.state = result.game;
            UI.renderBoard(this.state);
            UI.updateGameInfo(this.state);
            
            // Check for game over
            if (this.state.game_over) {
                UI.showGameOver(this.state.winner);
                this.deselectPiece();
                this.inJumpSequence = false;
            }
            // Check for multi-jump
            else if (result.continue_jumping) {
                this.inJumpSequence = true;
                this.selectedPiece = [toRow, toCol];
                await this.selectPiece(toRow, toCol);
            }
            // Normal turn end
            else {
                this.inJumpSequence = false;
                this.deselectPiece();
            }
        } catch (error) {
            UI.showError(error.message);
            console.error(error);
        } finally {
            this.isAnimating = false;
        }
    },

    /**
     * Handle new game button click.
     */
    async handleNewGame() {
        // TODO: Implement - confirm and create new game
        if (!confirm('Start a new game? Current progress will be lost.')) {
            return;
        }

        try {
            this.state = await API.createNewGame();
            this.deselectPiece();
            this.inJumpSequence = false;
            UI.hideGameOver();
            UI.renderBoard(this.state);
            UI.updateGameInfo(this.state);
        } catch (error) {
            UI.showError('Failed to create new game');
            console.error(error);
        }
    },

    /**
     * Check if a piece belongs to the current player.
     * @param {string} piece - Piece character
     * @returns {boolean}
     */
    isOwnPiece(piece) {
        if (!this.state) return false;
        const currentPlayer = this.state.current_turn;
        if (currentPlayer === 'b') {
            return piece === 'b' || piece === 'B';
        } else {
            return piece === 'w' || piece === 'W';
        }
    },

    /**
     * Check if a position is a valid destination.
     * @param {number} row - Row index
     * @param {number} col - Column index
     * @returns {boolean}
     */
    isValidDestination(row, col) {
        return this.validMoves.some(
            ([r, c]) => r === row && c === col
        );
    }
};

// Initialize game when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    Game.init();
});

// Export for testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = Game;
}
