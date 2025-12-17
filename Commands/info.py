import logging
from typing import List
from Game.game import Game
from Types.state import State

def handle_info(game: Game, command: str) -> State:
    # parameters: List[str] = []
    #
    # line = input()
    # while line != "DONE":
    #     print(f'Input is {line}')
    #     parameters.append(line)
    #     line = input()
    # print(f'Input is {line}')
    return State.RUN
