import os

from typing import Callable

from Commands.commands import handle_about
from Protocol.InputProcessor import InputProcessor


COMMAND_MAPPINGS: dict[str, Callable[[str], None]] = {
    "ABOUT": handle_about,
    # "START": handle_start,
    # "END": handle_end,
    # "INFO": handle_info,
    # "BEGIN": handle_begin,
    # "TURN": handle_turn,
    # "BOARD": handle_board,
}


def execute_brain() -> int:
    running: bool = True
    while running:
        try:
            inputProcessor: InputProcessor = InputProcessor()
            input = inputProcessor.retrieveInputs()
        except (KeyboardInterrupt, EOFError):
            return os.EX_OK
    return os.EX_OK


def main() -> int:
    execute_brain()
    return 0

if __name__ == '__main__':
    exit(main())
