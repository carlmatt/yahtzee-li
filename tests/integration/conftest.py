"""Pytest hooks for yahtzee-li integration tests."""

import pytest


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Auto-mark every test in this folder with ``@pytest.mark.integration``."""
    for item in items:
        if "tests/integration" in str(item.path):
            item.add_marker(pytest.mark.integration)
