"""LED Codebreaker, for blind and sighted players. Run: uv run main.py"""
import datetime
import math

import pygame

import handheld
import shell
from game import (EXAMPLES, HINT_COST, NEXT, OVER, PLAY, READY, SECRET,
                  Examples, Game, Rules, clue)
from original import (DRILLS, KIND, MORE, ORIGINAL, SPEED_OPTION,
                      OriginalFirst, lessons, newer, or_original)
from picture import Board
from shell import LEARN, ON_OFF, QUIZ, VOLUMES, Shell, plural

DIGIT_KEYS = {getattr(pygame, f"K_{place}{char}"): char
              for char in "0123456789" for place in ("", "KP")
              if hasattr(pygame, f"K_{place}{char}")}
SAVED = "Go on with the saved game"

HELP = [
    "The computer hides a code of digits from 0 to 7. Find it before your "
    "attempts run out. Nothing hurries you, unless you choose a timer.",
    "Type a guess and press Enter. You are told two counts. Exact: how many "
    "digits are right and in their place. Misplaced: how many are in the "
    "code, but in another place.",
    "The clue sounds the same way: a bell for each exact digit, a click, "
    "then a low beat for each misplaced one. A falling tone means none. You "
    "are never told which digits are meant.",
    "Each digit of the code counts for one digit of your guess only. If the "
    "code has one 3 and you guess two, only one of them counts.",
    "Up and Down Arrow go through your guesses and their clues. Home and End "
    "go to the first and the last. A reads them all.",
    "S tells the attempts and what you have typed. C tells the digits and "
    "rules of this code. Backspace takes back a digit, or repeats the last "
    "message if nothing is typed.",
    f"H gives a hint: a digit that is not in the code, or one that is. Each "
    f"hint takes {HINT_COST} points from the score.",
    "You get 10 points for the attempt that solves the code, and 10 more for "
    "each one you did not need.",
    "Escape stops the game. You can leave, and go on with it another day. F1 "
    "tells you what to do now.",
]
GUIDE = [
    "Start with Read the clues in Practice. The code is open there, and you "
    "say what the clue would be.",
    "Then try the guided code: three digits from 0 to 5. After each guess "
    "you hear how many codes are still possible, and F tells whether your "
    "next guess can be right.",
    "A good first guess has digits that are all different. 0 1 2 3, then 4 5 "
    "6 7, tells you how many digits come from each half.",
    "Change one or two digits at a time, and compare the counts with the "
    "guess before. If the sum goes down, a digit that you took out was in "
    "the code.",
    "Before you press Enter, go back through your guesses with Up Arrow, and "
    "ask: if my guess were the code, would this clue be right?",
]


def spelled(text):
    return " ".join(text)


