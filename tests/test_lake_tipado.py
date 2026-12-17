"""Tests for the typed Parquet of the INFOSIGA lake (column contracts)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, time
from importlib import resources
from pathlib import Path

import pytest

pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from quantilica.analytics.lake import check_dataset  # noqa: E402
from quantilica.analytics.lake_nomes import (  # noqa: E402
    nome_conforma,
    tipo_logico_de_arrow,
    tipos_logicos_esperados,
)
from quantilica.analytics.schema import DataContract  # noqa: E402

from infosiga_fetcher.lake import (  # noqa: E402
    DATASETS,
    SOURCE_ID,
    contrato,
    converter,
)

DATE = "date32[day]"

_SIN_HEADER = (
    "id_sinistro",
    "tipo_registro",
    "data_sinistro",
    "ano_sinistro",
    "mes_sinistro",
    "dia_sinistro",
    "hora_sinistro",
    "ano_mes_sinistro",
    "dia_da_semana",
    "turno",
    "logradouro",
    "numero_logradouro",
    "tipo_via",
    "tipo_local",
    "latitude",
    "longitude",
    "cod_ibge",
    "municipio",
    "regiao_administrativa",
    "administracao",
    "conservacao",
    "circunscricao",
    "tp_sinistro_primario",
    "qtd_pedestre",
    "qtd_bicicleta",
    "qtd_motocicleta",
    "qtd_automovel",
    "qtd_onibus",
    "qtd_caminhao",
    "qtd_veic_outros",
    "qtd_veic_nao_disponivel",
    "qtd_gravidade_fatal",
    "qtd_gravidade_grave",
    "qtd_gravidade_leve",
    "qtd_gravidade_ileso",
    "qtd_gravidade_nao_disponivel",
    "tp_sinistro_atrop_pedestre",
    "tp_sinistro_atrop_vitima_fora_veic",
    "tp_sinistro_colisao_frontal",
    "tp_sinistro_colisao_traseira",
    "tp_sinistro_colisao_lateral",
    "tp_sinistro_colisao_transversal",
    "tp_sinistro_colisao_outros",
    "tp_sinistro_choque",
    "tp_sinistro_atrop_animal",
    "tp_sinistro_capotamento",
    "tp_sinistro_engavetamento",
    "tp_sinistro_tombamento",
    "tp_sinistro_outros",
    "tp_sinistro_nao_disponivel",
)

_PES_HEADER = (
    "id_sinistro",
    "id_pessoa",
    "id_veiculo",
    "cod_ibge",
    "municipio",
    "regiao_administrativa",
    "tipo_via",
    "tipo_veiculo_vitima",
    "tipo_de_vitima",
    "modo_transporte_vitima",
    "sexo",
    "idade",
    "gravidade_lesao",
    "faixa_etaria_demografica",
    "faixa_etaria_legal",
    "profissao",
    "grau_de_instrucao",
    "nacionalidade",
    "data_sinistro",
    "ano_sinistro",
    "mes_sinistro",
    "dia_sinistro",
    "ano_mes_sinistro",
    "data_obito",
    "ano_obito",
    "mes_obito",
    "dia_obito",
    "ano_mes_obito",
    "local_obito",
    "local_via",
    "tempo_sinistro_obito",
)

_VEI_HEADER = (
    "id_sinistro",
    "id_veiculo",
    "marca_modelo",
    "ano_fab",
    "ano_modelo",
    "cor_veiculo",
    "tipo_veiculo",
    "data_sinistro",
    "ano_sinistro",
    "mes_sinistro",
    "dia_sinistro",
    "ano_mes_sinistro",
)


@dataclass(frozen=True)
class Case:
    """A synthetic raw CSV that mirrors the real one, and the Parquet it must give."""

    dataset_id: str
    file_name: str
    header: tuple[str, ...]
    rows: tuple[dict[str, str], ...]
    schema: dict[str, str]
    first_row: dict[str, object]

    @property
    def csv(self) -> str:
        return _csv(self.header, self.rows)


def _csv(
    header: tuple[str, ...],
    rows: tuple[dict[str, str], ...] | list[dict[str, str]],
) -> str:
    lines = [";".join(header)]
    for row in rows:
        lines.append(";".join(row.get(col, "") for col in header))
    return "\n".join(lines) + "\n"


_SIN_ROW1 = {
    "id_sinistro": "0001234",
    "tipo_registro": "SINISTRO FATAL",
    "data_sinistro": "15/05/2025",
    "ano_sinistro": "2025",
    "mes_sinistro": "05",
    "dia_sinistro": "15",
    "hora_sinistro": "14:30",
    "ano_mes_sinistro": "2025/05",
    "dia_da_semana": "QUINTA-FEIRA",
    "turno": "TARDE",
    "logradouro": "AV PAULISTA",
    "numero_logradouro": "100.0",
    "tipo_via": "VIAS URBANAS",
    "tipo_local": "PUBLICO",
    "latitude": "-23,5615",
    "longitude": "-46,6561",
    "cod_ibge": "3550308",
    "municipio": "SAO PAULO",
    "regiao_administrativa": "CENTRO",
    "administracao": "PREFEITURA",
    "conservacao": "PREFEITURA",
    "circunscricao": "MUNICIPAL",
    "tp_sinistro_primario": "COLISAO",
    "qtd_pedestre": "1",
    "qtd_bicicleta": "1",
    "qtd_motocicleta": "1",
    "qtd_automovel": "2",
    "qtd_onibus": "0",
    "qtd_caminhao": "0",
    "qtd_veic_outros": "0",
    "qtd_veic_nao_disponivel": "0",
    "qtd_gravidade_fatal": "1",
    "qtd_gravidade_grave": "0",
    "qtd_gravidade_leve": "1",
    "qtd_gravidade_ileso": "0",
    "qtd_gravidade_nao_disponivel": "0",
    "tp_sinistro_atrop_pedestre": "S",
    "tp_sinistro_atrop_vitima_fora_veic": "N",
    "tp_sinistro_colisao_frontal": "N",
    "tp_sinistro_colisao_traseira": "",
    "tp_sinistro_colisao_lateral": "N",
    "tp_sinistro_colisao_transversal": "N",
    "tp_sinistro_colisao_outros": "N",
    "tp_sinistro_choque": "N",
    "tp_sinistro_atrop_animal": "N",
    "tp_sinistro_capotamento": "N",
    "tp_sinistro_engavetamento": "N",
    "tp_sinistro_tombamento": "N",
    "tp_sinistro_outros": "N",
    "tp_sinistro_nao_disponivel": "N",
}

_SIN_ROW2 = {
    "id_sinistro": "0001235",
    "data_sinistro": "20/08/2025",
    "ano_sinistro": "2025",
    "latitude": "-22,706",
    "longitude": "0,0",
    "numero_logradouro": "100.0",
    "municipio": "",
}

_PES_ROW1 = {
    "id_sinistro": "0001234",
    "id_pessoa": "1",
    "id_veiculo": "1",
    "cod_ibge": "3550308",
    "municipio": "SAO PAULO",
    "regiao_administrativa": "CENTRO",
    "tipo_via": "VIAS URBANAS",
    "tipo_veiculo_vitima": "AUTOMOVEL",
    "tipo_de_vitima": "CONDUTOR",
    "modo_transporte_vitima": "AUTOMOVEL",
    "sexo": "FEMININO",
    "idade": "35",
    "gravidade_lesao": "LEVE",
    "faixa_etaria_demografica": "30 a 34",
    "faixa_etaria_legal": "ADULTO",
    "profissao": "PROFESSORA",
    "grau_de_instrucao": "SUPERIOR",
    "nacionalidade": "BRASILEIRA".ljust(20),
    "data_sinistro": "15/05/2025",
    "ano_sinistro": "2025",
    "mes_sinistro": "05",
    "dia_sinistro": "15",
    "ano_mes_sinistro": "2025/05",
    "data_obito": "20/05/2025",
    "ano_obito": "2025",
    "mes_obito": "05",
    "dia_obito": "20",
    "ano_mes_obito": "2025/05",
    "local_obito": "ESTABELECIMENTO DE SAUDE",
    "local_via": "PUBLICO",
    "tempo_sinistro_obito": "5",
}

_PES_ROW2 = {
    "id_sinistro": "0001235",
    "id_pessoa": "2",
    "data_sinistro": "20/08/2025",
    "ano_sinistro": "2025",
    "mes_sinistro": "08",
    "dia_sinistro": "20",
    "nacionalidade": " " * 20,
}

_VEI_ROW1 = {
    "id_sinistro": "0001234",
    "id_veiculo": "1",
    "marca_modelo": "VOLKSWAGEN/GOL",
    "ano_fab": "2010",
    "ano_modelo": "2011",
    "cor_veiculo": "BRANCA",
    "tipo_veiculo": "AUTOMOVEL",
    "data_sinistro": "15/05/2025",
    "ano_sinistro": "2025",
    "mes_sinistro": "05",
    "dia_sinistro": "15",
    "ano_mes_sinistro": "2025/05",
}

_VEI_ROW2 = {
    "id_sinistro": "0001235",
    "id_veiculo": "2",
    "data_sinistro": "20/08/2025",
    "ano_sinistro": "2025",
    "mes_sinistro": "08",
    "dia_sinistro": "20",
}

CASES = (
    Case(
        dataset_id="sinistros",
        file_name="sinistros_2025.csv",
        header=_SIN_HEADER,
        rows=(_SIN_ROW1, _SIN_ROW2),
        schema={
            "codigo_sinistro": "string",
            "tipo_registro": "string",
            "data_sinistro": DATE,
            "ano_sinistro": "int32",
            "mes_sinistro": "int32",
            "dia_sinistro": "int32",
            "hora_sinistro": "time64[us]",
            "data_competencia": DATE,
            "dia_da_semana": "string",
            "turno": "string",
            "logradouro": "string",
            "numero_logradouro": "string",
            "tipo_via": "string",
            "tipo_local": "string",
            "latitude": "double",
            "longitude": "double",
            "codigo_municipio_ibge": "string",
            "nome_municipio": "string",
            "regiao_administrativa": "string",
            "administracao": "string",
            "conservacao": "string",
            "circunscricao": "string",
            "tipo_sinistro_primario": "string",
            "quantidade_pedestres": "int32",
            "quantidade_bicicletas": "int32",
            "quantidade_motocicletas": "int32",
            "quantidade_automoveis": "int32",
            "quantidade_onibus": "int32",
            "quantidade_caminhoes": "int32",
            "quantidade_veiculos_outros": "int32",
            "quantidade_veiculos_nao_disponivel": "int32",
            "quantidade_pessoas_gravidade_fatal": "int32",
            "quantidade_pessoas_gravidade_grave": "int32",
            "quantidade_pessoas_gravidade_leve": "int32",
            "quantidade_pessoas_gravidade_ileso": "int32",
            "quantidade_pessoas_gravidade_nao_disponivel": "int32",
            "possui_atropelamento_pedestre": "bool",
            "possui_atropelamento_vitima_fora_veiculo": "bool",
            "possui_colisao_frontal": "bool",
            "possui_colisao_traseira": "bool",
            "possui_colisao_lateral": "bool",
            "possui_colisao_transversal": "bool",
            "possui_colisao_outros": "bool",
            "possui_choque": "bool",
            "possui_atropelamento_animal": "bool",
            "possui_capotamento": "bool",
            "possui_engavetamento": "bool",
            "possui_tombamento": "bool",
            "possui_outro_tipo_sinistro": "bool",
            "possui_tipo_sinistro_nao_disponivel": "bool",
        },
        first_row={
            "codigo_sinistro": "0001234",
            "tipo_registro": "SINISTRO FATAL",
            "data_sinistro": date(2025, 5, 15),
            "ano_sinistro": 2025,
            "mes_sinistro": 5,
            "dia_sinistro": 15,
            "hora_sinistro": time(14, 30),
            "data_competencia": date(2025, 5, 1),
            "numero_logradouro": "100.0",
            "latitude": -23.5615,
            "longitude": -46.6561,
            "codigo_municipio_ibge": "3550308",
            "nome_municipio": "SAO PAULO",
            "tipo_sinistro_primario": "COLISAO",
            "quantidade_pedestres": 1,
            "quantidade_automoveis": 2,
            "possui_atropelamento_pedestre": True,
            "possui_atropelamento_vitima_fora_veiculo": False,
            "possui_colisao_traseira": None,
        },
    ),
    Case(
        dataset_id="pessoas",
        file_name="pessoas_2025.csv",
        header=_PES_HEADER,
        rows=(_PES_ROW1, _PES_ROW2),
        schema={
            "codigo_sinistro": "string",
            "codigo_pessoa": "string",
            "codigo_veiculo": "string",
            "codigo_municipio_ibge": "string",
            "nome_municipio": "string",
            "regiao_administrativa": "string",
            "tipo_via": "string",
            "tipo_veiculo_vitima": "string",
            "tipo_de_vitima": "string",
            "modo_transporte_vitima": "string",
            "sexo": "string",
            "idade": "int32",
            "gravidade_lesao": "string",
            "faixa_etaria_demografica": "string",
            "faixa_etaria_legal": "string",
            "profissao": "string",
            "grau_de_instrucao": "string",
            "nacionalidade": "string",
            "data_sinistro": DATE,
            "ano_sinistro": "int32",
            "mes_sinistro": "int32",
            "dia_sinistro": "int32",
            "data_competencia": DATE,
            "data_obito": DATE,
            "ano_obito": "int32",
            "mes_obito": "int32",
            "dia_obito": "int32",
            "data_competencia_obito": DATE,
            "local_obito": "string",
            "local_via": "string",
            "tempo_sinistro_obito": "int32",
        },
        first_row={
            "codigo_sinistro": "0001234",
            "codigo_pessoa": "1",
            "codigo_veiculo": "1",
            "codigo_municipio_ibge": "3550308",
            "nome_municipio": "SAO PAULO",
            "sexo": "FEMININO",
            "idade": 35,
            "nacionalidade": "BRASILEIRA".ljust(20),
            "data_sinistro": date(2025, 5, 15),
            "data_competencia": date(2025, 5, 1),
            "data_obito": date(2025, 5, 20),
            "data_competencia_obito": date(2025, 5, 1),
            "tempo_sinistro_obito": 5,
        },
    ),
    Case(
        dataset_id="veiculos",
        file_name="veiculos_2025.csv",
        header=_VEI_HEADER,
        rows=(_VEI_ROW1, _VEI_ROW2),
        schema={
            "codigo_sinistro": "string",
            "codigo_veiculo": "string",
            "marca_modelo": "string",
            "ano_fabricacao": "int32",
            "ano_modelo": "int32",
            "cor_veiculo": "string",
            "tipo_veiculo": "string",
            "data_sinistro": DATE,
            "ano_sinistro": "int32",
            "mes_sinistro": "int32",
            "dia_sinistro": "int32",
            "data_competencia": DATE,
        },
        first_row={
            "codigo_sinistro": "0001234",
            "codigo_veiculo": "1",
            "marca_modelo": "VOLKSWAGEN/GOL",
            "ano_fabricacao": 2010,
            "ano_modelo": 2011,
            "data_sinistro": date(2025, 5, 15),
            "data_competencia": date(2025, 5, 1),
            "ano_sinistro": 2025,
        },
    ),
)
CASE_IDS = [case.dataset_id for case in CASES]


def _write_raw(root: Path, case: Case, *, csv: str | None = None) -> None:
    path = root / "dados" / case.file_name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(csv if csv is not None else case.csv, encoding="cp1252")


def _parquets(lake: Path, dataset_id: str) -> list[Path]:
    return sorted((lake / SOURCE_ID / dataset_id).rglob("*.parquet"))


def _convert(tmp_path: Path, case: Case, *, csv: str | None = None):
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _write_raw(raw, case, csv=csv)
    result = converter.convert(raw, lake, datasets=[case.dataset_id])
    return result, lake


# --- contracts packaged with the fetcher ----------------------------------------------


def test_cases_cover_every_dataset() -> None:
    assert set(CASE_IDS) == set(DATASETS)
    assert len(CASES) == 3


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_is_packaged_and_found_by_importlib_resources(
    dataset_id: str,
) -> None:
    resource = (
        resources.files("infosiga_fetcher") / "contratos" / f"{dataset_id}.columns.toml"
    )
    assert resource.is_file()

    contract = contrato(dataset_id)

    assert isinstance(contract, DataContract)
    assert contract.dataset_id == dataset_id
    assert contract.version == 2
    assert contract.conformado
    assert contract.colunas_extras == "erro"
    assert contrato(dataset_id) is contract  # cached


def test_every_packaged_contract_belongs_to_a_dataset() -> None:
    folder = resources.files("infosiga_fetcher") / "contratos"
    names = {
        item.name.removesuffix(".columns.toml")
        for item in folder.iterdir()
        if item.name.endswith(".columns.toml")
    }
    assert names == set(DATASETS)


def test_missing_contract_is_an_error() -> None:
    with pytest.raises(FileNotFoundError, match="nao-existe"):
        contrato("nao-existe")


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_definition_names_and_descriptions(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    contract.check_definition()
    for f in contract.fields:
        assert f.description, f"{dataset_id}.{f.name} sem descricao"
        assert f.description.rstrip().endswith("."), f"{dataset_id}.{f.name}"
        assert f.nome_na_fonte, f"{dataset_id}.{f.name} sem nome_na_fonte"
        assert nome_conforma(f.name), f"{dataset_id}.{f.name} fora do padrão"
        if f.tipo and f.tipo.startswith(("decimal", "float", "int")):
            assert f.separador_decimal in (",", "."), f"{dataset_id}.{f.name}"
            assert f.unidade, f"{dataset_id}.{f.name} sem unidade"


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_survives_a_toml_round_trip(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    again = DataContract.from_toml(contract.to_toml())

    assert again.sha256() == contract.sha256()
    assert [f.name for f in again.fields] == [f.name for f in contract.fields]


# --- one conversion per dataset -------------------------------------------------------


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_dataset_is_converted_with_names_and_types_of_the_contract(
    case: Case, tmp_path: Path
) -> None:
    result, lake = _convert(tmp_path, case)

    assert (result.converted, result.skipped, result.errors) == (1, 0, [])
    [parquet] = _parquets(lake, case.dataset_id)
    schema = pq.read_schema(parquet)
    assert {f.name: str(f.type) for f in schema} == case.schema
    # Ordem das colunas = ordem do contrato.
    assert schema.names == [f.name for f in contrato(case.dataset_id).fields]
    for f in schema:
        assert not pa.types.is_large_string(f.type), f.name
        assert not pa.types.is_null(f.type), f.name
        assert not pa.types.is_dictionary(f.type), f.name
        expected = tipos_logicos_esperados(f.name)
        if expected is not None:
            assert tipo_logico_de_arrow(str(f.type)) in expected, f.name
    assert check_dataset(lake / SOURCE_ID / case.dataset_id) == []


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_dataset_values_are_parsed(case: Case, tmp_path: Path) -> None:
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    assert table.num_rows == len(case.rows)
    first = {name: table.column(name)[0].as_py() for name in table.schema.names}
    for name, expected in case.first_row.items():
        assert first[name] == expected, name


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_footer_records_schema_contract_and_converter(
    case: Case, tmp_path: Path
) -> None:
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    meta = {
        k.decode(): v.decode()
        for k, v in (pq.read_schema(parquet).metadata or {}).items()
    }
    assert meta["quantilica.schema_version"] == "2"
    assert meta["quantilica.contract.version"] == "2"
    assert meta["quantilica.contract.id"] == case.dataset_id
    assert meta["quantilica.source_id"] == SOURCE_ID
    assert meta["quantilica.dataset_id"] == case.dataset_id
    assert meta["quantilica.contract.sha256"] == contrato(case.dataset_id).sha256()
    assert "infosiga-fetcher" in meta["quantilica.converter"]
    assert "quantilica.cast_nulls" not in meta or not json.loads(
        meta["quantilica.cast_nulls"]
    )
    descriptor = json.loads(
        (lake / SOURCE_ID / case.dataset_id / "_dataset.json").read_text()
    )
    assert descriptor["schema_version"] == 2
    assert descriptor["contract_version"] == 2
    assert descriptor["dataset_id"] == case.dataset_id


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_raw_header_with_accents_and_other_case_still_matches(
    case: Case, tmp_path: Path
) -> None:
    header = ";".join(col.upper() for col in case.header).replace(
        "MUNICIPIO", "MUNICÍPIO"
    )
    rows = [";".join(row.get(col, "") for col in case.header) for row in case.rows]
    csv = "\n".join((header, *rows)) + "\n"

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.errors == []
    [parquet] = _parquets(lake, case.dataset_id)
    assert pq.read_schema(parquet).names == list(case.schema)


# --- sentinels, flags and leading zeros -----------------------------------------------


def test_sinistros_sentinels_flags_negative_float_and_text_preserved(
    tmp_path: Path,
) -> None:
    case = CASES[0]
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    rows = pq.read_table(parquet).to_pylist()
    first, second = rows[0], rows[1]
    assert first["codigo_sinistro"] == "0001234"  # zeros à esquerda preservados
    assert first["numero_logradouro"] == "100.0"  # texto da fonte, não número
    assert first["latitude"] == -23.5615
    assert first["hora_sinistro"] == time(14, 30)  # HH:MM vira hora do dia
    assert second["hora_sinistro"] is None  # vazio vira nulo
    assert first["possui_atropelamento_pedestre"] is True
    assert first["possui_atropelamento_vitima_fora_veiculo"] is False
    assert first["possui_colisao_traseira"] is None  # vazio vira nulo
    assert second["latitude"] == -22.706  # vírgula decimal e sinal negativo
    assert second["longitude"] == 0.0
    assert second["numero_logradouro"] == "100.0"
    assert second["nome_municipio"] is None  # vazio vira nulo


def test_pessoas_sentinel_nacionalidade_and_dates(tmp_path: Path) -> None:
    case = CASES[1]
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    rows = pq.read_table(parquet).to_pylist()
    assert rows[0]["nacionalidade"] == "BRASILEIRA".ljust(20)
    assert rows[1]["nacionalidade"] is None  # 20 espaços: sentinela declarada
    assert rows[0]["codigo_sinistro"] == "0001234"
    assert rows[0]["data_competencia"] == date(2025, 5, 1)
    assert rows[0]["data_competencia_obito"] == date(2025, 5, 1)


def test_veiculos_leading_zeros_and_years(tmp_path: Path) -> None:
    case = CASES[2]
    _, lake = _convert(tmp_path, case)

    [parquet] = _parquets(lake, case.dataset_id)
    first = pq.read_table(parquet).to_pylist()[0]
    assert first["codigo_sinistro"] == "0001234"
    assert first["codigo_veiculo"] == "1"
    assert first["ano_fabricacao"] == 2010
    assert first["ano_modelo"] == 2011


# --- cast failures --------------------------------------------------------------------


def _many_rows(n: int, *, bad_dates: int) -> str:
    header = ("id_sinistro", "data_sinistro")
    rows = [
        {
            "id_sinistro": str(1000 + i),
            "data_sinistro": "31/02/2025" if i < bad_dates else "02/08/2025",
        }
        for i in range(n)
    ]
    return _csv(header, rows)


def test_few_invalid_values_become_null_and_are_counted(tmp_path: Path) -> None:
    case = CASES[0]
    csv = _many_rows(3000, bad_dates=1)  # 0,03%: abaixo de max_invalid_frac

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.errors == []
    [parquet] = _parquets(lake, case.dataset_id)
    table = pq.read_table(parquet)
    assert table.column("data_sinistro").null_count == 1
    meta = {k.decode(): v.decode() for k, v in pq.read_schema(parquet).metadata.items()}
    assert json.loads(meta["quantilica.cast_nulls"]) == {"data_sinistro": 1}
    report = json.loads(meta["quantilica.cast_report"])
    assert report["data_sinistro"]["falhas"] == 1
    assert report["data_sinistro"]["limite"] == pytest.approx(0.001)
    assert check_dataset(lake / SOURCE_ID / case.dataset_id) == []


def test_many_invalid_values_fail_the_conversion_with_the_column(
    tmp_path: Path,
) -> None:
    case = CASES[0]
    csv = _many_rows(100, bad_dates=5)  # 5%: acima do limite

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    [error] = result.errors
    assert case.file_name in error
    assert "data_sinistro" in error
    assert "não convertem" in error
    assert not _parquets(lake, case.dataset_id)


def test_unknown_flag_value_is_a_cast_failure(tmp_path: Path) -> None:
    case = CASES[0]
    rows = [
        {**case.rows[0], "tp_sinistro_atrop_pedestre": "X"},
        *case.rows[1:],
    ]
    csv = _csv(case.header, rows)

    result, _ = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    assert len(result.errors) == 1
    assert "possui_atropelamento_pedestre" in result.errors[0]


def test_invalid_hour_is_a_cast_failure(tmp_path: Path) -> None:
    case = CASES[0]
    rows = [{**case.rows[0], "hora_sinistro": "24:00"}, *case.rows[1:]]
    csv = _csv(case.header, rows)

    result, _ = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    assert len(result.errors) == 1
    assert "hora_sinistro" in result.errors[0]


# --- the source grows a column --------------------------------------------------------


@pytest.mark.parametrize("case", CASES, ids=CASE_IDS)
def test_new_source_column_fails_with_a_useful_message(
    case: Case, tmp_path: Path
) -> None:
    header = (*case.header, "coluna_nova")
    rows = [{**row, "coluna_nova": "x"} for row in case.rows]
    csv = _csv(header, rows)

    result, lake = _convert(tmp_path, case, csv=csv)

    assert result.converted == 0
    [error] = result.errors
    assert case.file_name in error
    assert "coluna_nova" in error
    assert "não declara" in error
    assert not _parquets(lake, case.dataset_id)


def test_html_error_page_is_rejected(tmp_path: Path) -> None:
    case = CASES[0]

    result, lake = _convert(
        tmp_path,
        case,
        csv="<!DOCTYPE html>\n<html><body>Server Error</body></html>\n",
    )

    assert result.converted == 0
    assert len(result.errors) == 1
    assert not _parquets(lake, case.dataset_id)


# --- reconversion and period fallback ------------------------------------------------


def test_second_run_skips_and_edited_contract_reconverts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    case = CASES[2]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _write_raw(raw, case)
    assert converter.convert(raw, lake, datasets=[case.dataset_id]).converted == 1

    again = converter.convert(raw, lake, datasets=[case.dataset_id])
    assert (again.converted, again.skipped) == (0, 1)

    # Contrato editado (outra versão): a conversão anterior deixa de valer.
    edited = DataContract.from_toml(
        contrato(case.dataset_id)
        .to_toml()
        .replace("contract_version = 2", "contract_version = 3")
    )
    monkeypatch.setattr("infosiga_fetcher.lake.contrato", lambda _id: edited)
    redone = converter.convert(raw, lake, datasets=[case.dataset_id])
    assert (redone.converted, redone.skipped, redone.errors) == (1, 0, [])


def test_legacy_veiculos_without_sinistro_date_uses_periodo_arquivo(
    tmp_path: Path,
) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    path = raw / "dados" / "veiculos_2015-2021.csv"
    path.parent.mkdir(parents=True)
    path.write_text("id_sinistro;id_veiculo\n1;1\n2;2\n", encoding="cp1252")

    result = converter.convert(raw, lake, datasets=["veiculos"])
    assert (result.converted, result.errors) == (1, [])

    [parquet] = _parquets(lake, "veiculos")
    schema = pq.read_schema(parquet)
    assert schema.names == [
        *[f.name for f in contrato("veiculos").fields],
        "periodo_arquivo",
    ]
    assert str(schema.field("periodo_arquivo").type) == "string"
    rows = pq.read_table(parquet).to_pylist()
    assert [r["periodo_arquivo"] for r in rows] == ["2015-2021", "2015-2021"]
    assert parquet.parent.name == "ano=2015"
    assert not any(f.name == "periodo_arquivo" for f in contrato("veiculos").fields)
    assert check_dataset(lake / SOURCE_ID / "veiculos") == []


def test_missing_year_reports_the_engine_error(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    path = raw / "dados" / "sinistros_2025.csv"
    path.parent.mkdir(parents=True)
    path.write_text("id_sinistro;municipio\n1;SAO PAULO\n", encoding="cp1252")

    result = converter.convert(raw, lake, datasets=["sinistros"])
    assert result.converted == 0
    [error] = result.errors
    assert "sinistros_2025.csv" in error
    assert "sem coluna de ano" in error
    assert not _parquets(lake, "sinistros")
