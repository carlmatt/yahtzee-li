# Change Log

All notable changes to **yahtzee-li** are documented here.

---

## [Unreleased]

---

## [0.3.0] — 2026-04-14

### Added

- Phase 3: Game engine
  - `game.py` — `Game` class with full turn/round orchestration: `run()`, `_play_turn()`, `_handle_roll_phase()`, `_handle_yahtzee_bonus()`, `_handle_scoring_phase()`, `_compute_joker_score()`, `_is_joker_active()`, `_get_final_rankings()`; full official joker rule implemented
  - `display.py` — `Display` stub (print/input-based) enabling manual testing before the rich layer (Phase 4)

---

## [0.2.0] — 2026-04-14

### Added

- Phase 2: Core data and scoring logic
  - `dice.py` — `Die` dataclass and `Dice` class (roll, hold/unhold, reset, values, rolls_used)
  - `scoring.py` — `Category` enum and all 13 pure scoring functions plus `compute_score` dispatcher
  - `scorecard.py` — `Scorecard` class with upper/lower totals, upper bonus, Yahtzee bonus, `grand_total`, and `is_complete`; `ScorecardFillError` exception
  - `player.py` — `Player` dataclass linking name and scorecard

---

## [0.1.0] — 2026-04-14

### Added

- Phase 1: Project setup
  - `pyproject.toml` with project metadata, entry point, and dev dependencies
  - `ruff.toml` with formatting and linting rules
  - `src/yahtzee_li/__init__.py` package init
  - Virtual environment with `rich` and `pytest`
