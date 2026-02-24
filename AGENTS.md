# AGENTS.md

## Cursor Cloud specific instructions

This is a Python-only academic project (CSC463) comparing AI-generated chess/checkers engines. There are no web services, databases, or containers.

### Dependency

The sole external dependency is `python-chess`. Install with `pip install python-chess`.

### Running tournaments

- **Checkers tournament:** `python3 checkers_tournament.py` — completes in under 1 second. All 4 engines use only the standard library.
- **Chess tournament:** `python3 chess_tournament.py` — runs 60 games with 5 rounds. Each chess game can take 30+ seconds due to AI search depth, so the full tournament takes several minutes. For quick verification, import the adapters and run a single game with `max_moves=30`.

### Gotchas

- The chess tournament script (`chess_tournament.py`) and `chess/chess_gemini.py` both require `python-chess`. All other scripts use only the standard library.
- Individual game scripts (e.g. `checkers/checkers_cursor.py`, `chess/chess_chatgpt.py`) are interactive terminal games expecting human input — they will block waiting for stdin if run directly. For automated testing, use the tournament scripts or import engines programmatically.
- Tournament scripts must be run from the workspace root (`/workspace/`) because they use `sys.path.insert` to find engine modules in `checkers/` and `chess/` subdirectories.
- There is no linting, type-checking, or automated test suite configured for this project.
