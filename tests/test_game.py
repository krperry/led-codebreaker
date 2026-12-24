"""The rules of the code, without sound or picture."""
import json
import random
from collections import Counter

import pytest

from engine import TICK
from game import (EXAMPLES, HINT_COST, NEXT, OVER, PLAY, QUIET, READY,
                  SECRET, Examples, Game, Rules, all_codes, clue)


def begin(code="0123", seed=1, **more):
    game = Game(Rules(**more), seed)
    if code:
        game.code = code
    game.go_on()
    game.take_events()
    return game


def enter(game, text):
    for digit in text:
        game.type(digit)
    game.enter()
    return [event[0] for event in game.take_events()][-1]


def pass_time(game, seconds):
    for _ in range(round(seconds / TICK)):
        game.tick()


# ---- clues ---------------------------------------------------------------
@pytest.mark.parametrize("code, guess, exact, misplaced", [
    ("0123", "0123", 4, 0), ("0123", "4567", 0, 0), ("0123", "3210", 0, 4),
    ("0123", "0145", 2, 0), ("0123", "0132", 2, 2), ("1123", "1111", 2, 0),
    ("1234", "1155", 1, 0), ("1234", "5511", 0, 1), ("1123", "4115", 1, 1),
    ("5563", "3555", 1, 2), ("1122", "2211", 0, 4), ("1122", "1212", 2, 2),
    ("00000", "00001", 4, 0), ("012345", "543210", 0, 6)])
def test_clues(code, guess, exact, misplaced):
    assert clue(code, guess) == (exact, misplaced)


def slow_clue(code, guess):
    """The same by crossing out, one digit at a time."""
    code, guess, exact, other = list(code), list(guess), 0, 0
    for i, digit in enumerate(guess):
        if code[i] == digit:
            exact, code[i], guess[i] = exact + 1, "x", "y"
    for digit in guess:
        if digit in code:
            other += 1
            code[code.index(digit)] = "x"
    return exact, other


def test_clues_against_crossing_out():
    dice = random.Random(1)
    for _ in range(5000):
        size = dice.choice((4, 5, 6))
        a, b = ("".join(dice.choices("0123", k=size)) for _ in "ab")
        assert clue(a, b) == slow_clue(a, b) == clue(b, a)


def test_examples_are_right():
    for code, guess, why in EXAMPLES:
        assert clue(code, guess) == slow_clue(code, guess) and why


# ---- codes ---------------------------------------------------------------
@pytest.mark.parametrize("length", [4, 5, 6])
def test_codes_follow_the_rules(length):
    for seed in range(300):
        code = Game(Rules(length), seed).code
        assert len(code) == len(set(code)) == length
        assert set(code) <= set("01234567")
    codes = [Game(Rules(length, True), seed).code for seed in range(300)]
    assert any(len(set(code)) < length for code in codes)
    assert {len(code) for code in codes} == {length}


def test_all_digits_come_equally_often():
    count = Counter("".join(Game(Rules(4), seed).code
                            for seed in range(4000)))
    assert min(count.values()) > 1800 and max(count.values()) < 2200


def test_the_number_of_codes():
    assert len(all_codes(4, False, 8)) == 1680
    assert len(all_codes(5, True, 8)) == 32768


def test_the_seed_makes_the_code():
    assert Game(Rules(), 5).code == Game(Rules(), 5).code


# ---- guesses -------------------------------------------------------------
def test_refused_guesses_cost_nothing():
    game = begin()
    enter(game, "01")
    assert game.typed == "01"            # it can still be finished
    game.rub_out()
    game.rub_out()
    assert enter(game, "0112") == "refused" and game.left == 10
    for _ in range(4):
        game.rub_out()
    assert enter(game, "4567") == "clue"
    assert enter(game, "4567") == "refused" and game.left == 9


def test_repeats_are_fine_where_they_are_used():
    game = begin("1123", repeats=True)
    assert enter(game, "1111") == "clue"
    assert (game.tries[0].exact, game.tries[0].misplaced) == (2, 0)


def test_bad_digits_and_too_many():
    game = begin()
    for digit in "89":
        game.type(digit)
    assert game.typed == ""
    for digit in "01234":
        game.type(digit)
    assert game.typed == "0123"
    assert [e[0] for e in game.take_events()][-1] == "full"


def test_solved_at_once_and_at_the_end():
    game = begin()
    assert enter(game, "0123") == "ended"
    assert game.solved and game.scores == [100] and game.state == OVER
    game = begin(attempts=2)
    enter(game, "4567")
    enter(game, "0123")
    assert game.solved and game.scores == [10]


def test_attempts_run_out():
    game = begin(attempts=3)
    for guess in ("4567", "4576", "4657"):
        enter(game, guess)
    assert game.ending == "attempts" and game.scores == [0]
    assert enter_nothing(game)


def enter_nothing(game):
    for digit in "0123":
        game.type(digit)
    game.enter()
    game.hint()
    game.give_up()
    return game.state == OVER and not game.typed and not game.take_events()[
        1:]


def test_giving_up():
    game = begin()
    game.give_up()
    assert game.state == OVER and not game.solved


# ---- hints ---------------------------------------------------------------
@pytest.mark.parametrize("length, repeats", [(4, False), (6, False),
                                             (5, True), (4, True)])
def test_hints_are_true_and_never_tell_all(length, repeats):
    for seed in range(100):
        game = begin("", seed, length=length, repeats=repeats)
        for _ in range(12):
            game.hint()
        told = game.told
        assert len(told) == len(set(told))
        for text in told:
            assert (text[1] in game.code) == (text[0] == "+")
        inside = [text for text in told if text[0] == "+"]
        assert len(inside) == len(set(game.code)) - 1
        assert [e[0] for e in game.take_events()][-1] == "no more hints"


