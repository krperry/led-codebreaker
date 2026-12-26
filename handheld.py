"""Keys, words and sounds of the original Mind Boggler. See classic.py."""
import pygame

from classic import LIVE, OVER, READY, Original, Rules
from original import Base
from shell import INDICATORS, plural

LENGTH = "Digits of the original"
OPTIONS = {LENGTH: (("3", "4", "5"), "3")}
RECORDS = {f"original {n}": f"The original, {n} digits: {{}} guesses"
           for n in (3, 4, 5)}
DIGIT_KEYS = {getattr(pygame, f"K_{place}{char}"): char
              for char in "0123456789" for place in ("", "KP")
              if hasattr(pygame, f"K_{place}{char}")}
HELP = [
    "This plays like Mattel's Mind Boggler of 1978. The computer hides a "
    "code, and you find it. The digits go from 0 to 9, and a digit may be "
    "there more than once.",
    "Press Enter for a new code. Then type a guess, and press Enter or the "
    "equals key.",
    "You are told two counts. Hits are digits that are in the code, but in "
    "another place. Sinks are digits in the right place. When all of them "
    "are sinks, you have found the code.",
    "You also hear the counts: a bell for each sink, a click, and a low beat "
    "for each hit. A falling tone means that no digit is in the code.",
    "There is no limit, and you cannot lose. The fewer guesses you need, the "
    "better.",
    "The handheld came with a note pad. Here the game keeps your notes. Up "
    "and Down Arrow go through your guesses, and A reads them all.",
    "For two players: before you press Enter, type a code of your own and "
    "press P. The game does not say your digits. Then the other player looks "
    "for it.",
    "Backspace takes back a digit, Delete takes back all of them, and R "
    "reveals the code. S tells the guesses and what you have typed.",
    "Options changes the number of digits: 3, 4 or 5. Kind of game has the "
    f"newer codes. The handheld made no sounds, so {INDICATORS}, in Settings, "
    "turns all sounds and speech off.",
]


