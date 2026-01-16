import pygame
import sys
import os
import time
import random
import threading
from collections import deque

pygame.init()

#Chessboard Size
WIDTH, HEIGHT = 1000, 800
ROWS, COLS = 8, 8
BOARD_SIZE = 640
SQUARE_SIZE = BOARD_SIZE // COLS
BOARD_OFFSET_X = 50
BOARD_OFFSET_Y = 80

EVAL_BAR_WIDTH = 40
EVAL_BAR_X = BOARD_OFFSET_X + BOARD_SIZE + 20

# Modern color scheme
LIGHT = (240, 217, 181)
DARK = (181, 136, 99)
HIGHLIGHT = (186, 202, 68)
MOVE_DOT = (70, 70, 70)
SELECTED_HIGHLIGHT = (246, 246, 105)
CAPTURE_HIGHLIGHT = (220, 50, 50)
CHECK_HIGHLIGHT = (255, 80, 80)
TEXT_COLOR = (20, 20, 20)
PANEL_BG = (45, 45, 55)
BUTTON_COLOR = (70, 130, 180)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chessy - Pro Edition")
clock = pygame.time.Clock()

# Fonts
font_small = pygame.font.SysFont("Arial", 16, bold=True)
font_mid = pygame.font.SysFont("Arial", 24, bold=True)
font_big = pygame.font.SysFont("Arial", 48, bold=True)
font_eval = pygame.font.SysFont("Arial", 14, bold=True)
font_tiny = pygame.font.SysFont("Arial", 12)

# PST Table
PAWN_TABLE = [
    [0,0,0,0,0,0,0,0],
    [50,50,50,50,50,50,50,50],
    [10,10,20,30,30,20,10,10],
    [5,5,10,25,25,10,5,5],
    [0,0,0,20,20,0,0,0],
    [5,-5,-10,0,0,-10,-5,5],
    [5,10,10,-20,-20,10,10,5],
    [0,0,0,0,0,0,0,0]
]

KNIGHT_TABLE = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,0,0,0,0,-20,-40],
    [-30,0,10,15,15,10,0,-30],
    [-30,5,15,20,20,15,5,-30],
    [-30,0,15,20,20,15,0,-30],
    [-30,5,10,15,15,10,5,-30],
    [-40,-20,0,5,5,0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50]
]

BISHOP_TABLE = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,0,0,0,0,0,0,-10],
    [-10,0,5,10,10,5,0,-10],
    [-10,5,5,10,10,5,5,-10],
    [-10,0,10,10,10,10,0,-10],
    [-10,10,10,10,10,10,10,-10],
    [-10,5,0,0,0,0,5,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20]
]

ROOK_TABLE = [
    [0,0,0,0,0,0,0,0],
    [5,10,10,10,10,10,10,10],
    [-5,0,0,0,0,0,0,-5],
    [-5,0,0,0,0,0,0,-5],
    [-5,0,0,0,0,0,0,-5],
    [-5,0,0,0,0,0,0,-5],
    [-5,0,0,0,0,0,0,-5],
    [0,0,0,5,5,0,0,0]
]

QUEEN_TABLE = [
    [-20,-10,-10,-5,-5,-10,-10,-20],
    [-10,0,0,0,0,0,0,-10],
    [-10,0,5,5,5,5,0,-10],
    [-5,0,5,5,5,5,0,-5],
    [0,0,5,5,5,5,0,-5],
    [-10,5,5,5,5,5,0,-10],
    [-10,0,5,0,0,0,0,-10],
    [-20,-10,-10,-5,-5,-10,-10,-20]
]

KING_MG = [
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-30,-40,-40,-50,-50,-40,-40,-30],
    [-20,-30,-30,-40,-40,-30,-30,-20],
    [-10,-20,-20,-20,-20,-20,-20,-10],
    [20,20,0,0,0,0,20,20],
    [20,30,10,0,0,10,30,20]
]

KING_EG = [
    [-50,-40,-30,-20,-20,-30,-40,-50],
    [-30,-20,-10,0,0,-10,-20,-30],
    [-30,-10,20,30,30,20,-10,-30],
    [-30,-10,30,40,40,30,-10,-30],
    [-30,-10,30,40,40,30,-10,-30],
    [-30,-10,20,30,30,20,-10,-30],
    [-30,-30,0,0,0,0,-30,-30],
    [-50,-30,-30,-30,-30,-30,-30,-50]
]

piece_values = {'p': 100, 'n': 320, 'b': 330, 'r': 500, 'q': 900, 'k': 20000}

#Transposition Table
transposition_table = {}
MAX_TT_SIZE = 1000000

def zobrist_hash(board, turn, castling, ep_target):
    """Simple position hash for transposition table"""
    h = hash((tuple(tuple(row) for row in board), turn, castling, ep_target))
    return h

#Animation
animation_progress = 0.0
animating_piece = None
anim_from = None
anim_to = None
anim_piece_img = None

notification_text = ""
notification_timer = 0
notification_color = (255, 200, 50)

move_history = []
analyzing = False

# Particle effects for captures
particles = []

class Particle:
    def __init__(self, x, y, color):
        self.x = x + random.randint(-20, 20)
        self.y = y + random.randint(-20, 20)
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-5, -1)
        self.life = 30
        self.color = color
        self.size = random.randint(3, 7)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.3  # gravity
        self.life -= 1
        self.size = max(1, self.size - 0.1)
    
    def draw(self, surface):
        if self.life > 0:
            alpha = int((self.life / 30) * 255)
            s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            c = (*self.color, alpha)
            pygame.draw.circle(s, c, (self.size, self.size), self.size)
            surface.blit(s, (int(self.x), int(self.y)))

