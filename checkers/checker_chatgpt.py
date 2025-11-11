import math
import time

def create_board():
    """
    Create and return the initial board setup for checkers.
    8x8 list of lists, where 'b' = black man, 'B' = black king,
    'r' = red man, 'R' = red king, '.' = empty dark square,
    None for light squares (unused).
    """
    board = [[None]*8 for _ in range(8)]
    for r in range(8):
        for c in range(8):
            if (r+c) % 2 == 0:
                board[r][c] = '.'  # empty dark squares
    # Place black pieces on rows 1-3 (indexes 0-2)
    black_positions = [(0,0),(0,2),(0,4),(0,6),
                       (1,1),(1,3),(1,5),(1,7),
                       (2,0),(2,2),(2,4),(2,6)]
    for (r,c) in black_positions:
        board[r][c] = 'b'
    # Place red pieces on rows 6-8 (indexes 5-7)
    red_positions = [(5,1),(5,3),(5,5),(5,7),
                     (6,0),(6,2),(6,4),(6,6),
                     (7,1),(7,3),(7,5),(7,7)]
    for (r,c) in red_positions:
        board[r][c] = 'r'
    return board

def print_board(board):
    """
    Print the board to console with coordinates.
    Dark squares: '.' or pieces, light squares blank.
    A-H columns, 1-8 rows.
    """
    print("  A B C D E F G H")
    for r in range(7, -1, -1):
        row_str = str(r+1) + " "
        for c in range(8):
            if (r+c) % 2 != 0:
                # light square
                row_str += "  "
            else:
                row_str += board[r][c] + " "
        print(row_str + str(r+1))
    print("  A B C D E F G H")

def get_piece_color(piece):
    """
    Helper to get base color character 'b' or 'r' from a piece.
    """
    if piece is None or piece == '.':
        return None
    if piece.lower() == 'b':
        return 'b'
    if piece.lower() == 'r':
        return 'r'
    return None

def get_capture_moves_from(board, r, c):
    """
    Get all capturing moves (as sequences of positions) for piece at (r, c).
    Returns list of sequences, each sequence is a list of (r,c) including start.
    Implements mandatory multi-jumps for checkers, stopping on promotion.
    """
    piece = board[r][c]
    if piece is None or piece == '.':
        return []
    color = piece.lower()
    is_king = piece.isupper()
    moves = []
    # Determine directions based on piece
    if is_king:
        directions = [(1,1),(1,-1),(-1,1),(-1,-1)]
    else:
        if color == 'b':
            directions = [(1,1),(1,-1)]
        else:
            directions = [(-1,1),(-1,-1)]
    # Explore captures in all directions
    for dr, dc in directions:
        mid_r = r + dr
        mid_c = c + dc
        end_r = r + 2*dr
        end_c = c + 2*dc
        if 0 <= mid_r < 8 and 0 <= mid_c < 8 and 0 <= end_r < 8 and 0 <= end_c < 8:
            # Check landing square is dark
            if (end_r + end_c) % 2 == 0:
                mid_piece = board[mid_r][mid_c]
                end_piece = board[end_r][end_c]
                # Check for opponent piece to jump and empty landing
                if mid_piece not in [None, '.'] and get_piece_color(mid_piece) != color:
                    if end_piece == '.':
                        # Check if moving into promotion row for man
                        will_be_king = False
                        if not is_king:
                            if (color == 'b' and end_r == 7) or (color == 'r' and end_r == 0):
                                will_be_king = True
                        # Simulate the jump on a new board to find multi-jumps
                        new_board = [row.copy() for row in board]
                        new_board[mid_r][mid_c] = '.'
                        new_board[r][c] = '.'
                        new_board[end_r][end_c] = piece.upper() if will_be_king else piece
                        if will_be_king:
                            # Stop after promotion
                            moves.append([(r, c), (end_r, end_c)])
                        else:
                            further_jumps = get_capture_moves_from(new_board, end_r, end_c)
                            if further_jumps:
                                for fj in further_jumps:
                                    moves.append([(r, c)] + fj)
                            else:
                                moves.append([(r, c), (end_r, end_c)])
    return moves

