#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
A single-file, terminal-based Chess game implementation.

This script fulfills the requirement of converting Chess into a digital terminal
game. It uses the 'python-chess' library to handle all game logic,
rules, and move validation, as this is the "bare minimum" approach for a
professional engineer (i.e., not reinventing the wheel).

This file contains:
1.  A `BareMinimumChessGame` class to manage the game state.
2.  A method for printing the board to the terminal.
3.  A method for handling user input, which lists all possible moves as
    requested.
4.  An "AI" opponent that uses a Minimax algorithm with Alpha-Beta Pruning
    to "calculate the best move and try to win." This is a classic AI
    algorithm, which fits the spirit of the "AI/ML" request while remaining
    implementable in a single file.
5.  A simple material and positional-based evaluation function for the AI.
6.  A progress bar to show when the AI is "thinking."
7.  Debugging statements printed after methods.

REQUIREMENTS:
This script requires the `python-chess` library.
You must install it before running this file:
    pip install python-chess
"""

# Import necessary libraries
import chess
import sys
import time
import math
import os

# --- AI Evaluation Constants ---
# Simple piece values
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000
}

# Piece-Square Tables for positional evaluation
# (From White's perspective)
# These are standard, simple tables to give pieces a sense of position.
PAWN_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
    5,  5, 10, 25, 25, 10,  5,  5,
    0,  0,  0, 20, 20,  0,  0,  0,
    5, -5,-10,  0,  0,-10, -5,  5,
    5, 10, 10,-20,-20, 10, 10,  5,
    0,  0,  0,  0,  0,  0,  0,  0
]

KNIGHT_TABLE = [
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,  0,  0,  0,  0,-20,-40,
    -30,  0, 10, 15, 15, 10,  0,-30,
    -30,  5, 15, 20, 20, 15,  5,-30,
    -30,  0, 15, 20, 20, 15,  0,-30,
    -30,  5, 10, 15, 15, 10,  5,-30,
    -40,-20,  0,  5,  5,  0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50
]

BISHOP_TABLE = [
    -20,-10,-10,-10,-10,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5, 10, 10,  5,  0,-10,
    -10,  5,  5, 10, 10,  5,  5,-10,
    -10,  0, 10, 10, 10, 10,  0,-10,
    -10, 10, 10, 10, 10, 10, 10,-10,
    -10,  5,  0,  0,  0,  0,  5,-10,
    -20,-10,-10,-10,-10,-10,-10,-20
]

ROOK_TABLE = [
    0,  0,  0,  0,  0,  0,  0,  0,
    5, 10, 10, 10, 10, 10, 10,  5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
   -5,  0,  0,  0,  0,  0,  0, -5,
    0,  0,  0,  5,  5,  0,  0,  0
]

QUEEN_TABLE = [
    -20,-10,-10, -5, -5,-10,-10,-20,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -10,  0,  5,  5,  5,  5,  0,-10,
     -5,  0,  5,  5,  5,  5,  0, -5,
      0,  0,  5,  5,  5,  5,  0, -5,
    -10,  5,  5,  5,  5,  5,  0,-10,
    -10,  0,  5,  0,  0,  0,  0,-10,
    -20,-10,-10, -5, -5,-10,-10,-20
]

# King table is split into middlegame and endgame
KING_TABLE_MID = [
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -10,-20,-20,-20,-20,-20,-20,-10,
     20, 20,  0,  0,  0,  0, 20, 20,
     20, 30, 10,  0,  0, 10, 30, 20
]

KING_TABLE_END = [
    -50,-40,-30,-20,-20,-30,-40,-50,
    -30,-20,-10,  0,  0,-10,-20,-30,
    -30,-10, 20, 30, 30, 20,-10,-30,
    -30,-10, 30, 40, 40, 30,-10,-30,
    -30,-10, 30, 40, 40, 30,-10,-30,
    -30,-10, 20, 30, 30, 20,-10,-30,
    -30,-30,  0,  0,  0,  0,-30,-30,
    -50,-30,-30,-30,-30,-30,-30,-50
]

# --- Main Game Class ---

class BareMinimumChessGame:
    """
    Manages the state and flow of a terminal-based chess game.

    This class encapsulates the chess board, user input handling,
    and the AI opponent logic.
    """

    def __init__(self, ai_depth=3):
        """
        Initializes the game.
        """
        self.board = chess.Board()
        # AI difficulty: 3-ply search is a reasonable "bare minimum"
        self.AI_SEARCH_DEPTH = ai_depth
        self.DEBUG = True  # Set to True for debugging statements
        self.print_debug("BareMinimumChessGame.__init__")

    def print_debug(self, message):
        """
        Prints a debugging message if self.DEBUG is True.

        Args:
            message (str): The debug message to print.
        """
        if self.DEBUG:
            print(f"[DEBUG] {message} complete.")

    def clear_screen(self):
        """
        Clears the terminal screen.
        """
        # Simple, cross-platform clear screen.
        os.system('cls' if os.name == 'nt' else 'clear')
        self.print_debug("clear_screen")

    def print_board(self):
        """
        Prints the current state of the chess board to the terminal.
        """
        self.clear_screen()
        print("\n" + "="*30)
        print("    BARE MINIMUM CHESS v1.0")
        print("="*30 + "\n")
        
        # Use the built-in string representation from python-chess
        # It's simple, clear, and includes rank/file labels.
        print(str(self.board))
        print("\n" + "="*30)
        self.print_debug("print_board")

    def get_user_move(self):
        """
        Gets a move from the human player (White).
        Lists all legal moves and asks the user to pick one by number.

        Returns:
            chess.Move: The legal move object chosen by the user.
        """
        self.print_debug("get_user_move (entering)")
        
        legal_moves = list(self.board.legal_moves)
        
        # Check for game end
        if not legal_moves:
            return None # No moves available

        print("Your turn (White). Please choose a move:")
        
        # As requested, list all potential moves with an option number
        for i, move in enumerate(legal_moves):
            # Format: "Option 1: Move e2 to e4"
            print(f"  Option {i + 1}: Move {move.uci()[:2]} to {move.uci()[2:]}")
        
        while True:
            try:
                choice = input("Enter the option number for your move: ")
                choice_index = int(choice) - 1 # Convert to 0-based index

                # --- Error Checking ---
                if 0 <= choice_index < len(legal_moves):
                    chosen_move = legal_moves[choice_index]
                    self.print_debug("get_user_move (success)")
                    return chosen_move
                else:
                    print(f"Invalid choice. Please enter a number between 1 and {len(legal_moves)}.")
            
            except ValueError:
                print("Invalid input. Please enter a number.")
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
                
        self.print_debug("get_user_move (exiting with error)")

    def show_progress_bar(self, iteration, total, bar_length=40):
        """
        Displays a simple progress bar in the terminal.

        Args:
            iteration (int): The current iteration (e.g., move number).
            total (int): The total number of iterations.
            bar_length (int): The character length of the progress bar.
        """
        # This is a bit more than "bare minimum" but required by the prompt.
        percent = (iteration / total)
        filled_length = int(bar_length * percent)
        bar = '█' * filled_length + '-' * (bar_length - filled_length)
        
        # Use carriage return to overwrite the line
        sys.stdout.write(f'\rAI is thinking: |{bar}| {percent*100:.1f}%')
        sys.stdout.flush()

    def evaluate_board(self):
        """
        Evaluates the current board state from the AI's perspective (Black).
        A positive score is good for White, negative is good for Black.
        This AI will try to *minimize* this score.

        Returns:
            int: The heuristic score of the board.
        """
        # This is a "bare minimum" evaluation.
        # It's not Stockfish, but it "tries to win."
        
        if self.board.is_checkmate():
            if self.board.turn == chess.WHITE:
                return -math.inf # Black wins
            else:
                return math.inf # White wins
        if self.board.is_stalemate() or self.board.is_insufficient_material():
            return 0 # Draw

        # --- Material Count ---
        score = 0
        for piece_type in PIECE_VALUES:
            score += len(self.board.pieces(piece_type, chess.WHITE)) * PIECE_VALUES[piece_type]
            score -= len(self.board.pieces(piece_type, chess.BLACK)) * PIECE_VALUES[piece_type]

        # --- Positional Count ---
        # Determine if we are in the endgame
        # (Simple definition: no queens or one side has queen + minor)
        is_endgame = (
            not self.board.pieces(chess.QUEEN, chess.WHITE) and
            not self.board.pieces(chess.QUEEN, chess.BLACK)
        )

        # Apply piece-square tables
        score += self.evaluate_piece(chess.PAWN, PAWN_TABLE)
        score += self.evaluate_piece(chess.KNIGHT, KNIGHT_TABLE)
        score += self.evaluate_piece(chess.BISHOP, BISHOP_TABLE)
        score += self.evaluate_piece(chess.ROOK, ROOK_TABLE)
        score += self.evaluate_piece(chess.QUEEN, QUEEN_TABLE)
        
        if is_endgame:
            score += self.evaluate_piece(chess.KING, KING_TABLE_END)
        else:
            score += self.evaluate_piece(chess.KING, KING_TABLE_MID)
            
        return score

    def evaluate_piece(self, piece_type, table):
        """
        Helper for evaluate_board to score piece-square tables.
        """
        score = 0
        # White pieces (add score)
        for sq in self.board.pieces(piece_type, chess.WHITE):
            # Table is from White's perspective
            score += table[sq]
        # Black pieces (subtract score)
        for sq in self.board.pieces(piece_type, chess.BLACK):
            # Need to flip the square for Black's perspective
            flipped_sq = chess.square_mirror(sq)
            score -= table[flipped_sq]
        return score

    def minimax(self, depth, alpha, beta, is_maximizing_player):
        """
        The core "AI/ML" logic, using Minimax with Alpha-Beta Pruning.

        Args:
            depth (int): The current search depth.
            alpha (float): The alpha value for pruning.
            beta (float): The beta value for pruning.
            is_maximizing_player (bool): True if it's White's turn (max player),
                                         False for Black's (min player).

        Returns:
            int: The best score found from this board state.
        """
        # Note: In our setup, White is max, Black is min.
        
        if depth == 0 or self.board.is_game_over():
            # Return the static evaluation of the board
            return self.evaluate_board()

        if is_maximizing_player:
            # White's turn (Human)
            best_val = -math.inf
            for move in self.board.legal_moves:
                self.board.push(move)
                value = self.minimax(depth - 1, alpha, beta, False)
                self.board.pop()
                best_val = max(best_val, value)
                alpha = max(alpha, best_val)
                if beta <= alpha:
                    break # Beta cut-off
            return best_val
        else:
            # Black's turn (AI)
            best_val = math.inf
            for move in self.board.legal_moves:
                self.board.push(move)
                value = self.minimax(depth - 1, alpha, beta, True)
                self.board.pop()
                best_val = min(best_val, value)
                beta = min(beta, best_val)
                if beta <= alpha:
                    break # Alpha cut-off
            return best_val

    def get_ai_move(self):
        """
        Finds the best move for the AI (Black).
        Iterates through legal moves, calls minimax, and shows progress.

        Returns:
            chess.Move: The best move found for the AI.
        """
        self.print_debug("get_ai_move (entering)")
        print("\nAI is thinking...")
        start_time = time.time()
        
        legal_moves = list(self.board.legal_moves)
        if not legal_moves:
            return None # Should not happen if game loop is correct

        # AI is Black, the minimizing player.
        best_move = None
        best_value = math.inf
        total_moves = len(legal_moves)
        
        # --- Progress Bar and Search Loop ---
        self.show_progress_bar(0, total_moves)
        for i, move in enumerate(legal_moves):
            # Make the move
            self.board.push(move)
            
            # Find the opponent's (White's) best response
            # We search to depth-1 because we've already made 1 move
            board_value = self.minimax(self.AI_SEARCH_DEPTH - 1,
                                       -math.inf, 
                                       math.inf,
                                       True) # It's now maximizing (White) player's turn
            
            # Undo the move
            self.board.pop()
            
            # Update progress
            # (Done after the calc so the 0% state is accurate)
            self.show_progress_bar(i + 1, total_moves)
            
            # Black wants to *minimize* the score.
            if board_value < best_value:
                best_value = board_value
                best_move = move
        
        # --- End Progress Bar ---
        sys.stdout.write('\n') # Move to next line after progress bar
        
        end_time = time.time()
        print(f"AI chose: {best_move.uci()} (Time: {end_time - start_time:.2f}s)")
        time.sleep(1) # Small delay so user can read the move
        
        self.print_debug("get_ai_move (success)")
        return best_move

    def run_game(self):
        """
        The main game loop.
        """
        self.print_debug("run_game (entering)")
        
        # Game loop
        # Human is White (turn = True), AI is Black (turn = False)
        while not self.board.is_game_over():
            
            # --- Human's Turn (White) ---
            if self.board.turn == chess.WHITE:
                self.print_board()
                move = self.get_user_move()
                if move is None:
                    # This happens on stalemate/checkmate
                    break 
                self.board.push(move)
            
            # Check for game over *after* White's move
            if self.board.is_game_over():
                break

            # --- AI's Turn (Black) ---
            if self.board.turn == chess.BLACK:
                self.print_board() # Show board before AI moves
                move = self.get_ai_move()
                if move is None:
                    break
                self.board.push(move)

        # --- Game Over ---
        self.print_board()
        print("\n" + "="*30)
        print("          GAME OVER")
        print("="*30 + "\n")
        
        # Determine the winner
        result = self.board.result()
        if self.board.is_checkmate():
            if self.board.turn == chess.WHITE:
                print("Result: 0-1 (Black wins by Checkmate!)")
            else:
                print("Result: 1-0 (White wins by Checkmate!)")
        elif self.board.is_stalemate():
            print("Result: 1/2-1/2 (Draw by Stalemate)")
        elif self.board.is_insufficient_material():
            print("Result: 1/2-1/2 (Draw by Insufficient Material)")
        elif self.board.is_seventyfive_moves():
            print("Result: 1/2-1/2 (Draw by 75-move rule)")
        elif self.board.is_fivefold_repetition():
            print("Result: 1/2-1/2 (Draw by Fivefold Repetition)")
        else:
            print(f"Game over. Result: {result}")
            
        self.print_debug("run_game (complete)")


# --- Main execution ---
if __name__ == "__main__":
    """
    Entry point for the script.
    """
    try:
        # Create the game instance
        # AI_SEARCH_DEPTH=3 is a good balance of speed and "smarts"
        # Increase to 4 for a much stronger AI (but much slower)
        # Decrease to 2 for a faster, dumber AI
        game = BareMinimumChessGame(ai_depth=3)
        
        # Run the game
        game.run_game()
        
    except ImportError:
        print("\n" + "="*50)
        print("  ERROR: Missing 'python-chess' library.")
        print("  Please install it to run this game:")
        print("  pip install python-chess")
        print("="*50 + "\n")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nGame aborted by user. Exiting.")
        sys.exit(0)
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        print("Exiting.")
        sys.exit(1)