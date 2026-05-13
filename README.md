# Checkers

A browser-based checkers game built with a Python/Flask backend, vanilla JavaScript frontend, and SQLite for game state persistence.

## How It Was Built

This project was developed using a **test-driven development (TDD)** approach with the following stack chosen for minimal dependencies and maximum simplicity:

- **Backend:** Python + Flask — handles game rules, move validation, and REST API routes
- **Frontend:** Vanilla JavaScript + HTML/CSS — no frameworks or build tools required
- **Storage:** SQLite via Python's built-in `sqlite3` module — single-file database, zero configuration

The codebase is structured as a modular backend with a simple frontend:

```
game/
├── server.py              # Flask app and API routes
├── models/
│   ├── game_state.py      # Board representation and serialization
│   ├── moves.py           # Move validation, jumps, king promotion, win detection
│   └── database.py        # SQLite persistence (auto-save on every move)
├── static/
│   ├── js/                # Game logic, UI rendering, API client
│   └── css/               # Board and piece styling
├── templates/
│   ├── index.html         # Main game page
│   └── tests.html         # Frontend test runner page
└── tests/                 # Python unit and integration tests
```

Game state is auto-saved to `game.db` after every move and restored when you reopen the page.

## Running Locally

**Requirements:** Python 3.10+

```bash
# 1. Clone or navigate to the project folder
cd game

# 2. Create and activate a virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
python3 server.py
```

Then open **http://localhost:5000** in your browser.

## Running Tests

```bash
# Run all backend tests
python3 tests/run_all_tests.py

# Run a specific test file
python3 -m unittest tests.test_moves

# Frontend tests (requires the server to be running)
# Open http://localhost:5000/tests in your browser
```

## Game Rules

- Two players take turns moving pieces diagonally on dark squares
- Black moves first (down the board), white moves up
- Jump over an opponent's piece to capture it — multiple jumps are allowed in one turn
- A piece reaching the opposite end of the board is crowned a **King** and can move in all four diagonal directions
- The game ends when one player has no pieces left or no legal moves remaining
