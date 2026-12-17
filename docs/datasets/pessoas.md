---
dataset:
  id: pessoas
  fonte: infosiga
  titulo: Pessoas envolvidas em sinistros de trânsito de São Paulo (Infosiga.SP)
  resumo: Pessoas (vítimas, condutores e passageiros) envolvidas nos sinistros de trânsito do estado de São Paulo, uma linha por pessoa e sinistro, com sexo, idade, gravidade da lesão e dados de óbito.
  orgao: Departamento Estadual de Trânsito de São Paulo (Detran-SP), Infosiga.SP
  pagina_oficial: https://infosiga.detran.sp.gov.br/
  licenca: "não informado pela fonte; o portal consultado não traz licença nem termo de uso legíveis (conferido em 2026-11-09)"
  periodicidade: "não informada pela fonte; em 2026-11-09 o painel indicava dados de 2015-01-01 a 2026-09-30 (endpoint minMaxDates) e o dicionário vigente é a versão 1.8 de 15/10/2026"
  cobertura: {inicio: 2014-12, fim: em-curso}
  unidade: uma pessoa envolvida em um sinistro
  granularidade: {espacial: município, temporal: dia}
  formato_bruto: "CSV dentro do ZIP dados_infosiga.zip, cp1252, separador ponto e vírgula, um arquivo por faixa de anos (pessoas_2015-2021, pessoas_2022-2024 e pessoas_2025-2026)"
  lake: {estado: convertido, particoes: [ano], chave: [codigo_sinistro, codigo_pessoa], colunas: 31}
  unidades_de_medida:
    idade: anos
    ano_sinistro: ano
    mes_sinistro: mês
    dia_sinistro: dia
    ano_obito: ano
    mes_obito: mês
    dia_obito: dia
    tempo_sinistro_obito: dias
  dados_pessoais: 
    - {coluna: sexo, categoria: "sexo da vítima (dado sensível quando combinado com os demais)"}
    - {coluna: idade, categoria: "idade da vítima"}
    - {coluna: profissao, categoria: "profissão da vítima, texto livre"}
    - {coluna: grau_de_instrucao, categoria: "grau de instrução"}
    - {coluna: nacionalidade, categoria: "nacionalidade, texto livre"}
    - {coluna: data_obito, categoria: "data do óbito"}
  eras:
    - {desde: 2019-01, mudanca: "Até 2018 só constam pessoas de sinistros fatais; desde 2019-01 também as de sinistros não fatais e notificações (conferido pelo número de linhas por ano)"}
  revisado_em: 2026-12-17
  versao_fetcher: 0.2.0
---

# Pessoas envolvidas em sinistros de trânsito de São Paulo (Infosiga.SP)

## Resumo

Uma linha por pessoa envolvida em um sinistro de trânsito no estado de São Paulo, como o Infosiga.SP (sistema do Detran-SP) a publica: posição da vítima (condutor, passageiro, pedestre), modo de transporte, sexo, idade e faixas etárias, gravidade da lesão, escolaridade, profissão, nacionalidade e dados do óbito quando houve. Serve para estudos de mortalidade e lesões no trânsito.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `infosiga/pessoas` |
| Órgão | Departamento Estadual de Trânsito de São Paulo (Detran-SP), Infosiga.SP |
| Página oficial | https://infosiga.detran.sp.gov.br/ |
| Licença | não informado pela fonte; o portal consultado não traz licença nem termo de uso legíveis (conferido em 2026-11-09) |
| Periodicidade | não informada pela fonte; em 2026-11-09 o painel indicava dados de 2015-01-01 a 2026-09-30 (endpoint minMaxDates) e o dicionário vigente é a versão 1.8 de 15/10/2026 |
| Cobertura | 2014-12 a em-curso |
| Unidade (uma linha) | uma pessoa envolvida em um sinistro |
| Granularidade | espacial: município; temporal: dia |
| Formato bruto | CSV dentro do ZIP dados_infosiga.zip, cp1252, separador ponto e vírgula, um arquivo por faixa de anos (pessoas_2015-2021, pessoas_2022-2024 e pessoas_2025-2026) |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `codigo_sinistro`, `codigo_pessoa` |
| Colunas | 31 |
| Unidades de medida | `idade`: anos; `ano_sinistro`: ano; `mes_sinistro`: mês; `dia_sinistro`: dia; `ano_obito`: ano; `mes_obito`: mês; `dia_obito`: dia; `tempo_sinistro_obito`: dias |
| Dados pessoais | `sexo` (sexo da vítima (dado sensível quando combinado com os demais)); `idade` (idade da vítima); `profissao` (profissão da vítima, texto livre); `grau_de_instrucao` (grau de instrução); `nacionalidade` (nacionalidade, texto livre); `data_obito` (data do óbito) |
| Eras | 2019-01: Até 2018 só constam pessoas de sinistros fatais; desde 2019-01 também as de sinistros não fatais e notificações (conferido pelo número de linhas por ano) |
| Revisado em | 2026-12-17 |
| Versão do fetcher | 0.2.0 |

