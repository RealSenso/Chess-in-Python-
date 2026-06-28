import pygame
import chess
import sys
import os
import random
import time

pygame.init()
pygame.font.init()  

pawn_val = 100
queen_val = 900
bishop_val = 300
knight_val = 300
rook_val = 500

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
pygame.display.set_caption("Chess Arena")
ui_font = pygame.font.SysFont("Arial", 36, bold=True)


def random_engine(board):
    return random.choice(list(board.legal_moves))


# A simple transposition table dictionary
transposition_table = {}


def move_count(board, depth):
    if depth == 0:
        return 1
    
    # Check if we have already calculated this exact position at this depth
    board_fen = board.fen()
    state_key = (board_fen, depth)
    if state_key in transposition_table:
        return transposition_table[state_key]
        
    num_pos = 0
    legal_moves = list(board.legal_moves)
    for base_move in legal_moves:
        board.push(base_move)
        num_pos += move_count(board, depth - 1)
        board.pop()

    # Cache the result before returning
    transposition_table[state_key] = num_pos
    return num_pos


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


def create_board_surface():
    surface = pygame.Surface((BOARD_SIZE, BOARD_SIZE))
    for row in range(ROWS):
        for col in range(COLS):
            color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
            pygame.draw.rect(surface, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
    return surface


def draw_pieces(screen, board):
    for row in range(ROWS):
        for col in range(COLS):
            square = chess.square(col, 7 - row)
            piece = board.piece_at(square)
            
            if piece is not None:
                image = PIECE_IMAGES.get(piece.symbol())
                if image:
                    image_rect = image.get_rect(
                        center=(col * SQUARE_SIZE + SQUARE_SIZE // 2,
                                row * SQUARE_SIZE + SQUARE_SIZE // 2)
                    )
                    screen.blit(image, image_rect)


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
    board_surface = create_board_surface()
    
    highlight_surface = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
    highlight_surface.fill(HIGHLIGHT_COLOR)
    
    wins_white = 0
    wins_black = 0
    draw_count = 0
    
    play_mode = "eval"
    
    fen_string = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR"
    board = chess.Board(fen_string)
    
    clock = pygame.time.Clock()
    running = True
    selected_square = None
    i = 1

    if play_mode == "eval":
        for depth in range(1, 7):
            start_time = time.perf_counter()
            result = move_count(board, depth)
            end_time = time.perf_counter()
            execution_time = end_time - start_time
            print(f" {depth}: {result} : {execution_time}")
        sys.exit()
    
    while running:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN and play_mode == "PvP":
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

        if play_mode == "EvE":
            
            white_engine = random_engine
            black_engine = random_engine
            
            print(f"Matchup: {white_engine.__name__} (White) VS {black_engine.__name__} (Black)")
            print("Simulating 1000 games... please wait.")
            
            while i <= 1000:
                board.reset()
                
                while (not board.is_game_over() or not board.is_fifty_moves()):
                    if board.turn == chess.WHITE:
                        chosen_move = white_engine(board)
                    else:
                        chosen_move = black_engine(board)
                        
                    board.push(chosen_move)
                    
                outcome = board.outcome()                
                if outcome.winner is None:
                    draw_count += 1
                elif outcome.winner == chess.WHITE:
                    wins_white += 1 
                elif outcome.winner == chess.BLACK:
                    wins_black += 1
                    
                if i % 100 == 0:
                    print(f"Game {i} over! White: {wins_white} | Black: {wins_black} | Draws: {draw_count}")
                
                i += 1
                pygame.event.pump()
                
            print("Simulation Complete!")
            play_mode = "FINISHED"  
        screen.blit(board_surface, (0, 0))

        if play_mode == "PvP" and selected_square is not None:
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
