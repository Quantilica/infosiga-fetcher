"""Universal Hive Parquet Lake converter for infosiga-fetcher."""

from __future__ import annotations

import codecs
import logging
import os
import re
import tempfile
import unicodedata
import zipfile
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from functools import cache
from importlib import resources
from pathlib import Path

try:
    import polars as pl
    from quantilica.analytics.lake import ConvertResult, LakeWriter, output_id
    from quantilica.analytics.schema import DataContract
    from quantilica.core.lake import (
        SCHEMA_VERSION,
        DatasetDescriptor,
        Planned,
        composite_file_key,
        partition_types_for,
        select_current,
    )
except ImportError as exc:
    raise ImportError(
        "infosiga_fetcher.lake requer o extra 'analysis': "
        "uv add 'infosiga-fetcher[analysis]' "
        "--index https://index.quantilica.com/simple/"
    ) from exc

from infosiga_fetcher import __version__

SOURCE_ID = "infosiga"
DATASETS = ["sinistros", "pessoas", "veiculos"]

CONTRACTS_PACKAGE = "infosiga_fetcher"
CONTRACTS_DIR = "contratos"
CONTRACT_SUFFIX = ".columns.toml"


@cache
def contrato(dataset_id: str) -> DataContract:
    """Contrato de colunas empacotado do dataset (cacheado).

    O contrato fica em ``contratos/<dataset_id>.columns.toml`` dentro do pacote,
    lido por :mod:`importlib.resources`, e vale também num wheel.
    """
    resource = (
        resources.files(CONTRACTS_PACKAGE)
        / CONTRACTS_DIR
        / f"{dataset_id}{CONTRACT_SUFFIX}"
    )
    if not resource.is_file():
        raise FileNotFoundError(
            f"sem contrato de colunas empacotado para {dataset_id!r}"
        )
    return DataContract.from_toml(resource.read_text(encoding="utf-8"))


@cache
def _contrato_com_periodo(table_type: str) -> DataContract:
    """Contrato do dataset acrescido de ``periodo_arquivo``.

    ``pessoas`` e ``veiculos`` de versões antigas, sem coluna de data do sinistro,
    ganham ``periodo_arquivo`` com a faixa de anos do nome do arquivo. A coluna
    não existe nos arquivos atuais e por isso não entra no contrato canônico.
    """
    base = contrato(table_type)
    return DataContract.from_toml(
        base.to_toml()
        + "\n[[coluna]]\n"
        + 'nome = "periodo_arquivo"\n'
        + 'nome_na_fonte = ["periodo_arquivo"]\n'
        + 'tipo = "string"\n'
        + 'descricao = "Faixa de anos do nome do arquivo bruto, para tabelas '
        + 'sem data do sinistro."\n'
    )


def _one_line(exc: BaseException, limit: int = 600) -> str:
    """Mensagem de erro numa linha só, preservando a coluna que falhou.

    A mensagem de cast do motor lista as colunas nas linhas seguintes à primeira;
    ficar só com a primeira esconderia qual coluna quebrou.
    """
    parts = [line.strip() for line in str(exc).splitlines() if line.strip()]
    text = " ".join(parts) if parts else repr(exc)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _norm_col(col_name: str) -> str:
    s = unicodedata.normalize("NFKD", col_name)
    s = s.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


logger = logging.getLogger(__name__)

# Todos os CSVs do INFOSIGA vem em cp1252 (Windows-1252), separados por ";".
ENCODING = "cp1252"
_CHUNK = 1 << 20
# Faixa de anos do nome do arquivo: ``veiculos_2015-2021.csv``.
_PERIODO = re.compile(r"(?<!\d)((?:19|20)\d{2})-((?:19|20)\d{2})(?!\d)")
# Colunas com a data/ano do sinistro, na ordem de preferencia. O ano de partição
# nunca vem de ``ano_fab`` (ano de fabricacao do veiculo).
_ANO_COLUMNS = ("data_sinistro", "ano_sinistro")
_ANO_MIN, _ANO_MAX = 1900, 2100
# Grupo do catalogo sem dados para o lake (dicionario de dados em PDF): o build de
# um dataset nao abre o ZIP dele so para descobrir que nao tem CSV.
_GRUPOS_SEM_DADOS = frozenset({"dicionario"})


