"""Tests for game.py — Game orchestration, turn cycle, rankings, joker rule."""

from unittest.mock import MagicMock, patch

from yahtzee_li.game import Game
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_display():
    """Return a MagicMock that satisfies all Display method calls used by Game."""
    display = MagicMock()
    # prompt_hold_selection returning None signals "done" (stop rolling)
    display.prompt_hold_selection.return_value = None
    # prompt_category_selection must return a valid Category
    display.prompt_category_selection.return_value = Category.CHANCE
    return display


def make_game(num_players=2):
    players = [Player(name=f"P{i}") for i in range(num_players)]
    display = make_display()
    return Game(players=players, display=display), players, display


# ---------------------------------------------------------------------------
# _get_final_rankings
# ---------------------------------------------------------------------------


def test_final_rankings_sorted_descending():
    game, players, _ = make_game(3)
    players[0].scorecard.fill(Category.CHANCE, 10)
    players[1].scorecard.fill(Category.CHANCE, 30)
    players[2].scorecard.fill(Category.CHANCE, 20)
    ranked = game._get_final_rankings()
    assert [p.name for p in ranked] == ["P1", "P2", "P0"]


def test_final_rankings_single_player():
    game, players, _ = make_game(1)
    players[0].scorecard.fill(Category.CHANCE, 25)
    ranked = game._get_final_rankings()
    assert ranked == players


def test_final_rankings_equal_scores_stable():
    """Ties should include all tied players without dropping any."""
    game, players, _ = make_game(2)
    for p in players:
        p.scorecard.fill(Category.CHANCE, 15)
    ranked = game._get_final_rankings()
    assert len(ranked) == 2


# ---------------------------------------------------------------------------
# _is_joker_active
# ---------------------------------------------------------------------------


def test_joker_not_active_without_yahtzee():
    game, players, _ = make_game(1)
    # Not a Yahtzee roll
    assert game._is_joker_active(players[0], [1, 2, 3, 4, 5]) is False


def test_joker_not_active_when_yahtzee_not_filled():
    game, players, _ = make_game(1)
    # All 5s but Yahtzee category not yet scored
    assert game._is_joker_active(players[0], [5, 5, 5, 5, 5]) is False


def test_joker_not_active_when_yahtzee_scored_zero():
    game, players, _ = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 0)
    # Yahtzee was zeroed out, not scored at 50
    assert game._is_joker_active(players[0], [5, 5, 5, 5, 5]) is False


def test_joker_not_active_when_upper_cat_open():
    game, players, _ = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    # FIVES is still open — joker not active
    assert game._is_joker_active(players[0], [5, 5, 5, 5, 5]) is False


def test_joker_active_when_yahtzee_scored_and_upper_filled():
    game, players, _ = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    players[0].scorecard.fill(Category.FIVES, 25)
    assert game._is_joker_active(players[0], [5, 5, 5, 5, 5]) is True


# ---------------------------------------------------------------------------
# _handle_yahtzee_bonus
# ---------------------------------------------------------------------------


def test_yahtzee_bonus_not_awarded_for_non_yahtzee():
    game, players, display = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    game._handle_yahtzee_bonus(players[0], [1, 2, 3, 4, 5])
    assert players[0].scorecard.yahtzee_bonus_count == 0
    display.show_yahtzee_bonus.assert_not_called()


def test_yahtzee_bonus_not_awarded_when_yahtzee_not_yet_scored():
    game, players, display = make_game(1)
    # Yahtzee category empty
    game._handle_yahtzee_bonus(players[0], [3, 3, 3, 3, 3])
    assert players[0].scorecard.yahtzee_bonus_count == 0
    display.show_yahtzee_bonus.assert_not_called()


def test_yahtzee_bonus_not_awarded_when_yahtzee_scored_zero():
    game, players, display = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 0)
    game._handle_yahtzee_bonus(players[0], [4, 4, 4, 4, 4])
    assert players[0].scorecard.yahtzee_bonus_count == 0
    display.show_yahtzee_bonus.assert_not_called()


def test_yahtzee_bonus_awarded_for_second_yahtzee():
    game, players, display = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    game._handle_yahtzee_bonus(players[0], [6, 6, 6, 6, 6])
    assert players[0].scorecard.yahtzee_bonus_count == 1
    display.show_yahtzee_bonus.assert_called_once_with(players[0])


def test_yahtzee_bonus_accumulates():
    game, players, _display = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    game._handle_yahtzee_bonus(players[0], [2, 2, 2, 2, 2])
    game._handle_yahtzee_bonus(players[0], [2, 2, 2, 2, 2])
    assert players[0].scorecard.yahtzee_bonus_count == 2


# ---------------------------------------------------------------------------
# Turn cycle — _play_turn called correctly
# ---------------------------------------------------------------------------


def test_run_plays_13_rounds_per_player():
    game, _players, _display = make_game(2)
    with patch.object(game, "_play_turn") as mock_play_turn:
        game.run()
    # 13 rounds x 2 players = 26 calls
    assert mock_play_turn.call_count == 26


def test_run_single_player_13_calls():
    game, _players, _display = make_game(1)
    with patch.object(game, "_play_turn") as mock_play_turn:
        game.run()
    assert mock_play_turn.call_count == 13


def test_run_four_players_52_calls():
    game, _players, _display = make_game(4)
    with patch.object(game, "_play_turn") as mock_play_turn:
        game.run()
    assert mock_play_turn.call_count == 52


