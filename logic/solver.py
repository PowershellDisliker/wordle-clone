from typing import Dict

from logic.common import LetterScore, BoardState

LETTER_DISTRIBUTION_SCORE = {
    "a": 9.28, "b": 1.48, "c": 3.34, "d": 3.82, "e": 12.49, "f": 2.40,
    "g": 2.14, "h": 5.05, "i": 7.64, "j": 0.16, "k": 0.54, "l": 5.05,
    "m": 2.51, "n": 7.23, "o": 7.64, "p": 2.14, "q": 0.12, "r": 6.28,
    "s": 6.51, "t": 9.28, "u": 2.73, "v": 1.05, "w": 1.68, "x": 0.23,
    "y": 1.66, "z": 0.09,
}

class WordleSolverEngine:
    # Constructor
    def __init__(self, dictionary_path: str) -> None:
        self.word_path = dictionary_path
        self.potential_words = self._load_word_list()


    # Public Functions
    def get_next_word(self, state: BoardState) -> str:
        self._prune_word_list(state)
        self._update_scores()

        return max(self.potential_words, key=self.potential_words.get)
    

    def get_top_words(self, state: BoardState, n: int) -> list[str, float]:
        self._prune_word_list(state)
        self._update_scores()

        return sorted(self.potential_words, key=self.potential_words.get, reverse=True)[:n]


    # Helper Functions
    def _load_word_list(self) -> None:
        with open(self.word_path, "r") as file:
            return dict([(word.strip().lower(), 0.0) for word in file.readlines()])


    def _prune_word_list(self, state: BoardState) -> None:
        self.__prune_previous_guesses(state)
        self.__prune_words_with_unused_letters(state)
        self.__prune_words_with_wrong_letters(state)
        self.__prune_words_with_unused_discovered_letters(state)
        self.__prune_words_with_same_position_discovered_letters(state)
        self.__prune_words_missing_double_discovered_letters(state)

    
    def _update_scores(self):
        for word in self.potential_words.keys():
            self.potential_words[word] = self.__get_score(word)


    def __get_score(self, guess: str) -> float:
        unique_letter_count = len(set(list(guess)))
        distribution_sum = sum([LETTER_DISTRIBUTION_SCORE[letter] for letter in guess])

        return (distribution_sum + 1) * unique_letter_count
    

    def __prune_previous_guesses(self, state: BoardState) -> None:
        guessed_words = [guess.word for guess in state.guesses]

        new_words: Dict[str, float] = {}

        for word, score in self.potential_words.items():
            if word not in guessed_words:
                new_words[word] = score

        self.potential_words = new_words
    

    def __prune_words_with_unused_letters(self, state: BoardState) -> None:
        used_letters = []
        unused_letters = []

        for guess in state.guesses:
            for letter, score in zip(guess.word, guess.score):
                if score == LetterScore.NOT_PRESENT:
                    unused_letters.append(letter)
                else:
                    used_letters.append(letter)

        unused_letters = set(unused_letters)
        used_letters = set(used_letters)

        new_words: Dict[str, float] = {}

        for word, score in self.potential_words.items():
            matches = True

            for letter in word:
                if letter in unused_letters and letter not in used_letters:
                    matches = False
                    break
            
            if matches:
                new_words[word] = score

        self.potential_words = new_words

    
    def __prune_words_with_wrong_letters(self, state: BoardState) -> None:
        correct_positions = [None] * 5

        for guess in state.guesses:
            for i, (letter, score) in enumerate(zip(guess.word, guess.score)):
                if score == LetterScore.CORRECT_POSITION:
                    correct_positions[i] = letter

        new_words: Dict[str, float] = {}

        for word, score in self.potential_words.items():
            matches_position = True

            for word_letter, correct_position in zip(word, correct_positions):
                if correct_position and word_letter != correct_position:
                    matches_position = False
                    break

            if matches_position:
                new_words[word] = score

        self.potential_words = new_words


    def __prune_words_with_unused_discovered_letters(self, state: BoardState) -> None:
        discovered_letters = []

        for guess in state.guesses:
            for letter, score in zip(guess.word, guess.score):
                if score == LetterScore.WRONG_POSITION:
                    discovered_letters.append(letter)

        discovered_letters = set(discovered_letters)

        new_words: Dict[str, float] = {}

        for word, score in self.potential_words.items():
            if all([letter in word for letter in discovered_letters]):
                new_words[word] = score

        self.potential_words = new_words

    
    def __prune_words_with_same_position_discovered_letters(self, state: BoardState) -> None:
        new_words: Dict[str, float] = {}
        
        for guess in state.guesses:
            for i, (letter, letter_score) in enumerate(zip(guess.word, guess.score)):
                if letter_score != LetterScore.WRONG_POSITION:
                    continue

                keys = list(self.potential_words.keys())

                for word in keys:
                    if word[i] == letter:
                        self.potential_words.pop(word)

    
    def __prune_words_missing_double_discovered_letters(self, state: BoardState) -> None:
        max_required_counts: Dict[str, int] = {}

        for guess in state.guesses:
            current_guess_counts = {}

            for letter, score in zip(guess.word, guess.score):
                if score != LetterScore.NOT_PRESENT:
                    current_guess_counts[letter] = current_guess_counts.get(letter, 0) + 1

            for letter, count in current_guess_counts.items():
                max_required_counts[letter] = max(max_required_counts.get(letter, 0), count)

        new_potential_words = {}

        for word, score in self.potential_words.items():
            insufficient_letters = False

            for letter, required_count in max_required_counts.items():
                if word.count(letter) < required_count:
                    insufficient_letters = True
                    break
            
            if not insufficient_letters:
                new_potential_words[word] = score

        self.potential_words = new_potential_words