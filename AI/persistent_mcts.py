import os
import random
from typing import List, Optional

from AI.monte_carlo import MCTSNode
import pickle

from Types.stone import Stone


class PersistentMCTS:
    def __init__(self, save_file: str = "mcts_tree.pkl"):
        self.save_file = save_file
        self.root_node: Optional[MCTSNode] = None

    def load_tree(self) -> bool:
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "rb") as file:
                    self.root_node = pickle.load(file)
                return True
            except:
                return False
        return False

    def save_tree(self):
        try:
            with open(self.save_file, "wb") as f:
                pickle.dump(self.root_node, f)
        except:
            pass

    def prune_tree(self, node: MCTSNode, min_visits: int = 5, protected_node = None):
        if not node.children:
            return

        if node == protected_node:
            for child_node in node.children:
                self.prune_tree(child_node, min_visits, protected_node)
            return

        node.children = [
            child_node for child_node in node.children 
            if child_node.visits >= min_visits
        ]

        for child_node in node.children:
            self.prune_tree(child_node, min_visits, protected_node)

    def find_node_by_state(
        self, node: MCTSNode, target_state: List[List[Stone]]
    ) -> Optional[MCTSNode]:
        if self.states_equal(node.state, target_state):
            return node

        for child in node.children:
            result = self.find_node_by_state(child, target_state)
            if result:
                return result

        return None

    def states_equal(self, state1: List[List[Stone]], state2: List[List[Stone]]) -> bool:
        return state1 == state2

    def mcts_search(
        self,
        current_state: List[List[Stone]],
        iterations: int = 100,
        boardSize: int = 20,
        temp: float = 1,
    ) -> tuple[int, int]:
        tree_loaded = self.load_tree()

        if tree_loaded and self.root_node:
            actual_node = self.find_node_by_state(self.root_node, current_state)
            if actual_node:
                self.current_root = actual_node 
            else:
                self.current_root = MCTSNode(current_state, player=None, boardSize=boardSize)
        else:
            self.root_node = MCTSNode(current_state, player=None, boardSize=boardSize)
            self.current_root = self.root_node

        for _ in range(iterations):
            node = self.current_root

            while (
                not node.is_terminal()
                and len(node.untried_actions) == 0
                and len(node.children) > 0
            ):
                node = node.get_best_child()

            if not node.is_terminal() and len(node.untried_actions) > 0:
                node = node.expand()

            winner = node.rollout()
            node.backpropagate(winner)

        self.prune_tree(self.root_node, min_visits=2, protected_node=self.current_root)

        self.save_tree()

        if self.root_node.children:
            children_nodes = self.root_node.children

            if temp == 0:
                best_node = max(children_nodes, key=lambda c: c.visits)
                return best_node.action

            visits_weights = [pow(c.visits, 1 / temp) for c in children_nodes]
            chosen_node = random.choices(children_nodes, weights=visits_weights, k=1)[0]
            return chosen_node.action
        else:
            actions = self.root_node.get_available_actions(current_state)
            return random.choice(actions) if actions else (0, 0)
