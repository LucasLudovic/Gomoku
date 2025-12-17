from Game.game import Game
from Types.state import State


def handle_start(game: Game, msg: str) -> State:
    msg_split = msg.split()
    if len(msg_split) != 2 or msg_split[1] != "20":
        print("ERROR wrong size")
        return State.RUN

    try:
        value: int = int(msg_split[1])
        game.resetBoard(value)
    except TypeError:
        print("ERROR size is not valid")
    else:
        print("OK")
    return State.RUN
