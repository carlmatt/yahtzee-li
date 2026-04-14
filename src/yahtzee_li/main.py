"""Entry point for yahtzee-li."""

from yahtzee_li.display import Display
from yahtzee_li.game import Game
from yahtzee_li.player import Player


def main() -> None:
    """Start the yahtzee-li CLI game."""
    display = Display()

    try:
        display.show_welcome()
        count = display.prompt_player_count()
        names = display.prompt_player_names(count)
        players = [Player(name=name) for name in names]
        game = Game(players=players, display=display)
        game.run()
    except KeyboardInterrupt:
        display.show_farewell()
