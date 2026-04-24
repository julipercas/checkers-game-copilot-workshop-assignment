"""
Move validation and execution for checkers.
Implements all game rules including king promotion.
"""


def get_valid_moves(game_state, row, col):
    """
    Get all valid moves for a piece at the given position.

    Returns all legal destinations: both regular diagonal moves and
    available jumps. Players are free to choose any legal move.

    Args:
        game_state: Current GameState
        row: Row of piece to move
        col: Column of piece to move

    Returns:
        List of (row, col) tuples representing valid destinations
    """
    piece = game_state.get_piece(row, col)
    if not piece:
        return []

    player = get_player(piece)

    # Check if it's this player's turn
    if player != game_state.current_turn:
        return []

    moves = []

    # Determine allowed move directions
    if is_king(piece):
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    elif player == 'b':
        # Black moves down (increasing row)
        directions = [(1, -1), (1, 1)]
    else:
        # White moves up (decreasing row)
        directions = [(-1, -1), (-1, 1)]

    for dr, dc in directions:
        to_row, to_col = row + dr, col + dc

        # Check bounds
        if not (0 <= to_row < 8 and 0 <= to_col < 8):
            continue

        # Check if square is empty (regular move)
        if game_state.get_piece(to_row, to_col) is None:
            moves.append((to_row, to_col))

    # Always include available jumps too
    moves.extend(get_jumps_for_piece(game_state, row, col))

    return moves


def get_all_jumps(game_state, player):
    """
    Find all available jump moves for a player.
    Used to enforce mandatory jump rule.
    
    Args:
        game_state: Current GameState
        player: 'b' or 'w'
    
    Returns:
        List of ((from_row, from_col), (to_row, to_col)) tuples
    """
    all_jumps = []
    
    for row in range(8):
        for col in range(8):
            piece = game_state.get_piece(row, col)
            if piece and get_player(piece) == player:
                jumps = get_jumps_for_piece(game_state, row, col)
                for to_pos in jumps:
                    all_jumps.append(((row, col), to_pos))
    
    return all_jumps


def get_jumps_for_piece(game_state, row, col):
    """
    Get available jumps for a specific piece.
    
    Args:
        game_state: Current GameState
        row: Row of piece
        col: Column of piece
    
    Returns:
        List of (to_row, to_col) tuples for valid jumps
    """
    piece = game_state.get_piece(row, col)
    if not piece:
        return []
    
    player = get_player(piece)
    jumps = []
    
    # Determine allowed jump directions
    if is_king(piece):
        directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    elif player == 'b':
        # Black moves down (increasing row)
        directions = [(1, -1), (1, 1)]
    else:
        # White moves up (decreasing row)
        directions = [(-1, -1), (-1, 1)]
    
    for dr, dc in directions:
        # Position of piece to jump over
        mid_row, mid_col = row + dr, col + dc
        # Landing position
        to_row, to_col = row + 2*dr, col + 2*dc
        
        # Check bounds
        if not (0 <= to_row < 8 and 0 <= to_col < 8):
            continue
        
        # Check if there's an opponent piece to jump
        mid_piece = game_state.get_piece(mid_row, mid_col)
        if not mid_piece:
            continue
        
        mid_player = get_player(mid_piece)
        if mid_player == player:
            continue  # Can't jump own piece
        
        # Check if landing square is empty
        if game_state.get_piece(to_row, to_col) is not None:
            continue
        
        jumps.append((to_row, to_col))
    
    return jumps


def is_valid_move(game_state, from_pos, to_pos):
    """
    Check if a move is valid.
    
    Args:
        game_state: Current GameState
        from_pos: (row, col) of piece to move
        to_pos: (row, col) of destination
    
    Returns:
        True if move is valid, False otherwise
    """
    from_row, from_col = from_pos
    to_row, to_col = to_pos
    
    # Check bounds
    if not (0 <= from_row < 8 and 0 <= from_col < 8):
        return False
    if not (0 <= to_row < 8 and 0 <= to_col < 8):
        return False
    
    # Get valid moves for the piece
    valid_moves = get_valid_moves(game_state, from_row, from_col)
    
    return (to_row, to_col) in valid_moves


