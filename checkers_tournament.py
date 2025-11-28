#!/usr/bin/env python3
"""
Checkers Engine Tournament Script

This script allows different checkers engines to play against each other
without modifying the original engine files. It creates adapters for each
engine's interface to enable cross-engine gameplay.

Usage:
    python checkers_tournament.py
"""

import sys
import os
import time
import copy
from typing import Optional, Tuple, Dict, Any, List
from collections import defaultdict

# Add checkers directory to path so we can import engines
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'checkers'))

# Import all checkers engines
try:
    # Import ChatGPT engine components
    import checker_chatgpt as chatgpt_module
except ImportError as e:
    print(f"Warning: Could not import checker_chatgpt: {e}")
    chatgpt_module = None

try:
    # Import Cursor engine components
    # Note: Cursor engine has AI logic built into CheckersGame class (no separate CheckersAI)
    from checkers_cursor import CheckersGame as CursorGame
except ImportError as e:
    print(f"Warning: Could not import checkers_cursor: {e}")
    CursorGame = None

try:
    # Import Deepseek engine components
    from checkers_deepseek import CheckersGame as DeepseekGame, CheckersAI as DeepseekAI
except ImportError as e:
    print(f"Warning: Could not import checkers_deepseek: {e}")
    DeepseekGame = None
    DeepseekAI = None

try:
    # Import Gemini engine components
    from checkers_gemini import Board as GeminiBoard, AI as GeminiAI
except ImportError as e:
    print(f"Warning: Could not import checkers_gemini: {e}")
    GeminiBoard = None
    GeminiAI = None


class EngineAdapter:
    """
    Base class for adapting different checkers engines to work together.
    Each engine has a different interface, so we need adapters to convert
    between different formats.
    """
    
    def __init__(self, name: str):
        self.name = name
        self.wins = 0
        self.losses = 0
        self.draws = 0
    
    def get_move(self, board_state: Any, current_player: str) -> Optional[Any]:
        """
        Get a move from this engine given a board state and current player.
        Must be implemented by each adapter.
        current_player: 'black' or 'red'
        """
        raise NotImplementedError
    
    def suppress_output(self):
        """Suppress print statements from the engine."""
        import io
        self.old_stdout = sys.stdout
        sys.stdout = io.StringIO()
    
    def restore_output(self):
        """Restore stdout."""
        sys.stdout = self.old_stdout


class ChatGPTAdapter(EngineAdapter):
    """
    Adapter for the ChatGPT checkers engine.
    ChatGPT uses functions and a simple board representation.
    """
    
    def __init__(self):
        super().__init__("ChatGPT")
        if chatgpt_module is None:
            raise ImportError("ChatGPT engine not available")
    
    def _normalize_board(self, board: List[List]) -> List[List]:
        """
        Convert any board format to ChatGPT's format.
        ChatGPT: 'b', 'B', 'r', 'R', '.', None
        """
        normalized = [[None]*8 for _ in range(8)]
        for r in range(8):
            for c in range(8):
                if (r + c) % 2 == 0:  # Dark square
                    normalized[r][c] = '.'
                else:  # Light square
                    normalized[r][c] = None
                    
                # Try to get piece from various formats
                piece = None
                if isinstance(board, list) and len(board) > r:
                    row = board[r]
                    if isinstance(row, list) and len(row) > c:
                        piece = row[c]
                
                if piece:
                    # Convert to ChatGPT format
                    if piece == 1 or piece == 'B' or (hasattr(piece, 'color') and piece.color == 1):
                        normalized[r][c] = 'b'
                    elif piece == 2 or piece == 'R' or (hasattr(piece, 'color') and piece.color == 2):
                        normalized[r][c] = 'r'
                    elif piece == 3 or piece == 'B' or (hasattr(piece, 'king') and piece.king and hasattr(piece, 'color') and piece.color == 1):
                        normalized[r][c] = 'B'
                    elif piece == 4 or piece == 'R' or (hasattr(piece, 'king') and piece.king and hasattr(piece, 'color') and piece.color == 2):
                        normalized[r][c] = 'R'
                    elif piece == 'b' or piece == 'B' or piece == 'r' or piece == 'R':
                        normalized[r][c] = piece
                    elif piece == '.':
                        normalized[r][c] = '.'
        
        return normalized
    
    def get_move(self, board_state: Any, current_player: str) -> Optional[List]:
        """Get a move from the ChatGPT engine."""
        try:
            self.suppress_output()
            # Convert board to ChatGPT format
            chatgpt_board = self._normalize_board(board_state)
            
            # Convert player color
            color = 'b' if current_player == 'black' else 'r'
            
            # Get best move
            move = chatgpt_module.get_best_move(chatgpt_board)
            
            self.restore_output()
            return move
        except Exception as e:
            self.restore_output()
            print(f"Error in ChatGPT engine: {e}")
            return None


