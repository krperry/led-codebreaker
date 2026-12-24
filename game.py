"""Rules of LED Codebreaker. No sound, picture or keys here.

A code is a text of digits, such as "0427". clue() is the heart of the game.
"""
import random
from dataclasses import asdict, dataclass, fields, replace
from functools import lru_cache
from itertools import permutations, product

from engine import TICK, Engine, ran_out

SECRET = "secret"            # a player types a code for the other one
READY = "ready"              # before a code; no clock
PLAY = "play"
NEXT = "next"                # between the codes of two players; no clock
OVER = "over"

DIGITS = "01234567"
POINTS = 10                              # for each attempt that is left
HINT_COST = 15
QUIET = 15.0                             # the clock waits so long at most
TIME_CALLS = (60, 30, 10, 5, 4, 3, 2, 1)


def clue(code: str, guess: str) -> tuple[int, int]:
    """How many digits are exact, and how many are in the wrong place.

    Each digit of the code answers for one digit of the guess only.
    """
    exact = sum(a == b for a, b in zip(code, guess))
    both = sum(min(code.count(d), guess.count(d)) for d in set(guess))
    return exact, both - exact


@lru_cache
def all_codes(length: int, repeats: bool, pool: int) -> tuple[str, ...]:
    way = product(DIGITS[:pool], repeat=length) if repeats \
        else permutations(DIGITS[:pool], length)
    return tuple("".join(code) for code in way)


@dataclass(frozen=True)
class Rules:
    length: int = 4
    repeats: bool = False
    attempts: int = 10
    minutes: int = 0                     # for each code; 0: no clock
    hints: bool = True
    pool: int = 8                        # digits from 0 to pool - 1
    players: int = 1                     # 2: they make codes for each other
    helped: bool = False                 # practice: tells more


@dataclass
class Try:
    guess: str
    exact: int
    misplaced: int


