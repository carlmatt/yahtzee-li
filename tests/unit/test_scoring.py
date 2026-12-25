"""Tests for scoring.py — all scoring functions and compute_score dispatch."""

import pytest

from yahtzee_li.scoring import (
    Category,
    compute_score,
    score_chance,
    score_four_of_a_kind,
    score_full_house,
    score_large_straight,
    score_small_straight,
    score_three_of_a_kind,
    score_upper,
    score_yahtzee,
)

# ---------------------------------------------------------------------------
# score_upper
# ---------------------------------------------------------------------------


def test_score_upper_sums_matching_face():
    assert score_upper([1, 1, 2, 3, 1], 1) == 3


def test_score_upper_no_match_returns_zero():
    assert score_upper([2, 3, 4, 5, 6], 1) == 0


def test_score_upper_all_match():
    assert score_upper([6, 6, 6, 6, 6], 6) == 30


def test_score_upper_partial_match():
    assert score_upper([3, 3, 1, 2, 4], 3) == 6


# ---------------------------------------------------------------------------
# score_three_of_a_kind
# ---------------------------------------------------------------------------


def test_three_of_a_kind_qualifies():
    assert score_three_of_a_kind([3, 3, 3, 1, 2]) == 12


def test_three_of_a_kind_five_of_a_kind_qualifies():
    assert score_three_of_a_kind([5, 5, 5, 5, 5]) == 25


def test_three_of_a_kind_four_identical_qualifies():
    assert score_three_of_a_kind([4, 4, 4, 4, 2]) == 18


def test_three_of_a_kind_no_three_returns_zero():
    assert score_three_of_a_kind([1, 2, 3, 4, 5]) == 0


def test_three_of_a_kind_pair_only_returns_zero():
    assert score_three_of_a_kind([2, 2, 3, 4, 5]) == 0


# ---------------------------------------------------------------------------
# score_four_of_a_kind
# ---------------------------------------------------------------------------


def test_four_of_a_kind_qualifies():
    assert score_four_of_a_kind([6, 6, 6, 6, 2]) == 26


def test_four_of_a_kind_five_identical_qualifies():
    assert score_four_of_a_kind([3, 3, 3, 3, 3]) == 15


def test_four_of_a_kind_three_identical_returns_zero():
    assert score_four_of_a_kind([5, 5, 5, 1, 2]) == 0


def test_four_of_a_kind_all_different_returns_zero():
    assert score_four_of_a_kind([1, 2, 3, 4, 5]) == 0


# ---------------------------------------------------------------------------
# score_full_house
# ---------------------------------------------------------------------------


def test_full_house_valid():
    assert score_full_house([2, 2, 3, 3, 3]) == 25


def test_full_house_valid_reversed():
    assert score_full_house([4, 4, 4, 5, 5]) == 25


def test_full_house_yahtzee_not_counted():
    """Five-of-a-kind is NOT a full house (joker rule handled in game logic)."""
    assert score_full_house([1, 1, 1, 1, 1]) == 0


def test_full_house_no_pair_returns_zero():
    assert score_full_house([1, 2, 3, 3, 3]) == 0


def test_full_house_all_different_returns_zero():
    assert score_full_house([1, 2, 3, 4, 5]) == 0


# ---------------------------------------------------------------------------
# score_small_straight
# ---------------------------------------------------------------------------


def test_small_straight_1234():
    assert score_small_straight([1, 2, 3, 4, 6]) == 30


def test_small_straight_2345():
    assert score_small_straight([2, 3, 4, 5, 2]) == 30


def test_small_straight_3456():
    assert score_small_straight([3, 4, 5, 6, 6]) == 30


def test_small_straight_with_duplicate_in_sequence():
    assert score_small_straight([1, 2, 3, 3, 4]) == 30


def test_small_straight_no_sequence_returns_zero():
    assert score_small_straight([1, 2, 4, 5, 6]) == 0


def test_small_straight_accepts_large_straight_12345():
    """A large straight contains a small straight, so it scores 30."""
    assert score_small_straight([1, 2, 3, 4, 5]) == 30


def test_small_straight_accepts_large_straight_23456():
    """A large straight (2-6) contains a small straight, so it scores 30."""
    assert score_small_straight([2, 3, 4, 5, 6]) == 30


# ---------------------------------------------------------------------------
# score_large_straight
# ---------------------------------------------------------------------------


def test_large_straight_12345():
    assert score_large_straight([1, 2, 3, 4, 5]) == 40


def test_large_straight_23456():
    assert score_large_straight([2, 3, 4, 5, 6]) == 40


def test_large_straight_duplicate_returns_zero():
    assert score_large_straight([1, 2, 3, 4, 4]) == 0


def test_large_straight_small_straight_returns_zero():
    assert score_large_straight([1, 2, 3, 4, 6]) == 0


# ---------------------------------------------------------------------------
# score_yahtzee
# ---------------------------------------------------------------------------


def test_yahtzee_all_same():
    assert score_yahtzee([4, 4, 4, 4, 4]) == 50


def test_yahtzee_one_different_returns_zero():
    assert score_yahtzee([4, 4, 4, 4, 5]) == 0


def test_yahtzee_all_different_returns_zero():
    assert score_yahtzee([1, 2, 3, 4, 5]) == 0


# ---------------------------------------------------------------------------
# score_chance
# ---------------------------------------------------------------------------


def test_chance_sums_all():
    assert score_chance([1, 2, 3, 4, 5]) == 15


def test_chance_all_sixes():
    assert score_chance([6, 6, 6, 6, 6]) == 30


def test_chance_all_ones():
    assert score_chance([1, 1, 1, 1, 1]) == 5


# ---------------------------------------------------------------------------
# compute_score dispatch
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "category, values, expected",
    [
        (Category.ONES, [1, 1, 2, 3, 4], 2),
        (Category.TWOS, [2, 2, 2, 3, 4], 6),
        (Category.THREES, [3, 3, 3, 3, 1], 12),
        (Category.FOURS, [4, 4, 1, 2, 3], 8),
        (Category.FIVES, [5, 5, 5, 5, 5], 25),
        (Category.SIXES, [6, 1, 2, 3, 4], 6),
        (Category.THREE_OF_A_KIND, [2, 2, 2, 3, 4], 13),
        (Category.THREE_OF_A_KIND, [1, 2, 3, 4, 5], 0),
        (Category.FOUR_OF_A_KIND, [5, 5, 5, 5, 1], 21),
        (Category.FOUR_OF_A_KIND, [1, 2, 3, 4, 5], 0),
        (Category.FULL_HOUSE, [1, 1, 2, 2, 2], 25),
        (Category.FULL_HOUSE, [1, 2, 3, 4, 5], 0),
        (Category.SMALL_STRAIGHT, [1, 2, 3, 4, 6], 30),
        (Category.SMALL_STRAIGHT, [1, 1, 2, 3, 6], 0),
        (Category.LARGE_STRAIGHT, [1, 2, 3, 4, 5], 40),
        (Category.LARGE_STRAIGHT, [1, 2, 3, 4, 6], 0),
        (Category.YAHTZEE, [3, 3, 3, 3, 3], 50),
        (Category.YAHTZEE, [1, 2, 3, 4, 5], 0),
        (Category.CHANCE, [1, 2, 3, 4, 5], 15),
        (Category.CHANCE, [6, 6, 6, 6, 6], 30),
    ],
)
def test_compute_score_dispatch(category, values, expected):
    assert compute_score(category, values) == expected
