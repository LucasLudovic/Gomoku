from typing import List
from Game.game import Stone, Game

class MCTSNode:
    def __init__(self, state: List[List[Stone]], parent=None, action=None):
        self.state = state
        self.action = action
        self.parent = parent
        self.children = []
        self.visits = 0
        self.wins = 0
        self.untried_actions = self.getAvailableAction(state)

    def getAvailableAction(self, state: List[List[Stone]]) -> List[tuple[int, int]]:
        available_actions: List[tuple[int, int]] = [
            (j, i)
            for i in range(len(state))
            for j in range(len(state[0]))
            if self.state[i][j] == Stone.NO_STONE
        ]
        return available_actions

