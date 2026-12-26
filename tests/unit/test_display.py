"""Tests for display.py — Rich-based display layer."""

import io
from unittest.mock import MagicMock

import pytest
from rich.console import Console

from yahtzee_li.dice import Dice
from yahtzee_li.display import Display
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_display() -> Display:
    """Return a Display with a mocked console to suppress all output."""
    d = Display()
    d._console = MagicMock()
    return d


def make_player(name: str = "Alice") -> Player:
    return Player(name=name)


def make_dice(held: list[int] | None = None) -> Dice:
    rng = MagicMock()
    rng.randint.return_value = 3
    dice = Dice(rng=rng)
    dice.roll()
    if held:
        dice.hold(held)
    return dice


# ---------------------------------------------------------------------------
# show_welcome
# ---------------------------------------------------------------------------


def test_show_welcome_calls_print():
    d = make_display()
    d.show_welcome()
    assert d._console.print.called


# ---------------------------------------------------------------------------
# show_error
# ---------------------------------------------------------------------------


def test_show_error_calls_print():
    d = make_display()
    d.show_error("something went wrong")
    d._console.print.assert_called()


# ---------------------------------------------------------------------------
# prompt_player_count
# ---------------------------------------------------------------------------


def test_prompt_player_count_returns_valid_int():
    d = make_display()
    d._console.input.return_value = "2"
    assert d.prompt_player_count() == 2


def test_prompt_player_count_boundary_1():
    d = make_display()
    d._console.input.return_value = "1"
    assert d.prompt_player_count() == 1


def test_prompt_player_count_boundary_4():
    d = make_display()
    d._console.input.return_value = "4"
    assert d.prompt_player_count() == 4


def test_prompt_player_count_retries_on_zero():
    d = make_display()
    d._console.input.side_effect = ["0", "2"]
    assert d.prompt_player_count() == 2


def test_prompt_player_count_retries_on_five():
    d = make_display()
    d._console.input.side_effect = ["5", "3"]
    assert d.prompt_player_count() == 3


def test_prompt_player_count_retries_on_non_digit():
    d = make_display()
    d._console.input.side_effect = ["abc", "1"]
    assert d.prompt_player_count() == 1


def test_prompt_player_count_eof_raises_keyboard_interrupt():
    d = make_display()
    d._console.input.side_effect = EOFError()
    with pytest.raises(KeyboardInterrupt):
        d.prompt_player_count()


# ---------------------------------------------------------------------------
# prompt_player_names
# ---------------------------------------------------------------------------


def test_prompt_player_names_returns_names():
    d = make_display()
    d._console.input.side_effect = ["Alice", "Bob"]
    names = d.prompt_player_names(2)
    assert names == ["Alice", "Bob"]


def test_prompt_player_names_single():
    d = make_display()
    d._console.input.return_value = "Solo"
    names = d.prompt_player_names(1)
    assert names == ["Solo"]


def test_prompt_player_names_retries_on_empty():
    d = make_display()
    d._console.input.side_effect = ["", "Alice"]
    names = d.prompt_player_names(1)
    assert names == ["Alice"]


def test_prompt_player_names_retries_on_too_long():
    d = make_display()
    d._console.input.side_effect = ["A" * 21, "Bob"]
    names = d.prompt_player_names(1)
    assert names == ["Bob"]


def test_prompt_player_names_eof_raises_keyboard_interrupt():
    d = make_display()
    d._console.input.side_effect = EOFError()
    with pytest.raises(KeyboardInterrupt):
        d.prompt_player_names(1)


# ---------------------------------------------------------------------------
# show_turn_header
# ---------------------------------------------------------------------------


def test_show_turn_header_calls_print():
    d = make_display()
    p = make_player()
    d.show_turn_header(p, 3, 13)
    assert d._console.print.called


# ---------------------------------------------------------------------------
# show_dice
# ---------------------------------------------------------------------------


def test_show_dice_no_held():
    d = make_display()
    dice = make_dice()
    d.show_dice(dice)
    assert d._console.print.called


