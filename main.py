import os

import pandas as pd
import requests

from config import (
    INPUT_FILE,
    OUTPUT_FILE,
    CACHE_DB,
    SHEET_COLABORADORES,
    SHEET_ESCRITORIOS,
    COL_ID,
    COL_NOME,
    COL_CPF,
    COL_CEP_RES,
    COL_ESCRITORIO_ATUAL,
    COL_ID_ESCRITORIO,
    COL_NOME_ESCRITORIO,
    COL_CEP_ESCRITORIO
)

from database import (
    conectar_cache,
    buscar_cache,
    salvar_cache
)

from geocoding import geocode_cep

from utils import (
    normalize_cep,
    haversine_km
)


def main():

    if not os.path.exists(INPUT_FILE):
        raise FileNotFoundError(
            f"Arquivo de entrada não encontrado: {INPUT_FILE}"
        )

    print("Lendo abas do Excel...")

    colaboradores = pd.read_excel(
        INPUT_FILE,
        sheet_name=SHEET_COLABORADORES,
        dtype=str,
        engine="openpyxl"
    )

    escritorios = pd.read_excel(
        INPUT_FILE,
        sheet_name=SHEET_ESCRITORIOS,
        dtype=str,
        engine="openpyxl"
    )

    # ==========================================
    # VALIDAÇÃO DAS COLUNAS
    # ==========================================

    colab_cols = [
        COL_ID,
        COL_NOME,
        COL_CPF,
        COL_CEP_RES,
        COL_ESCRITORIO_ATUAL
    ]

    escr_cols = [
        COL_ID_ESCRITORIO,
        COL_NOME_ESCRITORIO,
        COL_CEP_ESCRITORIO
    ]

    missing_colab = [
        col for col in colab_cols
        if col not in colaboradores.columns
    ]

    missing_escr = [
        col for col in escr_cols
        if col not in escritorios.columns
    ]

    if missing_colab:
        raise ValueError(
            f"Colunas ausentes na aba colaboradores: {missing_colab}"
        )

    if missing_escr:
        raise ValueError(
            f"Colunas ausentes na aba escritorios: {missing_escr}"
        )

    # ==========================================
    # NORMALIZAÇÃO DOS CEPS
    # ==========================================

    colaboradores["_cep_res"] = colaboradores[
        COL_CEP_RES
    ].apply(normalize_cep)

    escritorios["_cep_escritorio"] = escritorios[
        COL_CEP_ESCRITORIO
    ].apply(normalize_cep)

    # ==========================================
    # INICIALIZAÇÃO DO CACHE
    # ==========================================

    session = requests.Session()
    conn = conectar_cache(CACHE_DB)

    try:

        cache = {}

        ceps_colab = set(
            colaboradores["_cep_res"].dropna().unique()
        )

        ceps_escr = set(
            escritorios["_cep_escritorio"].dropna().unique()
        )

        ceps_unicos = ceps_colab | ceps_escr

        print(
            f"CEPs únicos para geocodificar: {len(ceps_unicos)}"
        )

        # ==========================================
        # GEOCODIFICAÇÃO E CACHE
        # ==========================================

        for processed, cep in enumerate(ceps_unicos, start=1):

            dados = buscar_cache(conn, cep)

            if dados is not None:

                print(f"CEP {cep}: encontrado no cache")

            else:

                print(f"CEP {cep}: consultando APIs")

                dados = geocode_cep(cep, session)

                if dados is None:
                    dados = {
                        "coord": None,
                        "display_name": None,
                        "type": None,
                        "class": None,
                        "importance": None
                    }

                salvar_cache(conn, cep, dados)

            cache[cep] = dados

            if processed % 25 == 0 or processed == len(ceps_unicos):
                print(
                    f"Progresso: {processed}/{len(ceps_unicos)}"
                )

        # ==========================================
        # COORDENADAS DOS ESCRITÓRIOS
        # ==========================================

        escritorios_coords = []

        for _, row in escritorios.iterrows():

            cep = row["_cep_escritorio"]
            dados = cache.get(cep) if cep else None

            coord = dados.get("coord") if dados else None

            escritorios_coords.append({
                "id_escritorio": row[COL_ID_ESCRITORIO],
                "nome_escritorio": row[COL_NOME_ESCRITORIO],
                "cep_escritorio": cep,
                "coord": coord
            })

        mapa_escritorios = {
            escritorio["nome_escritorio"]: escritorio
            for escritorio in escritorios_coords
        }

        # ==========================================
        # RECOMENDAÇÕES
        # ==========================================

        resultados = []

        print("Calculando menor distância...")

        for _, colaborador in colaboradores.iterrows():

            cep_res = colaborador["_cep_res"]

            dados_geo = cache.get(cep_res) if cep_res else None
            coord_res = dados_geo.get("coord") if dados_geo else None

            escritorio_atual = colaborador[COL_ESCRITORIO_ATUAL]

            distancia_escritorio_atual = None

            escritorio_origem = mapa_escritorios.get(
                escritorio_atual
            )

            if (
                escritorio_origem
                and escritorio_origem.get("coord")
                and coord_res
            ):
                distancia_escritorio_atual = haversine_km(
                    coord_res[0],
                    coord_res[1],
                    escritorio_origem["coord"][0],
                    escritorio_origem["coord"][1]
                )

            if not coord_res:

                resultados.append({
                    COL_ID: colaborador[COL_ID],
                    COL_NOME: colaborador[COL_NOME],
                    COL_CEP_RES: colaborador[COL_CEP_RES],
                    COL_ESCRITORIO_ATUAL: escritorio_atual,
                    "distancia_escritorio_atual_km": distancia_escritorio_atual,
                    "escritorio_recomendado": "NAO_LOCALIZADO",
                    "distancia_escritorio_recomendado_km": None,
                    "display_name": (
                        dados_geo.get("display_name") if dados_geo else None
                    ),
                    "tipo": dados_geo.get("type") if dados_geo else None,
                    "classe": dados_geo.get("class") if dados_geo else None,
                    "importance": dados_geo.get("importance") if dados_geo else None,
                    "latitude": None,
                    "longitude": None
                })

                continue

            melhor_escritorio = None
            menor_distancia = None

            for escritorio in escritorios_coords:

                if not escritorio["coord"]:
                    continue

                distancia = haversine_km(
                    coord_res[0],
                    coord_res[1],
                    escritorio["coord"][0],
                    escritorio["coord"][1]
                )

                if (
                    menor_distancia is None
                    or distancia < menor_distancia
                ):
                    menor_distancia = distancia
                    melhor_escritorio = escritorio["nome_escritorio"]

            if melhor_escritorio is None:
                melhor_escritorio = "NAO_LOCALIZADO"

            resultados.append({
                COL_ID: colaborador[COL_ID],
                COL_NOME: colaborador[COL_NOME],
                COL_CEP_RES: colaborador[COL_CEP_RES],
                COL_ESCRITORIO_ATUAL: escritorio_atual,
                "distancia_escritorio_atual_km": distancia_escritorio_atual,
                "escritorio_recomendado": melhor_escritorio,
                "distancia_escritorio_recomendado_km": menor_distancia,
                "display_name": dados_geo.get("display_name"),
                "tipo": dados_geo.get("type"),
                "classe": dados_geo.get("class"),
                "importance": dados_geo.get("importance"),
                "latitude": coord_res[0],
                "longitude": coord_res[1]
            })

        # ==========================================
        # EXPORTAÇÃO DO RESULTADO
        # ==========================================

        resultado_df = pd.DataFrame(resultados)

        print("Salvando resultado...")

        with pd.ExcelWriter(
            OUTPUT_FILE,
            engine="openpyxl"
        ) as writer:

            resultado_df.to_excel(
                writer,
                sheet_name="estudo_resultado",
                index=False
            )

        print("\nProcesso concluído!")
        print(f"Arquivo gerado: {OUTPUT_FILE}")

    finally:
        conn.close()
        session.close()


if __name__ == "__main__":
    main()