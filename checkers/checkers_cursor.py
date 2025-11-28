#!/usr/bin/env python3
"""
Digital Checkers Game - Terminal Implementation
A complete implementation of checkers with AI opponent using minimax algorithm.

Features:
- 8x8 board with dark squares only
- Regular pieces (men) and kings
- Mandatory capture rule with multiple jumps
- AI with minimax algorithm and alpha-beta pruning
- Move hints for human player
- Progress indicators for AI thinking
- Complete game state validation

Rules Implemented:
- Black moves first, turns alternate
- Regular pieces move diagonally forward only
- Kings move diagonally in all directions
- Capturing is mandatory when available
- Multiple captures in a turn are mandatory
- Promotion to king at opponent's back row
- Win conditions: capture all pieces or block all moves

Author: Game Engineer (20 years experience)
"""

import copy
import sys
import time
from typing import List, Tuple, Optional, Dict, Any

# ==================== CONSTANTS ====================
BOARD_SIZE = 8
EMPTY = 0
BLACK = 1
WHITE = 2
BLACK_KING = 3
WHITE_KING = 4

# Movement directions: (delta_row, delta_col)
# Black moves down (positive row), White moves up (negative row)
DIRECTIONS = {
    BLACK: [(1, -1), (1, 1)],    # Black forward only (down)
    WHITE: [(-1, -1), (-1, 1)],  # White forward only (up)
    BLACK_KING: [(-1, -1), (-1, 1), (1, -1), (1, 1)],  # All directions
    WHITE_KING: [(-1, -1), (-1, 1), (1, -1), (1, 1)]   # All directions
}

# Piece display characters
PIECE_DISPLAY = {
    EMPTY: ' ',
    BLACK: 'b',
    WHITE: 'w',
    BLACK_KING: 'B',
    WHITE_KING: 'W'
}

# AI difficulty settings
AI_DEPTH = 6  # Search depth for minimax (higher = smarter but slower)


