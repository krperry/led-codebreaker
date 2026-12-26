"""Keys, sounds and words of LED Codebreaker."""
import pygame
import pytest
from helpers import heard, make_app, run_for

import main
from game import (EXAMPLES, NEXT, OVER, PLAY, READY, SECRET, Rules, clue)


@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    return app


def press(app, *keys):
    for key in keys:
        app.key(key)
        app.key_up(key)


def write(app, digits, enter=True):
    press(app, *(getattr(pygame, f"K_{digit}") for digit in digits))
    if enter:
        press(app, pygame.K_RETURN)
        run_for(app, 4)


def begin(app, code="0123", record="", **more):
    app.start(Rules(**more), "", record, 1)
    app.game.code = code
    press(app, pygame.K_RETURN)
    run_for(app, 0.5)


def menu(app, line):
    app.choice = app.page_items().index(line)
    press(app, pygame.K_RETURN)


def test_a_guess(app):
    begin(app)
    write(app, "0245")
    assert app.spoken[-1] == (
        "Attempt 1: 0 2 4 5. 1 exact, 1 misplaced. 9 left.")
    assert heard(app, "clue") == [("clue", "clue", 1, 1)]
    write(app, "4567")
    assert "None of them is in the code." in app.spoken[-1]


def test_typing(app):
    begin(app)
    write(app, "01", enter=False)
    assert app.spoken[-2:] == ["0", "1"]
    press(app, pygame.K_BACKSPACE)
    assert app.spoken[-1] == "1 gone" and app.game.typed == "0"
    press(app, pygame.K_s)
    assert app.spoken[-1] == "Attempt 1 of 10. Your guess so far: 0."
    press(app, pygame.K_BACKSPACE, pygame.K_BACKSPACE)
    assert app.spoken[-1] == app.message         # nothing left to take
    press(app, pygame.K_8)
    assert app.spoken[-1] == "Only digits from 0 to 7 are used."


def test_the_number_pad_types(app):
    begin(app)
    press(app, pygame.K_KP3)
    assert app.game.typed == "3"


def test_refused_guesses_say_why(app):
    begin(app)
    write(app, "01")
    assert app.spoken[-1] == (
        "A guess has 4 digits. You have 2. That costs no attempt.")
    write(app, "10")
    assert "no digit twice" in app.spoken[-1] and app.game.left == 10


def test_history(app):
    begin(app)
    press(app, pygame.K_UP)
    assert app.spoken[-1] == "No guesses yet."
    for guess in ("4567", "0245", "0213"):
        write(app, guess)
    first, second, third = (app.try_text(i) for i in range(3))
    for key, text in ((pygame.K_UP, third), (pygame.K_UP, second),
                      (pygame.K_UP, first), (pygame.K_UP, first),
                      (pygame.K_DOWN, second), (pygame.K_END, third),
                      (pygame.K_HOME, first)):
        press(app, key)
        assert app.spoken[-1] == text
        assert app.played[-1][:2] == ("clue", "clue")
    press(app, pygame.K_a)
    assert app.spoken[-1] == f"{first} {second} {third}"


def test_the_question_keys_change_nothing(app):
    begin(app)
    write(app, "4567")
    write(app, "01", enter=False)
    before = app.game.to_save()
    press(app, pygame.K_s, pygame.K_c, pygame.K_a, pygame.K_UP,
          pygame.K_DOWN, pygame.K_SPACE, pygame.K_f, pygame.K_F1)
    app.page = "game"
    assert app.game.to_save() == before


def test_the_secret_is_never_told(app):
    begin(app, "7060", repeats=True)
    for guess in ("1234", "0671", "7000"):
        write(app, guess)
    press(app, pygame.K_s, pygame.K_c, pygame.K_h, pygame.K_h, pygame.K_h,
          pygame.K_h, pygame.K_h, pygame.K_h, pygame.K_h, pygame.K_h,
          pygame.K_F1, pygame.K_F1)
    assert not any("7 0 6 0" in text or "7060" in text
                   for text in app.spoken)
    app.page = "game"
    write(app, "7060")
    assert "Solved! The code is 7 0 6 0. 4 attempts, 7 hints." \
        in app.spoken[-1]


