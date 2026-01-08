import os
import random
import pickle
from typing import List, Optional, Dict, Set
from AI.monte_carlo import MCTSNode
from Types.stone import Stone


class PersistentMCTS:
    def __init__(self, save_file: str = "mcts_stats.pkl", stats_radius: int = 3):
        self.save_file = save_file
        self.stats_lookup: Dict[tuple, tuple[int, float]] = {}
        self.stats_radius = stats_radius

    def load_data(self):
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "rb") as f:
                    data = pickle.load(f)
                    if len(data) > 100_000:
                        sorted_data = sorted(
                            data.items(), key=lambda x: x[1][0], reverse=True
                        )
                        self.stats_lookup = dict(sorted_data[:50_000])
                    else:
                        self.stats_lookup = data
            except Exception as e:
                print(f"Error: {e}")
                self.stats_lookup = {}

    def save_data(self):
        try:
            with open(self.save_file, "wb") as f:
                pickle.dump(self.stats_lookup, f)
        except Exception as e:
            print(f"Error: {e}")

    def get_state_hash(self, board_state: List[List[Stone]]) -> tuple:
        return tuple(tuple(board_row) for board_row in board_state)

    def get_relevant_positions(
        self, board_state: List[List[Stone]], boardSize: int
    ) -> Set[tuple[int, int]]:
        relevant_positions = set()

        for row in range(boardSize):
            for col in range(boardSize):
                if board_state[row][col] != Stone.NO_STONE:
                    for dr in range(-self.stats_radius, self.stats_radius + 1):
                        for dc in range(-self.stats_radius, self.stats_radius + 1):
                            new_row = row + dr
                            new_col = col + dc
                            if 0 <= new_row < boardSize and 0 <= new_col < boardSize:
                                relevant_positions.add((new_row, new_col))

        return relevant_positions

    def is_state_relevant(self, board_state: List[List[Stone]], boardSize: int) -> bool:
        stone_count = sum(
            row.count(Stone.BRAIN) + row.count(Stone.OPPONENT) for row in board_state
        )
        if stone_count <= 2:
            return True

        relevant_positions = self.get_relevant_positions(board_state, boardSize)

        for row in range(boardSize):
            for col in range(boardSize):
                if board_state[row][col] != Stone.NO_STONE:
                    if (row, col) in relevant_positions:
                        return True

        return False

    def mcts_search(self, current_state, iterations=400, boardSize=20, temp=1):
        self.load_data()

        root_node = MCTSNode(current_state, boardSize=boardSize)
        state_hash = self.get_state_hash(current_state)

        if state_hash in self.stats_lookup:
            visits, wins = self.stats_lookup[state_hash]
            root_node.visits = visits
            root_node.wins = wins

        for _ in range(iterations):
            selected_node: MCTSNode = root_node

            while (
                not selected_node.is_terminal()
                and len(selected_node.untried_actions) == 0
                and len(selected_node.children) > 0
            ):
                selected_node = selected_node.get_best_child()

            if (
                not selected_node.is_terminal()
                and len(selected_node.untried_actions) > 0
            ):
                selected_node = selected_node.expand()

                child_hash = self.get_state_hash(selected_node.state)
                if child_hash in self.stats_lookup:
                    visits, wins = self.stats_lookup[child_hash]
                    selected_node.visits = visits
                    selected_node.wins = wins

            simulation_winner = selected_node.rollout()

            selected_node.backpropagate(simulation_winner)

        self._save_tree_stats_filtered(root_node, boardSize)
        self.save_data()

        if root_node.children:
            if temp == 0:
                best_child = max(root_node.children, key=lambda n: n.visits)
                return best_child.action

            weights = [pow(n.visits, 1 / temp) for n in root_node.children]
            chosen_child = random.choices(root_node.children, weights=weights, k=1)[0]
            return chosen_child.action

        return random.choice(root_node.get_available_actions(current_state))

    def _save_tree_stats_filtered(self, node: MCTSNode, boardSize: int):
        if not self.is_state_relevant(node.state, boardSize):
            return

        state_hash = self.get_state_hash(node.state)

        MAX_VISITS = 50000
        MAX_WINS = 50000

        if state_hash in self.stats_lookup:
            old_visits, old_wins = self.stats_lookup[state_hash]
            self.stats_lookup[state_hash] = (
                min(max(old_visits, node.visits), MAX_VISITS),
                min(max(old_wins, node.wins), MAX_WINS),
            )
        else:
            self.stats_lookup[state_hash] = (
                min(node.visits, MAX_VISITS),
                min(node.wins, MAX_WINS),
            )

        for child in node.children:
            self._save_tree_stats_filtered(child, boardSize)

    def _save_tree_stats(self, node: MCTSNode):
        """Ancienne méthode - gardée pour compatibilité"""
        state_hash = self.get_state_hash(node.state)

        MAX_VISITS = 50000
        MAX_WINS = 50000

        if state_hash in self.stats_lookup:
            old_visits, old_wins = self.stats_lookup[state_hash]
            self.stats_lookup[state_hash] = (
                min(max(old_visits, node.visits), MAX_VISITS),
                min(max(old_wins, node.wins), MAX_WINS),
            )
        else:
            self.stats_lookup[state_hash] = (
                min(node.visits, MAX_VISITS),
                min(node.wins, MAX_WINS),
            )

        for child in node.children:
            self._save_tree_stats(child)
