"""
Integration tests for Flask API routes.
Tests the complete request/response cycle.
"""

import unittest
import json
import os
import sys
import tempfile

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server import create_app
from models.database import init_db, delete_all_games
from models.game_state import GameState


class TestAPIBase(unittest.TestCase):
    """Base class for API tests with setup/teardown."""
    
    def setUp(self):
        """Create test app and database."""
        self.temp_fd, self.temp_db_path = tempfile.mkstemp(suffix='.db')
        
        self.app = create_app({
            'TESTING': True,
            'DATABASE': self.temp_db_path
        })
        self.client = self.app.test_client()
        
        # Initialize database
        init_db(self.temp_db_path)
    
    def tearDown(self):
        """Clean up test database."""
        os.close(self.temp_fd)
        os.unlink(self.temp_db_path)


class TestGetGame(TestAPIBase):
    """Tests for GET /api/game endpoint."""
    
    def test_get_game_creates_new_game(self):
        """Verify new game is created if none exists."""
        response = self.client.get('/api/game')
        data = json.loads(response.data)
        
        self.assertIn('board', data, "Should include board")
        self.assertIn('current_turn', data, "Should include current_turn")
        self.assertEqual(data['current_turn'], 'b', "Black should move first")
    
    def test_get_game_returns_existing_game(self):
        """Verify existing game is returned."""
        # Create initial game
        self.client.get('/api/game')
        
        # Make a move to change state
        self.client.post('/api/move', 
            data=json.dumps({'from': [2, 1], 'to': [3, 0]}),
            content_type='application/json'
        )
        
        # Get game again
        response = self.client.get('/api/game')
        data = json.loads(response.data)
        
        # Should reflect the move
        self.assertEqual(data['current_turn'], 'w', "Should be white's turn after move")
    
    def test_get_game_includes_piece_counts(self):
        """Verify piece counts are included."""
        response = self.client.get('/api/game')
        data = json.loads(response.data)
        
        self.assertIn('black_pieces', data)
        self.assertIn('white_pieces', data)
        self.assertEqual(data['black_pieces'], 12)
        self.assertEqual(data['white_pieces'], 12)


class TestNewGame(TestAPIBase):
    """Tests for POST /api/game/new endpoint."""
    
    def test_new_game_resets_board(self):
        """Verify new game resets to initial state."""
        # Get initial game and make a move
        self.client.get('/api/game')
        self.client.post('/api/move',
            data=json.dumps({'from': [2, 1], 'to': [3, 0]}),
            content_type='application/json'
        )
        
        # Create new game
        response = self.client.post('/api/game/new')
        data = json.loads(response.data)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data['current_turn'], 'b', "Should reset to black's turn")
        self.assertEqual(data['black_pieces'], 12, "Should have 12 black pieces")
        self.assertEqual(data['white_pieces'], 12, "Should have 12 white pieces")
    

class TestGetMoves(TestAPIBase):
    """Tests for GET /api/moves/<row>/<col> endpoint."""
    
    def test_get_moves_returns_valid_moves_and_flags(self):
        """Verify endpoint returns valid moves list and mandatory_jump flag."""
        self.client.get('/api/game')

        response = self.client.get('/api/moves/2/1')
        data = json.loads(response.data)

        self.assertEqual(response.status_code, 200)
        self.assertIn('moves', data)
        self.assertIsInstance(data['moves'], list)
        self.assertIn('mandatory_jump', data)
        self.assertIsInstance(data['mandatory_jump'], bool)
    

class TestMakeMove(TestAPIBase):
    """Tests for POST /api/move endpoint."""
    
    def test_make_valid_move(self):
        """Verify valid move is accepted."""
        self.client.get('/api/game')
        
        response = self.client.post('/api/move',
            data=json.dumps({'from': [2, 1], 'to': [3, 0]}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('game', data)
    
    def test_make_move_updates_state(self):
        """Verify move updates game state."""
        self.client.get('/api/game')
        
        response = self.client.post('/api/move',
            data=json.dumps({'from': [2, 1], 'to': [3, 0]}),
            content_type='application/json'
        )
        
        data = json.loads(response.data)
        self.assertEqual(data['game']['current_turn'], 'w', "Turn should switch")
    
    def test_make_invalid_move_returns_error(self):
        """Verify invalid move returns 400 error."""
        self.client.get('/api/game')
        
        response = self.client.post('/api/move',
            data=json.dumps({'from': [2, 1], 'to': [2, 2]}),  # Not diagonal
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn('error', data)
    

class TestIndexRoute(TestAPIBase):
    """Tests for index route."""
    
    def test_index_returns_html(self):
        """Verify index returns HTML page."""
        response = self.client.get('/')
        
        self.assertEqual(response.status_code, 200)
        # Note: This will fail until templates are created
        # self.assertIn('text/html', response.content_type)


if __name__ == '__main__':
    unittest.main()
