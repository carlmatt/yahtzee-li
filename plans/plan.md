# yahtzee-li — Project Plan

A professional-grade, colorful CLI Yahtzee game for 1–4 players, built in Python.

---

## Overview

**yahtzee-li** is a fully-featured Yahtzee implementation playable in the terminal. It supports 1–4 human players, enforces official Yahtzee rules (including the 35-point upper-section bonus and Yahtzee bonus scoring), and uses `rich` to render a vivid, readable interface with colored dice, live scorecards, and a victory screen.

---

## Technology Stack

| Concern         | Tool/Library          |
|-----------------|----------------------|
| Language        | Python 3.12+         |
| TUI / Display   | `rich`               |
| Dependency mgmt | `uv`                 |
| Linting/Format  | `ruff`               |
| Testing         | `pytest`             |
| Packaging       | `pyproject.toml`     |

---

## Project Structure

```
yahtzee-li/
├── README.md
├── change-log.md
├── pyproject.toml          # project metadata + dependencies
├── ruff.toml               # formatting + linting rules
├── plans/
│   └── plan.md
├── src/
│   └── yahtzee_li/
│       ├── __init__.py
│       ├── main.py         # entry point; CLI wiring; game loop
│       ├── game.py         # game state machine; round/turn orchestration
│       ├── player.py       # Player dataclass
│       ├── dice.py         # Dice state; roll; hold/unhold
│       ├── scoring.py      # pure scoring functions for every category
│       ├── scorecard.py    # Scorecard model; bonus logic; total calculation
│       └── display.py      # rich-based rendering; all UI output
└── tests/
    ├── __init__.py
    ├── test_dice.py
    ├── test_scoring.py
    ├── test_scorecard.py
    └── test_game.py
```

---

## Module Responsibilities

### `dice.py`

Owns all dice state and mechanics.

- `Die` dataclass: `value: int`, `held: bool`
- `Dice` class wrapping 5 `Die` objects:
  - `roll(indices: list[int] | None)` — re-rolls all non-held dice (or specific indices on first roll)
  - `hold(indices: list[int])` — marks dice as held
  - `unhold(indices: list[int])` — unmarks dice as held
  - `reset()` — unholds all dice
  - `values` property — returns `list[int]` of current face values
  - `rolls_used` counter (0–3)

### `scoring.py`

Pure functions only; no side effects; easily testable in isolation.

Upper section:

- `score_upper(values: list[int], face: int) -> int` — sum of all dice matching `face`

Lower section:

- `score_three_of_a_kind(values: list[int]) -> int` — sum of all dice if ≥3 are same, else 0
- `score_four_of_a_kind(values: list[int]) -> int` — sum of all dice if ≥4 are same, else 0
- `score_full_house(values: list[int]) -> int` — 25 if 3-of-a-kind + pair, else 0
- `score_small_straight(values: list[int]) -> int` — 30 if 4 sequential values present, else 0
- `score_large_straight(values: list[int]) -> int` — 40 if 5 sequential values present, else 0
- `score_yahtzee(values: list[int]) -> int` — 50 if all 5 same, else 0
- `score_chance(values: list[int]) -> int` — sum of all dice

Dispatch helper:

- `compute_score(category: Category, values: list[int]) -> int` — routes to the correct function

### `scorecard.py`

Owns a single player's scorecard state.

- `Category` enum — all 13 categories plus a `YAHTZEE_BONUS` slot
- `Scorecard` class:
  - `scores: dict[Category, int | None]` — `None` = unfilled
  - `yahtzee_bonus_count: int`
  - `fill(category: Category, value: int)` — records a score; raises if already filled
  - `is_filled(category: Category) -> bool`
  - `available_categories() -> list[Category]`
  - `upper_subtotal() -> int`
  - `upper_bonus() -> int` — 35 if upper subtotal ≥ 63, else 0
  - `lower_total() -> int`
  - `yahtzee_bonus_total() -> int` — `yahtzee_bonus_count * 100`
  - `grand_total() -> int`
  - `is_complete() -> bool` — all 13 categories filled

### `player.py`

Simple data model for a player.

- `Player` dataclass:
  - `name: str`
  - `scorecard: Scorecard`

### `game.py`

Orchestrates game flow; calls `display.py` for all output.

- `Game` class:
  - `players: list[Player]`
  - `current_round: int` (1–13)
  - `current_player_index: int`
  - `run()` — main loop: 13 rounds × N players
  - `_play_turn(player: Player)` — manages dice rolls and category selection for one turn
  - `_handle_roll_phase(player: Player) -> list[int]` — up to 3 rolls with hold selection
  - `_handle_scoring_phase(player: Player, values: list[int])` — category selection + fill
  - `_handle_yahtzee_bonus(player: Player, values: list[int])` — applies bonus if Yahtzee already scored
  - `_get_final_rankings() -> list[Player]` — sorted by grand total descending

