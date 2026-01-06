from typing import Callable

from Commands.about import handle_about
from Commands.actions import handle_actions
from Commands.begin import handle_begin
from Commands.board import handle_board
from Commands.disp import handle_disp
from Commands.end import handle_end
from Commands.info import handle_info
from Commands.restart import handle_restart
from Commands.start import handle_start
from Commands.turn import handle_turn
from Game.game import Game
from Types.state import State


COMMAND_MAPPINGS: dict[str, Callable[[Game, str], State]] = {
    "ABOUT": handle_about,
    "START": handle_start,
    "RESTART": handle_restart,
    "END": handle_end,
    "INFO": handle_info,
    "BEGIN": handle_begin,
    "TURN": handle_turn,
    "BOARD": handle_board,
    "DISP": handle_disp,
    "ACTIONS": handle_actions,
}


class InputProcessor:

    @staticmethod
    def retrieveInput() -> str:
        inputToProcess: str = input()
        return inputToProcess

    @staticmethod
    def handleInput(game: Game, line: str) -> State:
        result: State = State.RUN
        try:
            command: str = line.split()[0]
            result: State = COMMAND_MAPPINGS[command.upper()](game, line)
        except TypeError as e:
            print(f"Unknown command: {e}")
        finally:
            return result
