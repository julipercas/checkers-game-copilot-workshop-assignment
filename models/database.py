"""
Database layer for checkers game using SQLite.
Handles game state persistence with auto-save functionality.
"""

import sqlite3
import json
from contextlib import contextmanager
from datetime import datetime

# Default database path
DATABASE_PATH = 'game.db'


@contextmanager
def get_connection(db_path=None):
    """Context manager for database connections."""
    path = db_path or DATABASE_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path=None):
    """
    Initialize the database with required tables.
    Creates the games table if it doesn't exist.
    """
    with get_connection(db_path) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                board_state TEXT NOT NULL,
                current_turn TEXT NOT NULL,
                black_pieces INTEGER NOT NULL,
                white_pieces INTEGER NOT NULL,
                game_over INTEGER NOT NULL DEFAULT 0,
                winner TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        conn.commit()


def save_game(game_state, db_path=None):
    """
    Save or update the current game state to database.
    Uses upsert logic - inserts if no game exists, updates otherwise.
    
    Args:
        game_state: GameState object to persist
        db_path: Optional database path (for testing)
    
    Returns:
        The game ID
    """
    data = game_state.to_dict()
    now = datetime.now().isoformat()
    
    with get_connection(db_path) as conn:
        # Check if a game already exists
        cursor = conn.execute('SELECT id FROM games ORDER BY id DESC LIMIT 1')
        existing = cursor.fetchone()
        
        if existing:
            # Update existing game
            conn.execute('''
                UPDATE games SET
                    board_state = ?,
                    current_turn = ?,
                    black_pieces = ?,
                    white_pieces = ?,
                    game_over = ?,
                    winner = ?,
                    updated_at = ?
                WHERE id = ?
            ''', (
                json.dumps(data['board']),
                data['current_turn'],
                data['black_pieces'],
                data['white_pieces'],
                1 if data['game_over'] else 0,
                data['winner'],
                now,
                existing['id']
            ))
            conn.commit()
            return existing['id']
        else:
            # Insert new game
            cursor = conn.execute('''
                INSERT INTO games (board_state, current_turn, black_pieces, white_pieces, game_over, winner, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                json.dumps(data['board']),
                data['current_turn'],
                data['black_pieces'],
                data['white_pieces'],
                1 if data['game_over'] else 0,
                data['winner'],
                now,
                now
            ))
            conn.commit()
            return cursor.lastrowid


def load_game(db_path=None):
    """
    Load the most recent game state from database.
    
    Args:
        db_path: Optional database path (for testing)
    
    Returns:
        dict with game data, or None if no game exists
    """
    with get_connection(db_path) as conn:
        cursor = conn.execute('''
            SELECT * FROM games ORDER BY id DESC LIMIT 1
        ''')
        row = cursor.fetchone()
        
        if not row:
            return None
        
        return {
            'board': json.loads(row['board_state']),
            'current_turn': row['current_turn'],
            'black_pieces': row['black_pieces'],
            'white_pieces': row['white_pieces'],
            'game_over': bool(row['game_over']),
            'winner': row['winner']
        }


def delete_all_games(db_path=None):
    """
    Delete all games from database (for testing).
    
    Args:
        db_path: Optional database path (for testing)
    """
    with get_connection(db_path) as conn:
        conn.execute('DELETE FROM games')
        conn.commit()
