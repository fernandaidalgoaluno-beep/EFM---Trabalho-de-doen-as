# Análise de Dados de SRAG

## Apresentação

Este projeto foi desenvolvido com a proposta de trabalhar com dados públicos relacionados à Síndrome Respiratória Aguda Grave (SRAG), aplicando conceitos de Engenharia de Dados durante as etapas de coleta, organização, processamento e análise das informações.

O trabalho envolveu a construção de um pipeline ETL utilizando Python, dividido em três etapas: Bronze, Silver e Gold. Ao final do processamento, os dados foram utilizados para desenvolver um dashboard interativo, que permite visualizar e explorar diferentes informações presentes na base.

Foram utilizados registros referentes ao período de 2021 a 2026, considerando que os dados de 2026 ainda são parciais.

## Objetivos

O principal objetivo do projeto foi desenvolver um processo capaz de transformar uma base extensa de dados em informações organizadas, facilitando sua utilização e análise.

Durante o desenvolvimento, buscamos trabalhar com diferentes etapas do processamento de dados, desde a obtenção dos arquivos originais até a apresentação dos resultados em gráficos e indicadores.

Além disso, o projeto permitiu colocar em prática conhecimentos relacionados à programação em Python, manipulação de arquivos CSV, processamento de grandes volumes de dados e desenvolvimento de aplicações para visualização de informações.

## Fonte dos dados

A base utilizada reúne notificações relacionadas à Síndrome Respiratória Aguda Grave (SRAG), abrangendo informações sobre datas, localização, características demográficas, classificações e desfechos.

Por se tratar de um conjunto de dados extenso, foi necessário desenvolver uma estrutura de processamento que permitisse trabalhar com os registros de maneira organizada, evitando o carregamento de toda a base na memória de uma única vez.

Os dados utilizados contemplam os anos de 2021 a 2026.

## Desenvolvimento do projeto

Para organizar o processamento, o projeto foi dividido em três camadas, seguindo a arquitetura Bronze, Silver e Gold. Cada uma possui uma responsabilidade dentro do fluxo de tratamento dos dados.

### Camada Bronze — Coleta

A primeira etapa foi dedicada à obtenção dos dados. Para isso, desenvolvemos o script `coleta.py`, responsável por realizar a coleta dos arquivos disponibilizados pelas fontes públicas e consolidar as informações em uma base única.

Essa etapa serviu como ponto de partida para o restante do processamento, mantendo os dados originais disponíveis para as transformações seguintes.

Ao final da coleta, foi obtida uma base consolidada com aproximadamente 3,3 milhões de registros.

### Camada Silver — Organização dos dados

Depois da coleta, iniciamos a etapa de organização e processamento dos registros.

O script `Teste` foi desenvolvido para realizar a leitura da base em blocos de 50.000 linhas. Essa abordagem foi escolhida devido ao tamanho dos arquivos, permitindo processar os dados gradualmente e reduzir o consumo de memória.

Após o processamento, os registros foram distribuídos em arquivos CSV, organizados por ano, gênero e unidade federativa.

Ao final dessa etapa, foram gerados 415 arquivos, contendo aproximadamente 3,3 milhões de registros organizados.

### Camada Gold — Consolidação das informações

Na última etapa do pipeline, os dados organizados na camada Silver foram utilizados para gerar informações consolidadas.

O script `gold.py` percorre os arquivos produzidos anteriormente, realiza as agregações necessárias e gera arquivos CSV com os resultados que serão utilizados na análise.

Foram produzidos seis arquivos:

| Arquivo | Conteúdo |
|---|---|
| `casos_por_ano.csv` | Quantidade de registros por ano |
| `casos_por_genero.csv` | Distribuição por gênero e ano |
| `casos_por_mes.csv` | Quantidade de registros por mês |
| `casos_por_uf.csv` | Distribuição por unidade federativa e ano |
| `classificacao_final.csv` | Classificações finais registradas |
| `desfechos.csv` | Desfechos informados nas notificações |

