from Game.game import Game
from Types.state import State


def handle_end(game: Game, cmd: str) -> State:
    return State.END
