#!/usr/bin/python3

from logic.common import BoardState
from logic.engine import WordleEngine
from logic.solver import WordleSolverEngine

keyboard_rows = [
    [letter for letter in "qwertyuiop"],
    [letter for letter in "asdfghjkl"],
    [letter for letter in "zxcvbnm"]
]

def main() -> None:
    wordle_engine = WordleEngine("./words.txt")

    while wordle_engine.should_continue:
        wordle_engine.make_guess(_get_user_guess())
        write_frame(wordle_engine)

    if wordle_engine.player_won:
        print(f"You got it in: {len(wordle_engine.state.guesses)} guesses!")
    else:
        print(wordle_engine.word)


def _get_user_guess() -> str:
    user_guess = ""

    while len(user_guess) != 5:
        user_guess = input("Guess >").strip().lower()

    return user_guess


def write_frame(engine: WordleEngine) -> None:
    print("\033[H\033[2J", end="")
    print(engine)

    print("\n" * (6 - len(engine.state.guesses)))
    print()

    print_keyboard(engine.state)

if __name__ == "__main__":
    main()