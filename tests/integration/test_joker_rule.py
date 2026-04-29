"""Joker-rule integration tests — Game + Scorecard + scoring working together."""

from tests.integration._fakes import FixedRng, ScriptedDisplay
from yahtzee_li.dice import Dice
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


def test_joker_inactive_when_matching_upper_open_scores_zero() -> None:
    """Yahtzee scored at 50 but matching upper still open -> joker NOT active.

    The dice (all 4s) don't form a real full house, so the score is 0 — and
    the player must zero out a category instead of getting the fixed 25.
    """
    game, player = _make_game([Category.FULL_HOUSE], face=4)
    player.scorecard.fill(Category.YAHTZEE, 50)
    # FOURS deliberately left open

    game._play_turn(player)

    assert player.scorecard.scores[Category.FULL_HOUSE] == 0


def test_joker_inactive_when_yahtzee_zeroed_out() -> None:
    """A zeroed-out Yahtzee category does not enable the joker rule."""
    game, player = _make_game([Category.FULL_HOUSE], face=3)
    player.scorecard.fill(Category.YAHTZEE, 0)
    player.scorecard.fill(Category.THREES, 15)

    game._play_turn(player)

    assert player.scorecard.scores[Category.FULL_HOUSE] == 0


def test_joker_chance_uses_real_score_not_fixed() -> None:
    """Even with the joker rule active, Chance still scores the dice sum."""
    game, player = _make_game([Category.CHANCE], face=6)
    player.scorecard.fill(Category.YAHTZEE, 50)
    player.scorecard.fill(Category.SIXES, 30)

    game._play_turn(player)

    assert player.scorecard.scores[Category.CHANCE] == 30