def execute_move(game_state, from_pos, to_pos):
    """
    Execute a move and update game state.
    Handles captures, king promotion, and multi-jump detection.
    
    Args:
        game_state: Current GameState (modified in place)
        from_pos: (row, col) of piece to move
        to_pos: (row, col) of destination
    
    Returns:
        dict with:
            - success: bool
            - captured: (row, col) of captured piece or None
            - promoted: bool if piece became king
            - continue_jumping: bool if more jumps available
    """
    from_row, from_col = from_pos
    to_row, to_col = to_pos
    
    result = {
        'success': False,
        'captured': None,
        'promoted': False,
        'continue_jumping': False
    }
    
    # Validate the move
    if not is_valid_move(game_state, from_pos, to_pos):
        return result
    
    piece = game_state.get_piece(from_row, from_col)
    if not piece:
        return result
    
    # Determine if this is a jump (2 squares diagonal)
    row_diff = abs(to_row - from_row)
    is_jump = row_diff == 2
    
    # Handle capture
    if is_jump:
        jumped_pos = get_jumped_position(from_pos, to_pos)
        game_state.set_piece(jumped_pos[0], jumped_pos[1], None)
        result['captured'] = jumped_pos
    
    # Move the piece
    game_state.set_piece(from_row, from_col, None)
    
    # Check for promotion
    if should_promote(to_row, piece):
        piece = piece.upper()  # Promote to king
        result['promoted'] = True
    
    game_state.set_piece(to_row, to_col, piece)
    
    result['success'] = True
    
    # Check for multi-jump
    if is_jump:
        more_jumps = get_jumps_for_piece(game_state, to_row, to_col)
        if more_jumps:
            result['continue_jumping'] = True
            game_state.in_jump_sequence = True
            game_state.jump_piece = (to_row, to_col)
            # Don't switch turn during multi-jump
            return result
    
    # End turn
    game_state.in_jump_sequence = False
    game_state.jump_piece = None
    game_state.switch_turn()
    
    return result


def check_win_condition(game_state):
    """
    Check if the game has ended.
    
    Args:
        game_state: Current GameState
    
    Returns:
        'b' if black wins, 'w' if white wins, None if game continues
    """
    black_pieces = game_state.count_pieces('b')
    white_pieces = game_state.count_pieces('w')
    
    # Win by elimination
    if black_pieces == 0:
        return 'w'
    if white_pieces == 0:
        return 'b'
    
    # Win by no legal moves - check if current player can move
    current_player = game_state.current_turn
    
    # Check if any piece can move
    for row in range(8):
        for col in range(8):
            piece = game_state.get_piece(row, col)
            if piece and get_player(piece) == current_player:
                moves = get_valid_moves(game_state, row, col)
                if moves:
                    return None  # Game continues
    
    # Current player has no moves - opponent wins
    return 'w' if current_player == 'b' else 'b'


def is_diagonal(from_pos, to_pos):
    """
    Check if a move is diagonal.
    
    Args:
        from_pos: (row, col) starting position
        to_pos: (row, col) ending position
    
    Returns:
        True if move is diagonal
    """
    row_diff = abs(to_pos[0] - from_pos[0])
    col_diff = abs(to_pos[1] - from_pos[1])
    return row_diff == col_diff and row_diff > 0


def get_jumped_position(from_pos, to_pos):
    """
    Get the position of a jumped piece.
    
    Args:
        from_pos: (row, col) starting position
        to_pos: (row, col) ending position (must be 2 squares away)
    
    Returns:
        (row, col) of jumped piece
    """
    return (
        (from_pos[0] + to_pos[0]) // 2,
        (from_pos[1] + to_pos[1]) // 2
    )


def should_promote(row, piece):
    """
    Check if a piece should be promoted to king.
    
    Args:
        row: Row the piece landed on
        piece: The piece character ('b' or 'w')
    
    Returns:
        True if piece should be promoted
    """
    # Black pieces promote at row 7, white at row 0
    # Kings don't promote again
    if piece == 'b' and row == 7:
        return True
    if piece == 'w' and row == 0:
        return True
    return False


def is_king(piece):
    """Check if a piece is a king."""
    return piece in ('B', 'W')


def get_player(piece):
    """Get the player ('b' or 'w') for a piece."""
    if piece in ('b', 'B'):
        return 'b'
    elif piece in ('w', 'W'):
        return 'w'
    return None
