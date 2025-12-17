
from Game.game import Game
from Types.state import State


def handle_restart(game: Game, cmd: str) -> State:
    game.resetBoard()
    return State.RUN