def get_normal_moves_from(board, r, c):
    """
    Get all normal (non-capturing) moves for piece at (r,c).
    Returns list of simple move sequences [(r,c),(nr,nc)].
    """
    piece = board[r][c]
    if piece is None or piece == '.':
        return []
    color = piece.lower()
    is_king = piece.isupper()
    moves = []
    if is_king:
        directions = [(1,1),(1,-1),(-1,1),(-1,-1)]
    else:
        if color == 'b':
            directions = [(1,1),(1,-1)]
        else:
            directions = [(-1,1),(-1,-1)]
    for dr, dc in directions:
        nr = r + dr
        nc = c + dc
        if 0 <= nr < 8 and 0 <= nc < 8 and (nr + nc) % 2 == 0:
            if board[nr][nc] == '.':
                moves.append([(r, c), (nr, nc)])
    return moves

def get_all_moves(board, color):
    """
    Get all legal moves for player of given color ('b' or 'r').
    Capturing moves are mandatory: if any capture move exists, only those are returned.
    Moves returned as a list of sequences of positions.
    """
    all_moves = []
    capture_moves = []
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece is None or piece == '.':
                continue
            if piece.lower() == color:
                caps = get_capture_moves_from(board, r, c)
                if caps:
                    capture_moves.extend(caps)
                else:
                    normals = get_normal_moves_from(board, r, c)
                    all_moves.extend(normals)
    if capture_moves:
        return capture_moves
    return all_moves

def apply_move(board, move, color):
    """
    Apply a move (sequence of positions) for player color on the board.
    Returns a new board state after the move.
    Captured pieces are removed, and promotion is handled.
    """
    new_board = [row.copy() for row in board]
    start = move[0]
    piece = new_board[start[0]][start[1]]
    new_board[start[0]][start[1]] = '.'
    # Perform intermediate captures
    for idx in range(1, len(move)):
        r, c = move[idx]
        pr, pc = move[idx-1]
        if abs(r - pr) == 2:
            midr = (r + pr) // 2
            midc = (c + pc) // 2
            new_board[midr][midc] = '.'
    end = move[-1]
    was_king = piece.isupper()
    color_lower = piece.lower()
    # Check for promotion
    if not was_king:
        if color_lower == 'b' and end[0] == 7:
            new_board[end[0]][end[1]] = piece.upper()
        elif color_lower == 'r' and end[0] == 0:
            new_board[end[0]][end[1]] = piece.upper()
        else:
            new_board[end[0]][end[1]] = piece
    else:
        new_board[end[0]][end[1]] = piece
    return new_board

def has_moves(board, color):
    """Check if a player has any legal moves."""
    return len(get_all_moves(board, color)) > 0

def count_pieces(board, color):
    """Count the number of pieces of given color on the board."""
    count = 0
    for r in range(8):
        for c in range(8):
            if board[r][c] not in [None, '.']:
                if board[r][c].lower() == color:
                    count += 1
    return count

def is_game_over(board, color):
    """
    Check if game is over for given player's turn (color).
    Game over if a player has no pieces or no legal moves.
    """
    if count_pieces(board, 'b') == 0 or count_pieces(board, 'r') == 0:
        return True
    if not has_moves(board, color):
        return True
    return False

def evaluate(board):
    """
    Simple heuristic evaluation from Red's (AI) perspective.
    Black pieces subtract, Red pieces add. Kings are weighted more.
    """
    score = 0
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p is None or p == '.':
                continue
            if p.lower() == 'b':
                score -= 2 if p.isupper() else 1
            elif p.lower() == 'r':
                score += 2 if p.isupper() else 1
    return score