def test_a_hint_costs_points():
    game = begin()
    game.hint()
    enter(game, "0123")
    assert game.scores == [100 - HINT_COST]
    game = begin(attempts=1)
    game.hint()
    enter(game, "0123")
    assert game.scores == [5]            # a solved code is worth something


def test_the_first_hint_is_about_a_digit_in_use():
    game = begin()
    enter(game, "0127")
    game.hint()
    assert game.told == ["-7"]


def test_hints_can_be_off():
    game = begin(hints=False)
    game.hint()
    assert not game.told


# ---- what is still possible ----------------------------------------------
def test_possible_codes():
    game = begin()
    assert game.possible() == 1680
    enter(game, "0132")
    left = game.possible()
    assert left == 6 and game.fits("0123") == 0
    assert game.fits("4567") == 1


@pytest.mark.parametrize("rules, most", [
    (Rules(), 10), (Rules(5, True), 10), (Rules(6, True), 12),
    (Rules(3, attempts=12, pool=6), 9)])
def test_logic_alone_finds_the_code(rules, most):
    """Somebody who always types a code that fits all the clues."""
    codes = all_codes(rules.length, rules.repeats, rules.pool)
    solved, runs = 0, 25
    for seed in range(runs):
        dice = random.Random(seed)
        game, left = Game(rules, seed), codes
        game.go_on()
        while game.state == PLAY:
            guess = dice.choice(left)
            for digit in guess:
                game.type(digit)
            game.enter()
            old = game.tries[-1]
            left = [code for code in left
                    if clue(code, guess) == (old.exact, old.misplaced)]
        solved += game.solved and len(game.tries) <= most
    assert solved >= runs - 1


# ---- two players ---------------------------------------------------------
def make(game, code):
    enter(game, code)
    return enter(game, code)


def test_a_match():
    game = Game(Rules(players=2), 1)
    assert game.state == SECRET and game.code == ""
    assert (game.maker, game.guesser) == (0, 1)
    assert make(game, "0246") == "ready" and game.code == "0246"
    game.go_on()
    enter(game, "0246")
    assert game.scores == [0, 100] and game.state == NEXT
    game.go_on()
    assert (game.maker, game.guesser) == (1, 0) and game.code == ""
    assert not game.tries and game.state == SECRET
    make(game, "1357")
    game.go_on()
    enter(game, "1356")
    enter(game, "1357")
    assert game.scores == [90, 100] and game.state == OVER
    assert game.winner() == 1


def test_a_secret_must_be_typed_twice_the_same():
    game = Game(Rules(players=2), 1)
    assert enter(game, "0246") == "once more"
    assert enter(game, "0247") == "not the same"
    assert game.state == SECRET and game.first == ""
    assert enter(game, "0011") == "refused" and game.typed == ""


def test_events_never_carry_the_secret():
    game = Game(Rules(players=2), 1)
    for digit in "0246":
        game.type(digit)
    game.rub_out()
    events = game.take_events()
    assert events[-1][1] == ""


# ---- time ----------------------------------------------------------------
def test_no_clock_without_a_timer():
    game = begin()
    pass_time(game, 1000)
    assert game.state == PLAY


def test_the_clock_waits_while_a_clue_is_told():
    game = begin(minutes=5)
    pass_time(game, QUIET)
    assert game.clock == pytest.approx(300, abs=0.03)
    pass_time(game, 10)
    assert game.clock == pytest.approx(290, abs=0.05)
    enter(game, "4567")
    pass_time(game, 5)
    assert game.clock == pytest.approx(290, abs=0.05)
    game.type("0")
    pass_time(game, 5)
    assert game.clock == pytest.approx(285, abs=0.05)


def test_the_time_runs_out():
    game = begin(minutes=3)
    game.type("0")
    pass_time(game, 180.1)
    assert game.ending == "time" and not game.solved
    assert [e[1] for e in game.take_events() if e[0] == "time"] == [
        60, 30, 10, 5, 4, 3, 2, 1]


# ---- saving --------------------------------------------------------------
def test_a_saved_game_comes_back():
    game = begin(minutes=5, repeats=True)
    enter(game, "4412")
    game.hint()
    game.type("3")
    pass_time(game, 3)
    data = json.loads(json.dumps(game.to_save()))
    again = Game.from_save(data)
    assert again.to_save() == game.to_save()
    assert again.tries == game.tries and again.code == "0123"
    assert "0123" not in json.dumps(data)


@pytest.mark.parametrize("change", [
    {"code": "99"}, {"code": 5}, {"tries": ["0123"]}, {"tries": None},
    {"tries": ["01"]}, {"rules": {}}, {"rules": {"length": "4"}},
    {"rules": {"length": 40}}, {"state": "over"}, {"clock": "x"},
    {"scores": []}, {"told": 3}, {"number": None}])
def test_damaged_games_are_dropped(change):
    game = begin("0123", minutes=5)
    data = {**game.to_save(), **change}
    again = Game.from_save(data)
    if change == {"rules": {}}:          # the usual rules
        assert again.rules == Rules()
    else:
        assert again is None
    assert Game.from_save({}) is None


# ---- examples ------------------------------------------------------------
def test_examples():
    game = Examples()
    for number, (code, guess, _) in enumerate(EXAMPLES):
        assert game.number == number
        game.type(str(clue(code, guess)[0]))
        game.enter()
        assert game.state == PLAY        # the second number is missing
        game.type(str(clue(code, guess)[1]))
        game.enter()
        assert game.state == NEXT
        game.go_on()
    assert game.state == OVER and game.right == len(EXAMPLES)


def test_ready_waits():
    game = Game(Rules(minutes=5), 1)
    game.type("1")
    pass_time(game, 50)
    assert game.state == READY and game.clock == 300 and not game.typed
