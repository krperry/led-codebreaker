# Playing LED Codebreaker by ear

You need no sight, no stereo and no fast speech to play. The sounds and the
picture show the same game at the same moment. Neither tells more than the
other, and playing by ear is not an easier game.

## The original game by ear

1. Choose Play, and press Enter for a new code of three digits.
2. Type 0 1 2 and press Enter. A bell is a sink: a digit in the right place.
   After the click, each low beat is a hit: a digit that belongs in another
   place.
3. Then the counts are spoken. Up Arrow reads them again at any time.
4. Try 3 4 5, and so on, until you know which digits are in the code. Remember
   that one may be there twice.
5. Then move the digits until all three are sinks.

F1 tells you what to do at any time. The rest of this page is about the
extended games. Their practice is in Options, under Practice, when Game type
is extended.

## The first ten minutes with the extended games

1. In Options, open Practice, then Read the clues. The code is open. You say
   what the clue would be, and the game explains it.
2. Then choose Guided code: three digits from 0 to 5. After each guess you
   hear how many codes are still possible.
3. Type your next guess, but before Enter press F. It tells whether that guess
   can be right, and if not, which clue speaks against it.
4. Then play a Beginner code.

## Hearing a clue

First come bells, one for each exact digit. Then a click. Then low, hollow
beats, one for each misplaced digit. Then the words.

- Bell, click: 1 exact, 0 misplaced.
- Click, beat, beat: 0 exact, 2 misplaced.
- Bell, bell, click, beat: 2 exact, 1 misplaced.
- A long falling tone: none of your digits is in the code. That is a good
  clue!

The order of the bells and beats says nothing about the order of the digits.

If you want the words only, set the clue volume to off. The words then come at
once.

## Every sound

| What it is | What you hear |
|---|---|
| Exact digits | Bells, before the click |
| Misplaced digits | Low hollow beats, after the click |
| None is in the code | A long falling tone |
| A digit is typed | A small click, the same for all digits |
| A digit is taken away | A short slide down |
| That key does nothing now | A low thump |
| This cannot be a guess | Three soft notes, the last one lower |
| A code is ready | Clicks and turns, like the dial of a lock |
| A hint | Three quick bells |
| The last attempt | Three quick high notes |
| The code is solved | A lock opens, and four rising notes |
| The code was not found | Three falling notes |
| The time runs out soon | Two high bells, at 60, 30, 10, and 5 to 1 seconds |
| The time is up | A fast row of buzzes |

## Keeping all clues in mind

You do not have to remember anything. Up Arrow reads the newest guess with its
clue, and then older ones. What you have typed stays while you look. A reads
all of them in a row.

Before you press Enter, go through your guesses and ask of each: if my new
guess were the code, would this clue be right? If one of them says no, the
guess cannot be right.

## Exercises

1. **Halves.** Start with 0 1 2 3. The sum of the two counts tells how many
   digits come from the first half. The rest are from 4 5 6 7.
2. **One change.** Change one digit and compare the sums. If the sum went
   down, the digit you took out was in the code.
3. **Turn around.** Swap two digits. The sum stays, and the bells tell you
   about their places.
4. **Doubles.** In an expert code, guess 0 0 1 1 1. The counts tell how many
   of each there are at most.

## One ear or one speaker

All sounds come from the middle, so mono and stereo are the same here. Nothing
depends on a side.

## Speech

The game speaks through JAWS, NVDA or another running screen reader, or else
Windows speech. Nothing you must react to is ever told by speech alone. When
you ask a question during play, the game's sounds get softer for a moment so
you can hear the answer.

Settings, then Announcements, has three choices:

- **Full:** every result.
- **Short:** fewer words.
- **Off:** only what you must act on.

Backspace or Grave, the key above Tab, says the last message again.

## If something is wrong

- **No sounds:** open Settings and choose Try the sound device again. Then
  look at Sounds for blind players, Game sounds and the master volume.
- **No speech:** make sure your screen reader is running, and that Sounds for
  blind players is on.
- **One sound hides another:** turn that kind of sound down under Settings,
  then Volumes.
- **Lost in a game:** press Escape. Everything stops, and stays stopped until
  you go on.

## What has not been tested

The automatic tests check that sounds match the game, and that a scripted
player can play using only the sounds. When this was written, no blind person
had tested version 1.1.0. Nor had it been tried with each screen reader, or by
a person judging whether the sounds are pleasant and easy to tell apart.
Please report what you find at [the project's issues
page](https://github.com/krperry/led-codebreaker/issues).
