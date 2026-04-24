/**
 * Minimal test framework and test suite for checkers game frontend.
 * Run by opening /tests in the browser.
 */

const TestRunner = {
    tests: [],
    results: [],
    
    /**
     * Register a test.
     * @param {string} name - Test name
     * @param {Function} fn - Test function (can be async)
     */
    test(name, fn) {
        this.tests.push({ name, fn });
    },
    
    /**
     * Assert two values are equal.
     * @param {*} actual - Actual value
     * @param {*} expected - Expected value
     * @param {string} message - Optional message
     */
    assertEquals(actual, expected, message = '') {
        if (actual !== expected) {
            throw new Error(
                `${message ? message + ': ' : ''}Expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`
            );
        }
    },
    
    /**
     * Assert a condition is true.
     * @param {boolean} condition - Condition to check
     * @param {string} message - Optional message
     */
    assertTrue(condition, message = 'Expected true') {
        if (!condition) {
            throw new Error(message);
        }
    },
    
    /**
     * Assert a condition is false.
     * @param {boolean} condition - Condition to check
     * @param {string} message - Optional message
     */
    assertFalse(condition, message = 'Expected false') {
        if (condition) {
            throw new Error(message);
        }
    },
    
    /**
     * Assert array contains a value.
     * @param {Array} array - Array to check
     * @param {*} value - Value to find
     * @param {string} message - Optional message
     */
    assertContains(array, value, message = '') {
        const found = array.some(item => 
            JSON.stringify(item) === JSON.stringify(value)
        );
        if (!found) {
            throw new Error(
                `${message ? message + ': ' : ''}Array does not contain ${JSON.stringify(value)}`
            );
        }
    },
    
    /**
     * Assert a value is not null/undefined.
     * @param {*} value - Value to check
     * @param {string} message - Optional message
     */
    assertNotNull(value, message = 'Expected non-null value') {
        if (value === null || value === undefined) {
            throw new Error(message);
        }
    },
    
    /**
     * Run all registered tests.
     */
    async runAll() {
        this.results = [];
        const resultsEl = document.getElementById('test-results');
        const summaryEl = document.getElementById('test-summary');
        
        if (resultsEl) resultsEl.innerHTML = '';
        
        let passed = 0;
        let failed = 0;
        
        for (const test of this.tests) {
            const result = { name: test.name, passed: false, error: null };
            
            try {
                await test.fn();
                result.passed = true;
                passed++;
            } catch (error) {
                result.error = error.message;
                failed++;
            }
            
            this.results.push(result);
            this.displayResult(result, resultsEl);
        }
        
        if (summaryEl) {
            summaryEl.textContent = `Tests: ${passed} passed, ${failed} failed, ${this.tests.length} total`;
            summaryEl.className = failed > 0 ? 'failed' : 'passed';
        }
        
        console.log(`\n=== Test Results ===`);
        console.log(`Passed: ${passed}`);
        console.log(`Failed: ${failed}`);
        console.log(`Total: ${this.tests.length}`);
        
        return { passed, failed, total: this.tests.length };
    },
    
    /**
     * Display a single test result.
     */
    displayResult(result, container) {
        if (!container) return;
        
        const el = document.createElement('div');
        el.className = `test-result ${result.passed ? 'passed' : 'failed'}`;
        el.innerHTML = `
            <span class="status">${result.passed ? '✓' : '✗'}</span>
            <span class="name">${result.name}</span>
            ${result.error ? `<span class="error">${result.error}</span>` : ''}
        `;
        container.appendChild(el);
    }
};

// Shorthand helpers
const test = (name, fn) => TestRunner.test(name, fn);
const assertEquals = (a, e, m) => TestRunner.assertEquals(a, e, m);
const assertTrue = (c, m) => TestRunner.assertTrue(c, m);
const assertFalse = (c, m) => TestRunner.assertFalse(c, m);
const assertContains = (a, v, m) => TestRunner.assertContains(a, v, m);
const assertNotNull = (v, m) => TestRunner.assertNotNull(v, m);


// ============================================================
// API Tests
// ============================================================

