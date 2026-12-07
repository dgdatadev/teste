import time
from typing import Optional, Dict

import requests

from config import (
    NOMINATIM_URL,
    USER_AGENT,
    VIACEP_URL_TEMPLATE,
    REQUEST_INTERVAL_SEC,
    MAX_RETRIES,
    BACKOFF_BASE_SEC
)


def escolher_melhor_resultado(resultados: list) -> Optional[Dict]:
    """Seleciona o resultado mais relevante retornado pelo Nominatim."""

    if not resultados:
        return None

    melhor = None
    maior_score = -999

    for resultado in resultados:
        score = 0

        tipo = (resultado.get("type") or "").lower()
        importance = resultado.get("importance") or 0

        if tipo in ["house", "building", "residential"]:
            score += 100
        elif tipo == "road":
            score += 80
        elif tipo == "postcode":
            score += 70
        elif tipo in ["suburb", "neighbourhood"]:
            score += 30
        elif tipo in [
            "city",
            "town",
            "municipality",
            "administrative",
            "state"
        ]:
            score -= 100

        score += importance * 10

        if score > maior_score:
            maior_score = score
            melhor = resultado

    return melhor


def nominatim_query(
    session: requests.Session,
    params: dict
) -> Optional[Dict]:
    """Consulta o Nominatim com tentativas e backoff."""

    headers = {"User-Agent": USER_AGENT}

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(
                NOMINATIM_URL,
                params=params,
                headers=headers,
                timeout=25
            )

            time.sleep(REQUEST_INTERVAL_SEC)

            if response.status_code != 200:
                wait = BACKOFF_BASE_SEC ** attempt

                print(
                    f"[{attempt}/{MAX_RETRIES}] "
                    f"HTTP {response.status_code} Nominatim. "
                    f"Aguardando {wait:.1f}s..."
                )

                time.sleep(wait)
                continue

            data = response.json()

            if not data:
                return None

            return escolher_melhor_resultado(data)

        except requests.RequestException as error:
            wait = BACKOFF_BASE_SEC ** attempt

            print(
                f"[{attempt}/{MAX_RETRIES}] "
                f"Erro de rede Nominatim: {error}. "
                f"Retentando em {wait:.1f}s..."
            )

            time.sleep(wait)

        except Exception as error:
            print(f"[ERRO] Nominatim falhou: {error}")
            return None

    return None


def geocode_via_nominatim_by_text(
    session: requests.Session,
    text: str
) -> Optional[Dict]:
    """Consulta o Nominatim utilizando uma busca textual."""

    params = {
        "q": text,
        "format": "jsonv2",
        "limit": 5,
        "addressdetails": 0,
        "countrycodes": "br"
    }

    resultado = nominatim_query(session, params)

    if not resultado:
        return None

    return {
        "coord": (
            float(resultado["lat"]),
            float(resultado["lon"])
        ),
        "display_name": resultado.get("display_name"),
        "type": resultado.get("type"),
        "class": resultado.get("class"),
        "importance": resultado.get("importance")
    }


def geocode_via_nominatim_by_postalcode(
    session: requests.Session,
    cep: str
) -> Optional[Dict]:
    """Consulta o Nominatim utilizando o parâmetro postalcode."""

    params = {
        "postalcode": cep,
        "countrycodes": "br",
        "format": "jsonv2",
        "limit": 5,
        "addressdetails": 1
    }

    resultado = nominatim_query(session, params)

    if not resultado:
        return None

    return {
        "coord": (
            float(resultado["lat"]),
            float(resultado["lon"])
        ),
        "display_name": resultado.get("display_name"),
        "type": resultado.get("type"),
        "class": resultado.get("class"),
        "importance": resultado.get("importance")
    }


def via_cep_lookup(
    cep: str,
    session: requests.Session
) -> Optional[Dict]:
    """Consulta o ViaCEP para obter informações do endereço."""

    try:
        response = session.get(
            VIACEP_URL_TEMPLATE.format(cep=cep),
            timeout=15
        )

        if response.status_code != 200:
            return None

        data = response.json()

        if data.get("erro"):
            return None

        return data

    except requests.RequestException:
        return None


def geocode_via_viacep_then_nominatim(
    session: requests.Session,
    cep: str
) -> Optional[Dict]:
    """Utiliza o endereço do ViaCEP para montar buscas no Nominatim."""

    data = via_cep_lookup(cep, session)

    if not data:
        return None

    logradouro = (data.get("logradouro") or "").strip()
    bairro = (data.get("bairro") or "").strip()
    localidade = (data.get("localidade") or "").strip()
    uf = (data.get("uf") or "").strip()

    candidates = []

    if logradouro and bairro:
        candidates.append(
            f"{logradouro}, {bairro}, {localidade} - {uf}, Brasil"
        )

        candidates.append(
            f"{logradouro}, {bairro}, {localidade} - {uf}, {cep}, Brasil"
        )

    if logradouro:
        candidates.append(
            f"{logradouro}, {localidade} - {uf}, Brasil"
        )

        candidates.append(
            f"{logradouro}, {localidade} - {uf}, {cep}, Brasil"
        )

    if bairro:
        candidates.append(
            f"{bairro}, {localidade} - {uf}, Brasil"
        )

    candidates.append(
        f"{localidade} - {uf}, {cep}, Brasil"
    )

    candidates.append(
        f"{localidade} - {uf}, Brasil"
    )

    for query in candidates:
        resultado = geocode_via_nominatim_by_text(
            session,
            query
        )

        if resultado:
            return resultado

    return None


def geocode_cep(
    cep: str,
    session: requests.Session
) -> Optional[Dict]:
    """
    Estratégia de geocodificação:

    1. Nominatim por texto livre.
    2. Nominatim pelo parâmetro postalcode.
    3. ViaCEP para obter o endereço e novas consultas ao Nominatim.
    """

    if not cep:
        return None

    resultado = geocode_via_nominatim_by_text(
        session,
        f"{cep} Brasil"
    )

    if resultado:
        return resultado

    resultado = geocode_via_nominatim_by_postalcode(
        session,
        cep
    )

    if resultado:
        return resultado

    return geocode_via_viacep_then_nominatim(
        session,
        cep
    )