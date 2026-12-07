import math
import re
from typing import Optional

import pandas as pd


def normalize_cep(cep_raw: Optional[str]) -> Optional[str]:
    """
    Normaliza CEP para 8 dígitos:
    - Mantém somente números.
    - Reinsere o zero inicial quando o Excel removeu.
    - Retorna None se o CEP for inválido.
    """

    if cep_raw is None or (
        isinstance(cep_raw, float) and pd.isna(cep_raw)
    ):
        return None

    cep = re.sub(r"\D", "", str(cep_raw).strip())

    if len(cep) == 7:
        cep = "0" + cep

    return cep if len(cep) == 8 else None


def haversine_km(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float
) -> float:
    """
    Calcula a distância em linha reta entre duas coordenadas,
    utilizando a fórmula de Haversine.
    """

    earth_radius = 6371.0

    lat1, lon1, lat2, lon2 = map(
        math.radians,
        [lat1, lon1, lat2, lon2]
    )

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    return 2 * earth_radius * math.asin(math.sqrt(a))