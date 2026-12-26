# Change Log

All notable changes to **yahtzee-li** are documented here.

---

## [Unreleased]

### Added

- Test coverage badge in `README.md`; `.github/workflows/ci.yml` uploads coverage to Codecov

### Fixed

- `README.md` — PyPI badge URLs changed so GitHub stops showing outdated cached versions

---

## [0.6.5] - 2026-12-26

### Added

- Python 3.15 support: classifier in `pyproject.toml`, and CI now runs the tests on Python 3.12–3.15

### Fixed

- `display.py` — tied players share the same rank in the final standings

### Changed

- `scoring.py` — single definition of the upper and lower category lists, used by `scorecard.py` and `display.py`
- `display.py` — yes/no prompts share one helper
- `game.py` — removed the unused `_get_final_rankings`
- `.github/workflows/publish.yml` — runs `ty check` before publishing
- `README.md`, `.github/copilot-instructions.md` — corrected the virtual environment path and Python version

---

## [0.6.4] - 2026-12-25

### Fixed

- `scoring.py` — a large straight now also scores 30 as a Small Straight
- `scoring.py`, `scorecard.py`, `game.py` — full official joker rule: it also applies when the Yahtzee box holds 0, and the matching upper category must be used while it is open
- `display.py` — the category menu lists only legal choices and shows joker scores
- `display.py` — player names containing `rich` markup, and digits such as `²` at prompts, no longer crash the game

---

## [0.6.3] - 2026-05-05

### Added

- Static type checking with [Astral's `ty`](https://github.com/astral-sh/ty)
  - `pyproject.toml` — `[tool.ty]` configuration; `ty` added to the `dev` dependency group; tests scope relaxes mock/duck-typing rules so the `src/` tree stays strict
  - `Makefile` — `typecheck` target; `check` now runs lint + typecheck + tests
  - `.github/workflows/ci.yml` — `ty check` step in the CI pipeline
  - `scoring.py` — `compute_score` dispatch table now uses `Callable[[list[int]], int]` instead of `dict[..., object]`, removing the `# type: ignore` workaround

---

## [0.6.2] - 2026-04-29

### Added

- Integration test tier (`tests/integration/`) covering full game flows, the joker rule, the Yahtzee bonus loop, and the `main()` play-again loop. Existing tests moved to `tests/unit/`.
- `tests/integration/_fakes.py` — shared `ScriptedDisplay` and `FixedRng` doubles for end-to-end tests
- `tests/integration/conftest.py` — auto-marks every test under `tests/integration/` with `@pytest.mark.integration`
- `pyproject.toml` — registers the `integration` pytest marker
- `Makefile` — `test-unit` and `test-integration` shortcuts
- `CLAUDE.md`, `README.md`, `.github/copilot-instructions.md` — documentation for the split test layout

---

## [0.6.1] — 2026-04-15

### Changed

- `pyproject.toml` — added `authors`, `license`, `keywords`, `classifiers`, and `[project.urls]` for PyPI publication
- `README.md` — added PyPI badges (version, Python version, license), PyPI installation instructions, and updated GitHub URLs

---

## [0.6.0] — 2026-04-14

### Added

- Phase 7: Polish & documentation
  - `main.py` — play-again loop: after each game, prompts "Play again?" then "Keep the same players?"; keeps or re-creates `Player` list accordingly
  - `scorecard.py` — `Scorecard.reset()` clears all scores and bonus count for same-player replay
  - `display.py` — `prompt_play_again()` and `prompt_keep_players()` prompt methods with full input validation; farewell message now shown on normal exit as well as `KeyboardInterrupt`
  - `README.md` — full usage instructions: installation, running, controls, scoring reference, and development commands

---

## [0.5.0] — 2026-04-14

### Added

- Phase 5: Entry point & integration
  - `main.py` — minimal entry point: instantiates `Display`, prompts for player setup, builds `Player` list, creates `Game`, calls `game.run()`; handles `KeyboardInterrupt` gracefully
  - `display.py` — added `show_farewell()` for clean exit messaging (upholds "no print() outside display.py" rule)

---

## [0.4.0] — 2026-04-14

### Changed

- Phase 4: Rich display layer
  - `display.py` — full `Display` class replacing the print/input stub; uses `rich` for all output and input:
    - Welcome banner rendered as a `Panel`
    - Dice shown as ASCII-art `Panel` columns (green border = held, white = unheld)
    - `show_scorecard` — `rich Table` with upper/lower sections, subtotal, bonus, Yahtzee bonus, and grand total rows; active player column highlighted in cyan
    - `show_available_categories` — table of unfilled categories with potential scores (green if > 0)
    - Turn header rendered as a `Rule`; Yahtzee bonus as a `Panel` notification
    - Final scoreboard and winner announcement with ranked standings
    - All input prompts use `Console.input`; `EOFError` safely re-raised as `KeyboardInterrupt`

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
