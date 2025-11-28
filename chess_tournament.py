#!/usr/bin/env python3
"""
Chess Engine Tournament Script

This script allows different chess engines to play against each other
without modifying the original engine files. It uses python-chess as
the game arbiter and creates adapters for each engine's interface.

Usage:
    python chess_tournament.py
"""

import sys
import os
import time
import copy
from typing import Optional, Tuple, Dict, Any, List
from collections import defaultdict

# Add chess directory to path so we can import engines
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'chess'))

try:
    import chess
except ImportError:
    print("ERROR: python-chess library is required.")
    print("Install it with: pip install python-chess")
    sys.exit(1)

# Import all chess engines
try:
    # Import ChatGPT engine components
    from chess_chatgpt import Board as ChatGPTBoard, AIPlayer, coord_to_alg, alg_to_coord
except ImportError as e:
    print(f"Warning: Could not import chess_chatgpt: {e}")
    ChatGPTBoard = None
    AIPlayer = None

try:
    # Import Cursor engine components
    from chess_cursor import Board as CursorBoard, ChessAI as CursorAI
except ImportError as e:
    print(f"Warning: Could not import chess_cursor: {e}")
    CursorBoard = None
    CursorAI = None

try:
    # Import Deepseek engine components
    from chess_deepseek import ChessGame, ChessAI as DeepseekAI
except ImportError as e:
    print(f"Warning: Could not import chess_deepseek: {e}")
    ChessGame = None
    DeepseekAI = None

try:
    # Import Gemini engine components
    from chess_gemini import BareMinimumChessGame
except ImportError as e:
    print(f"Warning: Could not import chess_gemini: {e}")
    BareMinimumChessGame = None


class EngineAdapter:
    """
    Base class for adapting different chess engines to work with python-chess.
    Each engine has a different interface, so we need adapters to convert
    between python-chess format and each engine's native format.
    """
    
    def __init__(self, name: str):
        self.name = name
        self.wins = 0
        self.losses = 0
        self.draws = 0
    
    def get_move(self, board: chess.Board) -> Optional[chess.Move]:
        """
        Get a move from this engine given a python-chess board.
        Must be implemented by each adapter.
        """
        raise NotImplementedError
    
    def suppress_output(self):
        """Suppress print statements from the engine."""
        # Redirect stdout temporarily
        import io
        self.old_stdout = sys.stdout
        sys.stdout = io.StringIO()
    
    def restore_output(self):
        """Restore stdout."""
        sys.stdout = self.old_stdout


class ChatGPTAdapter(EngineAdapter):
    """
    Adapter for the ChatGPT chess engine.
    Converts between python-chess and ChatGPT's Board format.
    """
    
    def __init__(self):
        super().__init__("ChatGPT")
        if AIPlayer is None:
            raise ImportError("ChatGPT engine not available")
        self.ai = AIPlayer(max_depth=3, time_per_move=2.0)
    
    def _chess_to_chatgpt_board(self, chess_board: chess.Board) -> ChatGPTBoard:
        """
        Convert a python-chess board to ChatGPT's Board format.
        ChatGPT uses: row 0 = rank 8, row 7 = rank 1
        """
        board = ChatGPTBoard()
        
        # Set the board state
        for rank in range(8):
            for file in range(8):
                square = chess.square(file, 7 - rank)  # python-chess: rank 0-7, file 0-7
                piece = chess_board.piece_at(square)
                if piece:
                    symbol = piece.symbol()
                    board.board[rank][file] = symbol
                else:
                    board.board[rank][file] = '.'
        
        # Set turn
        board.to_move = 'w' if chess_board.turn == chess.WHITE else 'b'
        
        # Set castling rights
        board.castling = [
            chess_board.has_kingside_castling_rights(chess.WHITE),
            chess_board.has_queenside_castling_rights(chess.WHITE),
            chess_board.has_kingside_castling_rights(chess.BLACK),
            chess_board.has_queenside_castling_rights(chess.BLACK),
        ]
        
        # Set en passant
        if chess_board.ep_square is not None:
            # FIX: Use square_rank and square_file instead of rank and file
            ep_rank = chess.square_rank(chess_board.ep_square)
            ep_file = chess.square_file(chess_board.ep_square)
            # ChatGPT: row 0 = rank 8, so rank 3 (ep square) -> row 5
            board.en_passant = (7 - ep_rank, ep_file)
        else:
            board.en_passant = None
        
        return board
    
    def _chatgpt_move_to_chess(self, move: Tuple, chess_board: chess.Board) -> Optional[chess.Move]:
        """
        Convert ChatGPT's move format to python-chess Move.
        ChatGPT move: ((from_row, from_col), (to_row, to_col), promotion)
        """
        if move is None:
            return None
        
        (from_row, from_col), (to_row, to_col), promo = move
        
        # Convert to python-chess squares
        # ChatGPT: row 0 = rank 8, so rank = 8 - row
        from_rank = 7 - from_row
        to_rank = 7 - to_row
        from_square = chess.square(from_col, from_rank)
        to_square = chess.square(to_col, to_rank)
        
        # Handle promotion
        if promo:
            promo_piece = chess.QUEEN  # Default to queen
            if promo.upper() == 'R':
                promo_piece = chess.ROOK
            elif promo.upper() == 'B':
                promo_piece = chess.BISHOP
            elif promo.upper() == 'N':
                promo_piece = chess.KNIGHT
            return chess.Move(from_square, to_square, promotion=promo_piece)
        
        return chess.Move(from_square, to_square)
    
    def get_move(self, board: chess.Board) -> Optional[chess.Move]:
        """Get a move from the ChatGPT engine."""
        try:
            self.suppress_output()
            chatgpt_board = self._chess_to_chatgpt_board(board)
            move = self.ai.choose_move(chatgpt_board)
            self.restore_output()
            return self._chatgpt_move_to_chess(move, board)
        except Exception as e:
            self.restore_output()
            print(f"Error in ChatGPT engine: {e}")
            return None


