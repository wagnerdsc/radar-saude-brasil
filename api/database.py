"""Conexão com DuckDB (analytics) e PostgreSQL (opcional)."""
import os
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DUCKDB_PATH = Path(os.getenv("DUCKDB_PATH", ROOT / "data" / "analytics" / "radar_saude.duckdb"))


def get_connection():
    if not DUCKDB_PATH.exists():
        raise FileNotFoundError(
            f"Banco analítico não encontrado: {DUCKDB_PATH}. "
            "Execute: python scripts/generate_seed_data.py && python pipelines/run_all.py"
        )
    return duckdb.connect(str(DUCKDB_PATH), read_only=True)


def _normalize_row(row: dict) -> dict:
    if "codigo_ibge" in row and row["codigo_ibge"] is not None:
        row["codigo_ibge"] = str(row["codigo_ibge"]).zfill(7)
    return row


def query(sql: str, params: list | None = None) -> list[dict]:
    conn = get_connection()
    try:
        result = conn.execute(sql, params or []).fetchdf()
        return [_normalize_row(r) for r in result.to_dict(orient="records")]
    finally:
        conn.close()


def query_one(sql: str, params: list | None = None) -> dict | None:
    rows = query(sql, params)
    return rows[0] if rows else None
