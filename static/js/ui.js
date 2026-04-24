/**
 * UI rendering functions for checkers game.
 * Handles all DOM manipulation and visual updates.
 */

const UI = {
    /**
     * Render the game board with current piece positions.
     * @param {Object} gameState - Current game state from server
     */
    renderBoard(gameState) {
        // TODO: Implement - create/update piece elements
        const boardEl = document.getElementById('board');
        if (!boardEl) return;

        // Clear existing pieces
        boardEl.querySelectorAll('.piece').forEach(p => p.remove());

        const board = gameState.board;
        for (let row = 0; row < 8; row++) {
            for (let col = 0; col < 8; col++) {
                const piece = board[row][col];
                if (piece) {
                    const squareEl = boardEl.querySelector(
                        `[data-row="${row}"][data-col="${col}"]`
                    );
                    if (squareEl) {
                        const pieceEl = document.createElement('div');
                        pieceEl.className = `piece ${this.getPieceClass(piece)}`;
                        pieceEl.dataset.piece = piece;
                        squareEl.appendChild(pieceEl);
                    }
                }
            }
        }
    },

    /**
     * Get CSS class for a piece.
     * @param {string} piece - Piece character ('b', 'w', 'B', 'W')
     * @returns {string} CSS class names
     */
    getPieceClass(piece) {
        const classes = [];
        if (piece === 'b' || piece === 'B') {
            classes.push('black');
        } else if (piece === 'w' || piece === 'W') {
            classes.push('white');
        }
        if (piece === 'B' || piece === 'W') {
            classes.push('king');
        }
        return classes.join(' ');
    },

    /**
     * Show valid move indicators on the board.
     * @param {Array<Array<number>>} moves - Array of [row, col] positions
     * @param {boolean} mandatory - Whether these are mandatory jump moves
     */
    showValidMoves(moves, mandatory = false) {
        // TODO: Implement - add move indicators to squares
        this.clearValidMoves();

        moves.forEach(([row, col]) => {
            const squareEl = document.querySelector(
                `#board [data-row="${row}"][data-col="${col}"]`
            );
            if (squareEl) {
                const indicator = document.createElement('div');
                indicator.className = 'move-indicator';
                if (mandatory) {
                    indicator.classList.add('mandatory');
                }
                squareEl.appendChild(indicator);
            }
        });
    },

    /**
     * Remove all valid move indicators.
     */
    clearValidMoves() {
        // TODO: Implement - remove all move indicators
        document.querySelectorAll('.move-indicator').forEach(el => el.remove());
    },

    /**
     * Update game info panel (turn, piece counts).
     * @param {Object} gameState - Current game state
     */
    updateGameInfo(gameState) {
        // TODO: Implement - update turn indicator and counts
        const turnEl = document.getElementById('current-turn');
        if (turnEl) {
            turnEl.textContent = gameState.current_turn === 'b' ? 'Black' : 'White';
            turnEl.className = gameState.current_turn === 'b' ? 'black' : 'white';
        }

        const blackCountEl = document.getElementById('black-count');
        if (blackCountEl) {
            blackCountEl.textContent = gameState.black_pieces;
        }

        const whiteCountEl = document.getElementById('white-count');
        if (whiteCountEl) {
            whiteCountEl.textContent = gameState.white_pieces;
        }
    },

    /**
     * Show game over message.
     * @param {string} winner - 'b' or 'w'
     */
    showGameOver(winner) {
        // TODO: Implement - display game over modal/message
        const messageEl = document.getElementById('game-message');
        if (messageEl) {
            const winnerName = winner === 'b' ? 'Black' : 'White';
            messageEl.textContent = `Game Over! ${winnerName} wins!`;
            messageEl.classList.add('show');
        }
    },

    /**
     * Hide game over message.
     */
    hideGameOver() {
        const messageEl = document.getElementById('game-message');
        if (messageEl) {
            messageEl.textContent = '';
            messageEl.classList.remove('show');
        }
    },

    /**
     * Highlight a selected piece.
     * @param {number} row - Row index
     * @param {number} col - Column index
     */
    highlightPiece(row, col) {
        // TODO: Implement - add selected class to piece
        this.clearHighlight();
        
        const squareEl = document.querySelector(
            `#board [data-row="${row}"][data-col="${col}"]`
        );
        if (squareEl) {
            squareEl.classList.add('selected');
        }
    },

    /**
     * Remove highlight from all pieces.
     */
    clearHighlight() {
        document.querySelectorAll('.selected').forEach(el => {
            el.classList.remove('selected');
        });
    },

    /**
     * Animate a piece moving from one square to another.
     * @param {Array<number>} fromPos - [row, col] starting position
     * @param {Array<number>} toPos - [row, col] ending position
     * @returns {Promise} Resolves when animation completes
     */
    animateMove(fromPos, toPos) {
        // TODO: Implement - CSS transition for piece movement
        return new Promise((resolve) => {
            // For now, resolve immediately
            // Animation will be added during implementation
            setTimeout(resolve, 200);
        });
    },

    /**
     * Show an error message to the user.
     * @param {string} message - Error message
     */
    showError(message) {
        const messageEl = document.getElementById('game-message');
        if (messageEl) {
            messageEl.textContent = message;
            messageEl.classList.add('show', 'error');
            setTimeout(() => {
                messageEl.classList.remove('show', 'error');
            }, 3000);
        }
    },

    /**
     * Create the initial board structure.
     * Called once on page load.
     */
    createBoard() {
        const boardEl = document.getElementById('board');
        if (!boardEl) return;

        boardEl.innerHTML = '';

        for (let row = 0; row < 8; row++) {
            for (let col = 0; col < 8; col++) {
                const square = document.createElement('div');
                square.className = 'square';
                square.classList.add((row + col) % 2 === 0 ? 'light' : 'dark');
                square.dataset.row = row;
                square.dataset.col = col;
                boardEl.appendChild(square);
            }
        }
    }
};

// Export for testing
if (typeof module !== 'undefined' && module.exports) {
    module.exports = UI;
}
