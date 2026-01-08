import pygame
import sys

BOARD_SIZE = 20
CELL_SIZE = 32
MARGIN = 40
WINDOW_SIZE = BOARD_SIZE * CELL_SIZE + MARGIN * 2

BLACK = (0, 0, 0)
BROWN = (180, 140, 90)

pygame.init()

screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE))
pygame.display.set_caption("Gomoku - Goban")

font = pygame.font.SysFont(None, 18)

def draw_board():
    screen.fill(BROWN)

    for i in range(BOARD_SIZE + 1):
        pygame.draw.line(
            screen,
            BLACK,
            (MARGIN, MARGIN + i * CELL_SIZE),
            (WINDOW_SIZE - MARGIN, MARGIN + i * CELL_SIZE)
        )

        pygame.draw.line(
            screen,
            BLACK,
            (MARGIN + i * CELL_SIZE, MARGIN),
            (MARGIN + i * CELL_SIZE, WINDOW_SIZE - MARGIN)
        )

    for i in range(BOARD_SIZE):
        text = font.render(str(i), True, BLACK)
        screen.blit(
            text,
            (MARGIN + i * CELL_SIZE + CELL_SIZE // 4, MARGIN // 4)
        )

    for i in range(BOARD_SIZE):
        text = font.render(str(i), True, BLACK)
        screen.blit(
            text,
            (MARGIN // 4, MARGIN + i * CELL_SIZE + CELL_SIZE // 4)
        )

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    draw_board()
    pygame.display.flip()
