# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [0.7.4] - 2027-01-01

### Alterado

- A base do catálogo passa a vir do `quantilica-core`; ids, URLs, nomes de arquivo e o plano do `check` não mudam.

## [0.7.3] - 2027-01-01

### Alterado

- A leitura dos CSVs de dentro do ZIP e a sua transcodificação para UTF-8 passa a vir do `quantilica-analytics`; o que chega ao lake não muda. O extra `analysis` passa a exigir `quantilica-analytics>=0.32.0`.

## [0.7.2] - 2027-01-01

### Removido

- Auxiliar de catálogo `annual_datasets`, sem chamador, no módulo interno `_catalog_base`. O catálogo não muda.

### Corrigido

- No Windows, a CLI autônoma volta a expandir `~`, variáveis de ambiente e curingas nos argumentos. O piso sobe para `quantilica-core>=0.45.0`.

## [0.7.1] - 2026-12-29

### Alterado

- **O que era cópia local passa a vir do `quantilica-core` e do `quantilica-analytics`.** `cli.py` usa `load_host_app`/`standalone_main`; o `convert` do plugin vem de `lazy_lake_convert`; `contrato()` e a mensagem de erro em uma linha usam `load_packaged_contract` e `one_line` do `quantilica-analytics`; os quatro testes de molde (identidade, CLI autônoma, `convert` sem o extra e documentação) viram uma classe de `quantilica.core.testing`. Nenhum comportamento muda; a CLI autônoma deixa de alterar `sys.argv`. Os pisos sobem para `quantilica-core>=0.40.0` e `quantilica-analytics>=0.25.0`.

## [0.7.0] - 2026-12-28

### Corrigido

- `lake`: o tratador de bytes que o cp1252 deixa indefinidos (0x81, 0x8D, 0x8F, 0x90, 0x9D) nunca valia, porque o CPython reporta esse erro como `charmap`; um CSV com um desses bytes virava erro de conversão em vez de passar o byte como o caractere C1 de mesmo código.

### Removido

- `infosiga_fetcher.client` (`InfosigaClient`, com `download_dados` e `download_dicionario`): nenhum código o usava; o `sync` e o `download` baixam pelo `HttpClient` do `quantilica-core` via `FetcherApp`. Para baixar os ZIPs direto da fonte, use `quantilica infosiga sync` ou o `HttpClient` do `quantilica-core` com as URLs de `infosiga_fetcher.constants`.

## [0.6.0] - 2026-12-22

### Adicionado

- **Contrato de colunas por dataset** (`src/infosiga_fetcher/contratos/<dataset_id>.columns.toml`, empacotado com o fetcher e lido por `infosiga_fetcher.lake.contrato()`): nomes descritivos, nome na fonte, tipo, formato, sentinelas, descrição e unidade de cada coluna dos três datasets (`sinistros`, `pessoas` e `veiculos`). A tabela Variáveis das páginas em `docs/datasets/` passa a derivar dele.
- Testes do lake tipado (contratos empacotados, conversão por dataset, sentinelas, indicadores, falhas de cast e reconversão) e da política de frescor declarada e do carimbo do nome do bruto.

### Alterado

- `storage`: o token de partição trimestral deixa de usar zero à esquerda (`AAAA-T1` em vez de `AAAA-T01`), alinhando `DataRepository.path_for_entry` à convenção de nomes do projeto (nenhum arquivo coletado usava partição trimestral).

