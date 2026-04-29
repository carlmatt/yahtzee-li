"""Full-game integration tests driving real Game/Player/Scorecard/Dice modules.

These tests pin down the contract between the core modules: a scripted
Display drives ``Game.run()`` end-to-end and we assert on the player
scorecards that emerge, not on individual method calls.
"""

from tests.integration._fakes import FixedRng, ScriptedDisplay
from yahtzee_li.dice import Dice
from yahtzee_li.game import TOTAL_ROUNDS, Game
from yahtzee_li.player import Player
from yahtzee_li.scoring import Category

ALL_CATEGORIES_IN_ORDER: list[Category] = [
    Category.ONES,
    Category.TWOS,
    Category.THREES,
    Category.FOURS,
    Category.FIVES,
    Category.SIXES,
    Category.THREE_OF_A_KIND,
    Category.FOUR_OF_A_KIND,
    Category.FULL_HOUSE,
    Category.SMALL_STRAIGHT,
    Category.LARGE_STRAIGHT,
    Category.YAHTZEE,
    Category.CHANCE,
]

# Yahtzee-first ordering: fills the upper section, then YAHTZEE, then the
# remaining lower categories — so by the time the joker-rule rows appear,
# both YAHTZEE=50 and the matching upper category are filled.
JOKER_FRIENDLY_ORDER: list[Category] = [
    Category.ONES,
    Category.TWOS,
    Category.THREES,
    Category.FOURS,
    Category.FIVES,
    Category.SIXES,
    Category.YAHTZEE,
    Category.FULL_HOUSE,
    Category.SMALL_STRAIGHT,
    Category.LARGE_STRAIGHT,
    Category.THREE_OF_A_KIND,
    Category.FOUR_OF_A_KIND,
    Category.CHANCE,
]


def _faces_cycle() -> list[int]:
    """Return 30 RNG values producing five-of-a-kind for faces 1..6 in order."""
    return [face for face in range(1, 7) for _ in range(5)]


def test_single_player_full_game_completes_all_categories() -> None:
    display = ScriptedDisplay(
        player_count=1,
        player_names=["Alice"],
        category_choices=ALL_CATEGORIES_IN_ORDER.copy(),
    )
    player = Player(name="Alice")
    game = Game(players=[player], display=display)
    game._dice = Dice(rng=FixedRng(_faces_cycle()))

    game.run()

    assert player.scorecard.is_complete()
    assert display.final_scoreboard_calls == 1
    assert display.winner_calls == 1


def test_single_player_full_game_grand_total_matches_expected() -> None:
    """Joker rule + Yahtzee bonus + upper bonus all wired into the grand total.

    Turn-by-turn (FixedRng cycles faces 1-6, scripts pick categories in order):

    1-6   ONES..SIXES at face value -> upper subtotal 105 (>=63 -> +35 bonus)
    7     YAHTZEE on five 1s        -> 50 (locks Yahtzee at 50)
    8     FULL_HOUSE on five 2s     -> joker active -> fixed 25, +100 bonus
    9     SMALL_STRAIGHT on five 3s -> joker active -> fixed 30, +100 bonus
    10    LARGE_STRAIGHT on five 4s -> joker active -> fixed 40, +100 bonus
    11    THREE_OF_A_KIND on 5s     -> joker active, sum scoring -> 25, +100 bonus
    12    FOUR_OF_A_KIND on 6s      -> joker active, sum scoring -> 30, +100 bonus
    13    CHANCE on five 1s         -> sum 5,                       +100 bonus
    """
    display = ScriptedDisplay(
        player_count=1,
        player_names=["Alice"],
        category_choices=JOKER_FRIENDLY_ORDER.copy(),
    )
    player = Player(name="Alice")
    game = Game(players=[player], display=display)
    game._dice = Dice(rng=FixedRng(_faces_cycle()))

    game.run()

    sc = player.scorecard
    assert sc.upper_subtotal() == 105
    assert sc.upper_bonus() == 35
    assert sc.scores[Category.YAHTZEE] == 50
    assert sc.scores[Category.FULL_HOUSE] == 25
    assert sc.scores[Category.SMALL_STRAIGHT] == 30
    assert sc.scores[Category.LARGE_STRAIGHT] == 40
    assert sc.scores[Category.THREE_OF_A_KIND] == 25
    assert sc.scores[Category.FOUR_OF_A_KIND] == 30
    assert sc.scores[Category.CHANCE] == 5
    assert sc.yahtzee_bonus_count == 6
    assert sc.yahtzee_bonus_total() == 600
    assert sc.grand_total() == 105 + 35 + (50 + 25 + 30 + 40 + 25 + 30 + 5) + 600


def test_two_player_full_game_each_card_complete_and_tied() -> None:
    """With a constant dice face, both players following the same script tie."""
    display = ScriptedDisplay(
        player_count=2,
        player_names=["Alice", "Bob"],
        category_choices=[c for c in ALL_CATEGORIES_IN_ORDER for _ in range(2)],
    )
    players = [Player(name="Alice"), Player(name="Bob")]
    game = Game(players=players, display=display)
    game._dice = Dice(rng=FixedRng(6))

    game.run()

    for p in players:
        assert p.scorecard.is_complete()
    assert players[0].scorecard.grand_total() == players[1].scorecard.grand_total()


def test_four_player_full_game_runs_all_turns() -> None:
    display = ScriptedDisplay(
        player_count=4,
        player_names=["P0", "P1", "P2", "P3"],
        category_choices=[c for c in ALL_CATEGORIES_IN_ORDER for _ in range(4)],
    )
    players = [Player(name=f"P{i}") for i in range(4)]
    game = Game(players=players, display=display)
    game._dice = Dice(rng=FixedRng(6))

    game.run()

    assert len(display.score_records) == TOTAL_ROUNDS * 4
    for p in players:
        assert p.scorecard.is_complete()


def test_full_game_score_records_match_each_player() -> None:
    display = ScriptedDisplay(
        player_count=2,
        player_names=["Alice", "Bob"],
        category_choices=[c for c in ALL_CATEGORIES_IN_ORDER for _ in range(2)],
    )
    players = [Player(name="Alice"), Player(name="Bob")]
    game = Game(players=players, display=display)
    game._dice = Dice(rng=FixedRng(6))

    game.run()

    alice_scores = [s for name, _cat, s in display.score_records if name == "Alice"]
    bob_scores = [s for name, _cat, s in display.score_records if name == "Bob"]
    assert len(alice_scores) == TOTAL_ROUNDS
    assert len(bob_scores) == TOTAL_ROUNDS
    base_total = sum(s for s in players[0].scorecard.scores.values() if s)
    assert sum(alice_scores) == base_total
