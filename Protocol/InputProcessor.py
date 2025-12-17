from typing import Callable

from Commands.about import handle_about
from Commands.end import handle_end
from Commands.info import handle_info
from Types.state import State


COMMAND_MAPPINGS: dict[str, Callable[[str], State]] = {
    "ABOUT": handle_about,
    # "START": handle_start,
    "END": handle_end,
    "INFO": handle_info,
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
    def handleInput(line: str) -> State:
        result: State = State.RUN
        try:
            command: str = line.split()[0]
            result: State = COMMAND_MAPPINGS[command](line);
        except TypeError:
            print("Unknown command")
        finally:
            return result
