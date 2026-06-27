#!/usr/bin/python3

from logic.solver import WordleSolverEngine
from logic.common import BoardState, Guess, LetterScore

def main() -> None:
    wordle_solver = WordleSolverEngine("./words.txt")

    state: BoardState = BoardState([])

    print("Hint format: [word GWYWG where GWYWG is an example of a Green, White, Yellow, White, Green response")

    while len(wordle_solver.potential_words) > 1:
        state.guesses.append(get_user_input())
        print(wordle_solver.get_top_words(state, 10))


def get_user_input() -> Guess:
    user_input = input("Enter Hints: ")

    word, scores = user_input.split(" ")
    scores = [_get_letter_score_from_letter(score) for score in scores.strip().lower()]

    if len(word) != 5 or len(scores) != 5:
        raise ValueError("Incorrect number of elements in word or scores")

    return Guess(word, scores)


def _get_letter_score_from_letter(l: str) -> LetterScore:
    match l.lower():
        case "w":
            return LetterScore.NOT_PRESENT
        case "y":
            return LetterScore.WRONG_POSITION
        case "g":
            return LetterScore.CORRECT_POSITION


if __name__ == "__main__":
    main()