def create_capture_particles(x, y):
    """Create particle explosion on capture"""
    for _ in range(15):
        particles.append(Particle(x, y, (255, 200, 50)))


def fast_copy_board(board):
    """FAST replacement of copy.deepcopy(board)"""
    return [row[:] for row in board]

def clamp(val, lo, hi):
    return lo if val < lo else hi if val > hi else val

#Buttons
class Button:
    def __init__(self, x, y, w, h, text, color=BUTTON_COLOR):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_scale = 0

    def draw(self, surface, hover=False):
        if hover:
            self.hover_scale = min(1, self.hover_scale + 0.2)
        else:
            self.hover_scale = max(0, self.hover_scale - 0.2)
        
        offset = int(self.hover_scale * 3)
        rect = self.rect.inflate(offset, offset)
        
        color = tuple(min(255, c + int(30 * self.hover_scale)) for c in self.color)
        
        pygame.draw.rect(surface, color, rect, border_radius=8)
        pygame.draw.rect(surface, (255, 255, 255), rect, 2, border_radius=8)
        
        label = font_small.render(self.text, True, (255, 255, 255))
        surface.blit(label, (rect.x + (rect.w - label.get_width()) // 2,
                             rect.y + (rect.h - label.get_height()) // 2))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

#BoardPieces
def load_piece_images():
    pieces = {}
    for name in ["wp","wr","wn","wb","wq","wk","bp","br","bn","bb","bq","bk"]:
        path = os.path.join("pieces", f"{name}.png")
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.smoothscale(img, (SQUARE_SIZE, SQUARE_SIZE))
            pieces[name] = img
        else:
            #Fallback
            img = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            col = (255, 255, 255) if name[0] == "w" else (40, 40, 40)
            pygame.draw.circle(img, col, (SQUARE_SIZE//2, SQUARE_SIZE//2), SQUARE_SIZE//3)
            
            # Add piece type indicator
            text_col = (0, 0, 0) if name[0] == "w" else (255, 255, 255)
            piece_text = font_mid.render(name[1].upper(), True, text_col)
            img.blit(piece_text, (SQUARE_SIZE//2 - 8, SQUARE_SIZE//2 - 12))
            pieces[name] = img
    return pieces

def create_starting_board():
    return [
        ["br","bn","bb","bq","bk","bb","bn","br"],
        ["bp"]*8,
        [""]*8,
        [""]*8,
        [""]*8,
        [""]*8,
        ["wp"]*8,
        ["wr","wn","wb","wq","wk","wb","wn","wr"]
    ]

#Basic
def inside(r, c):
    return 0 <= r < 8 and 0 <= c < 8

def is_white(piece):
    return piece.startswith("w")

def is_black(piece):
    return piece.startswith("b")

def opponent(color):
    return "b" if color == "w" else "w"

def square_name(r, c):
    return chr(ord("a") + c) + str(8 - r)

def square_from_name(sq):
    return (8 - int(sq[1]), ord(sq[0]) - ord("a"))

#Notific 
def show_notification(text, color=(255, 200, 50)):
    global notification_text, notification_timer, notification_color
    notification_text = text
    notification_timer = 180
    notification_color = color

def draw_notification():
    global notification_timer
    if notification_timer > 0:
        alpha = min(255, notification_timer * 2)
        text_surf = font_mid.render(notification_text, True, (255, 255, 255))
        bg_width = text_surf.get_width() + 40
        bg_height = text_surf.get_height() + 20

        bg = pygame.Surface((bg_width, bg_height))
        bg.set_alpha(alpha)
        bg.fill(notification_color)

        x = (WIDTH - bg_width) // 2
        y = 120

        screen.blit(bg, (x, y))

        border_surf = pygame.Surface((bg_width, bg_height), pygame.SRCALPHA)
        pygame.draw.rect(border_surf, (255, 255, 255, alpha), (0, 0, bg_width, bg_height), 3, border_radius=10)
        screen.blit(border_surf, (x, y))

        text_surf.set_alpha(alpha)
        screen.blit(text_surf, (x + 20, y + 10))

        notification_timer -= 1

#Board Background
def build_static_board_surface():
    surf = pygame.Surface((WIDTH, HEIGHT))
    surf.fill(PANEL_BG)

    # Draw board
    for r in range(ROWS):
        for c in range(COLS):
            color = LIGHT if (r + c) % 2 == 0 else DARK
            x = BOARD_OFFSET_X + c * SQUARE_SIZE
            y = BOARD_OFFSET_Y + r * SQUARE_SIZE
            pygame.draw.rect(surf, color, (x, y, SQUARE_SIZE, SQUARE_SIZE))

    # Coordinates
    coord_color = (150, 150, 150)
    for i in range(8):
        file_label = font_small.render(chr(ord('a') + i), True, coord_color)
        surf.blit(file_label, (BOARD_OFFSET_X + i * SQUARE_SIZE + SQUARE_SIZE // 2 - 5,
                               BOARD_OFFSET_Y + BOARD_SIZE + 5))

        rank_label = font_small.render(str(8 - i), True, coord_color)
        surf.blit(rank_label, (BOARD_OFFSET_X - 25,
                               BOARD_OFFSET_Y + i * SQUARE_SIZE + SQUARE_SIZE // 2 - 8))
    return surf

STATIC_BG = build_static_board_surface()

#Function
def draw_board(selected_square=None, legal_moves=None, last_move=None, board=None, check_square=None):
    # Highlight last move
    if last_move:
        (fr, fc), (tr, tc) = last_move
        for rr, cc in [(fr, fc), (tr, tc)]:
            x = BOARD_OFFSET_X + cc * SQUARE_SIZE
            y = BOARD_OFFSET_Y + rr * SQUARE_SIZE
            s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE))
            s.set_alpha(100)
            s.fill((255, 255, 100))
            screen.blit(s, (x, y))
    
    # Highlight check
    if check_square:
        r, c = check_square
        x = BOARD_OFFSET_X + c * SQUARE_SIZE
        y = BOARD_OFFSET_Y + r * SQUARE_SIZE
        for i in range(3):
            s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
            alpha = 80 - i * 20
            pygame.draw.rect(s, (*CHECK_HIGHLIGHT, alpha), (0, 0, SQUARE_SIZE, SQUARE_SIZE), 5 - i)
            screen.blit(s, (x, y))

    # Highlight selected square
    if selected_square:
        r, c = selected_square
        x = BOARD_OFFSET_X + c * SQUARE_SIZE
        y = BOARD_OFFSET_Y + r * SQUARE_SIZE
        pygame.draw.rect(screen, SELECTED_HIGHLIGHT, (x, y, SQUARE_SIZE, SQUARE_SIZE), 5)

    # Show legal moves
    if legal_moves and board:
        for (mr, mc) in legal_moves:
            cx = BOARD_OFFSET_X + mc * SQUARE_SIZE + SQUARE_SIZE // 2
            cy = BOARD_OFFSET_Y + mr * SQUARE_SIZE + SQUARE_SIZE // 2

            is_capture = board[mr][mc] != ""
            if is_capture:
                # Animated ring for captures
                for i in range(2):
                    pygame.draw.circle(screen, CAPTURE_HIGHLIGHT, (cx, cy), SQUARE_SIZE // 3 - i * 2, 3)
            else:
                pygame.draw.circle(screen, MOVE_DOT, (cx, cy), 12)

def draw_pieces(board, piece_images):
    global animating_piece, animation_progress
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece != "":
                if animating_piece and (r, c) == anim_from and animation_progress < 1:
                    continue
                x = BOARD_OFFSET_X + c * SQUARE_SIZE
                y = BOARD_OFFSET_Y + r * SQUARE_SIZE
                screen.blit(piece_images[piece], (x, y))

    # Smooth animation
    if animating_piece and animation_progress < 1:
        fr, fc = anim_from
        tr, tc = anim_to

        start_x = BOARD_OFFSET_X + fc * SQUARE_SIZE
        start_y = BOARD_OFFSET_Y + fr * SQUARE_SIZE
        end_x = BOARD_OFFSET_X + tc * SQUARE_SIZE
        end_y = BOARD_OFFSET_Y + tr * SQUARE_SIZE

        t = animation_progress
        ease_t = t * t * (3 - 2 * t)
        current_x = start_x + (end_x - start_x) * ease_t
        current_y = start_y + (end_y - start_y) * ease_t

        # Add slight arc to movement
        arc_height = 20 * (1 - (2 * t - 1) ** 2)
        current_y -= arc_height

        screen.blit(anim_piece_img, (current_x, current_y))

def draw_eval_bar(eval_cp):
    x = EVAL_BAR_X
    y = BOARD_OFFSET_Y
    h = BOARD_SIZE

    pygame.draw.rect(screen, (60, 60, 60), (x, y, EVAL_BAR_WIDTH, h))

    max_cp = 1500
    val = clamp(eval_cp, -max_cp, max_cp)
    ratio = (val + max_cp) / (2 * max_cp)

    white_h = int(h * ratio)
    black_h = h - white_h

    pygame.draw.rect(screen, (40, 40, 40), (x, y, EVAL_BAR_WIDTH, black_h))
    pygame.draw.rect(screen, (245, 245, 245), (x, y + black_h, EVAL_BAR_WIDTH, white_h))
    pygame.draw.rect(screen, (20, 20, 20), (x, y, EVAL_BAR_WIDTH, h), 2)

    eval_text = f"{eval_cp / 100:.1f}"
    text_surf = font_eval.render(eval_text, True, (255, 255, 255))
    text_bg = pygame.Surface((EVAL_BAR_WIDTH + 10, 30))
    text_bg.fill((50, 50, 50))
    text_bg.set_alpha(220)

    text_y = y + black_h - 15
    text_y = max(y + 5, min(y + h - 35, text_y))

    screen.blit(text_bg, (x - 5, text_y))
    screen.blit(text_surf, (x + (EVAL_BAR_WIDTH - text_surf.get_width()) // 2, text_y + 7))

def draw_status_bar(text, turn):
    bar_y = 20
    pygame.draw.rect(screen, (240, 240, 240), (BOARD_OFFSET_X, bar_y, BOARD_SIZE, 45), border_radius=8)
    pygame.draw.rect(screen, (150, 150, 150), (BOARD_OFFSET_X, bar_y, BOARD_SIZE, 45), 2, border_radius=8)

    label = font_small.render(text, True, TEXT_COLOR)
    screen.blit(label, (BOARD_OFFSET_X + 10, bar_y + 13))

    indicator_color = (255, 255, 255) if turn == "w" else (30, 30, 30)
    pygame.draw.circle(screen, indicator_color, (BOARD_OFFSET_X + BOARD_SIZE - 30, bar_y + 22), 12)
    pygame.draw.circle(screen, (100, 100, 100), (BOARD_OFFSET_X + BOARD_SIZE - 30, bar_y + 22), 12, 2)

def draw_move_history_panel(moves):
    """Draw move history on the right side"""
    panel_x = EVAL_BAR_X + EVAL_BAR_WIDTH + 20
    panel_y = BOARD_OFFSET_Y
    panel_w = WIDTH - panel_x - 20
    panel_h = 300

    pygame.draw.rect(screen, (60, 60, 70), (panel_x, panel_y, panel_w, panel_h), border_radius=8)
    pygame.draw.rect(screen, (100, 100, 110), (panel_x, panel_y, panel_w, panel_h), 2, border_radius=8)

    title = font_small.render("Move History", True, (255, 255, 255))
    screen.blit(title, (panel_x + 10, panel_y + 10))

    # Show last 10 moves
    start_y = panel_y + 40
    for i, (_, (from_sq, to_sq), turn, _, _) in enumerate(moves[-10:]):
        fr, fc = from_sq
        tr, tc = to_sq
        move_text = f"{square_name(fr, fc)}{square_name(tr, tc)}"
        color = (255, 255, 255) if turn == "w" else (200, 200, 200)
        
        move_num = len(moves) - 10 + i + 1
        text = font_tiny.render(f"{move_num}. {move_text}", True, color)
        screen.blit(text, (panel_x + 15, start_y + i * 22))

def draw_start_screen():
    screen.fill((30, 30, 40))

    title = font_big.render("♔ Chessy Pro ♔", True, (255, 215, 0))
    subtitle = font_mid.render("Enhanced Edition", True, (180, 180, 200))

    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 190))

    options = [
        "1: Play vs AI (Random Color)",
        "2: Play vs Human",
        "3: AI vs AI (Watch)",
        "ESC: Exit"
    ]
    for i, opt in enumerate(options):
        msg = font_small.render(opt, True, (220, 220, 220))
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 280 + i * 50))

    features = font_tiny.render("Features: Transposition Tables • Move Ordering • Quiescence Search • Smooth Animations", True, (150, 150, 160))
    screen.blit(features, (WIDTH // 2 - features.get_width() // 2, HEIGHT - 40))

def get_square_from_mouse(pos):
    x, y = pos
    if x < BOARD_OFFSET_X or x >= BOARD_OFFSET_X + BOARD_SIZE:
        return None
    if y < BOARD_OFFSET_Y or y >= BOARD_OFFSET_Y + BOARD_SIZE:
        return None

    c = (x - BOARD_OFFSET_X) // SQUARE_SIZE
    r = (y - BOARD_OFFSET_Y) // SQUARE_SIZE
    if inside(r, c):
        return (r, c)
    return None

#Move Generation
def pseudo_legal_moves(board, r, c, castling, ep_target):
    piece = board[r][c]
    if piece == "":
        return []
    color = "w" if is_white(piece) else "b"
    ptype = piece[1]
    moves = []

    def add_move(rr, cc):
        if inside(rr, cc):
            target = board[rr][cc]
            if target == "":
                moves.append((rr, cc))
                return True
            if (color == "w" and is_black(target)) or (color == "b" and is_white(target)):
                moves.append((rr, cc))
            return False
        return False

    if ptype == "p":
        direction = -1 if color == "w" else 1
        start_row = 6 if color == "w" else 1
        nr = r + direction

        if inside(nr, c) and board[nr][c] == "":
            moves.append((nr, c))
            nr2 = r + 2 * direction
            if r == start_row and inside(nr2, c) and board[nr2][c] == "":
                moves.append((nr2, c))

        for dc in [-1, 1]:
            cr, cc = r + direction, c + dc
            if inside(cr, cc):
                target = board[cr][cc]
                if target != "" and ((color == "w" and is_black(target)) or (color == "b" and is_white(target))):
                    moves.append((cr, cc))

        if ep_target:
            epr, epc = square_from_name(ep_target)
            if epr == r + direction and abs(epc - c) == 1:
                moves.append((epr, epc))

    elif ptype == "r":
        for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
            rr, cc = r + dr, c + dc
            while inside(rr, cc):
                if not add_move(rr, cc):
                    break
                rr += dr
                cc += dc

    elif ptype == "b":
        for dr, dc in [(1,1),(1,-1),(-1,1),(-1,-1)]:
            rr, cc = r + dr, c + dc
            while inside(rr, cc):
                if not add_move(rr, cc):
                    break
                rr += dr
                cc += dc

    elif ptype == "q":
        for dr, dc in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            rr, cc = r + dr, c + dc
            while inside(rr, cc):
                if not add_move(rr, cc):
                    break
                rr += dr
                cc += dc

    elif ptype == "n":
        for dr, dc in [(2,1),(2,-1),(-2,1),(-2,-1),(1,2),(1,-2),(-1,2),(-1,-2)]:
            rr, cc = r + dr, c + dc
            if inside(rr, cc):
                target = board[rr][cc]
                if target == "" or ((color == "w" and is_black(target)) or (color == "b" and is_white(target))):
                    moves.append((rr, cc))

    elif ptype == "k":
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                rr, cc = r + dr, c + dc
                if inside(rr, cc):
                    target = board[rr][cc]
                    if target == "" or ((color == "w" and is_black(target)) or (color == "b" and is_white(target))):
                        moves.append((rr, cc))

        if color == "w" and r == 7 and c == 4:
            if "K" in castling:
                if board[7][5] == "" and board[7][6] == "":
                    moves.append((7, 6))
            if "Q" in castling:
                if board[7][3] == "" and board[7][2] == "" and board[7][1] == "":
                    moves.append((7, 2))
        if color == "b" and r == 0 and c == 4:
            if "k" in castling:
                if board[0][5] == "" and board[0][6] == "":
                    moves.append((0, 6))
            if "q" in castling:
                if board[0][3] == "" and board[0][2] == "" and board[0][1] == "":
                    moves.append((0, 2))

    return moves

def find_king(board, color):
    king = color + "k"
    for r in range(8):
        for c in range(8):
            if board[r][c] == king:
                return (r, c)
    return None

def is_in_check(board, color, castling, ep_target):
    king_pos = find_king(board, color)
    if not king_pos:
        return True
    kr, kc = king_pos
    enemy = opponent(color)

    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != "" and piece.startswith(enemy):
                if (kr, kc) in pseudo_legal_moves(board, r, c, castling, ep_target):
                    return True
    return False

def make_move(board, from_sq, to_sq, turn, castling, ep_target):
    fr, fc = from_sq
    tr, tc = to_sq
    piece = board[fr][fc]
    captured = board[tr][tc]

    new_board = fast_copy_board(board)
    new_castling = castling
    new_ep = ""

    if piece[1] == "p" and ep_target:
        epr, epc = square_from_name(ep_target)
        if (tr, tc) == (epr, epc) and captured == "":
            cap_r = fr
            cap_c = tc
            new_board[cap_r][cap_c] = ""

    new_board[tr][tc] = piece
    new_board[fr][fc] = ""

    if piece[1] == "p" and abs(tr - fr) == 2:
        mid_r = (tr + fr) // 2
        new_ep = square_name(mid_r, fc)

    if piece == "wk":
        new_castling = new_castling.replace("K", "").replace("Q", "")
    if piece == "bk":
        new_castling = new_castling.replace("k", "").replace("q", "")

    if piece == "wr":
        if (fr, fc) == (7, 0):
            new_castling = new_castling.replace("Q", "")
        if (fr, fc) == (7, 7):
            new_castling = new_castling.replace("K", "")
    if piece == "br":
        if (fr, fc) == (0, 0):
            new_castling = new_castling.replace("q", "")
        if (fr, fc) == (0, 7):
            new_castling = new_castling.replace("k", "")

    if captured == "wr":
        if (tr, tc) == (7, 0):
            new_castling = new_castling.replace("Q", "")
        if (tr, tc) == (7, 7):
            new_castling = new_castling.replace("K", "")
    if captured == "br":
        if (tr, tc) == (0, 0):
            new_castling = new_castling.replace("q", "")
        if (tr, tc) == (0, 7):
            new_castling = new_castling.replace("k", "")

    if piece[1] == "k" and abs(tc - fc) == 2:
        if tc == 6:
            rook_from = (fr, 7)
            rook_to = (fr, 5)
        else:
            rook_from = (fr, 0)
            rook_to = (fr, 3)
        rr1, rc1 = rook_from
        rr2, rc2 = rook_to
        new_board[rr2][rc2] = new_board[rr1][rc1]
        new_board[rr1][rc1] = ""

    return new_board, new_castling, new_ep

def legal_moves_for_piece(board, r, c, turn, castling, ep_target):
    piece = board[r][c]
    if piece == "" or not piece.startswith(turn):
        return []

    candidates = pseudo_legal_moves(board, r, c, castling, ep_target)
    legal = []

    for (tr, tc) in candidates:
        test_board, test_castling, test_ep = make_move(board, (r, c), (tr, tc), turn, castling, ep_target)

        if piece[1] == "k" and abs(tc - c) == 2:
            if is_in_check(board, turn, castling, ep_target):
                continue
            squares = [(r, 5), (r, 6)] if tc == 6 else [(r, 3), (r, 2)]
            ok = True
            for sr, sc in squares:
                temp_board = fast_copy_board(board)
                temp_board[sr][sc] = temp_board[r][c]
                temp_board[r][c] = ""
                if is_in_check(temp_board, turn, castling, ep_target):
                    ok = False
                    break
            if not ok:
                continue

        if not is_in_check(test_board, turn, test_castling, test_ep):
            legal.append((tr, tc))

    return legal

def has_any_legal_move(board, color, castling, ep_target):
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != "" and piece.startswith(color):
                if legal_moves_for_piece(board, r, c, color, castling, ep_target):
                    return True
    return False

def is_checkmate(board, color, castling, ep_target):
    return is_in_check(board, color, castling, ep_target) and not has_any_legal_move(board, color, castling, ep_target)

def is_stalemate(board, color, castling, ep_target):
    return (not is_in_check(board, color, castling, ep_target)) and (not has_any_legal_move(board, color, castling, ep_target))

def is_endgame_fast(board):
    queens = 0
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p and p[1] == "q":
                queens += 1
    return queens == 0

def evaluate_position(board):
    score = 0
    endgame = is_endgame_fast(board)
    king_table = KING_EG if endgame else KING_MG

    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece == "":
                continue

            ptype = piece[1]
            val = piece_values.get(ptype, 0)

            if ptype == 'p':
                pos = PAWN_TABLE[r][c] if is_white(piece) else PAWN_TABLE[7-r][c]
            elif ptype == 'n':
                pos = KNIGHT_TABLE[r][c] if is_white(piece) else KNIGHT_TABLE[7-r][c]
            elif ptype == 'b':
                pos = BISHOP_TABLE[r][c] if is_white(piece) else BISHOP_TABLE[7-r][c]
            elif ptype == 'r':
                pos = ROOK_TABLE[r][c] if is_white(piece) else ROOK_TABLE[7-r][c]
            elif ptype == 'q':
                pos = QUEEN_TABLE[r][c] if is_white(piece) else QUEEN_TABLE[7-r][c]
            elif ptype == 'k':
                pos = king_table[r][c] if is_white(piece) else king_table[7-r][c]
            else:
                pos = 0

            total = val + pos
            score += total if is_white(piece) else -total

    return score

def order_moves(board, from_sq, moves):
    fr, fc = from_sq
    attacker = board[fr][fc]
    attacker_val = piece_values[attacker[1]]

    def score(move):
        tr, tc = move
        victim = board[tr][tc]
        s = 0
        if victim:
            s += piece_values[victim[1]] * 10 - attacker_val
        return s

    return sorted(moves, key=score, reverse=True)

def quiescence(board, turn, castling, ep_target, alpha, beta):
    stand_pat = evaluate_position(board)
    if turn == "b":
        stand_pat = -stand_pat

    if stand_pat >= beta:
        return beta
    if stand_pat > alpha:
        alpha = stand_pat

    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != "" and piece.startswith(turn):
                legal = legal_moves_for_piece(board, r, c, turn, castling, ep_target)

                captures = [m for m in legal if board[m[0]][m[1]] != ""]
                if not captures:
                    continue

                captures = order_moves(board, (r, c), captures)

                for move in captures:
                    nb, nc, nep = make_move(board, (r, c), move, turn, castling, ep_target)
                    score = -quiescence(nb, opponent(turn), nc, nep, -beta, -alpha)

                    if score >= beta:
                        return beta
                    if score > alpha:
                        alpha = score

    return alpha

def minimax(board, turn, castling, ep_target, depth, alpha, beta, start_time, limit):
    # Check transposition table
    pos_hash = zobrist_hash(board, turn, castling, ep_target)
    if pos_hash in transposition_table:
        tt_depth, tt_score, tt_move = transposition_table[pos_hash]
        if tt_depth >= depth:
            return tt_score, tt_move

    if time.time() - start_time > limit:
        score = evaluate_position(board)
        return (score if turn == "w" else -score), None

    if depth == 0:
        return quiescence(board, turn, castling, ep_target, alpha, beta), None

    if is_checkmate(board, turn, castling, ep_target):
        return -100000 + (5 - depth), None
    if is_stalemate(board, turn, castling, ep_target):
        return 0, None

    best_move = None
    best_score = float("-inf")

    moves_list = []
    for r in range(8):
        for c in range(8):
            piece = board[r][c]
            if piece != "" and piece.startswith(turn):
                legal = legal_moves_for_piece(board, r, c, turn, castling, ep_target)
                legal = order_moves(board, (r, c), legal)
                for m in legal:
                    moves_list.append(((r, c), m))

    def global_score(entry):
        (_, _), (tr, tc) = entry
        victim = board[tr][tc]
        return piece_values[victim[1]] if victim else 0

    moves_list.sort(key=global_score, reverse=True)

    for (from_sq, to_sq) in moves_list:
        nb, nc, nep = make_move(board, from_sq, to_sq, turn, castling, ep_target)

        tr, tc = to_sq
        moved_piece = nb[tr][tc]
        if moved_piece[1] == "p":
            if (turn == "w" and tr == 0) or (turn == "b" and tr == 7):
                nb[tr][tc] = turn + "q"

        score, _ = minimax(nb, opponent(turn), nc, nep, depth - 1, -beta, -alpha, start_time, limit)
        score = -score

        if score > best_score:
            best_score = score
            best_move = (from_sq, to_sq)

        alpha = max(alpha, score)
        if alpha >= beta:
            break

    # Store in transposition table
    if len(transposition_table) < MAX_TT_SIZE:
        transposition_table[pos_hash] = (depth, best_score, best_move)

    return best_score, best_move

def get_ai_move_threaded(board, turn, castling, ep_target, difficulty, result_holder):
    start_time = time.time()
    limit = 3.0
    best = None

    for depth in range(1, difficulty + 1):
        if time.time() - start_time > limit * 0.9:
            break
        _, move = minimax(board, turn, castling, ep_target, depth, float("-inf"), float("inf"), start_time, limit)
        if move:
            best = move

    result_holder[0] = best

def promotion_popup(color, piece_images):
    btn_q = Button(WIDTH//2 - 220, HEIGHT//2 - 30, 100, 60, "Queen")
    btn_r = Button(WIDTH//2 - 100, HEIGHT//2 - 30, 100, 60, "Rook")
    btn_b = Button(WIDTH//2 + 20, HEIGHT//2 - 30, 100, 60, "Bishop")
    btn_n = Button(WIDTH//2 + 140, HEIGHT//2 - 30, 100, 60, "Knight")

    while True:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        title = font_mid.render("Promote Pawn", True, (255, 255, 255))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 100))

        btn_q.draw(screen, btn_q.rect.collidepoint(mouse_pos))
        btn_r.draw(screen, btn_r.rect.collidepoint(mouse_pos))
        btn_b.draw(screen, btn_b.rect.collidepoint(mouse_pos))
        btn_n.draw(screen, btn_n.rect.collidepoint(mouse_pos))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_q.is_clicked(mouse_pos): return color + "q"
                if btn_r.is_clicked(mouse_pos): return color + "r"
                if btn_b.is_clicked(mouse_pos): return color + "b"
                if btn_n.is_clicked(mouse_pos): return color + "n"

def reset_game():
    global transposition_table, particles
    transposition_table.clear()
    particles.clear()
    board = create_starting_board()
    return board, "w", "KQkq", "", 0, 1, None, [], None, "White to move", []

# Game state
piece_images = load_piece_images()
btn_surrender = Button(BOARD_OFFSET_X, HEIGHT - 55, 130, 45, "RESIGN", (255, 100, 100))
btn_draw = Button(BOARD_OFFSET_X + 140, HEIGHT - 55, 130, 45, "DRAW", (100, 150, 255))
btn_new = Button(BOARD_OFFSET_X + 280, HEIGHT - 55, 130, 45, "NEW GAME", (100, 200, 100))
btn_undo = Button(BOARD_OFFSET_X + 420, HEIGHT - 55, 130, 45, "UNDO", (200, 150, 50))

board, turn, castling, ep_target, halfmove, fullmove, selected_square, legal_moves, winner, status_text, move_history = reset_game()

state = "menu"
over_reason = ""
ai_mode = False
ai_color = "b"
ai_thinking = False
ai_thread = None
ai_result = [None]
last_move = None
check_square = None
eval_white = evaluate_position(board)
watch_mode = False

running = True

# Main loop
while running:
    clock.tick(120)
    mouse_pos = pygame.mouse.get_pos()

    # Update particles
    for p in particles[:]:
        p.update()
        if p.life <= 0:
            particles.remove(p)

    if animating_piece:
        animation_progress += 0.12
        if animation_progress >= 1:
            animation_progress = 0.0
            animating_piece = None

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if state == "menu":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    board, turn, castling, ep_target, halfmove, fullmove, selected_square, legal_moves, winner, status_text, move_history = reset_game()
                    ai_mode = True
                    watch_mode = False
                    human_color = random.choice(["w", "b"])
                    ai_color = opponent(human_color)
                    eval_white = evaluate_position(board)
                    state = "playing"
                    show_notification(f"You are {'White' if human_color == 'w' else 'Black'}!", (100, 200, 255))

                elif event.key == pygame.K_2:
                    board, turn, castling, ep_target, halfmove, fullmove, selected_square, legal_moves, winner, status_text, move_history = reset_game()
                    ai_mode = False
                    watch_mode = False
                    eval_white = evaluate_position(board)
                    state = "playing"

                elif event.key == pygame.K_3:
                    board, turn, castling, ep_target, halfmove, fullmove, selected_square, legal_moves, winner, status_text, move_history = reset_game()
                    ai_mode = True
                    watch_mode = True
                    ai_color = "w"
                    eval_white = evaluate_position(board)
                    state = "playing"
                    show_notification("AI vs AI - Watch Mode", (255, 200, 50))

                elif event.key == pygame.K_ESCAPE:
                    running = False

        elif state == "playing" and not ai_thinking:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_new.is_clicked(mouse_pos):
                    state = "menu"
                    continue

                if btn_undo.is_clicked(mouse_pos) and move_history and not watch_mode:
                    if ai_mode and len(move_history) >= 2:
                        board, _, turn, castling, ep_target = move_history[-2]
                        board = fast_copy_board(board)
                        move_history = move_history[:-2]
                        last_move = move_history[-1][1] if move_history else None
                    elif not ai_mode and move_history:
                        board, _, turn, castling, ep_target = move_history[-1]
                        board = fast_copy_board(board)
                        move_history = move_history[:-1]
                        last_move = move_history[-1][1] if move_history else None
                    
                    eval_white = evaluate_position(board)
                    selected_square, legal_moves = None, []
                    check_square = None
                    show_notification("Move undone", (150, 150, 255))
                    continue

                if btn_surrender.is_clicked(mouse_pos) and not watch_mode:
                    winner, over_reason, state = opponent(turn), "RESIGNATION", "over"
                    continue

                if btn_draw.is_clicked(mouse_pos) and not watch_mode:
                    winner, over_reason, state = None, "DRAW AGREED", "over"
                    continue

                if watch_mode:
                    continue

                sq = get_square_from_mouse(mouse_pos)
                if not sq:
                    continue

                r, c = sq
                clicked_piece = board[r][c]

                if selected_square is None:
                    if clicked_piece != "" and clicked_piece.startswith(turn):
                        selected_square = (r, c)
                        legal_moves = legal_moves_for_piece(board, r, c, turn, castling, ep_target)
                else:
                    if (r, c) in legal_moves:
                        captured = board[r][c]
                        if captured != "":
                            cx = BOARD_OFFSET_X + c * SQUARE_SIZE + SQUARE_SIZE // 2
                            cy = BOARD_OFFSET_Y + r * SQUARE_SIZE + SQUARE_SIZE // 2
                            create_capture_particles(cx, cy)

                        move_history.append((fast_copy_board(board), (selected_square, (r, c)), turn, castling, ep_target))

                        animating_piece = board[selected_square[0]][selected_square[1]]
                        anim_from = selected_square
                        anim_to = (r, c)
                        anim_piece_img = piece_images[animating_piece]
                        animation_progress = 0.0

                        board, castling, new_ep = make_move(board, selected_square, (r, c), turn, castling, ep_target)
                        ep_target = new_ep

                        moved_piece = board[r][c]
                        if moved_piece[1] == "p":
                            if (turn == "w" and r == 0) or (turn == "b" and r == 7):
                                board[r][c] = promotion_popup(turn, piece_images)

                        last_move = (selected_square, (r, c))
                        turn = opponent(turn)
                        eval_white = evaluate_position(board)

                        check_square = None
                        if is_checkmate(board, turn, castling, ep_target):
                            winner, over_reason, state = opponent(turn), "CHECKMATE", "over"
                        elif is_stalemate(board, turn, castling, ep_target):
                            winner, over_reason, state = None, "STALEMATE", "over"
                        elif is_in_check(board, turn, castling, ep_target):
                            status_text = f"{'White' if turn == 'w' else 'Black'} is in CHECK!"
                            show_notification(status_text, (255, 100, 100))
                            check_square = find_king(board, turn)
                        else:
                            status_text = f"{'White' if turn == 'w' else 'Black'} to move"

                    selected_square, legal_moves = None, []

        elif state == "over":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    state = "menu"
                elif event.key == pygame.K_ESCAPE:
                    running = False

    # AI logic
    if state == "playing" and ai_mode and (turn == ai_color or watch_mode) and not ai_thinking:
        ai_thinking = True
        status_text = "AI is thinking..."
        ai_result = [None]
        board_copy = fast_copy_board(board)
        ai_thread = threading.Thread(
            target=get_ai_move_threaded,
            args=(board_copy, turn, castling, ep_target, 6, ai_result),
            daemon=True
        )
        ai_thread.start()

    if ai_thinking and ai_thread and not ai_thread.is_alive():
        move = ai_result[0]
        if move:
            from_sq, to_sq = move
            
            captured = board[to_sq[0]][to_sq[1]]
            if captured != "":
                cx = BOARD_OFFSET_X + to_sq[1] * SQUARE_SIZE + SQUARE_SIZE // 2
                cy = BOARD_OFFSET_Y + to_sq[0] * SQUARE_SIZE + SQUARE_SIZE // 2
                create_capture_particles(cx, cy)

            move_history.append((fast_copy_board(board), (from_sq, to_sq), turn, castling, ep_target))

            animating_piece = board[from_sq[0]][from_sq[1]]
            anim_from = from_sq
            anim_to = to_sq
            anim_piece_img = piece_images[animating_piece]
            animation_progress = 0.0

            board, castling, new_ep = make_move(board, from_sq, to_sq, turn, castling, ep_target)
            ep_target = new_ep

            moved_piece = board[to_sq[0]][to_sq[1]]
            if moved_piece[1] == "p":
                if (turn == "w" and to_sq[0] == 0) or (turn == "b" and to_sq[0] == 7):
                    board[to_sq[0]][to_sq[1]] = turn + "q"

            last_move = (from_sq, to_sq)
            turn = opponent(turn)
            eval_white = evaluate_position(board)

            check_square = None
            if is_checkmate(board, turn, castling, ep_target):
                winner, over_reason, state = opponent(turn), "CHECKMATE", "over"
            elif is_stalemate(board, turn, castling, ep_target):
                winner, over_reason, state = None, "STALEMATE", "over"
            elif is_in_check(board, turn, castling, ep_target):
                status_text = f"{'White' if turn == 'w' else 'Black'} is in CHECK!"
                show_notification(status_text, (255, 100, 100))
                check_square = find_king(board, turn)
            else:
                status_text = f"{'White' if turn == 'w' else 'Black'} to move"

        ai_thinking = False
        ai_thread = None

    # Rendering
    if state == "menu":
        draw_start_screen()
    else:
        screen.blit(STATIC_BG, (0, 0))
        draw_status_bar(status_text, turn)
        draw_board(selected_square, legal_moves, last_move, board, check_square)
        draw_pieces(board, piece_images)
        draw_eval_bar(eval_white)
        draw_move_history_panel(move_history)
        draw_notification()

        for p in particles:
            p.draw(screen)

        btn_surrender.draw(screen, btn_surrender.rect.collidepoint(mouse_pos))
        btn_draw.draw(screen, btn_draw.rect.collidepoint(mouse_pos))
        btn_new.draw(screen, btn_new.rect.collidepoint(mouse_pos))
        btn_undo.draw(screen, btn_undo.rect.collidepoint(mouse_pos))

        if state == "over":
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(220)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            msg = "DRAW!" if winner is None else ("WHITE WINS!" if winner == "w" else "BLACK WINS!")
            big_text = font_big.render(msg, True, (255, 215, 0))
            reason_text = font_mid.render(over_reason, True, (220, 220, 220))
            small_text = font_small.render("Press R to Menu | ESC to Exit", True, (180, 180, 180))

            screen.blit(big_text, (WIDTH//2 - big_text.get_width()//2, HEIGHT//2 - 120))
            screen.blit(reason_text, (WIDTH//2 - reason_text.get_width()//2, HEIGHT//2 - 40))
            screen.blit(small_text, (WIDTH//2 - small_text.get_width()//2, HEIGHT//2 + 40))

    pygame.display.flip()

pygame.quit()
sys.exit()