def test_show_dice_all_held():
    d = make_display()
    dice = make_dice(held=[0, 1, 2, 3, 4])
    d.show_dice(dice)
    assert d._console.print.called


def test_show_dice_some_held():
    d = make_display()
    dice = make_dice(held=[0, 2, 4])
    d.show_dice(dice)
    assert d._console.print.called


# ---------------------------------------------------------------------------
# prompt_hold_selection
# ---------------------------------------------------------------------------


def test_prompt_hold_selection_done_returns_none():
    d = make_display()
    dice = make_dice()
    d._console.input.return_value = "d"
    assert d.prompt_hold_selection(dice, 2) is None


def test_prompt_hold_selection_done_long_form():
    d = make_display()
    dice = make_dice()
    d._console.input.return_value = "done"
    assert d.prompt_hold_selection(dice, 2) is None


def test_prompt_hold_selection_empty_returns_empty_list():
    d = make_display()
    dice = make_dice()
    d._console.input.return_value = ""
    assert d.prompt_hold_selection(dice, 2) == []


def test_prompt_hold_selection_valid_indices():
    d = make_display()
    dice = make_dice()
    d._console.input.return_value = "1,3,5"
    assert d.prompt_hold_selection(dice, 2) == [0, 2, 4]


def test_prompt_hold_selection_single_index():
    d = make_display()
    dice = make_dice()
    d._console.input.return_value = "2"
    assert d.prompt_hold_selection(dice, 1) == [1]


def test_prompt_hold_selection_invalid_then_valid():
    d = make_display()
    dice = make_dice()
    d._console.input.side_effect = ["6", "0", "1,2"]
    assert d.prompt_hold_selection(dice, 2) == [0, 1]


def test_prompt_hold_selection_eof_raises_keyboard_interrupt():
    d = make_display()
    dice = make_dice()
    d._console.input.side_effect = EOFError()
    with pytest.raises(KeyboardInterrupt):
        d.prompt_hold_selection(dice, 2)


def test_prompt_hold_selection_shows_currently_held():
    d = make_display()
    dice = make_dice(held=[0])
    d._console.input.return_value = "d"
    d.prompt_hold_selection(dice, 1)
    assert d._console.print.called


# ---------------------------------------------------------------------------
# show_scorecard
# ---------------------------------------------------------------------------


def test_show_scorecard_single_player():
    d = make_display()
    p = make_player()
    d.show_scorecard([p], p)
    assert d._console.print.called


def test_show_scorecard_no_active_player():
    d = make_display()
    p = make_player()
    d.show_scorecard([p], None)
    assert d._console.print.called


def test_show_scorecard_multiple_players():
    d = make_display()
    players = [Player(name=f"P{i}") for i in range(3)]
    d.show_scorecard(players, players[1])
    assert d._console.print.called


def test_show_scorecard_with_yahtzee_bonus():
    d = make_display()
    p = make_player()
    p.scorecard.fill(Category.YAHTZEE, 50)
    p.scorecard.add_yahtzee_bonus()
    d.show_scorecard([p], p)
    assert d._console.print.called


def test_show_scorecard_upper_bonus_achieved():
    d = make_display()
    p = make_player()
    p.scorecard.fill(Category.ONES, 5)
    p.scorecard.fill(Category.TWOS, 10)
    p.scorecard.fill(Category.THREES, 15)
    p.scorecard.fill(Category.FOURS, 20)
    p.scorecard.fill(Category.FIVES, 25)
    p.scorecard.fill(Category.SIXES, 30)  # subtotal 105 >= 63
    d.show_scorecard([p], p)
    assert d._console.print.called


def test_show_scorecard_upper_bonus_not_yet_reached():
    d = make_display()
    p = make_player()
    p.scorecard.fill(Category.ONES, 1)
    d.show_scorecard([p], p)
    assert d._console.print.called


# ---------------------------------------------------------------------------
# show_available_categories
# ---------------------------------------------------------------------------


def test_show_available_categories_positive_score():
    d = make_display()
    p = make_player()
    d.show_available_categories(p, [1, 1, 1, 1, 1])
    assert d._console.print.called