def test_winning_keeps_a_record(app):
    begin(app, record="beginner")
    write(app, "0123")
    assert app.records["beginner"] == 100
    assert "100 points. A new high score!" in app.spoken[-1]
    press(app, pygame.K_RETURN)
    assert app.page == "Main menu"


def test_losing_tells_the_code(app):
    begin(app, attempts=2)
    write(app, "4567")
    assert app.spoken[-1].endswith("The last attempt!")
    assert heard(app, "last_attempt")
    write(app, "4576")
    assert "The code was 0 1 2 3." in app.spoken[-1]
    assert heard(app, "failed")


def test_giving_up_from_the_menu(app):
    begin(app)
    press(app, pygame.K_ESCAPE)
    menu(app, "Give up and hear the code")
    run_for(app, 2)
    assert app.page == "game" and app.game.state == OVER
    assert "You gave up. The code was 0 1 2 3." in app.spoken[-1]


# ---- the saved game ------------------------------------------------------
def test_a_game_goes_on_another_day(app, tmp_path):
    begin(app, record="beginner")
    write(app, "4567")
    write(app, "01", enter=False)
    press(app, pygame.K_ESCAPE)
    menu(app, "Leave the game")
    assert app.page == "Main menu" and app.page_items()[0] == main.SAVED
    again = make_app(tmp_path)
    again.welcoming = False
    again.show_page("Main menu")
    menu(again, main.SAVED)
    assert again.game.typed == "01" and len(again.game.tries) == 1
    assert "Attempt 2 of 10." in again.spoken[-1]
    write(again, "23")
    assert again.records["beginner"] == 90
    press(again, pygame.K_RETURN)
    assert main.SAVED not in again.page_items()


def test_a_game_without_a_guess_is_not_a_saved_game(app):
    begin(app)
    write(app, "01", enter=False)
    app.leave_game()
    assert main.SAVED not in app.page_items() and not app.saved_game()
    shell_save = {**main.Game(Rules(), 1).to_save(), "title": ""}
    main.shell.save(app.save_path, shell_save)       # as 1.0.0 left it
    app.show_page("Main menu")
    assert main.SAVED not in app.page_items()


def test_a_new_game_asks_before_the_saved_one_is_lost(app):
    begin(app)
    write(app, "4567")
    app.leave_game()
    app.set_option("Game type", main.EXTENDED)
    app.set_option("Extended game", "Expert code")
    menu(app, "Play")
    assert "lose the saved one" in app.spoken[-1]
    menu(app, "No")
    assert app.page == "Main menu" and app.saved_game()
    menu(app, "Play")
    menu(app, "Yes")
    assert app.page == "game" and app.game.rules.length == 5


def test_practice_leaves_the_saved_game_alone(app):
    begin(app)
    write(app, "4567")
    app.leave_game()
    app.actions()["Guided code"]()
    press(app, pygame.K_RETURN)
    app.leave_game()
    app.actions()["Read the clues"]()
    app.leave_game()
    assert app.saved_game()[0].code == "0123"


def test_a_damaged_save_is_ignored(app):
    app.save_path.write_text("{nonsense", encoding="utf-8")
    app.show_page("Main menu")
    assert main.SAVED not in app.page_items()


