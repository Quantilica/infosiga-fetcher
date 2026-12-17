# infosiga-fetcher

[![CI](https://github.com/Quantilica/infosiga-fetcher/actions/workflows/test.yml/badge.svg)](https://github.com/Quantilica/infosiga-fetcher/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

Coletor e conversor Lake Hive para dados abertos de **Sistema de Informações Gerenciais de Sinistros de Trânsito de SP (INFOSIGA-SP)** (`infosiga`), parte do ecossistema [Quantilica](https://quantilica.com).

## Instalação

### Via CLI Quantilica (recomendado)

```bash
quantilica install infosiga
```

Para instalar com suporte à conversão Parquet Lake:

```bash
quantilica install infosiga --extra analysis
```

### Como biblioteca Python

```bash
uv add infosiga-fetcher --index https://index.quantilica.com/simple/
```

Com o extra de análise analítica:

```bash
uv add 'infosiga-fetcher[analysis]' --index https://index.quantilica.com/simple/
```

## Uso via CLI

```bash
# Listar conjuntos disponíveis
quantilica infosiga list

# Verificar novos arquivos e frescor
quantilica infosiga check

# Sincronizar arquivos para o diretório local bruto
quantilica infosiga sync -o /data/infosiga

# Converter acervo bruto para o Universal Hive Parquet Lake
quantilica infosiga convert -i /data/infosiga --lake /data/lake
```

## Conversão para o lake (Parquet)

Com o extra `analysis`, o comando `convert` lê o ZIP de dados do Infosiga (CSV cp1252, separador ponto e vírgula, um membro por tabela e faixa de anos) e grava um Parquet por membro e ano, particionado por `ano`, para os três datasets: `sinistros`, `pessoas` e `veiculos`. O layout é Hive, legível por DuckDB, Polars, PyArrow e Spark:

```text
lake/infosiga/sinistros/
  _dataset.json
  ano=2025/dados_infosiga__sinistros_2025_2026.parquet
  ano=2026/dados_infosiga__sinistros_2025_2026.parquet
lake/infosiga/pessoas/...
lake/infosiga/veiculos/...
```

- `-i/--input`: diretório do acervo bruto (a árvore com `dados/` e `dicionario/` criada por `sync`).
- `--lake`: raiz do lake (padrão: variável de ambiente `QUANTILICA_LAKE_DIR`).
- `--dataset`: limita a conversão a um ou mais datasets (`sinistros`, `pessoas`, `veiculos`; repetível).
- `--force`: reconverte mesmo que o bruto já esteja no lake.

O Parquet é **tipado** e tem nomes descritivos em português (`id_sinistro` → `codigo_sinistro`, `municipio` → `nome_municipio`, `ano_mes_sinistro` → `data_competencia`, `qtd_gravidade_fatal` → `quantidade_pessoas_gravidade_fatal`, `tp_sinistro_colisao_frontal` → `possui_colisao_frontal`). Datas viram `date`, anos, meses, dias e quantidades viram `int32`, coordenadas viram `float64` e os indicadores `S`/`N` viram lógicos; códigos e identificadores continuam texto, preservando zeros à esquerda. No `pessoas` e no `veiculos` antigos, sem data do sinistro, a partição `ano` vem da faixa de anos do nome do arquivo e uma coluna `periodo_arquivo` registra a faixa. A coluna `ano` não fica dentro do Parquet: o leitor a obtém do nome do diretório.

#### Contrato de colunas

Cada dataset tem um contrato de colunas, um arquivo `contratos/<dataset_id>.columns.toml` empacotado com o fetcher. Ele é a fonte única de nomes e tipos: diz o nome da coluna no lake, o nome na fonte, o tipo, o formato da data, as sentinelas que viram nulo e a descrição e a unidade que alimentam a documentação. O conversor o lê por `infosiga_fetcher.lake.contrato(dataset_id)` e o aplica na escrita do Parquet; o rodapé do arquivo registra `quantilica.schema_version`, `quantilica.contract.version` e a contagem de valores que viraram nulo por falha de conversão (`quantilica.cast_nulls`).

- Uma coluna do CSV que o contrato não declara **faz a conversão do arquivo falhar**, com o nome da coluna na mensagem: declare-a no contrato (e suba `contract_version`) antes de reconverter.
- Um valor que não converte para o tipo derruba o arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e é contado no rodapé.
- Mudar o contrato (versão ou conteúdo) faz o próximo `convert` reconverter os arquivos, sem `--force`.
- A hora do dia do sinistro, `hora_sinistro` (`HH:MM` na fonte), é do tipo `time` (`time64[us]` no Parquet), com precisão de minuto. Seguem como texto `numero_logradouro` (texto livre, muitas vezes com ponto decimal como `100.0`), além de códigos e nomes.

A conversão é idempotente: um bruto cujo `sha256` já está no lake é pulado, e a mensagem de erro de conversão traz a coluna que falhou. CSVs sem as colunas esperadas (por exemplo, uma página HTML de erro salva como CSV) são recusados e listados no relatório final, e o comando sai com código 1.

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Licença

Distribuído sob licença MIT. Consulte [LICENSE](LICENSE) para mais detalhes.
