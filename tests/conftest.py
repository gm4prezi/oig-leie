"""Shared pytest fixtures for the oig-leie test suite."""

from __future__ import annotations

from pathlib import Path

import pytest

from oig_leie import LeieClient

FIXTURE_CSV = Path(__file__).parent / "fixtures" / "sample_leie.csv"


@pytest.fixture(scope="session")
def sample_csv_path() -> Path:
    """Path to the synthetic LEIE fixture CSV (no real people)."""
    return FIXTURE_CSV


@pytest.fixture()
def client(sample_csv_path: Path) -> LeieClient:
    """A LeieClient loaded from the synthetic fixture CSV."""
    return LeieClient.from_csv(sample_csv_path)
