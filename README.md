# LED Codebreaker

Mattel's Mind Boggler of 1978, made again for blind and sighted players. You
can play it entirely by ear. Sighted players get a display made of lights.
Both play the same game by the same rules.

The computer hides a code of 3, 4 or 5 digits. Find it with as few guesses as
you can.

Play starts the original. To play the newer games, set Game type in the main
menu to extended.

## Start

On Windows, download the installer from the [latest
release](https://github.com/krperry/led-codebreaker/releases/latest) and run
it. You do not need Python or an administrator password. The installer is not
signed, so Windows may warn about it.

To run from the source code instead, install [uv](https://docs.astral.sh/uv/)
and use:

    uv run main.py

It speaks through JAWS, NVDA or another running screen reader, and uses
Windows speech if there is none.

New to the game? Open Help, then Learn the sounds.
[ACCESSIBILITY.md](ACCESSIBILITY.md) teaches the whole game by ear.

## How to play

Press Enter for a new code. Then type a guess, and press Enter or the equals
key.

You are told two counts. Hits are digits that are in the code, but in another
place. Sinks are digits in the right place. When all of them are sinks, you
have found the code.

You also hear the counts: a bell for each sink, a click, and a low beat for
each hit. A falling tone means that no digit is in the code.

There is no limit, and you cannot lose. The fewer guesses you need, the
better.

The handheld came with a note pad. Here the game keeps your notes. Up and Down
Arrow go through your guesses, and A reads them all.

For two players: before you press Enter, type a code of your own and press P.
The game does not say your digits. Then the other player looks for it.

Backspace takes back a digit, Delete takes back all of them, and R reveals the
code. S tells the guesses and what you have typed.

| Key | What it does |
|---|---|
| 0 to 9 | Type a digit |
| Enter | A new code. Then compare your guess with it. The equals key does the same. |
| Backspace | Take back a digit, or repeat the last message |
| Grave (`), the key above Tab | The last message again |
| Delete | Take back all digits |
| Up and Down Arrow | Go through your guesses |
| A | All guesses |
| S | The number of guesses and what you have typed |
| P | Before the start: what you typed is the code for another player |
| R | Reveal the code |
| F1 | What to do now. Press it again for the full help page. |
| Escape | Stop the game and open the game menu |

## Choose a game

The main menu has these lines, in this order:

1. **Play** starts the chosen game at once.
2. **Game type** is original or extended. Original is the game of the
   handheld. Extended has the newer games.
3. **Extended game** chooses one of the newer games. This line is there only
   when Game type is extended.
4. **Options** has the options of that type.
5. **High scores**, **Settings** and **Help** come last.

The game remembers what you chose, also the next time you start it.

## Options of the original

- **Digits of the original:** 3, 4 or 5

Your fewest guesses are kept for each length.

The sounds and speech for blind players are on at first. Turn them off in
Settings, under Sounds for blind players, and the game is silent, as the
handheld was.

[RESEARCH.md](RESEARCH.md) says how the original was studied and what is not
known.

## How to play the extended games

Set Game type to extended, and choose one under Extended game. Their practice
is in Options, under Practice.

1. Choose Beginner code: four digits from 0 to 7, all different.
2. Type four digits and press Enter.
3. You are told two counts. **Exact** digits are right and in their place.
   **Misplaced** digits are in the code, but in another place.
4. Use the clues to choose the next guess. You have ten attempts.

An example: the code is 0 1 2 3 and you guess 0 2 4 5. The 0 is exact. The 2
is misplaced. The clue is "1 exact, 1 misplaced". You are not told which
digits are meant.

## Keys of the extended games

| Key | What it does |
|---|---|
| 0 to 7 | Type a digit. The number pad works too. |
| Enter | Hand in the guess. Before and after a code: go on. |
| Backspace | Take back the last digit. If nothing is typed: the last message again. |
| Grave (`), the key above Tab | The last message again |
| Space bar | Read what you have typed |
| Up and Down Arrow | Go through your guesses and their clues |
| Home and End | The first and the last guess |
| A | All the guesses and clues |
| S | Attempt, what you have typed, hints and time |
| C | The rules of this code |
| H | A hint, which costs points |
| F | In the guided code and the code with help: can this guess be right? |
| Escape | Stop the game and open the game menu |
| F1 | What to do now. Press it again for the full help page. |

The question keys never change the game.

## Rules of the extended games

- Each digit of the code answers for one digit of your guess only. If the code
  has one 3 and you guess two, only one of them counts. An exact digit counts
  before a misplaced one.
- A guess must have the right number of digits. If the code has no digit
  twice, a guess may not either. You cannot make the same guess twice. If you
  try, the game says why, and it costs no attempt.
- The code is told only when it is solved, when the attempts or the time run
  out, or when you give up. To give up, press Escape and choose Give up and
  hear the code.
- **Points:** 10 for the attempt that solves the code, and 10 more for each
  attempt that is left. So a beginner code found with the third guess gives
  80.
- **Hints:** each tells one digit that is not in the code. When there are no
  more of those, it tells digits that are in it, but never the last one and
  never a place. Each hint takes 15 points away. A solved code is always worth
  at least 5.

## The extended games

- **Beginner code:** four different digits, ten attempts, no timer.
- **Expert code:** five digits, and any of them may be there more than once.
- **Timed challenge:** like the beginner code, in five minutes.
- **Daily code:** four digits that may repeat, chosen by the date on this
  computer. It is the same for everyone on that day and needs no network.
- **Two players:** see below.
- **Custom code:** four to six digits, repeated digits or not, 6 to 15
  attempts, a timer of 3, 5 or 10 minutes, hints or not.
- **Practice:** Read the clues, a guided code of three digits, and a code with
  help.

The timer waits up to 15 seconds after each clue, or until you type, so
hearing a clue takes nobody's time. It stops in menus.

## Options of the extended games

The Custom code and the game for two players use these. The other codes have
settings of their own.

- **Digits in the code:** 4, 5 or 6. At first 4.
- **Repeated digits:** off at first
- **Attempts:** 6, 8, 10, 12 or 15. At first 10.
- **Timer:** off; 3 minutes; 5 minutes; 10 minutes. At first off.
- **Hints:** on at first
- **Practice:** Read the clues; Guided code; Code with help; Practice guide.

## Two players

Player 1 makes a code and player 2 breaks it. Then they change places. The one
with more points wins. The codes follow the settings under Custom code.

While a code is made, the game shows only dots and says only how many digits
are typed. All digits sound the same. The code is typed twice, so that a slip
does not spoil the game.

Your screen reader may speak each key by itself, and the game cannot stop
that. Before you make a code, turn its key echo off, or wear headphones. In
JAWS and NVDA, Insert+2 changes it.

## Go on another day

The game is kept after every guess and hint. Leave it whenever you like. The
main menu then starts with Go on with the saved game. There is room for one
game. If you start a new one, you are asked first. Practice does not touch the
saved game.

The saved code is written so that you do not read it by accident, but it is
not protected against somebody who really wants to know.

## Game controller

You can play with a game controller, but you never need one. Turn on Game
controllers in Settings, and it works as soon as you connect it. The names are
those of an Xbox controller. On a PlayStation controller, A is Cross, B is
Circle, X is Square and Y is Triangle.

### The original game

| Control | What it does |
| --- | --- |
| Directional pad or left stick, left and right | Choose a character to type. A types it. Type a digit. |
| Directional pad or left stick, up and down | Go through your guesses. |
| A | Type the character that you chose. If you chose none: Hand in the guess, start, or go on. |
| Right trigger | Hand in the guess, start, or go on. |
| B | Take back a digit, or repeat the last message. |
| X | The number of guesses and what you have typed. |
| Y | All guesses. |
| Left bumper | Before the start: what you typed is the code for another player. |
| Right stick, up and down | Choose one of these, and press the stick to do it: Take back all digits; Reveal the code. |

### The extended games

| Control | What it does |
| --- | --- |
| Directional pad or left stick, left and right | Choose a character to type. A types it. Type a digit. |
| Directional pad or left stick, up and down | Go through your guesses and their clues. |
| A | Type the character that you chose. If you chose none: Hand in the guess, start, or go on. |
| Right trigger | Hand in the guess, start, or go on. |
| B | Take back the last digit. If nothing is typed: the last message again. |
| X | Read what you have typed. |
| Y | All the guesses and clues. |
| Left bumper | Attempt, what you have typed, hints and time. |
| Right bumper | A hint, which costs points. |
| Left trigger | The rules of this code. |
| Right stick, up and down | Choose one of these, and press the stick to do it: The first guess; The last guess; In the guided code and the code with help: can this guess be right? |

### In every game

| Control | What it does |
| --- | --- |
| Start | Stop the game and open the game menu, or go on. |
| Back | What to do now. Press it again for the full help page. |
| Press the left stick | The last message again. |

### In the menus

| Control | What it does |
| --- | --- |
| Directional pad or left stick | Up and down choose a line. Hold it to go on. Left goes back. |
| A | Choose the line. |
| B | Go back. |
| X | The last message again. |
| Left and right bumper | The first and the last line. |
| Back | Help. |

The controller vibrates with what happens in the game, if it can. Controller
vibration, in Settings, turns that on or off.

## Updates and problem reports

If you installed this game by itself, it can look for a new version. Choose
Check for updates in the main menu. If there is one, you hear its number, and
you decide whether to install it. Your scores and settings stay. The game
looks by itself only if you turn on Look for updates at the start, in
Settings. Then it asks GitHub, where the game is published, and tells it
nothing about you.

If the game stops with an error or does not answer any more, it writes a
report. The next time you open the game, it asks what to do with it. You can
also choose Send a problem report in the Help menu. You can read the report,
save a copy, write an email with it, or delete it. Nothing is ever sent until
you send the email yourself.

The report tells what went wrong in the game, and the versions of the game, of
Windows and of your screen reader. Your name, your files and other personal
information are not in it. Open the log folder shows where the reports are.
Only the last five are kept.

If you play this game in LED Games, the lines for updates and reports are in
the Settings of LED Games instead. Game controllers, Controller vibration,
Sounds for blind players and the Opening announcement follow the Settings of
LED Games there, until you change one of them in this game.

## Settings

The game remembers your choices and high scores in
`%APPDATA%\LED Codebreaker`.

- Sounds for blind players: on or off. When off, a game has only the game
  sounds and no speech.
- Game sounds: on or off. These are all the other sounds in a game. When off,
  the sounds for blind players and the opening announcement do not change.
- Announcements: full, short or off
- Speakers: stereo or mono. All sounds come from the middle, so one ear or one
  speaker is enough.
- Say each typed digit: turn it off if your screen reader speaks keys itself.
- Volumes: a master volume and one for each kind of sound. Each can be turned
  off.
- Display: brightness, high contrast, full screen. The window can be any size.
- Opening announcement: on, off, or play it now
- Try the sound device again: if it did not open at the start
- Restore the default settings: asks first

Settings change what you hear and see. They never make the game easier. Your
screen reader sets the volume of the speech.

## Menus

Use Up and Down Arrow or Tab, then Enter or Right Arrow. Left Arrow or Escape
goes back. The mouse also works, but is never needed. Leaving the window stops
the game. When you go on, three ticks count you in.

## Opening announcement

An announcer welcomes you each time the game starts. Any key skips it, and it
can be turned off or played again in Settings. The words are in
`assets/announcement.txt`. This makes `assets/welcome.wav` from them:

    uv run make_announcement.py

That uses Windows speech. To use a better voice, record the words and the last
line as two 16-bit WAV files:

    uv run make_announcement.py --voice words.wav --call shout.wav

The other sounds in it are made by `sounds.py`. There is no music. If the file
is missing, the game's own speech welcomes you.

## Build the Windows installer

    pwsh -File build.ps1

This compiles the game with PyInstaller, runs a self-test on the result and
makes `dist/LEDCodebreakerSetup-<version>.exe` with Inno Setup 6. The
installer needs no administrator password, and players do not need Python. If
Inno Setup is not in `C:\tools\Inno Setup 6`, change the path in `build.ps1`.

The game is made for Windows. The rules, sounds and picture should also work
on Linux and macOS, but that has not been tried.

## Make a release

1. Set the new version in `main.py` and `pyproject.toml`.
2. Add a part for it to the top of `CHANGELOG.md`.
3. Commit and push to `main`.
4. Run `pwsh -File release.ps1`.

This runs the tests, builds the installer, and publishes it on GitHub with the
changelog's part as the notes. You need the [GitHub command
line](https://cli.github.com/).

## Files

- `classic.py`: the rules of the original, with no sound, picture or keys
- `handheld.py`: the keys, words and sounds of the original
- `original.py`: starts the original or an extended game
- `game.py`: the rules of the extended games
- `LICENSE`: the MIT license
- `engine.py`: the steady clock under the rules
- `gamemenu.py`: the main menu, with the games and their options
- `gamepad.py` and `gamepad_keys.py`: game controllers, the same in all LED
  games
- `main.py`: this game's keys, words and use of sounds
- `shell.py`: menus, speech, settings and the window
- `sounds.py` and `waves.py`: every sound, made from arithmetic
- `picture.py` and `panel.py`: the drawing
- `make_announcement.py`, `make_icon.py` and `make_help.py`: make the files in
  `assets`
- `tests/`: run with `uv run pytest`

More to read: [ARCHITECTURE.md](ARCHITECTURE.md), [RESEARCH.md](RESEARCH.md),
[TESTING.md](TESTING.md), [CHECKLIST.md](CHECKLIST.md),
[CHANGELOG.md](CHANGELOG.md) and [ANNOUNCEMENT.md](ANNOUNCEMENT.md).

## License and credits

LED Codebreaker is open source under the [MIT License](LICENSE). It is by Ken
Perry and builds on [LED Baseball](https://github.com/krperry/led-baseball)
and [LED Football](https://github.com/krperry/mattal-football).

The installer also contains Python, pygame-ce (LGPL), numpy,
accessible_output2 and other libraries under their own licenses. Their texts
are in the `licenses` folder where the game is installed.

This is a fan-made game. It is not connected with Mattel, and contains no part
of its programs, manuals, recordings or artwork.
