"""Tests for scorecard.py — Scorecard model, bonuses, and totals."""

import pytest

from yahtzee_li.scorecard import Scorecard, ScorecardFillError
from yahtzee_li.scoring import Category

# ---------------------------------------------------------------------------
# fill / is_filled
# ---------------------------------------------------------------------------


def test_fill_records_score():
    sc = Scorecard()
    sc.fill(Category.ONES, 3)
    assert sc.scores[Category.ONES] == 3


def test_fill_zero_is_valid():
    sc = Scorecard()
    sc.fill(Category.YAHTZEE, 0)
    assert sc.scores[Category.YAHTZEE] == 0


def test_fill_already_filled_raises():
    sc = Scorecard()
    sc.fill(Category.TWOS, 4)
    with pytest.raises(ScorecardFillError):
        sc.fill(Category.TWOS, 6)


def test_is_filled_false_before_fill():
    sc = Scorecard()
    assert sc.is_filled(Category.CHANCE) is False


def test_is_filled_true_after_fill():
    sc = Scorecard()
    sc.fill(Category.CHANCE, 20)
    assert sc.is_filled(Category.CHANCE) is True


# ---------------------------------------------------------------------------
# available_categories
# ---------------------------------------------------------------------------


def test_available_categories_all_available_initially():
    sc = Scorecard()
    available = sc.available_categories()
    assert len(available) == 13


def test_available_categories_decreases_after_fill():
    sc = Scorecard()
    sc.fill(Category.ONES, 2)
    available = sc.available_categories()
    assert len(available) == 12
    assert Category.ONES not in available


def test_available_categories_canonical_order():
    sc = Scorecard()
    sc.fill(Category.THREES, 9)
    available = sc.available_categories()
    # ONES and TWOS still there, THREES gone
    assert available[0] == Category.ONES
    assert available[1] == Category.TWOS
    assert Category.THREES not in available


# ---------------------------------------------------------------------------
# potential_scores
# ---------------------------------------------------------------------------


def test_potential_scores_returns_unfilled_only():
    sc = Scorecard()
    sc.fill(Category.ONES, 2)
    potentials = sc.potential_scores([1, 1, 2, 3, 4])
    assert Category.ONES not in potentials
    assert Category.TWOS in potentials


def test_potential_scores_values_are_ints():
    sc = Scorecard()
    potentials = sc.potential_scores([1, 2, 3, 4, 5])
    assert all(isinstance(v, int) for v in potentials.values())


# ---------------------------------------------------------------------------
# joker rule
# ---------------------------------------------------------------------------

UPPER = [
    Category.ONES,
    Category.TWOS,
    Category.THREES,
    Category.FOURS,
    Category.FIVES,
    Category.SIXES,
]


def test_not_joker_without_five_of_a_kind():
    sc = Scorecard()
    sc.fill(Category.YAHTZEE, 50)
    assert sc.is_joker([5, 5, 5, 5, 4]) is False


def test_not_joker_while_yahtzee_box_is_open():
    sc = Scorecard()
    assert sc.is_joker([5] * 5) is False
    assert sc.playable_categories([5] * 5) == sc.available_categories()


@pytest.mark.parametrize("yahtzee_score", [50, 0])
def test_joker_must_use_matching_upper_when_open(yahtzee_score):
    sc = Scorecard()
    sc.fill(Category.YAHTZEE, yahtzee_score)
    assert sc.potential_scores([5] * 5) == {Category.FIVES: 25}


@pytest.mark.parametrize("yahtzee_score", [50, 0])
def test_joker_scores_lower_section_when_matching_upper_filled(yahtzee_score):
    sc = Scorecard()
    sc.fill(Category.YAHTZEE, yahtzee_score)
    sc.fill(Category.FIVES, 15)
    assert sc.potential_scores([5] * 5) == {
        Category.THREE_OF_A_KIND: 25,
        Category.FOUR_OF_A_KIND: 25,
        Category.FULL_HOUSE: 25,
        Category.SMALL_STRAIGHT: 30,
        Category.LARGE_STRAIGHT: 40,
        Category.CHANCE: 25,
    }


def test_joker_zeroes_other_upper_when_lower_section_full():
    sc = Scorecard()
    for cat in sc.available_categories():
        if cat not in UPPER:
            sc.fill(cat, 0)
    sc.fill(Category.FIVES, 15)
    potentials = sc.potential_scores([5] * 5)
    assert potentials == {cat: 0 for cat in UPPER if cat is not Category.FIVES}


# ---------------------------------------------------------------------------
# upper_subtotal and upper_bonus
# ---------------------------------------------------------------------------


def test_upper_subtotal_sums_upper_only():
    sc = Scorecard()
    sc.fill(Category.ONES, 3)
    sc.fill(Category.TWOS, 6)
    sc.fill(Category.CHANCE, 20)  # lower — should be excluded
    assert sc.upper_subtotal() == 9


def test_upper_subtotal_zero_when_nothing_filled():
    assert Scorecard().upper_subtotal() == 0


def test_upper_bonus_triggers_at_63():
    sc = Scorecard()
    # 3x1 + 6x2 + 9x3 + 12x4 + 15x5 + 18x6 = 63
    sc.fill(Category.ONES, 3)
    sc.fill(Category.TWOS, 6)
    sc.fill(Category.THREES, 9)
    sc.fill(Category.FOURS, 12)
    sc.fill(Category.FIVES, 15)
    sc.fill(Category.SIXES, 18)
    assert sc.upper_subtotal() == 63
    assert sc.upper_bonus() == 35