### `display.py`

All terminal output goes through here. Uses `rich` exclusively. No print() elsewhere.

- `Display` class (wraps a `rich.console.Console`):
  - `show_welcome()`
  - `prompt_player_count() -> int`
  - `prompt_player_names(count: int) -> list[str]`
  - `show_turn_header(player: Player, round_num: int, total_rounds: int)`
  - `show_dice(dice: Dice)` — renders dice as large colored panels; held dice highlighted distinctly
  - `prompt_hold_selection(dice: Dice, rolls_left: int) -> list[int]` — returns list of die indices to hold/unhold
  - `show_scorecard(players: list[Player], active_player: Player | None)` — rich Table with all players, current scores, subtotals, totals
  - `show_available_categories(player: Player, values: list[int])` — table of unfilled categories with potential scores pre-computed
  - `prompt_category_selection(player: Player, values: list[int]) -> Category` — validated input
  - `show_score_recorded(player: Player, category: Category, score: int)`
  - `show_yahtzee_bonus(player: Player)`
  - `show_final_scoreboard(players: list[Player])`
  - `show_winner(players: list[Player])`
  - `show_error(message: str)`

### `main.py`

Entry point only. Minimal logic.

- Instantiates `Display`
- Prompts for player setup
- Instantiates `Game`
- Calls `game.run()`
- Handles `KeyboardInterrupt` gracefully

---

## Yahtzee Rules Reference

### Scoring Categories

| Category         | Section | Score                                               |
|------------------|---------|-----------------------------------------------------|
| Ones             | Upper   | Sum of all 1s                                       |
| Twos             | Upper   | Sum of all 2s                                       |
| Threes           | Upper   | Sum of all 3s                                       |
| Fours            | Upper   | Sum of all 4s                                       |
| Fives            | Upper   | Sum of all 5s                                       |
| Sixes            | Upper   | Sum of all 6s                                       |
| Three of a Kind  | Lower   | Sum of all dice (if ≥3 are same), else 0            |
| Four of a Kind   | Lower   | Sum of all dice (if ≥4 are same), else 0            |
| Full House       | Lower   | 25 points (3-of-a-kind + a pair), else 0            |
| Small Straight   | Lower   | 30 points (any 4 sequential values), else 0         |
| Large Straight   | Lower   | 40 points (5 sequential values), else 0             |
| Yahtzee          | Lower   | 50 points (all 5 same), else 0                      |
| Chance           | Lower   | Sum of all dice, no conditions                      |

**Upper Bonus:** If the upper section subtotal ≥ 63, add 35 bonus points.

**Yahtzee Bonus:** If Yahtzee is already scored (50) and the player rolls another Yahtzee, they score an additional 100 points per extra Yahtzee. The player must also score the roll in another open category using the "joker" rule.

**Joker Rule:** When a bonus Yahtzee is rolled and the matching upper-section category is already filled, the player may score it in a lower-section category using a special joker value (Full House = 25, Small Straight = 30, Large Straight = 40 even if not technically valid), or in the upper section, or zero out any category.

### Turn Structure