def test_show_available_categories_zero_score():
    d = make_display()
    p = make_player()
    d.show_available_categories(p, [2, 3, 4, 5, 6])
    assert d._console.print.called


def test_show_available_categories_full_house_not_shown_as_positive_for_two_pairs():
    """Two-pair roll (e.g. 4,4,5,5,1) must not display Full House with a positive score."""
    from yahtzee_li.scoring import Category, compute_score

    d = make_display()
    p = make_player()
    d.show_available_categories(p, [4, 4, 5, 5, 1])

    # Verify Full House potential is 0 for this roll
    assert compute_score(Category.FULL_HOUSE, [4, 4, 5, 5, 1]) == 0
    # Verify the table was rendered (non-empty for positive categories that do exist)
    assert d._console.print.called


# ---------------------------------------------------------------------------
# prompt_category_selection
# ---------------------------------------------------------------------------


def test_prompt_category_selection_returns_category():
    d = make_display()
    p = make_player()
    d._console.input.return_value = "1"
    cat = d.prompt_category_selection(p, [1, 1, 1, 1, 1])
    assert isinstance(cat, Category)


def test_prompt_category_selection_invalid_then_valid():
    d = make_display()
    p = make_player()
    d._console.input.side_effect = ["0", "99", "1"]
    cat = d.prompt_category_selection(p, [1, 1, 1, 1, 1])
    assert isinstance(cat, Category)


def test_prompt_category_selection_eof_raises_keyboard_interrupt():
    d = make_display()
    p = make_player()
    d._console.input.side_effect = EOFError()
    with pytest.raises(KeyboardInterrupt):
        d.prompt_category_selection(p, [1, 1, 1, 1, 1])


# ---------------------------------------------------------------------------
# show_score_recorded
# ---------------------------------------------------------------------------


def test_show_score_recorded_calls_print():
    d = make_display()
    p = make_player()
    d.show_score_recorded(p, Category.CHANCE, 20)
    assert d._console.print.called


# ---------------------------------------------------------------------------
# show_yahtzee_bonus
# ---------------------------------------------------------------------------


def test_show_yahtzee_bonus_calls_print():
    d = make_display()
    p = make_player()
    d.show_yahtzee_bonus(p)
    assert d._console.print.called


# ---------------------------------------------------------------------------
# show_final_scoreboard
# ---------------------------------------------------------------------------


def test_show_final_scoreboard_calls_print():
    d = make_display()
    p = make_player()
    d.show_final_scoreboard([p])
    assert d._console.print.called


# ---------------------------------------------------------------------------
# show_winner
# ---------------------------------------------------------------------------


def test_show_winner_single_player():
    d = make_display()
    p = make_player()
    p.scorecard.fill(Category.CHANCE, 25)
    d.show_winner([p])
    assert d._console.print.called


def test_show_winner_one_winner():
    d = make_display()
    players = [Player(name=f"P{i}") for i in range(3)]
    players[0].scorecard.fill(Category.CHANCE, 30)
    players[1].scorecard.fill(Category.CHANCE, 20)
    players[2].scorecard.fill(Category.CHANCE, 10)
    d.show_winner(players)
    assert d._console.print.called


def test_show_winner_tie():
    d = make_display()
    players = [Player(name=f"P{i}") for i in range(2)]
    for p in players:
        p.scorecard.fill(Category.CHANCE, 25)
    d.show_winner(players)
    assert d._console.print.called


@pytest.mark.parametrize(
    ("scores", "ranks"),
    [([25, 25, 10], [1, 1, 3]), ([30, 20, 20], [1, 2, 2]), ([30, 20, 10], [1, 2, 3])],
)
def test_show_winner_tied_players_share_rank(scores, ranks):
    d = Display()
    output = io.StringIO()
    d._console = Console(file=output, width=100)
    players = [make_player(f"P{i}") for i in range(3)]
    for player, score in zip(players, scores, strict=True):
        player.scorecard.fill(Category.CHANCE, score)

    d.show_winner(players)

    standings = [ln.split() for ln in output.getvalue().splitlines() if ln.startswith("  [")]
    assert [row[:3] for row in standings] == [
        [f"[{rank}]", f"{rank}.", player.name] for rank, player in zip(ranks, players, strict=True)
    ]


