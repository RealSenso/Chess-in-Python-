# cython: language_level=3, boundscheck=False, wraparound=False, initializedcheck=False
import random
import chess

class ChessEngine:
    def get_move(self, board) -> chess.Move:
        raise NotImplementedError

class RandomEngine(ChessEngine):
    """Simple baseline random move engine."""
    def get_move(self, board) -> chess.Move:
        legal_moves = list(board.legal_moves)
        return random.choice(legal_moves) if legal_moves else None

# Changed 'class' to 'cdef class' so C-level typed attributes are allowed
cdef class MinimaxEngine:
    """Heuristic engine utilizing a basic piece-weight evaluation optimized via Cython."""
    
    cdef int depth
    cdef dict piece_values

    def __init__(self, int depth=2):
        self.depth = depth
        self.piece_values = {
            chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330,
            chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 20000
        }

    cdef int _evaluate_board(self, object board):
        cdef int score = 0
        cdef int square
        cdef object piece
        cdef int val
        
        p_values = self.piece_values
        
        for square in range(64):
            piece = board.piece_at(square)
            if piece is not None:
                val = p_values[piece.piece_type]
                if piece.color == True:  # chess.WHITE is True
                    score += val
                else:
                    score -= val
        return score

    cdef double _alpha_beta(self, object board, int depth, double alpha, double beta, bint maximizing):
        if depth == 0 or board.is_game_over():
            return <double>self._evaluate_board(board)
            
        cdef double max_eval, min_eval, evaluation
        cdef object move
        
        if maximizing:
            max_eval = float('-inf')
            for move in board.legal_moves:
                board.push(move)
                evaluation = self._alpha_beta(board, depth - 1, alpha, beta, False)
                board.pop()
                if evaluation > max_eval:
                    max_eval = evaluation
                if evaluation > alpha:
                    alpha = evaluation
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for move in board.legal_moves:
                board.push(move)
                evaluation = self._alpha_beta(board, depth - 1, alpha, beta, True)
                board.pop()
                if evaluation < min_eval:
                    min_eval = evaluation
                if evaluation < beta:
                    beta = evaluation
                if beta <= alpha:
                    break
            return min_eval

    # Must be a standard def/cpdef function so Python main.py can call it
    def get_move(self, board) -> chess.Move:
        cdef object best_move = None
        cdef bint is_maximize = (board.turn == True)
        cdef double best_value = float('-inf') if is_maximize else float('inf')
        cdef double val
        cdef object move
        
        legal_moves = list(board.legal_moves)
        if not legal_moves:
            return None
            
        for move in legal_moves:
            board.push(move)
            val = self._alpha_beta(board, self.depth - 1, float('-inf'), float('inf'), not is_maximize)
            board.pop()
            
            if is_maximize:
                if val > best_value:
                    best_value = val
                    best_move = move
            else:
                if val < best_value:
                    best_value = val
                    best_move = move
                    
        return best_move if best_move is not None else legal_moves[0]