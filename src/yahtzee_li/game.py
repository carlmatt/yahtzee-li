"""Game state machine and turn orchestration for yahtzee-li."""

from typing import TYPE_CHECKING

from yahtzee_li.dice import Dice
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category, compute_score, score_yahtzee

if TYPE_CHECKING:
    from yahtzee_li.display import Display

TOTAL_ROUNDS = 13

_FACE_TO_UPPER: dict[int, Category] = {
    1: Category.ONES,
    2: Category.TWOS,
    3: Category.THREES,
    4: Category.FOURS,
    5: Category.FIVES,
    6: Category.SIXES,
}

_JOKER_FIXED_SCORES: dict[Category, int] = {
    Category.FULL_HOUSE: 25,
    Category.SMALL_STRAIGHT: 30,
    Category.LARGE_STRAIGHT: 40,
}


class Game:
    """Orchestrates a full Yahtzee game.

    Parameters
    ----------
    players : list[Player]
        Players participating in this game (1-4).
    display : Display
        Display instance used for all user interaction and output.
    """

    def __init__(self, players: list[Player], display: "Display") -> None:
        self.players = players
        self.current_round: int = 1
        self.current_player_index: int = 0
        self._display = display
        self._dice = Dice()

    def run(self) -> None:
        """Run the full 13-round game, then show final scores and winner."""
        for round_num in range(1, TOTAL_ROUNDS + 1):
            self.current_round = round_num
            for idx, player in enumerate(self.players):
                self.current_player_index = idx
                self._play_turn(player)

        self._display.show_final_scoreboard(self.players)
        self._display.show_winner(self.players)

    def _play_turn(self, player: Player) -> None:
        """Run one full turn for *player*."""
        self._dice.reset()
        self._display.show_turn_header(player, self.current_round, TOTAL_ROUNDS)
        self._display.show_scorecard(self.players, player)

        values = self._handle_roll_phase()
        self._handle_yahtzee_bonus(player, values)
        self._handle_scoring_phase(player, values)

        self._display.show_scorecard(self.players, player)

    def _handle_roll_phase(self) -> list[int]:
        """Perform up to 3 rolls with interactive hold selection.

        Returns
        -------
        list[int]
            Final dice values after the rolling phase.
        """
        self._dice.roll()
        self._display.show_dice(self._dice)

        while self._dice.rolls_used < 3:
            rolls_left = 3 - self._dice.rolls_used
            hold_indices = self._display.prompt_hold_selection(self._dice, rolls_left)

            if hold_indices is None:
                break

            self._dice.unhold(list(range(Dice.NUM_DICE)))
            if hold_indices:
                self._dice.hold(hold_indices)

            self._dice.roll()
            self._display.show_dice(self._dice)

        return self._dice.values

    def _handle_yahtzee_bonus(self, player: Player, values: list[int]) -> None:
        """Award a Yahtzee bonus if the player rolled a second Yahtzee.

        A bonus applies when all 5 dice show the same face and the Yahtzee
        category is already filled with 50 points.
        """
        if score_yahtzee(values) == 0:
            return
        if player.scorecard.scores.get(Category.YAHTZEE) != 50:
            return

        player.scorecard.add_yahtzee_bonus()
        self._display.show_yahtzee_bonus(player)

    def _handle_scoring_phase(self, player: Player, values: list[int]) -> None:
        """Prompt the player to select a category and record the score."""
        self._display.show_available_categories(player, values)
        category = self._display.prompt_category_selection(player, values)

        score = self._compute_joker_score(player, category, values)
        player.scorecard.fill(category, score)
        self._display.show_score_recorded(player, category, score)

    def _compute_joker_score(self, player: Player, category: Category, values: list[int]) -> int:
        """Return the score to record, applying the joker rule when active.

        Under the joker rule, Full House, Small Straight, and Large Straight
        score their fixed values even if the dice don't technically qualify.

        Parameters
        ----------
        player : Player
            The current player.
        category : Category
            The selected scoring category.
        values : list[int]
            Current dice values.

        Returns
        -------
        int
            The score to record for *category*.
        """
        if not self._is_joker_active(player, values):
            return compute_score(category, values)

        if category in _JOKER_FIXED_SCORES:
            return _JOKER_FIXED_SCORES[category]

        return compute_score(category, values)

    def _is_joker_active(self, player: Player, values: list[int]) -> bool:
        """Return True when the joker rule applies for this roll.

        The joker rule activates when all 5 dice match, Yahtzee is already
        scored with 50, and the matching upper-section category is also filled.

        Parameters
        ----------
        player : Player
            The current player.
        values : list[int]
            Current dice values.

        Returns
        -------
        bool
            Whether the joker rule is in effect.
        """
        if score_yahtzee(values) == 0:
            return False
        if player.scorecard.scores.get(Category.YAHTZEE) != 50:
            return False

        upper_cat = _FACE_TO_UPPER[values[0]]
        return player.scorecard.is_filled(upper_cat)

    def _get_final_rankings(self) -> list[Player]:
        """Return players sorted by grand total, highest first.

        Returns
        -------
        list[Player]
            Players in descending score order.
        """
        return sorted(self.players, key=lambda p: p.scorecard.grand_total(), reverse=True)
