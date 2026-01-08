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
        neighborhood_radius = 2

        for row_index in range(self.boardSize):
            for col_index in range(self.boardSize):
                if state[row_index][col_index] != Stone.NO_STONE:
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
                                if state[neighbor_row][neighbor_col] == Stone.NO_STONE:
                                    adjacent_actions_set.add(
                                        (neighbor_row, neighbor_col)
                                    )

        return list(adjacent_actions_set)

    def get_current_player(self, state: List[List[Stone]]) -> Player:
        player_stones = sum(row.count(Stone.OPPONENT) for row in state)
        brain_stones = sum(row.count(Stone.BRAIN) for row in state)
        return Player.BRAIN if player_stones == brain_stones else Player.OPPONENT

    def is_terminal(self) -> bool:
        return True if len(self.get_available_actions(self.state)) == 0 else False

    def count_continuous(self, state, row, col, delta_row, delta_col, stone_type):
        count = 0
        current_row = row + delta_row
        current_col = col + delta_col

        while (
            0 <= current_row < self.boardSize
            and 0 <= current_col < self.boardSize
            and state[current_row][current_col] == stone_type
        ):
            count += 1
            current_row += delta_row
            current_col += delta_col
        return count

    def get_move_priority(self, state, row, col, current_player_stone):
        opponent_stone = (
            Stone.OPPONENT if current_player_stone == Stone.BRAIN else Stone.BRAIN
        )
        score = 0
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for delta_row, delta_col in directions:
            my_stones = self.count_continuous(
                state, row, col, delta_row, delta_col, current_player_stone
            ) + self.count_continuous(
                state, row, col, -delta_row, -delta_col, current_player_stone
            )

            opp_stones = self.count_continuous(
                state, row, col, delta_row, delta_col, opponent_stone
            ) + self.count_continuous(
                state, row, col, -delta_row, -delta_col, opponent_stone
            )

            if my_stones >= 4:
                return 100000
            if opp_stones >= 4:
                return 50000

            if my_stones == 3:
                score += 10000
            if opp_stones == 3:
                score += 5000

            if my_stones == 2:
                score += 500
            if opp_stones == 2:
                score += 250

            if my_stones == 1:
                score += 50
            if opp_stones == 1:
                score += 25

        return score

    def expand(self):
        new_state = [row[:] for row in self.state]

        player_to_move = self.get_current_player(self.state)
        stone_to_place = (
            Stone.BRAIN if player_to_move == Player.BRAIN else Stone.OPPONENT
        )

        self.untried_actions.sort(
            key=lambda action: self.get_move_priority(
                self.state, action[0], action[1], stone_to_place
            )
        )

        action = self.untried_actions.pop()
        new_state[action[0]][action[1]] = stone_to_place

        child = MCTSNode(
            new_state,
            parent=self,
            action=action,
            player=player_to_move,
            boardSize=self.boardSize,
        )
        child.visits = 1
        child.wins = 0
        self.children.append(child)
        return child

    def upper_confidence_bound(self, child, coeff: float):
        if child.visits == 0:
            return 1000.0

        if self.visits <= 0:
            return child.wins / max(child.visits, 1)

        if self.visits < child.visits:
            return child.wins / child.visits

        exploit = child.wins / child.visits
        
        try:
            log_visits = min(math.log(self.visits), 100)
            explore = coeff * math.sqrt(log_visits / child.visits)
        except (ValueError, OverflowError):
            explore = coeff * 10
        
        return exploit + explore

    def get_best_child(self, coeff=1.4):
        if not self.children:
            return None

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

    def check_win_at(self, state, row, column) -> Player | None:
        stone: Stone = state[row][column]
        if stone == Stone.NO_STONE:
            return None

        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for delta_row, delta_col in directions:
            count = 1
            for direction in [1, -1]:
                r, c = row + delta_row * direction, column + delta_col * direction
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
        last_row: Optional[int] = None
        last_col: Optional[int] = None
        max_rollout_depth = 50

        for _ in range(max_rollout_depth):
            if last_row is not None:
                winner = self.check_win_at(current_rollout_state, last_row, last_col)
                if winner is not None:
                    return winner

            actions = self.get_available_actions(current_rollout_state)
            if not actions:
                return None

            current_stone = Stone.BRAIN if player == Player.BRAIN else Stone.OPPONENT

            if random.random() < 0.1:
                if len(actions) > 10:
                    sample_actions = random.sample(actions, 10)
                else:
                    sample_actions = actions

                best_action = max(
                    sample_actions,
                    key=lambda action: self.get_move_priority(
                        current_rollout_state, action[0], action[1], current_stone
                    ),
                )
                move_row, move_col = best_action
            else:
                move_row, move_col = random.choice(actions)

            current_rollout_state[move_row][move_col] = current_stone
            last_row, last_col = move_row, move_col
            player = Player.OPPONENT if player == Player.BRAIN else Player.BRAIN

        return None

    def backpropagate(self, winner):
        self.visits += 1

        if self.player is not None:
            if winner is None:
                self.wins += 0.5
            elif winner == self.player:
                self.wins += 1.0

        if self.parent:
            self.parent.backpropagate(winner)
