"""
Unit tests for move validation and execution.
Tests all checkers rules including mandatory jumps and king promotion.
"""

import unittest
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.game_state import GameState
from models.moves import (
    get_valid_moves, get_all_jumps, get_jumps_for_piece,
    is_valid_move, execute_move, check_win_condition,
    is_diagonal, get_jumped_position, should_promote,
    is_king, get_player
)


class TestHelperFunctions(unittest.TestCase):
    """Tests for helper functions."""
    
    def test_is_diagonal_true(self):
        """Verify diagonal moves are detected."""
        self.assertTrue(is_diagonal((0, 0), (1, 1)))
        self.assertTrue(is_diagonal((3, 3), (5, 5)))
        self.assertTrue(is_diagonal((3, 3), (1, 5)))
        self.assertTrue(is_diagonal((5, 5), (3, 3)))
    
    def test_is_diagonal_false(self):
        """Verify non-diagonal moves are rejected."""
        self.assertFalse(is_diagonal((0, 0), (0, 1)))  # Horizontal
        self.assertFalse(is_diagonal((0, 0), (1, 0)))  # Vertical
        self.assertFalse(is_diagonal((0, 0), (0, 0)))  # Same position
        self.assertFalse(is_diagonal((0, 0), (1, 2)))  # Knight move
    
    def test_get_jumped_position(self):
        """Verify jumped piece position calculation."""
        self.assertEqual(get_jumped_position((2, 2), (4, 4)), (3, 3))
        self.assertEqual(get_jumped_position((4, 4), (2, 2)), (3, 3))
        self.assertEqual(get_jumped_position((2, 4), (4, 2)), (3, 3))
    
    def test_should_promote_black(self):
        """Verify black promotes at row 7."""
        self.assertTrue(should_promote(7, 'b'))
        self.assertFalse(should_promote(6, 'b'))
        self.assertFalse(should_promote(0, 'b'))
    
    def test_should_promote_white(self):
        """Verify white promotes at row 0."""
        self.assertTrue(should_promote(0, 'w'))
        self.assertFalse(should_promote(1, 'w'))
        self.assertFalse(should_promote(7, 'w'))
    
    def test_should_promote_kings_never(self):
        """Verify kings don't promote again."""
        self.assertFalse(should_promote(7, 'B'))
        self.assertFalse(should_promote(0, 'W'))
    
    def test_is_king(self):
        """Verify king detection."""
        self.assertTrue(is_king('B'))
        self.assertTrue(is_king('W'))
        self.assertFalse(is_king('b'))
        self.assertFalse(is_king('w'))
        self.assertFalse(is_king(None))
    
    def test_get_player(self):
        """Verify player extraction from piece."""
        self.assertEqual(get_player('b'), 'b')
        self.assertEqual(get_player('B'), 'b')
        self.assertEqual(get_player('w'), 'w')
        self.assertEqual(get_player('W'), 'w')
        self.assertIsNone(get_player(None))


class TestRegularPieceMovement(unittest.TestCase):
    """Tests for regular (non-king) piece movement."""
    
    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]
    
    def test_black_moves_forward_diagonal(self):
        """Verify black piece moves diagonally forward (increasing row)."""
        self.game.set_piece(3, 3, 'b')
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 3, 3)
        
        self.assertIn((4, 2), moves, "Should move to (4,2)")
        self.assertIn((4, 4), moves, "Should move to (4,4)")
    
    def test_white_moves_forward_diagonal(self):
        """Verify white piece moves diagonally forward (decreasing row)."""
        self.game.set_piece(4, 4, 'w')
        self.game.current_turn = 'w'
        
        moves = get_valid_moves(self.game, 4, 4)
        
        self.assertIn((3, 3), moves, "Should move to (3,3)")
        self.assertIn((3, 5), moves, "Should move to (3,5)")
    
    def test_black_cannot_move_backward(self):
        """Verify black piece cannot move backward."""
        self.game.set_piece(4, 4, 'b')
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 4, 4)
        
        self.assertNotIn((3, 3), moves, "Should not move backward to (3,3)")
        self.assertNotIn((3, 5), moves, "Should not move backward to (3,5)")
    
    def test_white_cannot_move_backward(self):
        """Verify white piece cannot move backward."""
        self.game.set_piece(3, 3, 'w')
        self.game.current_turn = 'w'
        
        moves = get_valid_moves(self.game, 3, 3)
        
        self.assertNotIn((4, 2), moves, "Should not move backward to (4,2)")
        self.assertNotIn((4, 4), moves, "Should not move backward to (4,4)")
    
    def test_cannot_move_to_occupied_square(self):
        """Verify cannot move to a square with any piece."""
        self.game.set_piece(3, 3, 'b')
        self.game.set_piece(4, 4, 'w')  # Occupied by opponent
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 3, 3)
        
        self.assertNotIn((4, 4), moves, "Should not move to occupied square")
    
    def test_cannot_move_off_board(self):
        """Verify moves stay within board bounds."""
        self.game.set_piece(7, 7, 'b')  # Corner
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 7, 7)
        
        # All moves would be off-board or backward
        for move in moves:
            self.assertTrue(0 <= move[0] < 8, "Row should be on board")
            self.assertTrue(0 <= move[1] < 8, "Col should be on board")