def minimax(board, depth, maximizingPlayer, alpha, beta):
    """
    Minimax algorithm with alpha-beta pruning.
    maximizingPlayer True when it's Red (AI) turn; False for Black (user) turn.
    Returns (best_score, best_move_sequence).
    """
    if depth == 0 or is_game_over(board, 'r') or is_game_over(board, 'b'):
        return evaluate(board), None
    if maximizingPlayer:
        maxEval = -math.inf
        best_move = None
        moves = get_all_moves(board, 'r')
        if not moves:
            return -math.inf, None
        for move in moves:
            new_board = apply_move(board, move, 'r')
            eval_score, _ = minimax(new_board, depth-1, False, alpha, beta)
            if eval_score > maxEval:
                maxEval = eval_score
                best_move = move
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return maxEval, best_move
    else:
        minEval = math.inf
        best_move = None
        moves = get_all_moves(board, 'b')
        if not moves:
            return math.inf, None
        for move in moves:
            new_board = apply_move(board, move, 'b')
            eval_score, _ = minimax(new_board, depth-1, True, alpha, beta)
            if eval_score < minEval:
                minEval = eval_score
                best_move = move
            beta = min(beta, eval_score)
            if beta <= alpha:
                break
        return minEval, best_move

def get_best_move(board):
    """
    Determine best move for AI using minimax search.
    """
    depth = 4
    score, move = minimax(board, depth, True, -math.inf, math.inf)
    print(f"DEBUG: Best move computed with score {score}")
    return move

def main():
    board = create_board()
    current_player = 'b'  # 'b' (Black) is user, 'r' (Red) is AI
    print_board(board)
    while True:
        if current_player == 'b':
            # Human (Black) turn
            if not has_moves(board, 'b'):
                print("DEBUG: No legal moves for Black. Game over.")
                break
            moves = get_all_moves(board, 'b')
            print(f"DEBUG: Found {len(moves)} moves for user (Black)")
            for i, move in enumerate(moves):
                coords = [f"{chr(ord('A')+c)}{r+1}" for (r,c) in move]
                move_str = " to ".join(coords)
                print(f"Option {i+1}: Move {move_str}")
            choice = None
            while True:
                try:
                    user_input = input("Enter option number: ")
                    choice = int(user_input) - 1
                    if 0 <= choice < len(moves):
                        break
                    else:
                        print("Invalid option number. Try again.")
                except:
                    print("Invalid input. Enter the option number.")
            selected_move = moves[choice]
            print(f"DEBUG: User selected move {selected_move}")
            board = apply_move(board, selected_move, 'b')
            print("DEBUG: Board after user move:")
            print_board(board)
            # Check win conditions for AI side
            if count_pieces(board, 'r') == 0:
                print("All opponent pieces captured. Black wins!")
                break
            if not has_moves(board, 'r'):
                print("No legal moves for opponent. Black wins!")
                break
            current_player = 'r'
        else:
            # AI (Red) turn
            if not has_moves(board, 'r'):
                print("DEBUG: No legal moves for Red. Game over.")
                break
            moves = get_all_moves(board, 'r')
            print(f"DEBUG: Found {len(moves)} moves for AI (Red)")
            print("AI is thinking: [", end="", flush=True)
            for i in range(20):
                time.sleep(0.1)
                print("#", end="", flush=True)
            print("] done")
            best_move = get_best_move(board)
            if best_move is None:
                print("No possible moves for AI. Game over.")
                break
            coords = [f"{chr(ord('A')+c)}{r+1}" for (r,c) in best_move]
            move_str = " to ".join(coords)
            print(f"DEBUG: AI chooses move {move_str}")
            board = apply_move(board, best_move, 'r')
            print("DEBUG: Board after AI move:")
            print_board(board)
            if count_pieces(board, 'b') == 0:
                print("All your pieces are captured. Red wins!")
                break
            if not has_moves(board, 'b'):
                print("No legal moves available for Black. Red wins!")
                break
            current_player = 'b'

if __name__ == "__main__":
    main()
