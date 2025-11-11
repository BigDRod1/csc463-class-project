#!/usr/bin/env python3
"""
Terminal Checkers Game
Human vs AI implementation with mandatory jump rules and king promotion
"""

import copy
import random
import sys
import time
from typing import List, Tuple, Dict, Optional

class CheckersGame:
    def __init__(self):
        self.board = self.initialize_board()
        self.current_player = 'B'  # Black moves first
        self.game_over = False
        self.winner = None
        self.debug = True
        
    def initialize_board(self) -> List[List[Optional[str]]]:
        """Create and setup the initial board state"""
        board = [[None for _ in range(8)] for _ in range(8)]
        
        # Setup black pieces (B) - rows 0-2
        for row in range(3):
            for col in range(8):
                if (row + col) % 2 == 1:  # Only dark squares
                    board[row][col] = 'B'
        
        # Setup red pieces (R) - rows 5-7  
        for row in range(5, 8):
            for col in range(8):
                if (row + col) % 2 == 1:  # Only dark squares
                    board[row][col] = 'R'
                    
        return board
    
    def print_board(self):
        """Display the current board state"""
        print("\n   " + " ".join([str(i) for i in range(8)]))
        print("  " + "-" * 17)
        
        for row in range(8):
            print(f"{row}| ", end="")
            for col in range(8):
                if self.board[row][col] is None:
                    if (row + col) % 2 == 0:
                        print(" ", end=" ")  # Light square
                    else:
                        print(".", end=" ")  # Empty dark square
                else:
                    piece = self.board[row][col]
                    if piece.upper() == piece:  # King
                        print(f"{piece}*", end="")
                    else:  # Regular piece
                        print(f"{piece}", end=" ")
            print(f"|{row}")
        
        print("  " + "-" * 17)
        print("   " + " ".join([str(i) for i in range(8)]))
        print(f"\nCurrent Player: {'Black (B)' if self.current_player == 'B' else 'Red (R)'}")
        
        if self.debug:
            self._debug_state()
    
    def _debug_state(self):
        """Print debug information about game state"""
        black_pieces = sum(1 for row in self.board for piece in row if piece and piece.upper() == 'B')
        red_pieces = sum(1 for row in self.board for piece in row if piece and piece.upper() == 'R')
        print(f"DEBUG - Black: {black_pieces}, Red: {red_pieces}, Player: {self.current_player}")
    
    def is_valid_position(self, row: int, col: int) -> bool:
        """Check if position is within board bounds"""
        return 0 <= row < 8 and 0 <= col < 8
    
    def get_piece_moves(self, row: int, col: int) -> List[Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]]:
        """Get all possible moves for a piece at given position"""
        piece = self.board[row][col]
        if not piece:
            return []
        
        is_black = piece.upper() == 'B'
        is_king = piece == piece.upper()
        
        # Check for mandatory jumps first
        jumps = self._get_jumps_for_piece(row, col, is_black, is_king)
        if jumps:
            return jumps
        
        # Regular moves if no jumps available
        return self._get_regular_moves(row, col, is_black, is_king)
    
    def _get_regular_moves(self, row: int, col: int, is_black: bool, is_king: bool) -> List[Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]]:
        """Get regular diagonal moves for a piece"""
        moves = []
        directions = []
        
        # Black moves down, Red moves up, Kings move both ways
        if is_black or is_king:
            directions.extend([(1, -1), (1, 1)])  # Down-left, Down-right
        if not is_black or is_king:
            directions.extend([(-1, -1), (-1, 1)])  # Up-left, Up-right
        
        for dr, dc in directions:
            new_row, new_col = row + dr, col + dc
            if (self.is_valid_position(new_row, new_col) and 
                self.board[new_row][new_col] is None):
                moves.append(([(row, col), (new_row, new_col)], []))
                
        return moves
    
    def _get_jumps_for_piece(self, row: int, col: int, is_black: bool, is_king: bool, 
                           visited: Optional[set] = None) -> List[Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]]:
        """Recursively find all jump sequences for a piece"""
        if visited is None:
            visited = set()
            
        jumps = []
        directions = []
        
        if is_black or is_king:
            directions.extend([(2, -2), (2, 2)])  # Down-left jump, Down-right jump
        if not is_black or is_king:
            directions.extend([(-2, -2), (-2, 2)])  # Up-left jump, Up-right jump
        
        for dr, dc in directions:
            jump_row, jump_col = row + dr, col + dc
            mid_row, mid_col = row + dr//2, col + dc//2
            
            # Check if jump is valid
            if (self.is_valid_position(jump_row, jump_col) and
                self.board[jump_row][jump_col] is None and
                self.board[mid_row][mid_col] is not None and
                self.board[mid_row][mid_col].upper() != self.board[row][col].upper() and
                (mid_row, mid_col) not in visited):
                
                # Store captured piece position
                captured = [(mid_row, mid_col)]
                
                # Check for subsequent jumps
                original_piece = self.board[row][col]
                original_mid = self.board[mid_row][mid_col]
                
                # Simulate the jump
                self.board[jump_row][jump_col] = self.board[row][col]
                self.board[row][col] = None
                self.board[mid_row][mid_col] = None
                
                # Check for promotion
                if (is_black and jump_row == 7) or (not is_black and jump_row == 0):
                    self.board[jump_row][jump_col] = self.board[jump_row][jump_col].upper()
                
                # Find subsequent jumps
                new_visited = visited.copy()
                new_visited.add((mid_row, mid_col))
                subsequent_jumps = self._get_jumps_for_piece(jump_row, jump_col, is_black, 
                                                           self.board[jump_row][jump_col] == self.board[jump_row][jump_col].upper(),
                                                           new_visited)
                
                # Restore board state
                self.board[row][col] = original_piece
                self.board[mid_row][mid_col] = original_mid
                self.board[jump_row][jump_col] = None
                
                if subsequent_jumps:
                    for sub_seq, sub_captured in subsequent_jumps:
                        full_sequence = [(row, col)] + sub_seq
                        full_captured = captured + sub_captured
                        jumps.append((full_sequence, full_captured))
                else:
                    jumps.append(([(row, col), (jump_row, jump_col)], captured))
        
        return jumps
    
    def get_all_possible_moves(self) -> List[Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]]:
        """Get all possible moves for current player"""
        all_moves = []
        has_jumps = False
        
        # First check for jumps (mandatory)
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece.upper() == self.current_player:
                    jumps = self._get_jumps_for_piece(row, col, 
                                                    piece.upper() == 'B', 
                                                    piece == piece.upper())
                    if jumps:
                        has_jumps = True
                        all_moves.extend(jumps)
        
        # If no jumps, get regular moves
        if not has_jumps:
            for row in range(8):
                for col in range(8):
                    piece = self.board[row][col]
                    if piece and piece.upper() == self.current_player:
                        moves = self._get_regular_moves(row, col, 
                                                       piece.upper() == 'B', 
                                                       piece == piece.upper())
                        all_moves.extend(moves)
        
        return all_moves
    
    def make_move(self, move_sequence: List[Tuple[int, int]], captured: List[Tuple[int, int]]) -> bool:
        """Execute a move on the board"""
        if not move_sequence or len(move_sequence) < 2:
            return False
        
        start_row, start_col = move_sequence[0]
        piece = self.board[start_row][start_col]
        
        if not piece or piece.upper() != self.current_player:
            return False
        
        # Move the piece through the sequence
        for i in range(1, len(move_sequence)):
            from_row, from_col = move_sequence[i-1]
            to_row, to_col = move_sequence[i]
            
            self.board[to_row][to_col] = self.board[from_row][from_col]
            self.board[from_row][from_col] = None
        
        # Remove captured pieces
        for cap_row, cap_col in captured:
            self.board[cap_row][cap_col] = None
        
        # Check for king promotion
        final_row, final_col = move_sequence[-1]
        piece = self.board[final_row][final_col]
        if piece and ((piece.upper() == 'B' and final_row == 7) or 
                     (piece.upper() == 'R' and final_row == 0)):
            self.board[final_row][final_col] = piece.upper()
        
        # Switch player
        self.current_player = 'R' if self.current_player == 'B' else 'B'
        
        # Check game over condition
        self._check_game_over()
        
        if self.debug:
            print(f"DEBUG - Move executed: {move_sequence}, Captured: {captured}")
            
        return True
    
    def _check_game_over(self):
        """Check if game has ended"""
        moves = self.get_all_possible_moves()
        black_pieces = sum(1 for row in self.board for piece in row if piece and piece.upper() == 'B')
        red_pieces = sum(1 for row in self.board for piece in row if piece and piece.upper() == 'R')
        
        if black_pieces == 0 or (self.current_player == 'B' and not moves):
            self.game_over = True
            self.winner = 'R'
        elif red_pieces == 0 or (self.current_player == 'R' and not moves):
            self.game_over = True
            self.winner = 'B'


