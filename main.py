import os

from Game.game import Game
from Protocol.InputProcessor import InputProcessor
from Types.state import State

def execute_brain() -> int:
    running: State = State.RUN
    game: Game = Game(20)

    while running != State.END:
        try:
            inputProcessor: InputProcessor = InputProcessor()
            input = inputProcessor.retrieveInput()
            running = inputProcessor.handleInput(game, input)
        except (KeyboardInterrupt, EOFError):
            return os.EX_OK
    return os.EX_OK


def main() -> int:
    execute_brain()
    return 0

if __name__ == '__main__':
    exit(main())