class CursorAdapter(EngineAdapter):
    """
    Adapter for the Cursor chess engine.
    Converts between python-chess and Cursor's Board format.
    """
    
    def __init__(self):
        super().__init__("Cursor")
        if CursorAI is None:
            raise ImportError("Cursor engine not available")
        self.ai = CursorAI(depth=2)
    
    def _chess_to_cursor_board(self, chess_board: chess.Board) -> CursorBoard:
        """
        Convert a python-chess board to Cursor's Board format.
        Cursor uses Piece objects in a grid.
        """
        board = CursorBoard()
        
        # Clear the board first
        board.grid = [[None for _ in range(8)] for _ in range(8)]
        
        # Map python-chess pieces to Cursor Piece objects
        piece_map = {
            'P': ('Pawn', 'white', '♙'),
            'N': ('Knight', 'white', '♘'),
            'B': ('Bishop', 'white', '♗'),
            'R': ('Rook', 'white', '♖'),
            'Q': ('Queen', 'white', '♕'),
            'K': ('King', 'white', '♔'),
            'p': ('Pawn', 'black', '♟'),
            'n': ('Knight', 'black', '♞'),
            'b': ('Bishop', 'black', '♝'),
            'r': ('Rook', 'black', '♜'),
            'q': ('Queen', 'black', '♛'),
            'k': ('King', 'black', '♚'),
        }
        
        # Populate the board
        for rank in range(8):
            for file in range(8):
                square = chess.square(file, rank)
                piece = chess_board.piece_at(square)
                if piece:
                    symbol = piece.symbol()
                    name, color, sym = piece_map[symbol]
                    from chess_cursor import Piece
                    board.grid[rank][file] = Piece(name, color, sym)
        
        return board
    
    def _cursor_move_to_chess(self, move: Tuple, chess_board: chess.Board) -> Optional[chess.Move]:
        """
        Convert Cursor's move format to python-chess Move.
        Cursor move: ((from_row, from_col), (to_row, to_col))
        """
        if move is None:
            return None
        
        (from_row, from_col), (to_row, to_col) = move
        from_square = chess.square(from_col, from_row)
        to_square = chess.square(to_col, to_row)
        
        # Check if this is a promotion (pawn reaching last rank)
        piece = chess_board.piece_at(from_square)
        if piece and piece.piece_type == chess.PAWN:
            # FIX: Use square_rank instead of rank
            if (chess_board.turn == chess.WHITE and chess.square_rank(to_square) == 7) or \
               (chess_board.turn == chess.BLACK and chess.square_rank(to_square) == 0):
                return chess.Move(from_square, to_square, promotion=chess.QUEEN)
        
        return chess.Move(from_square, to_square)
    
    def get_move(self, board: chess.Board) -> Optional[chess.Move]:
        """Get a move from the Cursor engine."""
        try:
            self.suppress_output()
            cursor_board = self._chess_to_cursor_board(board)
            color = "white" if board.turn == chess.WHITE else "black"
            move = self.ai.choose_move(cursor_board, color)
            self.restore_output()
            return self._cursor_move_to_chess(move, board)
        except Exception as e:
            self.restore_output()
            print(f"Error in Cursor engine: {e}")
            return None


