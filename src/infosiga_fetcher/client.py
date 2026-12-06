"""HTTP client for INFOSIGA-SP portal."""

from __future__ import annotations

import logging
from pathlib import Path

from quantilica.core.http import HttpClient
from quantilica.core.logging import get_logger

from .constants import (
    INFOSIGA_DADOS_ZIP_URL,
    INFOSIGA_DICIONARIO_ZIP_URL,
)

logger = get_logger(__name__)

SOURCE_ID = "infosiga"
PRODUCER = "infosiga-fetcher"


class InfosigaClient:
    """Client for downloading INFOSIGA-SP datasets."""

    def __init__(
        self,
        *,
        client: HttpClient | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self.client = client or HttpClient()
        self.logger = logger or get_logger(__name__)

    def download_dados(self, dest: Path, *, force: bool = False) -> Path:
        """Download dados_infosiga.zip; the manifest sidecar goes next to ``dest``."""
        return self.client.download_with_manifest(
            INFOSIGA_DADOS_ZIP_URL,
            dest,
            source_id=SOURCE_ID,
            dataset_id="dados",
            producer=PRODUCER,
            force=force,
            modified_source="coleta",
        )

    def download_dicionario(self, dest: Path, *, force: bool = False) -> Path:
        """Download dicionário de dados; the manifest sidecar goes next to ``dest``."""
        return self.client.download_with_manifest(
            INFOSIGA_DICIONARIO_ZIP_URL,
            dest,
            source_id=SOURCE_ID,
            dataset_id="dicionario",
            producer=PRODUCER,
            force=force,
            modified_source="coleta",
        )