## Origem e coleta

- O fetcher baixa `https://infosiga.detran.sp.gov.br/painel/download/file/dados_infosiga.zip`, um único ZIP que traz as três tabelas (sinistros, pessoas e veículos) em nove CSV: um por tabela e faixa de anos (`2015-2021`, `2022-2024` e `2025-2026`). No bruto o arquivo é `dados_infosiga.zip`, com a data da coleta nas cópias de cada versão.
- O dicionário de dados oficial é publicado à parte (`Infosiga_dicionario_dados.zip`, três PDF, um por tabela) e é guardado no bruto, sem conversão.
- O ZIP é o mesmo para as três tabelas; cada dataset do lake converte os arquivos cujo nome traz a tabela (`sinistro`, `pessoa` ou `veiculo`).

## Conteúdo

- Uma linha por pessoa envolvida. Conferido no ZIP coletado, versão do fetcher 0.2.0: 1.956.089 linhas de 981.184 sinistros distintos, de 2014-12-21 a 2026-09-30. Por ano: 2015 7.589; 2016 7.027; 2017 6.591; 2018 6.426; 2019 245.107; 2020 230.557; 2021 260.886; 2022 266.128; 2023 279.963; 2024 273.875; 2025 211.908; 2026 160.019 (até 30/09); 2014 (21 a 31/12): 13.
- Gravidade (`gravidade_lesao`): `LEVE` 871.721; `ILESO` 771.006; `NAO DISPONIVEL` 146.808; `GRAVE` 101.325; `FATAL` 65.229.
- Sexo: `MASCULINO` 1.410.911; `FEMININO` 532.988; `NAO DISPONIVEL` 12.190.
- O dicionário oficial vigente é a versão 1.8, de 15/10/2026.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: a coluna "Na fonte" mostra o cabeçalho do CSV, a "Tipo" o tipo gravado no Parquet e a "Descrição" e "Unidade / códigos" vêm do contrato, que segue o Dicionário de dados oficial v1.8 (15/10/2026) da tabela `pessoas`.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `codigo_sinistro` | `id_sinistro` | texto | Identificador do sinistro (chave estrangeira para sinistros); pode haver mais de uma pessoa por sinistro. | — | — |
| `codigo_pessoa` | `id_pessoa` | texto | Identificador da pessoa no sinistro, sequencial gerado para cada pessoa envolvida. | — | — |
| `codigo_veiculo` | `id_veiculo` | texto | Identificador do veículo envolvido no sinistro (chave estrangeira para veiculos no mesmo sinistro); pode ser nulo. | — | — |
| `codigo_municipio_ibge` | `cod_ibge` | texto | Código do município no IBGE (sete dígitos, preservados como texto). | — | — |
| `nome_municipio` | `municipio` | texto | Nome do município onde ocorreu o sinistro, em maiúsculas e sem acento, como a fonte publica. | — | — |
| `regiao_administrativa` | `regiao_administrativa` | texto | Região administrativa onde ocorreu o sinistro, conforme a divisão territorial estadual. | — | — |
| `tipo_via` | `tipo_via` | texto | Tipo da via onde ocorreu o sinistro: ESTRADAS E RODOVIAS, VIAS URBANAS ou NAO DISPONIVEL. | — | — |
| `tipo_veiculo_vitima` | `tipo_veiculo_vitima` | texto | Veículo de locomoção da vítima: AUTOMOVEL, BICICLETA, CAMINHAO, MOTOCICLETA, ONIBUS, OUTROS ou NAO DISPONIVEL; pode ser nulo. | — | — |
| `tipo_de_vitima` | `tipo_de_vitima` | texto | Posição da vítima no sinistro: CONDUTOR, PASSAGEIRO, PEDESTRE ou NAO DISPONIVEL. | — | — |
| `modo_transporte_vitima` | `modo_transporte_vitima` | texto | Modo de transporte da vítima, agrupando PEDESTRE aos modos de tipo_veiculo_vitima; pode ser nulo. | — | — |
| `sexo` | `sexo` | texto | Sexo da vítima: FEMININO, MASCULINO ou NAO DISPONIVEL. | — | — |
| `idade` | `idade` | inteiro | Idade da vítima na data do sinistro, em anos; pode ser nula. | anos | — |
| `gravidade_lesao` | `gravidade_lesao` | texto | Gravidade da lesão classificada pelo agente que registrou a ocorrência: FATAL, GRAVE, LEVE, ILESO ou NAO DISPONIVEL. | — | — |
| `faixa_etaria_demografica` | `faixa_etaria_demografica` | texto | Classificação etária da vítima para análise populacional, nas classes do IBGE (por exemplo, 20 a 24 ou 90 e +). | — | — |
| `faixa_etaria_legal` | `faixa_etaria_legal` | texto | Classificação etária pela legislação (0-17 para menores, acima de 60 anos para idosos, com faixas intermediárias). | — | — |
| `profissao` | `profissao` | texto | Profissão da vítima, texto livre da fonte; pode ser nula. | — | — |
| `grau_de_instrucao` | `grau_de_instrucao` | texto | Grau de instrução da vítima: BÁSICO, MÉDIO ou SUPERIOR; pode ser nulo. | — | — |
| `nacionalidade` | `nacionalidade` | texto | Nacionalidade da vítima, texto livre da fonte com espaços de preenchimento à direita; campo em branco ou só com espaços vira nulo. | — | — |
| `data_sinistro` | `data_sinistro` | data | Data em que ocorreu o sinistro. | — | — |
| `ano_sinistro` | `ano_sinistro` | inteiro | Ano do sinistro, como a fonte publica (quatro dígitos). | ano | — |
| `mes_sinistro` | `mes_sinistro` | inteiro | Mês do sinistro (1 a 12). | mês | — |
| `dia_sinistro` | `dia_sinistro` | inteiro | Dia do sinistro (1 a 31). | dia | — |
| `data_competencia` | `ano_mes_sinistro` | data | Mês de referência do sinistro (primeiro dia do mês), a partir do agrupamento ano/mês AAAA/MM da fonte. | — | — |
| `data_obito` | `data_obito` | data | Data do óbito, se aplicável; nula quando não há óbito registrado. | — | — |
| `ano_obito` | `ano_obito` | inteiro | Ano do óbito, se aplicável; nulo quando não há óbito registrado. | ano | — |
| `mes_obito` | `mes_obito` | inteiro | Mês do óbito, se aplicável (1 a 12); nulo quando não há óbito registrado. | mês | — |
| `dia_obito` | `dia_obito` | inteiro | Dia do óbito, se aplicável (1 a 31); nulo quando não há óbito registrado. | dia | — |
| `data_competencia_obito` | `ano_mes_obito` | data | Mês de referência do óbito (primeiro dia do mês), a partir do agrupamento ano/mês AAAA/MM da fonte; nulo quando não há óbito registrado. | — | — |
| `local_obito` | `local_obito` | texto | Tipo de local onde ocorreu o óbito: VIA, ESTABELECIMENTO DE SAUDE, OUTROS ou NAO DISPONIVEL; nulo quando não há óbito. | — | — |
| `local_via` | `local_via` | texto | Tipo de jurisdição (local público ou privado) onde ocorreu o óbito: PUBLICO, PRIVADO ou NAO DISPONIVEL; nulo quando não há óbito. | — | — |
| `tempo_sinistro_obito` | `tempo_sinistro_obito` | inteiro | Tempo em dias entre o sinistro e o óbito; nulo quando não há óbito registrado. | dias | — |

