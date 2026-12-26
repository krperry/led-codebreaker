"""The sounds of LED Codebreaker, all made from arithmetic.

A clue is counted: bells for exact digits, a click, then low hollow beats
for digits in the wrong place. No sound tells which digit is meant.
"""
import numpy as np

from waves import (bell, fall_off, join, mix, noise, pulse, silence, slide,
                   soft)


def key() -> np.ndarray:
    """A digit is typed. All digits sound the same, also in secret."""
    return mix(fall_off(noise(0.025, 0.3, 0.001, 4)), soft(700, 0.025, 0.3))


def rub() -> np.ndarray:
    return slide(600, 350, 0.06, 0.4)


def nothing() -> np.ndarray:
    return soft(80, 0.1, 0.8)


def refused() -> np.ndarray:
    """This cannot be a guess. It costs no attempt."""
    return join(soft(300, 0.07, 0.6), silence(0.04), soft(300, 0.07, 0.6),
                silence(0.04), soft(225, 0.14, 0.6))


def exact() -> np.ndarray:
    return bell(1320, 0.17, 0.75)


def misplaced() -> np.ndarray:
    return join(pulse(247, 0.07, 0.45, 0.2, 0.01), silence(0.02),
                pulse(247, 0.05, 0.25, 0.2, 0.01), silence(0.05))


def middle() -> np.ndarray:
    """Between the two counts."""
    return join(silence(0.14), fall_off(noise(0.03, 0.4, 0.001, 2)),
                silence(0.18))


def clue(right: int, wrong_place: int) -> np.ndarray:
    """Bells, a click, then beats. If a count is 0, nothing is there."""
    if not right and not wrong_place:
        return none()
    return join(*(join(exact(), silence(0.04)) for _ in range(right)),
                middle(), *(join(misplaced(), silence(0.03))
                            for _ in range(wrong_place)))


def none() -> np.ndarray:
    """No digit of the guess is in the code."""
    return join(silence(0.05), slide(170, 85, 0.4, 0.8))


def hint() -> np.ndarray:
    return join(bell(1000, 0.09, 0.5), bell(1260, 0.09, 0.5),
                bell(1000, 0.18, 0.5))


def start() -> np.ndarray:
    """The dials of a lock are turned."""
    return join(*(part for tone in (350, 440, 350, 520)
                  for part in (key(), soft(tone, 0.05, 0.4),
                               silence(0.02))))


def solved() -> np.ndarray:
    """The lock opens."""
    return join(fall_off(noise(0.05, 0.5, 0.001, 5)), silence(0.05),
                fall_off(noise(0.07, 0.6, 0.001, 9)), silence(0.05),
                *(part for tone in (523, 659, 784)
                  for part in (pulse(tone, 0.09, 0.45, 0.3),
                               silence(0.02))),
                pulse(1047, 0.35, 0.45, 0.3, 0.05))


def failed() -> np.ndarray:
    """The code stays shut."""
    return join(pulse(294, 0.16, 0.45, 0.3), pulse(233, 0.16, 0.45, 0.3),
                pulse(175, 0.34, 0.45, 0.3, 0.05))


def last_attempt() -> np.ndarray:
    return join(*(part for _ in range(3)
                  for part in (soft(880, 0.05, 0.55), silence(0.05))))


def time_left() -> np.ndarray:
    return join(bell(1700, 0.06, 0.6), silence(0.04), bell(1700, 0.06, 0.6))


def time_up() -> np.ndarray:
    return join(*(pulse(330, 0.09, 0.5, 0.3) if i % 2 == 0
                  else silence(0.05) for i in range(7)))


# ---- the original game ---------------------------------------------------
def reveal() -> np.ndarray:
    """The code is no longer secret. The handheld itself was silent."""
    return join(soft(523, 0.12, 0.6), soft(415, 0.12, 0.6),
                soft(330, 0.22, 0.6))


# ---- the opening announcement --------------------------------------------
def intro_start() -> np.ndarray:
    """Four digits, and a clue."""
    typing = join(*(part for _ in range(4) for part in (
        key(), silence(0.13))))
    return join(typing, silence(0.15), clue(3, 1), silence(0.35))


def intro_end() -> np.ndarray:
    typing = join(*(part for _ in range(4) for part in (
        key(), silence(0.13))))
    return join(silence(0.2), typing, silence(0.15), clue(4, 0), solved(),
                silence(0.3))