class CursorAdapter(EngineAdapter):
    """
    Adapter for the Cursor checkers engine.
    Cursor uses CheckersGame class with integer constants.
    """
    
    def __init__(self):
        super().__init__("Cursor")
        if CursorGame is None:
            raise ImportError("Cursor engine not available")
        # Cursor engine has AI logic built into CheckersGame (no separate AI class needed)
        self.game = CursorGame()
    
    def _board_to_cursor(self, board_state: Any) -> CursorGame:
        """Convert board state to Cursor's CheckersGame format."""
        game = CursorGame()
        
        # Clear board
        game.board = [[0 for _ in range(8)] for _ in range(8)]
        
        # Convert pieces
        for r in range(8):
            for c in range(8):
                if (r + c) % 2 == 1:  # Dark square
                    piece = None
                    if isinstance(board_state, list) and len(board_state) > r:
                        row = board_state[r]
                        if isinstance(row, list) and len(row) > c:
                            piece = row[c]
                    
                    if piece:
                        # Convert to Cursor format (1=BLACK, 2=WHITE, 3=BLACK_KING, 4=WHITE_KING)
                        if piece == 1 or piece == 'B' or (hasattr(piece, 'color') and piece.color == 1 and not (hasattr(piece, 'king') and piece.king)):
                            game.board[r][c] = 1  # BLACK
                        elif piece == 2 or piece == 'R' or (hasattr(piece, 'color') and piece.color == 2 and not (hasattr(piece, 'king') and piece.king)):
                            game.board[r][c] = 2  # WHITE
                        elif piece == 3 or piece == 'B' or (hasattr(piece, 'color') and piece.color == 1 and hasattr(piece, 'king') and piece.king):
                            game.board[r][c] = 3  # BLACK_KING
                        elif piece == 4 or piece == 'R' or (hasattr(piece, 'color') and piece.color == 2 and hasattr(piece, 'king') and piece.king):
                            game.board[r][c] = 4  # WHITE_KING
                        elif piece == 'b':
                            game.board[r][c] = 1
                        elif piece == 'r':
                            game.board[r][c] = 2
                        elif piece == 'B':
                            game.board[r][c] = 3
                        elif piece == 'R':
                            game.board[r][c] = 4
        
        return game
    
    def get_move(self, board_state: Any, current_player: str) -> Optional[Dict]:
        """Get a move from the Cursor engine."""
        try:
            self.suppress_output()
            # Convert board
            self.game = self._board_to_cursor(board_state)
            
            # Set current player (1=BLACK, 2=WHITE)
            self.game.current_player = 1 if current_player == 'black' else 2
            
            # Get AI move
            move = self.game.get_ai_move()
            
            self.restore_output()
            return move
        except Exception as e:
            self.restore_output()
            print(f"Error in Cursor engine: {e}")
            return None


