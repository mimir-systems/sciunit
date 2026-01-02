"""Pytest fixtures for sciunit tests."""

import pytest

from sciunit import UnitRegistry


@pytest.fixture
def ureg() -> UnitRegistry:
    """Provide a fresh UnitRegistry for each test."""
    return UnitRegistry()
