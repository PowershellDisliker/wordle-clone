from typing import List
from enum import Enum
from dataclasses import dataclass


class LetterScore(Enum):
    NOT_PRESENT = 0
    WRONG_POSITION = 1
    CORRECT_POSITION = 2


@dataclass
class Guess:
    word: str
    score: list[LetterScore]


@dataclass
class BoardState:
    guesses: List[Guess]