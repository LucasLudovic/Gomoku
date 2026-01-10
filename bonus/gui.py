import pygame
import subprocess
import sys

BOARD_SIZE = 20
CELL_SIZE = 32
MARGIN = 40
WINDOW_SIZE = BOARD_SIZE * CELL_SIZE + MARGIN * 2

BLACK = (0, 0, 0)
WHITE = (240, 240, 240)
BROWN = (180, 140, 90)
RED = (200, 50, 50)
GREEN = (50, 200, 50)

pygame.init()

screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Gomoku - Goban")

font = pygame.font.SysFont(None, 36)
small_font = pygame.font.SysFont(None, 18)
clock = pygame.time.Clock()

board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
game_over = False
winner = 0

bot = subprocess.Popen(
    ["./pbrain-gomoku-ai"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True,
    bufsize=1
)

def send(cmd):
    bot.stdin.write(cmd + "\n")
    bot.stdin.flush()

def receive():
    return bot.stdout.readline().strip()

def check_win(x, y, player):
    directions = [(1,0), (0,1), (1,1), (1,-1)]
    for dx, dy in directions:
        count = 1
        i = 1
        while 0 <= x + dx*i < BOARD_SIZE and 0 <= y + dy*i < BOARD_SIZE and board[y + dy*i][x + dx*i] == player:
            count += 1
            i += 1
        i = 1
        while 0 <= x - dx*i < BOARD_SIZE and 0 <= y - dy*i < BOARD_SIZE and board[y - dy*i][x - dx*i] == player:
            count += 1
            i += 1
        if count >= 5:
            return True
    return False

send("START 20")
receive()
send("BEGIN")
bx, by = map(int, receive().split(','))
board[by][bx] = 1

def draw_board():
    screen.fill(BROWN)
    for i in range(BOARD_SIZE):
        x = MARGIN + i * CELL_SIZE
        y = MARGIN + i * CELL_SIZE
        pygame.draw.line(screen, BLACK, (MARGIN, y), (MARGIN + (BOARD_SIZE - 1) * CELL_SIZE, y))
        pygame.draw.line(screen, BLACK, (x, MARGIN), (x, MARGIN + (BOARD_SIZE - 1) * CELL_SIZE))
    for i in range(BOARD_SIZE):
        screen.blit(small_font.render(str(i), True, BLACK), (MARGIN + i * CELL_SIZE - 6, 10))
        screen.blit(small_font.render(str(i), True, BLACK), (10, MARGIN + i * CELL_SIZE - 6))

def draw_stones():
    for y in range(BOARD_SIZE):
        for x in range(BOARD_SIZE):
            if board[y][x] != 0:
                color = BLACK if board[y][x] == 1 else WHITE
                pygame.draw.circle(
                    screen,
                    color,
                    (MARGIN + x * CELL_SIZE, MARGIN + y * CELL_SIZE),
                    CELL_SIZE // 2 - 4
                )

def draw_hover(mx, my):
    if game_over:
        return
    x = round((mx - MARGIN) / CELL_SIZE)
    y = round((my - MARGIN) / CELL_SIZE)
    if 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE and board[y][x] == 0:
        pygame.draw.circle(
            screen,
            RED,
            (MARGIN + x * CELL_SIZE, MARGIN + y * CELL_SIZE),
            4
        )

def draw_winner():
    if winner == 0:
        return
    text = "BOT WINS" if winner == 1 else "YOU WIN"
    surface = font.render(text, True, GREEN)
    rect = surface.get_rect(center=(WINDOW_SIZE//2, WINDOW_SIZE//2))
    screen.blit(surface, rect)

while True:
    mx, my = pygame.mouse.get_pos()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            send("END")
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            x = round((mx - MARGIN) / CELL_SIZE)
            y = round((my - MARGIN) / CELL_SIZE)
            if 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE and board[y][x] == 0:
                board[y][x] = 2
                if check_win(x, y, 2):
                    game_over = True
                    winner = 2
                else:
                    send(f"TURN {x},{y}")
                    reply = receive()
                    if reply:
                        bx, by = map(int, reply.split(','))
                        board[by][bx] = 1
                        if check_win(bx, by, 1):
                            game_over = True
                            winner = 1

    draw_board()
    draw_stones()
    draw_hover(mx, my)
    draw_winner()
    pygame.display.flip()
    clock.tick(60)
