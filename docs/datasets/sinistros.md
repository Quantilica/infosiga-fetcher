---
dataset:
  id: sinistros
  fonte: infosiga
  titulo: Sinistros de trânsito de São Paulo (Infosiga.SP)
  resumo: Registros de sinistros de trânsito no estado de São Paulo (fatais, não fatais e notificações), um por ocorrência, com local, data, tipo e quantidade de veículos e vítimas.
  orgao: Departamento Estadual de Trânsito de São Paulo (Detran-SP), Infosiga.SP
  pagina_oficial: https://infosiga.detran.sp.gov.br/
  licenca: "não informado pela fonte; o portal consultado não traz licença nem termo de uso legíveis (conferido em 2026-11-09)"
  periodicidade: "não informada pela fonte; em 2026-11-09 o painel indicava dados de 2015-01-01 a 2026-09-30 (endpoint minMaxDates) e o dicionário vigente é a versão 1.8 de 15/10/2026"
  cobertura: {inicio: 2014-12, fim: em-curso}
  unidade: um sinistro de trânsito (ocorrência)
  granularidade: {espacial: município (com latitude e longitude do local), temporal: dia}
  formato_bruto: "CSV dentro do ZIP dados_infosiga.zip, cp1252, separador ponto e vírgula, um arquivo por faixa de anos (sinistros_2015-2021, sinistros_2022-2024 e sinistros_2025-2026)"
  lake: {estado: convertido, particoes: [ano], chave: [codigo_sinistro], colunas: 50}
  unidades_de_medida:
    ano_sinistro: ano
    mes_sinistro: mês
    dia_sinistro: dia
    latitude: graus decimais
    longitude: graus decimais
    quantidade_pedestres: pessoas
    quantidade_bicicletas: veículos
    quantidade_motocicletas: veículos
    quantidade_automoveis: veículos
    quantidade_onibus: veículos
    quantidade_caminhoes: veículos
    quantidade_veiculos_outros: veículos
    quantidade_veiculos_nao_disponivel: veículos
    quantidade_pessoas_gravidade_fatal: pessoas
    quantidade_pessoas_gravidade_grave: pessoas
    quantidade_pessoas_gravidade_leve: pessoas
    quantidade_pessoas_gravidade_ileso: pessoas
    quantidade_pessoas_gravidade_nao_disponivel: pessoas
  dados_pessoais: nenhum
  eras:
    - {desde: 2019-01, mudanca: "Até 2018 os arquivos trazem só sinistros fatais; desde 2019-01 também constam sinistros não fatais e notificações (conferido nos arquivos)"}
  revisado_em: 2026-12-17
  versao_fetcher: 0.2.0
---

# Sinistros de trânsito de São Paulo (Infosiga.SP)

## Resumo

Um registro por sinistro de trânsito no estado de São Paulo, como o Infosiga.SP (sistema do Detran-SP) o publica: natureza do registro (fatal, não fatal ou notificação), data, hora, local (logradouro, município, coordenadas), características da via, tipo principal e subtipos do sinistro e contagens de veículos e de pessoas por gravidade. Serve para estudar a distribuição espacial e temporal dos sinistros e de suas vítimas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `infosiga/sinistros` |
| Órgão | Departamento Estadual de Trânsito de São Paulo (Detran-SP), Infosiga.SP |
| Página oficial | https://infosiga.detran.sp.gov.br/ |
| Licença | não informado pela fonte; o portal consultado não traz licença nem termo de uso legíveis (conferido em 2026-11-09) |
| Periodicidade | não informada pela fonte; em 2026-11-09 o painel indicava dados de 2015-01-01 a 2026-09-30 (endpoint minMaxDates) e o dicionário vigente é a versão 1.8 de 15/10/2026 |
| Cobertura | 2014-12 a em-curso |
| Unidade (uma linha) | um sinistro de trânsito (ocorrência) |
| Granularidade | espacial: município (com latitude e longitude do local); temporal: dia |
| Formato bruto | CSV dentro do ZIP dados_infosiga.zip, cp1252, separador ponto e vírgula, um arquivo por faixa de anos (sinistros_2015-2021, sinistros_2022-2024 e sinistros_2025-2026) |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `codigo_sinistro` |
| Colunas | 50 |
| Unidades de medida | `ano_sinistro`: ano; `mes_sinistro`: mês; `dia_sinistro`: dia; `latitude`: graus decimais; `longitude`: graus decimais; `quantidade_pedestres`: pessoas; `quantidade_bicicletas`: veículos; `quantidade_motocicletas`: veículos; `quantidade_automoveis`: veículos; `quantidade_onibus`: veículos; `quantidade_caminhoes`: veículos; `quantidade_veiculos_outros`: veículos; `quantidade_veiculos_nao_disponivel`: veículos; `quantidade_pessoas_gravidade_fatal`: pessoas; `quantidade_pessoas_gravidade_grave`: pessoas; `quantidade_pessoas_gravidade_leve`: pessoas; `quantidade_pessoas_gravidade_ileso`: pessoas; `quantidade_pessoas_gravidade_nao_disponivel`: pessoas |
| Dados pessoais | nenhum |
| Eras | 2019-01: Até 2018 os arquivos trazem só sinistros fatais; desde 2019-01 também constam sinistros não fatais e notificações (conferido nos arquivos) |
| Revisado em | 2026-12-17 |
| Versão do fetcher | 0.2.0 |

