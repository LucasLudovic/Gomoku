import os
import random
import pickle
from typing import List, Optional, Dict
from AI.monte_carlo import MCTSNode
from Types.stone import Stone

class PersistentMCTS:
    def __init__(self, save_file: str = "mcts_stats.pkl"):
        self.save_file = save_file
        # Sauvegarder seulement : {state_hash: (visits, wins)}
        self.stats_lookup: Dict[tuple, tuple[int, float]] = {}

    def load_data(self):
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "rb") as f:
                    self.stats_lookup = pickle.load(f)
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

    def mcts_search(self, current_state, iterations=400, boardSize=20, temp=1):
        self.load_data()
        
        root_node = MCTSNode(current_state, boardSize=boardSize)
        state_hash = self.get_state_hash(current_state)
        
        if state_hash in self.stats_lookup:
            visits, wins = self.stats_lookup[state_hash]
            root_node.visits = visits
            root_node.wins = wins

        for _ in range(iterations):
            selected_node = root_node

            while (not selected_node.is_terminal() 
                   and len(selected_node.untried_actions) == 0 
                   and len(selected_node.children) > 0):
                selected_node = selected_node.get_best_child()

            if (not selected_node.is_terminal() 
                and len(selected_node.untried_actions) > 0):
                selected_node = selected_node.expand()
                
                child_hash = self.get_state_hash(selected_node.state)
                if child_hash in self.stats_lookup:
                    visits, wins = self.stats_lookup[child_hash]
                    selected_node.visits = visits
                    selected_node.wins = wins

            simulation_winner = selected_node.rollout()

            selected_node.backpropagate(simulation_winner)

        self._save_tree_stats(root_node)
        self.save_data()

        if root_node.children:
            if temp == 0:
                best_child = max(root_node.children, key=lambda n: n.visits)
                return best_child.action
            
            weights = [pow(n.visits, 1/temp) for n in root_node.children]
            chosen_child = random.choices(root_node.children, weights=weights, k=1)[0]
            return chosen_child.action

        return random.choice(root_node.get_available_actions(current_state))

    def _save_tree_stats(self, node: MCTSNode):
        """Parcourir l'arbre et sauvegarder les stats de tous les nœuds"""
        state_hash = self.get_state_hash(node.state)
        
        if state_hash in self.stats_lookup:
            old_visits, old_wins = self.stats_lookup[state_hash]
            self.stats_lookup[state_hash] = (
                max(old_visits, node.visits),
                max(old_wins, node.wins)
            )
        else:
            self.stats_lookup[state_hash] = (node.visits, node.wins)
        
        for child in node.children:
            self._save_tree_stats(child)
