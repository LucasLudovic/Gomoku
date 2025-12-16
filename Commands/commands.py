from Types.state import State
from config import CONFIG


def handle_about() -> State:
    print(f'name="{CONFIG["Author"]}", version="{CONFIG["Version"]}", author="{CONFIG["Author"]}", country="{CONFIG["Country"]}"')
    return State.RUN;
