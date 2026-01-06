from typing import List, Optional
from copy import deepcopy
from enum import Enum, auto
import random
import math

from Types.stone import Stone


class Player(Enum):
    BRAIN = auto()
    OPPONENT = auto()


class MCTSNode:
    def __init__(
        self,
        state: List[List[Stone]],
        parent=None,
        action=None,
        player=None,
        boardSize: int = 20,
    ):
        self.boardSize = boardSize
        self.state = state
        self.action = action
        self.player = player
        self.parent = parent
        self.children = []
        self.visits = 0
        self.wins = 0
        self.untried_actions = self.get_available_actions(state)

    def get_available_actions(self, state: List[List[Stone]]) -> List[tuple[int, int]]:
        is_board_empty = True
        for row_index in range(self.boardSize):
            for col_index in range(self.boardSize):
                if state[row_index][col_index] != Stone.NO_STONE:
                    is_board_empty = False
                    break
            if not is_board_empty:
                break

        if is_board_empty:
            center_position = self.boardSize // 2
            return [(center_position, center_position)]

        adjacent_actions_set = set()
        neighborhood_radius = 3

        for row_index in range(self.boardSize):
            for col_index in range(self.boardSize):
                if state[row_index][col_index] != Stone.NO_STONE:
                    for delta_row in range(-neighborhood_radius, neighborhood_radius + 1):
                        for delta_col in range(-neighborhood_radius, neighborhood_radius + 1):
                            neighbor_row = row_index + delta_row
                            neighbor_col = col_index + delta_col
                            
                            if (0 <= neighbor_row < self.boardSize and 
                                0 <= neighbor_col < self.boardSize):
                                if state[neighbor_row][neighbor_col] == Stone.NO_STONE:
                                    adjacent_actions_set.add((neighbor_col, neighbor_row))

        return list(adjacent_actions_set)

    def get_current_player(self, state: List[List[Stone]]) -> Player:
        player_stones = sum(row.count(Stone.BRAIN) for row in state)
        brain_stones = sum(row.count(Stone.OPPONENT) for row in state)
        return Player.BRAIN if player_stones == brain_stones else Player.OPPONENT

    def is_terminal(self) -> bool:
        return True if len(self.get_available_actions(self.state)) == 0 else False

    def expand(self):
        action = self.untried_actions.pop()
        new_state = [row[:] for row in self.state]

        player_to_move = self.get_current_player(self.state)
        new_state[action[1]][action[0]] = (
            Stone.BRAIN if player_to_move == Player.BRAIN else Stone.OPPONENT
        )

        child = MCTSNode(
            new_state,
            parent=self,
            action=action,
            player=player_to_move,
            boardSize=self.boardSize,
        )
        self.children.append(child)
        return child

    def upper_confidence_bound(self, child, coeff: float):
        exploit = child.wins / child.visits
        explore = coeff * math.sqrt(math.log(self.visits) / child.visits)
        return exploit + explore

    def get_best_child(self, coeff=1.4):
        for child in self.children:
            if child.visits == 0:
                return child

        return max(
            self.children, key=lambda child: self.upper_confidence_bound(child, coeff)
        )

    def check_win_state(self, state) -> Player | None:
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for row in range(self.boardSize):
            for column in range(self.boardSize):
                stone = state[row][column]

                if stone == Stone.NO_STONE:
                    continue

                for delta_row, delta_col in directions:
                    count = 1

                    for direction in [1, -1]:
                        r = row + delta_row * direction
                        c = column + delta_col * direction

                        while (
                            0 <= r < self.boardSize
                            and 0 <= c < self.boardSize
                            and state[r][c] == stone
                        ):
                            count += 1
                            r += delta_row * direction
                            c += delta_col * direction

                    if count >= 5:
                        return Player.BRAIN if stone == Stone.BRAIN else Player.OPPONENT

        return None

    def rollout(self):
        current_rollout_state = [row[:] for row in self.state]
        player = self.get_current_player(current_rollout_state)

        while True:
            winner = self.check_win_state(current_rollout_state)
            if winner is not None:
                return winner

            actions = self.get_available_actions(current_rollout_state)
            if not actions:
                return None

            move = random.choice(actions)
            current_rollout_state[move[1]][move[0]] = (
                Stone.BRAIN if player == Player.BRAIN else Stone.OPPONENT
            )
            player = Player.OPPONENT if player == Player.BRAIN else Player.BRAIN

    def backpropagate(self, winner):
        self.visits += 1

        if self.player is not None:
            if winner is None:
                self.wins += 0.5
            elif winner == self.player:
                self.wins += 1.0

        if self.parent:
            self.parent.backpropagate(winner)
