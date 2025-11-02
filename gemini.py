import sys
import time
import copy

# --- I. Constants and Setup ---

# Game Board Dimensions
ROWS = 8
COLS = 8

# Player Colors (used for internal logic)
BLACK = 1  # AI Player
WHITE = 2  # Human Player

# Algebraic Notation Mappings
# Col A maps to index 0, Col H maps to index 7
COL_MAP = {ch: i for i, ch in enumerate('ABCDEFGH')}
INV_COL_MAP = {v: k for k, v in COL_MAP.items()}

# Direction vectors for moves/jumps (dr, dc)
# Men: only forward (based on color direction)
# Kings: forward and backward
# (Row 0 is AI/Black side, Row 7 is Human/White side)

# Standard diagonal movements (all 4 directions)
# (r-1, c-1), (r-1, c+1) -> Up/Forward for White
# (r+1, c-1), (r+1, c+1) -> Down/Forward for Black
ALL_DIRECTIONS = [
    (-1, -1), (-1, 1),
    (1, -1), (1, 1)
]

# --- II. Core Data Structures ---

class Piece:
    """
    Represents a single game piece (Man or King).
    """
    def __init__(self, row, col, color):
        """Initializes a piece at the given position and color."""
        self.row = row
        self.col = col
        self.color = color
        self.king = False
        # print("DEBUG: Piece initialized.")

    def __repr__(self):
        """String representation for debugging."""
        symbol = 'B' if self.color == BLACK else 'W'
        return symbol + ('K' if self.king else 'M')

    def get_symbol(self):
        """Returns the character symbol for terminal display."""
        if self.color == BLACK:
            return 'k' if self.king else 'b'
        else: # WHITE
            return 'K' if self.king else 'w'

    def is_man(self):
        """Checks if the piece is a regular man."""
        return not self.king

    def get_direction(self):
        """
        Returns the forward direction (row change) for a Man.
        Black moves DOWN (positive row index). White moves UP (negative row index).
        """
        return 1 if self.color == BLACK else -1

    def move_to(self, row, col):
        """Updates the piece's coordinates."""
        self.row = row
        self.col = col
        # print(f"DEBUG: Piece moved to ({row}, {col}).")

class Move:
    """
    Represents a single atomic move, potentially a multi-jump sequence.
    This structure is crucial for state make/unmake operations in the AI.
    """
    def __init__(self, start_r, start_c, end_r, end_c, path=None, captured_pieces=None, piece_to_move=None):
        self.start_r = start_r
        self.start_c = start_c
        self.end_r = end_r
        self.end_c = end_c
        
        # Path is a list of coordinates [(r1, c1), (r2, c2),...] for multi-jumps
        self.path = path if path is not None else []
        # Captured pieces stores (piece_object, original_r, original_c)
        self.captured_pieces = captured_pieces if captured_pieces is not None else []
        
        # State tracking for unmake_move
        self.piece_to_move = piece_to_move
        self.was_kinged = False
        self.was_king = piece_to_move.king if piece_to_move else False

    def __repr__(self):
        """Generates the human-readable algebraic notation for the move sequence."""
        start_ref = Board._index_to_ref(self.start_r, self.start_c)
        end_ref = Board._index_to_ref(self.end_r, self.end_c)
        
        action = "Jumps" if self.is_jump() else "Moves"
        
        if len(self.path) > 2: # Multi-jump
            # Multi-jump sequence: Start -> Intermediate ->... -> End
            path_str = " -> ".join([Board._index_to_ref(r, c) for r, c in self.path])
            return f"{action} {path_str}"
        
        # Single move or single jump
        return f"{action} {start_ref} to {end_ref}"
        
    def is_jump(self):
        """Returns true if the move involves at least one capture."""
        return bool(self.captured_pieces)
        
    def get_piece(self):
        """Returns the piece object being moved."""
        return self.piece_to_move

