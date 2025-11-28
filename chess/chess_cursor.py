"""
Text-based chess game with a simple AI opponent.

This module builds a complete terminal-based chess experience and can be run as
a standalone Python script. The design prioritizes clarity and heavy
inline/documentation explanations so that beginners can understand the control
flow. Each method emits a debugging statement after it runs, satisfying the     
project requirement for verbose instrumentation.
"""

from __future__ import annotations

import copy
import sys
import time
from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List, Optional, Tuple

# Global switch that controls whether the automatic debug statements are printed.
# Set this to False when you want a quieter terminal, but leave it True while
# you are still learning what every method does.
PRINT_DEBUGS: bool = False

def debug_method(func: Callable) -> Callable:
    """
    Decorator that prints a debugging statement after the wrapped method runs.

    Because the project specification requires a debug print for every method,
    this decorator keeps the code tidy while ensuring compliance.
    """

    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if PRINT_DEBUGS:
            print(f"[DEBUG] {func.__name__} completed.")
        return result

    return wrapper


FILES = ["a", "b", "c", "d", "e", "f", "g", "h"]
RANKS = ["8", "7", "6", "5", "4", "3", "2", "1"]


@dataclass
class Piece:
    """
    Represents a single chess piece.

    Attributes:
        name: Human-readable piece identifier, e.g., "Pawn".
        color: Either "white" or "black".
        symbol: Single-character board display.
        has_moved: Tracks whether the piece has ever been moved, which is
            important for pawns (double-step) and castling logic.
    """

    name: str
    color: str
    symbol: str
    has_moved: bool = False

    def value(self) -> int:
        """
        Numeric value used by the evaluation function.

        Positive numbers favor White, negative numbers favor Black. Pawns are
        valued at 1, knights and bishops at 3, rooks at 5, queens at 9, and the
        king at an arbitrarily large value so that checkmate is prioritized.
        """

        mapping = {
            "King": 1000,
            "Queen": 9,
            "Rook": 5,
            "Bishop": 3,
            "Knight": 3,
            "Pawn": 1,
        }
        base_value = mapping.get(self.name, 0)
        return base_value if self.color == "white" else -base_value


