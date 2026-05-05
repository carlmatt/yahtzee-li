# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
uv sync

# Run the game
uv run yahtzee-li

# Run all tests (unit + integration)
uv run pytest

# Run only one tier
uv run pytest tests/unit
uv run pytest tests/integration
uv run pytest -m integration            # equivalent — integration tests are auto-marked
uv run pytest -m "not integration"

# Run a single test file or function
uv run pytest tests/unit/test_scoring.py
uv run pytest tests/unit/test_scoring.py::test_yahtzee_all_same
uv run pytest -k "yahtzee"

# Run tests with coverage
uv run pytest --cov=yahtzee_li --cov-report=term-missing

# Lint and format
uv run ruff check
uv run ruff check --fix && uv run ruff format

# Type check
uv run ty check

# Makefile shortcuts: make install | run | test | test-unit | test-integration | test-cov | lint | fix | typecheck | check | clean
```

Pre-commit hooks run ruff check + format on every commit. After editing any Python file, run `ruff format`, `ruff check --fix`, and `ty check`.

## Architecture

`src/yahtzee_li/` is split into six modules with strict separation of concerns:

- **scoring.py** — Pure, stateless scoring functions. `Category` enum + `compute_score(category, values)` dispatcher. No side effects; all logic is deterministic and fully unit-tested.
- **scorecard.py** — `Scorecard` class tracking one player's scores. Computes upper bonus (+35 if upper ≥ 63), Yahtzee bonus total (100× extra Yahtzees), and grand total. `fill()` raises `ScorecardFillError` if a category is already filled.
- **dice.py** — `Dice` (5 dice) and `Die` (value + held flag). `roll()` skips held dice; supports seeded RNG for deterministic tests.
- **player.py** — `Player` dataclass: `name` + `scorecard`.
- **game.py** — `Game` state machine. Runs 13 rounds, orchestrates up to 3 rolls per turn, awards Yahtzee bonuses, and implements the official joker rule (when Yahtzee category is filled and matching upper category is also filled, Full House/Small Straight/Large Straight use their fixed point values).
- **display.py** — All terminal I/O via `rich`. No other module calls `print()` or `input()`. Centralizing UI here makes the rest of the code easy to test.

Data flow: `main.py` → creates `Player` instances → passes to `Game.run()` → `Game` calls `Display` for input/output and writes scores to each `Player`'s `Scorecard`.

Play-again loop in `main.py` allows keeping the same players (calls `scorecard.reset()`) or starting fresh.

## Tests

Tests live under `tests/` and are split into two tiers:

- **`tests/unit/`** — fast, focused tests that exercise one module at a time. Collaborators are mocked freely. This is where to add tests for new functions, edge cases, and error paths.
- **`tests/integration/`** — end-to-end tests that drive real `Game`/`Player`/`Scorecard`/`Dice` objects through full flows. The only doubles are at the I/O boundary (`Display`) and the dice RNG. Shared helpers live in `tests/integration/_fakes.py` (`ScriptedDisplay`, `FixedRng`); tests in this folder are auto-marked with `@pytest.mark.integration`.

Add an integration test when a change spans multiple modules (e.g. game flow, joker rule, Yahtzee bonus, the play-again loop). Add a unit test for everything else.

## Code Style

- **Python version:** 3.12+ syntax; target 3.12 in ruff.toml.
- **Line length:** 100 characters (ruff.toml).
- **Quotes:** Double quotes (ruff format).
- **Type hints:** Always use builtin types (`list[int]`, `dict[str, int]`, `str | None`) — not `typing.List`, `typing.Optional`, etc.
- **Docstrings:** NumPy style with type hints when docstrings are warranted.
- **Control flow:** Prefer guard clauses with early returns over nested `if` blocks.
- **Paths:** Use `pathlib.Path` rather than `os.path`.
- **No shebangs:** Do not add `#!/usr/bin/env python3` to scripts.
- **Async:** Use `async`/`await` for any asynchronous operations.
- **Comments:** Only add a comment when the *why* is non-obvious. Do not comment what the code does.

## Import Style

**Internal project imports:**

- **Functions/modules:** Namespace imports — `from yahtzee_li import scoring` → `scoring.compute_score(...)`.
- **Classes/Exceptions:** Direct imports — `from yahtzee_li.scorecard import ScorecardFillError`.

```python
# ✅ Functions via namespace
from yahtzee_li import scoring
result = scoring.compute_score(category, values)

# ✅ Classes/Exceptions directly
from yahtzee_li.scorecard import ScorecardFillError
raise ScorecardFillError("already filled")

# ❌ Wrong — imports a function directly
from yahtzee_li.scoring import compute_score
```

## Dependency Management

Use `uv` for all package operations (`uv pip install`, `uv sync`, `uv add`). Never use bare `pip install`.

## Change Log

`change-log.md` tracks notable changes. When making major changes or adding features, add a concise entry describing what changed and which files were involved.

## Commit Messages

At the end of each chat, provide a suggested git commit message summarising only the changes made in that conversation. Do **not** commit automatically — just show the message.