class Board:
    """
    Manages the game state, rules, and display.
    """
    def __init__(self):
        """
        Initializes the 8x8 board and places the starting pieces.
        Crucially uses list comprehension to avoid the common bug of shared references.
        """
        # [FIXED] This was the main SyntaxError
        self.matrix = [[None for _ in range(COLS)] for _ in range(ROWS)] # State integrity [1]
        self.setup_pieces()
        # print("DEBUG: Board initialized.")

    def setup_pieces(self):
        """Places 12 men for each player."""
        # White (Human) pieces start on rows 5, 6, 7 (closest to the user)
        for r in range(5, 8):
            for c in range(COLS):
                # Pieces only placed on dark squares (r+c is odd)
                if (r + c) % 2 != 0:
                    self.matrix[r][c] = Piece(r, c, WHITE)

        # Black (AI) pieces start on rows 0, 1, 2
        for r in range(3):
            for c in range(COLS):
                if (r + c) % 2 != 0:
                    self.matrix[r][c] = Piece(r, c, BLACK)
        # print("DEBUG: Pieces placed on board.")

    @staticmethod
    def _index_to_ref(r, c):
        """Converts internal (row, col) index to algebraic notation (e.g., A1, H8)."""
        if not (0 <= c < COLS):
                 # This should not happen if called correctly but good for debugging
            return "ERR" 

        col_letter = INV_COL_MAP.get(c, 'Z')
        # Row 7 is 1, Row 0 is 8 (Standard Checkers/Chess board numbering)
        row_number = 8 - r 
        return f"{col_letter}{row_number}"
        # print("DEBUG: Index converted to algebraic reference.") # Unreachable code

    def draw(self):
        """Renders the board to the terminal using ASCII."""
        
        # Header (A B C D E F G H)
        sys.stdout.write("    A B C D E F G H\n")
        sys.stdout.write("  +-----------------+\n")

        for r in range(ROWS):
            # Row number (8 down to 1)
            sys.stdout.write(f"{8 - r} | ")
            
            for c in range(COLS):
                piece = self.matrix[r][c]
                
                # Checkered pattern: dark squares are playable, light squares are marked with '░'
                # Checkers is played only on dark squares. (r+c) % 2!= 0 is a dark square
                if (r + c) % 2 == 0:
                    # Light squares are marked as '░'
                    sys.stdout.write("░ ")
                else:
                    if piece:
                        # Piece symbol: w/b for Man, W/B for King
                        sys.stdout.write(f"{piece.get_symbol()} ")
                    else:
                        # Empty dark square
                        sys.stdout.write(". ")
            
            sys.stdout.write(f"| {8 - r}\n")

        sys.stdout.write("  +-----------------+\n")
        sys.stdout.write("    A B C D E F G H\n")
        sys.stdout.flush()
        # print("DEBUG: Board display executed.")


    def make_move(self, move: Move):
        """
        Executes a move sequence on the board.
        This modifies the single board object (optimization for AI search).[2]
        """
        r1, c1 = move.start_r, move.start_c
        r2, c2 = move.end_r, move.end_c
        piece = self.matrix[r1][c1]
        
        if not piece:
            raise ValueError(f"No piece at start position {r1, c1}")

        # 1. Remove all captured pieces
        for captured_piece, _, _ in move.captured_pieces:
            # We must find the captured piece's position on the board before removal
            # The 'captured_pieces' list only stores the *original* position
            # This is complex, so we ensure the `Move` object records the *current* location of the captured piece if possible.
            # However, for simplicity and reliance on the *jump* mechanism, we just clear the positions *between* path steps.
            
            # Since the logic generates moves by jumping to the target, the captured piece
            # is always exactly between two steps in the path.
            for i in range(len(move.path) - 1):
                (pr1, pc1) = move.path[i]
                (pr2, pc2) = move.path[i+1]
                
                # Captured piece location (midpoint of a jump step)
                mid_r = (pr1 + pr2) // 2
                mid_c = (pc1 + pc2) // 2
                
                # Check if the piece at the midpoint matches the captured piece object
                if self.matrix[mid_r][mid_c] == captured_piece:
                    self.matrix[mid_r][mid_c] = None
                    # We found and removed it, break inner loop to check the next captured piece
                    break

        # 2. Move the piece
        self.matrix[r2][c2] = piece
        self.matrix[r1][c1] = None
        piece.move_to(r2, c2)

        # 3. Handle Promotion
        target_king_row = 0 if piece.color == WHITE else 7
        if r2 == target_king_row and piece.is_man():
            piece.king = True
            move.was_kinged = True # Log for unmake
            # print(f"DEBUG: Piece at {r2, c2} Kinged.")
            
        # print("DEBUG: Move executed successfully.")

    def unmake_move(self, move: Move):
        """
        Reverses a move to restore the previous board state (essential for Minimax).[2]
        """
        r2, c2 = move.end_r, move.end_c
        r1, c1 = move.start_r, move.start_c
        piece = self.matrix[r2][c2]

        if not piece:
            raise ValueError(f"No piece found at end position {r2, c2} during unmake.")

        # 1. Reverse Kinging
        if move.was_kinged:
            piece.king = False
            # print(f"DEBUG: Kinging reversed for piece at {r2, c2}.")

        # 2. Move the piece back
        self.matrix[r1][c1] = piece
        self.matrix[r2][c2] = None
        piece.move_to(r1, c1)
        
        # 3. Restore all captured pieces
        for captured_piece, cap_r, cap_c in move.captured_pieces:
            # Ensure the piece object knows its original location (redundant but safe)
            captured_piece.row = cap_r
            captured_piece.col = cap_c
            self.matrix[cap_r][cap_c] = captured_piece
            # print(f"DEBUG: Captured piece restored at {cap_r, cap_c}.")

        # print("DEBUG: Move reversed successfully.")

    # --- III. Move Generation (Rules Engine) ---
    
    def get_all_pieces(self, color):
        """Returns a list of all pieces belonging to the specified color."""
        pieces = [] # [FIXED]
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.matrix[r][c]
                if piece and piece.color == color:
                    pieces.append(piece)
        return pieces
        # print("DEBUG: All pieces retrieved.") # Unreachable code

    def get_all_legal_moves(self, color):
        """
        Generates all legal moves for the current player.
        Enforces the mandatory capture rule (jumps must be taken).
        """
        all_moves = [] # [FIXED]
        
        # 1. Search for all possible jump sequences first (Mandatory Rule)
        for piece in self.get_all_pieces(color):
            jumps = self._find_all_jumps(piece.row, piece.col, color, 
                                        path=[(piece.row, piece.col)], captured_pieces=[], piece_to_move=piece) # [FIXED]
            all_moves.extend(jumps)

        # 2. If jumps exist, ONLY return jumps [3]
        if all_moves:
            # print(f"DEBUG: {len(all_moves)} mandatory jump moves found.")
            return all_moves

        # 3. If no jumps, search for standard moves
        for piece in self.get_all_pieces(color):
            standard_moves = self._find_standard_moves(piece)
            all_moves.extend(standard_moves)
            
        # print(f"DEBUG: {len(all_moves)} standard moves found.")
        return all_moves

    def _is_valid(self, r, c):
        """Checks if coordinates are within the board bounds."""
        return 0 <= r < ROWS and 0 <= c < COLS

    def _find_standard_moves(self, piece):
        """Generates single-step diagonal moves for a piece."""
        moves = [] # [FIXED]
        
        # Determine possible directions
        possible_dirs = ALL_DIRECTIONS
        if piece.is_man():
            # Filter directions to only include 'forward' moves for a Man
            forward_dir = piece.get_direction()
            possible_dirs = [d for d in ALL_DIRECTIONS if d[0] == forward_dir] # [FIXED]
            
        for dr, dc in possible_dirs:
            r2, c2 = piece.row + dr, piece.col + dc
            
            if self._is_valid(r2, c2) and self.matrix[r2][c2] is None:
                # Valid one-step diagonal move to an empty square
                move = Move(piece.row, piece.col, r2, c2, path=[(piece.row, piece.col), (r2, c2)], piece_to_move=piece)
                moves.append(move)
                
        # print(f"DEBUG: Standard moves calculated for piece at {piece.row, piece.col}.")
        return moves

    def _find_all_jumps(self, r, c, color, path, captured_pieces, piece_to_move):
        """
        Recursive Depth-First Search (DFS) to find all multi-jump sequences.[4]
        Returns a list of complete Move objects.
        """
        jumps_found = [] # [FIXED]
        piece = self.matrix[r][c]
        
        if not piece: return [] # Should not happen

        # Determine possible directions
        possible_dirs = ALL_DIRECTIONS
        if piece.is_man() and len(path) == 1:
            # If it's a man starting a jump sequence, only forward jumps are allowed initially
            forward_dir = piece.get_direction()
            possible_dirs = [d for d in ALL_DIRECTIONS if d[0] == forward_dir] # [FIXED]
        
        # Once a piece starts jumping, a Man can only jump forward, but a King can jump both ways.
        # This function relies on the fact that captured_pieces list is empty/full based on whether a jump was just made.
        
        has_subsequent_jump = False

        for dr, dc in possible_dirs:
            # Position of the opponent's piece being jumped
            r_opp, c_opp = r + dr, c + dc
            # Position of the empty landing square
            r_land, c_land = r + 2 * dr, c + 2 * dc
            
            # Check if jump is valid
            if self._is_valid(r_land, c_land) and self.matrix[r_land][c_land] is None:
                opponent_piece = self.matrix[r_opp][c_opp]
                
                # Check if opponent is there AND we haven't already jumped this piece in this sequence
                is_new_capture = opponent_piece and not any(cap[0] == opponent_piece for cap in captured_pieces)
                
                if opponent_piece and opponent_piece.color != color and is_new_capture:
                    
                    # --- Start Jump Simulation ---
                    has_subsequent_jump = True
                    
                    # 1. Temporarily execute the single jump on the board (state mutation)
                    self.matrix[r_land][c_land] = piece
                    self.matrix[r][c] = None
                    self.matrix[r_opp][c_opp] = None # Capture

                    # 2. Record the captured piece and location
                    new_captured = captured_pieces + [(opponent_piece, r_opp, c_opp)]
                    
                    # 3. Check for King promotion at this landing spot
                    was_kinged_now = False
                    target_king_row = 0 if color == WHITE else 7
                    
                    if r_land == target_king_row and piece.is_man():
                        piece.king = True
                        was_kinged_now = True
                        # NOTE: Rule says turn ends immediately after kinging, 
                        # so no further jumps are checked from this square.
                        
                    # 4. Recursive Call for subsequent jumps
                    
                    # The jump sequence ends if the piece was Kinged or if no further jumps exist
                    if was_kinged_now:
                        # Full move sequence is complete and ends in promotion
                        move = Move(path[0][0], path[0][1], r_land, c_land, # [FIXED]
                                    path=path + [(r_land, c_land)], captured_pieces=new_captured, piece_to_move=piece_to_move)
                        jumps_found.append(move)
                    else:
                        # Continue search for more jumps
                        next_jumps = self._find_all_jumps(r_land, c_land, color, 
                                                            path + [(r_land, c_land)], new_captured, piece_to_move)

                        if next_jumps:
                            jumps_found.extend(next_jumps)
                        else:
                            # End of a multi-jump sequence
                            move = Move(path[0][0], path[0][1], r_land, c_land, # [FIXED]
                                        path=path + [(r_land, c_land)], captured_pieces=new_captured, piece_to_move=piece_to_move)
                            jumps_found.append(move)
                            
                    # 5. Undo the temporary jump (state reversal)
                    self.matrix[r][c] = piece
                    self.matrix[r_opp][c_opp] = opponent_piece
                    self.matrix[r_land][c_land] = None
                    
                    # 6. Undo Kinging if it happened in this step
                    if was_kinged_now:
                        piece.king = False
                    # --- End Jump Simulation Reversal ---
        
        # If this is the starting call (len(path)==1) and we found no jump (i.e., has_subsequent_jump is True in the loop),
        # we don't add the piece to `jumps_found` because a jump must continue.
        # The recursion handles the completion of the sequence.
        
        # print(f"DEBUG: Jump search completed for piece at {r, c}. Found {len(jumps_found)} sequences.")
        return jumps_found
    
    def check_win(self, color):
        """Checks if the player of 'color' has won the game."""
        opponent_color = BLACK if color == WHITE else WHITE
        
        # 1. Opponent has no pieces left (Material Victory)
        if not self.get_all_pieces(opponent_color):
            # print(f"DEBUG: Win check: Opponent {opponent_color} has no pieces left.")
            return True 
        
        # 2. Opponent has no legal moves left (Blockade)
        if not self.get_all_legal_moves(opponent_color):
            # print(f"DEBUG: Win check: Opponent {opponent_color} is blocked.")
            return True
        
        # print(f"DEBUG: Win check: No win condition met for player {color}.")
        return False