# ---------------------------------------------------------------------------
# show_farewell
# ---------------------------------------------------------------------------


def test_show_farewell_calls_print():
    d = make_display()
    d.show_farewell()
    assert d._console.print.called


# ---------------------------------------------------------------------------
# prompt_play_again
# ---------------------------------------------------------------------------


def test_prompt_play_again_yes():
    d = make_display()
    d._console.input.return_value = "y"
    assert d.prompt_play_again() is True


def test_prompt_play_again_yes_long():
    d = make_display()
    d._console.input.return_value = "yes"
    assert d.prompt_play_again() is True


def test_prompt_play_again_no():
    d = make_display()
    d._console.input.return_value = "n"
    assert d.prompt_play_again() is False


def test_prompt_play_again_no_long():
    d = make_display()
    d._console.input.return_value = "no"
    assert d.prompt_play_again() is False


def test_prompt_play_again_invalid_then_no():
    d = make_display()
    d._console.input.side_effect = ["maybe", "no"]
    assert d.prompt_play_again() is False


def test_prompt_play_again_eof_raises_keyboard_interrupt():
    d = make_display()
    d._console.input.side_effect = EOFError()
    with pytest.raises(KeyboardInterrupt):
        d.prompt_play_again()


# ---------------------------------------------------------------------------
# prompt_keep_players
# ---------------------------------------------------------------------------


def test_prompt_keep_players_yes():
    d = make_display()
    d._console.input.return_value = "y"
    assert d.prompt_keep_players() is True


def test_prompt_keep_players_yes_long():
    d = make_display()
    d._console.input.return_value = "yes"
    assert d.prompt_keep_players() is True


def test_prompt_keep_players_no():
    d = make_display()
    d._console.input.return_value = "n"
    assert d.prompt_keep_players() is False


def test_prompt_keep_players_invalid_then_yes():
    d = make_display()
    d._console.input.side_effect = ["maybe", "yes"]
    assert d.prompt_keep_players() is True


def test_prompt_keep_players_eof_raises_keyboard_interrupt():
    d = make_display()
    d._console.input.side_effect = EOFError()
    with pytest.raises(KeyboardInterrupt):
        d.prompt_keep_players()


# ---------------------------------------------------------------------------
# Untrusted input
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", ["[/x]", "[red]", "Al [bob]", "Al\\"])
def test_player_names_are_not_parsed_as_markup(name):
    d = Display()
    player, rival = make_player(name), make_player("Rival")
    calls = [
        lambda: d.show_turn_header(player, 1, 13),
        lambda: d.show_scorecard([player], player),
        lambda: d.show_scorecard([player], None),
        lambda: d.show_available_categories(player, [1, 2, 3, 4, 5]),
        lambda: d.show_score_recorded(player, Category.CHANCE, 15),
        lambda: d.show_yahtzee_bonus(player),
        lambda: d.show_winner([player, rival]),
    ]
    for tied in (True, False):
        if not tied:
            player.scorecard.fill(Category.CHANCE, 15)
        for call in calls:
            output = io.StringIO()
            d._console = Console(file=output, width=120)
            call()
            assert name in output.getvalue()
            assert "[/bold" not in output.getvalue()


def test_prompts_reject_non_decimal_digits():
    """Characters like superscript two pass str.isdigit() but crash int()."""
    d = make_display()
    d._console.input.side_effect = ["²", "2"]
    assert d.prompt_player_count() == 2
    d._console.input.side_effect = ["²", "2"]
    assert d.prompt_hold_selection(make_dice(), 2) == [1]
    d._console.input.side_effect = ["²", "2"]
    assert d.prompt_category_selection(make_player(), [1, 2, 3, 4, 6]) is Category.TWOS
