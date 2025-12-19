from Game.game import Game
from Types.state import State


def handle_disp(game: Game, cmd: str) -> State:
    game.displayBoard()
    return State.RUN