## Origem e coleta

- O fetcher baixa `https://infosiga.detran.sp.gov.br/painel/download/file/dados_infosiga.zip`, um único ZIP que traz as três tabelas (sinistros, pessoas e veículos) em nove CSV: um por tabela e faixa de anos (`2015-2021`, `2022-2024` e `2025-2026`). No bruto o arquivo é `dados_infosiga.zip`, com a data da coleta nas cópias de cada versão.
- O dicionário de dados oficial é publicado à parte (`Infosiga_dicionario_dados.zip`, três PDF, um por tabela) e é guardado no bruto, sem conversão.
- O ZIP é o mesmo para as três tabelas; cada dataset do lake converte os arquivos cujo nome traz a tabela (`sinistro`, `pessoa` ou `veiculo`).

## Conteúdo

- Uma linha por sinistro. Conferido no ZIP coletado, versão do fetcher 0.2.0: 1.450.961 sinistros, de 2014-12-21 a 2026-09-30, mais 11 linhas na partição `ano=2014` (21 a 31/12/2014). Por ano: 2015 5.951; 2016 5.314; 2017 5.071; 2018 4.870; 2019 174.589; 2020 157.889; 2021 181.876; 2022 192.157; 2023 208.034; 2024 198.688; 2025 190.239; 2026 126.272 (até 30/09).
- Por `tipo_registro` desde 2019: `SINISTRO NAO FATAL`, `NOTIFICACAO` e `SINISTRO FATAL` (por exemplo, em 2024: 129.747, 63.105 e 5.836). Entre 2015 e 2018 só há `SINISTRO FATAL`.
- A cobertura espacial é o estado de São Paulo: 645 municípios e 16 regiões administrativas na conversão.
- O dicionário oficial vigente é a versão 1.8, de 15/10/2026.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: a coluna "Na fonte" mostra o cabeçalho do CSV, a "Tipo" o tipo gravado no Parquet e a "Descrição" e "Unidade / códigos" vêm do contrato, que segue o Dicionário de dados oficial v1.8 (15/10/2026) da tabela `sinistros`.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `codigo_sinistro` | `id_sinistro` | texto | Identificador único do sinistro (chave primária e chave estrangeira nas tabelas de pessoas e veículos). | — | — |
| `tipo_registro` | `tipo_registro` | texto | Natureza do registro: SINISTRO FATAL, SINISTRO NAO FATAL ou NOTIFICACAO. | — | — |
| `data_sinistro` | `data_sinistro` | data | Data em que ocorreu o sinistro. | — | — |
| `ano_sinistro` | `ano_sinistro` | inteiro | Ano do sinistro, como a fonte publica (quatro dígitos). | ano | — |
| `mes_sinistro` | `mes_sinistro` | inteiro | Mês do sinistro (1 a 12). | mês | — |
| `dia_sinistro` | `dia_sinistro` | inteiro | Dia do sinistro (1 a 31). | dia | — |
| `hora_sinistro` | `hora_sinistro` | hora | Hora do dia do sinistro, com precisão de minuto (horário local); nula em parte dos registros. | — | — |
| `data_competencia` | `ano_mes_sinistro` | data | Mês de referência do sinistro (primeiro dia do mês), a partir do agrupamento ano/mês AAAA/MM da fonte. | — | — |
| `dia_da_semana` | `dia_da_semana` | texto | Dia da semana do sinistro (por exemplo, Domingo ou Segunda-feira). | — | — |
| `turno` | `turno` | texto | Turno do dia do sinistro: MADRUGADA, MANHA, TARDE, NOITE ou NAO DISPONIVEL. | — | — |
| `logradouro` | `logradouro` | texto | Logradouro onde ocorreu o sinistro, texto livre da fonte; pode ser nulo. | — | — |
| `numero_logradouro` | `numero_logradouro` | texto | Número do logradouro onde ocorreu o sinistro, como a fonte publica (texto livre, muitas vezes com ponto decimal, como 100.0); pode ser nulo. | — | — |
| `tipo_via` | `tipo_via` | texto | Tipo da via onde ocorreu o sinistro: ESTRADAS E RODOVIAS, VIAS URBANAS ou NAO DISPONIVEL. | — | — |
| `tipo_local` | `tipo_local` | texto | Tipo de local onde ocorreu o sinistro: PUBLICO, PRIVADO ou NAO DISPONIVEL. | — | — |
| `latitude` | `latitude` | número | Latitude do local do sinistro em WGS 84 (graus decimais); pode ser nula. | graus decimais | — |
| `longitude` | `longitude` | número | Longitude do local do sinistro em WGS 84 (graus decimais); pode ser nula. | graus decimais | — |
| `codigo_municipio_ibge` | `cod_ibge` | texto | Código do município no IBGE (sete dígitos, preservados como texto). | — | — |
| `nome_municipio` | `municipio` | texto | Nome do município onde ocorreu o sinistro, em maiúsculas e sem acento, como a fonte publica. | — | — |
| `regiao_administrativa` | `regiao_administrativa` | texto | Região administrativa onde ocorreu o sinistro, conforme a divisão territorial estadual. | — | — |
| `administracao` | `administracao` | texto | Órgão responsável pela administração da via (PREFEITURA, CONCESSIONÁRIA, DER, ARTESP, DNIT ou NAO DISPONIVEL); pode ser nulo. | — | — |
| `conservacao` | `conservacao` | texto | Órgão responsável pela conservação da via, na mesma regra de administracao; pode ser nulo. | — | — |
| `circunscricao` | `circunscricao` | texto | Órgão que possui a circunscrição da via: MUNICIPAL, ESTADUAL, FEDERAL ou NAO DISPONIVEL; pode ser nulo. | — | — |
| `tipo_sinistro_primario` | `tp_sinistro_primario` | texto | Classificação principal do tipo de sinistro: ATROPELAMENTO, COLISAO, CHOQUE, OUTROS ou NAO DISPONIVEL. | — | — |
| `quantidade_pedestres` | `qtd_pedestre` | inteiro | Quantidade de pedestres envolvidos no sinistro; nula quando não há pedestre na ocorrência. | pessoas | — |
| `quantidade_bicicletas` | `qtd_bicicleta` | inteiro | Quantidade de bicicletas envolvidas no sinistro; nula quando não há. | veículos | — |
| `quantidade_motocicletas` | `qtd_motocicleta` | inteiro | Quantidade de motocicletas envolvidas no sinistro; nula quando não há. | veículos | — |
| `quantidade_automoveis` | `qtd_automovel` | inteiro | Quantidade de automóveis envolvidos no sinistro; nula quando não há. | veículos | — |
| `quantidade_onibus` | `qtd_onibus` | inteiro | Quantidade de ônibus envolvidos no sinistro; nula quando não há. | veículos | — |
| `quantidade_caminhoes` | `qtd_caminhao` | inteiro | Quantidade de caminhões envolvidos no sinistro; nula quando não há. | veículos | — |
| `quantidade_veiculos_outros` | `qtd_veic_outros` | inteiro | Quantidade de veículos de outros tipos não especificados envolvidos no sinistro; nula quando não há. | veículos | — |
| `quantidade_veiculos_nao_disponivel` | `qtd_veic_nao_disponivel` | inteiro | Quantidade de veículos não classificados ou com tipo não informado; nula quando não há. | veículos | — |
| `quantidade_pessoas_gravidade_fatal` | `qtd_gravidade_fatal` | inteiro | Pessoas envolvidas com lesão fatal (morte no local ou até 30 dias após a ocorrência); nula quando não há. | pessoas | — |
| `quantidade_pessoas_gravidade_grave` | `qtd_gravidade_grave` | inteiro | Pessoas envolvidas com lesão classificada como grave; nula quando não há. | pessoas | — |
| `quantidade_pessoas_gravidade_leve` | `qtd_gravidade_leve` | inteiro | Pessoas envolvidas com lesão classificada como leve; nula quando não há. | pessoas | — |
| `quantidade_pessoas_gravidade_ileso` | `qtd_gravidade_ileso` | inteiro | Pessoas envolvidas ilesas; nula quando não há. | pessoas | — |
| `quantidade_pessoas_gravidade_nao_disponivel` | `qtd_gravidade_nao_disponivel` | inteiro | Pessoas envolvidas com tipo de lesão não informado; nula quando não há. | pessoas | — |
| `possui_atropelamento_pedestre` | `tp_sinistro_atrop_pedestre` | lógico | Verdadeiro quando o sinistro envolve atropelamento de pedestre (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_atropelamento_vitima_fora_veiculo` | `tp_sinistro_atrop_vitima_fora_veic` | lógico | Verdadeiro quando o sinistro envolve atropelamento de vítima fora do veículo (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_colisao_frontal` | `tp_sinistro_colisao_frontal` | lógico | Verdadeiro quando o sinistro envolve colisão frontal (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_colisao_traseira` | `tp_sinistro_colisao_traseira` | lógico | Verdadeiro quando o sinistro envolve colisão traseira (S na fonte); sem valores preenchidos nos arquivos conferidos. | — | — |
| `possui_colisao_lateral` | `tp_sinistro_colisao_lateral` | lógico | Verdadeiro quando o sinistro envolve colisão lateral (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_colisao_transversal` | `tp_sinistro_colisao_transversal` | lógico | Verdadeiro quando o sinistro envolve colisão transversal (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_colisao_outros` | `tp_sinistro_colisao_outros` | lógico | Verdadeiro quando o sinistro envolve outro tipo de colisão (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_choque` | `tp_sinistro_choque` | lógico | Verdadeiro quando o sinistro envolve choque (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_atropelamento_animal` | `tp_sinistro_atrop_animal` | lógico | Verdadeiro quando o sinistro envolve atropelamento de animal (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_capotamento` | `tp_sinistro_capotamento` | lógico | Verdadeiro quando o sinistro envolve capotamento (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_engavetamento` | `tp_sinistro_engavetamento` | lógico | Verdadeiro quando o sinistro envolve engavetamento (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_tombamento` | `tp_sinistro_tombamento` | lógico | Verdadeiro quando o sinistro envolve tombamento (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_outro_tipo_sinistro` | `tp_sinistro_outros` | lógico | Verdadeiro quando o sinistro é de outro tipo não listado (S na fonte); nulo quando o tipo não se aplica. | — | — |
| `possui_tipo_sinistro_nao_disponivel` | `tp_sinistro_nao_disponivel` | lógico | Verdadeiro quando a classificação do tipo de sinistro não está disponível (S na fonte); nulo quando o tipo não se aplica. | — | — |

## No lake

- Dataset `infosiga/sinistros`, particionado por `ano`; um Parquet por arquivo CSV de origem e ano.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/sinistros.columns.toml`), que também guarda o nome de cada coluna na fonte. Uma coluna nova na fonte faz a conversão falhar até o contrato declará-la.
- Tipos: `data_sinistro` e `data_competencia` são `date` (o contrato lê `dd/mm/aaaa` e `aaaa/mm` e grava o primeiro dia do mês); `ano_sinistro`, `mes_sinistro`, `dia_sinistro` e as colunas `quantidade_*` são `int32`; `latitude` e `longitude` são `float64` (vírgula decimal); os indicadores `S`/`N` (`possui_*`) são `bool`; códigos, nomes e textos são `string`, com zeros à esquerda preservados.
- Chave: `codigo_sinistro`; é a chave estrangeira nas tabelas `pessoas` e `veiculos`. `codigo_municipio_ibge` é o código IBGE do município (sete dígitos, `string`).
- Nulos: o texto vazio vira nulo em toda coluna; os códigos `NAO DISPONIVEL` continuam preenchidos. Um valor que não converte para o tipo declarado derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem entra no rodapé do Parquet (`quantilica.cast_nulls`).
- Codificação cp1252; os poucos bytes que o cp1252 deixa indefinidos viram o caractere de controle de mesmo código, sem perda e sem U+FFFD. `hora_sinistro` (`HH:MM`) é `time` (`time64[us]`, precisão de minuto) e `numero_logradouro` (texto livre, muitas vezes `100.0`) continua `string`.
- `ano` é o ano do sinistro, lido de `data_sinistro` (ou, se faltar, de `ano_sinistro`), por linha; nunca de `ano_fabricacao`. Linha sem ano válido (fora de 1900 a 2100) vai para a partição de quarentena `ano=__HIVE_DEFAULT_PARTITION__`; na conversão conferida nenhuma linha foi para lá.
- Como os arquivos de origem são divididos por faixa de anos e `ano` vem da data, a partição `ano=2014` traz as linhas de 21 a 31/12/2014 do primeiro arquivo.

## Cuidados de uso

- **Tipos.** O Parquet é tipado (veja a tabela Variáveis): datas são `date`, contagens são `int32`, coordenadas são `float64` e os indicadores `S`/`N` são lógicos. O texto vazio vira nulo, e um valor fora do tipo declarado derruba a conversão do arquivo; só uma fração mínima (0,1%) vira nulo, com a contagem no rodapé (`quantilica.cast_nulls`).
- **Valores `NAO DISPONIVEL` e nulos são coisas diferentes** no dicionário: o primeiro é um código de classe da fonte, o segundo é campo sem valor. Trate os dois antes de somar ou agrupar.
- **Dados recentes são atualizáveis.** O dicionário diz que a gravidade da lesão e a contagem de vítimas fatais são atualizadas quando novos boletins de ocorrência chegam, e o óbito vale até 30 dias após o sinistro; os últimos meses mudam entre uma coleta e a seguinte.
- **Cobertura temporal.** Os arquivos trazem sinistros de 2014-12-21 a 2026-09-30 (conferido em 2026-11-09, no ZIP coletado); o painel anuncia o período de 2015-01-01 a 2026-09-30.
- **2015 a 2018 só têm sinistros fatais.** A partir de 2019-01 os arquivos incluem sinistros não fatais e notificações; séries por ano que cruzam 2018/2019 mudam de composição, não de tamanho real do fenômeno (conferido pela contagem por `tipo_registro` e ano, versão do fetcher 0.2.0).
- **Quantidades e sinalizadores nulos.** As colunas `quantidade_*` e `possui_*` (exceto `tipo_sinistro_primario`) só vêm preenchidas quando a contagem é maior que zero ou o tipo ocorre (`S`); vazio vira nulo, e o contrato aceita `N` como falso. Na conversão nenhuma linha traz `0` nas colunas `quantidade_*` conferidas (`quantidade_pedestres`, `quantidade_pessoas_gravidade_fatal`, `quantidade_automoveis`, `quantidade_pessoas_gravidade_ileso`), e as 61.251 linhas `SINISTRO FATAL` têm todas `quantidade_pessoas_gravidade_fatal` preenchida; por isso nulo equivale a zero, uma leitura inferida desses fatos (o dicionário só diz que o campo pode ser nulo). Substitua nulo por 0 antes de somar. `quantidade_pessoas_gravidade_fatal` é nula em 1.389.710 de 1.450.961 linhas.
- **Identificador.** `codigo_sinistro` é único no ZIP coletado (1.450.961 linhas e 1.450.961 valores distintos), como texto de sete dígitos.
- **Coordenadas.** `latitude` é nula em 124.547 linhas; das 1.326.414 com valor, 168 ficam fora de um retângulo aproximado em torno do estado (latitude de −25,4 a −19,7, longitude de −53,2 a −44,1), com mínimos de −87,5 (latitude) e máximo 0,0 (longitude), e 136 têm latitude 0. A fonte não declara essas coordenadas como inválidas; confira antes de mapear.
- **Número do logradouro.** `numero_logradouro` segue `string` (o dicionário o declara como número decimal); na amostra, 97,7% dos valores preenchidos terminam em `.0` (por exemplo, `1000.0`). Remova o `.0` ao juntar com outras bases.
- **Pessoas e veículos.** Nem todo sinistro tem linhas em `pessoas` (981.184 dos 1.450.961 têm) nem em `veiculos` (969.834 têm); quem soma pessoas ou veículos deve partir das tabelas respectivas ou das colunas `quantidade_*`.

## Exemplos

Sinistros fatais por região administrativa em 2024 (`ano` é a partição e `quantidade_pessoas_gravidade_fatal` é `int32`, nulo quando não há óbito):

```python
import polars as pl

s = pl.scan_parquet("lake/infosiga/sinistros/**/*.parquet", hive_partitioning=True)
fatais = (
    s.filter((pl.col("ano") == 2024) & (pl.col("tipo_registro") == "SINISTRO FATAL"))
    .group_by("regiao_administrativa")
    .agg(
        pl.len().alias("sinistros_fatais"),
        pl.col("quantidade_pessoas_gravidade_fatal").fill_null(0).sum().alias("obitos"),
    )
    .sort("sinistros_fatais", descending=True)
    .collect()
)
```

## Referências

- Painel Infosiga.SP (Detran-SP): https://infosiga.detran.sp.gov.br/
- Dicionários de dados oficiais (PDF, v1.8): https://infosiga.detran.sp.gov.br/painel/download/file/Infosiga_dicionario_dados.zip
- Período disponível no painel (JSON): https://infosiga.detran.sp.gov.br/painel/minMaxDates
