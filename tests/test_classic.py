"""The original Mind Boggler, checked against its manual."""
import pygame
import pytest
from helpers import heard, make_app, run_for

import handheld
import main
import shell
from classic import LIVE, OVER, READY, Original, Rules, compare
from original import KIND


@pytest.mark.parametrize("code, guess, hits, sinks", (
    ("123", "452", 1, 0), ("123", "132", 2, 1), ("333", "003", 0, 1),
    ("123", "123", 0, 3), ("112", "211", 2, 1), ("90817", "78901", 5, 0)))
def test_the_examples_of_the_manual(code, guess, hits, sinks):
    if code == "90817":
        hits = 5 - sum(a == b for a, b in zip(code, guess))
        sinks = 5 - hits
    assert compare(code, guess) == (hits, sinks)


def loaded(code="123"):
    game = Original(Rules(len(code)))
    game.load(code)
    game.take_events()
    return game


def write(game, digits):
    for digit in digits:
        game.type(digit)


def test_a_code_has_digits_from_0_to_9_and_may_repeat():
    seen, twice = set(), 0
    for seed in range(300):
        game = Original(Rules(5), seed)
        game.compute()
        assert len(game.code) == 5
        seen |= set(game.code)
        twice += len(set(game.code)) < 5
    assert seen == set("0123456789") and twice > 100


def test_there_is_no_limit_of_guesses():
    game = loaded()
    for _ in range(100):
        write(game, "456")
        game.equals()
    assert game.state == LIVE and len(game.tries) == 100
    write(game, "123")
    game.equals()
    assert game.state == OVER and game.solved


def test_a_guess_needs_all_digits_and_can_be_cleared():
    game = loaded()
    write(game, "12")
    game.equals()
    assert not game.tries and game.typed == "12"
    write(game, "34")
    assert game.typed == "123"
    game.rub_out()
    assert game.typed == "12"
    game.clear()
    assert game.typed == ""


def test_a_personal_code():
    game = Original()
    write(game, "77")
    game.personal_entry()
    assert game.state == READY
    game.type("1")
    game.personal_entry()
    assert (game.state, game.code, game.typed) == (LIVE, "771", "")


def test_the_code_can_be_revealed():
    game = loaded()
    game.reveal()
    assert game.state == OVER and not game.solved


# ---- the app ---------------------------------------------------------------
@pytest.fixture
def app(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.start_original(seed=2)
    return app


def press(app, text, enter=True):
    for char in text:
        app.key(ord(char))
    if enter:
        app.key(pygame.K_RETURN)
        run_for(app, 4)


def test_play_starts_the_original_unless_another_kind_is_chosen(tmp_path):
    app = make_app(tmp_path)
    app.welcoming = False
    app.key(pygame.K_RETURN)
    assert app.original and app.game.rules == Rules()
    app.leave_game()
    app.chosen[KIND] = list(main.App.KINDS)[1]
    app.actions()["Play"]()
    assert app.original is None and app.HINT == main.App.HINT


@pytest.mark.parametrize("length", (3, 4, 5))
def test_a_whole_game(app, length):
    app.chosen[handheld.LENGTH] = str(length)
    app.start_original()
    app.key(pygame.K_RETURN)
    app.game.code = "10987"[:length]
    press(app, "01234"[:length])
    assert "2 hits, 0 sinks." in app.spoken[-1]
    assert heard(app, "clue")[-1][2:] == (0, 2)
    app.key(pygame.K_UP)
    app.key(ord("a"))
    app.key(ord("s"))
    assert app.spoken[-1] == "Guess 2. Nothing typed."
    app.draw()
    press(app, app.game.code)
    assert "You found it!" in app.spoken[-1]
    assert "2 guesses. A new best result!" in app.spoken[-1]
    app.draw()
    app.key(pygame.K_RETURN)
    assert app.page == "Main menu"
    assert app.records == {f"original {length}": 2}


def test_the_best_result_has_the_fewest_guesses(app):
    app.records["original 3"] = 1
    app.key(pygame.K_RETURN)
    app.game.code = "123"
    press(app, "456")
    press(app, "123")
    assert "best" not in app.spoken[-1] and app.records["original 3"] == 1


def test_a_code_for_another_player_is_not_spoken(app):
    said = len(app.spoken)
    press(app, "904", enter=False)
    assert app.spoken[said:] == ["1 typed", "2 typed", "3 typed"]
    app.key(pygame.K_RETURN)
    assert app.game.state == READY and "Press P" in app.spoken[-1]
    app.key(pygame.K_p)
    assert app.game.code == "904"
    press(app, "904")
    assert not app.records


def test_backspace_delete_and_reveal(app):
    app.key(pygame.K_RETURN)
    press(app, "12", enter=False)
    app.key(pygame.K_BACKSPACE)
    assert app.game.typed == "1" and app.spoken[-1] == "2 gone"
    app.key(pygame.K_DELETE)
    assert app.game.typed == ""
    app.key(pygame.K_r)
    run_for(app, 2)
    assert "The code was" in app.spoken[-1]


def test_a_saved_new_game_is_kept(app):
    app.leave_game()
    app.start(main.Rules(), "Beginner code. ", "beginner")
    app.game.go_on()
    app.key(pygame.K_h)
    app.leave_game()
    assert main.SAVED in app.page_items()
    app.start_original()
    app.key(pygame.K_RETURN)
    app.key(pygame.K_ESCAPE)
    app.leave_game()
    app.actions()[main.SAVED]()
    assert app.original is None and app.game.told


def test_the_menu_and_starting_again(app):
    app.key(pygame.K_RETURN)
    app.key(pygame.K_ESCAPE)
    assert app.page == "Game menu"
    app.actions()["Give up and hear the code"]()
    run_for(app, 2)
    assert "The code was" in app.spoken[-1] and app.game.state == OVER
    app.key(pygame.K_ESCAPE)
    app.actions()[main.App.AGAIN[0]]()
    assert app.original and app.game.state == READY


def test_with_the_added_sounds_off_it_is_silent_like_the_handheld(app):
    app.chosen[shell.INDICATORS] = "off"
    made, really = set(), app.sound
    app.sound = lambda name, *a, **k: made.add(name) or really(name, *a, **k)
    said = len(app.spoken)
    app.key(pygame.K_RETURN)
    press(app, "123")
    app.key(pygame.K_r)
    run_for(app, 2)
    assert not made and len(app.spoken) == said


def test_every_lesson_plays(app):
    app.leave_game()
    app.open_page(shell.LEARN)
    for item in app.learn_items():
        app.play_item(item)