1. Roll all 5 dice (roll #1, automatic)
2. Optionally hold any dice; roll remaining (roll #2)
3. Optionally hold any dice; roll remaining (roll #3)
4. Must select a scoring category (even if score is 0)

---

## Game Flow (Narrative)

```
Startup
  └─ Show welcome banner
  └─ Prompt: number of players (1–4)
  └─ Prompt: name for each player

Game Loop (13 rounds)
  └─ For each player in order:
       └─ Show turn header (name, round N/13)
       └─ Show current scorecards
       └─ Roll all dice automatically (roll 1)
       └─ Show dice
       └─ If rolls remain (< 3):
            └─ Prompt: which dice to hold/unhold (or "done" to score)
            └─ Roll unheld dice
            └─ Show dice
            └─ Repeat until 3 rolls used or player chooses to score
       └─ Check for Yahtzee bonus condition
       └─ Show available categories with potential scores
       └─ Prompt: select a category
       └─ Record score; show confirmation
       └─ Show updated scorecards

End of Game
  └─ Show final scoreboard (all players, all categories, totals)
  └─ Show winner announcement
  └─ Prompt: play again?
       └─ Yes → restart; offer same players or re-enter names
       └─ No  → exit
```

---

## Display Design

### Dice Rendering

Each die is rendered as a `rich Panel` containing a large ASCII face:

```
┌───────┐  ┌───────┐  ┌───────┐
│  ●    │  │ ●   ● │  │ ●   ● │
│       │  │       │  │   ●   │
│    ●  │  │ ●   ● │  │ ●   ● │
└───────┘  └───────┘  └───────┘
  [2]        [4]        [5]
```

Held dice: rendered in a distinct color (e.g., `bold green`), unheld in white/default. Die index shown below for hold/unhold input.

### Scorecard Table

Multi-column `rich Table`: player names as column headers. Active player's column highlighted. Each row is a scoring category. Values shown for filled categories; `-` for unfilled. Subtotals, bonus, and grand total shown at the bottom.

### Available Categories Table

Single-player view showing unfilled categories and their potential score given the current dice values. Helps players make informed decisions.

### Terminal Width

Minimum supported terminal width: **80 columns**. All layouts must fit within this constraint.

---

## Input Handling

All input is validated in a loop until valid input is received. Rules:

- **Player count:** integer 1–4
- **Player names:** non-empty string, max 20 characters
- **Hold selection:** comma-separated die indices (1–5), or empty to hold none, or `d` / `done` to stop rolling
- **Category selection:** number from the available categories list

Invalid input triggers a descriptive error message and re-prompts — never crashes.

---

## Error Handling

- All invalid input: re-prompt with clear message (no exceptions propagated to user)
- `KeyboardInterrupt` / `EOFError`: graceful exit with a farewell message
- All game logic exceptions are internal and should never surface as raw tracebacks

---

## Testing Plan

### `test_dice.py`

- Roll updates values
- Hold/unhold mechanics
- `rolls_used` increments correctly
- Reset clears held state and rolls counter

### `test_scoring.py`

- Each scoring function tested with:
  - A valid qualifying hand
  - A non-qualifying hand (should return 0)
  - Edge cases (e.g., five-of-a-kind for full house, straights with duplicates)
- `compute_score` dispatch tested for all categories

### `test_scorecard.py`

- Filling a category records the score
- Filling an already-filled category raises
- Upper bonus triggers at exactly 63
- Upper bonus does not trigger below 63
- `grand_total` sums correctly
- `is_complete` true only when all 13 categories filled
- Yahtzee bonus count and total

### `test_game.py`

- Turn cycle moves through players correctly
- 13 rounds completes the game
- Final rankings sort correctly
- Yahtzee bonus condition detected correctly

---

## Implementation Phases

### Phase 1 — Project Setup ✅

- ✅ `pyproject.toml` with `[project]`, `[project.scripts]`, `[tool.ruff]`
- ✅ `ruff.toml`
- ✅ `change-log.md`
- ✅ Virtual environment (`uv venv`)
- ✅ Install dependencies: `rich`, `pytest`
- ✅ `src/yahtzee_li/__init__.py`

### Phase 2 — Core Data & Scoring Logic ✅

- ✅ `dice.py`: `Die`, `Dice`
- ✅ `scoring.py`: all scoring functions + `Category` enum + `compute_score`
- ✅ `scorecard.py`: `Scorecard`
- ✅ `player.py`: `Player`

### Phase 3 — Game Engine ✅

- ✅ `game.py`: `Game` with full turn/round orchestration
- ✅ `display.py`: stub (print-based) to enable early manual testing

### Phase 4 — Rich Display Layer ✅

- ✅ `display.py`: full `Display` class with all render and prompt methods
- ✅ Dice face ASCII art
- ✅ Live scorecard table
- ✅ Available categories table
- ✅ Winner / final scoreboard

### Phase 5 — Entry Point & Integration ✅

- ✅ `main.py`
- ✅ Wire all modules together
- Test full end-to-end playthrough manually for all player counts

### Phase 6 — Test Suite ✅

- ✅ `tests/test_dice.py` — 17 tests covering Die defaults, roll mechanics, hold/unhold, reset, seeded RNG
- ✅ `tests/test_scoring.py` — 39 tests covering every scoring function + full `compute_score` dispatch table
- ✅ `tests/test_scorecard.py` — 30 tests covering fill, available categories, bonuses, totals, `is_complete`
- ✅ `tests/test_game.py` — 33 tests covering rankings, joker rule, Yahtzee bonus, turn cycle (119 passing total)

### Phase 7 — Polish & Documentation ✅

- ✅ "Play again" loop — `main.py` loops after each game; prompts to keep same players (with reset scorecards) or re-enter names
- ✅ `Scorecard.reset()` — clears all scores and bonus count for replay
- ✅ `Display.prompt_play_again()` and `Display.prompt_keep_players()` — validated prompts added to `display.py`; farewell shown on both normal exit and `KeyboardInterrupt`
- ✅ `README.md` — full usage guide: install, run, controls, scoring reference, dev commands
- ✅ `change-log.md` — v0.6.0 entry for Phase 7

---

## Decisions

| # | Decision | Outcome |
|---|----------|---------|
| 1 | Joker Rule depth | Implement the full official joker rule (bonus Yahtzee scores Full House/Straight at face value) |
| 2 | Single-player mode | Normal solo run — no clock or target score |
| 3 | Terminal width | 80 columns minimum; all layouts must fit within this constraint |
| 4 | Play again | After a game ends, offer restart with option to keep same players or re-enter names |
