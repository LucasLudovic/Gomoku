from typing import List

from enum import Enum, auto

from Types.state import State


class Stone(Enum):
    NO_STONE = auto()
    BRAIN = auto()
    OPPONENT = auto()


class Game:
    def __init__(self, board_size: int = 20):
        self.resetBoard(board_size)
        self.isInit = False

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
        for row in range(self.boardSize):
            for column in range(self.boardSize):
                if self.placeStone(Stone.BRAIN, row, column):
                    return row, column
        raise Exception("ERROR no move available")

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

    def checkHorizontalWin(self, stone: Stone, row: int, column: int) -> bool:
        column_min = max(0, column - 5)
        column_max = min(self.boardSize, column + 6)
        in_a_row_stones: int = 0

        for i in range(column_min, column_max):
            if self.board[row][i] == stone:
                in_a_row_stones += 1
                if in_a_row_stones == 5:
                    return True
            else:
                in_a_row_stones = 0
        return False

    def checkVerticalWin(self, stone: Stone, row: int, column: int) -> bool:
        row_min = max(0, row - 5)
        row_max = min(self.boardSize, row + 6)
        in_a_row_stones: int = 0

        for i in range(row_min, row_max):
            if self.board[i][column] == stone:
                in_a_row_stones += 1
                if in_a_row_stones == 5:
                    return True
            else:
                in_a_row_stones = 0
        return False

    def checkDiagonalWin(self, stone: Stone, row: int, column: int) -> bool:
        for delta_row, delta_col in [(-1, -1), (-1, 1)]:
            stones_count = 1

            for direction in [1, -1]:
                step_row = row + delta_row * direction
                step_column = column + delta_col * direction

                while (
                    0 <= step_row < self.boardSize
                    and 0 <= step_column < self.boardSize
                    and self.board[step_row][step_column] == stone
                ):
                    stones_count += 1
                    step_row += delta_row * direction
                    step_column += delta_col * direction

            if stones_count >= 5:
                return True

        return False

    def checkWin(self, stone: Stone, row: int, column: int) -> State:
        result: bool = self.checkHorizontalWin(stone, row, column)
        if result:
            return State.WIN if stone == Stone.BRAIN else State.LOSE
        result: bool = self.checkVerticalWin(stone, row, column)
        if result:
            return State.WIN if stone == Stone.BRAIN else State.LOSE
        result: bool = self.checkDiagonalWin(stone, row, column)
        if result:
            return State.WIN if stone == Stone.BRAIN else State.LOSE
        return State.RUN

    def getAvailableAction(self) -> List[tuple[int, int]]:
        available_actions: List[tuple[int, int]] = [
            (j, i)
            for i in range(self.boardSize)
            for j in range(self.boardSize)
            if self.board[i][j] == Stone.NO_STONE
        ]
        return available_actions
