from typing import Tuple, List
import random

from .common import LetterScore, BoardState, Guess

MAX_GUESSES = 6


class WordleEngine:
    # Constructor / Dunder Functions
    def __init__(self, dictionary_path: str) -> None:
        with open(dictionary_path, "r") as file:
            self.acceptable_words = [word.strip().lower() for word in file.readlines()]
            self.word = random.sample(self.acceptable_words, 1)[0]

        self.should_continue = True
        self.player_won = False
        self.state: BoardState = BoardState([])

    def __repr__(self) -> str:
        to_return = ""

        for guess in self.state.guesses:
            for letter, val in zip(guess.word, guess.score):
                match val:
                    case LetterScore.CORRECT_POSITION:
                        to_return += "\033[32m" + letter + "\033[0m"
                    
                    case LetterScore.WRONG_POSITION:
                        to_return += "\033[33m" + letter + "\033[0m"

                    case LetterScore.NOT_PRESENT:
                        to_return += letter

            to_return += "\n"

        return to_return
            

    def make_guess(self, guess: str) -> list[LetterScore] | None:
        if not self._validate_guess(guess):
            return
        
        score = self._get_word_score(guess)

        if score is None:
            return
        
        self.state.guesses.append(Guess(guess, score))
        self._set_flags(guess)

        return score
    
    
    def get_board_state(self) -> BoardState:
        return self.state

    # Helpers
    def _get_word_score(self, guess: str) -> List[LetterScore] | None:
        letters_remaining: dict[str, int] = dict([(char, self.word.count(char)) for char in self.word])
        to_return: List[LetterScore] = [None] * 5

        for i, (guess_char, word_char) in enumerate(zip(guess, self.word)):
            if guess_char == word_char:
                letters_remaining[guess_char] -= 1

                to_return[i] = LetterScore.CORRECT_POSITION
                continue

        for i, (guess_char, word_char) in enumerate(zip(guess, self.word)):
            if guess_char == word_char:
                continue

            if guess_char not in self.word or letters_remaining[guess_char] == 0:
                to_return[i] = LetterScore.NOT_PRESENT
                continue

            letters_remaining[guess_char] -= 1
            to_return[i] = LetterScore.WRONG_POSITION

        return to_return
    

    def _validate_guess(self, guess: str) -> bool:
        if len(self.word) != len(guess):
            return False
        
        for letter in guess:
            if letter not in "abcdefghijklmnopqrstuvwxyz":
                return False

        if guess in [past_guess.word for past_guess in self.state.guesses]:
            return False
        
        if guess not in self.acceptable_words:
            return False
        
        return True
    

    def _set_flags(self, guess: str) -> None:
        if guess == self.word:
            self.should_continue = False
            self.player_won = True

        if len(self.state.guesses) >= MAX_GUESSES:
            self.should_continue = False