# --- IV. Artificial Intelligence Engine (Minimax with Alpha-Beta Pruning) ---

class AI:
    """
    Implements the Checkers AI using Minimax with Alpha-Beta Pruning.
    """
    def __init__(self, depth_limit):
        """Initializes the AI with a search depth."""
        self.depth_limit = depth_limit
        self.max_player = BLACK # AI is always the maximizing player
        self.min_player = WHITE # Human is the minimizing player
        self.total_moves = 0
        self.moves_evaluated = 0
        # print("DEBUG: AI initialized.")

    def _evaluate(self, board):
        """
        Simple Heuristic Evaluation Function f(s).[5]
        Score is calculated from the perspective of the maximizing player (BLACK).
        Positive score favors BLACK, negative score favors WHITE.
        """
        score = 0
        black_pieces = board.get_all_pieces(self.max_player)
        white_pieces = board.get_all_pieces(self.min_player)

        # Weights
        MAN_WEIGHT = 100
        KING_WEIGHT = 150
        ADVANCEMENT_WEIGHT = 1
        
        # 1. Material Advantage
        for piece in black_pieces:
            score += KING_WEIGHT if piece.king else MAN_WEIGHT
        for piece in white_pieces:
            score -= KING_WEIGHT if piece.king else MAN_WEIGHT
            
        # 2. Positional Advancement
        # Black (Max) is trying to reach row 7 (King Row)
        # White (Min) is trying to reach row 0 (King Row)
        for piece in black_pieces:
            # Score favors advancing towards row 7 (higher row index)
            score += piece.row * ADVANCEMENT_WEIGHT 
            
        for piece in white_pieces:
            # Score penalizes advancing towards row 7 (lower row index)
            # A piece on row 7 (index 7) is 0 away. A piece on row 0 (index 0) is 7 away.
            score -= (ROWS - 1 - piece.row) * ADVANCEMENT_WEIGHT

        # print(f"DEBUG: Board evaluation score: {score}")
        return score

    def _show_progress(self, current, total):
        """Custom minimalist ASCII progress bar.[6]"""
        
        # Only show progress if we have moves to evaluate (i.e., this is the first level of search)
        if total == 0:
            return
            
        percent = int(100 * (current / total))
        bar_length = 20
        filled_len = int(bar_length * current // total)
        bar = '=' * filled_len + '-' * (bar_length - filled_len)
        
        # Use carriage return \r to overwrite the line
        sys.stdout.write(f'\rAI Thinking: |{bar}| {percent}% Complete ({current}/{total} moves checked)')
        sys.stdout.flush()
        
        # Add a tiny sleep to make the progress bar visible in terminal
        # time.sleep(0.01) # Removed for faster processing

    def minimax(self, board, depth, alpha, beta, max_player):
        """
        Minimax algorithm with Alpha-Beta Pruning.[5, 7]
        Returns (best_score, best_move)
        """
        # Base Case: Max depth reached or game is over
        if depth == 0 or board.check_win(self.max_player) or board.check_win(self.min_player):
            # Check for win/loss at terminal node. If game over, return a huge score/penalty.
            
            # Note: We evaluate from the perspective of the max_player (BLACK).
            if board.check_win(self.max_player):
                # print("DEBUG: Minimax terminal: MAX won.")
                return (float('inf'), None)
            if board.check_win(self.min_player):
                # print("DEBUG: Minimax terminal: MIN won.")
                return (float('-inf'), None)
                
            # Depth limit reached, return heuristic evaluation
            # print("DEBUG: Minimax terminal: Depth limit reached.")
            return (self._evaluate(board), None)

        current_player = self.max_player if max_player else self.min_player
        
        # Recursive Step
        if max_player:
            # MAXIMIZING Player (AI - BLACK)
            max_eval = float('-inf')
            best_move = None
            
            # Optimization: If this is the root node, use the progress bar
            is_root_node = (depth == self.depth_limit)
            
            moves = board.get_all_legal_moves(current_player)

            if is_root_node:
                self.total_moves = len(moves)
                self.moves_evaluated = 0
            
            for move in moves:
                
                # Update progress bar if at root
                if is_root_node:
                    self.moves_evaluated += 1
                    self._show_progress(self.moves_evaluated, self.total_moves)
                    
                # 1. Make the move (State Mutation)
                board.make_move(move)
                
                # 2. Recursive call (switch player)
                evaluation = self.minimax(board, depth - 1, alpha, beta, False)[0] # [FIXED] get score from tuple
                
                # 3. Unmake the move (State Reversal)
                board.unmake_move(move)

                # 4. Check for best score
                if evaluation > max_eval:
                    max_eval = evaluation
                    best_move = move
                    
                # 5. Alpha-Beta Pruning check [7]
                alpha = max(alpha, max_eval)
                if beta <= alpha:
                    # print("DEBUG: Alpha-beta cut (MAX).")
                    break
                    
            return (max_eval, best_move)
            # print("DEBUG: Minimax (MAX) executed.")

        else:
            # MINIMIZING Player (Human - WHITE)
            min_eval = float('inf')
            best_move = None
            
            moves = board.get_all_legal_moves(current_player)

            for move in moves:
                # 1. Make the move (State Mutation)
                board.make_move(move)
                
                # 2. Recursive call (switch player)
                evaluation = self.minimax(board, depth - 1, alpha, beta, True)[0] # [FIXED] get score from tuple
                
                # 3. Unmake the move (State Reversal)
                board.unmake_move(move)

                # 4. Check for best score
                if evaluation < min_eval:
                    min_eval = evaluation
                    best_move = move
                    
                # 5. Alpha-Beta Pruning check [7]
                beta = min(beta, min_eval)
                if beta <= alpha:
                    # print("DEBUG: Alpha-beta cut (MIN).")
                    break

            return (min_eval, best_move)
            # print("DEBUG: Minimax (MIN) executed.")

    def get_best_move(self, board):
        """
        Wrapper function to call the minimax algorithm.
        """
        # Reset progress tracking
        self.total_moves = 0
        self.moves_evaluated = 0
        
        # Start progress bar on the same line
        sys.stdout.write('AI Thinking: |--------------------| 0% Complete (0/?) moves checked')
        sys.stdout.flush()

        # Deepcopy is required here to prevent the AI search from corrupting the main game board
        # The internal minimax uses make/unmake on a *single* cloned board [2]
        search_board = copy.deepcopy(board)
        
        # Execute search
        # Note: We pass the initial alpha/beta values
        score, move = self.minimax(search_board, self.depth_limit, float('-inf'), float('inf'), True)
        
        # Clear progress bar line
        sys.stdout.write('\r' + ' ' * 80 + '\r')
        sys.stdout.flush()
        
        # print(f"DEBUG: AI finished search. Best score found: {score}")
        return move

# --- V. Game Loop and User Interface ---

class Game:
    """
    Manages the game flow, turns, and user input.
    """
    def __init__(self):
        """Initializes the game state and AI engine."""
        self.board = Board()
        self.turn = BLACK # Black moves first (AI)
        # Use a moderate depth for a challenging but responsive terminal AI
        self.ai = AI(depth_limit=7) 
        self.game_over = False
        # print("DEBUG: Game object initialized.")

    def run(self):
        """The main game loop."""
        print("--- Terminal Checkers (AI vs Human) ---")
        print("AI is 'b/k' (Black), Human is 'w/K' (White).")
        print("Standard algebraic notation required (e.g., A1, H8).")
        
        while not self.game_over:
            self.board.draw()
            
            if self.turn == BLACK:
                print("\nAI (Black)'s Turn to Move...")
                self._handle_ai_move()
            else:
                print("\nHuman (White)'s Turn to Move...")
                self._handle_human_move()

            # Check win condition after every move
            # Note: We check if the *current player* won, which means the *opponent* has no moves
            if self.board.check_win(self.turn):
                if self.turn == BLACK:
                    print("\n*** GAME OVER: AI (Black) Wins! ***")
                else:
                    print("\n*** GAME OVER: Human (White) Wins! ***")
                self.game_over = True
            
            # Switch turn if game is not over
            if not self.game_over:
                self.turn = WHITE if self.turn == BLACK else BLACK
                # print(f"DEBUG: Turn switched to {'WHITE' if self.turn == WHITE else 'BLACK'}.")

        self.board.draw()
        # print("DEBUG: Game loop terminated.")

    def _handle_ai_move(self):
        """Calculates and executes the AI's best move."""
        
        start_time = time.time()
        best_move = self.ai.get_best_move(self.board)
        end_time = time.time()
        
        if best_move:
            print(f"\nAI chose: {best_move} (Calculation time: {end_time - start_time:.2f}s)")
            self.board.make_move(best_move)
        else:
            # This case is now handled by check_win, but as a fallback:
            print("\nAI has no legal moves. Human (White) Wins!")
            self.game_over = True
        # print("DEBUG: AI move handled.")

    def _handle_human_move(self):
        """Gets user input and executes the selected move."""
        
        legal_moves = self.board.get_all_legal_moves(WHITE)
        
        if not legal_moves:
            # This case is now handled by check_win, but as a fallback:
            print("\n!!! You have no legal moves left. AI (Black) Wins!!!!")
            self.game_over = True
            return

        print("\nAvailable Moves (Select Option Number):")
        
        # Display moves as Option 1: Move A1 to B2 etc.
        for i, move in enumerate(legal_moves):
            print(f"Option {i + 1}: {move}")

        while True:
            try:
                choice = input("Enter your move option number: ")
                choice_index = int(choice) - 1
                
                if 0 <= choice_index < len(legal_moves):
                    selected_move = legal_moves[choice_index]
                    self.board.make_move(selected_move)
                    # print(f"DEBUG: Human executed move: {selected_move}.")
                    break
                else:
                    print("Invalid option number. Please select a number from the list.")
            except ValueError:
                print("Invalid input. Please enter a number.")
            except Exception as e:
                print(f"An unexpected error occurred during move execution: {e}")
                # print("DEBUG: Error in human move handler.")
                
        # print("DEBUG: Human move handled.")

# --- VI. Execution ---

if __name__ == "__main__":
    # Ensure all print statements are flushed immediately for CLI experience
    # sys.stdout.reconfigure(line_buffering=True) # Not needed in most modern terminals
    
    # Run the game
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"\nFATAL RUNTIME ERROR: {e}")
        print("The game has terminated unexpectedly.")
        # print("DEBUG: Application crashed.")
    except KeyboardInterrupt:
        print("\n\nGame interrupted by user. Exiting.")
        sys.exit(0)