class App(OriginalFirst, Shell):
    NAME = "LED Codebreaker"
    VERSION = "1.1.0"                    # keep the same as pyproject.toml
    CHANNELS = {
        "keys": "Typing volume", "clue": "Clue volume",
        "clock": "Clock volume", "lock": "Lock volume"}
    ALWAYS = ("arcade",)       # what the original sounds like
    VOLUME_LINES = ("Typing volume", "Clue volume", "Clock volume",
                    "Lock volume")
    HANDHELD = handheld.Handheld
    KINDS = {ORIGINAL: "",
             "new, beginner code": "Beginner code",
             "new, expert code": "Expert code",
             "new, timed challenge": "Timed challenge",
             "new, daily code": "Daily code",
             "new, two players": "Two players",
             "new, custom code": "Start the custom code"}
    AGAIN = ("Start again",)
    OPTIONS = {
        KIND: (tuple(KINDS), ORIGINAL),
        **handheld.OPTIONS,
        "Digits in the code": (("4", "5", "6"), "4"),
        "Repeated digits": (ON_OFF, "off"),
        "Attempts": (("6", "8", "10", "12", "15"), "10"),
        "Timer": (("off", "3 minutes", "5 minutes", "10 minutes"), "off"),
        "Hints": (ON_OFF, "on"),
        "Say each typed digit": (ON_OFF, "on"),
        "Typing volume": (VOLUMES, "60"),
        "Clue volume": (VOLUMES, "80"),
        "Clock volume": (VOLUMES, "60"),
        "Lock volume": (VOLUMES, "80")}
    PAGES = {
        "Main menu": ["Play", "Options", "High scores", "Settings", "Help"],
        "Options": [KIND, *handheld.OPTIONS, MORE, DRILLS],
        MORE: [
            "Digits in the code", "Repeated digits", "Attempts", "Timer",
            "Hints"],
        DRILLS: [
            "Read the clues", "Guided code", "Code with help",
            "Practice guide"],
        "Settings": ["Say each typed digit"],
        "Help": [
            LEARN, QUIZ, "How to play", "How to play the new kinds",
            "Full help page", "About"],
        "Game menu": ["Go on with the game", "Start again",
                      "Give up and hear the code", "Settings", "Help",
                      "Leave the game"]}
    TEXTS = {
        "How to play": handheld.HELP, "How to play the new kinds": HELP,
        "Practice guide": GUIDE,
        "About": [f"{NAME}, version {VERSION}. It plays like Mattel "
                  "Electronics Mind Boggler of 1978, made again from its "
                  "manual, and has newer codes too. It is fan-made and is "
                  "not connected with its makers. The source code is at "
                  "github.com/krperry/led-codebreaker."]}
    RECORDS = {
        **handheld.RECORDS,
        "beginner": "Beginner code: {} points",
        "expert": "Expert code: {} points",
        "timed": "Timed challenge: {} points"}
    HINT = ("0 to 7, then Enter   Up, Down: guesses   A: all   S: attempts   "
            "H: hint   C: rules   F1: help")
    game: Game | Examples | None

    def __init__(self, **more):
        self.look = -1                   # the guess read by Up and Down
        self.title_now = ""              # what this game is called
        self.record = ""
        self.restart = (Rules(), "", "", None)
        super().__init__(panel=Board, **more)
        self.list_saved()

    # ---- the saved game --------------------------------------------------
    @property
    def save_path(self):
        return self.folder / "game.json"

    def saved_game(self):
        data = shell.load(self.save_path)
        game = Game.from_save(data) if data else None
        if game and not self.worth_keeping(game):
            return None
        return (game, str(data.get("title", "")),
                str(data.get("record", ""))) if game else None

    @staticmethod
    def worth_keeping(game):
        """A game without a guess, a hint or a friend's code is not."""
        return bool(game.tries or game.told or game.rules.players == 2)

    def keep_game(self):
        """Called after every change, so that nothing gets lost."""
        g = self.game
        if not isinstance(g, Game) or g.rules.helped:
            return
        if g.state in (READY, PLAY) and self.worth_keeping(g):
            shell.save(self.save_path, {
                **g.to_save(), "title": self.title_now,
                "record": self.record})
        elif g.state not in (READY, PLAY):
            self.save_path.unlink(missing_ok=True)

    def list_saved(self):
        """The main menu has a line for the saved game if there is one."""
        lines = [line for line in self.pages["Main menu"] if line != SAVED]
        if self.saved_game():
            lines.insert(0, SAVED)
        self.pages["Main menu"] = lines

    def show_page(self, page, line=None):
        if page == "Main menu":
            self.list_saved()
        super().show_page(page, line)

    @newer
    def open_saved(self):
        self.game, self.title_now, self.record = self.saved_game()
        self.restart = (self.game.rules, self.title_now, self.record, None)
        self.look = -1
        g = self.game
        if g.state == READY:
            self.begin(self.ready_text())
        else:
            self.begin(f"{self.title_now}{self.go_on_text()}")

    # ---- starting --------------------------------------------------------
    def newer_actions(self):
        c = self.chosen
        minutes = c["Timer"].split()[0]
        custom = Rules(int(c["Digits in the code"]),
                       self.is_on("Repeated digits"), int(c["Attempts"]),
                       0 if minutes == "off" else int(minutes),
                       self.is_on("Hints"))
        today = datetime.date.today()

        def new(*how, **more):
            """A new game takes the place of a saved one, so ask first."""
            def start():
                self.start(*how, **more)
            return lambda: self.ask(
                "Start a new game and lose the saved one?", start
            ) if self.saved_game() else start()
        return {
            SAVED: self.open_saved,
            "Beginner code": new(
                Rules(), "Beginner code. ", "beginner"),
            "Expert code": new(
                Rules(5, True), "Expert code. ", "expert"),
            "Timed challenge": new(
                Rules(4, minutes=5), "Timed challenge. ", "timed"),
            "Daily code": new(
                Rules(4, True), f"Daily code for {today:%B} {today.day}. ",
                seed=today.toordinal()),
            "Two players": new(
                Rules(custom.length, custom.repeats, custom.attempts,
                      custom.minutes, custom.hints, players=2),
                "Two players. "),
            "Start the custom code": new(custom, "Custom code. "),
            "Read the clues": self.start_examples,
            "Guided code": lambda: self.start(
                Rules(3, attempts=12, pool=6, helped=True), "Guided code. "),
            "Code with help": lambda: self.start(
                Rules(attempts=12, helped=True), "Code with help. "),
            "Start again": self.start_again,
            "Give up and hear the code": self.give_up}

    @newer
    def start(self, rules, title="", record="", seed=None):
        self.restart = (rules, title, record, seed)
        self.title_now, self.record, self.look = title, record, -1
        self.game = Game(rules, self.rng.randrange(10 ** 9)
                         if seed is None else seed)
        self.begin(title + (self.secret_text() if rules.players == 2
                            else self.ready_text()))
        self.keep_game()

    def start_again(self):
        if isinstance(self.game, Examples):
            self.start_examples()
        else:
            self.start(*self.restart)

    @newer
    def start_examples(self):
        self.look = -1
        self.game = Examples()
        self.begin("Read the clues. The code is open. Type how many digits "
                   "of the guess are exact, then how many are misplaced, and "
                   f"press Enter. {self.example_text()}")

    @or_original
    def give_up(self):
        if isinstance(self.game, Examples) or self.game.state != PLAY:
            self.say("There is no code to give up now.")
            return
        self.page, self.back = "game", []
        self.game.give_up()
        self.show_events()

    def try_newer(self):
        self.start(Rules(minutes=5), seed=1)
        self.game.go_on()
        self.show_events()
        self.duck = 0.0

    # ---- keys ------------------------------------------------------------
    def key(self, key):
        """Backspace takes back a digit, but only if there is one."""
        if (key == pygame.K_BACKSPACE and self.page == "game"
                and self.deaf <= 0 and self.game.typed):
            self.tip = ""
            self.game.rub_out()
            self.show_events()
            return
        super().key(key)

    @or_original
    def game_key(self, key):
        g = self.game
        if key in DIGIT_KEYS:
            g.type(DIGIT_KEYS[key])
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            self.enter(key)
        elif isinstance(g, Examples):
            if key == pygame.K_s:
                self.say(self.example_text())
        elif key in (pygame.K_UP, pygame.K_DOWN, pygame.K_HOME,
                     pygame.K_END):
            self.read_tries(key)
        elif key == pygame.K_h:
            g.hint()
        elif key == pygame.K_f and g.state == PLAY:
            self.say(self.fit_text())
        elif key == pygame.K_a:
            self.say(self.all_tries_text())
        elif key == pygame.K_s:
            self.say(self.status_text())
        elif key == pygame.K_c:
            self.say(self.rules_text())
        self.show_events()

    def enter(self, key):
        g = self.game
        if g.state == OVER:
            if key == pygame.K_RETURN:
                self.leave_game()
        elif g.state in (READY, NEXT):
            self.be_quiet()
            g.go_on()
        elif key == pygame.K_SPACE:
            self.say(self.typed_text())
        else:
            g.enter()

    def read_tries(self, key):
        """Up goes to older guesses, like up a page."""
        tries = self.game.tries
        if not tries or self.game.state == SECRET:
            self.play("keys", "nothing")
            self.say("No guesses yet.")
            return
        last = len(tries) - 1
        if key == pygame.K_HOME:
            self.look = 0
        elif key == pygame.K_END:
            self.look = last
        elif self.look < 0:
            self.look = last
        else:
            self.look = max(0, min(last, self.look + (
                -1 if key == pygame.K_UP else 1)))
        old = tries[self.look]
        self.play("clue", "clue", old.exact, old.misplaced)
        self.say(self.try_text(self.look))

    # ---- time ------------------------------------------------------------
    @or_original
    def busy(self):
        g = self.game
        return (isinstance(g, Game) and g.state == PLAY
                and g.rules.minutes > 0)

    def go_on(self):
        """There is nothing here to count in for."""
        super().go_on()
        if self.count_in > 0:
            self.count_in = 0.0
            self.stop_sounds()
            self.say(f"Go on. {self.go_on_text()}")

    @or_original
    def advance(self, seconds):
        self.game.update(seconds)
        self.show_events()

    def open_game_menu(self, silent=False):
        self.keep_game()
        super().open_game_menu(silent)

    # ---- what happened ---------------------------------------------------
    @or_original
    def show_events(self):
        events = self.game.take_events() if self.game else ()
        for kind, *details in events:
            getattr(self, "on_" + kind.replace(" ", "_"))(*details)
        if events:
            self.keep_game()

    def on_code(self):
        self.play("lock", "start")
        self.say("Type your first guess." if self.brief else
                 f"{self.rules_text()} Type your first guess, then press "
                 "Enter.")

    def on_typed(self, digit):
        self.play("keys", "key")
        self.look = -1
        if self.is_on("Say each typed digit"):
            self.pending.clear()
            self.speak(digit)

    def on_count(self, digit):
        self.play("keys", "key")
        self.speak(f"{digit} " + ("exact" if len(self.game.typed) == 1
                                  else "misplaced"))

    def on_hidden(self, digit):
        """A secret digit: a sound, and only the count is told."""
        self.play("keys", "key")
        self.speak(f"{len(self.game.typed)} typed")

    def on_rubbed_out(self, digit):
        self.play("keys", "rub")
        self.pending.clear()
        self.speak(f"{digit} gone" if digit else "One gone")

    def on_empty(self):
        self.play("keys", "nothing")

    def on_full(self):
        self.play("keys", "nothing")
        self.say(f"The code has {self.game.rules.length} digits. Press "
                 "Enter, or Backspace to change it.")

    def on_bad_digit(self, digit):
        self.play("keys", "nothing")
        self.say(f"Only digits from 0 to {self.game.rules.pool - 1} are "
                 "used.")

    def on_refused(self, why):
        g = self.game
        self.play("keys", "refused")
        length = g.rules.length
        if g.state == SECRET:
            self.say({"length": f"The code needs {length} digits.",
                      "repeats": "Each digit may be there only once."}[why]
                     + " Type it again.")
            return
        self.say({
            "length": f"A guess has {length} digits. You have "
                      f"{len(g.typed)}.",
            "repeats": "This code has no digit twice, so a guess may not "
                       "either.",
            "again": "You had this guess before."}[why]
            + " That costs no attempt.")

    def on_once_more(self):
        self.play("lock", "start")
        self.say("Type the same code once more, then press Enter.")

    def on_not_the_same(self):
        self.play("keys", "refused")
        self.say("That was not the same. Start again: type your code.")

    def on_ready(self):
        self.play("lock", "start")
        self.look = -1
        self.say("The code is hidden. " + self.ready_text())

    def on_make_a_code(self):
        self.look = -1
        self.say(self.secret_text())

    def on_clue(self, guess, exact, misplaced):
        g = self.game
        self.look = -1
        self.play("clue", "clue", exact, misplaced)
        if g.state != PLAY:              # told together with the end
            return
        words = self.try_text(len(g.tries) - 1)
        words += (" The last attempt!" if g.left == 1 else
                  "" if self.brief else f" {g.left} left.")
        if g.left == 1:
            self.play("clock", "last_attempt")
        if g.rules.helped:
            words += f" {self.possible_text()}"
        self.announce(self.clue_time(exact, misplaced), words, needed=True)

    def clue_time(self, exact, misplaced):
        """The words come when the bells and beats are over."""
        if self.chosen["Clue volume"] == "off":
            return 0.1
        return min(2.6, 0.4 + 0.22 * (exact + misplaced))

    def on_hint(self, digit, inside):
        self.play("lock", "hint")
        self.say(f"Hint: {digit} is {'' if inside else 'not '}in the code. "
                 f"{HINT_COST} points less.")

    def on_no_hints_here(self):
        self.play("keys", "nothing")
        self.say("Hints are turned off for this code.")

    def on_no_more_hints(self):
        self.play("keys", "nothing")
        self.say("There are no more hints.")

    def on_time(self, left):
        self.play("clock", "time_left")
        if left >= 10:
            self.message = f"{left} seconds left."

    def on_ended(self, ending):
        g = self.game
        self.look = -1
        old = g.tries[-1] if g.tries else None
        wait = 0.8
        if ending in ("solved", "attempts"):
            wait += self.clue_time(old.exact, old.misplaced)
        self.play("clock" if ending == "time" else "lock", {
            "solved": "solved", "time": "time_up"}.get(ending, "failed"))
        code = spelled(g.code)
        if ending == "solved":
            text = (f"Solved! The code is {code}. "
                    f"{plural(len(g.tries), 'attempt')}"
                    + (f", {plural(len(g.told), 'hint')}" if g.told else "")
                    + f". {plural(g.worth(), 'point')}.")
        else:
            last = self.try_text(len(g.tries) - 1) if old else ""
            text = {"attempts": f"{last} That was the last attempt.",
                    "time": "The time is up.",
                    "gave up": "You gave up."}[ending]
            text += f" The code was {code}."
        if g.rules.players == 2:
            text += " " + self.match_text()
        elif self.record and g.solved:
            text += self.keep_record(self.record, g.scores[0])
        text += (" Press Enter to go on." if g.state == NEXT
                 else " Press Enter for the menu.")
        self.announce(wait, text, needed=True)

    def on_example(self):
        self.say(self.example_text())

    def on_two_numbers(self):
        self.play("keys", "nothing")
        self.say("Type two numbers: exact, then misplaced.")

    def on_example_told(self, good, exact, misplaced):
        self.play("clue", "clue", exact, misplaced)
        self.announce(self.clue_time(exact, misplaced), (
            "Right. " if good else "Not quite. ")
            + f"{self.counts(exact, misplaced)} {self.game.now[2]} "
            "Press Enter to go on.", needed=True)

    def on_examples_over(self):
        self.play("lock", "solved")
        self.announce(0.8, f"{self.game.right} of {len(EXAMPLES)} right. "
                      "Now try the guided code. Press Enter for the menu.",
                      needed=True)

    # ---- words -----------------------------------------------------------
    def who(self):
        g = self.game
        return f"Player {g.guesser + 1}. " if g.rules.players == 2 else ""

    def counts(self, exact, misplaced):
        if not exact and not misplaced:
            return "None of them is in the code."
        return f"{exact} exact, {misplaced} misplaced."

    def try_text(self, number):
        old = self.game.tries[number]
        return (f"Attempt {number + 1}: {spelled(old.guess)}. "
                f"{self.counts(old.exact, old.misplaced)}")

    def all_tries_text(self):
        if self.game.state == SECRET or not self.game.tries:
            return "No guesses yet."
        return " ".join(self.try_text(number)
                        for number in range(len(self.game.tries)))

    def rules_text(self):
        r = self.game.rules
        text = f"{r.length} digits from 0 to {r.pool - 1}. "
        text += ("Digits may be there more than once. " if r.repeats
                 else "All are different. ")
        text += f"{r.attempts} attempts."
        if r.minutes:
            text += f" {r.minutes} minutes."
        return text

    def ready_text(self):
        return f"{self.who()}{self.rules_text()} Press Enter to start."

    def secret_text(self):
        g = self.game
        other = g.guesser + 1
        return (f"Player {g.maker + 1}, make a code for player {other}. "
                f"Player {other}, do not look or listen now. Type "
                f"{g.rules.length} digits, then Enter. The game does not say "
                "or show them. If your screen reader speaks each key, turn "
                "that off, or use headphones.")

    def typed_text(self):
        g = self.game
        if g.state == SECRET:
            return f"{plural(len(g.typed), 'digit')} typed."
        if isinstance(g, Examples):
            return (spelled(g.typed) or "Nothing typed") + "."
        return (f"Your guess so far: {spelled(g.typed)}." if g.typed
                else "Nothing typed.")

    def hints_text(self):
        told = self.game.told
        absent = [t[1] for t in told if t[0] == "-"]
        inside = [t[1] for t in told if t[0] == "+"]
        return (f" Not in the code: {', '.join(absent)}." if absent
                else "") + (f" In the code: {', '.join(inside)}."
                            if inside else "")

    def time_text(self):
        g = self.game
        if not g.rules.minutes:
            return ""
        left = math.ceil(g.clock - 0.01)
        return (f" {plural(left // 60, 'minute')} "
                f"{plural(left % 60, 'second')} left.")

    def status_text(self):
        g = self.game
        if g.state == SECRET:
            return self.typed_text()
        if g.state == READY:
            return self.ready_text()
        if g.state in (NEXT, OVER):
            return self.message
        return (f"{self.who()}Attempt {len(g.tries) + 1} of "
                f"{g.rules.attempts}. {self.typed_text()}"
                f"{self.hints_text()}{self.time_text()}")

    def possible_text(self):
        count = self.game.possible()
        return ("Only one code is possible now." if count == 1 else
                f"{count} codes are still possible.")

    def fit_text(self):
        """Practice only: can the typed guess be the code?"""
        g = self.game
        if not g.rules.helped:
            return "F helps only in the guided code and the code with help."
        if g.wrong_with(g.typed):
            return "Type a whole guess first. Then F tells if it can be right."
        against = g.fits(g.typed)
        if not against:
            return "This fits all the clues so far."
        old = g.tries[against - 1]
        exact, misplaced = clue(g.typed, old.guess)
        return (f"This cannot be the code. Look at attempt {against}, "
                f"{spelled(old.guess)}. If you were right, its clue would "
                f"have been {exact} exact, {misplaced} misplaced. It was "
                f"{old.exact} exact, {old.misplaced} misplaced.")

    def match_text(self):
        g = self.game
        one, two = g.scores
        text = f"Player 1: {one}. Player 2: {two}."
        if g.state == OVER:
            best = g.winner()
            text += (" The match is a tie." if best < 0
                     else f" Player {best + 1} wins the match!")
        return text

    def example_text(self):
        code, guess, _ = self.game.now
        return (f"Example {self.game.number + 1} of {len(EXAMPLES)}. The "
                f"code is {spelled(code)}. The guess is {spelled(guess)}.")

    @or_original
    def go_on_text(self):
        g = self.game
        if isinstance(g, Examples) or g.state != PLAY:
            return self.what_to_do()
        last = f" {self.try_text(len(g.tries) - 1)}" if g.tries else ""
        return self.status_text() + last

    @or_original
    def score_line(self):
        g = self.game
        if isinstance(g, Examples):
            return f"Example {g.number + 1} of {len(EXAMPLES)}"
        if g.state == SECRET:
            return f"Player {g.maker + 1} makes a code"
        return (f"{self.who()}Attempt "
                f"{min(len(g.tries) + 1, g.rules.attempts)} of "
                f"{g.rules.attempts}")

    @or_original
    def prompt(self):
        return {SECRET: "Type the secret code, then press Enter",
                READY: "Enter: start", PLAY: "Type, then press Enter",
                NEXT: "Enter: go on", OVER: "Enter: menu"}[self.game.state]

    @or_original
    def what_to_do(self):
        g = self.game
        if isinstance(g, Examples):
            return {PLAY: "Type how many digits are exact, then how many are "
                          "misplaced, and press Enter. S repeats the "
                          "example.",
                    NEXT: "Press Enter for the next example.",
                    OVER: "Press Enter for the menu."}[g.state]
        return {
            SECRET: self.secret_text() if g.state == SECRET else "",
            READY: "Press Enter to start.",
            PLAY: f"Type {g.rules.length} digits, and press Enter. Up Arrow "
                  "reads your guesses. H gives a hint.",
            NEXT: "Press Enter. Then the players change places.",
            OVER: "The game is over. Press Enter for the menu."}[g.state]

    # ---- the sound lessons -----------------------------------------------
    @lessons
    def learn_items(self):
        """Every sound: its name, channel, maker, details and side."""
        return [
            ("One exact", "clue", "clue", (1, 0), 0),
            ("One misplaced", "clue", "clue", (0, 1), 0),
            ("Two exact, one misplaced", "clue", "clue", (2, 1), 0),
            ("One exact, three misplaced", "clue", "clue", (1, 3), 0),
            ("None is in the code", "clue", "clue", (0, 0), 0),
            ("A digit is typed", "keys", "key", (), 0),
            ("A digit is taken away", "keys", "rub", (), 0),
            ("That key does nothing now", "keys", "nothing", (), 0),
            ("This cannot be a guess", "keys", "refused", (), 0),
            ("A code is ready", "lock", "start", (), 0),
            ("A hint", "lock", "hint", (), 0),
            ("The last attempt", "clock", "last_attempt", (), 0),
            ("The code is solved", "lock", "solved", (), 0),
            ("The code was not found", "lock", "failed", (), 0),
            ("The time runs out soon", "clock", "time_left", (), 0),
            ("The time is up", "clock", "time_up", (), 0)]

    # ---- picture ---------------------------------------------------------
    @or_original
    def board_view(self):
        g = self.game
        if isinstance(g, Examples):
            return (g.state, g.number, g.typed, g.right)
        return (g.state, g.number, g.typed if g.state != SECRET
                else len(g.typed), len(g.tries), tuple(g.told),
                tuple(g.scores), self.look, math.ceil(g.clock - 0.01))

    @or_original
    def draw_board(self, surface):
        self.panel.draw(surface, self.game, self.look)


if __name__ == "__main__":
    shell.main(App)
