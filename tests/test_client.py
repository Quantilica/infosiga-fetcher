"""Tests for InfosigaClient."""

from __future__ import annotations

from unittest.mock import patch

from infosiga_fetcher.client import InfosigaClient


def test_client_init() -> None:
    client = InfosigaClient()
    assert client.client is not None


def test_download_dados(tmp_path) -> None:
    client = InfosigaClient()
    target = tmp_path / "dados.zip"
    with patch.object(
        client.client, "download_with_manifest", return_value=target
    ) as mock_download:
        res = client.download_dados(target)
        assert res == target
    mock_download.assert_called_once()
    assert mock_download.call_args.kwargs["dataset_id"] == "dados"
    assert mock_download.call_args.kwargs["source_id"] == "infosiga"
    assert mock_download.call_args.kwargs["producer"] == "infosiga-fetcher"


def test_download_dicionario(tmp_path) -> None:
    client = InfosigaClient()
    target = tmp_path / "dicionario.zip"
    with patch.object(
        client.client, "download_with_manifest", return_value=target
    ) as mock_download:
        res = client.download_dicionario(target)
        assert res == target
    assert mock_download.call_args.kwargs["dataset_id"] == "dicionario"
