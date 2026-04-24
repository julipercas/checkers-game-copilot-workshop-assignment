/**
 * API client for checkers game.
 * Handles all communication with the Flask backend.
 */

const API = {
    /**
     * Fetch current game state from server.
     * Creates a new game if none exists.
     * @returns {Promise<Object>} Game state object
     */
    async fetchGameState() {
        // TODO: Implement - GET /api/game
        const response = await fetch('/api/game');
        if (!response.ok) {
            throw new Error('Failed to fetch game state');
        }
        return response.json();
    },

    /**
     * Create a new game, resetting all state.
     * @returns {Promise<Object>} Fresh game state
     */
    async createNewGame() {
        // TODO: Implement - POST /api/game/new
        const response = await fetch('/api/game/new', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        if (!response.ok) {
            throw new Error('Failed to create new game');
        }
        return response.json();
    },

    /**
     * Get valid moves for a piece at the given position.
     * @param {number} row - Row index (0-7)
     * @param {number} col - Column index (0-7)
     * @returns {Promise<Object>} Object with moves array and mandatory_jump flag
     */
    async getValidMoves(row, col) {
        // TODO: Implement - GET /api/moves/:row/:col
        const response = await fetch(`/api/moves/${row}/${col}`);
        if (!response.ok) {
            throw new Error('Failed to get valid moves');
        }
        return response.json();
    },

    /**
     * Execute a move.
     * @param {Array<number>} fromPos - [row, col] of piece to move
     * @param {Array<number>} toPos - [row, col] of destination
     * @returns {Promise<Object>} Move result with updated game state
     */
    async makeMove(fromPos, toPos) {
        // TODO: Implement - POST /api/move
        const response = await fetch('/api/move', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                from: fromPos,
                to: toPos
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Invalid move');
        }
        
        return response.json();
    }
};

// Export for testing (if using modules)
if (typeof module !== 'undefined' && module.exports) {
    module.exports = API;
}
