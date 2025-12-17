import logging
from logging import Logger
from Types.state import State
from config import CONFIG


def handle_about(command: str) -> State:
    msg: str = f'name="{CONFIG["Author"]}", version="{CONFIG["Version"]}", author="{CONFIG["Author"]}", country="{CONFIG["Country"]}"'

    print(msg)
    return State.RUN
