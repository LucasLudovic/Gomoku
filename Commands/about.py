from Game.game import Game
from Types.state import State
from config import CONFIG


def handle_about(game: Game, cmd: str) -> State:
    msg: str = f'name="{CONFIG["Author"]}", version="{CONFIG["Version"]}", author="{CONFIG["Author"]}", country="{CONFIG["Country"]}"'

    print(msg)
    return State.RUN
