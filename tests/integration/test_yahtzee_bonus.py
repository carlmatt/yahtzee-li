"""Yahtzee-bonus integration tests — Game awards +100 per extra Yahtzee."""

from tests.integration._fakes import FixedRng, ScriptedDisplay
from yahtzee_li.dice import Dice
from yahtzee_li.game import Game
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category


def test_first_yahtzee_does_not_grant_bonus() -> None:
    display = ScriptedDisplay(category_choices=[Category.YAHTZEE], hold_choices=[None])
    player = Player(name="Y")
    game = Game(players=[player], display=display)
    game._dice = Dice(rng=FixedRng(2))

    game._play_turn(player)

    assert player.scorecard.scores[Category.YAHTZEE] == 50
    assert player.scorecard.yahtzee_bonus_count == 0
    assert display.yahtzee_bonus_events == []


def test_second_yahtzee_grants_bonus() -> None:
    display = ScriptedDisplay(category_choices=[Category.CHANCE], hold_choices=[None])
    player = Player(name="Y")
    player.scorecard.fill(Category.YAHTZEE, 50)
    game = Game(players=[player], display=display)
    game._dice = Dice(rng=FixedRng(6))

    game._play_turn(player)

    assert player.scorecard.yahtzee_bonus_count == 1
    assert display.yahtzee_bonus_events == [player]


def test_multiple_yahtzee_bonuses_accumulate() -> None:
    display = ScriptedDisplay(
        category_choices=[Category.CHANCE, Category.THREE_OF_A_KIND, Category.FOUR_OF_A_KIND],
        hold_choices=[None, None, None],
    )
    player = Player(name="Y")
    player.scorecard.fill(Category.YAHTZEE, 50)
    player.scorecard.fill(Category.SIXES, 30)
    game = Game(players=[player], display=display)
    game._dice = Dice(rng=FixedRng(6))

    for _ in range(3):
        game._play_turn(player)

    assert player.scorecard.yahtzee_bonus_count == 3
    assert player.scorecard.yahtzee_bonus_total() == 300
    assert len(display.yahtzee_bonus_events) == 3


def test_non_yahtzee_roll_does_not_grant_bonus_even_with_yahtzee_filled() -> None:
    display = ScriptedDisplay(category_choices=[Category.CHANCE], hold_choices=[None])
    player = Player(name="Y")
    player.scorecard.fill(Category.YAHTZEE, 50)
    game = Game(players=[player], display=display)
    # Dice cycle 1,2,3,4,5 — not five-of-a-kind
    game._dice = Dice(rng=FixedRng([1, 2, 3, 4, 5]))

    game._play_turn(player)

    assert player.scorecard.yahtzee_bonus_count == 0
    assert display.yahtzee_bonus_events == []
