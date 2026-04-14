"""Tests for main.py — Entry point."""

from unittest.mock import MagicMock, patch


from yahtzee_li.main import main


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_mock_display(
    player_count: int = 1,
    player_names: list[str] | None = None,
    play_again: bool = False,
) -> MagicMock:
    if player_names is None:
        player_names = [f"P{i}" for i in range(player_count)]
    d = MagicMock()
    d.prompt_player_count.return_value = player_count
    d.prompt_player_names.return_value = player_names
    d.prompt_play_again.return_value = play_again
    return d


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------


def test_main_runs_one_game_and_shows_farewell():
    with (
        patch("yahtzee_li.main.Display") as MockDisplay,
        patch("yahtzee_li.main.Game") as MockGame,
    ):
        mock_display = make_mock_display()
        MockDisplay.return_value = mock_display
        MockGame.return_value = MagicMock()

        main()

        MockGame.return_value.run.assert_called_once()
        mock_display.show_farewell.assert_called_once()


def test_main_creates_game_with_correct_players():
    with (
        patch("yahtzee_li.main.Display") as MockDisplay,
        patch("yahtzee_li.main.Game") as MockGame,
    ):
        mock_display = make_mock_display(player_count=2, player_names=["Alice", "Bob"])
        MockDisplay.return_value = mock_display
        MockGame.return_value = MagicMock()

        main()

        call_kwargs = MockGame.call_args
        players = call_kwargs.kwargs["players"]
        assert [p.name for p in players] == ["Alice", "Bob"]


# ---------------------------------------------------------------------------
# Play-again loop
# ---------------------------------------------------------------------------


def test_main_plays_again_keeps_same_players():
    with (
        patch("yahtzee_li.main.Display") as MockDisplay,
        patch("yahtzee_li.main.Game") as MockGame,
    ):
        mock_display = make_mock_display(player_names=["Alice"])
        mock_display.prompt_play_again.side_effect = [True, False]
        mock_display.prompt_keep_players.return_value = True
        MockDisplay.return_value = mock_display
        MockGame.return_value = MagicMock()

        main()

        assert MockGame.call_count == 2


def test_main_plays_again_with_new_players():
    with (
        patch("yahtzee_li.main.Display") as MockDisplay,
        patch("yahtzee_li.main.Game") as MockGame,
    ):
        mock_display = MagicMock()
        mock_display.prompt_player_count.side_effect = [1, 2]
        mock_display.prompt_player_names.side_effect = [["Alice"], ["Bob", "Charlie"]]
        mock_display.prompt_play_again.side_effect = [True, False]
        mock_display.prompt_keep_players.return_value = False
        MockDisplay.return_value = mock_display
        MockGame.return_value = MagicMock()

        main()

        assert MockGame.call_count == 2


# ---------------------------------------------------------------------------
# KeyboardInterrupt handling
# ---------------------------------------------------------------------------


def test_main_keyboard_interrupt_shows_farewell():
    with (
        patch("yahtzee_li.main.Display") as MockDisplay,
        patch("yahtzee_li.main.Game"),
    ):
        mock_display = MagicMock()
        mock_display.prompt_player_count.side_effect = KeyboardInterrupt()
        MockDisplay.return_value = mock_display

        main()

        mock_display.show_farewell.assert_called_once()