def _c1_passthrough(exc: UnicodeError) -> tuple[str, int]:
    """Bytes que o cp1252 deixa indefinidos (0x81, 0x8D, 0x8F, 0x90, 0x9D) viram o
    caractere de controle C1 de mesmo codigo (o mapeamento do latin-1): sem perda e
    sem U+FFFD. Qualquer outro erro continua sendo erro."""
    if not isinstance(exc, UnicodeDecodeError):
        raise exc
    # O decodificador cp1252 do Python reporta o erro com encoding "charmap".
    if exc.encoding.lower().replace("-", "").replace("_", "") not in (
        "cp1252",
        "charmap",
    ):
        raise exc
    return "".join(chr(b) for b in exc.object[exc.start : exc.end]), exc.end


codecs.register_error("quantilica_c1", _c1_passthrough)


def _transcode_to_utf8(source, dest: Path) -> None:
    """Copia ``source`` (binario, cp1252) para ``dest`` em UTF-8, em blocos.

    Estrito: byte invalido levanta ``UnicodeDecodeError`` (o membro vira erro
    contado) em vez de ser trocado por U+FFFD. Memoria constante.
    """
    decoder = codecs.getincrementaldecoder(ENCODING)(errors="quantilica_c1")
    with open(dest, "w", encoding="utf-8", newline="") as out:
        while chunk := source.read(_CHUNK):
            out.write(decoder.decode(chunk))
        out.write(decoder.decode(b"", final=True))


def _csv_member_names(path: Path) -> list[str] | None:
    """Nomes dos CSVs do ZIP; ``None`` quando ``path`` nao e um ZIP."""
    with open(path, "rb") as f:
        if not f.read(4).startswith(b"PK"):
            return None
    with zipfile.ZipFile(path) as zf:
        return [
            i.filename
            for i in zf.infolist()
            if not i.is_dir() and i.filename.lower().endswith(".csv")
        ]


@contextmanager
def _member_as_utf8(path: Path, name: str | None) -> Iterator[Path]:
    """CSV de um membro (ou do proprio arquivo) em UTF-8 num diretorio temporario.

    Streaming: o membro nunca e lido inteiro na memoria. ``QUANTILICA_LAKE_SCRATCH``
    move o temporario para outro disco, como no LakeWriter.
    """
    with tempfile.TemporaryDirectory(
        dir=os.environ.get("QUANTILICA_LAKE_SCRATCH") or None
    ) as tmp:
        dest = Path(tmp) / "membro.csv"
        if name is None:
            with open(path, "rb") as fh:
                _transcode_to_utf8(fh, dest)
        else:
            with zipfile.ZipFile(path) as zf, zf.open(name) as fh:
                _transcode_to_utf8(fh, dest)
        yield dest


def _periodo(member_name: str) -> tuple[int, int] | None:
    """Faixa de anos (inicio, fim) do nome do membro, ou ``None``."""
    m = _PERIODO.search(member_name.replace("\\", "/").rsplit("/", 1)[-1])
    return (int(m.group(1)), int(m.group(2))) if m else None


def _match_table_type(filename: str) -> str | None:
    """Identify which table a file or member represents."""
    s = filename.lower()
    if "sinistro" in s:
        return "sinistros"
    if "pessoa" in s:
        return "pessoas"
    if "veiculo" in s:
        return "veiculos"
    return None


