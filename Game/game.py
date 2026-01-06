import random
from typing import List
from AI.persistent_mcts import PersistentMCTS
from Types.state import State
from Types.stone import Stone


class Game:
    def __init__(self, board_size: int = 20):
        self.resetBoard(board_size)
        self.isInit = False
        random.seed()

    def resetBoard(self, board_size: int = 20, keep_dim: bool = False):
        if not keep_dim:
            self.boardSize: int = board_size
        self.board: List[List[Stone]] = []
        for _ in range(self.boardSize):
            self.board.append([Stone.NO_STONE for _ in range(self.boardSize)])
        self.isInit = True

    def getIsInit(self) -> bool:
        return self.isInit

    def getIsVanilla(self) -> bool:
        for row in range(self.boardSize):
            for column in range(self.boardSize):
                if self.board[row][column] != Stone.NO_STONE:
                    return False
        return True

    def placeStone(self, stone: Stone, row: int, column: int) -> bool:
        if row >= self.boardSize or column >= self.boardSize:
            return False
        if self.board[row][column] != Stone.NO_STONE:
            return False
        self.board[row][column] = stone
        return True

    def computeMove(self) -> tuple[int, int]:
        if True:
            mcts: PersistentMCTS = PersistentMCTS()
            column, row = mcts.mcts_search(self.board, iterations=100, boardSize=self.boardSize)
            self.placeStone(Stone.BRAIN, row, column)
            return row, column

    def displayBoard(self) -> None:
        line: str = "-" * self.boardSize * 2
        print(line)
        for row in range(self.boardSize):
            print("|", end="")
            for column in range(self.boardSize):
                match self.board[row][column]:
                    case Stone.NO_STONE:
                        print(" ", end="|")
                    case Stone.BRAIN:
                        print("X", end="|")
                    case Stone.OPPONENT:
                        print("O", end="|")
            print("")
            print(line)

    def checkWin(self, stone: Stone, row: int, column: int) -> State:
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for delta_row, delta_col in directions:
            count = 1

            for direction in [1, -1]:
                r = row + delta_row * direction
                c = column + delta_col * direction

                while (
                    0 <= r < self.boardSize
                    and 0 <= c < self.boardSize
                    and self.board[r][c] == stone
                ):
                    count += 1
                    r += delta_row * direction
                    c += delta_col * direction

            if count >= 5:
                return State.WIN if stone == Stone.BRAIN else State.LOSE

        return State.RUN

    def getAvailableAction(self) -> List[tuple[int, int]]:
        if self.getIsVanilla():
            center = self.boardSize // 2
            return [(center, center)]

        available_actions_set = set()
        radius = 1

        for row in range(self.boardSize):
            for column in range(self.boardSize):
                if self.board[row][column] != Stone.NO_STONE:
                    for i in range(-radius, radius + 1):
                        for j in range(-radius, radius + 1):
                            ni = row + i
                            nj = column + j
                            if (
                                0 <= ni < self.boardSize
                                and 0 <= nj < self.boardSize
                                and self.board[ni][nj] == Stone.NO_STONE
                            ):
                                available_actions_set.add((nj, ni))

        return list(available_actions_set)
