"""Scorecard model with bonus logic and totals for yahtzee-li."""

from yahtzee_li.scoring import Category, compute_score

_UPPER_CATEGORIES: frozenset[Category] = frozenset(
    {
        Category.ONES,
        Category.TWOS,
        Category.THREES,
        Category.FOURS,
        Category.FIVES,
        Category.SIXES,
    }
)

_LOWER_CATEGORIES: frozenset[Category] = frozenset(
    {
        Category.THREE_OF_A_KIND,
        Category.FOUR_OF_A_KIND,
        Category.FULL_HOUSE,
        Category.SMALL_STRAIGHT,
        Category.LARGE_STRAIGHT,
        Category.YAHTZEE,
        Category.CHANCE,
    }
)

_ALL_CATEGORIES: list[Category] = [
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

UPPER_BONUS_THRESHOLD = 63
UPPER_BONUS_VALUE = 35
YAHTZEE_BONUS_VALUE = 100


class ScorecardFillError(Exception):
    """Raised when attempting to fill an already-filled category."""


class Scorecard:
    """Tracks scores and bonuses for a single player.

    Attributes
    ----------
    scores : dict[Category, int | None]
        None means the category is unfilled.
    yahtzee_bonus_count : int
        Number of additional Yahtzees scored after the first.
    """

    def __init__(self) -> None:
        self.scores: dict[Category, int | None] = {cat: None for cat in _ALL_CATEGORIES}
        self.yahtzee_bonus_count: int = 0

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def fill(self, category: Category, value: int) -> None:
        """Record *value* for *category*.

        Parameters
        ----------
        category : Category
            The category to fill.
        value : int
            The score to record (may be 0 for a zero-out).

        Raises
        ------
        ScorecardFillError
            If the category has already been filled.
        """
        if self.scores[category] is not None:
            raise ScorecardFillError(f"{category.name} is already filled.")
        self.scores[category] = value

    def add_yahtzee_bonus(self) -> None:
        """Increment the Yahtzee bonus counter by one."""
        self.yahtzee_bonus_count += 1

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def is_filled(self, category: Category) -> bool:
        """Return True if *category* already has a recorded score."""
        return self.scores[category] is not None

    def available_categories(self) -> list[Category]:
        """Return the list of unfilled categories in canonical order."""
        return [cat for cat in _ALL_CATEGORIES if self.scores[cat] is None]

    def potential_scores(self, values: list[int]) -> dict[Category, int]:
        """Compute potential scores for all unfilled categories.

        Parameters
        ----------
        values : list[int]
            Current dice values.

        Returns
        -------
        dict[Category, int]
            Mapping of unfilled category → score if selected now.
        """
        return {cat: compute_score(cat, values) for cat in self.available_categories()}

    # ------------------------------------------------------------------
    # Totals
    # ------------------------------------------------------------------

    def upper_subtotal(self) -> int:
        """Sum of all filled upper-section scores."""
        return sum(
            v for cat, v in self.scores.items() if cat in _UPPER_CATEGORIES and v is not None
        )

    def upper_bonus(self) -> int:
        """35 if upper subtotal ≥ 63, else 0."""
        return UPPER_BONUS_VALUE if self.upper_subtotal() >= UPPER_BONUS_THRESHOLD else 0

    def lower_total(self) -> int:
        """Sum of all filled lower-section scores."""
        return sum(
            v for cat, v in self.scores.items() if cat in _LOWER_CATEGORIES and v is not None
        )

    def yahtzee_bonus_total(self) -> int:
        """100 x number of bonus Yahtzees scored."""
        return self.yahtzee_bonus_count * YAHTZEE_BONUS_VALUE

    def grand_total(self) -> int:
        """Full total: upper subtotal + upper bonus + lower total + yahtzee bonuses."""
        return (
            self.upper_subtotal()
            + self.upper_bonus()
            + self.lower_total()
            + self.yahtzee_bonus_total()
        )

    def is_complete(self) -> bool:
        """Return True when all 13 categories have been filled."""
        return all(v is not None for v in self.scores.values())

    def reset(self) -> None:
        """Clear all scores and bonuses, returning the scorecard to its initial state."""
        self.scores = {cat: None for cat in _ALL_CATEGORIES}
        self.yahtzee_bonus_count = 0
