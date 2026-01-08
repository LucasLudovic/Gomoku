import time
from typing import List, Tuple
from enum import Enum, auto
from Types.state import State
from Utils.timer import timer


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

    def evaluate(self) -> int:
        for row in range(self.boardSize):
            for column in range(self.boardSize):
                if self.board[row][column] == Stone.BRAIN:
                    if self.checkWin(Stone.BRAIN, row, column) == State.WIN:
                        return 1000
                elif self.board[row][column] == Stone.OPPONENT:
                    if self.checkWin(Stone.OPPONENT, row, column) == State.LOSE:
                        return -1000

        score = 0
        score += self.evaluateThreats(Stone.BRAIN) * 15
        score -= self.evaluateThreats(Stone.OPPONENT) * 10

        return score

    def evaluateThreats(self, stone: Stone) -> int:
        threats = 0
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for row in range(self.boardSize):
            for column in range(self.boardSize):
                if self.board[row][column] == stone:
                    for delta_row, delta_col in directions:
                        count = 1
                        row_value = row + delta_row
                        column_value = column + delta_col
                        while (
                            0 <= row_value < self.boardSize
                            and 0 <= column_value < self.boardSize
                            and self.board[row_value][column_value] == stone
                        ):
                            count += 1
                            row_value += delta_row
                            column_value += delta_col

                        if count == 4:
                            threats += 50
                        elif count == 3:
                            threats += 10
                        elif count == 2:
                            threats += 2

        return threats

    def is_terminal(self) -> bool:
        score = self.evaluate()
        if score == 1000 or score == -1000:
            return True
        if len(self.getAvailableAction()) == 0:
            return True
        return False

    def alpha_beta_minmax(
        self, depth: int, alpha, beta, start, maximazingPlayer: bool
    ) -> float:
        if self.is_terminal() or depth == 0:
            return self.evaluate()
        elapsed = time.perf_counter() - start
        if elapsed > 4.2:
            return self.evaluate()

        if maximazingPlayer:
            maxEval: float = -999999
            for row, column in self.getAvailableAction():
                self.placeStone(Stone.BRAIN, row, column)
                eval = self.alpha_beta_minmax(depth - 1, alpha, beta, start, False)
                elapsed = time.perf_counter() - start
                self.board[row][column] = Stone.NO_STONE
                maxEval = max(maxEval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
                if elapsed > 4.0:
                    break
            return maxEval

        else:
            minEval: float = 999999
            for row, column in self.getAvailableAction():
                self.placeStone(Stone.OPPONENT, row, column)
                eval = self.alpha_beta_minmax(depth - 1, alpha, beta, start, True)
                self.board[row][column] = Stone.NO_STONE
                minEval = min(minEval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
                if elapsed > 4.0:
                    break
            return minEval

    def checkThreat(
        self, stone: Stone, row: int, column: int, threat_length: int
    ) -> bool:
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for delta_row, delta_col in directions:
            count = 1

            for direction in [1, -1]:
                current_row = row + delta_row * direction
                current_column = column + delta_col * direction

                while (
                    0 <= current_row < self.boardSize
                    and 0 <= current_column < self.boardSize
                    and self.board[current_row][current_column] == stone
                ):
                    count += 1
                    current_row += delta_row * direction
                    current_column += delta_col * direction

            if count >= threat_length:
                return True

        return False
    
    def checkOpenFour(self, stone: Stone, row: int, column: int) -> bool:
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        for delta_row, delta_col in directions:
            count = 1
            
            for direction in [1, -1]:
                current_row = row + delta_row * direction
                current_col = column + delta_col * direction
                
                while (0 <= current_row < self.boardSize and 0 <= current_col < self.boardSize 
                       and self.board[current_row][current_col] == stone):
                    count += 1
                    current_row += delta_row * direction
                    current_col += delta_col * direction
            
            if count >= 4:
                return True
        
        return False

    # @timer
    def computeMove(self) -> tuple[int, int]:
        available_actions = self.getAvailableAction()
        for row, column in available_actions:
            self.placeStone(Stone.BRAIN, row, column)
            if self.checkWin(Stone.BRAIN, row, column) == State.WIN:
                return (row, column)
            self.board[row][column] = Stone.NO_STONE

        for row, column in available_actions:
            self.placeStone(Stone.OPPONENT, row, column)
            if self.checkWin(Stone.OPPONENT, row, column) == State.LOSE:
                self.board[row][column] = Stone.NO_STONE
                self.placeStone(Stone.BRAIN, row, column)
                return (row, column)
            self.board[row][column] = Stone.NO_STONE

        for row, column in available_actions:
            self.placeStone(Stone.OPPONENT, row, column)
            if self.checkOpenFour(Stone.OPPONENT, row, column):
                self.board[row][column] = Stone.NO_STONE
                self.placeStone(Stone.BRAIN, row, column)
                return (row, column)
            self.board[row][column] = Stone.NO_STONE

        for row, column in available_actions:
            self.placeStone(Stone.OPPONENT, row, column)
            if self.checkThreat(Stone.OPPONENT, row, column, 4):
                self.board[row][column] = Stone.NO_STONE
                self.placeStone(Stone.BRAIN, row, column)
                return (row, column)
            self.board[row][column] = Stone.NO_STONE

        sorted_actions = self.sortMovesByPriority(available_actions)

        bestScore: float = -999999
        bestMove: tuple[int, int] | None = None
        alpha = -999999
        beta = 999999

        start = time.perf_counter()
        for row, column in sorted_actions:
            self.placeStone(Stone.BRAIN, row, column)
            score = self.alpha_beta_minmax(4, alpha, beta, start, False)
            elapsed = time.perf_counter() - start
            # print(f"alpha_beta: {elapsed:.4f}s")
            self.board[row][column] = Stone.NO_STONE

            if score > bestScore:
                bestScore = score
                bestMove = (row, column)

            alpha = max(alpha, score)
            if elapsed >= 3.:
                break

        if bestMove is None:
            for row, column in available_actions:
                if self.board[row][column] == Stone.NO_STONE:
                    self.placeStone(Stone.BRAIN, row, column)
                    return (row, column)
            raise Exception("ERROR no move available")

        self.placeStone(Stone.BRAIN, bestMove[0], bestMove[1])
        return bestMove

    def displayBoard(self) -> None:
        line: str = "-" * self.boardSize * 2
        print(line)
        for row in range(self.boardSize):
            print("|", end="")
            for column in range(self.boardSize):
                match self.board[column][row]:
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

    def sortMovesByPriority(self, moves: List[tuple[int, int]]) -> List[tuple[int, int]]:
        def score_move(move):
            row, column = move
            score = 0
            
            self.placeStone(Stone.BRAIN, row, column)
            if self.checkThreat(Stone.BRAIN, row, column, 4):
                score += 1000
            elif self.checkThreat(Stone.BRAIN, row, column, 3):
                score += 100
            self.board[row][column] = Stone.NO_STONE
            
            self.placeStone(Stone.OPPONENT, row, column)
            if self.checkThreat(Stone.OPPONENT, row, column, 4):
                score += 500
            elif self.checkThreat(Stone.OPPONENT, row, column, 3):
                score += 50
            self.board[row][column] = Stone.NO_STONE
            
            center = self.boardSize // 2
            distance_from_center = abs(row - center) + abs(column - center)
            score -= distance_from_center * 0.1
            
            return score
    
        return sorted(moves, key=score_move, reverse=True)

    def getAvailableAction(self) -> List[tuple[int, int]]:
        is_board_empty = self.getIsVanilla()

        if is_board_empty:
            center_position = self.boardSize // 2
            return [(center_position, center_position)]

        adjacent_actions_set = set()
        neighborhood_radius = 2

        for row_index in range(self.boardSize):
            for col_index in range(self.boardSize):
                if self.board[row_index][col_index] != Stone.NO_STONE:
                    for delta_row in range(
                        -neighborhood_radius, neighborhood_radius + 1
                    ):
                        for delta_col in range(
                            -neighborhood_radius, neighborhood_radius + 1
                        ):
                            neighbor_row = row_index + delta_row
                            neighbor_col = col_index + delta_col

                            if (
                                0 <= neighbor_row < self.boardSize
                                and 0 <= neighbor_col < self.boardSize
                            ):
                                if (
                                    self.board[neighbor_row][neighbor_col]
                                    == Stone.NO_STONE
                                ):
                                    adjacent_actions_set.add(
                                        (neighbor_row, neighbor_col)
                                    )

        return list(adjacent_actions_set)
