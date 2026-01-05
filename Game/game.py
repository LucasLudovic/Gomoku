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
            # Vérifier dans les deux sens de chaque direction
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

    def evaluate(self) -> int:
        score: int = 0
    
        for row in range(self.boardSize):
            for column in range(self.boardSize):
                if self.checkWin(Stone.BRAIN, row, column) == State.WIN:
                    return 1000
                if self.checkWin(Stone.OPPONENT, row, column) == State.WIN:
                    return -1000
        return score

    def is_terminal(self) -> bool:
        score = self.evaluate()
        if score == 1000 or score == -1000:
            return True
        if len(self.getAvailableAction()) == 0:
            return True
        return False


    def alpha_beta_minmax(self, depth: int, alpha, beta, maximazingPlayer: bool) -> float:
        if self.is_terminal() or depth == 0:
            return self.evaluate()

        if maximazingPlayer:
            maxEval: float = float("-inf")
            for (column, row) in self.getAvailableAction():
                self.placeStone(Stone.BRAIN, row, column)
                eval = self.alpha_beta_minmax(depth - 1, alpha, beta, False)
                self.board[row][column] = Stone.NO_STONE
                maxEval = max(maxEval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return maxEval

        else:
            minEval: float = float("+inf")
            for (column, row) in self.getAvailableAction():
                self.placeStone(Stone.OPPONENT, row, column)
                eval = self.alpha_beta_minmax(depth - 1, alpha, beta,True)
                self.board[row][column] = Stone.NO_STONE
                minEval = min(minEval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return minEval

    def computeMove(self) -> tuple[int, int]:
        bestScore: float = float("-inf")
        bestMove: tuple[int, int] | None = None
        alpha = float("-inf")
        beta = float("+inf")
    
        for (column, row) in self.getAvailableAction():
            self.placeStone(Stone.BRAIN, row, column)
            score = self.alpha_beta_minmax(2, alpha, beta, False)
            self.board[row][column] = Stone.NO_STONE
        
            if score > bestScore:
                bestScore = score
                bestMove = (row, column)

            alpha = max(alpha, score)
    
        if bestMove is None:
            raise Exception("ERROR no move available")
    
        self.placeStone(Stone.BRAIN, bestMove[0], bestMove[1])
        return bestMove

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
                r, c = row + delta_row * direction, column + delta_col * direction
                
                while (0 <= r < self.boardSize and 
                       0 <= c < self.boardSize and 
                       self.board[r][c] == stone):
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
        
        for i in range(self.boardSize):
            for j in range(self.boardSize):
                if self.board[i][j] != Stone.NO_STONE:
                    for di in range(-radius, radius + 1):
                        for dj in range(-radius, radius + 1):
                            ni, nj = i + di, j + dj
                            if (0 <= ni < self.boardSize and 
                                0 <= nj < self.boardSize and 
                                self.board[ni][nj] == Stone.NO_STONE):
                                available_actions_set.add((nj, ni))
        
        return list(available_actions_set)
