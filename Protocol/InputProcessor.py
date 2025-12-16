from typing import List

class InputProcessor:
    def __init__(self) -> None:
        self.inputToProcess: str = ""

    def retrieveInputs(self) -> None:
        self.inputToProcess: str = input()
        print(self.inputToProcess)
