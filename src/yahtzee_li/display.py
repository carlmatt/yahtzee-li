"""Rich-based display for yahtzee-li."""

from rich import box
from rich.columns import Columns
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table

from yahtzee_li.dice import Dice
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category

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

# ASCII dot faces for each die value; each element is one content row (7 chars wide).
_DICE_FACES: dict[int, list[str]] = {
    1: ["       ", "   o   ", "       "],
    2: [" o     ", "       ", "     o "],
    3: [" o     ", "   o   ", "     o "],
    4: [" o   o ", "       ", " o   o "],
    5: [" o   o ", "   o   ", " o   o "],
    6: [" o   o ", " o   o ", " o   o "],
}

_UPPER_CATEGORIES: list[Category] = [
    Category.ONES,
    Category.TWOS,
    Category.THREES,
    Category.FOURS,
    Category.FIVES,
    Category.SIXES,
]

_LOWER_CATEGORIES: list[Category] = [
    Category.THREE_OF_A_KIND,
    Category.FOUR_OF_A_KIND,
    Category.FULL_HOUSE,
    Category.SMALL_STRAIGHT,
    Category.LARGE_STRAIGHT,
    Category.YAHTZEE,
    Category.CHANCE,
]


class Display:
    """Rich-based display for yahtzee-li. All UI output goes through this class."""

    def __init__(self) -> None:
        self._console = Console()

    # ------------------------------------------------------------------
    # Game setup
    # ------------------------------------------------------------------

    def show_welcome(self) -> None:
        """Render an ASCII welcome banner."""
        self._console.print()
        self._console.print(
            Panel.fit(
                "[bold yellow]*** Y A H T Z E E - L I ***[/bold yellow]",
                border_style="bold yellow",
                padding=(1, 6),
            )
        )
        self._console.print()

    def prompt_player_count(self) -> int:
        """Prompt for number of players (1-4).

        Returns
        -------
        int
            Validated count between 1 and 4.
        """
        while True:
            try:
                raw = self._console.input(
                    "[bold cyan]How many players? (1-4): [/bold cyan]"
                ).strip()
            except EOFError as err:
                raise KeyboardInterrupt from err
            if raw.isdecimal() and 1 <= int(raw) <= 4:
                return int(raw)
            self.show_error("Please enter a number between 1 and 4.")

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
                try:
                    name = self._console.input(f"[bold cyan]Player {i} name: [/bold cyan]").strip()
                except EOFError as err:
                    raise KeyboardInterrupt from err
                if 1 <= len(name) <= 20:
                    names.append(name)
                    break
                self.show_error("Name must be 1-20 characters.")
        return names

    # ------------------------------------------------------------------
    # Turn display
    # ------------------------------------------------------------------

    def show_turn_header(self, player: Player, round_num: int, total_rounds: int) -> None:
        """Render a decorated turn header.

        Parameters
        ----------
        player : Player
            The active player.
        round_num : int
            Current round number.
        total_rounds : int
            Total number of rounds.
        """
        self._console.print()
        self._console.print(
            Rule(
                f"[bold magenta]{escape(player.name)}[/bold magenta]"
                f"  [dim]Round {round_num}/{total_rounds}[/dim]",
                style="magenta",
            )
        )

    def show_dice(self, dice: Dice) -> None:
        """Render the 5 dice as rich Panels side by side.

        Held dice are shown with a green border; unheld dice with a white border.

        Parameters
        ----------
        dice : Dice
            Current dice state.
        """
        panels = []
        for i, die in enumerate(dice.dice):
            face_text = "\n".join(_DICE_FACES[die.value])
            if die.held:
                border_style = "bold green"
                title = f"[bold green][{i + 1}] HELD[/bold green]"
            else:
                border_style = "white"
                title = f"[dim][{i + 1}][/dim]"
            panels.append(
                Panel(
                    face_text,
                    title=title,
                    border_style=border_style,
                    expand=False,
                    padding=(0, 1),
                )
            )
        self._console.print(Columns(panels, equal=True, expand=False))

    def prompt_hold_selection(self, dice: Dice, rolls_left: int) -> list[int] | None:
        """Prompt the player to select dice to hold or stop rolling.

        Parameters
        ----------
        dice : Dice
            Current dice state.
        rolls_left : int
            Rolls remaining this turn.

        Returns
        -------
        list[int] | None
            Zero-based die indices to hold, or None to stop rolling.
        """
        currently_held = [i + 1 for i, d in enumerate(dice.dice) if d.held]
        if currently_held:
            self._console.print(f"[green]Currently held:[/green] {currently_held}")
        self._console.print(f"[dim]Rolls left: {rolls_left}[/dim]")
        while True:
            try:
                raw = self._console.input(
                    "[bold cyan]Hold (1-5, comma-separated),"
                    " 'd' to score, Enter for none: [/bold cyan]"
                ).strip()
            except EOFError as err:
                raise KeyboardInterrupt from err
            if raw.lower() in ("d", "done"):
                return None
            if raw == "":
                return []
            parts = [p.strip() for p in raw.split(",")]
            if all(p.isdecimal() and 1 <= int(p) <= 5 for p in parts):
                return [int(p) - 1 for p in parts]
            self.show_error(
                "Enter numbers 1-5 separated by commas, 'd' to stop, or Enter for none."
            )

    # ------------------------------------------------------------------
    # Scorecard
    # ------------------------------------------------------------------

    def show_scorecard(self, players: list[Player], active_player: Player | None) -> None:
        """Render a full scorecard table for all players.

        Parameters
        ----------
        players : list[Player]
            All players in the game.
        active_player : Player | None
            Currently active player (column highlighted in cyan).
        """
        table = Table(
            show_header=True,
            header_style="bold",
            box=box.SIMPLE_HEAD,
            title="[bold]Scorecard[/bold]",
            expand=False,
        )

        table.add_column("Category", style="dim", min_width=16, no_wrap=True)
        for player in players:
            is_active = player is active_player
            name = escape(player.name)
            header = f"[bold cyan]{name}[/bold cyan]" if is_active else name
            col_style = "bold cyan" if is_active else ""
            table.add_column(header, style=col_style, justify="right", min_width=5, no_wrap=True)

        def _cell(player: Player, cat: Category) -> str:
            val = player.scorecard.scores.get(cat)
            return str(val) if val is not None else "[dim]-[/dim]"

        # Upper section
        for cat in _UPPER_CATEGORIES:
            table.add_row(_CATEGORY_NAMES[cat], *[_cell(p, cat) for p in players])

        table.add_row(
            "[bold]Subtotal[/bold]",
            *[f"[bold]{p.scorecard.upper_subtotal()}[/bold]" for p in players],
            style="on grey11",
        )

        bonus_cells = []
        for p in players:
            b = p.scorecard.upper_bonus()
            if b:
                bonus_cells.append(f"[bold green]{b}[/bold green]")
            else:
                need = 63 - p.scorecard.upper_subtotal()
                bonus_cells.append(f"[dim](need {need})[/dim]" if need > 0 else "[dim]-[/dim]")
        table.add_row("[bold]Bonus[/bold] [dim](+35)[/dim]", *bonus_cells, style="on grey11")

        table.add_section()

        # Lower section
        for cat in _LOWER_CATEGORIES:
            table.add_row(_CATEGORY_NAMES[cat], *[_cell(p, cat) for p in players])

        table.add_section()

        yb_cells = []
        for p in players:
            cnt = p.scorecard.yahtzee_bonus_count
            yb_cells.append(
                f"[bold green]+{p.scorecard.yahtzee_bonus_total()}[/bold green]"
                if cnt > 0
                else "[dim]-[/dim]"
            )
        table.add_row("[bold]Yahtzee Bonus[/bold]", *yb_cells)

        table.add_row(
            "[bold yellow]TOTAL[/bold yellow]",
            *[f"[bold yellow]{p.scorecard.grand_total()}[/bold yellow]" for p in players],
        )

        self._console.print(table)

    def show_available_categories(self, player: Player, values: list[int]) -> None:
        """Render a table of playable categories with potential scores.

        Parameters
        ----------
        player : Player
            The current player.
        values : list[int]
            Current dice values.
        """
        table = Table(
            show_header=True,
            header_style="bold",
            title=f"[bold cyan]Available Categories — {escape(player.name)}[/bold cyan]",
            box=None,
            expand=False,
        )
        table.add_column("#", justify="right", style="dim", min_width=2)
        table.add_column("Category", min_width=18)
        table.add_column("Score", justify="right", min_width=5)

        scored = [
            (idx, cat, score)
            for idx, (cat, score) in enumerate(
                player.scorecard.potential_scores(values).items(), start=1
            )
        ]
        positives = [(idx, cat, s) for idx, cat, s in scored if s > 0]
        zeros = [(idx, cat) for idx, cat, s in scored if s == 0]

        if positives:
            for idx, cat, s in positives:
                table.add_row(str(idx), _CATEGORY_NAMES[cat], f"[bold green]{s}[/bold green]")
            if zeros:
                table.add_section()
                for idx, cat in zeros:
                    table.add_row(str(idx), _CATEGORY_NAMES[cat], "[dim]0[/dim]", style="dim")
        else:
            # Forced zero-out turn — show all categories so the player can pick one.
            for idx, cat, _ in scored:
                table.add_row(str(idx), _CATEGORY_NAMES[cat], "[dim]0[/dim]")

        if player.scorecard.is_joker(values):
            self._console.print("[yellow]Joker rule: your choice of category is limited.[/yellow]")
        self._console.print(table)

    def prompt_category_selection(self, player: Player, values: list[int]) -> Category:
        """Prompt the player to select a scoring category.

        Parameters
        ----------
        player : Player
            The current player.
        values : list[int]
            Current dice values.

        Returns
        -------
        Category
            The selected category.
        """
        cats = player.scorecard.playable_categories(values)
        while True:
            try:
                raw = self._console.input(
                    "[bold cyan]Select a category (number): [/bold cyan]"
                ).strip()
            except EOFError as err:
                raise KeyboardInterrupt from err
            if raw.isdecimal() and 1 <= int(raw) <= len(cats):
                return cats[int(raw) - 1]
            self.show_error(f"Please enter a number between 1 and {len(cats)}.")

    # ------------------------------------------------------------------
    # Scoring feedback
    # ------------------------------------------------------------------

    def show_score_recorded(self, player: Player, category: Category, score: int) -> None:
        """Confirm a recorded score.

        Parameters
        ----------
        player : Player
            The player who scored.
        category : Category
            The filled category.
        score : int
            The recorded score.
        """
        self._console.print(
            f"  [bold]{escape(player.name)}[/bold] scored "
            f"[bold yellow]{score}[/bold yellow] pts in "
            f"[cyan]{_CATEGORY_NAMES[category]}[/cyan]."
        )

    def show_yahtzee_bonus(self, player: Player) -> None:
        """Show a Yahtzee bonus notification panel.

        Parameters
        ----------
        player : Player
            The player who earned the bonus.
        """
        self._console.print(
            Panel.fit(
                f"[bold yellow]*** YAHTZEE BONUS! +100 for {escape(player.name)} ***[/bold yellow]",
                border_style="bold yellow",
            )
        )

    # ------------------------------------------------------------------
    # End of game
    # ------------------------------------------------------------------

    def show_final_scoreboard(self, players: list[Player]) -> None:
        """Render the final full scorecard for all players.

        Parameters
        ----------
        players : list[Player]
            All players in the game.
        """
        self._console.print()
        self._console.print(Rule("[bold yellow]Final Scoreboard[/bold yellow]", style="yellow"))
        self.show_scorecard(players, None)

    def show_winner(self, players: list[Player]) -> None:
        """Announce the winner and print final standings.

        Parameters
        ----------
        players : list[Player]
            All players in the game.
        """
        ranked = sorted(players, key=lambda p: p.scorecard.grand_total(), reverse=True)
        winner = ranked[0]
        top_score = winner.scorecard.grand_total()

        tied = [p for p in ranked if p.scorecard.grand_total() == top_score]
        if len(tied) > 1:
            names = " & ".join(escape(p.name) for p in tied)
            msg = f"[bold yellow]It's a tie! {names} — {top_score} pts[/bold yellow]"
        else:
            msg = (
                f"[bold yellow]*** {escape(winner.name)} wins with"
                f" {top_score} points! ***[/bold yellow]"
            )

        self._console.print()
        self._console.print(Panel.fit(msg, border_style="bold yellow", padding=(1, 4)))

        if len(players) > 1:
            self._console.print()
            medals = ["[1]", "[2]", "[3]", "[4]"]
            for rank, player in enumerate(ranked, start=1):
                medal = medals[rank - 1] if rank <= len(medals) else "   "
                self._console.print(
                    f"  {medal} [bold]{rank}.[/bold] {escape(player.name)}"
                    f" — [yellow]{player.scorecard.grand_total()}[/yellow] pts"
                )

        self._console.print()

    def show_farewell(self) -> None:
        """Render a goodbye message when the player quits early."""
        self._console.print("\n[dim]Thanks for playing yahtzee-li. Goodbye![/dim]")

    def prompt_play_again(self) -> bool:
        """Ask whether the players want to start a new game.

        Returns
        -------
        bool
            True if they want another game.
        """
        while True:
            try:
                raw = (
                    self._console.input("[bold cyan]Play again? (y/n): [/bold cyan]")
                    .strip()
                    .lower()
                )
            except EOFError as err:
                raise KeyboardInterrupt from err
            if raw in ("y", "yes"):
                return True
            if raw in ("n", "no"):
                return False
            self.show_error("Please enter 'y' or 'n'.")

    def prompt_keep_players(self) -> bool:
        """Ask whether to keep the same players or re-enter names.

        Returns
        -------
        bool
            True to keep the same players with reset scorecards.
        """
        while True:
            try:
                raw = (
                    self._console.input("[bold cyan]Keep the same players? (y/n): [/bold cyan]")
                    .strip()
                    .lower()
                )
            except EOFError as err:
                raise KeyboardInterrupt from err
            if raw in ("y", "yes"):
                return True
            if raw in ("n", "no"):
                return False
            self.show_error("Please enter 'y' or 'n'.")

    def show_error(self, message: str) -> None:
        """Render an error message in red.

        Parameters
        ----------
        message : str
            The error description.
        """
        self._console.print(f"[bold red]Error:[/bold red] {message}")
