from typing import List

from enum import Enum, auto

class Stone(Enum):
    NO_STONE = auto()
    PLAYER1 = auto()
    PLAYER2 = auto()

class Game:
    def __init__(self, board_size: int = 20):
        self.resetBoard(board_size)

    def resetBoard(self, board_size: int = 20):
        self.boardSize: int = board_size
        self.board: List[List[Stone]] = []
        for _ in range(self.boardSize):
            self.board.append([Stone.NO_STONE for _ in range(self.boardSize)])

    def placeStone(self, stone: Stone, row: int, column: int) -> bool:
        if self.board[row][column] != Stone.NO_STONE:
            return False
        self.board[row][column] = stone
        return True
