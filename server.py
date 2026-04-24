"""
Flask server for checkers game.
Provides REST API for game state management and move execution.
"""

from flask import Flask, jsonify, request, render_template, current_app
from models import init_db, save_game, load_game
from models.game_state import GameState
from models.moves import get_valid_moves, get_all_jumps, is_valid_move, execute_move, check_win_condition

app = Flask(__name__)


def get_db_path():
    """Get database path from app config or use default."""
    return current_app.config.get('DATABASE', None)


@app.route('/')
def index():
    """Serve the main game page."""
    return render_template('index.html')


@app.route('/tests')
def tests():
    """Serve the test runner page."""
    return render_template('tests.html')


@app.route('/api/game', methods=['GET'])
def get_game():
    """
    Get current game state or create new game if none exists.
    
    Returns:
        JSON with game state including board, current_turn, piece counts
    """
    db_path = get_db_path()
    game_data = load_game(db_path)
    if game_data is None:
        game = GameState()
        save_game(game, db_path)
        game_data = game.to_dict()
    
    return jsonify(game_data)


@app.route('/api/game/new', methods=['POST'])
def new_game():
    """
    Create a new game, resetting all state.
    
    Returns:
        JSON with fresh game state
    """
    from models.database import delete_all_games
    db_path = get_db_path()
    
    # Delete existing games and create fresh one
    delete_all_games(db_path)
    game = GameState()
    save_game(game, db_path)
    return jsonify(game.to_dict())


@app.route('/api/moves/<int:row>/<int:col>', methods=['GET'])
def get_moves(row, col):
    """
    Get valid moves for piece at position.
    Enforces mandatory jump rule.
    
    Args:
        row: Row index (0-7)
        col: Column index (0-7)
    
    Returns:
        JSON with list of valid destination squares and mandatory flag
    """
    db_path = get_db_path()
    game_data = load_game(db_path)
    if game_data is None:
        return jsonify({'error': 'No game in progress'}), 404
    
    game = GameState.from_dict(game_data)
    moves = get_valid_moves(game, row, col)
    all_jumps = get_all_jumps(game, game.current_turn)
    
    return jsonify({
        'moves': moves,
        'mandatory_jump': len(all_jumps) > 0
    })


@app.route('/api/move', methods=['POST'])
def make_move():
    """
    Execute a move.
    
    Request body:
        {
            "from": [row, col],
            "to": [row, col]
        }
    
    Returns:
        JSON with updated game state and move result
    """
    db_path = get_db_path()
    data = request.get_json()
    from_pos = tuple(data.get('from', []))
    to_pos = tuple(data.get('to', []))
    
    game_data = load_game(db_path)
    if game_data is None:
        return jsonify({'error': 'No game in progress'}), 404
    
    game = GameState.from_dict(game_data)
    
    if not is_valid_move(game, from_pos, to_pos):
        return jsonify({'error': 'Invalid move'}), 400
    
    result = execute_move(game, from_pos, to_pos)
    
    if not result['success']:
        return jsonify({'error': 'Move execution failed'}), 400
    
    # Check for winner
    winner = check_win_condition(game)
    if winner:
        game.game_over = True
        game.winner = winner
    
    # Save game state
    save_game(game, db_path)
    
    return jsonify({
        'game': game.to_dict(),
        'captured': result['captured'],
        'promoted': result['promoted'],
        'continue_jumping': result['continue_jumping']
    })


def create_app(test_config=None):
    """
    Application factory for testing.
    
    Args:
        test_config: Optional configuration dict for testing
    
    Returns:
        Configured Flask app
    """
    test_app = Flask(__name__)
    
    if test_config:
        test_app.config.update(test_config)
    
    # Register routes on test app
    test_app.add_url_rule('/', 'index', index)
    test_app.add_url_rule('/tests', 'tests', tests)
    test_app.add_url_rule('/api/game', 'get_game', get_game, methods=['GET'])
    test_app.add_url_rule('/api/game/new', 'new_game', new_game, methods=['POST'])
    test_app.add_url_rule('/api/moves/<int:row>/<int:col>', 'get_moves', get_moves, methods=['GET'])
    test_app.add_url_rule('/api/move', 'make_move', make_move, methods=['POST'])
    
    return test_app


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
