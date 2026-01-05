from Game.game import Game, Stone
from Types.state import State


def handle_board(game: Game, cmd: str):
    line = input().strip()
    while line != "DONE":
        try:
            column, row, player = [int(value) for value in line.split(',')]
            if player == 1:
                stone_to_place = Stone.BRAIN
            elif player == 2:
                stone_to_place  = Stone.OPPONENT
            else:
                stone_to_place = Stone.NO_STONE
            result: bool = game.placeStone(stone_to_place, row, column)
            if not result:
                print("ERROR stone placed at a wrong place")
        except:
            print("ERROR wrong value")
        finally:
            line = input().strip()
    row, column = game.computeMove()
    print(f'{column},{row}')
    return State.RUN
