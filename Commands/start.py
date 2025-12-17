from Game.game import Game
from Types.state import State


def handle_start(game: Game, cmd: str) -> State:
    cmd_split = cmd.split()
    if len(cmd_split) != 2 or cmd_split[1] != "20":
        print("ERROR wrong size")
        return State.RUN

    try:
        value: int = int(cmd_split[1])
        game.resetBoard(value)
    except TypeError:
        print("ERROR size is not valid")
    else:
        print("OK")
    return State.RUN
