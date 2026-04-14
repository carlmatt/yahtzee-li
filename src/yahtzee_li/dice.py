"""Dice state and mechanics for yahtzee-li."""

import random
from dataclasses import dataclass


@dataclass
class Die:
    """A single die with a face value and held state.

    Parameters
    ----------
    value : int
        Current face value (1-6).
    held : bool
        Whether this die is held and should not be re-rolled.
    """

    value: int = 1
    held: bool = False


class Dice:
    """Manages the 5 dice used in a Yahtzee turn.

    Parameters
    ----------
    rng : random.Random | None
        Optional seeded RNG for deterministic testing. Uses the global
        random module when None.
    """

    NUM_DICE = 5

    def __init__(self, rng: random.Random | None = None) -> None:
        self._dice: list[Die] = [Die() for _ in range(self.NUM_DICE)]
        self._rng = rng or random
        self.rolls_used: int = 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def roll(self, indices: list[int] | None = None) -> None:
        """Re-roll dice.

        On the first roll (rolls_used == 0), all dice are rolled regardless
        of held state. On subsequent rolls, only non-held dice are rolled
        unless *indices* is provided.

        Parameters
        ----------
        indices : list[int] | None
            Zero-based indices of dice to roll. When None, rolls all
            non-held dice (or all dice on the first roll).
        """
        if self.rolls_used == 0:
            targets = list(range(self.NUM_DICE))
        elif indices is not None:
            targets = indices
        else:
            targets = [i for i, d in enumerate(self._dice) if not d.held]

        for i in targets:
            self._dice[i].value = self._rng.randint(1, 6)

        self.rolls_used += 1

    def hold(self, indices: list[int]) -> None:
        """Mark the given dice (zero-based) as held.

        Parameters
        ----------
        indices : list[int]
            Zero-based indices of dice to hold.
        """
        for i in indices:
            self._dice[i].held = True

    def unhold(self, indices: list[int]) -> None:
        """Unmark the given dice (zero-based) as held.

        Parameters
        ----------
        indices : list[int]
            Zero-based indices of dice to unhold.
        """
        for i in indices:
            self._dice[i].held = False

    def reset(self) -> None:
        """Unhold all dice and reset the rolls counter."""
        for d in self._dice:
            d.held = False
        self.rolls_used = 0

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def values(self) -> list[int]:
        """Current face values of all 5 dice as a list."""
        return [d.value for d in self._dice]

    @property
    def dice(self) -> list[Die]:
        """The underlying list of Die objects (read-only view)."""
        return list(self._dice)