def test_run_calls_play_turn_with_each_player():
    game, players, _display = make_game(2)
    called_players = []
    with patch.object(game, "_play_turn", side_effect=lambda p: called_players.append(p)):
        game.run()
    # Players should alternate: P0,P1,P0,P1,...
    assert called_players[0] == players[0]
    assert called_players[1] == players[1]
    # Exactly 13 appearances per player
    assert called_players.count(players[0]) == 13
    assert called_players.count(players[1]) == 13


# ---------------------------------------------------------------------------
# run() — final display calls
# ---------------------------------------------------------------------------


def test_run_shows_final_scoreboard_and_winner():
    game, players, display = make_game(1)
    with patch.object(game, "_play_turn"):
        game.run()
    display.show_final_scoreboard.assert_called_once_with(players)
    display.show_winner.assert_called_once_with(players)


# ---------------------------------------------------------------------------
# current_round / current_player_index tracking
# ---------------------------------------------------------------------------


def test_current_round_increments_per_round():
    game, _players, _display = make_game(1)
    rounds_seen = []
    with patch.object(
        game, "_play_turn", side_effect=lambda p: rounds_seen.append(game.current_round)
    ):
        game.run()
    assert rounds_seen == list(range(1, 14))


def test_current_player_index_cycles():
    game, _players, _display = make_game(3)
    indices_seen = []
    with patch.object(
        game,
        "_play_turn",
        side_effect=lambda p: indices_seen.append(game.current_player_index),
    ):
        game.run()
    # First 3 entries should be 0,1,2
    assert indices_seen[:3] == [0, 1, 2]


# ---------------------------------------------------------------------------
# _play_turn — integration (no patching of internals)
# ---------------------------------------------------------------------------


def test_play_turn_calls_show_scorecard_twice():
    game, players, display = make_game(1)
    display.prompt_hold_selection.return_value = None
    display.prompt_category_selection.return_value = Category.CHANCE
    game._play_turn(players[0])
    assert display.show_scorecard.call_count == 2


def test_play_turn_calls_show_turn_header():
    game, players, display = make_game(1)
    display.prompt_hold_selection.return_value = None
    display.prompt_category_selection.return_value = Category.CHANCE
    game._play_turn(players[0])
    display.show_turn_header.assert_called_once_with(players[0], game.current_round, 13)


def test_play_turn_fills_a_category():
    game, players, display = make_game(1)
    display.prompt_hold_selection.return_value = None
    display.prompt_category_selection.return_value = Category.CHANCE
    game._play_turn(players[0])
    assert players[0].scorecard.is_filled(Category.CHANCE)


# ---------------------------------------------------------------------------
# _handle_roll_phase — loop paths
# ---------------------------------------------------------------------------


def test_handle_roll_phase_stops_on_none():
    game, _players, display = make_game(1)
    display.prompt_hold_selection.return_value = None
    values = game._handle_roll_phase()
    assert len(values) == 5
    assert game._dice.rolls_used == 1


def test_handle_roll_phase_rolls_again_with_holds():
    game, _players, display = make_game(1)
    display.prompt_hold_selection.side_effect = [[0, 1], None]
    values = game._handle_roll_phase()
    assert len(values) == 5
    assert game._dice.rolls_used == 2


def test_handle_roll_phase_empty_hold_rerolls_all():
    game, _players, display = make_game(1)
    display.prompt_hold_selection.side_effect = [[], None]
    values = game._handle_roll_phase()
    assert len(values) == 5
    assert game._dice.rolls_used == 2


def test_handle_roll_phase_uses_all_three_rolls():
    game, _players, display = make_game(1)
    display.prompt_hold_selection.side_effect = [[], []]
    values = game._handle_roll_phase()
    assert game._dice.rolls_used == 3
    assert len(values) == 5


# ---------------------------------------------------------------------------
# _handle_scoring_phase
# ---------------------------------------------------------------------------


def test_handle_scoring_phase_fills_selected_category():
    game, players, display = make_game(1)
    display.prompt_category_selection.return_value = Category.CHANCE
    game._handle_scoring_phase(players[0], [1, 2, 3, 4, 5])
    assert players[0].scorecard.is_filled(Category.CHANCE)
    display.show_available_categories.assert_called_once()
    display.show_score_recorded.assert_called_once()


# ---------------------------------------------------------------------------
# _compute_joker_score — joker active paths
# ---------------------------------------------------------------------------


def test_compute_joker_score_joker_active_fixed_full_house():
    game, players, _ = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    players[0].scorecard.fill(Category.SIXES, 30)
    score = game._compute_joker_score(players[0], Category.FULL_HOUSE, [6, 6, 6, 6, 6])
    assert score == 25


def test_compute_joker_score_joker_active_fixed_small_straight():
    game, players, _ = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    players[0].scorecard.fill(Category.FIVES, 25)
    score = game._compute_joker_score(players[0], Category.SMALL_STRAIGHT, [5, 5, 5, 5, 5])
    assert score == 30


def test_compute_joker_score_joker_active_fixed_large_straight():
    game, players, _ = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    players[0].scorecard.fill(Category.FOURS, 20)
    score = game._compute_joker_score(players[0], Category.LARGE_STRAIGHT, [4, 4, 4, 4, 4])
    assert score == 40


def test_compute_joker_score_joker_active_non_fixed_uses_compute():
    game, players, _ = make_game(1)
    players[0].scorecard.fill(Category.YAHTZEE, 50)
    players[0].scorecard.fill(Category.SIXES, 30)
    score = game._compute_joker_score(players[0], Category.CHANCE, [6, 6, 6, 6, 6])
    assert score == 30  # sum of [6,6,6,6,6]