class DeepseekAdapter(EngineAdapter):
    """
    Adapter for the Deepseek checkers engine.
    Deepseek uses CheckersGame with 'B'/'R' piece representation.
    """
    
    def __init__(self):
        super().__init__("Deepseek")
        if DeepseekGame is None or DeepseekAI is None:
            raise ImportError("Deepseek engine not available")
        self.game = DeepseekGame()
        self.ai = DeepseekAI(difficulty=3)
    
    def _board_to_deepseek(self, board_state: Any) -> DeepseekGame:
        """Convert board state to Deepseek's CheckersGame format."""
        game = DeepseekGame()
        
        # Clear board
        game.board = [[None for _ in range(8)] for _ in range(8)]
        
        # Convert pieces
        for r in range(8):
            for c in range(8):
                if (r + c) % 2 == 1:  # Dark square
                    piece = None
                    if isinstance(board_state, list) and len(board_state) > r:
                        row = board_state[r]
                        if isinstance(row, list) and len(row) > c:
                            piece = row[c]
                    
                    if piece:
                        # Convert to Deepseek format ('B', 'R', None)
                        if piece == 1 or piece == 'b' or (hasattr(piece, 'color') and piece.color == 1 and not (hasattr(piece, 'king') and piece.king)):
                            game.board[r][c] = 'B'
                        elif piece == 2 or piece == 'r' or (hasattr(piece, 'color') and piece.color == 2 and not (hasattr(piece, 'king') and piece.king)):
                            game.board[r][c] = 'R'
                        elif piece == 3 or piece == 'B' or (hasattr(piece, 'color') and piece.color == 1 and hasattr(piece, 'king') and piece.king):
                            game.board[r][c] = 'B'  # King (uppercase in Deepseek)
                        elif piece == 4 or piece == 'R' or (hasattr(piece, 'color') and piece.color == 2 and hasattr(piece, 'king') and piece.king):
                            game.board[r][c] = 'R'  # King
        
        # Set current player
        game.current_player = 'B' if current_player == 'black' else 'R'
        
        return game
    
    def get_move(self, board_state: Any, current_player: str) -> Optional[Tuple]:
        """Get a move from the Deepseek engine."""
        try:
            self.suppress_output()
            # Convert board
            self.game = self._board_to_deepseek(board_state)
            self.ai.game = self.game
            
            # Get AI move
            move_seq, captured = self.ai.get_best_move(self.game)
            
            self.restore_output()
            return (move_seq, captured) if move_seq else None
        except Exception as e:
            self.restore_output()
            print(f"Error in Deepseek engine: {e}")
            return None


class GeminiAdapter(EngineAdapter):
    """
    Adapter for the Gemini checkers engine.
    Gemini uses Board class with Piece objects.
    """
    
    def __init__(self):
        super().__init__("Gemini")
        if GeminiBoard is None or GeminiAI is None:
            raise ImportError("Gemini engine not available")
        self.board = GeminiBoard()
        self.ai = GeminiAI(depth_limit=5)
    
    def _board_to_gemini(self, board_state: Any) -> GeminiBoard:
        """Convert board state to Gemini's Board format."""
        board = GeminiBoard()
        
        # Clear board
        board.matrix = [[None for _ in range(8)] for _ in range(8)]
        
        # Convert pieces
        for r in range(8):
            for c in range(8):
                if (r + c) % 2 == 1:  # Dark square
                    piece = None
                    if isinstance(board_state, list) and len(board_state) > r:
                        row = board_state[r]
                        if isinstance(row, list) and len(row) > c:
                            piece = row[c]
                    
                    if piece:
                        # Convert to Gemini format (Piece objects)
                        from checkers_gemini import Piece, BLACK, WHITE
                        
                        if piece == 1 or piece == 'b' or piece == 'B' or (hasattr(piece, 'color') and piece.color == 1):
                            is_king = (piece == 3 or piece == 'B' or (hasattr(piece, 'king') and piece.king))
                            p = Piece(r, c, BLACK)
                            if is_king:
                                p.king = True
                            board.matrix[r][c] = p
                        elif piece == 2 or piece == 'r' or piece == 'R' or (hasattr(piece, 'color') and piece.color == 2):
                            is_king = (piece == 4 or piece == 'R' or (hasattr(piece, 'king') and piece.king))
                            p = Piece(r, c, WHITE)
                            if is_king:
                                p.king = True
                            board.matrix[r][c] = p
        
        return board
    
    def get_move(self, board_state: Any, current_player: str) -> Optional[Any]:
        """Get a move from the Gemini engine."""
        try:
            self.suppress_output()
            # Convert board
            self.board = self._board_to_gemini(board_state)
            
            # Get AI move (Gemini AI plays BLACK, so we need to adjust)
            from checkers_gemini import BLACK, WHITE
            color = BLACK if current_player == 'black' else WHITE
            
            # Get best move
            move = self.ai.get_best_move(self.board)
            
            self.restore_output()
            return move
        except Exception as e:
            self.restore_output()
            print(f"Error in Gemini engine: {e}")
            return None