- **BREAKING (para quem lê o lake): o Parquet passa a ser tipado e os nomes das colunas mudam** (`contract_version` 2, `quantilica.schema_version` 2). Datas viram `date` (inclusive os agrupamentos ano/mês, como primeiro dia do mês), a hora do dia do sinistro (`hora_sinistro`, `HH:MM` na fonte) vira `time` (`time64[us]`, com precisão de minuto), anos, meses, dias, idade e contagens viram `int32`, coordenadas viram `float64` e os indicadores `S`/`N` viram lógicos; códigos e identificadores continuam texto, com zeros à esquerda. Exemplos de nomes: `id_sinistro` → `codigo_sinistro`, `id_pessoa` → `codigo_pessoa`, `cod_ibge` → `codigo_municipio_ibge`, `municipio` → `nome_municipio`, `ano_mes_sinistro` → `data_competencia`, `ano_mes_obito` → `data_competencia_obito`, `ano_fab` → `ano_fabricacao`, `tp_sinistro_primario` → `tipo_sinistro_primario`, `qtd_*` → `quantidade_*` e `tp_sinistro_*` → `possui_*`. Um lake gerado por versões anteriores precisa ser reconstruído (`convert --force` não basta: misturaria colunas antigas e novas).
- Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar, com o nome da coluna na mensagem; antes ela era gravada como texto.
- O extra `analysis` passa a depender de um `quantilica-analytics` (e de um `quantilica-core`) com contrato de colunas tipado (`DataContract.from_toml`, `SCHEMA_VERSION`); os pisos de versão são fixados na release.
- A mensagem de erro de conversão de um arquivo passa a ter todas as linhas do erro do motor (antes, só a primeira), para que a coluna que falhou apareça.
- O pulo de bruto já convertido passa a conferir a versão do contrato no rodapé do lake: um contrato editado reconverte o arquivo.

## [0.5.0] - 2026-12-06

### Adicionado

- O sidecar de cada arquivo passa a registrar `source_meta.modified_source = "coleta"`: o servidor do Infosiga não manda `Last-Modified` nem `ETag`, e assim a ausência de data deixa de parecer "não sabemos". Vale para o `sync` (exige um `quantilica-cli` com `FetcherApp.default_modified_source`; com um mais antigo o atributo é ignorado) e para os downloads diretos do cliente, que passam `modified_source="coleta"` e por isso pedem `quantilica-core>=0.29.0`.

### Corrigido

- `InfosigaClient.download_dados` e `download_dicionario` chamavam `HttpClient.download_with_manifest` com argumentos que ele não aceita (`manifest_path`) e sem os obrigatórios (`source_id`, `dataset_id`, `producer`), levantando `TypeError`; agora usam a assinatura atual e devolvem o `Path` do arquivo (o manifesto fica no sidecar).
- Os aliases de grupo passam ao SDK como `alias -> [grupo]`, o formato que ele espera.

### Alterado

- Piso de `quantilica-core` sobe para 0.29.0 (dependência base e extra `docs`; antes 0.28.2): o `select_current` passa a preservar o tipo `Path`, e o pyright bloqueante do CI depende disso.
- O CI passa a rodar o pyright como verificação bloqueante.

## [0.4.0] - 2026-11-28

### Corrigido

- `lake`: diretório de entrada ausente passa a ser erro do `ConvertResult` (antes devolvia resultado vazio sem erro e o `convert` saía 0).
- `lake`: ZIP sem nenhum membro reconhecido (o conversor só aceita CSVs com "sinistro", "pessoa" ou "veiculo" no nome) passa a ser erro do arquivo, com a lista dos membros CSV na mensagem. Antes, se o Detran renomeasse os CSVs, nada era convertido e nada era reportado. Membro reconhecido de um dataset não pedido (`--dataset`) continua não sendo erro.
- `lake`: sem `--dataset` (todos os datasets), cada tabela precisa ter ao menos um membro no ZIP; a que não tiver (ex.: `veiculos_*` renomeado para `frota_*`) vira erro do arquivo, com a lista de membros, e as outras seguem sendo convertidas. Antes bastava um membro reconhecido de qualquer tabela para o ZIP passar e a tabela renomeada ficava vazia com `errors=0`. Com `--dataset`, quem pede só o que existe não recebe erro.

### Removido

- `InfosigaClient.get_min_max_dates`: devolvia `{}` tanto para erro quanto para resposta vazia e nenhum código a chamava (a consulta ao endpoint `minMaxDates` segue documentada em `docs/`, só como referência manual). A constante `INFOSIGA_MIN_MAX_DATES_URL` permanece.

## [0.3.2] - 2026-11-24

### Corrigido

- `lake`: o conversor passa a ter `inventory()`, e a auditoria do lake deixa de acusar `sem_parquet` no `dicionario/dicionario_dados@AAAAMMDD.zip` vigente. O grupo `dicionario` (dicionário de dados em PDF) nunca vai ao lake no conversor, mas sem inventário a auditoria o contava como arquivo de fonte com conversor e cobrava um Parquet que não existe. Agora o inventário o declara `nao_tabular`, junto com qualquer arquivo que não seja ZIP ou CSV; a versão antiga de um bruto que tem outra mais nova é `superado`; o ZIP de dados e o CSV solto de uma das três tabelas seguem esperando Parquet, e o CSV de tabela desconhecida também (a auditoria o acusa). O `convert` não muda.

