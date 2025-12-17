from Game.game import Game, Stone
from Types.state import State


def handle_board(game: Game, cmd: str):
    line = input()
    while line != "DONE":
        try:
            row, column, player = [int(value) for value in line.split(',')]
            stone_to_place = Stone.BRAIN if player == 1 else Stone.OPPONENT
            game.placeStone(stone_to_place, row, column)
            line = input()
            print(line)
        except:
            print("ERROR wrong value")
            pass
    row, column = game.computeMove()
    print(f'{row},{column}')
    return State.RUN