Esses arquivos representam a saída final do processamento e foram utilizados como fonte de dados para a construção do dashboard.

## Dashboard

Com os dados organizados e consolidados, desenvolvemos uma aplicação utilizando Streamlit e Plotly para apresentar os resultados de forma visual.

O dashboard permite consultar diferentes aspectos da base, como a distribuição dos registros ao longo dos anos e meses, a quantidade por gênero, a distribuição por unidade federativa, as classificações finais e os desfechos registrados.

Também foram implementados filtros para facilitar a exploração das informações e permitir a consulta de diferentes recortes dos dados.

A utilização dos arquivos da camada Gold torna a aplicação mais simples, pois não é necessário executar novamente todo o processamento da base original para apresentar os gráficos.

## Tecnologias utilizadas

As principais ferramentas utilizadas durante o desenvolvimento foram:

- **Python:** linguagem utilizada na construção dos scripts de coleta e processamento.
- **Pandas:** biblioteca utilizada para leitura, organização e manipulação dos arquivos CSV.
- **NumPy:** suporte às operações numéricas.
- **Streamlit:** ferramenta utilizada para desenvolver o dashboard.
- **Plotly:** biblioteca utilizada na criação dos gráficos interativos.
- **Git e GitHub:** utilizados para controle de versão e armazenamento do projeto.

## Resultados

O desenvolvimento permitiu construir um fluxo completo de processamento, desde a coleta dos dados até a disponibilização das informações para análise.

Ao longo das etapas, foram processados aproximadamente 3.300.481 registros. Na camada Silver, esses dados foram distribuídos em 415 arquivos CSV, enquanto na camada Gold foram gerados seis arquivos contendo informações agregadas.

Com esses resultados, foi possível desenvolver um dashboard que reúne diferentes visualizações da base e facilita a consulta das informações processadas.

## Como executar o projeto

Para executar o projeto localmente, é necessário ter o Python instalado e obter os arquivos utilizados nas etapas de processamento.

Primeiramente, clone o repositório:

```bash
git clone https://github.com/fernandaidalgoaluno-beep/EFM---Trabalho-de-doen-as.git
```

Em seguida, acesse a pasta do projeto:

```bash
cd EFM---Trabalho-de-doen-as
```

Instale as bibliotecas necessárias:

```bash
python -m pip install -r requirements.txt
```

Para executar o pipeline completo, com os dados originais disponíveis nos diretórios esperados pelos scripts, utilize a seguinte sequência:

```bash
python coleta.py
python Teste
python gold.py
```

Após a geração dos arquivos da camada Gold, o dashboard pode ser iniciado com:

```bash
streamlit run app.py
```

A aplicação ficará disponível localmente, normalmente pelo endereço `http://localhost:8501`.

## Estrutura do repositório

```text
EFM---Trabalho-de-doen-as/
│
├── Gold/
│   ├── casos_por_ano.csv
│   ├── casos_por_genero.csv
│   ├── casos_por_mes.csv
│   ├── casos_por_uf.csv
│   ├── classificacao_final.csv
│   └── desfechos.csv
│
├── coleta.py
├── Teste
├── gold.py
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

Os arquivos brutos e intermediários não foram incluídos no repositório devido ao seu tamanho. Por esse motivo, a execução completa do pipeline depende da obtenção prévia dos dados originais.

## Considerações finais

A realização deste projeto proporcionou a aplicação prática de diferentes etapas envolvidas no trabalho com dados. Desde a coleta até a construção do dashboard, foi necessário desenvolver soluções para organizar e processar uma quantidade significativa de informações.

A divisão do pipeline em três camadas contribuiu para separar as etapas do trabalho e tornar o processamento mais organizado. Além disso, a construção do dashboard permitiu apresentar os resultados de maneira mais acessível, facilitando a visualização e a exploração dos dados.

Dessa forma, o projeto reúne conhecimentos de programação, processamento de dados e visualização de informações, demonstrando uma aplicação prática desses conceitos a partir de uma base pública de notificações de SRAG.

---

**Projeto acadêmico — Engenharia de Dados.**