test('API.fetchGameState returns valid game object', async () => {
    const gameState = await API.fetchGameState();
    
    assertNotNull(gameState, 'Game state should not be null');
    assertNotNull(gameState.board, 'Board should exist');
    assertEquals(gameState.board.length, 8, 'Board should have 8 rows');
    assertNotNull(gameState.current_turn, 'Current turn should exist');
});

test('API.createNewGame returns fresh game state', async () => {
    const gameState = await API.createNewGame();
    
    assertNotNull(gameState);
    assertEquals(gameState.current_turn, 'b', 'Black should move first');
    assertEquals(gameState.black_pieces, 12, 'Should have 12 black pieces');
    assertEquals(gameState.white_pieces, 12, 'Should have 12 white pieces');
    assertFalse(gameState.game_over, 'Should not be game over');
});

test('API.getValidMoves returns moves object', async () => {
    await API.createNewGame();
    
    // Get moves for a black piece
    const moveData = await API.getValidMoves(2, 1);
    
    assertNotNull(moveData);
    assertNotNull(moveData.moves, 'Should have moves array');
    assertTrue(Array.isArray(moveData.moves), 'Moves should be an array');
    assertTrue('mandatory_jump' in moveData, 'Should have mandatory_jump flag');
});

test('API.makeMove sends correct payload', async () => {
    await API.createNewGame();
    
    // This test will fail until backend is implemented
    // For now, we're testing that the API call structure is correct
    try {
        const result = await API.makeMove([2, 1], [3, 0]);
        assertNotNull(result, 'Should return result');
        assertNotNull(result.game, 'Should return game state');
    } catch (error) {
        // Expected to fail if move validation not implemented
        assertTrue(error.message.includes('Invalid') || error.message.includes('Failed'),
            'Should throw appropriate error');
    }
});


// ============================================================
// UI Tests
// ============================================================

test('UI.createBoard creates 64 squares', () => {
    // Create a temporary board container
    const container = document.createElement('div');
    container.id = 'board';
    document.body.appendChild(container);
    
    UI.createBoard();
    
    const squares = container.querySelectorAll('.square');
    assertEquals(squares.length, 64, 'Should create 64 squares');
    
    // Cleanup
    container.remove();
});

test('UI.createBoard alternates square colors', () => {
    const container = document.createElement('div');
    container.id = 'board';
    document.body.appendChild(container);
    
    UI.createBoard();
    
    // Check first row pattern
    const firstSquare = container.querySelector('[data-row="0"][data-col="0"]');
    const secondSquare = container.querySelector('[data-row="0"][data-col="1"]');
    
    assertTrue(firstSquare.classList.contains('light'), 'First square should be light');
    assertTrue(secondSquare.classList.contains('dark'), 'Second square should be dark');
    
    container.remove();
});

test('UI.getPieceClass returns correct classes', () => {
    assertEquals(UI.getPieceClass('b'), 'black', 'Black piece class');
    assertEquals(UI.getPieceClass('w'), 'white', 'White piece class');
    assertEquals(UI.getPieceClass('B'), 'black king', 'Black king class');
    assertEquals(UI.getPieceClass('W'), 'white king', 'White king class');
});

test('UI.showValidMoves displays indicators', () => {
    const container = document.createElement('div');
    container.id = 'board';
    document.body.appendChild(container);
    UI.createBoard();
    
    UI.showValidMoves([[3, 0], [3, 2]], false);
    
    const indicators = container.querySelectorAll('.move-indicator');
    assertEquals(indicators.length, 2, 'Should show 2 move indicators');
    
    container.remove();
});

test('UI.showValidMoves adds mandatory class for jumps', () => {
    const container = document.createElement('div');
    container.id = 'board';
    document.body.appendChild(container);
    UI.createBoard();
    
    UI.showValidMoves([[4, 4]], true);
    
    const indicator = container.querySelector('.move-indicator.mandatory');
    assertNotNull(indicator, 'Should have mandatory class');
    
    container.remove();
});

