#!/usr/bin/env python3
"""
Terminal Chess Game

A complete implementation of chess with AI opponent.
Features:
- Human vs AI gameplay
- Complete chess rules including castling, en passant, and pawn promotion
- Move validation and check/checkmate detection
- Simple AI using minimax with alpha-beta pruning
- Progress visualization for AI thinking

Author: Game Engineer
Date: 2024
"""

import copy
import time
import random
from typing import List, Tuple, Optional, Dict, Any

class ChessGame:
    """Main chess game class handling game state, moves, and AI."""
    
    # Piece symbols for display
    PIECE_SYMBOLS = {
        'P': '♙', 'N': '♘', 'B': '♗', 'R': '♖', 'Q': '♕', 'K': '♔',
        'p': '♟', 'n': '♞', 'b': '♝', 'r': '♜', 'q': '♛', 'k': '♚'
    }
    
    # Piece values for AI evaluation
    PIECE_VALUES = {
        'P': 1, 'N': 3, 'B': 3, 'R': 5, 'Q': 9, 'K': 100,
        'p': 1, 'n': 3, 'b': 3, 'r': 5, 'q': 9, 'k': 100
    }
    
    def __init__(self):
        """Initialize the chess board with starting position."""
        self.board = self._create_initial_board()
        self.current_player = 'white'  # white starts
        self.move_history = []
        self.en_passant_target = None  # Square where en passant capture is possible
        self.castling_rights = {'white': {'kingside': True, 'queenside': True},
                               'black': {'kingside': True, 'queenside': True}}
        self.game_over = False
        self.winner = None
        
    def _create_initial_board(self) -> List[List[str]]:
        """Create and return the initial chess board setup."""
        # Empty board
        board = [['' for _ in range(8)] for _ in range(8)]
        
        # Set up pawns
        for col in range(8):
            board[1][col] = 'P'  # White pawns
            board[6][col] = 'p'  # Black pawns
            
        # Set up other pieces
        # White pieces (uppercase)
        board[0][0] = board[0][7] = 'R'
        board[0][1] = board[0][6] = 'N'
        board[0][2] = board[0][5] = 'B'
        board[0][3] = 'Q'
        board[0][4] = 'K'
        
        # Black pieces (lowercase)
        board[7][0] = board[7][7] = 'r'
        board[7][1] = board[7][6] = 'n'
        board[7][2] = board[7][5] = 'b'
        board[7][3] = 'q'
        board[7][4] = 'k'
        
        return board
    
    def display_board(self):
        """Display the current board state in the terminal."""
        print("\n  " + "   a  b  c  d  e  f  g  h")
        print("  " + "─" * 25)
        
        for row in range(7, -1, -1):
            print(f"{row + 1} │", end="")
            for col in range(8):
                piece = self.board[row][col]
                if piece:
                    symbol = self.PIECE_SYMBOLS[piece]
                    print(f" {symbol} ", end="")
                else:
                    print(" · ", end="")
            print(f"│ {row + 1}")
        
        print("  " + "─" * 25)
        print("  " + "   a  b  c  d  e  f  g  h")
        print(f"\nCurrent player: {self.current_player}")
        
        # Debug: Show game state info
        print(f"DEBUG: en_passant_target: {self.en_passant_target}")
        print(f"DEBUG: castling_rights: {self.castling_rights}")
        print(f"DEBUG: game_over: {self.game_over}, winner: {self.winner}")
    
    def square_to_coords(self, square: str) -> Tuple[int, int]:
        """Convert algebraic notation (e.g., 'e4') to board coordinates."""
        if len(square) != 2:
            raise ValueError(f"Invalid square: {square}")
        col_char, row_char = square[0].lower(), square[1]
        
        col = ord(col_char) - ord('a')
        row = int(row_char) - 1
        
        if not (0 <= col <= 7 and 0 <= row <= 7):
            raise ValueError(f"Invalid square: {square}")
            
        return row, col
    
    def coords_to_square(self, row: int, col: int) -> str:
        """Convert board coordinates to algebraic notation."""
        return f"{chr(ord('a') + col)}{row + 1}"
    
    def get_piece_moves(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Get all possible moves for a piece at given position."""
        piece = self.board[row][col]
        if not piece:
            return []
            
        color = 'white' if piece.isupper() else 'black'
        moves = []
        
        # Pawn moves
        if piece.upper() == 'P':
            direction = 1 if color == 'white' else -1
            start_row = 1 if color == 'white' else 6
            
            # Forward move
            if 0 <= row + direction <= 7 and not self.board[row + direction][col]:
                moves.append((row + direction, col))
                
                # Double move from starting position
                if row == start_row and 0 <= row + 2*direction <= 7 and not self.board[row + 2*direction][col]:
                    moves.append((row + 2*direction, col))
            
            # Captures
            for col_offset in [-1, 1]:
                new_col = col + col_offset
                if 0 <= new_col <= 7 and 0 <= row + direction <= 7:
                    # Normal capture
                    target = self.board[row + direction][new_col]
                    if target and (target.isupper() != piece.isupper()):
                        moves.append((row + direction, new_col))
                    
                    # En passant capture
                    if (row + direction, new_col) == self.en_passant_target:
                        moves.append((row + direction, new_col))
        
        # Knight moves
        elif piece.upper() == 'N':
            knight_moves = [
                (row + 2, col + 1), (row + 2, col - 1),
                (row - 2, col + 1), (row - 2, col - 1),
                (row + 1, col + 2), (row + 1, col - 2),
                (row - 1, col + 2), (row - 1, col - 2)
            ]
            for r, c in knight_moves:
                if 0 <= r <= 7 and 0 <= c <= 7:
                    target = self.board[r][c]
                    if not target or (target.isupper() != piece.isupper()):
                        moves.append((r, c))
        
        # Bishop moves
        elif piece.upper() == 'B':
            directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
            moves.extend(self._get_sliding_moves(row, col, directions))
        
        # Rook moves
        elif piece.upper() == 'R':
            directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            moves.extend(self._get_sliding_moves(row, col, directions))
        
        # Queen moves (combination of bishop and rook)
        elif piece.upper() == 'Q':
            directions = [(1, 1), (1, -1), (-1, 1), (-1, -1), 
                         (1, 0), (-1, 0), (0, 1), (0, -1)]
            moves.extend(self._get_sliding_moves(row, col, directions))
        
        # King moves
        elif piece.upper() == 'K':
            king_moves = [
                (row + 1, col), (row - 1, col), (row, col + 1), (row, col - 1),
                (row + 1, col + 1), (row + 1, col - 1), (row - 1, col + 1), (row - 1, col - 1)
            ]
            for r, c in king_moves:
                if 0 <= r <= 7 and 0 <= c <= 7:
                    target = self.board[r][c]
                    if not target or (target.isupper() != piece.isupper()):
                        moves.append((r, c))
            
            # Castling
            moves.extend(self._get_castling_moves(row, col))
        
        # Filter out moves that would put/leave king in check
        valid_moves = []
        for move_row, move_col in moves:
            if self._is_move_safe(row, col, move_row, move_col):
                valid_moves.append((move_row, move_col))
                
        return valid_moves
    
    def _get_sliding_moves(self, row: int, col: int, directions: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """Get moves for sliding pieces (bishop, rook, queen)."""
        piece = self.board[row][col]
        moves = []
        
        for dr, dc in directions:
            r, c = row + dr, col + dc
            while 0 <= r <= 7 and 0 <= c <= 7:
                target = self.board[r][c]
                if not target:
                    moves.append((r, c))
                elif target.isupper() != piece.isupper():
                    moves.append((r, c))
                    break
                else:
                    break
                r += dr
                c += dc
                
        return moves
    
    def _get_castling_moves(self, row: int, col: int) -> List[Tuple[int, int]]:
        """Get castling moves for the king."""
        piece = self.board[row][col]
        color = 'white' if piece.isupper() else 'black'
        moves = []
        
        # King must not be in check
        if self._is_king_in_check(color):
            return moves
            
        # Kingside castling
        if self.castling_rights[color]['kingside']:
            if (self.board[row][col + 1] == '' and 
                self.board[row][col + 2] == '' and
                not self._is_square_attacked(row, col + 1, color) and
                not self._is_square_attacked(row, col + 2, color)):
                moves.append((row, col + 2))
        
        # Queenside castling
        if self.castling_rights[color]['queenside']:
            if (self.board[row][col - 1] == '' and 
                self.board[row][col - 2] == '' and 
                self.board[row][col - 3] == '' and
                not self._is_square_attacked(row, col - 1, color) and
                not self._is_square_attacked(row, col - 2, color)):
                moves.append((row, col - 2))
                
        return moves
    
    def _is_move_safe(self, start_row: int, start_col: int, end_row: int, end_col: int) -> bool:
        """Check if a move doesn't leave the king in check."""
        # Create a copy of the board and make the move
        temp_board = copy.deepcopy(self.board)
        temp_en_passant = self.en_passant_target
        temp_castling = copy.deepcopy(self.castling_rights)
        
        piece = temp_board[start_row][start_col]
        color = 'white' if piece.isupper() else 'black'
        
        # Make the move on the temp board
        temp_board[end_row][end_col] = piece
        temp_board[start_row][start_col] = ''
        
        # Check if king is in check after the move
        king_in_check = self._is_king_in_check_after_move(temp_board, color)
        
        return not king_in_check
    
    def _is_king_in_check_after_move(self, board: List[List[str]], color: str) -> bool:
        """Check if king of given color is in check on the given board."""
        # Find the king
        king_piece = 'K' if color == 'white' else 'k'
        king_pos = None
        
        for row in range(8):
            for col in range(8):
                if board[row][col] == king_piece:
                    king_pos = (row, col)
                    break
            if king_pos:
                break
                
        if not king_pos:
            return False
            
        # Check if any opponent piece can attack the king
        opponent_color = 'black' if color == 'white' else 'white'
        return self._is_square_attacked_on_board(king_pos[0], king_pos[1], opponent_color, board)
    
    def _is_king_in_check(self, color: str) -> bool:
        """Check if king of given color is in check."""
        return self._is_king_in_check_after_move(self.board, color)
    
    def _is_square_attacked(self, row: int, col: int, defender_color: str) -> bool:
        """Check if a square is attacked by opponent pieces."""
        attacker_color = 'black' if defender_color == 'white' else 'white'
        return self._is_square_attacked_on_board(row, col, attacker_color, self.board)
    
    def _is_square_attacked_on_board(self, row: int, col: int, attacker_color: str, board: List[List[str]]) -> bool:
        """Check if a square is attacked by given color on the given board."""
        # Check for pawn attacks
        direction = 1 if attacker_color == 'black' else -1
        for col_offset in [-1, 1]:
            attack_row = row + direction
            attack_col = col + col_offset
            if 0 <= attack_row <= 7 and 0 <= attack_col <= 7:
                piece = board[attack_row][attack_col]
                if piece and piece.upper() == 'P' and (
                    (attacker_color == 'white' and piece.isupper()) or 
                    (attacker_color == 'black' and piece.islower())):
                    return True
        
        # Check for knight attacks
        knight_moves = [
            (row + 2, col + 1), (row + 2, col - 1),
            (row - 2, col + 1), (row - 2, col - 1),
            (row + 1, col + 2), (row + 1, col - 2),
            (row - 1, col + 2), (row - 1, col - 2)
        ]
        for r, c in knight_moves:
            if 0 <= r <= 7 and 0 <= c <= 7:
                piece = board[r][c]
                if piece and piece.upper() == 'N' and (
                    (attacker_color == 'white' and piece.isupper()) or 
                    (attacker_color == 'black' and piece.islower())):
                    return True
        
        # Check for sliding pieces (bishop, rook, queen)
        directions = [
            [(1, 1), (1, -1), (-1, 1), (-1, -1)],  # Bishop/Queen diagonals
            [(1, 0), (-1, 0), (0, 1), (0, -1)]     # Rook/Queen straight
        ]
        
        for dir_set in directions:
            for dr, dc in dir_set:
                r, c = row + dr, col + dc
                while 0 <= r <= 7 and 0 <= c <= 7:
                    piece = board[r][c]
                    if piece:
                        # Check if it's an attacking piece
                        if (dir_set == directions[0] and piece.upper() in ['B', 'Q']) or \
                           (dir_set == directions[1] and piece.upper() in ['R', 'Q']):
                            if (attacker_color == 'white' and piece.isupper()) or \
                               (attacker_color == 'black' and piece.islower()):
                                return True
                        break  # Piece blocks further squares
                    r += dr
                    c += dc
        
        # Check for king attacks (adjacent squares)
        king_moves = [
            (row + 1, col), (row - 1, col), (row, col + 1), (row, col - 1),
            (row + 1, col + 1), (row + 1, col - 1), (row - 1, col + 1), (row - 1, col - 1)
        ]
        for r, c in king_moves:
            if 0 <= r <= 7 and 0 <= c <= 7:
                piece = board[r][c]
                if piece and piece.upper() == 'K' and (
                    (attacker_color == 'white' and piece.isupper()) or 
                    (attacker_color == 'black' and piece.islower())):
                    return True
        
        return False
    
    def make_move(self, start_square: str, end_square: str, promotion_piece: str = 'Q') -> bool:
        """Make a move from start_square to end_square."""
        print(f"DEBUG: Attempting move {start_square} to {end_square}")
        
        try:
            start_row, start_col = self.square_to_coords(start_square)
            end_row, end_col = self.square_to_coords(end_square)
        except ValueError as e:
            print(f"DEBUG: Invalid square coordinates: {e}")
            return False
        
        piece = self.board[start_row][start_col]
        if not piece:
            print(f"DEBUG: No piece at {start_square}")
            return False
            
        piece_color = 'white' if piece.isupper() else 'black'
        if piece_color != self.current_player:
            print(f"DEBUG: Wrong player. Current: {self.current_player}, Piece: {piece_color}")
            return False
        
        # Check if move is valid
        valid_moves = self.get_piece_moves(start_row, start_col)
        if (end_row, end_col) not in valid_moves:
            print(f"DEBUG: Move not in valid moves: {valid_moves}")
            return False
        
        # Store move info for history
        move_info = {
            'start': start_square,
            'end': end_square,
            'piece': piece,
            'captured': self.board[end_row][end_col]
        }
        
        # Handle special moves
        self._handle_special_moves(start_row, start_col, end_row, end_col, piece)
        
        # Actually move the piece
        self.board[end_row][end_col] = piece
        self.board[start_row][start_col] = ''
        
        # Handle pawn promotion
        if piece.upper() == 'P' and (end_row == 0 or end_row == 7):
            promotion_piece = promotion_piece.upper() if piece_color == 'white' else promotion_piece.lower()
            self.board[end_row][end_col] = promotion_piece
            move_info['promotion'] = promotion_piece
        
        # Update move history
        move_info['board_after'] = copy.deepcopy(self.board)
        self.move_history.append(move_info)
        
        # Switch player
        self.current_player = 'black' if self.current_player == 'white' else 'white'
        
        # Update en passant target (reset if not set by double pawn move)
        if not hasattr(self, '_en_passant_set') or not self._en_passant_set:
            self.en_passant_target = None
        
        # Check for game over conditions
        self._check_game_over()
        
        print(f"DEBUG: Move successful. Current player: {self.current_player}")
        return True
    
    def _handle_special_moves(self, start_row: int, start_col: int, end_row: int, end_col: int, piece: str):
        """Handle special chess moves like castling, en passant, and pawn double moves."""
        piece_color = 'white' if piece.isupper() else 'black'
        
        # Castling
        if piece.upper() == 'K' and abs(start_col - end_col) == 2:
            print("DEBUG: Castling move detected")
            # Kingside castling
            if end_col > start_col:
                # Move rook from h-file to f-file
                rook_col = 7
                new_rook_col = end_col - 1
                rook = self.board[start_row][rook_col]
                self.board[start_row][new_rook_col] = rook
                self.board[start_row][rook_col] = ''
            # Queenside castling
            else:
                # Move rook from a-file to d-file
                rook_col = 0
                new_rook_col = end_col + 1
                rook = self.board[start_row][rook_col]
                self.board[start_row][new_rook_col] = rook
                self.board[start_row][rook_col] = ''
            
            # Remove castling rights
            self.castling_rights[piece_color]['kingside'] = False
            self.castling_rights[piece_color]['queenside'] = False
        
        # Update castling rights if king or rook moves
        if piece.upper() == 'K':
            self.castling_rights[piece_color]['kingside'] = False
            self.castling_rights[piece_color]['queenside'] = False
        elif piece.upper() == 'R':
            if start_col == 0:  # Queenside rook
                self.castling_rights[piece_color]['queenside'] = False
            elif start_col == 7:  # Kingside rook
                self.castling_rights[piece_color]['kingside'] = False
        
        # Pawn double move (set en passant target)
        if piece.upper() == 'P' and abs(start_row - end_row) == 2:
            direction = 1 if piece_color == 'white' else -1
            self.en_passant_target = (start_row + direction, start_col)
            self._en_passant_set = True
        else:
            self._en_passant_set = False
        
        # En passant capture
        if (piece.upper() == 'P' and 
            (end_row, end_col) == self.en_passant_target and 
            start_col != end_col and 
            not self.board[end_row][end_col]):
            print("DEBUG: En passant capture detected")
            # Remove the captured pawn
            captured_pawn_row = start_row  # The pawn that moved is on the same rank as the captured pawn
            captured_pawn_col = end_col
            self.board[captured_pawn_row][captured_pawn_col] = ''
    
    def _check_game_over(self):
        """Check for checkmate, stalemate, or insufficient material."""
        # Check if current player has any legal moves
        has_legal_moves = False
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and ((self.current_player == 'white' and piece.isupper()) or 
                             (self.current_player == 'black' and piece.islower())):
                    if self.get_piece_moves(row, col):
                        has_legal_moves = True
                        break
            if has_legal_moves:
                break
        
        if not has_legal_moves:
            if self._is_king_in_check(self.current_player):
                # Checkmate
                self.game_over = True
                self.winner = 'black' if self.current_player == 'white' else 'white'
                print(f"DEBUG: Checkmate! {self.winner} wins!")
            else:
                # Stalemate
                self.game_over = True
                print("DEBUG: Stalemate! Game is a draw.")
        
        # Check for insufficient material
        if self._is_insufficient_material():
            self.game_over = True
            print("DEBUG: Insufficient material! Game is a draw.")
    
    def _is_insufficient_material(self) -> bool:
        """Check if there's insufficient material to checkmate."""
        pieces = []
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece.upper() != 'K':  # Ignore kings
                    pieces.append(piece.upper())
        
        # King vs king
        if not pieces:
            return True
        
        # King and bishop vs king, or king and knight vs king
        if len(pieces) == 1 and pieces[0] in ['B', 'N']:
            return True
        
        # King and bishop vs king and bishop with bishops on same color
        if len(pieces) == 2 and all(p in ['B'] for p in pieces):
            # This would require checking bishop colors, but simplified for now
            return True
        
        return False
    
    def get_all_legal_moves(self, color: str) -> List[Dict[str, Any]]:
        """Get all legal moves for a given color."""
        moves = []
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and ((color == 'white' and piece.isupper()) or 
                             (color == 'black' and piece.islower())):
                    start_square = self.coords_to_square(row, col)
                    for end_row, end_col in self.get_piece_moves(row, col):
                        end_square = self.coords_to_square(end_row, end_col)
                        moves.append({
                            'start': start_square,
                            'end': end_square,
                            'piece': piece,
                            'start_coords': (row, col),
                            'end_coords': (end_row, end_col)
                        })
        return moves

class ChessAI:
    """Simple chess AI using minimax with alpha-beta pruning."""
    
    def __init__(self, game: ChessGame, depth: int = 3):
        self.game = game
        self.depth = depth
        self.nodes_evaluated = 0
    
    def find_best_move(self) -> Optional[Dict[str, Any]]:
        """Find the best move for the current AI player."""
        print(f"\nAI is thinking (depth {self.depth})...")
        self.nodes_evaluated = 0
        
        color = 'black'  # AI always plays black in this implementation
        legal_moves = self.game.get_all_legal_moves(color)
        
        if not legal_moves:
            return None
        
        best_move = None
        best_value = float('-inf')
        
        # Show progress for AI thinking
        total_moves = len(legal_moves)
        
        for i, move in enumerate(legal_moves):
            # Create a copy of the game and make the move
            temp_game = copy.deepcopy(self.game)
            temp_game.make_move(move['start'], move['end'])
            
            # Evaluate the position
            value = self._minimax(temp_game, self.depth - 1, float('-inf'), float('inf'), False)
            
            # Update best move if better
            if value > best_value:
                best_value = value
                best_move = move
            
            # Show progress
            progress = (i + 1) / total_moves * 100
            self._show_progress_bar(progress, f"Evaluating move {i+1}/{total_moves}")
            self.nodes_evaluated += 1
        
        print(f"\nDEBUG: AI evaluated {self.nodes_evaluated} nodes")
        print(f"DEBUG: Best move value: {best_value}")
        return best_move
    
    def _minimax(self, game: ChessGame, depth: int, alpha: float, beta: float, maximizing: bool) -> float:
        """Minimax algorithm with alpha-beta pruning."""
        if depth == 0 or game.game_over:
            return self._evaluate_board(game)
        
        color = 'black' if maximizing else 'white'
        legal_moves = game.get_all_legal_moves(color)
        
        if maximizing:
            max_eval = float('-inf')
            for move in legal_moves:
                temp_game = copy.deepcopy(game)
                temp_game.make_move(move['start'], move['end'])
                eval = self._minimax(temp_game, depth - 1, alpha, beta, False)
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
                self.nodes_evaluated += 1
            return max_eval
        else:
            min_eval = float('inf')
            for move in legal_moves:
                temp_game = copy.deepcopy(game)
                temp_game.make_move(move['start'], move['end'])
                eval = self._minimax(temp_game, depth - 1, alpha, beta, True)
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
                self.nodes_evaluated += 1
            return min_eval
    
    def _evaluate_board(self, game: ChessGame) -> float:
        """Evaluate the board position from black's perspective."""
        score = 0
        
        # Material score
        for row in range(8):
            for col in range(8):
                piece = game.board[row][col]
                if piece:
                    value = ChessGame.PIECE_VALUES[piece]
                    if piece.islower():  # Black pieces (AI)
                        score += value
                    else:  # White pieces (human)
                        score -= value
        
        # Position bonuses (simplified)
        # Add small bonuses for center control, development, etc.
        
        return score
    
    def _show_progress_bar(self, progress: float, status: str = ""):
        """Show a progress bar for AI thinking."""
        bar_length = 30
        filled_length = int(bar_length * progress / 100)
        bar = '█' * filled_length + '░' * (bar_length - filled_length)
        print(f'\r[{bar}] {progress:.1f}% {status}', end='', flush=True)

def main():
    """Main game loop."""
    print("=== Terminal Chess ===")
    print("You are playing as White (uppercase pieces)")
    print("AI is playing as Black (lowercase pieces)")
    print("Enter moves in algebraic notation (e.g., 'e2 e4')")
    print("Type 'quit' to exit the game\n")
    
    game = ChessGame()
    ai = ChessAI(game, depth=3)
    
    while not game.game_over:
        game.display_board()
        
        if game.current_player == 'white':
            # Human player's turn
            while True:
                try:
                    move_input = input("\nYour move (e.g., 'e2 e4'): ").strip()
                    
                    if move_input.lower() == 'quit':
                        print("Thanks for playing!")
                        return
                    
                    if not move_input:
                        continue
                    
                    # Parse move input
                    squares = move_input.split()
                    if len(squares) != 2:
                        print("Invalid input. Please use format: 'e2 e4'")
                        continue
                    
                    start_square, end_square = squares
                    
                    # Validate and make move
                    if game.make_move(start_square, end_square):
                        break
                    else:
                        print("Invalid move. Try again.")
                        
                except (ValueError, IndexError) as e:
                    print(f"Error: {e}. Please use format: 'e2 e4'")
        
        else:
            # AI's turn
            time.sleep(1)  # Small delay for better UX
            
            best_move = ai.find_best_move()
            if best_move:
                print(f"\nAI moves: {best_move['start']} to {best_move['end']}")
                game.make_move(best_move['start'], best_move['end'])
            else:
                print("AI has no legal moves!")
                break
    
    # Game over
    game.display_board()
    if game.winner:
        print(f"\n*** Game Over! {game.winner.capitalize()} wins! ***")
    else:
        print("\n*** Game Over! It's a draw! ***")

if __name__ == "__main__":
    main()