class DeepseekAdapter(EngineAdapter):
    """
    Adapter for the Deepseek chess engine.
    Converts between python-chess and Deepseek's ChessGame format.
    """
    
    def __init__(self):
        super().__init__("Deepseek")
        if ChessGame is None or DeepseekAI is None:
            raise ImportError("Deepseek engine not available")
        self.game = ChessGame()
        self.ai = DeepseekAI(self.game, depth=3)
    
    def _chess_to_deepseek_game(self, chess_board: chess.Board) -> ChessGame:
        """
        Convert a python-chess board to Deepseek's ChessGame format.
        """
        game = ChessGame()
        
        # Clear and populate board
        game.board = [['' for _ in range(8)] for _ in range(8)]
        
        for rank in range(8):
            for file in range(8):
                square = chess.square(file, rank)
                piece = chess_board.piece_at(square)
                if piece:
                    game.board[rank][file] = piece.symbol()
        
        # Set current player
        game.current_player = 'white' if chess_board.turn == chess.WHITE else 'black'
        
        # Set castling rights
        game.castling_rights = {
            'white': {
                'kingside': chess_board.has_kingside_castling_rights(chess.WHITE),
                'queenside': chess_board.has_queenside_castling_rights(chess.WHITE)
            },
            'black': {
                'kingside': chess_board.has_kingside_castling_rights(chess.BLACK),
                'queenside': chess_board.has_queenside_castling_rights(chess.BLACK)
            }
        }
        
        # Set en passant
        if chess_board.ep_square is not None:
            # FIX: Use square_rank and square_file instead of rank and file
            ep_rank = chess.square_rank(chess_board.ep_square)
            ep_file = chess.square_file(chess_board.ep_square)
            game.en_passant_target = (ep_rank, ep_file)
        else:
            game.en_passant_target = None
        
        return game
    
    def _deepseek_move_to_chess(self, move_dict: Dict, chess_board: chess.Board) -> Optional[chess.Move]:
        """
        Convert Deepseek's move format to python-chess Move.
        Deepseek move: {'start': 'e2', 'end': 'e4', ...}
        """
        if move_dict is None:
            return None
        
        start_square = chess.parse_square(move_dict['start'])
        end_square = chess.parse_square(move_dict['end'])
        
        # Check for promotion
        piece = chess_board.piece_at(start_square)
        if piece and piece.piece_type == chess.PAWN:
            # FIX: Use square_rank instead of rank
            if (chess_board.turn == chess.WHITE and chess.square_rank(end_square) == 7) or \
               (chess_board.turn == chess.BLACK and chess.square_rank(end_square) == 0):
                return chess.Move(start_square, end_square, promotion=chess.QUEEN)
        
        return chess.Move(start_square, end_square)
    
    def get_move(self, board: chess.Board) -> Optional[chess.Move]:
        """Get a move from the Deepseek engine."""
        try:
            self.suppress_output()
            self.game = self._chess_to_deepseek_game(board)
            self.ai.game = self.game
            move_dict = self.ai.find_best_move()
            self.restore_output()
            return self._deepseek_move_to_chess(move_dict, board)
        except Exception as e:
            self.restore_output()
            print(f"Error in Deepseek engine: {e}")
            return None


class GeminiAdapter(EngineAdapter):
    """
    Adapter for the Gemini chess engine.
    This one already uses python-chess, so it's simpler!
    """
    
    def __init__(self):
        super().__init__("Gemini")
        if BareMinimumChessGame is None:
            raise ImportError("Gemini engine not available")
        self.game = BareMinimumChessGame(ai_depth=3)
    
    def get_move(self, board: chess.Board) -> Optional[chess.Move]:
        """Get a move from the Gemini engine."""
        try:
            self.suppress_output()
            # Copy the board state
            self.game.board = board.copy()
            # Monkey-patch the sleep to avoid delays in tournament
            original_sleep = time.sleep
            time.sleep = lambda x: None  # Disable sleep during tournament
            try:
                move = self.game.get_ai_move()
            finally:
                time.sleep = original_sleep  # Restore original sleep
            self.restore_output()
            return move
        except Exception as e:
            self.restore_output()
            print(f"Error in Gemini engine: {e}")
            return None