# ==================== CHECKERS GAME CLASS ====================
class CheckersGame:
    """
    Main game class handling board state, rules validation, and AI logic.
    """
    
    def __init__(self):
        """Initialize the game with starting board configuration."""
        # Create 8x8 board filled with empty squares
        self.board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        
        # Game state tracking
        self.current_player = BLACK  # Human plays BLACK, AI plays WHITE
        self.game_over = False
        self.winner = None
        
        # Initialize starting positions
        self.setup_board()
        
        print("DEBUG: CheckersGame.__init__ completed - Board initialized")
    
    def setup_board(self):
        """
        Place pieces in starting positions on dark squares.
        Black (top 3 rows) vs White (bottom 3 rows).
        """
        # Place BLACK pieces in top 3 rows
        for row in range(3):
            for col in range(BOARD_SIZE):
                if self.is_dark_square(row, col):
                    self.board[row][col] = BLACK
        
        # Place WHITE pieces in bottom 3 rows  
        for row in range(5, 8):
            for col in range(BOARD_SIZE):
                if self.is_dark_square(row, col):
                    self.board[row][col] = WHITE
        
        print("DEBUG: setup_board completed - Pieces placed")
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """Check if coordinates are within board boundaries."""
        return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE
    
    def is_dark_square(self, row: int, col: int) -> bool:
        """
        Checkers is played only on dark squares.
        Dark squares have (row + col) % 2 == 1
        """
        return (row + col) % 2 == 1
    
    def get_piece_type(self, piece: int) -> int:
        """Get the base piece type (BLACK or WHITE) regardless of king status."""
        if piece == BLACK_KING or piece == BLACK:
            return BLACK
        elif piece == WHITE_KING or piece == WHITE:
            return WHITE
        return EMPTY
    
    def get_opponent(self, piece: int) -> int:
        """Get the opponent piece type."""
        if piece == BLACK or piece == BLACK_KING:
            return WHITE
        elif piece == WHITE or piece == WHITE_KING:
            return BLACK
        return EMPTY
    
    def is_king(self, piece: int) -> bool:
        """Check if piece is a king."""
        return piece == BLACK_KING or piece == WHITE_KING
    
    def promote_piece(self, row: int, col: int):
        """
        Promote a piece to king when it reaches the opponent's back row.
        Black promotes at row 7, White promotes at row 0.
        """
        piece = self.board[row][col]
        
        # Promote BLACK to BLACK_KING at row 7
        if piece == BLACK and row == 7:
            self.board[row][col] = BLACK_KING
            print(f"DEBUG: BLACK piece promoted to KING at ({row}, {col})")
        
        # Promote WHITE to WHITE_KING at row 0
        elif piece == WHITE and row == 0:
            self.board[row][col] = WHITE_KING
            print(f"DEBUG: WHITE piece promoted to KING at ({row}, {col})")
    
    def get_regular_moves(self, row: int, col: int, player: int) -> List[Dict[str, Any]]:
        """
        Get all regular (non-capture) diagonal moves for a piece.
        Returns list of move dictionaries with 'from', 'to', and 'captured' fields.
        """
        moves = []
        piece = self.board[row][col]
        
        # Verify piece belongs to the current player
        if self.get_piece_type(piece) != player:
            return moves
        
        # Get valid directions for this piece
        directions = DIRECTIONS.get(piece, [])
        
        # Check each possible direction
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            
            # Valid if: in bounds, dark square, and empty
            if (self.is_valid_position(new_row, new_col) and 
                self.is_dark_square(new_row, new_col) and 
                self.board[new_row][new_col] == EMPTY):
                
                moves.append({
                    'from': (row, col),
                    'to': (new_row, new_col),
                    'captured': []  # No pieces captured in regular move
                })
        
        return moves
    
    def get_capture_moves(self, row: int, col: int, player: int) -> List[Dict[str, Any]]:
        """
        Get all capture moves (jumps over opponent pieces).
        Returns all possible capture sequences, including multiple jumps.
        This implements the mandatory capture rule.
        """
        capture_sequences = []
        piece = self.board[row][col]
        
        # Verify piece belongs to the current player
        if self.get_piece_type(piece) != player:
            return capture_sequences
        
        # Recursive helper to find capture sequences
        def find_jump_sequences(current_row: int, current_col: int, 
                                jumped_positions: List[Tuple[int, int]], 
                                current_sequence: List[Dict[str, Any]]):
            """
            Recursively find all possible jump sequences from current position.
            jumped_positions tracks where we've already jumped to avoid infinite loops.
            """
            found_jump = False
            directions = DIRECTIONS.get(self.board[current_row][current_col], [])
            
            # Check each possible jump direction
            for dr, dc in directions:
                jump_row = current_row + dr
                jump_col = current_col + dc
                land_row = current_row + 2 * dr
                land_col = current_col + 2 * dc
                
                # Valid jump if:
                # 1. Intermediate position has opponent piece
                # 2. Landing position is empty and in bounds
                # 3. We haven't already been to the landing position in this sequence
                if (self.is_valid_position(jump_row, jump_col) and
                    self.is_valid_position(land_row, land_col) and
                    self.is_dark_square(land_row, land_col) and
                    self.get_piece_type(self.board[jump_row][jump_col]) == self.get_opponent(piece) and
                    self.board[land_row][land_col] == EMPTY and
                    (land_row, land_col) not in jumped_positions):
                    
                    found_jump = True
                    
                    # Create new sequence with this jump
                    new_jumped = jumped_positions + [(land_row, land_col)]
                    new_sequence = current_sequence + [{
                        'from': (current_row, current_col),
                        'to': (land_row, land_col),
                        'captured': [(jump_row, jump_col)]
                    }]
                    
                    # Continue searching for more jumps from landing position
                    find_jump_sequences(land_row, land_col, new_jumped, new_sequence)
            
            # If no more jumps found, add this complete sequence
            if not found_jump and current_sequence:
                capture_sequences.append(current_sequence)
        
        # Start searching from initial position
        find_jump_sequences(row, col, [(row, col)], [])
        
        return capture_sequences
    
    def get_all_moves(self, player: int) -> List[Dict[str, Any]]:
        """
        Get all legal moves for a player.
        If captures are available, only return captures (mandatory capture rule).
        """
        all_moves = []
        capture_moves = []
        regular_moves = []
        
        # Check each square for pieces belonging to this player
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                
                if self.get_piece_type(piece) == player:
                    # Get all capture sequences from this piece
                    captures = self.get_capture_moves(row, col, player)
                    capture_moves.extend(captures)
                    
                    # Get regular moves only if no captures found
                    if not captures:
                        regular_moves.extend(self.get_regular_moves(row, col, player))
        
        # Mandatory capture rule: if captures exist, only return captures
        if capture_moves:
            all_moves = capture_moves
            print(f"DEBUG: get_all_moves - Found {len(capture_moves)} capture sequence(s)")
        else:
            all_moves = regular_moves
            print(f"DEBUG: get_all_moves - Found {len(regular_moves)} regular move(s)")
        
        return all_moves
    
    def apply_move(self, move: Dict[str, Any]) -> bool:
        """
        Execute a move on the board.
        Move can be a single move or a sequence of moves.
        Returns True if move was successfully applied.
        """
        if not move:
            print("DEBUG: apply_move - Empty move rejected")
            return False
        
        # Handle move sequences (multiple jumps)
        moves_list = move if isinstance(move, list) else [move]
        
        for move_step in moves_list:
            from_pos = move_step['from']
            to_pos = move_step['to']
            captured = move_step.get('captured', [])
            
            from_row, from_col = from_pos
            to_row, to_col = to_pos
            
            # Get piece being moved
            piece = self.board[from_row][from_col]
            
            # Move piece to new position
            self.board[to_row][to_col] = piece
            self.board[from_row][from_col] = EMPTY
            
            # Remove captured pieces
            for cap_row, cap_col in captured:
                self.board[cap_row][cap_col] = EMPTY
            
            # Check for promotion
            self.promote_piece(to_row, to_col)
        
        print(f"DEBUG: apply_move - Move applied successfully")
        return True
    
    def check_game_over(self) -> bool:
        """
        Check if game is over (no moves available for current player).
        Returns True if game is over.
        """
        moves = self.get_all_moves(self.current_player)
        
        if not moves:
            self.game_over = True
            # Winner is the other player
            self.winner = WHITE if self.current_player == BLACK else BLACK
            print(f"DEBUG: check_game_over - Game over! Winner: {self.winner}")
            return True
        
        return False
    
    def switch_player(self):
        """Alternate turn to the other player."""
        self.current_player = WHITE if self.current_player == BLACK else BLACK
        print(f"DEBUG: switch_player - Now {self.current_player}'s turn")
    
    def evaluate_board(self) -> float:
        """
        Evaluate board position for AI.
        Positive = better for AI (WHITE), Negative = better for human (BLACK).
        Considers piece count, king value, and board control.
        """
        score = 0
        
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                piece = self.board[row][col]
                
                # Piece values: regular = 10, king = 30
                if piece == WHITE:
                    score += 10
                elif piece == WHITE_KING:
                    score += 30
                elif piece == BLACK:
                    score -= 10
                elif piece == BLACK_KING:
                    score -= 30
                
                # Positional bonuses (center control)
                center_distance = abs(row - 3.5) + abs(col - 3.5)
                position_value = (7 - center_distance) * 0.1
                
                if piece == WHITE or piece == WHITE_KING:
                    score += position_value
                elif piece == BLACK or piece == BLACK_KING:
                    score -= position_value
        
        return score
    
    def minimax(self, depth: int, alpha: float, beta: float, 
                maximizing: bool) -> Tuple[float, Optional[Dict]]:
        """
        Minimax algorithm with alpha-beta pruning for AI decision making.
        maximizing = True for AI (WHITE), False for human (BLACK).
        Returns (score, best_move).
        """
        # Terminal condition: maximum depth or game over
        if depth == 0 or self.game_over:
            return (self.evaluate_board(), None)
        
        moves = self.get_all_moves(WHITE if maximizing else BLACK)
        
        # No moves available = opponent wins
        if not moves:
            if maximizing:
                return (-10000, None)  # AI loses
            else:
                return (10000, None)  # Human loses
        
        best_move = None
        
        if maximizing:  # AI's turn (WHITE)
            max_eval = float('-inf')
            
            for move in moves:
                # Create board copy and apply move
                old_board = copy.deepcopy(self.board)
                old_player = self.current_player
                old_game_over = self.game_over
                
                self.apply_move(move)
                self.switch_player()
                
                # Recursively evaluate position
                eval_score, _ = self.minimax(depth - 1, alpha, beta, False)
                
                # Restore board state
                self.board = old_board
                self.current_player = old_player
                self.game_over = old_game_over
                
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
                
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break  # Alpha-beta pruning
        
        else:  # Human's turn (BLACK)
            min_eval = float('inf')
            
            for move in moves:
                # Create board copy and apply move
                old_board = copy.deepcopy(self.board)
                old_player = self.current_player
                old_game_over = self.game_over
                
                self.apply_move(move)
                self.switch_player()
                
                # Recursively evaluate position
                eval_score, _ = self.minimax(depth - 1, alpha, beta, True)
                
                # Restore board state
                self.board = old_board
                self.current_player = old_player
                self.game_over = old_game_over
                
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
                
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break  # Alpha-beta pruning
        
        return (max_eval if maximizing else min_eval, best_move)
    
    def get_ai_move(self) -> Optional[Dict[str, Any]]:
        """
        AI chooses best move using minimax algorithm.
        Returns the chosen move or None if no moves available.
        Works for both BLACK and WHITE players based on current_player.
        """
        print("DEBUG: get_ai_move - AI is thinking...")
        
        # Determine maximizing based on current player
        # Evaluation function is from WHITE's perspective (positive = good for WHITE)
        # So if current_player is WHITE, we maximize (True); if BLACK, we minimize (False)
        maximizing = (self.current_player == WHITE)
        
        # Get best move from minimax
        score, best_move = self.minimax(AI_DEPTH, float('-inf'), float('inf'), maximizing)
        
        print(f"DEBUG: get_ai_move - AI chose move with score: {score}")
        return best_move


