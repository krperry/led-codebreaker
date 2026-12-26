"""Draws the board of codes and clues, made of lights."""
import pygame

import classic
from game import NEXT, OVER, PLAY, READY, SECRET, Examples
from panel import BLACK, WHITE, YELLOW, Panel

GREEN, CYAN = (110, 240, 130), (90, 220, 255)


class Board(Panel):
    CASE = (28, 62, 66)
    TRIM = (150, 220, 210)

    def code(self, surface, text, center, size, length) -> None:
        """Digits side by side. A star is a digit that nobody may see."""
        wide = size * 2
        for place in range(length):
            x = center[0] + (place - (length - 1) / 2) * wide
            char = text[place:place + 1]
            box = pygame.Rect(0, 0, size * 1.7, size * 2.9)
            box.center = x, center[1]
            pygame.draw.rect(surface, BLACK, box)
            pygame.draw.rect(surface, self.TRIM, box, 2, border_radius=5)
            if char == "*":
                self.light(surface, (x, center[1]), "dot", CYAN, size // 3)
            elif char == "?":
                self.text(surface, "?", (x, center[1]), size * 2, YELLOW)
            elif char:
                self.digits(surface, int(x - size / 2),
                            int(center[1] - size), char, size)

    def clue(self, surface, exact, misplaced, left, y) -> None:
        """Full green lights are exact. Yellow rings are misplaced."""
        for place in range(exact):
            pygame.draw.circle(surface, self.lit(GREEN),
                               (left + place * 28, y), 10)
        for place in range(misplaced):
            pygame.draw.circle(surface, self.lit(YELLOW), (
                left + (exact + place) * 28, y), 10, 3)
        if not exact + misplaced:
            self.text(surface, "NONE", (left + 24, y), 18)

    def draw(self, surface, game, look=-1) -> None:
        if isinstance(game, Examples):
            self.example(surface, game)
            return
        r = game.rules
        for number, score in enumerate(game.scores):
            label = f"PLAYER {number + 1}" if r.players > 1 else "SCORE"
            self.window(surface, (160 + number * 190, 24), label,
                        f"{score:3d}", 26)
        self.window(surface, (720, 24), "ATTEMPTS LEFT", f"{game.left:2d}",
                    26)
        self.window(surface, (890, 24), "HINTS", f"{len(game.told)}", 26)
        if r.minutes:
            left = int(game.clock + 0.99)
            self.window(surface, (1060, 24), "TIME",
                        f"{left // 60}:{left % 60:02d}", 26)
        ended = game.state in (NEXT, OVER)
        if game.state == SECRET:
            self.text(surface, f"PLAYER {game.maker + 1} MAKES A CODE",
                      (600, 240), 34, YELLOW)
            self.code(surface, "*" * len(game.typed), (600, 390), 36,
                      r.length)
            return
        self.text(surface, "CODE", (850, 175), 24, YELLOW)
        self.code(surface, game.code if ended else "?" * r.length,
                  (850, 250), 26, r.length)
        if game.state == PLAY:
            self.text(surface, "YOUR GUESS", (850, 360), 24, YELLOW)
            self.code(surface, game.typed, (850, 445), 30, r.length)
        elif game.state == READY:
            self.text(surface, "PRESS ENTER", (850, 445), 30)
        absent = " ".join(t[1] for t in game.told if t[0] == "-")
        present = " ".join(t[1] for t in game.told if t[0] == "+")
        if absent:
            self.text(surface, f"NOT IN THE CODE: {absent}", (850, 560), 24)
        if present:
            self.text(surface, f"IN THE CODE: {present}", (850, 595), 24)
        first = max(0, (len(game.tries) if look < 0 else look + 1) - 10)
        for row, old in enumerate(game.tries[first:first + 10]):
            y = 172 + row * 52
            number = first + row
            if number == look:
                pygame.draw.rect(surface, YELLOW, (54, y - 24, 520, 48), 2,
                                 border_radius=6)
            self.text(surface, f"{number + 1}", (82, y), 22)
            self.digits(surface, 120, y - 17, old.guess, 17)
            self.clue(surface, old.exact, old.misplaced, 395, y)
        pygame.draw.line(surface, self.TRIM, (600, 145), (600, 685), 2)
        self.key(surface, (850, 655))

    def key(self, surface, center) -> None:
        x, y = center
        pygame.draw.circle(surface, self.lit(GREEN), (x - 170, y), 10)
        self.text(surface, "EXACT", (x - 115, y), 18)
        pygame.draw.circle(surface, self.lit(YELLOW), (x + 10, y), 10, 3)
        self.text(surface, "WRONG PLACE", (x + 95, y), 18)

    def example(self, surface, game) -> None:
        code, guess, _ = game.now
        self.window(surface, (160, 24), "RIGHT", f"{game.right}", 26)
        for y, name, text in ((230, "CODE", code), (390, "GUESS", guess)):
            self.text(surface, name, (280, y), 28, YELLOW)
            self.code(surface, text, (600, y), 32, len(code))
        if game.state == PLAY:
            self.text(surface, "EXACT, THEN WRONG PLACE:", (430, 560), 26)
            self.code(surface, game.typed, (740, 560), 28, 2)
        self.key(surface, (600, 655))

    # ---- the original game -----------------------------------------------
    def original(self, surface, game, look=-1) -> None:
        """The number, hits, sinks and the code, and a note pad."""
        length, tries = game.rules.length, game.tries
        shown = tries[look] if tries and look >= 0 else (
            tries[-1] if tries else None)
        hidden = game.state == classic.READY
        text = ("*" * len(game.typed) if hidden else game.typed) or (
            shown.guess if shown else "")
        self.text(surface, "YOUR NUMBER", (330, 165), 20)
        self.code(surface, text, (330, 235), 34, length)
        for x, name, value in (
                (600, "HITS", shown.hits if shown else None),
                (720, "SINKS", shown.sinks if shown else None)):
            self.text(surface, name, (x, 165), 20)
            empty = value is None or game.typed
            self.code(surface, "" if empty else str(value), (x, 235), 34, 1)
        self.text(surface, "CODE", (950, 165), 20)
        over = game.state == classic.OVER
        self.code(surface, game.code if over else "" if hidden else
                  "?" * length, (950, 235), 34, length)
        self.text(surface, "NOTE PAD", (600, 340), 20)
        first = max(0, len(tries) - 14)
        if look >= 0:
            first = min(first, look)
        for number, old in enumerate(tries[first:first + 14], first):
            place = number - first
            x, y = 330 + place // 7 * 540, 384 + place % 7 * 42
            self.text(surface, f"{number + 1}.   {' '.join(old.guess)}   "
                      f"hits {old.hits}   sinks {old.sinks}", (x, y), 24,
                      YELLOW if number == look else WHITE)


def draw_icon(big: pygame.Surface) -> None:
    pygame.draw.rect(big, (28, 62, 66), (0, 0, 1024, 1024),
                     border_radius=180)
    pygame.draw.rect(big, BLACK, (90, 90, 844, 844), border_radius=80)
    pygame.font.init()
    board = Board()
    board.brightness = "bright"
    board.digits(big, 210, 190, "4", 170)
    board.text(big, "?", (690, 380), 440, YELLOW)
    for place, x in enumerate((230, 420, 610, 800)):
        color = GREEN if place < 2 else YELLOW
        pygame.draw.circle(big, color, (x, 760), 70, 0 if place < 2 else 22)
