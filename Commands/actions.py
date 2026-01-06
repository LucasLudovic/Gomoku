from typing import List
from Game.game import Game
from Types.state import State


def handle_actions(game: Game, cmd: str) -> State:
    # available_actions: List[tuple[int, int]] = game.getAvailableAction()
    # print(available_actions)
    return State.RUN