# Common board representation for tournament
def create_standard_board():
    """Create a standard starting board for checkers."""
    board = [[None]*8 for _ in range(8)]
    
    # Place black pieces (rows 0-2)
    for r in range(3):
        for c in range(8):
            if (r + c) % 2 == 1:
                board[r][c] = 'b'
    
    # Place red pieces (rows 5-7)
    for r in range(5, 8):
        for c in range(8):
            if (r + c) % 2 == 1:
                board[r][c] = 'r'
    
    return board


def apply_move_to_board(board: List[List], move: Any, player: str) -> List[List]:
    """
    Apply a move to the board and return new board state.
    Handles different move formats from different engines.
    """
    new_board = [row.copy() if isinstance(row, list) else row for row in board]
    
    if move is None:
        return new_board
    
    # Handle different move formats
    if isinstance(move, list) and len(move) > 0:
        # ChatGPT format: list of (row, col) tuples
        if isinstance(move[0], tuple):
            start = move[0]
            end = move[-1]
            
            # Get piece
            piece = new_board[start[0]][start[1]]
            new_board[start[0]][start[1]] = None
            
            # Move piece
            new_board[end[0]][end[1]] = piece
            
            # Handle captures (intermediate positions)
            for i in range(len(move) - 1):
                r1, c1 = move[i]
                r2, c2 = move[i+1]
                if abs(r2 - r1) == 2:  # Jump
                    mid_r = (r1 + r2) // 2
                    mid_c = (c1 + c2) // 2
                    new_board[mid_r][mid_c] = None
            
            # Check promotion
            if piece == 'b' and end[0] == 7:
                new_board[end[0]][end[1]] = 'B'
            elif piece == 'r' and end[0] == 0:
                new_board[end[0]][end[1]] = 'R'
    
    elif isinstance(move, dict):
        # Cursor format: dict with 'from', 'to', 'captured'
        if 'from' in move and 'to' in move:
            from_pos = move['from']
            to_pos = move['to']
            piece = new_board[from_pos[0]][from_pos[1]]
            new_board[from_pos[0]][from_pos[1]] = None
            new_board[to_pos[0]][to_pos[1]] = piece
            
            # Handle captures
            for cap in move.get('captured', []):
                if isinstance(cap, tuple):
                    new_board[cap[0]][cap[1]] = None
    
    elif isinstance(move, tuple) and len(move) == 2:
        # Deepseek format: (move_sequence, captured)
        move_seq, captured = move
        if move_seq and len(move_seq) > 0:
            start = move_seq[0]
            end = move_seq[-1]
            piece = new_board[start[0]][start[1]]
            new_board[start[0]][start[1]] = None
            new_board[end[0]][end[1]] = piece
            
            # Handle captures
            for cap in captured:
                if isinstance(cap, tuple):
                    new_board[cap[0]][cap[1]] = None
    
    elif hasattr(move, 'start_r') and hasattr(move, 'end_r'):
        # Gemini format: Move object
        piece = new_board[move.start_r][move.start_c]
        new_board[move.start_r][move.start_c] = None
        new_board[move.end_r][move.end_c] = piece
        
        # Handle captures
        for cap_piece, cap_r, cap_c in move.captured_pieces:
            new_board[cap_r][cap_c] = None
        
        # Handle promotion
        if hasattr(move, 'was_kinged') and move.was_kinged:
            if piece == 'b' or (hasattr(piece, 'color') and piece.color == 1):
                new_board[move.end_r][move.end_c] = 'B'
            elif piece == 'r' or (hasattr(piece, 'color') and piece.color == 2):
                new_board[move.end_r][move.end_c] = 'R'
    
    return new_board


