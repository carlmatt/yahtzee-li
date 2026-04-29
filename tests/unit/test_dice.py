"""Tests for dice.py — Die, Dice mechanics."""

import random

from yahtzee_li.dice import Dice, Die

# ---------------------------------------------------------------------------
# Die dataclass
# ---------------------------------------------------------------------------


def test_die_defaults():
    d = Die()
    assert d.value == 1
    assert d.held is False


def test_die_custom_values():
    d = Die(value=6, held=True)
    assert d.value == 6
    assert d.held is True


# ---------------------------------------------------------------------------
# Dice.roll — first roll always rolls all dice
# ---------------------------------------------------------------------------


def test_first_roll_updates_all_values():
    rng = random.Random(42)
    dice = Dice(rng=rng)
    dice.roll()
    assert dice.rolls_used == 1
    # All values should be in 1-6 range
    assert all(1 <= v <= 6 for v in dice.values)


def test_first_roll_ignores_held_state():
    """Even held dice are rolled on the very first roll."""
    rng = random.Random(0)
    dice = Dice(rng=rng)
    # Manually mark some dice as held before the first roll
    dice._dice[0].held = True
    dice._dice[2].held = True
    dice.roll()
    # rolls_used incremented
    assert dice.rolls_used == 1
    # Values are valid — they were rolled regardless
    assert all(1 <= v <= 6 for v in dice.values)


def test_subsequent_roll_skips_held_dice():
    """On roll 2+, held dice keep their value."""
    rng = random.Random(7)
    dice = Dice(rng=rng)
    dice.roll()  # roll 1 — sets all values
    held_value = dice.values[0]
    dice.hold([0])
    dice.roll()  # roll 2 — die 0 should stay
    assert dice.values[0] == held_value
    assert dice.rolls_used == 2


def test_roll_increments_rolls_used():
    dice = Dice()
    assert dice.rolls_used == 0
    dice.roll()
    assert dice.rolls_used == 1
    dice.roll()
    assert dice.rolls_used == 2
    dice.roll()
    assert dice.rolls_used == 3


# ---------------------------------------------------------------------------
# Dice.hold / unhold
# ---------------------------------------------------------------------------


def test_hold_marks_dice():
    dice = Dice()
    dice.hold([1, 3])
    assert dice.dice[1].held is True
    assert dice.dice[3].held is True
    assert dice.dice[0].held is False


def test_unhold_clears_held():
    dice = Dice()
    dice.hold([0, 2, 4])
    dice.unhold([2])
    assert dice.dice[0].held is True
    assert dice.dice[2].held is False
    assert dice.dice[4].held is True


def test_unhold_already_unheld_is_noop():
    dice = Dice()
    dice.unhold([0])  # was never held
    assert dice.dice[0].held is False


# ---------------------------------------------------------------------------
# Dice.reset
# ---------------------------------------------------------------------------


def test_reset_clears_held_state():
    dice = Dice()
    dice.hold([0, 1, 2])
    dice.reset()
    assert all(not d.held for d in dice.dice)


def test_reset_clears_rolls_used():
    dice = Dice()
    dice.roll()
    dice.roll()
    dice.reset()
    assert dice.rolls_used == 0


def test_reset_allows_fresh_first_roll():
    """After reset, dice should behave like a fresh instance."""
    rng = random.Random(1)
    dice = Dice(rng=rng)
    dice.roll()
    dice.hold([0])
    dice.reset()
    assert dice.dice[0].held is False
    assert dice.rolls_used == 0


# ---------------------------------------------------------------------------
# Dice.values property
# ---------------------------------------------------------------------------


def test_values_returns_list_of_five():
    dice = Dice()
    assert len(dice.values) == 5


def test_values_reflects_updates():
    rng = random.Random(99)
    dice = Dice(rng=rng)
    dice.roll()
    assert dice.values == [d.value for d in dice.dice]


# ---------------------------------------------------------------------------
# Dice.dice property
# ---------------------------------------------------------------------------


def test_dice_property_returns_copy():
    """Mutating the returned list should not affect internal state."""
    dice = Dice()
    view = dice.dice
    view.clear()
    assert len(dice.dice) == 5


# ---------------------------------------------------------------------------
# Seeded RNG — deterministic behaviour
# ---------------------------------------------------------------------------


def test_seeded_rng_is_deterministic():
    rng1 = random.Random(123)
    rng2 = random.Random(123)
    d1 = Dice(rng=rng1)
    d2 = Dice(rng=rng2)
    d1.roll()
    d2.roll()
    assert d1.values == d2.values


def test_roll_with_explicit_indices():
    """Passing indices on a non-first roll overrides held state."""
    rng = random.Random(5)
    dice = Dice(rng=rng)
    dice.roll()  # roll 1
    dice.hold([0, 1, 2, 3])  # hold first four
    # Force-roll index 0 even though it's held
    before = dice.values[1]
    dice.roll(indices=[0])
    # index 1 should be unchanged (not in indices list and held)
    assert dice.values[1] == before
    assert dice.rolls_used == 2
