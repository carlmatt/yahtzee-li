"""Print-based display stub for yahtzee-li.

This module provides a minimal, print/input-based implementation of the Display
class so that the game engine can be run and tested before the rich-based
display (Phase 4) is implemented. All methods in this file will be replaced
with rich equivalents in Phase 4.
"""

from yahtzee_li.dice import Dice
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category, compute_score

_CATEGORY_NAMES: dict[Category, str] = {
    Category.ONES: "Ones",
    Category.TWOS: "Twos",
    Category.THREES: "Threes",
    Category.FOURS: "Fours",
    Category.FIVES: "Fives",
    Category.SIXES: "Sixes",
    Category.THREE_OF_A_KIND: "Three of a Kind",
    Category.FOUR_OF_A_KIND: "Four of a Kind",
    Category.FULL_HOUSE: "Full House",
    Category.SMALL_STRAIGHT: "Small Straight",
    Category.LARGE_STRAIGHT: "Large Straight",
    Category.YAHTZEE: "Yahtzee",
    Category.CHANCE: "Chance",
}


class Display:
    """Print-based display stub.

    All methods will be replaced with rich implementations in Phase 4.
    """

    def show_welcome(self) -> None:
        """Print a welcome banner."""
        print("\n=== Welcome to Yahtzee-li! ===\n")

    def prompt_player_count(self) -> int:
        """Prompt for number of players (1-4).

        Returns
        -------
        int
            Validated player count between 1 and 4.
        """
        while True:
            raw = input("How many players? (1-4): ").strip()
            if raw.isdigit() and 1 <= int(raw) <= 4:
                return int(raw)
            print("Please enter a number between 1 and 4.")

    def prompt_player_names(self, count: int) -> list[str]:
        """Prompt for each player's name.

        Parameters
        ----------
        count : int
            Number of names to collect.

        Returns
        -------
        list[str]
            Validated player names (1-20 characters each).
        """
        names: list[str] = []
        for i in range(1, count + 1):
            while True:
                name = input(f"Player {i} name: ").strip()
                if 1 <= len(name) <= 20:
                    names.append(name)
                    break
                print("Name must be 1-20 characters.")
        return names

    def show_turn_header(self, player: Player, round_num: int, total_rounds: int) -> None:
        """Print the turn header.

        Parameters
        ----------
        player : Player
            The active player.
        round_num : int
            Current round number.
        total_rounds : int
            Total number of rounds.
        """
        print(f"\n--- {player.name}'s turn | Round {round_num}/{total_rounds} ---")

    def show_dice(self, dice: Dice) -> None:
        """Print current dice values with held indicator.

        Parameters
        ----------
        dice : Dice
            Current dice state.
        """
        parts = []
        for i, die in enumerate(dice.dice):
            held = " [H]" if die.held else ""
            parts.append(f"  [{i + 1}] {die.value}{held}")
        print("Dice:\n" + "\n".join(parts))

    def prompt_hold_selection(self, dice: Dice, rolls_left: int) -> list[int] | None:
        """Prompt the player to select dice to hold.

        Parameters
        ----------
        dice : Dice
            Current dice state.
        rolls_left : int
            Number of rolls remaining after this selection.

        Returns
        -------
        list[int] | None
            Zero-based indices of dice to hold, or None to stop rolling.
        """
        currently_held = [i + 1 for i, d in enumerate(dice.dice) if d.held]
        if currently_held:
            print(f"Currently held: {currently_held}")
        print(f"Rolls left: {rolls_left}")
        while True:
            raw = input(
                "Hold dice (1-5, comma-separated), 'd' to stop rolling, Enter for none: "
            ).strip()
            if raw.lower() in ("d", "done"):
                return None
            if raw == "":
                return []
            parts = [p.strip() for p in raw.split(",")]
            if all(p.isdigit() and 1 <= int(p) <= 5 for p in parts):
                return [int(p) - 1 for p in parts]
            print("Invalid input. Enter numbers 1-5 separated by commas, 'd', or Enter.")

    def show_scorecard(self, players: list[Player], active_player: Player | None) -> None:
        """Print a simple scorecard for all players.

        Parameters
        ----------
        players : list[Player]
            All players in the game.
        active_player : Player | None
            The currently active player (highlighted in Phase 4; unused here).
        """
        col_width = 10
        header = f"{'Category':<20}" + "".join(p.name[:col_width].ljust(col_width) for p in players)
        print(f"\n--- Scorecard ---\n{header}")
        for cat in Category:
            row = f"{_CATEGORY_NAMES[cat]:<20}"
            for player in players:
                val = player.scorecard.scores.get(cat)
                row += str(val if val is not None else "-").ljust(col_width)
            print(row)
        separator = "-" * len(header)
        print(separator)
        totals = f"{'Grand Total':<20}" + "".join(
            str(p.scorecard.grand_total()).ljust(col_width) for p in players
        )
        print(totals)

    def show_available_categories(self, player: Player, values: list[int]) -> None:
        """Print unfilled categories with their potential scores.

        Parameters
        ----------
        player : Player
            The current player.
        values : list[int]
            Current dice values.
        """
        print("\n--- Available Categories ---")
        for idx, cat in enumerate(player.scorecard.available_categories(), start=1):
            potential = compute_score(cat, values)
            print(f"  {idx:2}. {_CATEGORY_NAMES[cat]:<20} ({potential} pts)")

    def prompt_category_selection(self, player: Player, values: list[int]) -> Category:
        """Prompt the player to pick a scoring category.

        Parameters
        ----------
        player : Player
            The current player.
        values : list[int]
            Current dice values (used to determine available categories).

        Returns
        -------
        Category
            The selected category.
        """
        cats = player.scorecard.available_categories()
        while True:
            raw = input("Select a category (number): ").strip()
            if raw.isdigit() and 1 <= int(raw) <= len(cats):
                return cats[int(raw) - 1]
            print(f"Please enter a number between 1 and {len(cats)}.")

    def show_score_recorded(self, player: Player, category: Category, score: int) -> None:
        """Confirm the recorded score.

        Parameters
        ----------
        player : Player
            The player who scored.
        category : Category
            The filled category.
        score : int
            The recorded score.
        """
        print(f"  {player.name} scored {score} in {_CATEGORY_NAMES[category]}.")

    def show_yahtzee_bonus(self, player: Player) -> None:
        """Show the Yahtzee bonus notification.

        Parameters
        ----------
        player : Player
            The player who earned the bonus.
        """
        print(f"  *** YAHTZEE BONUS for {player.name}! +100 ***")

    def show_final_scoreboard(self, players: list[Player]) -> None:
        """Print the final full scoreboard.

        Parameters
        ----------
        players : list[Player]
            All players in the game.
        """
        print("\n=== FINAL SCOREBOARD ===")
        self.show_scorecard(players, None)

    def show_winner(self, players: list[Player]) -> None:
        """Announce the winner.

        Parameters
        ----------
        players : list[Player]
            All players in the game.
        """
        ranked = sorted(players, key=lambda p: p.scorecard.grand_total(), reverse=True)
        winner = ranked[0]
        print(f"\n*** {winner.name} wins with {winner.scorecard.grand_total()} points! ***\n")

    def show_error(self, message: str) -> None:
        """Print an error message.

        Parameters
        ----------
        message : str
            The error description.
        """
        print(f"Error: {message}")
