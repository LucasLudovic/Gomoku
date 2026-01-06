from typing import List, Optional
from Game.game import Stone
from copy import deepcopy
from enum import Enum, auto
import random
import math


class Player(Enum):
    BRAIN = auto()
    OPPONENT = auto()


class MCTSNode:
    def __init__(self, state: List[List[Stone]], parent=None, action=None, player=None, boardSize: int = 20):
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
        available_actions: List[tuple[int, int]] = [
            (j, i)
            for i in range(len(state))
            for j in range(len(state[0]))
            if self.state[i][j] == Stone.NO_STONE
        ]
        return available_actions

    def get_current_player(self, state: List[List[Stone]]) -> Player:
        player_stones = sum(row.count(Stone.BRAIN) for row in state)
        brain_stones = sum(row.count(Stone.OPPONENT) for row in state)
        return Player.BRAIN if player_stones == brain_stones else Player.BRAIN

    def is_terminal(self) -> bool:
        return True if len(self.get_available_actions(self.state)) == 0 else False

    def expand(self):
        action = self.untried_actions.pop()
        new_state: List[List[Stone]] = deepcopy(self.state)
        player_to_move: Player = self.get_current_player(self.state)
        new_state[action[0]][action[1]] = (
            Stone.BRAIN if player_to_move == Player.BRAIN else Stone.OPPONENT
        )

        child: MCTSNode = MCTSNode(new_state, parent=self, action=action, player=player_to_move)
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

        return max(self.children, key=lambda self: self.upper_confidence_bound(coeff))

    def check_win_state(self, state):
        state = self.state
        for i in range(self.boardSize):
            if state[i][0] == state[i][1] == state[i][2] != 0:
                return state[i][0]
            if state[0][i] == state[1][i] == state[2][i] != 0:
                return state[0][i]
        if state[0][0] == state[1][1] == state[2][2] != 0:
            return state[0][0]
        if state[0][2] == state[1][1] == state[2][0] != 0:
            return state[0][2]
        return None

    def rollout(self):
        state = deepcopy(self.state)
        player = self.get_current_player(state)

        while True:
            winner = self.check_win_state(state)
            if winner is not None:
                return winner
            actions = self.get_available_actions(state)
            if not actions:
                return None
            move = random.choice(actions)
            state[move[0]][move[1]] = Stone.BRAIN if player == Player.BRAIN else Stone.OPPONENT
            player = 1 if player == 2 else 2

    def backpropagate(self, winner):
        self.visits += 1

        if self.player is not None:
            if winner is None:
                self.wins += 0.5
            elif winner == self.player:
                self.wins += 1.0

        if self.parent:
            self.parent.backpropagate(winner)


    def mcts_search(self, root_state: List[List[Stone]], iterations=500):
        root = MCTSNode(root_state, player=None)

        for _ in range(iterations):
            node = root

            while not node.is_terminal() and node.is_terminal():
                node = node.get_best_child()

            if not node.is_terminal() and not node.is_terminal():
                node = node.expand()

            winner = node.rollout()
            node.backpropagate(winner)

        best = max(root.children, key=lambda coeff: coeff.visits)
        return best.action
