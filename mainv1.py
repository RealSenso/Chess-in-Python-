import pygame
import chess
import sys
import os
import random
play_mode = "EvE"
# play_mode = "Engine_v1"
# play_mode = "PvE"
# play_mode = "PvP"

pygame.init()
pygame.font.init()  

BOARD_SIZE = 800
UI_HEIGHT = 100 
SQUARE_SIZE = BOARD_SIZE // 8 
ROWS, COLS = 8, 8

LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)
HIGHLIGHT_COLOR = (130, 151, 105, 100)
UI_BG_COLOR = (45, 45, 48)  
TEXT_COLOR = (240, 240, 240)  
ALERT_COLOR = (255, 100, 100) 

PIECE_IMAGES = {}

screen = pygame.display.set_mode((BOARD_SIZE, BOARD_SIZE + UI_HEIGHT))
pygame.display.set_caption("Chess View")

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
        except pygame.error as e:
            print(f"Warning: Could not load image '{file_name}.png' at {image_path}. Error: {e}")
            fallback = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            PIECE_IMAGES[symbol] = fallback


def draw_pieces(screen, board):
    for row in range(ROWS):
        for col in range(COLS):
            square = chess.square(col, 7 - row)
            piece = board.piece_at(square)
            
            if piece is not None:
                symbol = piece.symbol()
                image = PIECE_IMAGES.get(symbol)
                if image:
                    image_rect = image.get_rect(
                        center=(col * SQUARE_SIZE + SQUARE_SIZE // 2,
                                row * SQUARE_SIZE + SQUARE_SIZE // 2)
                    )
                    screen.blit(image, image_rect)


def draw_board(screen):
    for row in range(ROWS):
        for col in range(COLS):
            color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
            pygame.draw.rect(screen, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))


def draw_ui(screen, board):
    ui_rect = pygame.Rect(0, BOARD_SIZE, BOARD_SIZE, UI_HEIGHT)
    pygame.draw.rect(screen, UI_BG_COLOR, ui_rect)
    if board.is_game_over():
        outcome = board.outcome()
        reason = outcome.termination.name.replace('_', ' ').title()
        
        if outcome.winner is None:
            text = f"Draw: {reason}"
        else:
            winner = "White" if outcome.winner == chess.WHITE else "Black"
            text = f"Game Over: {winner} wins by {reason}"
            
        color = ALERT_COLOR
    else:
        text = "White's Turn" if board.turn == chess.WHITE else "Black's Turn"
        color = TEXT_COLOR
    
    text_surface = ui_font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(BOARD_SIZE // 2, BOARD_SIZE + UI_HEIGHT // 2))
    screen.blit(text_surface, text_rect)


def get_square_under_mouse(mouse_pos):
    col = mouse_pos[0] // SQUARE_SIZE
    row = mouse_pos[1] // SQUARE_SIZE
    if 0 <= col <= 7 and 0 <= row <= 7:
        return chess.square(col, 7 - row)
    return None


def main():
    load_piece_images()
    wins_white = 0
    wins_black = 0
    draw_count = 0
    i = 1
    fen_string = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR"
    board = chess.Board(fen_string)
    
    clock = pygame.time.Clock()
    running = True
    
    selected_square = None
    
    highlight_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
    highlight_surface.fill(HIGHLIGHT_COLOR)
    while running:
        if play_mode == "PvP":
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    pygame.quit()
                    sys.exit()
                    
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        clicked_square = get_square_under_mouse(event.pos)
                        if clicked_square is not None and not board.is_game_over():
                            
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
                                    target_piece = board.piece_at(clicked_square)
                                    if target_piece and target_piece.color == board.turn:
                                        selected_square = clicked_square
                                    else:
                                        selected_square = None

            draw_board(screen)
            
            if selected_square is not None:
                col, row = chess.square_file(selected_square), 7 - chess.square_rank(selected_square)
                screen.blit(highlight_surface, (col * SQUARE_SIZE, row * SQUARE_SIZE))
                
                for move in board.legal_moves:
                    if move.from_square == selected_square:
                        to_col, to_row = chess.square_file(move.to_square), 7 - chess.square_rank(move.to_square)
                        screen.blit(highlight_surface, (to_col * SQUARE_SIZE, to_row * SQUARE_SIZE))

        if play_mode == "EvE":
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    pygame.quit()
                    sys.exit()
                    
            # Assuming 'i' is tracking the number of games played (initialized at 1 before the while loop)
            if i <= 1000:
                
                # 1. If the game is still going, make a move
                if not board.is_game_over() or not board.is_fifty_moves:
                    legal_moves = list(board.legal_moves)
                    random_move = random.choice(legal_moves)
                    board.push(random_move)
                    
                # 2. If the game just ended, tally score and reset
                else:
                    outcome = board.outcome()                
                    if outcome.winner is None:
                        draw_count += 1
                    elif outcome.winner == chess.WHITE:
                        wins_white += 1 
                    elif outcome.winner == chess.BLACK:
                        wins_black += 1
                    
                    print(f"Game {i} over! White: {wins_white} | Black: {wins_black} | Draws: {draw_count}")
                    
                    # Reset the board to the starting position for the next game
                    board.reset()
                    
                    # Increment the game counter
                    i += 1

            # Drawing Phase
            draw_board(screen)
            draw_pieces(screen, board)
            draw_ui(screen, board)
        
        pygame.display.flip()
        clock.tick(0)


if __name__ == "__main__":
    main()
