"""Test doubles shared across yahtzee-li integration tests.

Integration tests drive real ``Game``/``Player``/``Scorecard``/``Dice`` objects
through full flows, replacing only the I/O boundary (``Display``) and the dice
RNG with controllable doubles. This keeps every code path under test without
requiring real terminal input or randomness.
"""

from collections.abc import Iterator
from dataclasses import dataclass, field

from yahtzee_li.dice import Dice
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category


class FixedRng:
    """RNG double whose ``randint`` returns a programmed sequence of values.

    Parameters
    ----------
    values : list[int] | int
        Either a single value returned for every call, or a list cycled in
        order. When the list is exhausted it wraps around.
    """

    def __init__(self, values: list[int] | int) -> None:
        self._values: list[int] = [values] if isinstance(values, int) else list(values)
        if not self._values:
            raise ValueError("FixedRng requires at least one value")
        self._index = 0

    def randint(self, a: int, b: int) -> int:
        v = self._values[self._index % len(self._values)]
        self._index += 1
        return v


@dataclass
class ScriptedDisplay:
    """A ``Display`` stand-in that replays scripted prompt answers.

    Every ``show_*`` method is a silent no-op or counter; every ``prompt_*``
    method pops its answer from a per-method iterator. When a script is
    exhausted, the display falls back to a safe default (stop rolling, pick
    the first playable category, refuse to play again, etc.) so a test
    that under-specifies its script still terminates.
    """

    player_count: int = 1
    player_names: list[str] = field(default_factory=lambda: ["P1"])
    play_again_answers: list[bool] = field(default_factory=list)
    keep_players_answers: list[bool] = field(default_factory=list)
    hold_choices: list[list[int] | None] = field(default_factory=list)
    category_choices: list[Category] = field(default_factory=list)
    player_count_sequence: list[int] | None = None
    player_names_sequence: list[list[str]] | None = None

    yahtzee_bonus_events: list[Player] = field(init=False, default_factory=list)
    score_records: list[tuple[str, Category, int]] = field(init=False, default_factory=list)
    final_scoreboard_calls: int = field(init=False, default=0)
    winner_calls: int = field(init=False, default=0)
    farewell_calls: int = field(init=False, default=0)
    welcome_calls: int = field(init=False, default=0)

    def __post_init__(self) -> None:
        self._hold_iter: Iterator[list[int] | None] = iter(self.hold_choices)
        self._cat_iter: Iterator[Category] = iter(self.category_choices)
        self._again_iter: Iterator[bool] = iter(self.play_again_answers)
        self._keep_iter: Iterator[bool] = iter(self.keep_players_answers)
        self._pc_iter: Iterator[int] = iter(self.player_count_sequence or [self.player_count])
        self._pn_iter: Iterator[list[str]] = iter(self.player_names_sequence or [self.player_names])

    def show_welcome(self) -> None:
        self.welcome_calls += 1

    def prompt_player_count(self) -> int:
        return next(self._pc_iter, self.player_count)

    def prompt_player_names(self, count: int) -> list[str]:
        names = next(self._pn_iter, self.player_names)
        return list(names[:count])

    def show_turn_header(self, *_args: object, **_kwargs: object) -> None:
        pass

    def show_dice(self, *_args: object, **_kwargs: object) -> None:
        pass

    def show_scorecard(self, *_args: object, **_kwargs: object) -> None:
        pass

    def show_available_categories(self, *_args: object, **_kwargs: object) -> None:
        pass

    def prompt_hold_selection(
        self,
        _dice: Dice,
        _rolls_left: int,
    ) -> list[int] | None:
        return next(self._hold_iter, None)

    def prompt_category_selection(self, player: Player, values: list[int]) -> Category:
        try:
            return next(self._cat_iter)
        except StopIteration:
            return player.scorecard.playable_categories(values)[0]

    def show_score_recorded(self, player: Player, category: Category, score: int) -> None:
        self.score_records.append((player.name, category, score))

    def show_yahtzee_bonus(self, player: Player) -> None:
        self.yahtzee_bonus_events.append(player)

    def show_final_scoreboard(self, _players: list[Player]) -> None:
        self.final_scoreboard_calls += 1

    def show_winner(self, _players: list[Player]) -> None:
        self.winner_calls += 1

    def show_farewell(self) -> None:
        self.farewell_calls += 1

    def prompt_play_again(self) -> bool:
        return next(self._again_iter, False)

    def prompt_keep_players(self) -> bool:
        return next(self._keep_iter, False)

    def show_error(self, _message: str) -> None:
        pass