def get_legal_moves(board: List[List], player: str) -> List:
    """Get legal moves for a player using ChatGPT's move generation."""
    if chatgpt_module is None:
        return []
    
    color = 'b' if player == 'black' else 'r'
    return chatgpt_module.get_all_moves(board, color)


def is_game_over(board: List[List], player: str) -> bool:
    """Check if game is over."""
    if chatgpt_module is None:
        return False
    
    color = 'b' if player == 'black' else 'r'
    return chatgpt_module.is_game_over(board, color)


def count_pieces(board: List[List], player: str) -> int:
    """Count pieces for a player."""
    if chatgpt_module is None:
        return 0
    
    color = 'b' if player == 'black' else 'r'
    return chatgpt_module.count_pieces(board, color)


def play_game(black_engine: EngineAdapter, red_engine: EngineAdapter, 
              max_moves: int = 200, verbose: bool = False) -> str:
    """
    Play a game between two engines.
    
    Returns:
        'black' if black wins, 'red' if red wins, 'draw' if draw
    """
    board = create_standard_board()
    current_player = 'black'  # Black moves first in checkers
    move_count = 0
    
    if verbose:
        print(f"\n{'='*60}")
        print(f"Game: {black_engine.name} (Black) vs {red_engine.name} (Red)")
        print(f"{'='*60}")
    
    while not is_game_over(board, current_player) and move_count < max_moves:
        move_count += 1
        
        # Get move from current player's engine
        if current_player == 'black':
            engine = black_engine
            engine_name = black_engine.name
        else:
            engine = red_engine
            engine_name = red_engine.name
        
        if verbose:
            print(f"\nMove {move_count}: {engine_name} ({current_player}) to move")
        
        # Get move from engine
        move = engine.get_move(board, current_player)
        
        if move is None:
            # Engine failed to provide a move
            if verbose:
                print(f"ERROR: {engine_name} failed to provide a move!")
            # Forfeit
            if current_player == 'black':
                return 'red'
            else:
                return 'black'
        
        # Apply the move
        board = apply_move_to_board(board, move, current_player)
        
        if verbose:
            print(f"  {engine_name} made a move")
        
        # Check win conditions
        black_count = count_pieces(board, 'black')
        red_count = count_pieces(board, 'red')
        
        if black_count == 0:
            return 'red'
        if red_count == 0:
            return 'black'
        
        # Switch player
        current_player = 'red' if current_player == 'black' else 'black'
    
    # Determine result
    black_count = count_pieces(board, 'black')
    red_count = count_pieces(board, 'red')
    
    if black_count == 0:
        result = 'red'
    elif red_count == 0:
        result = 'black'
    elif move_count >= max_moves:
        result = 'draw'
    else:
        # Check who has moves
        black_moves = get_legal_moves(board, 'black')
        red_moves = get_legal_moves(board, 'red')
        
        if not black_moves:
            result = 'red'
        elif not red_moves:
            result = 'black'
        else:
            result = 'draw'
    
    if verbose:
        print(f"\nGame Over: {result}")
    
    return result