## [0.3.1] - 2026-11-19

### Adicionado

- Testes: identidade do registro conferida.

### Alterado

- CI e infraestrutura alinhados ao template (fetcher-template v0.2.1).

### Corrigido

- `lake`: o build sem mudança não lê mais o bruto. Antes de abrir o ZIP ou transcodificar o CSV, confere pelos rodapés do lake (`LakeWriter.origin_complete`, que usa o sha256 do sidecar) se o bruto já está em dia e com todas as saídas, e, estando, só conta `skipped` pelas saídas declaradas (`origin_outputs`), sem varrer o membro nem calcular o hash. Cada Parquet declara as saídas do bruto no dataset (a união dos anos de todos os membros do ZIP): uma conversão interrompida num ano ou membro deixa de virar pulo permanente, e o bruto é reaberto até completar; lake gravado antes da declaração reconverte uma vez. Membro com erro determinístico continua aparecendo a cada build. O CSV solto de outra tabela, os sidecars e o grupo `dicionario` deixam de ser abertos. Mesma contagem de `converted`/`skipped`/`errors`; `force` e bruto novo seguem convertendo. Com mais de um membro por dataset no ZIP, a conversão faz uma passada a mais para listar os anos antes de gravar. Exige `quantilica-analytics>=0.15.0`.
- CI: o pyproject declara o PyPI antes do índice Quantilica (`[[tool.uv.index]]`), e o workflow perde `--index` e `--index-strategy`. Com a estratégia padrão `first-index`, o `uv sync` só consulta o índice para o que não está no PyPI (`quantilica-analytics`) e deixa de receber o 503 intermitente que o GitHub Pages devolve a caminhos inexistentes.

## [0.3.0] - 2026-11-14

### Adicionado
- O fetcher declara os fatos da fonte (`FetcherInfo`: id canônico, apelidos, órgão, licença, página e cadência) para o registro de fetchers da Quantilica.

### Alterado
- Requer `quantilica-core>=0.19.0` (e `quantilica-cli>=0.17.0` como host).
- `FetcherInfo.licenca` passa a declarar a licença da fonte: Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016.

## [0.2.1] - 2026-11-09

### Adicionado
- Documentação dos dados em `docs/`: página da fonte, páginas dos datasets `sinistros`, `pessoas` e `veiculos` com dicionário de todas as variáveis (a partir do dicionário oficial v1.8) e esquemas de referência do lake, verificados por `tests/test_docs.py`.

## [0.2.0] - 2026-11-04

### Corrigido
- Lake: cada membro de um ZIP vira um arquivo de origem próprio (chave composta
  `zip__membro`). Antes, `veiculos_2015-2021` e `veiculos_2022-2024` do mesmo ZIP
  compartilhavam sha256 e partição, e o `LakeWriter` descartava o segundo.
- Lake: `veiculos` (e `pessoas`) deixam de ser particionados por `ano_fab` (ano de
  fabricação). A partição `ano` vem de `data_sinistro`/`ano_sinistro` por linha; sem
  essas colunas, do ano inicial da faixa do arquivo (coluna `periodo_arquivo`). Linha
  sem ano válido vai para `ano=__HIVE_DEFAULT_PARTITION__` (quarentena), não mais para
  2015 (`fill_null(2015)` removido).
- Lake: leitura membro a membro em streaming, decodificação cp1252 estrita (sem
  `errors="replace"`), colunas lidas como texto (sem inferência com 5000 linhas) e
  `skipped` contado à parte.
- Sem o extra `analysis`, o comando `convert` termina com código 1 e a instrução de instalação (`quantilica install infosiga --extra analysis`), sem traceback.

## [0.1.0] - 2026-11-01

### Adicionado
- Versão inicial do pacote `infosiga-fetcher` (`quantilica infosiga`).
- Suporte a `list`, `check`, `sync` e verificação de frescor via SDK `FetcherApp`.

- Conversor Universal Hive Parquet Lake com `DatasetSpec` em `lake.py`.

