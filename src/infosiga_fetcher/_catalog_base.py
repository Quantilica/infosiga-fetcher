"""Shared types and helper constructors for infosiga-fetcher catalogs."""

from __future__ import annotations

from dataclasses import dataclass
from functools import partial

from quantilica.core import catalog
from quantilica.core.catalog import GroupInfo as GroupInfo


@dataclass(frozen=True)
class DatasetEntry(catalog.DatasetEntry):
    """Represents a single dataset entry to be downloaded."""

    source: str = "infosiga"


static_dataset = partial(catalog.static_dataset, entry_cls=DatasetEntry)
