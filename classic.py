"""The original Mattel Mind Boggler, 1978. No sound, picture or keys here.

A code of 3, 4 or 5 digits from 0 to 9. There is no limit of guesses and no
way to lose. RESEARCH.md says what the manual tells.
"""
import random
from collections import Counter
from dataclasses import dataclass
from typing import NamedTuple

from engine import Engine

READY, LIVE, OVER = "ready", "live", "over"


@dataclass(frozen=True)
class Rules:
    length: int = 3


class Try(NamedTuple):
    guess: str
    hits: int                # right, but in another place
    sinks: int               # right, and in the right place


def compare(code: str, guess: str) -> tuple[int, int]:
    """Hits and sinks. Each digit counts once each time it appears."""
    sinks = sum(a == b for a, b in zip(code, guess))
    both = sum((Counter(code) & Counter(guess)).values())
    return both - sinks, sinks


class Original(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules, self.dice = rules, random.Random(seed)
        self.state, self.code, self.typed = READY, "", ""
        self.tries: list[Try] = []
        self.solved = self.personal = False

    def tick(self) -> None:
        """Nothing here needs time."""

    # ---- the keys of the handheld ----------------------------------------
    def compute(self) -> None:
        """The computer makes a new code."""
        self.load("".join(str(self.dice.randrange(10))
                          for _ in range(self.rules.length)))

    def personal_entry(self) -> None:
        """What is typed becomes the code, for another player."""
        if self.state != READY:
            self.tell("not now")
        elif len(self.typed) < self.rules.length:
            self.tell("too short")
        else:
            self.personal = True
            self.load(self.typed)

    def load(self, code: str) -> None:
        if self.state != READY:
            return
        self.code, self.typed, self.state = code, "", LIVE
        self.tell("loaded")

    def type(self, digit: str) -> None:
        if self.state == OVER:
            return
        if len(self.typed) == self.rules.length:
            self.tell("full")
            return
        self.typed += digit
        self.tell("typed", digit)

    def rub_out(self) -> None:
        """The last digit. The handheld could only clear all of them."""
        gone, self.typed = self.typed[-1:], self.typed[:-1]
        self.tell("rubbed out", gone)

    def clear(self) -> None:
        self.typed = ""
        self.tell("cleared")

    def equals(self) -> None:
        if self.state != LIVE:
            return
        if len(self.typed) < self.rules.length:
            self.tell("too short")
            return
        hits, sinks = compare(self.code, self.typed)
        self.tries.append(Try(self.typed, hits, sinks))
        self.typed = ""
        self.tell("compared", hits, sinks)
        if sinks == self.rules.length:
            self.solved, self.state = True, OVER
            self.tell("game over")

    def reveal(self) -> None:
        if self.state == LIVE:
            self.state = OVER
            self.tell("game over")