def test_upper_bonus_triggers_above_63():
    sc = Scorecard()
    sc.fill(Category.SIXES, 30)  # 5x6 = 30, still < 63 alone
    sc.fill(Category.FIVES, 25)  # 5x5 = 25; total = 55
    sc.fill(Category.FOURS, 20)  # 5x4 = 20; total = 75 >= 63
    assert sc.upper_bonus() == 35


def test_upper_bonus_does_not_trigger_below_63():
    sc = Scorecard()
    sc.fill(Category.ONES, 3)
    sc.fill(Category.TWOS, 6)
    # subtotal = 9
    assert sc.upper_bonus() == 0


def test_upper_bonus_exactly_62_returns_zero():
    sc = Scorecard()
    sc.fill(Category.ONES, 3)
    sc.fill(Category.TWOS, 6)
    sc.fill(Category.THREES, 9)
    sc.fill(Category.FOURS, 12)
    sc.fill(Category.FIVES, 15)
    sc.fill(Category.SIXES, 17)  # 62, one short
    assert sc.upper_subtotal() == 62
    assert sc.upper_bonus() == 0


# ---------------------------------------------------------------------------
# lower_total
# ---------------------------------------------------------------------------


def test_lower_total_sums_lower_only():
    sc = Scorecard()
    sc.fill(Category.THREE_OF_A_KIND, 12)
    sc.fill(Category.FULL_HOUSE, 25)
    sc.fill(Category.ONES, 3)  # upper — excluded
    assert sc.lower_total() == 37


def test_lower_total_zero_when_nothing_filled():
    assert Scorecard().lower_total() == 0


# ---------------------------------------------------------------------------
# Yahtzee bonus
# ---------------------------------------------------------------------------


def test_yahtzee_bonus_count_starts_at_zero():
    assert Scorecard().yahtzee_bonus_count == 0


def test_add_yahtzee_bonus_increments():
    sc = Scorecard()
    sc.add_yahtzee_bonus()
    sc.add_yahtzee_bonus()
    assert sc.yahtzee_bonus_count == 2


def test_yahtzee_bonus_total():
    sc = Scorecard()
    sc.add_yahtzee_bonus()
    sc.add_yahtzee_bonus()
    sc.add_yahtzee_bonus()
    assert sc.yahtzee_bonus_total() == 300


def test_yahtzee_bonus_total_zero_when_no_bonus():
    assert Scorecard().yahtzee_bonus_total() == 0


# ---------------------------------------------------------------------------
# grand_total
# ---------------------------------------------------------------------------


def test_grand_total_combines_all_sections():
    sc = Scorecard()
    # Upper: 3+6+9+12+15+18 = 63 -> +35 bonus
    sc.fill(Category.ONES, 3)
    sc.fill(Category.TWOS, 6)
    sc.fill(Category.THREES, 9)
    sc.fill(Category.FOURS, 12)
    sc.fill(Category.FIVES, 15)
    sc.fill(Category.SIXES, 18)
    # Lower: 25 + 30 = 55
    sc.fill(Category.FULL_HOUSE, 25)
    sc.fill(Category.SMALL_STRAIGHT, 30)
    # Yahtzee bonus: 2 x 100 = 200
    sc.add_yahtzee_bonus()
    sc.add_yahtzee_bonus()
    # 63 + 35 + 55 + 200 = 353 (total)
    assert sc.grand_total() == 353


def test_grand_total_zero_for_empty_scorecard():
    assert Scorecard().grand_total() == 0


# ---------------------------------------------------------------------------
# is_complete
# ---------------------------------------------------------------------------


def test_is_complete_false_when_empty():
    assert Scorecard().is_complete() is False


def test_is_complete_false_with_some_filled():
    sc = Scorecard()
    sc.fill(Category.ONES, 3)
    assert sc.is_complete() is False


def test_is_complete_true_when_all_filled():
    sc = Scorecard()
    for cat in Category:
        sc.fill(cat, 0)
    assert sc.is_complete() is True


def test_is_complete_requires_all_13():
    sc = Scorecard()
    cats = list(Category)
    for cat in cats[:-1]:  # fill 12 of 13
        sc.fill(cat, 0)
    assert sc.is_complete() is False
    sc.fill(cats[-1], 0)
    assert sc.is_complete() is True


# ---------------------------------------------------------------------------
# reset
# ---------------------------------------------------------------------------


def test_reset_clears_all_scores():
    sc = Scorecard()
    sc.fill(Category.CHANCE, 20)
    sc.fill(Category.ONES, 5)
    sc.reset()
    assert all(v is None for v in sc.scores.values())


def test_reset_clears_yahtzee_bonus_count():
    sc = Scorecard()
    sc.fill(Category.YAHTZEE, 50)
    sc.add_yahtzee_bonus()
    sc.reset()
    assert sc.yahtzee_bonus_count == 0


def test_reset_allows_refilling():
    sc = Scorecard()
    sc.fill(Category.CHANCE, 20)
    sc.reset()
    sc.fill(Category.CHANCE, 15)
    assert sc.scores[Category.CHANCE] == 15