# ---- two players ---------------------------------------------------------
def test_a_match_keeps_its_secrets(app):
    app.actions()["Two players"]()
    shown = []
    really = app.panel.code
    app.panel.code = lambda surface, text, *more: (
        shown.append(text), really(surface, text, *more))
    surface = pygame.Surface((1200, 900))
    count, played = len(app.spoken), len(app.played)
    for digit in "0246":
        write(app, digit, enter=False)
        app.draw_board(surface)
    press(app, pygame.K_SPACE, pygame.K_s)
    assert app.spoken[count:] == ["1 typed", "2 typed", "3 typed",
                                  "4 typed", "4 digits typed.",
                                  "4 digits typed."]
    assert set(app.played[played:]) == {("keys", "key")}
    assert shown == ["*", "**", "***", "****"]
    assert not app.save_path.exists()
    press(app, pygame.K_RETURN)
    write(app, "0246")
    assert app.game.state == READY
    assert not any("0246" in text or "0 2 4 6" in text
                   for text in app.spoken)
    press(app, pygame.K_RETURN)
    app.draw_board(surface)
    assert shown[-2] == "????"
    write(app, "0246")
    assert app.game.state == NEXT and "Player 2: 100." in app.spoken[-1]
    press(app, pygame.K_RETURN)
    assert app.game.state == SECRET
    write(app, "1357")
    write(app, "1357")
    press(app, pygame.K_RETURN)
    write(app, "1357")
    assert "The match is a tie." in app.spoken[-1]


# ---- practice ------------------------------------------------------------
def test_read_the_clues(app):
    app.actions()["Read the clues"]()
    for number, (code, guess, _) in enumerate(EXAMPLES):
        write(app, "{}{}".format(*clue(code, guess)))
        assert app.spoken[-1].startswith("Right. ")
        press(app, pygame.K_RETURN)
        run_for(app, 2)
    assert app.spoken[-1].startswith("6 of 6 right.")


def test_help_with_logic(app):
    app.start(Rules(helped=True), seed=1)
    app.game.code = "0123"
    press(app, pygame.K_RETURN)
    write(app, "0132")
    assert app.spoken[-1].endswith("6 codes are still possible.")
    write(app, "4567", enter=False)
    press(app, pygame.K_f)
    assert app.spoken[-1].startswith("This cannot be the code. Look at "
                                     "attempt 1, 0 1 3 2.")
    for _ in range(4):
        press(app, pygame.K_BACKSPACE)
    write(app, "0123", enter=False)
    press(app, pygame.K_f)
    assert app.spoken[-1] == "This fits all the clues so far."


# ---- time and the rest ---------------------------------------------------
def test_the_clock_stops_in_the_menu(app):
    begin(app, minutes=5)
    write(app, "0", enter=False)
    run_for(app, 2)
    press(app, pygame.K_ESCAPE)
    left = app.game.clock
    run_for(app, 5)
    assert app.game.clock == left
    press(app, pygame.K_ESCAPE)
    write(app, "1", enter=False)
    assert app.game.typed == "01"
    press(app, pygame.K_s)
    assert "4 minutes 58 seconds left." in app.spoken[-1]


def test_the_time_is_up(app):
    begin(app, minutes=5)
    write(app, "0", enter=False)
    app.game.clock = 5.5
    run_for(app, 8)
    assert len(heard(app, "time_left")) == 5 and heard(app, "time_up")
    assert "The time is up. The code was 0 1 2 3." in app.spoken[-1]


def test_the_daily_code_is_the_same_for_all(app):
    app.actions()["Daily code"]()
    code = app.game.code
    app.actions()["Daily code"]()
    assert app.game.code == code


def test_custom_codes(app):
    app.chosen.update({"Digits in the code": "6", "Repeated digits": "on",
                       "Attempts": "15", "Timer": "3 minutes",
                       "Hints": "off"})
    app.actions()["Custom code"]()
    assert app.game.rules == Rules(6, True, 15, 3, False)
    press(app, pygame.K_RETURN, pygame.K_h)
    assert app.spoken[-1] == "Hints are turned off for this code."


def test_every_state_draws(app):
    surface = pygame.Surface((1200, 900))
    begin(app, "012345", length=6, attempts=15)
    dice = __import__("random").Random(1)
    while app.game.state == PLAY:
        write(app, "".join(dice.sample("01234567", 6)))
        app.draw_board(surface)
        press(app, pygame.K_UP)
        app.draw_board(surface)
    app.start_examples()
    app.draw_board(surface)