class InfosigaLakeConverter:
    """Converts INFOSIGA-SP traffic collision data into Universal Hive Parquet Lake."""

    def __init__(self, source_id: str = SOURCE_ID) -> None:
        self.source_id = source_id

    def datasets(self) -> list[str]:
        """Return available dataset identifiers."""
        return list(DATASETS)

    def inventory(self, input_dir: Path) -> list[Planned]:
        """O que o conversor faz com cada bruto, para a cobertura da auditoria.

        O grupo ``dicionario`` (dicionario de dados em PDF) e qualquer arquivo que nao
        seja ZIP ou CSV sao ``nao_tabular``: o conversor nao os le e nao ha Parquet a
        cobrar. Versao antiga de um bruto que tem outra mais nova e ``superado``. Os
        demais (ZIP, e CSV solto de uma das tabelas) devem gerar Parquet.
        """
        input_path = Path(input_dir)
        if not input_path.is_dir():
            return []
        arquivos = [
            f
            for f in sorted(input_path.rglob("*"))
            if f.is_file() and not f.name.endswith((".manifest.json", ".tmp"))
        ]
        vigentes = set(select_current(arquivos))
        planned: list[Planned] = []
        for f in arquivos:
            partes = f.relative_to(input_path).parts
            if len(partes) > 1 and partes[0] in _GRUPOS_SEM_DADOS:
                planned.append(Planned(f, skip_reason="nao_tabular"))
            elif f.suffix.lower() not in (".zip", ".csv"):
                planned.append(Planned(f, skip_reason="nao_tabular"))
            elif f not in vigentes:
                planned.append(Planned(f, skip_reason="superado"))
            elif f.suffix.lower() == ".csv":
                planned.append(Planned(f, dataset=_match_table_type(f.name)))
            else:  # ZIP: um Parquet por membro e ano, em ate tres datasets
                planned.append(Planned(f))
        return planned

    def convert(
        self,
        input_dir: Path,
        lake_dir: Path,
        *,
        datasets: Sequence[str] | None = None,
        force: bool = False,
    ) -> ConvertResult:
        res = ConvertResult()
        input_path = Path(input_dir)
        lake_path = Path(lake_dir)

        if not input_path.is_dir():
            res.errors.append(f"diretório '{input_path}' não existe")
            return res

        target_datasets = set(datasets or DATASETS)

        # Initialize writers with partition ["ano"]
        writers: dict[str, LakeWriter] = {}
        for ds in target_datasets:
            if ds not in DATASETS:
                continue
            descriptor = DatasetDescriptor(
                source_id=self.source_id,
                dataset_id=ds,
                alias=ds,
                partition_keys=["ano"],
                partition_types=partition_types_for(["ano"]),
                schema_version=SCHEMA_VERSION,
            )
            writers[ds] = LakeWriter(
                lake_path / self.source_id / ds, descriptor, force=force
            )

        # Find current raw files
        all_raw_files = [
            f
            for f in input_path.rglob("*")
            if f.is_file() and not f.name.endswith(".manifest.json")
        ]
        active_files = select_current(all_raw_files)

        for raw_file in active_files:
            # Pasta do catalogo sem dados de lake (dicionario em PDF).
            partes = raw_file.relative_to(input_path).parts
            if len(partes) > 1 and partes[0] in _GRUPOS_SEM_DADOS:
                continue
            candidatos = writers
            if raw_file.suffix.lower() == ".csv":
                # CSV solto: o dataset sai do nome, sem abrir. CSV de outra tabela
                # (ou de nenhuma) nao e desta tarefa.
                alvo = _match_table_type(raw_file.name)
                if not alvo or alvo not in writers:
                    continue
                candidatos = {alvo: writers[alvo]}
            # Completo no lake: o bruto igual ao registrado nos rodapes, com TODAS
            # as saidas que declarou (um Parquet por membro e ano), e pulado antes
            # de abrir o ZIP ou ler o CSV (o bruto pode estar numa montagem lenta).
            # Um build interrompido deixa saidas faltando e o bruto e reaberto.
            pendentes: dict[str, LakeWriter] = {}
            for ds, w in candidatos.items():
                cv = contrato(ds).version
                if not force and w.origin_complete(raw_file, contract_version=cv):
                    res.skipped += len(
                        w.origin_outputs(raw_file, contract_version=cv) or ()
                    )
                    continue
                pendentes[ds] = w
            if not pendentes:
                continue

            try:
                names = _csv_member_names(raw_file)
            except (OSError, zipfile.BadZipFile) as exc:
                res.errors.append(f"INFOSIGA {raw_file.name}: ZIP ilegivel: {exc}")
                continue
            if names is None:  # CSV solto, sem ZIP
                if raw_file.suffix.lower() != ".csv":
                    continue
                members: list[str | None] = [None]
            else:
                nomes = list(names)
                members = list(nomes)  # `members` aceita None (CSV solto)
                # Nenhum membro reconhecido (o Detran pode renomear os CSVs): sem
                # este erro nada seria convertido e nada seria reportado. Vale para
                # o ZIP inteiro, qualquer que seja o filtro de datasets.
                if not any(_match_table_type(n) for n in nomes):
                    res.errors.append(
                        f"INFOSIGA {raw_file.name}: nenhum membro do ZIP "
                        "reconhecido (o nome precisa conter sinistro, pessoa ou "
                        f"veiculo); membros CSV: {', '.join(nomes) or '(nenhum)'}"
                    )
                    continue
                # Sem filtro de datasets, cada tabela precisa ter ao menos um membro
                # no ZIP: se o Detran renomear só uma (ex.: veiculos_* virar
                # frota_*), o dataset ficaria vazio com ``errors=0``. Os membros
                # reconhecidos seguem sendo convertidos.
                if datasets is None:
                    faltam = [
                        ds
                        for ds in DATASETS
                        if not any(_match_table_type(n) == ds for n in nomes)
                    ]
                    if faltam:
                        res.errors.append(
                            f"INFOSIGA {raw_file.name}: nenhum membro do ZIP para "
                            f"{', '.join(faltam)}; membros CSV: {', '.join(nomes)}"
                        )

            # Membros por dataset, na ordem do ZIP.
            por_dataset: dict[str, list[str | None]] = {}
            for name in members:
                table_type = _match_table_type(name or raw_file.name)
                if table_type and table_type in pendentes:
                    por_dataset.setdefault(table_type, []).append(name)

            for table_type, membros in por_dataset.items():
                self._convert_dataset(
                    pendentes[table_type], raw_file, membros, table_type, res
                )

        return res

    def _convert_dataset(
        self,
        writer: LakeWriter,
        raw_file: Path,
        membros: list[str | None],
        table_type: str,
        res: ConvertResult,
    ) -> None:
        """Converte os membros de um bruto que caem num dataset.

        Cada Parquet escrito declara TODAS as saidas do bruto no dataset (a uniao
        dos anos de todos os membros), para o proximo build so pular o bruto quando
        nenhuma faltar. Com mais de um membro as saidas so se conhecem lendo todos
        antes da primeira escrita (uma passada a mais); com um so, a mesma passada
        planeja e grava. Membro que nao da para planejar (erro determinista) deixa
        o bruto sem declaracao: segue sendo reaberto, e o erro aparece a cada build.
        """
        saidas: list[str] | None = None
        planejados = membros
        if len(membros) > 1:
            uniao: set[str] = set()
            planejados = []
            falhou = False
            for name in membros:
                label = name or raw_file.name
                key = composite_file_key(raw_file, name).lower()
                try:
                    with _member_as_utf8(raw_file, name) as csv_path:
                        plano = _planejar(csv_path, label, table_type)
                except Exception as exc:
                    falhou = True
                    res.errors.append(
                        f"Erro ao converter INFOSIGA {label} em {raw_file.name}: "
                        f"{_one_line(exc)}"
                    )
                    continue
                planejados.append(name)
                if plano is not None:
                    uniao.update(output_id({"ano": y}, key) for y in plano[1])
            saidas = None if falhou or not uniao else sorted(uniao)

        for name in planejados:
            label = name or raw_file.name
            # Cada membro e um arquivo de origem proprio no lake (chave composta
            # zip+membro): com a chave so do ZIP o LakeWriter tomaria os membros
            # seguintes (mesmo sha256) por ja convertidos.
            key = composite_file_key(raw_file, name).lower()
            try:
                with _member_as_utf8(raw_file, name) as csv_path:
                    plano = _planejar(csv_path, label, table_type)
                    if plano is None:
                        continue
                    lf, anos = plano
                    declaradas = saidas
                    if len(membros) == 1:
                        declaradas = [output_id({"ano": y}, key) for y in anos]
                    self._escrever_anos(
                        writer,
                        raw_file,
                        key,
                        lf,
                        anos,
                        label,
                        declaradas,
                        res,
                        table_type,
                    )
            except Exception as exc:
                res.errors.append(
                    f"Erro ao converter INFOSIGA {label} em {raw_file.name}: "
                    f"{_one_line(exc)}"
                )

    @staticmethod
    def _escrever_anos(
        writer: LakeWriter,
        raw_file: Path,
        key: str,
        lf: pl.LazyFrame,
        anos: list[int | None],
        label: str,
        declaradas: list[str] | None,
        res: ConvertResult,
        table_type: str,
    ) -> None:
        """Escreve um membro, uma particao ``ano`` por vez (streaming, lazy)."""
        colunas = lf.collect_schema().names()
        contract = (
            _contrato_com_periodo(table_type)
            if "periodo_arquivo" in colunas
            else contrato(table_type)
        )
        for year in anos:
            part = lf.filter(
                pl.col("ano").is_null() if year is None else pl.col("ano") == year
            )
            if year is None:
                n = part.select(pl.len()).collect().item()
                logger.warning(
                    "INFOSIGA %s: %d linha(s) sem ano valido na particao de "
                    "quarentena ano=__HIVE_DEFAULT_PARTITION__",
                    label,
                    n,
                )
            written = writer.write_polars(
                part.drop("ano"),
                src=raw_file,
                partitions={"ano": year},
                file_key_name=key,
                contract=contract,
                converter=f"infosiga-fetcher {__version__}",
                origin_outputs=declaradas,
            )
            if written.status == "skipped":
                res.skipped += 1
            else:
                res.converted += 1


