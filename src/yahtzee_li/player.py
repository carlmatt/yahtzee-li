"""Player data model for yahtzee-li."""

from dataclasses import dataclass, field

from yahtzee_li.scorecard import Scorecard


@dataclass
class Player:
    """A single Yahtzee player.

    Parameters
    ----------
    name : str
        Display name for this player.
    scorecard : Scorecard
        This player's scorecard instance.
    """

    name: str
    scorecard: Scorecard = field(default_factory=Scorecard)
