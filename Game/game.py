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
        line: str = '-' * self.boardSize * 2
        print(line)
        for row in range(self.boardSize):
            print('|', end="")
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

    def check_horizontal_win(self, boardSlice: List[List[Stone]], stone: Stone) -> State:
        nb_rows = len(boardSlice)
        nb_cols = len(boardSlice[0])

        for row in range(nb_rows):
            for column_start in range(nb_cols - 4):
                if boardSlice[row][column_start] == stone == boardSlice[row][column_start + 1] == boardSlice[row][column_start + 2] == boardSlice[row][column_start + 3] == boardSlice[row][column_start + 4]:
                    if stone == Stone.OPPONENT:
                        return State.LOSE
                    elif stone == Stone.BRAIN:
                        return State.WIN
        return State.RUN

    def checkWin(self, stone: Stone, row: int, column: int) -> State:
        row_min = max(0, row - 5)
        row_max = min(self.boardSize, row + 6) 
        column_min = max(0, column - 5)
        column_max = min(self.boardSize, column + 6) 

        boardSlice: List[List[Stone]] = [self.board[r][column_min: column_max] for r in range(row_min, row_max)]

        self.check_horizontal_win(boardSlice, stone)
        # self.check_vertical_win()
        # self.check_diagonal_win()
        return State.RUN
