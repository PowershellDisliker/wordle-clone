#!/usr/bin/python3

from logic.engine import WordleEngine
from logic.solver import WordleSolverEngine
from dataclasses import dataclass
import sys

@dataclass
class TestResponse:
    average_guesses_needed: float
    games_won: int
    games_lost: int


def main() -> None:
    print(run_tests(int(sys.argv[1])))


def run_tests(test_count: int) -> float:
    average_guesses_needed = 0.0
    games_won = 0
    games_lost = 0

    for _ in range(test_count):
        response = run_test()

        if response == -1:
            games_lost += 1
            continue

        average_guesses_needed += response
        games_won += 1

    return TestResponse(average_guesses_needed / max(1, games_won), games_won, games_lost)


def run_test() -> int:
    dictionary_path: str = "./words.txt"

    wordle_engine = WordleEngine(dictionary_path)
    solver_engine = WordleSolverEngine(dictionary_path)

    while wordle_engine.should_continue:
        next_guess = solver_engine.get_next_word(wordle_engine.get_board_state())
        wordle_engine.make_guess(next_guess)
    
    print(wordle_engine)

    if wordle_engine.player_won:
        return len(wordle_engine.state.guesses)
    else:
        return -1

if __name__ == "__main__":
    main()