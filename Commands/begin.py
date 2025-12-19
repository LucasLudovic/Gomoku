from Game.game import Game
from Types.state import State


def handle_begin(game: Game, cmd: str) -> State:
    if not game.getIsInit():
        print("ERROR board is not init yet")
        return State.RUN
    
    if not game.getIsVanilla():
        print("ERROR game already started")
        return State.RUN
    row, column = game.computeMove()
    print(f'{column},{row}')
    return State.RUN
