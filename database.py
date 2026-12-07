import sqlite3
from typing import Optional, Dict


def conectar_cache(path: str) -> sqlite3.Connection:
    """Cria a conexão e inicializa a tabela de cache, se necessário."""

    conn = sqlite3.connect(path)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS cache_geografico (
            cep TEXT PRIMARY KEY,
            latitude REAL,
            longitude REAL,
            display_name TEXT,
            tipo TEXT,
            classe TEXT,
            importance REAL,
            status TEXT,
            data_consulta TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()

    return conn


def buscar_cache(
    conn: sqlite3.Connection,
    cep: str
) -> Optional[Dict]:
    """Busca as informações geográficas de um CEP no SQLite."""

    resultado = conn.execute("""
        SELECT
            latitude,
            longitude,
            display_name,
            tipo,
            classe,
            importance,
            status
        FROM cache_geografico
        WHERE cep = ?
    """, (cep,)).fetchone()

    if resultado is None:
        return None

    (
        latitude,
        longitude,
        display_name,
        tipo,
        classe,
        importance,
        status
    ) = resultado

    coord = None

    if latitude is not None and longitude is not None:
        coord = (latitude, longitude)

    return {
        "coord": coord,
        "display_name": display_name,
        "type": tipo,
        "class": classe,
        "importance": importance,
        "status": status
    }


def salvar_cache(
    conn: sqlite3.Connection,
    cep: str,
    dados: Dict
) -> None:
    """Insere ou atualiza os dados geográficos de um CEP."""

    coord = dados.get("coord")

    latitude = coord[0] if coord else None
    longitude = coord[1] if coord else None

    status = "LOCALIZADO" if coord else "NAO_LOCALIZADO"

    conn.execute("""
        INSERT INTO cache_geografico (
            cep,
            latitude,
            longitude,
            display_name,
            tipo,
            classe,
            importance,
            status,
            data_consulta
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)

        ON CONFLICT(cep) DO UPDATE SET
            latitude = excluded.latitude,
            longitude = excluded.longitude,
            display_name = excluded.display_name,
            tipo = excluded.tipo,
            classe = excluded.classe,
            importance = excluded.importance,
            status = excluded.status,
            data_consulta = CURRENT_TIMESTAMP
    """, (
        cep,
        latitude,
        longitude,
        dados.get("display_name"),
        dados.get("type"),
        dados.get("class"),
        dados.get("importance"),
        status
    ))

    conn.commit()