def play_game(white_engine: EngineAdapter, black_engine: EngineAdapter, 
              max_moves: int = 200, verbose: bool = False) -> str:
    """
    Play a game between two engines.
    
    Returns:
        'white' if white wins, 'black' if black wins, 'draw' if draw
    """
    board = chess.Board()
    move_count = 0
    
    if verbose:
        print(f"\n{'='*60}")
        print(f"Game: {white_engine.name} (White) vs {black_engine.name} (Black)")
        print(f"{'='*60}")
    
    while not board.is_game_over() and move_count < max_moves:
        move_count += 1
        
        # Get move from current player's engine
        if board.turn == chess.WHITE:
            engine = white_engine
            engine_name = white_engine.name
        else:
            engine = black_engine
            engine_name = black_engine.name
        
        if verbose:
            print(f"\nMove {move_count}: {engine_name} to move")
        
        # Get move from engine
        move = engine.get_move(board)
        
        if move is None or move not in board.legal_moves:
            # Engine failed to provide a legal move
            if verbose:
                print(f"ERROR: {engine_name} failed to provide a legal move!")
            # Forfeit
            if board.turn == chess.WHITE:
                return 'black'
            else:
                return 'white'
        
        # Make the move
        board.push(move)
        
        if verbose:
            print(f"  {engine_name} plays: {move.uci()}")
    
    # Determine result
    if board.is_checkmate():
        if board.turn == chess.WHITE:
            result = 'black'  # Black checkmated white
        else:
            result = 'white'  # White checkmated black
    elif board.is_stalemate() or board.is_insufficient_material() or \
         board.is_seventyfive_moves() or board.is_fivefold_repetition():
        result = 'draw'
    elif move_count >= max_moves:
        result = 'draw'  # Game too long
    else:
        result = 'draw'
    
    if verbose:
        print(f"\nGame Over: {result}")
        print(f"Result: {board.result()}")
    
    return result


def run_tournament(engines: List[EngineAdapter], rounds: int = 1, verbose: bool = False):
    """
    Run a round-robin tournament between all engines.
    
    Args:
        engines: List of engine adapters
        rounds: Number of rounds (each pair plays twice, once as white, once as black)
        verbose: Whether to print detailed game information
    """
    print("\n" + "="*60)
    print("CHESS ENGINE TOURNAMENT")
    print("="*60)
    print(f"Engines: {', '.join([e.name for e in engines])}")
    print(f"Rounds: {rounds}")
    print("="*60 + "\n")
    
    # Track results
    results = defaultdict(lambda: {'wins': 0, 'losses': 0, 'draws': 0})
    
    # FIX: Calculate total games correctly
    # For each pair of engines, we play 2 games (one as white, one as black)
    # Number of pairs = n * (n-1) / 2, but we play each pair twice
    # So total games = n * (n-1) * rounds
    num_pairs = len(engines) * (len(engines) - 1) // 2
    total_games = num_pairs * 2 * rounds
    
    # Play all pairs
    game_num = 0
    
    for round_num in range(rounds):
        for i, engine1 in enumerate(engines):
            for j, engine2 in enumerate(engines):
                if i >= j:  # Only play each pair once per round
                    continue
                
                # Game 1: engine1 as white, engine2 as black
                game_num += 1
                print(f"[Game {game_num}/{total_games}] {engine1.name} (White) vs {engine2.name} (Black)", end=" ... ")
                
                result = play_game(engine1, engine2, verbose=verbose)
                
                # Show winner
                if result == 'white':
                    winner = engine1.name
                    results[engine1.name]['wins'] += 1
                    results[engine2.name]['losses'] += 1
                    engine1.wins += 1
                    engine2.losses += 1
                elif result == 'black':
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
                
                # Game 2: engine2 as white, engine1 as black (reversed colors)
                game_num += 1
                print(f"[Game {game_num}/{total_games}] {engine2.name} (White) vs {engine1.name} (Black)", end=" ... ")
                
                result = play_game(engine2, engine1, verbose=verbose)
                
                # Show winner
                if result == 'white':
                    winner = engine2.name
                    results[engine2.name]['wins'] += 1
                    results[engine1.name]['losses'] += 1
                    engine2.wins += 1
                    engine1.losses += 1
                elif result == 'black':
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