class Game(Engine):
    def __init__(self, rules: Rules = Rules(), seed: int = 0) -> None:
        super().__init__()
        self.rules = rules
        self.dice = random.Random(seed)
        self.scores = [0] * rules.players
        self.wins = [False] * rules.players
        self.number = 0                  # which code of the match
        self.first = ""                  # the code as typed the first time
        self.fresh()
        self.state = SECRET if rules.players == 2 else READY
        self.code = "" if rules.players == 2 else self.draw()

    def fresh(self) -> None:
        self.code = self.typed = ""
        self.tries: list[Try] = []
        self.told: list[str] = []        # hints such as "-3" or "+5"
        self.clock = self.rules.minutes * 60.0
        self.quiet = 0.0
        self.solved = False
        self.ending = ""                 # solved, attempts, time, gave up

    def draw(self) -> str:
        r = self.rules
        pool = DIGITS[:r.pool]
        if r.repeats:
            return "".join(self.dice.choices(pool, k=r.length))
        return "".join(self.dice.sample(pool, r.length))

    @property
    def guesser(self) -> int:
        """In a match, player 2 breaks the first code, player 1 the next."""
        return (self.number + 1) % self.rules.players

    @property
    def maker(self) -> int:
        return self.number % self.rules.players

    @property
    def left(self) -> int:
        return self.rules.attempts - len(self.tries)

    # ---- typing ----------------------------------------------------------
    def type(self, digit: str) -> None:
        if self.state not in (PLAY, SECRET):
            return
        self.quiet = 0.0
        if digit not in DIGITS[:self.rules.pool]:
            self.tell("bad digit", digit)
        elif len(self.typed) >= self.rules.length:
            self.tell("full")
        else:
            self.typed += digit
            self.tell("hidden" if self.state == SECRET else "typed", digit)

    def rub_out(self) -> None:
        if self.state not in (PLAY, SECRET):
            return
        if not self.typed:
            self.tell("empty")
            return
        gone, self.typed = self.typed[-1], self.typed[:-1]
        self.tell("rubbed out", "" if self.state == SECRET else gone)

    def wrong_with(self, text: str) -> str:
        """Why this cannot be a guess or a code, or nothing."""
        if len(text) != self.rules.length:
            return "length"
        if not self.rules.repeats and len(set(text)) < len(text):
            return "repeats"
        return ""

    def enter(self) -> None:
        if self.state not in (PLAY, SECRET):
            return
        fault = self.wrong_with(self.typed)
        if not fault and self.state == PLAY:
            if any(old.guess == self.typed for old in self.tries):
                fault = "again"
        if fault:                        # this costs no attempt
            self.tell("refused", fault)
            if self.state == SECRET:
                self.typed = ""
            return
        text, self.typed = self.typed, ""
        if self.state == SECRET:
            self.keep_secret(text)
        else:
            self.judge(text)

    def keep_secret(self, text: str) -> None:
        """The code is typed twice, as nobody may hear or see it."""
        if not self.first:
            self.first = text
            self.tell("once more")
        elif self.first != text:
            self.first = ""
            self.tell("not the same")
        else:
            self.first, self.code = "", text
            self.state = READY
            self.tell("ready")

    def judge(self, text: str) -> None:
        exact, misplaced = clue(self.code, text)
        self.tries.append(Try(text, exact, misplaced))
        self.quiet = QUIET
        self.tell("clue", text, exact, misplaced)
        if exact == self.rules.length:
            self.end("solved")
        elif not self.left:
            self.end("attempts")

    # ---- help ------------------------------------------------------------
    def hint(self) -> None:
        """Tell a digit that is not in the code, or else one that is.

        A hint never tells a place, and never tells all the digits.
        """
        if self.state != PLAY:
            return
        if not self.rules.hints:
            self.tell("no hints here")
            return
        pool = DIGITS[:self.rules.pool]
        new = [f"-{d}" for d in pool if d not in self.code] + [
            f"+{d}" for d in sorted(set(self.code))][:-1]
        new = [text for text in new if text not in self.told]
        if not new:
            self.tell("no more hints")
            return
        absent = [text for text in new if text[0] == "-"]
        # The first ones are the digits that the player still uses.
        used = "".join(old.guess for old in self.tries)
        absent.sort(key=lambda text: -used.count(text[1]))
        self.told.append(absent[0] if absent else new[0])
        self.quiet = QUIET
        self.tell("hint", self.told[-1][1], self.told[-1][0] == "+")

    def fits(self, code: str) -> int:
        """The first attempt whose clue rules this code out, or 0."""
        for number, old in enumerate(self.tries, 1):
            if clue(code, old.guess) != (old.exact, old.misplaced):
                return number
        return 0

    def possible(self) -> int:
        """How many codes fit all the clues."""
        r = self.rules
        return sum(not self.fits(code) for code in all_codes(
            r.length, r.repeats, r.pool))

    # ---- the round -------------------------------------------------------
    def go_on(self) -> None:
        if self.state == READY:
            self.state, self.quiet = PLAY, QUIET
            self.tell("code")
        elif self.state == NEXT:
            self.number += 1
            self.fresh()
            self.state = SECRET
            self.tell("make a code")

    def give_up(self) -> None:
        if self.state == PLAY:
            self.end("gave up")

    def worth(self) -> int:
        """The points for solving the code now."""
        points = POINTS * (self.left + 1) - HINT_COST * len(self.told)
        return max(5, points)

    def end(self, ending: str) -> None:
        self.ending, self.solved = ending, ending == "solved"
        self.typed = ""
        if self.solved:
            self.scores[self.guesser] += self.worth()
            self.wins[self.guesser] = True
        last = self.number + 1 >= self.rules.players
        self.state = OVER if last else NEXT
        self.tell("ended", ending)

    def winner(self) -> int:
        """The player who won the match, or -1 for a tie."""
        one, two = self.scores
        return -1 if one == two else int(two > one)

    # ---- time ------------------------------------------------------------
    def tick(self) -> None:
        if self.state != PLAY or not self.rules.minutes:
            return
        if self.quiet > 0:               # while the clue is told
            self.quiet -= TICK
            return
        before = self.clock
        self.clock -= TICK
        for call in TIME_CALLS:
            if self.clock <= call + 1e-6 < before:
                self.tell("time", call)
        if ran_out(self.clock):
            self.clock = 0.0
            self.end("time")

    # ---- saving ----------------------------------------------------------
    def to_save(self) -> dict:
        """All of a game that has begun, as plain data."""
        return {"rules": asdict(self.rules), "state": self.state,
                "code": "".join(DIGITS[7 - int(d)] for d in self.code),
                "typed": self.typed, "told": self.told,
                "tries": [old.guess for old in self.tries],
                "clock": self.clock, "scores": self.scores,
                "wins": self.wins, "number": self.number}

    @classmethod
    def from_save(cls, data: dict) -> "Game | None":
        """The saved game, or nothing if the data makes no sense."""
        try:
            known = {field.name for field in fields(Rules)}
            rules = Rules(**{name: value for name, value
                             in data["rules"].items() if name in known})
            usual = Rules()
            for field in fields(Rules):
                if type(getattr(rules, field.name)) is not type(
                        getattr(usual, field.name)):
                    return None
            if not (1 <= rules.length <= 6 <= rules.pool + 3 <= 11
                    and 1 <= rules.attempts <= 20
                    and rules.players in (1, 2) and rules.minutes >= 0):
                return None
            game = cls(replace(rules), 0)
            code = "".join(DIGITS[7 - int(d)] for d in data["code"])
            tries = [str(text) for text in data["tries"]]
            if (game.wrong_with(code) or any(map(game.wrong_with, tries))
                    or code in tries or len(tries) >= rules.attempts
                    or not set("".join(tries)) <= set(DIGITS)
                    or data["state"] not in (READY, PLAY)):
                return None
            game.code, game.state = code, data["state"]
            game.tries = [Try(text, *clue(code, text)) for text in tries]
            game.typed = "".join(d for d in str(data["typed"])
                                 if d in DIGITS)[:rules.length]
            game.told = [str(text) for text in data["told"]
                         if len(str(text)) == 2 and str(text)[1] in DIGITS]
            game.clock = min(rules.minutes * 60.0, max(
                1.0, float(data["clock"]))) if rules.minutes else 0.0
            game.number = int(data["number"]) % rules.players
            game.scores = [int(n) for n in data["scores"]]
            game.wins = [bool(n) for n in data["wins"]]
            if len(game.scores) != rules.players or len(
                    game.wins) != rules.players:
                return None
            return game
        except (KeyError, TypeError, ValueError, AttributeError,
                IndexError):
            return None


