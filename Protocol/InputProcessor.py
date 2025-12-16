from typing import Callable, List

from Commands.commands import handle_about
from Types.state import State


COMMAND_MAPPINGS: dict[str, Callable[[], State]] = {
    "ABOUT": handle_about,
    # "START": handle_start,
    # "END": handle_end,
    # "INFO": handle_info,
    # "BEGIN": handle_begin,
    # "TURN": handle_turn,
    # "BOARD": handle_board,
}


class InputProcessor:

    @staticmethod
    def retrieveInput() -> str:
        inputToProcess: str = input()
        return inputToProcess

    @staticmethod
    def handleInput(input: str) -> State:
        result: State = State.RUN
        try:
            result: State = COMMAND_MAPPINGS[input]();
        except TypeError:
            print("Unknown command")
        finally:
            return result
