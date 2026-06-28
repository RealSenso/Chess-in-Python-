import sys
import os
import pygame
import chess

# Import the Cython-compiled chess engine classes
from chess_engine import RandomEngine, MinimaxEngine

# ------------------------------------------------------------------------------
# ENGINE SELECTOR REGISTRY
# ------------------------------------------------------------------------------
ENGINES = {
    "random": RandomEngine(),
    "minimax": MinimaxEngine(depth=3)  # Depth increased safely due to Cython speedups!
}

WHITE_ENGINE = "minimax"
BLACK_ENGINE = "random"

# ==============================================================================
# UI AND CONFIGURATION
# ==============================================================================
PLAY_MODE = "EvE"  # "PvE", "EvE", or "eval"

BOARD_SIZE = 800
UI_HEIGHT = 100 
SQUARE_SIZE = BOARD_SIZE // 8 

LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)
HIGHLIGHT_COLOR = (130, 151, 105, 100)
UI_BG_COLOR = (45, 45, 48)  
TEXT_COLOR = (240, 240, 240)  
ALERT_COLOR = (255, 100, 100) 

PIECE_IMAGES = {}

pygame.init()
screen = pygame.display.set_mode((BOARD_SIZE, BOARD_SIZE + UI_HEIGHT))
pygame.display.set_caption(f"Chess View (Cython) - Mode: {PLAY_MODE}")
ui_font = pygame.font.SysFont("Arial", 36, bold=True)


def load_piece_images():
    file_names = {
        'P': 'white-pawn', 'R': 'white-rook', 'N': 'white-knight',
        'B': 'white-bishop', 'Q': 'white-queen', 'K': 'white-king',
        'p': 'black-pawn', 'r': 'black-rook', 'n': 'black-knight',
        'b': 'black-bishop', 'q': 'black-queen', 'k': 'black-king'
    }
    for symbol, file_name in file_names.items():
        image_path = os.path.join("Pieces", f"{file_name}.png")
        try:
            PIECE_IMAGES[symbol] = pygame.image.load(image_path).convert_alpha()
        except pygame.error:
            PIECE_IMAGES[symbol] = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)


def draw_board(screen):
    for row in range(8):
        for col in range(8):
            color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
            pygame.draw.rect(screen, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))


def draw_pieces(screen, board):
    for row in range(8):
        for col in range(8):
            square = chess.square(col, 7 - row)
            piece = board.piece_at(square)
            if piece:
                image = PIECE_IMAGES.get(piece.symbol())
                if image:
                    rect = image.get_rect(center=(col * SQUARE_SIZE + SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2))
                    screen.blit(image, rect)


def draw_ui(screen, board):
    ui_rect = pygame.Rect(0, BOARD_SIZE, BOARD_SIZE, UI_HEIGHT)
    pygame.draw.rect(screen, UI_BG_COLOR, ui_rect)
    
    if board.is_game_over():
        outcome = board.outcome()
        reason = outcome.termination.name.replace('_', ' ').title()
        text = f"Draw: {reason}" if outcome.winner is None else f"Game Over: {'White' if outcome.winner == chess.WHITE else 'Black'} wins by {reason}"
        color = ALERT_COLOR
    else:
        text = f"White's Turn ({WHITE_ENGINE})" if board.turn == chess.WHITE else f"Black's Turn ({BLACK_ENGINE})"
        color = TEXT_COLOR
    
    text_surface = ui_font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(BOARD_SIZE // 2, BOARD_SIZE + UI_HEIGHT // 2))
    screen.blit(text_surface, text_rect)


def get_square_under_mouse(mouse_pos):
    col, row = mouse_pos[0] // SQUARE_SIZE, mouse_pos[1] // SQUARE_SIZE
    return chess.square(col, 7 - row) if 0 <= col < 8 and 0 <= row < 8 else None


def main():
    load_piece_images()
    board = chess.Board()
    clock = pygame.time.Clock()
    
    selected_square = None
    highlight_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
    highlight_surface.fill(HIGHLIGHT_COLOR)
    
    while True:
        is_engine_turn = (
            (PLAY_MODE == "EvE") or 
            (PLAY_MODE == "PvE" and board.turn == chess.BLACK)
        )
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not board.is_game_over():
                if PLAY_MODE == "eval" or (PLAY_MODE == "PvE" and board.turn == chess.WHITE):
                    clicked_square = get_square_under_mouse(event.pos)
                    if clicked_square is not None:
                        if selected_square is None:
                            piece = board.piece_at(clicked_square)
                            if piece and piece.color == board.turn:
                                selected_square = clicked_square
                        else:
                            move = chess.Move(selected_square, clicked_square)
                            piece = board.piece_at(selected_square)
                            if piece and piece.piece_type == chess.PAWN and chess.square_rank(clicked_square) in [0, 7]:
                                move.promotion = chess.QUEEN
                                
                            if move in board.legal_moves:
                                board.push(move)
                                selected_square = None
                            else:
                                target = board.piece_at(clicked_square)
                                selected_square = clicked_square if target and target.color == board.turn else None

        if is_engine_turn and not board.is_game_over():
            current_engine_name = WHITE_ENGINE if board.turn == chess.WHITE else BLACK_ENGINE
            engine = ENGINES[current_engine_name]
            
            ai_move = engine.get_move(board)
            if ai_move:
                board.push(ai_move)
            selected_square = None

        draw_board(screen)
        
        if selected_square is not None and not is_engine_turn:
            col, row = chess.square_file(selected_square), 7 - chess.square_rank(selected_square)
            screen.blit(highlight_surface, (col * SQUARE_SIZE, row * SQUARE_SIZE))
            for move in board.legal_moves:
                if move.from_square == selected_square:
                    to_col, to_row = chess.square_file(move.to_square), 7 - chess.square_rank(move.to_square)
                    screen.blit(highlight_surface, (to_col * SQUARE_SIZE, to_row * SQUARE_SIZE))

        draw_pieces(screen, board)
        draw_ui(screen, board)
        
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