class CheckersAI:
    def __init__(self, difficulty: int = 3):
        self.difficulty = difficulty  # 1-5, higher = smarter
        
    def evaluate_board(self, board: List[List[Optional[str]]], player: str) -> float:
        """Evaluate the board state for the given player"""
        score = 0
        opponent = 'R' if player == 'B' else 'B'
        
        for row in range(8):
            for col in range(8):
                piece = board[row][col]
                if piece:
                    piece_player = piece.upper()
                    is_king = piece == piece.upper()
                    
                    # Piece value
                    value = 3 if is_king else 1
                    
                    # Position bonus - center control
                    center_bonus = 4 - min(abs(row - 3.5), abs(row - 4.5))
                    
                    # Back row defense bonus
                    defense_bonus = 0
                    if (piece_player == 'B' and row == 0) or (piece_player == 'R' and row == 7):
                        defense_bonus = 2
                    
                    # King row advancement bonus
                    advancement = row if piece_player == 'B' else 7 - row
                    
                    if piece_player == player:
                        score += value * 10 + center_bonus + defense_bonus + advancement
                    else:
                        score -= value * 10 + center_bonus + defense_bonus + advancement
        
        return score
    
    def minimax(self, game: CheckersGame, depth: int, alpha: float, beta: float, 
                maximizing_player: bool, progress: List, total_nodes: List) -> Tuple[float, Optional[tuple]]:
        """Minimax algorithm with alpha-beta pruning"""
        if depth == 0 or game.game_over:
            return self.evaluate_board(game.board, 'B' if maximizing_player else 'R'), None
        
        moves = game.get_all_possible_moves()
        if not moves:
            return self.evaluate_board(game.board, 'B' if maximizing_player else 'R'), None
        
        best_move = None
        
        if maximizing_player:
            max_eval = float('-inf')
            for move in moves:
                # Update progress
                progress[0] += 1
                if progress[0] % 100 == 0:
                    self._update_progress(progress[0], total_nodes[0])
                
                game_copy = copy.deepcopy(game)
                game_copy.make_move(move[0], move[1])
                eval_score, _ = self.minimax(game_copy, depth - 1, alpha, beta, False, progress, total_nodes)
                
                if eval_score > max_eval:
                    max_eval = eval_score
                    best_move = move
                
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
                    
            return max_eval, best_move
        else:
            min_eval = float('inf')
            for move in moves:
                # Update progress
                progress[0] += 1
                if progress[0] % 100 == 0:
                    self._update_progress(progress[0], total_nodes[0])
                
                game_copy = copy.deepcopy(game)
                game_copy.make_move(move[0], move[1])
                eval_score, _ = self.minimax(game_copy, depth - 1, alpha, beta, True, progress, total_nodes)
                
                if eval_score < min_eval:
                    min_eval = eval_score
                    best_move = move
                
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
                    
            return min_eval, best_move
    
    def _update_progress(self, current: int, total: int):
        """Display AI thinking progress"""
        if total > 0:
            percentage = min(100, int((current / total) * 100))
            bar_length = 20
            filled = int(bar_length * percentage / 100)
            bar = '█' * filled + '░' * (bar_length - filled)
            print(f"\rAI Thinking: [{bar}] {percentage}%", end="", flush=True)
    
    def get_best_move(self, game: CheckersGame) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:
        """Get the best move for the AI"""
        print("\nAI is thinking...")
        
        # Estimate total nodes for progress bar
        moves = game.get_all_possible_moves()
        if not moves:
            return [], []
        
        # Simple estimation of search space
        depth = min(4, self.difficulty)
        estimated_nodes = sum(len(moves) ** i for i in range(1, depth + 1))
        total_nodes = [estimated_nodes]
        progress = [0]
        
        start_time = time.time()
        _, best_move = self.minimax(game, depth, float('-inf'), float('inf'), True, progress, total_nodes)
        end_time = time.time()
        
        # Complete progress bar
        print(f"\rAI Thinking: [████████████████████] 100% - Found in {end_time - start_time:.1f}s")
        
        if not best_move:
            # Fallback: choose random move
            best_move = random.choice(moves)
            print("DEBUG - Using random move as fallback")
        
        return best_move