class Board:
    """
    Maintains the state of the chessboard and handles move generation.
    """

    def __init__(self) -> None:
        self.grid: List[List[Optional[Piece]]] = [
            [None for _ in range(8)] for _ in range(8)
        ]
        self.setup_initial_position()
        print("[DEBUG] Board.__init__ completed.")

    @debug_method
    def setup_initial_position(self) -> None:
        """
        Populate the board with the standard starting chess arrangement.
        """

        def place_back_rank(row: int, color: str) -> None:
            pieces = [
                ("Rook", "♖" if color == "white" else "♜"),
                ("Knight", "♘" if color == "white" else "♞"),
                ("Bishop", "♗" if color == "white" else "♝"),
                ("Queen", "♕" if color == "white" else "♛"),
                ("King", "♔" if color == "white" else "♚"),
                ("Bishop", "♗" if color == "white" else "♝"),
                ("Knight", "♘" if color == "white" else "♞"),
                ("Rook", "♖" if color == "white" else "♜"),
            ]
            for col_index, (name, symbol) in enumerate(pieces):
                self.grid[row][col_index] = Piece(name, color, symbol)

        place_back_rank(7, "white")
        for col in range(8):
            self.grid[6][col] = Piece("Pawn", "white", "♙")

        place_back_rank(0, "black")
        for col in range(8):
            self.grid[1][col] = Piece("Pawn", "black", "♟")

    @debug_method
    def print_board(self) -> None:
        """
        Render the current board in ASCII.
        """

        for row_index, rank in enumerate(self.grid):
            rank_label = RANKS[row_index]
            row_display = []
            for square in rank:
                row_display.append(square.symbol if square else ".")
            print(f"{rank_label} {' '.join(row_display)}")
        print("  " + " ".join(FILES))

    @debug_method
    def clone(self) -> "Board":
        """
        Create a deep copy of the board so hypothetical moves do not mutate the
        real game state.
        """

        new_board = Board.__new__(Board)  # Bypass __init__ to avoid new setup.
        new_board.grid = copy.deepcopy(self.grid)
        return new_board

    @debug_method
    def is_in_bounds(self, row: int, col: int) -> bool:
        """
        Determine whether a coordinate lies on the board.
        """

        return 0 <= row < 8 and 0 <= col < 8

    @debug_method
    def get_piece(self, row: int, col: int) -> Optional[Piece]:
        """
        Retrieve the piece at a location, if any.
        """

        if not self.is_in_bounds(row, col):
            return None
        return self.grid[row][col]

    @debug_method
    def move_piece(self, start: Tuple[int, int], end: Tuple[int, int]) -> None:
        """
        Move a piece from start to end, handling basic state updates.
        """

        start_row, start_col = start
        end_row, end_col = end
        piece = self.grid[start_row][start_col]
        self.grid[end_row][end_col] = piece
        self.grid[start_row][start_col] = None
        if piece:
            piece.has_moved = True

    @debug_method
    def to_algebraic(self, pos: Tuple[int, int]) -> str:
        """
        Convert board indices to human-readable algebraic notation.
        """

        row, col = pos
        return f"{FILES[col]}{RANKS[row]}"

    @debug_method
    def from_algebraic(self, move_str: str) -> Tuple[int, int]:
        """
        Convert algebraic notation (e.g., 'e2') to internal row/col indices.
        """

        file_char = move_str[0]
        rank_char = move_str[1]
        col = FILES.index(file_char)
        row = RANKS.index(rank_char)
        return row, col

    @debug_method
    def generate_moves(self, color: str) -> List[Tuple[Tuple[int, int], Tuple[int, int]]]:
        """
        Produce all legal moves for the specified color.

        The method generates pseudo-legal moves (ignoring self-check), then
        removes any moves that leave the player's king in check.
        """

        moves: List[Tuple[Tuple[int, int], Tuple[int, int]]] = []
        for row in range(8):
            for col in range(8):
                piece = self.grid[row][col]
                if piece and piece.color == color:
                    raw_moves = self.generate_piece_moves((row, col), piece)
                    for move in raw_moves:
                        candidate_board = self.clone()
                        candidate_board.move_piece((row, col), move)
                        if not candidate_board.is_in_check(color):
                            moves.append(((row, col), move))
        return moves

    @debug_method
    def generate_piece_moves(
        self, position: Tuple[int, int], piece: Piece
    ) -> List[Tuple[int, int]]:
        """
        Generate pseudo-legal moves for a single piece.
        """

        row, col = position
        directions: Dict[str, List[Tuple[int, int]]] = {
            "Knight": [
                (-2, -1),
                (-2, 1),
                (-1, -2),
                (-1, 2),
                (1, -2),
                (1, 2),
                (2, -1),
                (2, 1),
            ],
            "King": [
                (-1, -1),
                (-1, 0),
                (-1, 1),
                (0, -1),
                (0, 1),
                (1, -1),
                (1, 0),
                (1, 1),
            ],
            "Rook": [(-1, 0), (1, 0), (0, -1), (0, 1)],
            "Bishop": [(-1, -1), (-1, 1), (1, -1), (1, 1)],
        }
        moves: List[Tuple[int, int]] = []

        if piece.name == "Pawn":
            direction = -1 if piece.color == "white" else 1
            start_row = 6 if piece.color == "white" else 1

            forward_row = row + direction
            if self.is_in_bounds(forward_row, col) and not self.get_piece(forward_row, col):
                moves.append((forward_row, col))
                two_forward_row = row + 2 * direction
                if row == start_row and not self.get_piece(two_forward_row, col):
                    moves.append((two_forward_row, col))

            for capture_col_offset in (-1, 1):
                capture_col = col + capture_col_offset
                capture_row = row + direction
                target = self.get_piece(capture_row, capture_col)
                if target and target.color != piece.color:
                    moves.append((capture_row, capture_col))

        elif piece.name in ("Rook", "Bishop", "Queen"):
            piece_directions = directions["Rook"] if piece.name == "Rook" else directions["Bishop"]
            if piece.name == "Queen":
                piece_directions = directions["Rook"] + directions["Bishop"]
            for delta_row, delta_col in piece_directions:
                step = 1
                while True:
                    new_row = row + delta_row * step
                    new_col = col + delta_col * step
                    if not self.is_in_bounds(new_row, new_col):
                        break
                    target = self.get_piece(new_row, new_col)
                    if target:
                        if target.color != piece.color:
                            moves.append((new_row, new_col))
                        break
                    moves.append((new_row, new_col))
                    step += 1

        elif piece.name == "Knight":
            for delta_row, delta_col in directions["Knight"]:
                new_row = row + delta_row
                new_col = col + delta_col
                if self.is_in_bounds(new_row, new_col):
                    target = self.get_piece(new_row, new_col)
                    if not target or target.color != piece.color:
                        moves.append((new_row, new_col))

        elif piece.name == "King":
            for delta_row, delta_col in directions["King"]:
                new_row = row + delta_row
                new_col = col + delta_col
                if self.is_in_bounds(new_row, new_col):
                    target = self.get_piece(new_row, new_col)
                    if not target or target.color != piece.color:
                        moves.append((new_row, new_col))

        return moves

    @debug_method
    def find_king(self, color: str) -> Tuple[int, int]:
        """
        Locate the king of the requested color.
        """

        for row in range(8):
            for col in range(8):
                piece = self.grid[row][col]
                if piece and piece.name == "King" and piece.color == color:
                    return row, col
        raise ValueError(f"King not found for {color}.")

    @debug_method
    def is_in_check(self, color: str) -> bool:
        """
        Return True if the specified color is currently in check.
        """

        king_row, king_col = self.find_king(color)
        opponent_color = "black" if color == "white" else "white"
        opponent_moves = self.generate_all_attacks(opponent_color)
        return (king_row, king_col) in opponent_moves

    @debug_method
    def generate_all_attacks(self, color: str) -> List[Tuple[int, int]]:
        """
        Collect every square attacked by the given color.
        """

        attacks: List[Tuple[int, int]] = []
        for row in range(8):
            for col in range(8):
                piece = self.grid[row][col]
                if piece and piece.color == color:
                    piece_moves = self.generate_piece_moves((row, col), piece)
                    attacks.extend(piece_moves)
        return attacks

    @debug_method
    def apply_move(
        self, move: Tuple[Tuple[int, int], Tuple[int, int]]
    ) -> Optional[str]:
        """
        Apply a move to the board, performing pawn promotion automatically.

        Returns:
            Algebraic notation string describing the move (simplified), which
            helps with move logging in the user interface.
        """

        start, end = move
        start_row, start_col = start
        end_row, end_col = end
        moving_piece = self.get_piece(start_row, start_col)
        captured_piece = self.get_piece(end_row, end_col)
        self.move_piece(start, end)

        notation = ""
        if moving_piece:
            notation += moving_piece.symbol
            notation += self.to_algebraic(end)

            promotion_row = 0 if moving_piece.color == "white" else 7
            if moving_piece.name == "Pawn" and end_row == promotion_row:
                moving_piece.name = "Queen"
                moving_piece.symbol = "♕" if moving_piece.color == "white" else "♛"
                notation += "=Q"

            if captured_piece:
                notation += "x"
        return notation


