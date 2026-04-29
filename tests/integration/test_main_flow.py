"""End-to-end integration tests that drive ``main()`` with a scripted Display."""

from unittest.mock import patch

from tests.integration._fakes import ScriptedDisplay
from yahtzee_li.main import main
from yahtzee_li.scoring import Category

ALL_CATEGORIES_IN_ORDER: list[Category] = [
    Category.ONES,
    Category.TWOS,
    Category.THREES,
    Category.FOURS,
    Category.FIVES,
    Category.SIXES,
    Category.THREE_OF_A_KIND,
    Category.FOUR_OF_A_KIND,
    Category.FULL_HOUSE,
    Category.SMALL_STRAIGHT,
    Category.LARGE_STRAIGHT,
    Category.YAHTZEE,
    Category.CHANCE,
]


def _run_main_with(display: ScriptedDisplay) -> None:
    with patch("yahtzee_li.main.Display", return_value=display):
        main()


def test_main_runs_full_game_and_says_farewell() -> None:
    display = ScriptedDisplay(
        player_count=1,
        player_names=["Solo"],
        category_choices=ALL_CATEGORIES_IN_ORDER.copy(),
        play_again_answers=[False],
    )

    _run_main_with(display)

    assert display.welcome_calls == 1
    assert display.final_scoreboard_calls == 1
    assert display.winner_calls == 1
    assert display.farewell_calls == 1
    assert len(display.score_records) == 13


def test_main_play_again_keeps_same_players_and_resets_scorecards() -> None:
    """Two consecutive games with the same player; scorecard should reset between them."""
    display = ScriptedDisplay(
        player_count=1,
        player_names=["Solo"],
        category_choices=ALL_CATEGORIES_IN_ORDER * 2,
        play_again_answers=[True, False],
        keep_players_answers=[True],
    )

    _run_main_with(display)

    assert display.final_scoreboard_calls == 2
    assert display.winner_calls == 2
    assert len(display.score_records) == 26


def test_main_play_again_with_new_players_changes_roster() -> None:
    display = ScriptedDisplay(
        player_count_sequence=[1, 2],
        player_names_sequence=[["Alice"], ["Bob", "Carol"]],
        category_choices=ALL_CATEGORIES_IN_ORDER * 3,
        play_again_answers=[True, False],
        keep_players_answers=[False],
    )

    _run_main_with(display)

    names_seen = {name for name, _cat, _score in display.score_records}
    assert names_seen == {"Alice", "Bob", "Carol"}
    # Game 1 = 13 records, Game 2 = 26 records (2 players)
    assert len(display.score_records) == 39


def test_main_keyboard_interrupt_during_setup_still_says_farewell() -> None:
    display = ScriptedDisplay(player_count=1, player_names=["Solo"])

    def boom() -> int:
        raise KeyboardInterrupt

    display.prompt_player_count = boom  # type: ignore[method-assign]

    _run_main_with(display)

    assert display.farewell_calls == 1
