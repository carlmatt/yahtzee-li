## Technical Standards

- Use Python when possible.
- Use Python 3.12+ syntax. Python 3.12 is the oldest supported version.
- Implement proper error handling.
- Use async/await for asynchronous operations.
- Run `ruff format` and `ruff check --fix` on any python files you have edited.
- Never put `#!/usr/bin/env python3` at the top of python scripts. We run our scripts with python out of virtual environments as `./.venv/bin/python` or with `uv run`.
- Prefer `pathlib.Path` rather than `os.path` for path operations.

## Code Style

- Follow PEP8 and Ruff's formatting guidelines.
- Use NumPy style docstrings with type hints.
- Use guarding clauses with if + early returns rather than nested code.
- Use `type | None` for optional types.
- When specifying type information, please use builtin types if possible. An example is use `list[int]` over `typing.List[int]`.

## Project Structure

- Always check for a virtual environment in the workspace and activate it when running python. It may be called venv or .venv.
- Keep components, functions, etc small and focused.
- Use proper file naming conventions.
- Follow the established folder structure.
- Prefer functions in modules rather than object-oriented programming though classes are fine when they make sense.
- If you are working with a plan, keep the plan updated as you work. If you deviate from the plan, update it to reflect the changes and your reasoning.

## Tools

- Use uv for dependency management. Use `uv pip install` rather than `pip install`
- Please use the rules in ruff.toml for formatting if found.
- Use ruff format and ruff check for formatting and linting.
- pytest is our preferred testing framework.

## Tests

- Tests are split into two folders: `tests/unit/` for focused, single-module tests (collaborators may be mocked freely) and `tests/integration/` for end-to-end tests that drive multiple real modules through a full flow.
- Place new tests in the folder that matches their scope. If a change spans `Game` + `Scorecard` + `Dice` + `scoring`, write an integration test.
- Integration tests are auto-marked with `@pytest.mark.integration`. Run only that tier with `pytest tests/integration` or `pytest -m integration`; run only unit tests with `pytest tests/unit` or `pytest -m "not integration"`.
- Shared integration test doubles (`ScriptedDisplay`, `FixedRng`) live in `tests/integration/_fakes.py` — reuse them rather than building parallel mocks.

## Changes

- If there is a change-log.md file in this project, it means that we wish to track changes to the project.
- When *major* changes or features are made or added, I want a concise summary of the change and files involved (summarize if too many files are changed). Use the change-log.md file to track changes and as a template.

## Config

- At the end of every chat, please add a git commit message to help me keep the changes well desribed in git. This commit message should only summarize changes from the very last portion of our conversation - from my last request until you're finished. Do NOT commit the changes. Just show me the commit message so I can use it when I'm ready.

## Import Style Rule

**Internal project imports:**

- **Functions**: Use namespace imports (`from module import module_name` → `module_name.function()`)
- **Classes/Exceptions**: Use direct imports (`from module import TheClass`)

**Examples:**

```python
# ✅ Functions
from my_package.services import my_service
result = my_service.load_config()

# ✅ Classes/Exceptions
from my_package.services.models import MyConfigError
raise MyConfigError('Error')

# ❌ Wrong
from my_package.services.my_service import load_config
from my_package.services import models