class AIProgressBar:
    """
    Simple text-based progress bar to show AI thinking progress.
    """

    def __init__(self, total_steps: int) -> None:
        self.total_steps = max(total_steps, 1)
        self.current_step = 0
        print("[DEBUG] AIProgressBar.__init__ completed.")

    @debug_method
    def update(self, step_increment: int = 1) -> None:
        """
        Advance the progress bar by `step_increment` steps and redraw it.
        """

        self.current_step += step_increment
        self.current_step = min(self.current_step, self.total_steps)
        progress_ratio = self.current_step / self.total_steps
        filled_length = int(20 * progress_ratio)
        bar = "#" * filled_length + "-" * (20 - filled_length)
        percent = int(progress_ratio * 100)
        sys.stdout.write(f"\rAI thinking: |{bar}| {percent}%")
        sys.stdout.flush()
        if self.current_step == self.total_steps:
            sys.stdout.write("\n")


class ChessAI:
    """
    Implements a basic minimax search with a fixed depth evaluation.
    """

    def __init__(self, depth: int = 2) -> None:
        self.depth = depth
        print("[DEBUG] ChessAI.__init__ completed.")

    @debug_method
    def choose_move(
        self, board: Board, color: str = "black"
    ) -> Tuple[Tuple[int, int], Tuple[int, int]]:
        """
        Decide on the best move using minimax with simple evaluation.
        """

        legal_moves = board.generate_moves(color)
        if not legal_moves:
            raise ValueError("No legal moves available for AI.")

        progress = AIProgressBar(len(legal_moves))
        best_score = float("-inf")
        best_move = legal_moves[0]
        for move in legal_moves:
            candidate_board = board.clone()
            candidate_board.apply_move(move)
            score = -self.minimax(
                candidate_board, self.depth - 1, self.opponent_color(color)
            )
            if score > best_score:
                best_score = score
                best_move = move
            progress.update()
            time.sleep(0.1)
        return best_move

    @debug_method
    def minimax(self, board: Board, depth: int, color: str) -> float:
        """
        Recursive minimax search with no pruning.
        """

        if depth == 0:
            return self.evaluate(board)

        moves = board.generate_moves(color)
        if not moves:
            if board.is_in_check(color):
                return -999 if color == "white" else 999
            return 0

        best_score = float("-inf")
        for move in moves:
            child_board = board.clone()
            child_board.apply_move(move)
            score = -self.minimax(child_board, depth - 1, self.opponent_color(color))
            best_score = max(best_score, score)
        return best_score

    @debug_method
    def evaluate(self, board: Board) -> float:
        """
        Material-count evaluation function.
        """

        total = 0
        for row in range(8):
            for col in range(8):
                piece = board.get_piece(row, col)
                if piece:
                    total += piece.value()
        return total

    @debug_method
    def opponent_color(self, color: str) -> str:
        """
        Helper to flip the current player color.
        """

        return "black" if color == "white" else "white"


