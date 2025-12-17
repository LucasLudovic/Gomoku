from Game.game import Game, Stone
from Types.state import State


def handle_board(game: Game, cmd: str):
    line = input()
    while line != "DONE":
        try:
            row, column, player = [int(value) for value in line.split(',')]
            stone_to_place = Stone.BRAIN if player == 1 else Stone.OPPONENT
            result: bool = game.placeStone(stone_to_place, row, column)
            if result == False:
                print("ERROR stone placed at a wrong place")
        except:
            print("ERROR wrong value")
        finally:
            line = input()
    row, column = game.computeMove()
    print(f'{row},{column}')
    return State.RUN
