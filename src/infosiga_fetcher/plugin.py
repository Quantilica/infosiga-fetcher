"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from quantilica.cli.sdk import FetcherApp, make_resolve_groups
from quantilica.core.registry import FetcherInfo
from quantilica.core.sync import FreshnessPolicy

from .catalog import GROUP_ALIASES, GROUPS, list_datasets
from .storage import DataRepository

# O SDK espera cada alias apontando para a lista de grupos que ele expande.
ALIASES: dict[str, list[str]] = {
    alias: [canon] for alias, canon in GROUP_ALIASES.items()
}

resolve_groups = make_resolve_groups(GROUPS, ALIASES)


def path_builder(
    output_dir: Path, entry: dict[str, Any], last_modified: dt.date | None
) -> Path:
    """Build local storage path for a dataset entry."""
    return DataRepository(output_dir).path_for_entry(entry, last_modified=last_modified)


class InfosigaFetcherApp(FetcherApp):
    """``FetcherApp`` do Infosiga."""

    # O servidor não manda ``Last-Modified`` nem ``ETag``: o sidecar registra
    # que a data de origem é a da coleta, e não uma data desconhecida.
    default_modified_source = "coleta"


fetcher = InfosigaFetcherApp(
    name="infosiga",
    help="Coletor e conversor Lake Hive de sinistros de trânsito de SP (INFOSIGA)",
    info=FetcherInfo(
        id="infosiga",
        nome="Infosiga.SP - Sinistros de Trânsito",
        orgao="Departamento Estadual de Trânsito de São Paulo (Detran-SP)",
        licenca=(
            "Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) "
            "e Decreto 8.777/2016"
        ),
        homepage="https://infosiga.detran.sp.gov.br/",
        dominio="transporte",
    ),
    groups_dict=GROUPS,
    aliases_dict=ALIASES,
    list_datasets=list_datasets,
    path_builder=path_builder,
    default_output=Path("/data/infosiga"),
    freshness_policy=FreshnessPolicy.REMOTE_ONLY,
)


def convert(
    input_dir: Path,
    lake_dir: Path,
    *,
    dataset: list[str] | None = None,
    force: bool = False,
) -> Any:
    """Converte arquivos brutos de infosiga para o lake Hive (Parquet)."""
    try:
        from infosiga_fetcher import lake
    except ImportError as exc:
        raise ImportError(
            "Conversão para o lake requer o extra 'analysis'. "
            "Instale com: quantilica install infosiga --extra analysis"
        ) from exc
    return lake.converter.convert(input_dir, lake_dir, datasets=dataset, force=force)


fetcher.command_convert(convert)
fetcher.command_pipeline(convert)


app = fetcher.app