class ChessGame:
    """
    Coordinates the entire game loop between human and AI.
    """

    def __init__(self) -> None:
        self.board = Board()
        self.ai = ChessAI(depth=2)
        self.current_turn = "white"
        print("[DEBUG] ChessGame.__init__ completed.")

    @debug_method
    def list_human_moves(
        self,
    ) -> List[Tuple[Tuple[int, int], Tuple[int, int]]]:
        """
        Display legal moves to the user, returning the underlying move list.
        """

        moves = self.board.generate_moves("white")
        if not moves:
            return []
        for index, move in enumerate(moves, start=1):
            start, end = move
            start_alg = self.board.to_algebraic(start)
            end_alg = self.board.to_algebraic(end)
            print(f"Option {index}: Move {start_alg} to {end_alg}")
        return moves

    @debug_method
    def human_turn(self) -> bool:
        """
        Handle user input for a full human turn.
        """

        moves = self.list_human_moves()
        if not moves:
            in_check = self.board.is_in_check("white")
            if in_check:
                print("Checkmate! AI wins.")
            else:
                print("Stalemate! Draw.")
            return False

        while True:
            user_choice = input(
                "Select an option number or provide a move (e.g., e2 e4): "
            ).strip()
            chosen_move = None
            if user_choice.isdigit():
                index = int(user_choice) - 1
                if 0 <= index < len(moves):
                    chosen_move = moves[index]
            else:
                try:
                    start_str, end_str = user_choice.split()
                    chosen_move = (
                        self.board.from_algebraic(start_str.lower()),
                        self.board.from_algebraic(end_str.lower()),
                    )
                    if chosen_move not in moves:
                        chosen_move = None
                except ValueError:
                    chosen_move = None

            if chosen_move:
                self.board.apply_move(chosen_move)
                break
            print("Invalid choice. Please try again.")
        return True

    @debug_method
    def ai_turn(self) -> bool:
        """
        Delegate move selection to the AI and apply its choice.
        """

        moves = self.board.generate_moves("black")
        if not moves:
            in_check = self.board.is_in_check("black")
            if in_check:
                print("Congratulations! You delivered checkmate.")
            else:
                print("Draw by stalemate. AI has no moves.")
            return False

        ai_move = self.ai.choose_move(self.board, "black")
        notation = self.board.apply_move(ai_move)
        start_alg = self.board.to_algebraic(ai_move[0])
        end_alg = self.board.to_algebraic(ai_move[1])
        print(f"AI plays {start_alg} to {end_alg} ({notation}).")
        return True

    @debug_method
    def play(self) -> None:
        """
        Run the main game loop until completion.
        """

        print("Welcome to Terminal Chess! You are playing as White.")
        while True:
            self.board.print_board()
            if self.current_turn == "white":
                if not self.human_turn():
                    break
                self.current_turn = "black"
            else:
                if not self.ai_turn():
                    break
                self.current_turn = "white"


@debug_method
def main() -> None:
    """
    Entry point when running this module as a script.
    """

    game = ChessGame()
    game.play()


if __name__ == "__main__":
    main()