class Handheld(Base):
    """The part of the app that plays the original game."""
    HINT = ("0 to 9, then Enter   Up, Down: guesses   A: all   S: status   "
            "P: own code   R: reveal   F1: help")
    LESS = True

    def __init__(self, app, seed: int) -> None:
        super().__init__(app, Original(Rules(int(app.chosen[LENGTH])), seed))
        app.look = -1

    @property
    def counts(self) -> bool:
        return not self.game.personal    # 3, 4 and 5 digits are original

    # ---- keys ------------------------------------------------------------
    def questions(self) -> dict:
        return {pygame.K_s: self.score_text, pygame.K_a: self.all_text}

    def press(self, key: int) -> None:
        g = self.game
        if key in DIGIT_KEYS:
            g.type(DIGIT_KEYS[key])
        elif key in (pygame.K_RETURN, pygame.K_EQUALS, pygame.K_KP_ENTER,
                     pygame.K_KP_EQUALS):
            if g.state == READY and g.typed:
                self.app.say("Press P to make this the code, or Delete to "
                             "clear it.")
            elif g.state == READY:
                self.app.be_quiet()
                g.compute()
            else:
                g.equals()
        elif key == pygame.K_p:
            g.personal_entry()
        elif key == pygame.K_DELETE:
            g.clear()
        elif key == pygame.K_r:
            g.reveal()
        elif key in (pygame.K_UP, pygame.K_DOWN, pygame.K_HOME,
                     pygame.K_END):
            self.read_tries(key)

    def read_tries(self, key: int) -> None:
        """Up goes to older guesses, like up a page."""
        tries, app = self.game.tries, self.app
        if not tries:
            app.play("keys", "nothing")
            app.say("No guesses yet.")
            return
        last = len(tries) - 1
        way = -1 if key == pygame.K_UP else 1
        app.look = (0 if key == pygame.K_HOME else
                    last if key == pygame.K_END or app.look < 0 else
                    max(0, min(last, app.look + way)))
        old = tries[app.look]
        app.play("clue", "clue", old.sinks, old.hits)
        app.say(self.try_text(app.look))

    def give_up(self) -> None:
        """The line in the game menu."""
        if self.game.state != LIVE:
            self.app.say("There is no code to give up now.")
            return
        self.app.page, self.app.back = "game", []
        self.game.reveal()
        self.show_events()

    # ---- what happened ---------------------------------------------------
    def on_loaded(self):
        self.app.play("lock", "start")
        self.app.say(f"The code is ready. Type {self.game.rules.length} "
                     "digits, then press Enter.")

    def on_typed(self, digit):
        app = self.app
        app.play("keys", "key")
        app.look = -1
        if self.game.state == READY:     # a code for the other player
            app.speak(f"{len(self.game.typed)} typed")
        elif app.is_on("Say each typed digit"):
            app.pending.clear()
            app.speak(digit)

    def on_rubbed_out(self, digit):
        self.app.play("keys", "rub")
        self.app.speak("One gone" if self.game.state == READY
                       else f"{digit} gone")

    def on_cleared(self):
        self.app.play("keys", "rub")
        self.app.say("Cleared.")

    def on_full(self):
        self.app.play("keys", "nothing")
        self.app.say(f"The code has {self.game.rules.length} digits.")

    def on_too_short(self):
        self.app.play("keys", "refused")
        self.app.say(f"The code has {self.game.rules.length} digits. You "
                     f"have typed {len(self.game.typed)}.")

    def on_not_now(self):
        self.app.play("keys", "nothing")
        self.app.say("There is a code already.")

    def on_compared(self, hits, sinks):
        self.app.look = -1
        self.app.play("clue", "clue", sinks, hits)
        if sinks < self.game.rules.length:
            self.app.announce(self.app.clue_time(sinks, hits),
                              self.try_text(len(self.game.tries) - 1),
                              needed=True)

    def on_game_over(self):
        g, app = self.game, self.app
        code = " ".join(g.code)
        if g.solved:
            wait = 0.8 + app.clue_time(g.rules.length, 0)
            app.play("lock", "solved")
            text = (f"You found it! The code is {code}. "
                    f"{len(g.tries)} "
                    f"{'guess' if len(g.tries) == 1 else 'guesses'}.")
            text += self.keep(f"original {g.rules.length}", len(g.tries))
        else:
            wait = 0.5
            app.play("lock", "reveal")
            text = f"The code was {code}."
        app.announce(wait, f"{text} Press Enter for the menu.", needed=True)

    # ---- words -----------------------------------------------------------
    def try_text(self, number: int) -> str:
        old = self.game.tries[number]
        return (f"Guess {number + 1}: {' '.join(old.guess)}. "
                f"{plural(old.hits, 'hit')}, {plural(old.sinks, 'sink')}.")

    def all_text(self) -> str:
        return " ".join(self.try_text(number) for number in range(
            len(self.game.tries))) or "No guesses yet."

    def ready_text(self) -> str:
        g = self.game
        if g.state == LIVE:
            return self.score_text()
        return (f"A code of {g.rules.length} digits from 0 to 9. Press Enter "
                "for a new code.")

    def score_text(self) -> str:
        g = self.game
        if g.state == READY:
            return (f"{plural(len(g.typed), 'digit')} typed." if g.typed
                    else self.ready_text())
        if g.state == OVER:
            return self.app.message or "The game is over."
        typed = (f"Your guess so far: {' '.join(g.typed)}." if g.typed
                 else "Nothing typed.")
        return f"Guess {len(g.tries) + 1}. {typed}"

    def go_on_text(self) -> str:
        g = self.game
        if g.state == LIVE and g.tries:
            return f"{self.score_text()} {self.try_text(len(g.tries) - 1)}"
        return super().go_on_text()

    def score_line(self) -> str:
        g = self.game
        return (f"Guess {len(g.tries) + (g.state == LIVE)}"
                if g.state != READY else "Mind Boggler")

    def prompt(self) -> str:
        return {READY: "Enter: new code", LIVE: "Type, then press Enter",
                OVER: "Enter: menu"}[self.game.state]

    def what_to_do(self) -> str:
        g = self.game
        return {
            READY: "Press Enter for a new code. Or type one for another "
                   "player and press P.",
            LIVE: f"Type {g.rules.length} digits, and press Enter. Up Arrow "
                  "reads your guesses. R reveals the code.",
            OVER: "The game is over. Press Enter for the menu."}[g.state]

    # ---- lessons and picture ---------------------------------------------
    @staticmethod
    def learn_items() -> list[tuple]:
        return [
            ("One sink", "clue", "clue", (1, 0), 0),
            ("One hit", "clue", "clue", (0, 1), 0),
            ("Two sinks, one hit", "clue", "clue", (2, 1), 0),
            ("One sink, three hits", "clue", "clue", (1, 3), 0),
            ("No hits and no sinks", "clue", "clue", (0, 0), 0),
            ("A digit is typed", "keys", "key", (), 0),
            ("A digit is taken away", "keys", "rub", (), 0),
            ("That key does nothing now", "keys", "nothing", (), 0),
            ("There are digits missing", "keys", "refused", (), 0),
            ("The code is ready", "lock", "start", (), 0),
            ("You found the code", "lock", "solved", (), 0),
            ("The code is revealed", "lock", "reveal", (), 0)]

    def board_view(self) -> tuple:
        g = self.game
        return (g.state, len(g.typed), g.typed, len(g.tries), self.app.look)

    def draw_board(self, surface) -> None:
        self.app.panel.original(surface, self.game, self.app.look)

    def try_out(self) -> None:
        self.game.compute()
        for digit in "123":
            self.game.type(digit)
        self.game.equals()
