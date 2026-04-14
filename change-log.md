# Change Log

All notable changes to **yahtzee-li** are documented here.

---

## [Unreleased]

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