# ==================== UI AND DISPLAY FUNCTIONS ====================
def display_board(board: List[List[int]]):
    """
    Print the checkers board with coordinates and piece indicators.
    Uses row letters (A-H) and column numbers (0-7) for reference.
    """
    print("\n" + "=" * 50)
    print("   CHECKERS BOARD")
    print("=" * 50)
    print("    0  1  2  3  4  5  6  7  (columns)")
    print("   " + "-" * 24)
    
    for row in range(BOARD_SIZE):
        row_letter = chr(ord('A') + row)
        row_display = f"{row_letter} |"
        
        for col in range(BOARD_SIZE):
            piece = board[row][col]
            
            # Display piece or square
            if piece == EMPTY:
                if (row + col) % 2 == 1:  # Dark square
                    row_display += " . "
                else:  # Light square
                    row_display += "   "
            else:
                row_display += f" {PIECE_DISPLAY[piece]} "
        
        row_display += "|"
        print(row_display)
    
    print("   " + "-" * 24)
    print("\nLegend: B=Black, W=White, K=Black King, Q=White King, .=Empty dark square")


def display_progress_bar(progress: float):
    """
    Display a simple text-based progress bar for AI thinking.
    progress: 0.0 to 100.0
    """
    bar_length = 40
    filled = int(bar_length * progress / 100)
    bar = '█' * filled + '░' * (bar_length - filled)
    print(f"\rAI Thinking... [{bar}] {progress:.1f}%", end='', flush=True)


