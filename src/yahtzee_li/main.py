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

        while True:
            game = Game(players=players, display=display)
            game.run()

            if not display.prompt_play_again():
                break

            if display.prompt_keep_players():
                for player in players:
                    player.scorecard.reset()
            else:
                count = display.prompt_player_count()
                names = display.prompt_player_names(count)
                players = [Player(name=name) for name in names]

        display.show_farewell()
    except KeyboardInterrupt:
        display.show_farewell()
