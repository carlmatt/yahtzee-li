"""Pure scoring functions for all Yahtzee categories."""

from collections import Counter
from collections.abc import Callable
from enum import Enum, auto


class Category(Enum):
    """All 13 standard Yahtzee scoring categories."""

    ONES = auto()
    TWOS = auto()
    THREES = auto()
    FOURS = auto()
    FIVES = auto()
    SIXES = auto()
    THREE_OF_A_KIND = auto()
    FOUR_OF_A_KIND = auto()
    FULL_HOUSE = auto()
    SMALL_STRAIGHT = auto()
    LARGE_STRAIGHT = auto()
    YAHTZEE = auto()
    CHANCE = auto()


UPPER_CATEGORIES: tuple[Category, ...] = (
    Category.ONES,
    Category.TWOS,
    Category.THREES,
    Category.FOURS,
    Category.FIVES,
    Category.SIXES,
)

LOWER_CATEGORIES: tuple[Category, ...] = (
    Category.THREE_OF_A_KIND,
    Category.FOUR_OF_A_KIND,
    Category.FULL_HOUSE,
    Category.SMALL_STRAIGHT,
    Category.LARGE_STRAIGHT,
    Category.YAHTZEE,
    Category.CHANCE,
)

# Mapping from upper-section categories to their face value
_UPPER_FACE: dict[Category, int] = {
    Category.ONES: 1,
    Category.TWOS: 2,
    Category.THREES: 3,
    Category.FOURS: 4,
    Category.FIVES: 5,
    Category.SIXES: 6,
}

_FACE_TO_UPPER: dict[int, Category] = {face: cat for cat, face in _UPPER_FACE.items()}

# Joker rule: these score their fixed value even though the dice don't qualify.
_JOKER_FIXED_SCORES: dict[Category, int] = {
    Category.FULL_HOUSE: 25,
    Category.SMALL_STRAIGHT: 30,
    Category.LARGE_STRAIGHT: 40,
}

# ------------------------------------------------------------------
# Upper section
# ------------------------------------------------------------------


def upper_category(face: int) -> Category:
    """Return the upper-section category matching *face* (1-6)."""
    return _FACE_TO_UPPER[face]


def score_upper(values: list[int], face: int) -> int:
    """Sum of all dice showing *face*.

    Parameters
    ----------
    values : list[int]
        The current dice values (length 5, each 1-6).
    face : int
        The pip value to sum (1-6).

    Returns
    -------
    int
        Sum of matching dice.
    """
    return sum(v for v in values if v == face)


# ------------------------------------------------------------------
# Lower section
# ------------------------------------------------------------------


def score_three_of_a_kind(values: list[int]) -> int:
    """Sum of all dice if at least 3 are the same, else 0.

    Parameters
    ----------
    values : list[int]
        The current dice values.

    Returns
    -------
    int
        Sum of all dice, or 0 if condition is not met.
    """
    counts = Counter(values)
    if any(c >= 3 for c in counts.values()):
        return sum(values)
    return 0


def score_four_of_a_kind(values: list[int]) -> int:
    """Sum of all dice if at least 4 are the same, else 0.

    Parameters
    ----------
    values : list[int]
        The current dice values.

    Returns
    -------
    int
        Sum of all dice, or 0 if condition is not met.
    """
    counts = Counter(values)
    if any(c >= 4 for c in counts.values()):
        return sum(values)
    return 0


def score_full_house(values: list[int]) -> int:
    """25 points for a 3-of-a-kind and a pair, else 0.

    A Yahtzee (five-of-a-kind) does not count as a full house unless
    the joker rule is active (handled in game logic).

    Parameters
    ----------
    values : list[int]
        The current dice values.

    Returns
    -------
    int
        25 or 0.
    """
    counts = sorted(Counter(values).values())
    if counts == [2, 3]:
        return 25
    return 0


def score_small_straight(values: list[int]) -> int:
    """30 points if at least 4 sequential values are present, else 0.

    A Large Straight contains 4 sequential values, so it also qualifies.

    Parameters
    ----------
    values : list[int]
        The current dice values.

    Returns
    -------
    int
        30 or 0.
    """
    unique = set(values)
    sequences = ({1, 2, 3, 4}, {2, 3, 4, 5}, {3, 4, 5, 6})
    if any(seq.issubset(unique) for seq in sequences):
        return 30
    return 0


def score_large_straight(values: list[int]) -> int:
    """40 points if all 5 values are sequential, else 0.

    Parameters
    ----------
    values : list[int]
        The current dice values.

    Returns
    -------
    int
        40 or 0.
    """
    unique = set(values)
    if unique in ({1, 2, 3, 4, 5}, {2, 3, 4, 5, 6}):
        return 40
    return 0


def score_yahtzee(values: list[int]) -> int:
    """50 points if all 5 dice show the same value, else 0.

    Parameters
    ----------
    values : list[int]
        The current dice values.

    Returns
    -------
    int
        50 or 0.
    """
    if len(set(values)) == 1:
        return 50
    return 0


def score_chance(values: list[int]) -> int:
    """Sum of all dice with no conditions.

    Parameters
    ----------
    values : list[int]
        The current dice values.

    Returns
    -------
    int
        Sum of all dice.
    """
    return sum(values)


# ------------------------------------------------------------------
# Dispatch
# ------------------------------------------------------------------


def compute_score(category: Category, values: list[int], *, joker: bool = False) -> int:
    """Route *values* to the correct scoring function for *category*.

    Parameters
    ----------
    category : Category
        The category to score.
    values : list[int]
        The current dice values (length 5, each 1-6).
    joker : bool
        Whether the roll is a joker, which gives Full House and the
        straights their fixed values.

    Returns
    -------
    int
        The score for the given category and dice values.
    """
    if joker and category in _JOKER_FIXED_SCORES:
        return _JOKER_FIXED_SCORES[category]

    if category in _UPPER_FACE:
        return score_upper(values, _UPPER_FACE[category])

    dispatch: dict[Category, Callable[[list[int]], int]] = {
        Category.THREE_OF_A_KIND: score_three_of_a_kind,
        Category.FOUR_OF_A_KIND: score_four_of_a_kind,
        Category.FULL_HOUSE: score_full_house,
        Category.SMALL_STRAIGHT: score_small_straight,
        Category.LARGE_STRAIGHT: score_large_straight,
        Category.YAHTZEE: score_yahtzee,
        Category.CHANCE: score_chance,
    }
    return dispatch[category](values)