def show_move_options(moves: List[Dict[str, Any]]) -> None:
    """
    Display numbered list of available moves for human player.
    Formats moves as "A1 to B2" style coordinates.
    """
    if not moves:
        print("No legal moves available!")
        return
    
    print("\nAvailable Moves:")
    print("-" * 50)
    
    for i, move in enumerate(moves, 1):
        # Handle move sequences
        if isinstance(move, list):
            move_steps = move
        else:
            move_steps = [move]
        
        # Format first step of move
        from_pos = move_steps[0]['from']
        to_pos = move_steps[-1]['to']
        
        from_row, from_col = from_pos
        to_row, to_col = to_pos
        
        # Convert to human-readable coordinates
        from_coord = f"{chr(ord('A') + from_row)}{from_col}"
        to_coord = f"{chr(ord('A') + to_row)}{to_col}"
        
        # Check for captures
        total_captures = sum(len(step.get('captured', [])) for step in move_steps)
        
        if total_captures > 0:
            print(f"Option {i}: Move {from_coord} to {to_coord} (Capture {total_captures} piece(s))")
        else:
            print(f"Option {i}: Move {from_coord} to {to_coord}")
    
    print("-" * 50)


def parse_user_input(user_input: str, moves: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Parse user input to select a move.
    Accepts: move coordinates (A1B2), or option number (1, 2, 3...).
    """
    user_input = user_input.strip().upper()
    
    # Try parsing as option number
    try:
        option_num = int(user_input)
        if 1 <= option_num <= len(moves):
            return moves[option_num - 1]
    except ValueError:
        pass
    
    # Try parsing as coordinate pair (e.g., "A1B2" or "A1 to B2")
    user_input = user_input.replace('TO', '').replace(' ', '')
    
    if len(user_input) >= 4:
        try:
            # Parse coordinates
            from_row = ord(user_input[0]) - ord('A')
            from_col = int(user_input[1])
            to_row = ord(user_input[2]) - ord('A')
            to_col = int(user_input[3])
            
            from_pos = (from_row, from_col)
            to_pos = (to_row, to_col)
            
            # Find matching move
            for move in moves:
                move_steps = move if isinstance(move, list) else [move]
                
                if (move_steps[0]['from'] == from_pos and 
                    move_steps[-1]['to'] == to_pos):
                    return move
        except (ValueError, IndexError):
            pass
    
    return None


def print_game_result(winner: int):
    """Display game ending message."""
    print("\n" + "=" * 50)
    if winner == BLACK:
        print("🎉 CONGRATULATIONS! You won!")
    elif winner == WHITE:
        print("🤖 AI Wins! Better luck next time!")
    print("=" * 50 + "\n")


# ==================== MAIN GAME LOOP ====================
def main():
    """Main game loop handling turns and user interaction."""
    print("\n" + "=" * 50)
    print("WELCOME TO DIGITAL CHECKERS!")
    print("=" * 50)
    print("\nYou are playing as BLACK (B).")
    print("The AI is playing as WHITE (W).")
    print("BLACK moves first.\n")
    
    # Create game instance
    game = CheckersGame()
    display_board(game.board)
    
    # Main game loop
    while not game.game_over:
        # Check if current player has moves
        if game.check_game_over():
            print_game_result(game.winner)
            break
        
        # Human turn (BLACK)
        if game.current_player == BLACK:
            print("\n>>> YOUR TURN (BLACK) <<<")
            moves = game.get_all_moves(BLACK)
            
            if not moves:
                print("No legal moves available!")
                game.check_game_over()
                break
            
            # Show available moves
            show_move_options(moves)
            
            # Get user input
            while True:
                user_input = input("\nEnter your move (e.g., '1' or 'A1B2'): ").strip()
                
                selected_move = parse_user_input(user_input, moves)
                
                if selected_move:
                    # Handle move sequences for display
                    move_steps = selected_move if isinstance(selected_move, list) else [selected_move]
                    from_pos = move_steps[0]['from']
                    to_pos = move_steps[-1]['to']
                    
                    from_coord = f"{chr(ord('A') + from_pos[0])}{from_pos[1]}"
                    to_coord = f"{chr(ord('A') + to_pos[0])}{to_pos[1]}"
                    
                    total_captures = sum(len(step.get('captured', [])) for step in move_steps)
                    if total_captures > 0:
                        print(f"\nYou chose: Move {from_coord} to {to_coord} (Captures {total_captures} piece(s))")
                    else:
                        print(f"\nYou chose: Move {from_coord} to {to_coord}")
                    
                    # Apply move
                    game.apply_move(selected_move)
                    game.switch_player()
                    break
                else:
                    print("Invalid move! Please try again.")
            
            # Display updated board
            display_board(game.board)
        
        # AI turn (WHITE)
        else:
            print("\n>>> AI TURN (WHITE) <<<")
            print("AI is thinking... Please wait.")
            
            # Get AI move with progress indication
            start_time = time.time()
            ai_move = game.get_ai_move()
            elapsed_time = time.time() - start_time
            
            if ai_move:
                # Display AI's move
                move_steps = ai_move if isinstance(ai_move, list) else [ai_move]
                from_pos = move_steps[0]['from']
                to_pos = move_steps[-1]['to']
                
                from_coord = f"{chr(ord('A') + from_pos[0])}{from_pos[1]}"
                to_coord = f"{chr(ord('A') + to_pos[0])}{to_pos[1]}"
                
                total_captures = sum(len(step.get('captured', [])) for step in move_steps)
                
                if total_captures > 0:
                    print(f"\nAI moves: {from_coord} to {to_coord} (Captures {total_captures} piece(s))")
                else:
                    print(f"\nAI moves: {from_coord} to {to_coord}")
                
                print(f"AI thinking time: {elapsed_time:.2f} seconds")
                
                # Apply move
                game.apply_move(ai_move)
                game.switch_player()
                
                # Display updated board
                display_board(game.board)
            else:
                print("AI has no legal moves!")
                game.check_game_over()
                break
    
    # Final game state
    print("\nGame Over!")
    print("DEBUG: main - Game loop ended")


if __name__ == "__main__":
    # Handle any unexpected errors gracefully
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nGame interrupted by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        print("DEBUG: Exception caught in main")
        import traceback
        traceback.print_exc()
        sys.exit(1)