def position_to_coords(pos: str) -> Tuple[int, int]:
    """Convert algebraic notation to coordinates (e.g., 'A1' to (0,0))"""
    if len(pos) != 2:
        return None
    col_char, row_char = pos[0].upper(), pos[1]
    col = ord(col_char) - ord('A')
    row = int(row_char)
    return (row, col) if 0 <= row < 8 and 0 <= col < 8 else None


def coords_to_position(row: int, col: int) -> str:
    """Convert coordinates to algebraic notation"""
    return f"{chr(ord('A') + col)}{row}"


def main():
    """Main game loop"""
    print("=" * 50)
    print("        TERMINAL CHECKERS - BLACK vs RED")
    print("=" * 50)
    print("Rules:")
    print("- Black (B) moves first, Red (R) is AI")
    print("- * indicates a King piece")
    print("- Jumps are mandatory when available")
    print("- Pieces become Kings when reaching opponent's back row")
    print("- Enter moves as 'A1 B2' or 'A1 to B2'")
    print("- Type 'quit' to exit, 'help' for moves")
    print("=" * 50)
    
    game = CheckersGame()
    ai = CheckersAI(difficulty=3)
    
    while not game.game_over:
        game.print_board()
        
        if game.current_player == 'B':
            # Human player's turn
            moves = game.get_all_possible_moves()
            if not moves:
                print("No moves available! Game over.")
                break
            
            print(f"\nAvailable moves ({len(moves)} options):")
            for i, (move_seq, captured) in enumerate(moves[:10]):  # Show first 10 moves
                move_str = " to ".join(coords_to_position(r, c) for r, c in move_seq)
                print(f"Option {i+1}: {move_str}")
            if len(moves) > 10:
                print(f"... and {len(moves) - 10} more moves")
            
            while True:
                user_input = input("\nYour move (e.g., 'A2 B3' or '1' for option 1): ").strip()
                
                if user_input.lower() == 'quit':
                    print("Thanks for playing!")
                    return
                elif user_input.lower() == 'help':
                    print("\nEnter moves in one of these formats:")
                    print("- Algebraic: 'A2 B3' (move from A2 to B3)")
                    print("- Option number: '1' (use Option 1 from list)")
                    print("- 'quit' to exit game")
                    continue
                
                # Try to parse as option number
                if user_input.isdigit():
                    option_num = int(user_input) - 1
                    if 0 <= option_num < len(moves):
                        move_seq, captured = moves[option_num]
                        break
                    else:
                        print(f"Invalid option. Choose 1-{len(moves)}")
                        continue
                
                # Try to parse as algebraic notation
                parts = user_input.replace('to', ' ').split()
                if len(parts) >= 2:
                    start_pos = position_to_coords(parts[0])
                    end_pos = position_to_coords(parts[1])
                    
                    if start_pos and end_pos:
                        # Find matching move
                        for move_seq, captured in moves:
                            if move_seq[0] == start_pos and move_seq[-1] == end_pos:
                                break
                        else:
                            move_seq, captured = None, None
                        
                        if move_seq:
                            break
                        else:
                            print("Invalid move. That move is not available.")
                    else:
                        print("Invalid coordinates. Use format like 'A1 B2'")
                else:
                    print("Invalid input. Use 'A1 B2' format or option number.")
            
            # Execute the move
            if game.make_move(move_seq, captured):
                print(f"Move executed: {' → '.join(coords_to_position(r, c) for r, c in move_seq)}")
            else:
                print("Error executing move!")
        
        else:
            # AI's turn
            print("\nAI's turn...")
            move_seq, captured = ai.get_best_move(game)
            
            if move_seq:
                move_str = " → ".join(coords_to_position(r, c) for r, c in move_seq)
                print(f"AI moves: {move_str}")
                
                if not game.make_move(move_seq, captured):
                    print("Error with AI move!")
            else:
                print("AI has no moves available!")
                break
            
            # Small delay for better UX
            time.sleep(1)
    
    # Game over
    game.print_board()
    print("\n" + "=" * 50)
    if game.winner == 'B':
        print("🎉 CONGRATULATIONS! You won!")
    else:
        print("🤖 AI wins! Better luck next time!")
    print("=" * 50)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Thanks for playing!")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Please restart the game.")