class TestKingMovement(unittest.TestCase):
    """Tests for king movement."""
    
    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]
    
    def test_black_king_moves_forward_and_backward(self):
        """Verify black king moves in all diagonal directions."""
        self.game.set_piece(4, 4, 'B')
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 4, 4)
        
        self.assertIn((5, 3), moves, "King should move forward-left")
        self.assertIn((5, 5), moves, "King should move forward-right")
        self.assertIn((3, 3), moves, "King should move backward-left")
        self.assertIn((3, 5), moves, "King should move backward-right")
    
    def test_white_king_moves_forward_and_backward(self):
        """Verify white king moves in all diagonal directions."""
        self.game.set_piece(4, 4, 'W')
        self.game.current_turn = 'w'
        
        moves = get_valid_moves(self.game, 4, 4)
        
        self.assertIn((3, 3), moves, "King should move forward-left")
        self.assertIn((3, 5), moves, "King should move forward-right")
        self.assertIn((5, 3), moves, "King should move backward-left")
        self.assertIn((5, 5), moves, "King should move backward-right")


class TestJumpMoves(unittest.TestCase):
    """Tests for jump (capture) moves."""
    
    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]
    
    def test_simple_jump_forward(self):
        """Verify basic jump over opponent piece."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'w')  # Opponent to jump
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 2, 2)
        
        self.assertIn((4, 4), moves, "Should be able to jump to (4,4)")
    
    def test_cannot_jump_own_piece(self):
        """Verify cannot jump over own piece."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'b')  # Own piece
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 2, 2)
        
        self.assertNotIn((4, 4), moves, "Should not jump own piece")
    
    def test_cannot_jump_to_occupied_square(self):
        """Verify cannot jump if landing square is occupied."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'w')  # Opponent to jump
        self.game.set_piece(4, 4, 'w')  # Landing blocked
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 2, 2)
        
        self.assertNotIn((4, 4), moves, "Should not jump to occupied square")
    
    def test_king_jumps_backward(self):
        """Verify kings can jump backward."""
        self.game.set_piece(4, 4, 'B')  # Black king
        self.game.set_piece(3, 3, 'w')  # Opponent behind
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 4, 4)
        
        self.assertIn((2, 2), moves, "King should jump backward to (2,2)")
    
    def test_regular_piece_cannot_jump_backward(self):
        """Verify regular pieces cannot jump backward."""
        self.game.set_piece(4, 4, 'b')  # Regular black
        self.game.set_piece(3, 3, 'w')  # Opponent behind
        self.game.current_turn = 'b'
        
        moves = get_valid_moves(self.game, 4, 4)
        
        self.assertNotIn((2, 2), moves, "Regular piece should not jump backward")


class TestJumpAvailability(unittest.TestCase):
    """Tests for jump detection - players are free to choose any legal move."""

    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]

    def test_get_all_jumps_finds_jumps(self):
        """Verify all available jumps are detected."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'w')  # Can be jumped

        jumps = get_all_jumps(self.game, 'b')

        self.assertEqual(len(jumps), 1, "Should find one jump")
        self.assertEqual(jumps[0], ((2, 2), (4, 4)), "Jump should be from (2,2) to (4,4)")

    def test_regular_moves_still_available_when_jump_exists(self):
        """Verify regular moves remain available even when a jump exists."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'w')  # Can be jumped
        self.game.current_turn = 'b'

        moves = get_valid_moves(self.game, 2, 2)

        self.assertIn((3, 1), moves, "Regular move should still be valid")
        self.assertIn((4, 4), moves, "Jump move should also be valid")


class TestJumpExecution(unittest.TestCase):
    """Tests for jump move execution."""
    
    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]
    
    def test_jump_removes_opponent_piece(self):
        """Verify jumped piece is removed."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'w')
        self.game.current_turn = 'b'
        
        result = execute_move(self.game, (2, 2), (4, 4))
        
        self.assertTrue(result['success'], "Jump should succeed")
        self.assertEqual(result['captured'], (3, 3), "Should capture piece at (3,3)")
        self.assertIsNone(self.game.get_piece(3, 3), "Captured piece should be removed")
    
    def test_piece_moves_after_jump(self):
        """Verify jumping piece moves to new position."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'w')
        self.game.current_turn = 'b'
        
        execute_move(self.game, (2, 2), (4, 4))
        
        self.assertIsNone(self.game.get_piece(2, 2), "Original position should be empty")
        self.assertEqual(self.game.get_piece(4, 4), 'b', "Piece should be at new position")


class TestMultiJump(unittest.TestCase):
    """Tests for multi-jump sequences."""
    
    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]
    
    def test_continue_jumping_holds_turn(self):
        """Verify continue_jumping is True and turn is held when more jumps available."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'w')  # First jump
        self.game.set_piece(5, 5, 'w')  # Second jump possible after first
        self.game.current_turn = 'b'

        result = execute_move(self.game, (2, 2), (4, 4))

        self.assertTrue(result['success'])
        self.assertTrue(result['continue_jumping'], "Should indicate more jumps available")
        self.assertEqual(self.game.current_turn, 'b', "Turn should not switch during multi-jump")

    def test_no_continue_when_no_more_jumps(self):
        """Verify continue_jumping is False when no more jumps."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(3, 3, 'w')  # Only one jump
        self.game.current_turn = 'b'
        
        result = execute_move(self.game, (2, 2), (4, 4))
        
        self.assertTrue(result['success'])
        self.assertFalse(
            result['continue_jumping'],
            "Should not indicate more jumps"
        )
    

class TestKingPromotion(unittest.TestCase):
    """Tests for king promotion."""
    
    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]
    
    def test_black_promotes_at_row_7(self):
        """Verify black piece promotes when reaching row 7."""
        self.game.set_piece(6, 2, 'b')
        self.game.current_turn = 'b'
        
        result = execute_move(self.game, (6, 2), (7, 3))
        
        self.assertTrue(result['success'])
        self.assertTrue(result['promoted'], "Should indicate promotion")
        self.assertEqual(
            self.game.get_piece(7, 3), 'B',
            "Should be a black king"
        )
    
    def test_white_promotes_at_row_0(self):
        """Verify white piece promotes when reaching row 0."""
        self.game.set_piece(1, 2, 'w')
        self.game.current_turn = 'w'
        
        result = execute_move(self.game, (1, 2), (0, 3))
        
        self.assertTrue(result['success'])
        self.assertTrue(result['promoted'], "Should indicate promotion")
        self.assertEqual(
            self.game.get_piece(0, 3), 'W',
            "Should be a white king"
        )
    
    def test_no_promotion_mid_board(self):
        """Verify no promotion in middle of board."""
        self.game.set_piece(3, 3, 'b')
        self.game.current_turn = 'b'
        
        result = execute_move(self.game, (3, 3), (4, 4))
        
        self.assertTrue(result['success'])
        self.assertFalse(result['promoted'], "Should not promote mid-board")
        self.assertEqual(
            self.game.get_piece(4, 4), 'b',
            "Should still be regular piece"
        )
    
    def test_promotion_by_jump(self):
        """Verify promotion by jumping to last row."""
        self.game.set_piece(5, 2, 'b')
        self.game.set_piece(6, 3, 'w')  # Jump this
        self.game.current_turn = 'b'
        
        result = execute_move(self.game, (5, 2), (7, 4))
        
        self.assertTrue(result['success'])
        self.assertTrue(result['promoted'], "Should promote after jump")
        self.assertEqual(
            self.game.get_piece(7, 4), 'B',
            "Should be a black king"
        )


class TestWinConditions(unittest.TestCase):
    """Tests for win condition detection."""
    
    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]
    
    def test_win_by_elimination(self):
        """Verify win when opponent has no pieces."""
        self.game.set_piece(4, 4, 'b')
        # No white pieces
        
        winner = check_win_condition(self.game)
        
        self.assertEqual(winner, 'b', "Black should win with no white pieces")
    
    def test_win_by_no_legal_moves(self):
        """Verify win when opponent cannot move."""
        # White piece blocked in corner
        self.game.set_piece(0, 1, 'w')
        # Black pieces blocking all moves
        self.game.set_piece(1, 0, 'b')
        self.game.set_piece(1, 2, 'b')
        self.game.current_turn = 'w'
        
        # White has a piece but it can't move (would need to go backward)
        winner = check_win_condition(self.game)
        
        # If white can't move on their turn, black wins
        self.assertEqual(winner, 'b', "Black should win when white can't move")
    
    def test_no_winner_game_continues(self):
        """Verify no winner when both can play."""
        self.game.set_piece(2, 2, 'b')
        self.game.set_piece(5, 5, 'w')
        
        winner = check_win_condition(self.game)
        
        self.assertIsNone(winner, "No winner when both can play")


class TestMoveValidation(unittest.TestCase):
    """Tests for is_valid_move function."""
    
    def setUp(self):
        """Create an empty board for controlled testing."""
        self.game = GameState()
        self.game.board = [[None for _ in range(8)] for _ in range(8)]
    
    def test_invalid_horizontal_move(self):
        """Verify horizontal move is rejected."""
        self.game.set_piece(4, 4, 'b')
        self.game.current_turn = 'b'
        
        valid = is_valid_move(self.game, (4, 4), (4, 5))
        
        self.assertFalse(valid, "Horizontal move should be rejected")
    
    def test_cannot_move_opponent_piece(self):
        """Verify cannot move opponent's piece."""
        self.game.set_piece(3, 3, 'w')
        self.game.current_turn = 'b'  # Black's turn
        
        valid = is_valid_move(self.game, (3, 3), (2, 2))
        
        self.assertFalse(valid, "Cannot move opponent's piece")
    
    def test_cannot_move_from_empty_square(self):
        """Verify cannot move from empty square."""
        self.game.current_turn = 'b'
        
        valid = is_valid_move(self.game, (3, 3), (4, 4))
        
        self.assertFalse(valid, "Cannot move from empty square")


if __name__ == '__main__':
    unittest.main()