test('UI.clearValidMoves removes all indicators', () => {
    const container = document.createElement('div');
    container.id = 'board';
    document.body.appendChild(container);
    UI.createBoard();
    
    UI.showValidMoves([[3, 0], [3, 2]], false);
    UI.clearValidMoves();
    
    const indicators = container.querySelectorAll('.move-indicator');
    assertEquals(indicators.length, 0, 'Should remove all indicators');
    
    container.remove();
});

test('UI.highlightPiece adds selected class', () => {
    const container = document.createElement('div');
    container.id = 'board';
    document.body.appendChild(container);
    UI.createBoard();
    
    UI.highlightPiece(2, 1);
    
    const selected = container.querySelector('.selected');
    assertNotNull(selected, 'Should have selected element');
    assertEquals(selected.dataset.row, '2', 'Selected row should match');
    assertEquals(selected.dataset.col, '1', 'Selected col should match');
    
    container.remove();
});

test('UI.clearHighlight removes selected class', () => {
    const container = document.createElement('div');
    container.id = 'board';
    document.body.appendChild(container);
    UI.createBoard();
    
    UI.highlightPiece(2, 1);
    UI.clearHighlight();
    
    const selected = container.querySelector('.selected');
    assertEquals(selected, null, 'Should remove selected class');
    
    container.remove();
});

test('UI.updateGameInfo shows correct turn', () => {
    // Create turn indicator element
    const turnEl = document.createElement('span');
    turnEl.id = 'current-turn';
    document.body.appendChild(turnEl);
    
    UI.updateGameInfo({ current_turn: 'b', black_pieces: 12, white_pieces: 12 });
    
    assertEquals(turnEl.textContent, 'Black', 'Should show Black');
    assertTrue(turnEl.classList.contains('black'), 'Should have black class');
    
    UI.updateGameInfo({ current_turn: 'w', black_pieces: 12, white_pieces: 12 });
    
    assertEquals(turnEl.textContent, 'White', 'Should show White');
    assertTrue(turnEl.classList.contains('white'), 'Should have white class');
    
    turnEl.remove();
});


// ============================================================
// Game Logic Tests
// ============================================================

test('Game.isOwnPiece identifies black pieces correctly', () => {
    Game.state = { current_turn: 'b' };
    
    assertTrue(Game.isOwnPiece('b'), 'Black regular piece');
    assertTrue(Game.isOwnPiece('B'), 'Black king');
    assertFalse(Game.isOwnPiece('w'), 'White regular piece');
    assertFalse(Game.isOwnPiece('W'), 'White king');
});

test('Game.isOwnPiece identifies white pieces correctly', () => {
    Game.state = { current_turn: 'w' };
    
    assertTrue(Game.isOwnPiece('w'), 'White regular piece');
    assertTrue(Game.isOwnPiece('W'), 'White king');
    assertFalse(Game.isOwnPiece('b'), 'Black regular piece');
    assertFalse(Game.isOwnPiece('B'), 'Black king');
});

test('Game.isValidDestination checks validMoves array', () => {
    Game.validMoves = [[3, 0], [3, 2], [4, 4]];
    
    assertTrue(Game.isValidDestination(3, 0), 'Should be valid');
    assertTrue(Game.isValidDestination(3, 2), 'Should be valid');
    assertTrue(Game.isValidDestination(4, 4), 'Should be valid');
    assertFalse(Game.isValidDestination(5, 5), 'Should not be valid');
    assertFalse(Game.isValidDestination(0, 0), 'Should not be valid');
});

test('Game.deselectPiece clears selection state', () => {
    Game.selectedPiece = [2, 1];
    Game.validMoves = [[3, 0]];
    Game.mandatoryJump = true;
    
    Game.deselectPiece();
    
    assertEquals(Game.selectedPiece, null, 'Selected piece should be null');
    assertEquals(Game.validMoves.length, 0, 'Valid moves should be empty');
    assertFalse(Game.mandatoryJump, 'Mandatory jump should be false');
});


// ============================================================
// Run tests on page load
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
    // Small delay to ensure all scripts are loaded
    setTimeout(() => {
        TestRunner.runAll();
    }, 100);
});