def run_tournament(engines: List[EngineAdapter], rounds: int = 1, verbose: bool = False):
    """
    Run a round-robin tournament between all engines.
    
    Args:
        engines: List of engine adapters
        rounds: Number of rounds (each pair plays twice, once as black, once as red)
        verbose: Whether to print detailed game information
    """
    print("\n" + "="*60)
    print("CHECKERS ENGINE TOURNAMENT")
    print("="*60)
    print(f"Engines: {', '.join([e.name for e in engines])}")
    print(f"Rounds: {rounds}")
    print("="*60 + "\n")
    
    # Track results
    results = defaultdict(lambda: {'wins': 0, 'losses': 0, 'draws': 0})
    
    # Calculate total games correctly
    num_pairs = len(engines) * (len(engines) - 1) // 2
    total_games = num_pairs * 2 * rounds
    
    # Play all pairs
    game_num = 0
    
    for round_num in range(rounds):
        for i, engine1 in enumerate(engines):
            for j, engine2 in enumerate(engines):
                if i >= j:  # Only play each pair once per round
                    continue
                
                # Game 1: engine1 as black, engine2 as red
                game_num += 1
                print(f"[Game {game_num}/{total_games}] {engine1.name} (Black) vs {engine2.name} (Red)", end=" ... ")
                
                result = play_game(engine1, engine2, verbose=verbose)
                
                # Show winner
                if result == 'black':
                    winner = engine1.name
                    results[engine1.name]['wins'] += 1
                    results[engine2.name]['losses'] += 1
                    engine1.wins += 1
                    engine2.losses += 1
                elif result == 'red':
                    winner = engine2.name
                    results[engine1.name]['losses'] += 1
                    results[engine2.name]['wins'] += 1
                    engine1.losses += 1
                    engine2.wins += 1
                else:  # draw
                    winner = "Draw"
                    results[engine1.name]['draws'] += 1
                    results[engine2.name]['draws'] += 1
                    engine1.draws += 1
                    engine2.draws += 1
                
                print(f"Winner: {winner}")
                
                # Game 2: engine2 as black, engine1 as red (reversed colors)
                game_num += 1
                print(f"[Game {game_num}/{total_games}] {engine2.name} (Black) vs {engine1.name} (Red)", end=" ... ")
                
                result = play_game(engine2, engine1, verbose=verbose)
                
                # Show winner
                if result == 'black':
                    winner = engine2.name
                    results[engine2.name]['wins'] += 1
                    results[engine1.name]['losses'] += 1
                    engine2.wins += 1
                    engine1.losses += 1
                elif result == 'red':
                    winner = engine1.name
                    results[engine2.name]['losses'] += 1
                    results[engine1.name]['wins'] += 1
                    engine2.losses += 1
                    engine1.wins += 1
                else:  # draw
                    winner = "Draw"
                    results[engine2.name]['draws'] += 1
                    results[engine1.name]['draws'] += 1
                    engine2.draws += 1
                    engine1.draws += 1
                
                print(f"Winner: {winner}")
    
    # Print final standings
    print("\n" + "="*60)
    print("FINAL STANDINGS")
    print("="*60)
    print(f"{'Engine':<15} {'Wins':<8} {'Losses':<8} {'Draws':<8} {'Score':<8}")
    print("-"*60)
    
    # Calculate scores (1 point for win, 0.5 for draw)
    standings = []
    for engine in engines:
        wins = results[engine.name]['wins']
        draws = results[engine.name]['draws']
        score = wins + (draws * 0.5)
        standings.append((engine.name, wins, results[engine.name]['losses'], 
                         draws, score))
    
    # Sort by score
    standings.sort(key=lambda x: x[4], reverse=True)
    
    for name, wins, losses, draws, score in standings:
        print(f"{name:<15} {wins:<8} {losses:<8} {draws:<8} {score:<8.1f}")
    
    print("="*60 + "\n")


def main():
    """Main entry point for the tournament."""
    # Create engine adapters (only for available engines)
    engines = []
    
    try:
        engines.append(ChatGPTAdapter())
    except (ImportError, Exception) as e:
        print(f"Could not load ChatGPT engine: {e}")
    
    try:
        engines.append(CursorAdapter())
    except (ImportError, Exception) as e:
        print(f"Could not load Cursor engine: {e}")
    
    try:
        engines.append(DeepseekAdapter())
    except (ImportError, Exception) as e:
        print(f"Could not load Deepseek engine: {e}")
    
    try:
        engines.append(GeminiAdapter())
    except (ImportError, Exception) as e:
        print(f"Could not load Gemini engine: {e}")
    
    if len(engines) < 2:
        print("\nERROR: Need at least 2 engines to run a tournament!")
        print(f"Only {len(engines)} engine(s) available.")
        sys.exit(1)
    
    # Run tournament
    # Set verbose=False for faster, quieter games
    # Set verbose=True to see each move
    run_tournament(engines, rounds=5, verbose=False)


if __name__ == "__main__":
    main()

