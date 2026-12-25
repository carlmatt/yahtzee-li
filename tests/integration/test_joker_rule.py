"""Joker-rule integration tests — Game + Scorecard + scoring working together."""

import io
from unittest.mock import patch

import pytest
from rich.console import Console

from tests.integration._fakes import FixedRng, ScriptedDisplay
from yahtzee_li.dice import Dice
from yahtzee_li.display import Display
from yahtzee_li.game import Game
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category


def _make_game(category_choices: list[Category], face: int) -> tuple[Game, Player]:
    display = ScriptedDisplay(category_choices=category_choices, hold_choices=[None])
    player = Player(name="Joker")
    game = Game(players=[player], display=display)
    game._dice = Dice(rng=FixedRng(face))
    return game, player


def test_joker_full_house_uses_fixed_25() -> None:
    game, player = _make_game([Category.FULL_HOUSE], face=6)
    player.scorecard.fill(Category.YAHTZEE, 50)
    player.scorecard.fill(Category.SIXES, 30)

    game._play_turn(player)

    assert player.scorecard.scores[Category.FULL_HOUSE] == 25


def test_joker_small_straight_uses_fixed_30() -> None:
    game, player = _make_game([Category.SMALL_STRAIGHT], face=5)
    player.scorecard.fill(Category.YAHTZEE, 50)
    player.scorecard.fill(Category.FIVES, 25)

    game._play_turn(player)

    assert player.scorecard.scores[Category.SMALL_STRAIGHT] == 30


def test_joker_large_straight_uses_fixed_40() -> None:
    game, player = _make_game([Category.LARGE_STRAIGHT], face=4)
    player.scorecard.fill(Category.YAHTZEE, 50)
    player.scorecard.fill(Category.FOURS, 20)

    game._play_turn(player)

    assert player.scorecard.scores[Category.LARGE_STRAIGHT] == 40


def test_joker_applies_when_yahtzee_zeroed_out_but_gives_no_bonus() -> None:
    """A zeroed-out Yahtzee box enables the joker rule, but not the +100 bonus."""
    game, player = _make_game([Category.FULL_HOUSE], face=3)
    player.scorecard.fill(Category.YAHTZEE, 0)
    player.scorecard.fill(Category.THREES, 15)

    game._play_turn(player)

    assert player.scorecard.scores[Category.FULL_HOUSE] == 25
    assert player.scorecard.yahtzee_bonus_count == 0


@pytest.mark.parametrize("sixes_filled", [True, False])
def test_menu_score_matches_recorded_score(sixes_filled: bool) -> None:
    """With the real Display, option N in the menu records the score it showed."""
    player = Player(name="Joker")
    player.scorecard.fill(Category.YAHTZEE, 50)
    if sixes_filled:
        player.scorecard.fill(Category.SIXES, 30)
        choice, category, score = "5", Category.LARGE_STRAIGHT, 40
    else:
        choice, category, score = "1", Category.SIXES, 30

    display = Display()
    output = io.StringIO()
    display._console = Console(file=output, width=100)
    game = Game(players=[player], display=display)
    with patch.object(display._console, "input", return_value=choice):
        game._handle_scoring_phase(player, [6] * 5)

    menu_row = next(ln for ln in output.getvalue().splitlines() if ln.split()[:1] == [choice])
    assert menu_row.split()[-1] == str(score)
    assert player.scorecard.scores[category] == score


def test_joker_chance_uses_real_score_not_fixed() -> None:
    """Even with the joker rule active, Chance still scores the dice sum."""
    game, player = _make_game([Category.CHANCE], face=6)
    player.scorecard.fill(Category.YAHTZEE, 50)
    player.scorecard.fill(Category.SIXES, 30)

    game._play_turn(player)

    assert player.scorecard.scores[Category.CHANCE] == 30
