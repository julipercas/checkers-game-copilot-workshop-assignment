"""
Unit tests for GameState class.
Tests board initialization, piece management, and serialization.
"""

import unittest
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.game_state import GameState


class TestBoardInitialization(unittest.TestCase):
    """Tests for initial board setup."""
    
    def test_initial_black_pieces_count(self):
        """Verify black starts with 12 pieces."""
        game = GameState()
        count = game.count_pieces('b')
        
        self.assertEqual(count, 12, "Black should start with 12 pieces")
    
    def test_initial_white_pieces_count(self):
        """Verify white starts with 12 pieces."""
        game = GameState()
        count = game.count_pieces('w')
        
        self.assertEqual(count, 12, "White should start with 12 pieces")
    
    def test_pieces_only_on_dark_squares(self):
        """Verify pieces are only placed on dark squares."""
        game = GameState()
        board = game.get_board()
        
        for row in range(8):
            for col in range(8):
                piece = board[row][col]
                if piece is not None:
                    is_dark = (row + col) % 2 == 1
                    self.assertTrue(
                        is_dark,
                        f"Piece at ({row},{col}) is on light square"
                    )
    
    def test_black_moves_first(self):
        """Verify black has the first turn."""
        game = GameState()
        self.assertEqual(game.current_turn, 'b', "Black should move first")


class TestPieceManagement(unittest.TestCase):
    """Tests for piece placement and retrieval."""
    
    def test_get_piece_returns_correct_piece(self):
        """Verify get_piece retrieves piece at position."""
        game = GameState()
        game.board[3][3] = 'b'
        
        piece = game.get_piece(3, 3)
        self.assertEqual(piece, 'b', "Should return black piece at (3,3)")
    
    def test_get_piece_returns_none_for_empty(self):
        """Verify get_piece returns None for empty square."""
        game = GameState()
        
        piece = game.get_piece(3, 3)
        self.assertIsNone(piece, "Should return None for empty square")
    
    def test_set_piece_places_piece(self):
        """Verify set_piece places piece at position."""
        game = GameState()
        game.set_piece(3, 3, 'w')
        
        self.assertEqual(
            game.board[3][3], 'w',
            "White piece should be at (3,3)"
        )
    
    def test_set_piece_clears_with_none(self):
        """Verify set_piece with None clears square."""
        game = GameState()
        game.board[3][3] = 'b'
        game.set_piece(3, 3, None)
        
        self.assertIsNone(
            game.board[3][3],
            "Square should be empty after setting None"
        )
    
    def test_set_piece_king(self):
        """Verify set_piece can place kings."""
        game = GameState()
        game.set_piece(4, 4, 'B')
        game.set_piece(5, 5, 'W')
        
        self.assertEqual(game.get_piece(4, 4), 'B', "Black king at (4,4)")
        self.assertEqual(game.get_piece(5, 5), 'W', "White king at (5,5)")


class TestPieceCounting(unittest.TestCase):
    """Tests for piece counting."""
    
    def test_count_pieces_includes_kings(self):
        """Verify count_pieces includes both regular pieces and kings."""
        game = GameState()
        # Clear board first
        game.board = [[None for _ in range(8)] for _ in range(8)]
        
        # Add some pieces
        game.set_piece(0, 1, 'b')
        game.set_piece(1, 0, 'B')  # Black king
        game.set_piece(7, 0, 'w')
        game.set_piece(6, 1, 'W')  # White king
        
        self.assertEqual(game.count_pieces('b'), 2, "Should count 2 black pieces")
        self.assertEqual(game.count_pieces('w'), 2, "Should count 2 white pieces")
    
    def test_count_pieces_zero_when_none(self):
        """Verify count_pieces returns 0 when no pieces."""
        game = GameState()
        game.board = [[None for _ in range(8)] for _ in range(8)]
        
        self.assertEqual(game.count_pieces('b'), 0, "Should count 0 black pieces")
        self.assertEqual(game.count_pieces('w'), 0, "Should count 0 white pieces")


class TestTurnManagement(unittest.TestCase):
    """Tests for turn switching."""
    
    def test_switch_turn_black_to_white(self):
        """Verify switching from black to white."""
        game = GameState()
        game.current_turn = 'b'
        game.switch_turn()
        
        self.assertEqual(game.current_turn, 'w', "Should switch to white")
    
    def test_switch_turn_white_to_black(self):
        """Verify switching from white to black."""
        game = GameState()
        game.current_turn = 'w'
        game.switch_turn()
        
        self.assertEqual(game.current_turn, 'b', "Should switch to black")


class TestSerialization(unittest.TestCase):
    """Tests for game state serialization."""
    
    def test_from_dict_restores_game_over(self):
        """Verify from_dict restores game over state."""
        game = GameState()
        game.game_over = True
        game.winner = 'b'
        data = game.to_dict()
        
        restored = GameState.from_dict(data)
        
        self.assertTrue(restored.game_over, "Should restore game_over")
        self.assertEqual(restored.winner, 'b', "Should restore winner")
    
    def test_round_trip_serialization(self):
        """Verify complete round-trip serialization."""
        game = GameState()
        game.set_piece(4, 4, 'W')  # Add a white king
        game.current_turn = 'w'
        
        data = game.to_dict()
        restored = GameState.from_dict(data)
        
        # Verify all state matches
        self.assertEqual(restored.current_turn, game.current_turn)
        self.assertEqual(restored.game_over, game.game_over)
        self.assertEqual(restored.get_piece(4, 4), 'W')


if __name__ == '__main__':
    unittest.main()
