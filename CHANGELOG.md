# Changelog

The version is in `main.py` and `pyproject.toml`, and a test checks that they
match.

## 1.0.1, 24 December 2026

- The main menu no longer offers a saved game that nobody has played. A game
  is saved from the first guess or hint on.
- The check that runs when the installer is built leaves the player's own
  files alone.

## 1.0.0, 24 December 2026

The first version. The automatic tests pass, but blind players have not tested
it yet, and their reports are very welcome.

- Codes of four to six digits, with or without repeated digits
- Beginner, expert, timed, daily and custom codes
- Two players who make codes for each other
- Clues as bells and beats, in words, and in lights
- A list of all guesses, hints, and a game that can be saved
- Practice with examples, a guided code, and a check for each guess
- Speech through JAWS, NVDA, other screen readers or Windows
- No sound depends on a side, so one ear is enough
- Practice, sound lessons and a sound quiz
- An opening announcement and the script that makes it
- A Windows installer
- Open source under the MIT License
