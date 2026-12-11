# PROJETO: COLETA E CONSOLIDAÇÃO DE DADOS SRAG
# Período: 2021 a 2026
# ============================================

# 1. Importação das bibliotecas
import os
import urllib.request
import urllib.error
import shutil
import time
import http.client

# 2. Criação da pasta para armazenar os dados
os.makedirs("dados_srag", exist_ok=True)

# 3. Acessar a pasta de dados
os.chdir("dados_srag")

# 4. Lista dos arquivos e seus respectivos endereços
arquivos = {
    "srag_2021.csv": "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SRAG/2021/INFLUD21-23-03-2026.csv",

    "srag_2022.csv": "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SRAG/2022/INFLUD22-23-03-2026.csv",

    "srag_2023.csv": "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SRAG/2023/INFLUD23-23-03-2026.csv",

    "srag_2024.csv": "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SRAG/2024/INFLUD24-23-03-2026.csv",

    "srag_2025.csv": "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SRAG/2025/INFLUD25-01-06-2026.csv",

    "srag_2026.csv": "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/SRAG/2026/INFLUD26-01-06-2026.csv"
}

# 5. Download dos arquivos CSV com tentativas automáticas
print("Iniciando o download dos dados de SRAG...")

for nome, url in arquivos.items():

    print(f"\nBaixando {nome}...")

    arquivo_temp = nome + ".part"

    for tentativa in range(1, 6):

        try:
            requisicao = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            with urllib.request.urlopen(
                requisicao, timeout=120
            ) as resposta:

                with open(arquivo_temp, "wb") as arquivo:
                    shutil.copyfileobj(resposta, arquivo)

            if os.path.getsize(arquivo_temp) == 0:
                raise OSError("Arquivo baixado está vazio.")

            os.replace(arquivo_temp, nome)

            print(f"{nome} baixado com sucesso!")
            break

        except (
            urllib.error.URLError,
            TimeoutError,
            ConnectionError,
            OSError,
            http.client.HTTPException
        ) as erro:

            if os.path.exists(arquivo_temp):
                os.remove(arquivo_temp)

            if tentativa == 5:
                raise RuntimeError(
                    f"Não foi possível baixar {nome} após 5 tentativas."
                ) from erro

            espera = tentativa * 5

            print(f"Erro no download: {erro}")
            print(
                f"Tentativa {tentativa}/5. "
                f"Tentando novamente em {espera} segundos..."
            )

            time.sleep(espera)

print("\nTodos os arquivos foram baixados!")

# 6. Criação do arquivo consolidado
print("\nCriando o arquivo final consolidado...")

with open("dataset_srag_consolidado.csv", "wb") as destino:

    # 7. Copiar o primeiro arquivo completo, incluindo o cabeçalho
    with open("srag_2021.csv", "rb") as origem:

        shutil.copyfileobj(origem, destino)

    # 8. Consolidar os arquivos dos anos seguintes
    for ano in range(2022, 2027):

        nome = f"srag_{ano}.csv"

        print(f"Consolidando dados de {ano}...")

        with open(nome, "rb") as origem:

            # Pular a primeira linha para evitar repetição do cabeçalho
            origem.readline()

            # Adicionar os dados ao arquivo consolidado
            shutil.copyfileobj(origem, destino)

# 9. Finalização
print("-----------------------------------")
print("PROCESSO CONCLUÍDO COM SUCESSO!")
print("Arquivo dataset_srag_consolidado.csv gerado.")
print("-----------------------------------")