## No lake

- Dataset `infosiga/pessoas`, particionado por `ano`; um Parquet por arquivo CSV de origem e ano.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/pessoas.columns.toml`), que também guarda o nome de cada coluna na fonte. Uma coluna nova na fonte faz a conversão falhar até o contrato declará-la.
- Tipos: `data_sinistro`, `data_obito`, `data_competencia` e `data_competencia_obito` são `date` (o contrato lê `dd/mm/aaaa` e `aaaa/mm` e grava o primeiro dia do mês); `idade`, `ano_*`, `mes_*`, `dia_*` e `tempo_sinistro_obito` são `int32`; códigos, nomes e textos são `string`, com zeros à esquerda preservados.
- Chave: `codigo_sinistro` + `codigo_pessoa` (uma pessoa por sinistro); `codigo_sinistro` liga a `sinistros` e `codigo_veiculo` (nulo quando não há veículo, como em pedestres) liga a `veiculos`. `codigo_municipio_ibge` é o código IBGE do município (sete dígitos, `string`).
- Nulos: o texto vazio vira nulo; em `nacionalidade`, o valor de 20 espaços usado como preenchimento à direita também vira nulo (sentinela declarada no contrato). Um valor que não converte para o tipo declarado derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem entra no rodapé do Parquet (`quantilica.cast_nulls`).
- Codificação cp1252; os poucos bytes que o cp1252 deixa indefinidos viram o caractere de controle de mesmo código, sem perda e sem U+FFFD.
- `ano` é o ano do sinistro, lido de `data_sinistro` (ou, se faltar, de `ano_sinistro`), por linha; nunca de `ano_fabricacao`. Linha sem ano válido (fora de 1900 a 2100) vai para a partição de quarentena `ano=__HIVE_DEFAULT_PARTITION__`; na conversão conferida nenhuma linha foi para lá.
- Como os arquivos de origem são divididos por faixa de anos e `ano` vem da data, a partição `ano=2014` traz as linhas de 21 a 31/12/2014 do primeiro arquivo.

## Cuidados de uso

- **Tipos.** O Parquet é tipado (veja a tabela Variáveis): datas são `date`, idade e contagens de tempo/ano/mês/dia são `int32` e os códigos continuam texto. O texto vazio vira nulo, e um valor fora do tipo declarado derruba a conversão do arquivo; só uma fração mínima (0,1%) vira nulo, com a contagem no rodapé (`quantilica.cast_nulls`).
- **Valores `NAO DISPONIVEL` e nulos são coisas diferentes** no dicionário: o primeiro é um código de classe da fonte, o segundo é campo sem valor. Trate os dois antes de somar ou agrupar.
- **Dados recentes são atualizáveis.** O dicionário diz que a gravidade da lesão e a contagem de vítimas fatais são atualizadas quando novos boletins de ocorrência chegam, e o óbito vale até 30 dias após o sinistro; os últimos meses mudam entre uma coleta e a seguinte.
- **Cobertura temporal.** Os arquivos trazem sinistros de 2014-12-21 a 2026-09-30 (conferido em 2026-11-09, no ZIP coletado); o painel anuncia o período de 2015-01-01 a 2026-09-30.
- **2015 a 2018 só têm sinistros fatais.** A partir de 2019-01 os arquivos incluem sinistros não fatais e notificações; séries por ano que cruzam 2018/2019 mudam de composição, não de tamanho real do fenômeno (conferido pela contagem por `tipo_registro` e ano, versão do fetcher 0.2.0).
- **Quem aparece.** Há uma linha por pessoa envolvida, inclusive ilesos (771.006 linhas `ILESO`) e `NAO DISPONIVEL` (146.808). Para vítimas fatais use `gravidade_lesao = 'FATAL'` (65.229 linhas na conversão); todas elas têm `data_obito`, e só elas.
- **Identificadores.** `codigo_pessoa` é único em todo o ZIP coletado (1.956.089 linhas e valores distintos) dentro do sinistro, e a chave é `codigo_sinistro` + `codigo_pessoa`. `codigo_veiculo` é nulo em 384.389 linhas (pessoas sem veículo associado, por exemplo pedestres).
- **Campos pouco preenchidos.** `grau_de_instrucao` é nulo em 1.542.749 de 1.956.089 linhas; `modo_transporte_vitima` em 370.030; `profissao` em 196.082; `idade` em 17.881; as colunas de óbito (`data_obito`, `ano_obito`, `mes_obito`, `dia_obito`, `data_competencia_obito`, `local_obito`, `tempo_sinistro_obito`) em 1.890.860, o que equivale às pessoas sem óbito registrado. `nacionalidade` só com espaços vira nulo.
- **Mês do óbito pode ser posterior ao do sinistro.** `data_obito` pode cair em outro mês ou ano que `data_sinistro` (até 30 dias, pelo dicionário); a partição `ano` é a do sinistro.
- **Idade.** Na conversão, `idade` varia de 0 a 102 anos.
- **Sinistros sem pessoas.** Só 981.184 dos 1.450.961 sinistros de `sinistros` têm pessoas nesta tabela; todo `codigo_sinistro` daqui consta em `sinistros` (conferido).

## Exemplos

Vítimas fatais por modo de transporte e faixa etária legal em 2024:

```python
import polars as pl

p = pl.scan_parquet("lake/infosiga/pessoas/**/*.parquet", hive_partitioning=True)
mortes = (
    p.filter((pl.col("ano") == 2024) & (pl.col("gravidade_lesao") == "FATAL"))
    .group_by("modo_transporte_vitima", "faixa_etaria_legal")
    .len()
    .sort("len", descending=True)
    .collect()
)
```

## Referências

- Painel Infosiga.SP (Detran-SP): https://infosiga.detran.sp.gov.br/
- Dicionários de dados oficiais (PDF, v1.8): https://infosiga.detran.sp.gov.br/painel/download/file/Infosiga_dicionario_dados.zip
- Período disponível no painel (JSON): https://infosiga.detran.sp.gov.br/painel/minMaxDates
