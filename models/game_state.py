"""
Game state management for checkers.
Handles board representation, piece tracking, and serialization.
"""


class GameState:
    """
    Represents the complete state of a checkers game.
    
    Board representation:
    - 8x8 2D array
    - None = empty square
    - 'b' = black piece
    - 'w' = white piece  
    - 'B' = black king
    - 'W' = white king
    
    Black starts at rows 0-2 (top), white at rows 5-7 (bottom).
    Black moves down (increasing row), white moves up (decreasing row).
    """
    
    def __init__(self):
        """Initialize a new game with standard starting position."""
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.current_turn = 'b'  # Black moves first
        self.game_over = False
        self.winner = None
        self.in_jump_sequence = False
        self.jump_piece = None  # Position of piece that must continue jumping
        
        # Place initial pieces on dark squares
        # Black pieces on rows 0-2, white pieces on rows 5-7
        # Only on dark squares (where (row + col) % 2 == 1)
        for row in range(8):
            for col in range(8):
                if (row + col) % 2 == 1:  # Dark square
                    if row < 3:
                        self.board[row][col] = 'b'
                    elif row > 4:
                        self.board[row][col] = 'w'
    
    def get_piece(self, row, col):
        """
        Get the piece at the specified position.
        
        Args:
            row: Row index (0-7)
            col: Column index (0-7)
        
        Returns:
            Piece character ('b', 'w', 'B', 'W') or None if empty
        """
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None
    
    def set_piece(self, row, col, piece):
        """
        Set a piece at the specified position.
        
        Args:
            row: Row index (0-7)
            col: Column index (0-7)
            piece: Piece character or None to clear
        """
        if 0 <= row < 8 and 0 <= col < 8:
            self.board[row][col] = piece
    
    def get_board(self):
        """
        Get the current board state.
        
        Returns:
            8x8 2D array representing the board
        """
        return self.board
    
    def count_pieces(self, player):
        """
        Count the number of pieces for a player.
        
        Args:
            player: 'b' for black, 'w' for white
        
        Returns:
            Number of pieces (including kings)
        """
        count = 0
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece:
                    if player == 'b' and piece in ('b', 'B'):
                        count += 1
                    elif player == 'w' and piece in ('w', 'W'):
                        count += 1
        return count
    
    def switch_turn(self):
        """Switch to the other player's turn."""
        self.current_turn = 'w' if self.current_turn == 'b' else 'b'
    
    def to_dict(self):
        """
        Serialize game state to dictionary for JSON storage.
        
        Returns:
            dict containing all game state
        """
        return {
            'board': self.board,
            'current_turn': self.current_turn,
            'game_over': self.game_over,
            'winner': self.winner,
            'black_pieces': self.count_pieces('b'),
            'white_pieces': self.count_pieces('w'),
            'in_jump_sequence': self.in_jump_sequence,
            'jump_piece': self.jump_piece
        }
    
    @classmethod
    def from_dict(cls, data):
        """
        Deserialize game state from dictionary.
        
        Args:
            data: dict from to_dict()
        
        Returns:
            GameState instance
        """
        game = cls.__new__(cls)
        game.board = data.get('board', [[None for _ in range(8)] for _ in range(8)])
        game.current_turn = data.get('current_turn', 'b')
        game.game_over = data.get('game_over', False)
        game.winner = data.get('winner', None)
        game.in_jump_sequence = data.get('in_jump_sequence', False)
        game.jump_piece = data.get('jump_piece', None)
        return game