# ---- practice in reading clues -------------------------------------------
EXAMPLES = (                             # code, guess and why
    ("0123", "0145", "0 and 1 are in their places. 4 and 5 are not in the "
                     "code."),
    ("0123", "4501", "0 and 1 are in the code, but in other places."),
    ("2467", "2645", "2 is in its place. 6 and 4 are in other places. 5 is "
                     "not in the code."),
    ("1123", "4115", "The code has two 1s. The second one is in its place. "
                     "The other is in the code, but in another place."),
    ("1234", "1155", "The code has only one 1, and the first 1 of the guess "
                     "is in its place. So the second 1 counts for nothing."),
    ("5563", "3555", "The second 5 is in its place. The code has one more 5, "
                     "so only one of the others counts. 3 is in another "
                     "place."))


class Examples(Engine):
    """The code is open. The player says what the clue would be."""

    def __init__(self) -> None:
        super().__init__()
        self.number, self.right, self.typed = 0, 0, ""
        self.state = PLAY

    @property
    def now(self) -> tuple[str, str, str]:
        return EXAMPLES[self.number]

    def type(self, digit: str) -> None:
        if self.state == PLAY and len(self.typed) < 2:
            self.typed += digit
            self.tell("count", digit)

    def rub_out(self) -> None:
        if self.state == PLAY and self.typed:
            gone, self.typed = self.typed[-1], self.typed[:-1]
            self.tell("rubbed out", gone)

    def enter(self) -> None:
        if self.state != PLAY:
            return
        if len(self.typed) < 2:
            self.tell("two numbers")
            return
        answer = clue(*self.now[:2])
        good = tuple(map(int, self.typed)) == answer
        self.right += good
        self.typed, self.state = "", NEXT
        self.tell("example told", good, *answer)

    def go_on(self) -> None:
        if self.state == NEXT and self.number + 1 < len(EXAMPLES):
            self.number, self.state = self.number + 1, PLAY
            self.tell("example")
        elif self.state == NEXT:
            self.state = OVER
            self.tell("examples over")

    def tick(self) -> None:
        pass
