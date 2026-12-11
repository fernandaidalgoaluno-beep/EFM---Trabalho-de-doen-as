
from pathlib import Path
from collections import Counter
import pandas as pd

PASTA_ENTRADA = Path("Dataset_Organizado")
PASTA_SAIDA = Path("Gold")
TAMANHO_BLOCO = 100_000

COLUNAS = [
    "DT_NOTIFIC",
    "EVOLUCAO",
    "CLASSI_FIN"
]

DESFECHOS = {
    "1": "Cura",
    "2": "Obito",
    "3": "Obito por outras causas",
    "9": "Ignorado",
    "NAO_INFORMADO": "Nao informado"
}

CLASSIFICACOES = {
    "1": "SRAG por influenza",
    "2": "SRAG por outro virus respiratorio",
    "3": "SRAG por outro agente etiologico",
    "4": "SRAG nao especificado",
    "5": "SRAG por COVID-19",
    "NAO_INFORMADO": "Nao informado"
}


def nome_categoria(valor, mapa):
    return mapa.get(valor, f"Codigo {valor}")


def salvar(contador, colunas, nome):
    dados = [
        dict(zip(colunas, chave), quantidade=quantidade)
        for chave, quantidade in contador.items()
    ]

    df = pd.DataFrame(dados)

    if not df.empty:
        df = df.sort_values(colunas)

    df.to_csv(
        PASTA_SAIDA / nome,
        index=False,
        encoding="utf-8-sig"
    )


def main():
    print("=" * 50)
    print("       GERADOR DA CAMADA GOLD")
    print("=" * 50)

    if not PASTA_ENTRADA.exists():
        print("ERRO: pasta Silver nao encontrada.")
        return

    arquivos = sorted(PASTA_ENTRADA.rglob("*.csv"))

    if not arquivos:
        print("ERRO: nenhum CSV encontrado.")
        return

    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

    por_ano = Counter()
    por_uf = Counter()
    por_genero = Counter()
    por_desfecho = Counter()
    por_classificacao = Counter()
    por_mes = Counter()

    total_registros = 0
    total_blocos = 0

    print("Arquivos encontrados:", len(arquivos))
    print("Iniciando leitura dos dados...")

    for numero, arquivo in enumerate(arquivos, start=1):

        partes = arquivo.relative_to(PASTA_ENTRADA).parts

        ano = partes[0]
        genero = partes[1]
        uf = arquivo.stem

        try:
            leitor = pd.read_csv(
                arquivo,
                sep=",",
                encoding="utf-8",
                dtype=str,
                usecols=COLUNAS,
                chunksize=TAMANHO_BLOCO,
                on_bad_lines="warn"
            )

            for df in leitor:

                quantidade = len(df)
                total_registros += quantidade
                total_blocos += 1

                por_ano[(ano,)] += quantidade
                por_uf[(ano, uf)] += quantidade
                por_genero[(ano, genero)] += quantidade

                evolucao = (
                    df["EVOLUCAO"]
                    .fillna("NAO_INFORMADO")
                    .value_counts()
                )

                for codigo, qtd in evolucao.items():
                    por_desfecho[(ano, codigo)] += int(qtd)

                classificacao = (
                    df["CLASSI_FIN"]
                    .fillna("NAO_INFORMADO")
                    .value_counts()
                )

                for codigo, qtd in classificacao.items():
                    por_classificacao[(ano, codigo)] += int(qtd)

                datas = pd.to_datetime(
                    df["DT_NOTIFIC"],
                    errors="coerce",
                    utc=True
                )

                meses = (
                    datas.dt.strftime("%Y-%m")
                    .fillna("NAO_INFORMADO")
                    .value_counts()
                )

                for mes, qtd in meses.items():
                    por_mes[(mes,)] += int(qtd)

        except Exception as erro:
            print("\nERRO no arquivo:", arquivo)
            print(erro)
            return

        if numero % 25 == 0 or numero == len(arquivos):
            print(
                f"Arquivos processados: {numero}/{len(arquivos)}"
                f" | Registros: {total_registros:,}"
            )

    print("\nGerando tabelas agregadas...")

    salvar(por_ano, ["ano"], "casos_por_ano.csv")
    salvar(por_uf, ["ano", "uf"], "casos_por_uf.csv")
    salvar(por_genero, ["ano", "genero"], "casos_por_genero.csv")
    salvar(
        por_desfecho,
        ["ano", "codigo"],
        "desfechos.csv"
    )
    salvar(
        por_classificacao,
        ["ano", "codigo"],
        "classificacao_final.csv"
    )
    salvar(por_mes, ["mes"], "casos_por_mes.csv")

    # Adiciona descricoes legiveis aos codigos.
    for nome, coluna, mapa, destino in [
        ("desfechos.csv", "codigo", DESFECHOS, "desfechos.csv"),
        (
            "classificacao_final.csv",
            "codigo",
            CLASSIFICACOES,
            "classificacao_final.csv"
        )
    ]:
        caminho = PASTA_SAIDA / nome
        df = pd.read_csv(caminho, dtype=str)
        df["descricao"] = df[coluna].apply(
            lambda x: nome_categoria(x, mapa)
        )
        df.to_csv(
            caminho,
            index=False,
            encoding="utf-8-sig"
        )

    print("\n" + "=" * 50)
    print("CAMADA GOLD CONCLUIDA!")
    print("=" * 50)
    print("Total de registros:", f"{total_registros:,}")
    print("Total de blocos:", total_blocos)
    print("Arquivos Gold:", 6)
    print("Local:", PASTA_SAIDA.resolve())


if __name__ == "__main__":
    main()