def _planejar(
    csv_path: Path, label: str, table_type: str
) -> tuple[pl.LazyFrame, list[int | None]] | None:
    """Quadro lazy do membro com a coluna ``ano`` e os anos que ele grava.

    ``None`` para membro sem linhas (nao grava nada). Os anos saem da coluna da
    data do sinistro por linha, ou da faixa do nome do arquivo.
    """
    # Tudo como texto (convencao do lake): o esquema nao depende de quantas
    # linhas a inferencia viu e ids/codigos nao perdem zeros a esquerda.
    lf = pl.scan_csv(csv_path, separator=";", infer_schema=False, encoding="utf8")
    columns = lf.collect_schema().names()
    lf = lf.rename({c: _norm_col(c) for c in columns})
    names = [_norm_col(c) for c in columns]
    if lf.head(1).collect().height == 0:
        return None

    periodo = _periodo(label)
    source = next((c for c in _ANO_COLUMNS if c in names), None)
    if source is not None:
        # Ano do sinistro, por linha. Linha sem ano valido NAO ganha ano
        # inventado: vai para a particao de quarentena (ano nulo).
        ano = (
            pl.col(source)
            .str.extract(r"(?:^|\D)(\d{4})(?:\D|$)", 1)
            .cast(pl.Int32, strict=False)
        )
        ano = pl.when(ano.is_between(_ANO_MIN, _ANO_MAX)).then(ano)
    elif table_type != "sinistros" and periodo is not None:
        # pessoas/veiculos sem data do sinistro: particao = ano inicial da faixa
        # do arquivo (periodo), registrada em ``periodo_arquivo``.
        ano = pl.lit(periodo[0], dtype=pl.Int32)
        lf = lf.with_columns(
            pl.lit(f"{periodo[0]}-{periodo[1]}").alias("periodo_arquivo")
        )
    else:
        raise ValueError(
            "sem coluna de ano do sinistro "
            f"({'/'.join(_ANO_COLUMNS)}) nem faixa de anos no nome do arquivo"
        )
    lf = lf.with_columns(ano.cast(pl.Int32).alias("ano"))

    anos = lf.select("ano").unique().collect()["ano"].to_list()
    return lf, sorted(anos, key=lambda y: (y is None, y))


converter = InfosigaLakeConverter()
