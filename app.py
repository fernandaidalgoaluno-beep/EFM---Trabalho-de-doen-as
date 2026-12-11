
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# CONFIGURACAO DA PAGINA
# ==========================================

st.set_page_config(
    page_title="Painel Epidemiologico SRAG",
    page_icon="🦠",
    layout="wide"
)

PASTA_GOLD = Path(__file__).resolve().parent / "Gold"

# ==========================================
# CARREGAMENTO DOS DADOS
# ==========================================

@st.cache_data
def carregar_dados():

    dados = {}

    arquivos = {
        "ano": "casos_por_ano.csv",
        "genero": "casos_por_genero.csv",
        "mes": "casos_por_mes.csv",
        "uf": "casos_por_uf.csv",
        "classificacao": "classificacao_final.csv",
        "desfechos": "desfechos.csv"
    }

    for chave, arquivo in arquivos.items():
        caminho = PASTA_GOLD / arquivo

        if not caminho.exists():
            raise FileNotFoundError(
                f"Arquivo nao encontrado: {caminho}"
            )

        dados[chave] = pd.read_csv(caminho)

    return dados


try:
    dados = carregar_dados()
except Exception as erro:
    st.error(f"Erro ao carregar os arquivos Gold: {erro}")
    st.stop()


# ==========================================
# CABECALHO
# ==========================================

st.title("🦠 Painel Epidemiologico - SRAG")

st.markdown(
    """
    **Sistema de análise de notificações de Síndrome Respiratória Aguda Grave**

    Dashboard desenvolvido a partir dos dados do SIVEP-Gripe,
    utilizando uma arquitetura de dados Medallion.
    """
)

st.divider()


# ==========================================
# FILTRO DE ANO
# ==========================================

anos = sorted(
    dados["ano"]["ano"].dropna().astype(int).unique()
)

opcoes_anos = ["Todos"] + anos

