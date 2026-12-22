"""Tests for infosiga_fetcher.storage module."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

from infosiga_fetcher.storage import DataRepository


def test_path_for_entry_with_year_quarter() -> None:
    repo = DataRepository(Path("/tmp/test"))
    entry = {
        "group": "sinistros",
        "base_id": "sinistros",
        "ext": "csv",
        "year": 2024,
        "quarter": 1,
    }

    path = repo.path_for_entry(entry, last_modified=dt.date(2024, 3, 31))

    assert path.name == "sinistros_2024-T1@20240331.csv"


def test_path_for_entry_with_year_quarter_and_slug() -> None:
    repo = DataRepository(Path("/tmp/test"))
    entry = {
        "group": "sinistros",
        "base_id": "sinistros",
        "ext": "csv",
        "year": 2024,
        "quarter": 1,
        "slug": "parte",
    }

    path = repo.path_for_entry(entry, last_modified=dt.date(2024, 3, 31))

    assert path.name == "sinistros_2024-T1_parte@20240331.csv"
