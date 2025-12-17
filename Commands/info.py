import logging
from typing import List
from Types.state import State

def handle_info(command: str) -> State:
    # parameters: List[str] = []
    #
    # line = input()
    # while line != "DONE":
    #     print(f'Input is {line}')
    #     parameters.append(line)
    #     line = input()
    # print(f'Input is {line}')
    return State.RUN