ano_selecionado = st.sidebar.selectbox(
    "Selecione o ano",
    opcoes_anos
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Sobre os dados")
st.sidebar.write("Fonte: SIVEP-Gripe / OpenDataSUS")
st.sidebar.write("Período disponível: 2021–2026")
st.sidebar.write("Arquitetura: Bronze, Silver e Gold")


# ==========================================
# FUNCAO DE FILTRO
# ==========================================

def filtrar_ano(df):

    if ano_selecionado == "Todos":
        return df.copy()

    if "ano" in df.columns:
        return df[df["ano"] == ano_selecionado].copy()

    return df.copy()


df_ano = filtrar_ano(dados["ano"])
df_genero = filtrar_ano(dados["genero"])
df_uf = filtrar_ano(dados["uf"])
df_classificacao = filtrar_ano(dados["classificacao"])
df_desfechos = filtrar_ano(dados["desfechos"])


# ==========================================
# INDICADORES PRINCIPAIS
# ==========================================

total_registros = int(df_ano["quantidade"].sum())

total_obitos = int(
    df_desfechos[
        df_desfechos["codigo"].astype(str) == "2"
    ]["quantidade"].sum()
)

total_cura = int(
    df_desfechos[
        df_desfechos["codigo"].astype(str) == "1"
    ]["quantidade"].sum()
)

total_outras_causas = int(
    df_desfechos[
        df_desfechos["codigo"].astype(str) == "3"
    ]["quantidade"].sum()
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total de notificações",
    f"{total_registros:,}".replace(",", ".")
)

col2.metric(
    "Curas registradas",
    f"{total_cura:,}".replace(",", ".")
)

col3.metric(
    "Óbitos registrados",
    f"{total_obitos:,}".replace(",", ".")
)

col4.metric(
    "Óbitos por outras causas",
    f"{total_outras_causas:,}".replace(",", ".")
)

st.divider()


# ==========================================
# GRAFICO: CASOS POR ANO
# ==========================================

st.subheader("Evolução anual das notificações")

fig_ano = px.bar(
    df_ano,
    x="ano",
    y="quantidade",
    text="quantidade",
    labels={
        "ano": "Ano",
        "quantidade": "Notificações"
    },
    color="quantidade",
    color_continuous_scale="Blues"
)

fig_ano.update_layout(
    showlegend=False,
    xaxis_title="Ano",
    yaxis_title="Quantidade"
)

st.plotly_chart(fig_ano, use_container_width=True)


# ==========================================
# GRAFICOS: SEXO E DESFECHOS
# ==========================================

col1, col2 = st.columns(2)

with col1:

    st.subheader("Distribuição por sexo")

    genero_agrupado = (
        df_genero.groupby("genero", as_index=False)["quantidade"]
        .sum()
    )

    fig_genero = px.pie(
        genero_agrupado,
        names="genero",
        values="quantidade",
        hole=0.45
    )

    st.plotly_chart(
        fig_genero,
        use_container_width=True
    )


with col2:

    st.subheader("Distribuição dos desfechos")

    desfechos_agrupados = (
        df_desfechos.groupby("descricao", as_index=False)["quantidade"]
        .sum()
    )

    fig_desfechos = px.bar(
        desfechos_agrupados,
        x="descricao",
        y="quantidade",
        color="descricao",
        labels={
            "descricao": "Desfecho",
            "quantidade": "Quantidade"
        }
    )

    fig_desfechos.update_layout(
        showlegend=False,
        xaxis_title="",
        yaxis_title="Quantidade"
    )

    st.plotly_chart(
        fig_desfechos,
        use_container_width=True
    )


st.divider()


# ==========================================
# GRAFICO: DISTRIBUICAO POR ESTADO
# ==========================================

st.subheader("Notificações por unidade federativa")

uf_agrupado = (
    df_uf.groupby("uf", as_index=False)["quantidade"]
    .sum()
    .sort_values("quantidade", ascending=False)
)

fig_uf = px.bar(
    uf_agrupado,
    x="uf",
    y="quantidade",
    color="quantidade",
    color_continuous_scale="Viridis",
    labels={
        "uf": "Estado",
        "quantidade": "Notificações"
    }
)

fig_uf.update_layout(
    xaxis_title="Unidade Federativa",
    yaxis_title="Quantidade"
)

st.plotly_chart(
    fig_uf,
    use_container_width=True
)


# ==========================================
# GRAFICO: EVOLUCAO MENSAL
# ==========================================

st.subheader("Evolução mensal das notificações")

df_mes = dados["mes"].copy()

if ano_selecionado != "Todos":
    df_mes = df_mes[
        df_mes["mes"].astype(str).str.startswith(
            str(ano_selecionado)
        )
    ]

df_mes = df_mes.sort_values("mes")

fig_mes = px.line(
    df_mes,
    x="mes",
    y="quantidade",
    markers=True,
    labels={
        "mes": "Mês",
        "quantidade": "Notificações"
    }
)

fig_mes.update_layout(
    xaxis_title="Mês",
    yaxis_title="Quantidade"
)

st.plotly_chart(
    fig_mes,
    use_container_width=True
)


# ==========================================
# CLASSIFICACAO FINAL
# ==========================================

st.divider()

st.subheader("Classificação final dos casos")

classificacao_agrupada = (
    df_classificacao.groupby(
        "descricao",
        as_index=False
    )["quantidade"].sum()
    .sort_values("quantidade", ascending=False)
)

fig_classificacao = px.bar(
    classificacao_agrupada,
    x="descricao",
    y="quantidade",
    color="descricao",
    labels={
        "descricao": "Classificação",
        "quantidade": "Notificações"
    }
)

fig_classificacao.update_layout(
    showlegend=False,
    xaxis_title="",
    yaxis_title="Quantidade"
)

st.plotly_chart(
    fig_classificacao,
    use_container_width=True
)


# ==========================================
# TABELA DE DADOS
# ==========================================

with st.expander("Visualizar tabela de notificações por ano"):

    st.dataframe(
        df_ano,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# RODAPE
# ==========================================

st.divider()

st.caption(
    "Projeto acadêmico de análise de dados epidemiológicos | "
    "Arquitetura Medallion | Python, Pandas, Streamlit e Plotly"
)
