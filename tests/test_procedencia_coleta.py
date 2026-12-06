"""O servidor do Infosiga não informa data: o sidecar declara "coleta"."""

from __future__ import annotations

import inspect
import io
import zipfile

import httpx2
import pytest
from quantilica.cli.sdk import FetcherApp
from quantilica.core.http import HttpClient

from infosiga_fetcher.catalog import list_datasets
from infosiga_fetcher.client import InfosigaClient
from infosiga_fetcher.plugin import fetcher

_NOVO = hasattr(FetcherApp, "default_modified_source") and (
    "modified_source" in inspect.signature(HttpClient.download_with_manifest).parameters
)
pytestmark_novo = pytest.mark.skipif(
    not _NOVO, reason="exige quantilica-cli/core com a procedência"
)


def _zip() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("dados.csv", "a;b\n1;2\n")
    return buf.getvalue()


def _client() -> HttpClient:
    payload = _zip()
    return HttpClient(
        attempts=1,
        transport=httpx2.MockTransport(lambda r: httpx2.Response(200, content=payload)),
    )


def _meta(path):
    from quantilica.core.manifests import read_sidecar_source_meta

    return read_sidecar_source_meta(path)


def test_declara_a_procedencia_padrao() -> None:
    assert fetcher.default_modified_source == "coleta"


@pytestmark_novo
def test_sync_registra_coleta_no_sidecar(tmp_path) -> None:
    entry = next(e for e in list_datasets() if str(e["url"]).endswith(".zip"))
    original = fetcher.client
    fetcher.client = _client()
    try:
        out = fetcher.download_entry(entry, tmp_path, force=True)
    finally:
        fetcher.client = original
    meta = _meta(out)
    assert meta is not None
    assert meta.last_modified is None
    assert meta.modified_source == "coleta"


@pytestmark_novo
@pytest.mark.parametrize("metodo", ["download_dados", "download_dicionario"])
def test_client_registra_coleta(tmp_path, metodo) -> None:
    client = InfosigaClient(client=_client())
    out = getattr(client, metodo)(tmp_path / "x.zip")
    meta = _meta(out)
    assert meta is not None
    assert meta.modified_source == "coleta"
