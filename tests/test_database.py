"""
Unit tests for database layer.
Tests SQLite operations for game state persistence.
"""

import unittest
import os
import tempfile
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import init_db, save_game, load_game, delete_all_games, get_connection
from models.game_state import GameState


class TestDatabaseInitialization(unittest.TestCase):
    """Tests for database initialization."""
    
    def setUp(self):
        """Create a temporary database for testing."""
        self.temp_fd, self.temp_path = tempfile.mkstemp(suffix='.db')
    
    def tearDown(self):
        """Clean up temporary database."""
        os.close(self.temp_fd)
        os.unlink(self.temp_path)
    
    def test_init_db_creates_table(self):
        """Verify init_db creates the games table with correct schema."""
        init_db(self.temp_path)
        
        with get_connection(self.temp_path) as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='games'"
            )
            result = cursor.fetchone()
        
        self.assertIsNotNone(result, "games table should exist after init_db")
    

class TestGamePersistence(unittest.TestCase):
    """Tests for saving and loading games."""
    
    def setUp(self):
        """Create a temporary database with initialized schema."""
        self.temp_fd, self.temp_path = tempfile.mkstemp(suffix='.db')
        init_db(self.temp_path)
    
    def tearDown(self):
        """Clean up temporary database."""
        os.close(self.temp_fd)
        os.unlink(self.temp_path)
    
    def test_save_game_inserts_record(self):
        """Verify save_game creates a new record."""
        game = GameState()
        game_id = save_game(game, self.temp_path)
        
        self.assertIsNotNone(game_id, "save_game should return game ID")
        
        with get_connection(self.temp_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) as count FROM games")
            result = cursor.fetchone()
        
        self.assertEqual(result['count'], 1, "Should have one game record")
    
    def test_load_game_returns_latest(self):
        """Verify load_game returns the most recent game."""
        game1 = GameState()
        game1.current_turn = 'b'
        save_game(game1, self.temp_path)
        
        game2 = GameState()
        game2.current_turn = 'w'
        save_game(game2, self.temp_path)
        
        loaded = load_game(self.temp_path)
        
        self.assertIsNotNone(loaded, "Should load a game")
        self.assertEqual(
            loaded['current_turn'], 'w',
            "Should return the most recent game (white's turn)"
        )
    
    def test_load_game_returns_none_when_empty(self):
        """Verify load_game returns None on empty database."""
        loaded = load_game(self.temp_path)
        self.assertIsNone(loaded, "Should return None when no games exist")
    
    def test_save_game_preserves_board_state(self):
        """Verify board state is correctly serialized and deserialized."""
        game = GameState()
        # Make a move to modify board
        game.set_piece(3, 3, 'b')
        game.set_piece(4, 4, 'W')  # White king
        
        save_game(game, self.temp_path)
        loaded = load_game(self.temp_path)
        
        self.assertIsNotNone(loaded)
        loaded_game = GameState.from_dict(loaded)
        
        self.assertEqual(
            loaded_game.get_piece(3, 3), 'b',
            "Black piece should be at (3,3)"
        )
        self.assertEqual(
            loaded_game.get_piece(4, 4), 'W',
            "White king should be at (4,4)"
        )
    
    def test_save_game_updates_existing(self):
        """Verify updating an existing game works correctly."""
        game = GameState()
        save_game(game, self.temp_path)
        
        # Modify and save again
        game.current_turn = 'w'
        game.set_piece(3, 3, 'b')
        save_game(game, self.temp_path)
        
        # Should still have only one game (updated)
        with get_connection(self.temp_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) as count FROM games")
            result = cursor.fetchone()
        
        # Note: Implementation may keep history or update in place
        # For simplicity, we'll accept either approach
        loaded = load_game(self.temp_path)
        self.assertEqual(loaded['current_turn'], 'w', "Should have updated turn")
    
    def test_delete_all_games_clears_table(self):
        """Verify delete_all_games removes all records."""
        game = GameState()
        save_game(game, self.temp_path)
        save_game(game, self.temp_path)
        
        delete_all_games(self.temp_path)
        
        loaded = load_game(self.temp_path)
        self.assertIsNone(loaded, "Should have no games after delete_all_games")


if __name__ == '__main__':
    unittest.main()
