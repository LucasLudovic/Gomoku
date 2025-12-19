from Game.game import Game, Stone
from Types.state import State


def handle_turn(game: Game, cmd: str) -> State:
    if not game.getIsInit():
        print("ERROR board is not init yet")
        return State.RUN

    cmd_split = cmd.split()
    if len(cmd_split) != 2:
        print("ERROR wrong number of parameters")
    try:
        [column, row] = [int(value) for value in cmd_split[1].split(',')]
        result: bool = game.placeStone(Stone.OPPONENT, row, column)
        if result == False:
            print("ERROR Unable to place on board")
            return State.RUN
        column, row = game.computeMove()
        print(f'{column},{row}')
    except:
        print("ERROR unable to get command")
    finally:
        return State.RUN
