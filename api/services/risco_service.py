"""Serviços de consulta de risco e indicadores."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from api.database import query, query_one


def list_municipios(uf: str | None = None, search: str | None = None) -> list[dict]:
    sql = (
        "SELECT CAST(codigo_ibge AS VARCHAR) as codigo_ibge, nome_municipio, uf, "
        "populacao_estimada, latitude, longitude FROM dim_municipio WHERE 1=1"
    )
    params: list = []
    if uf:
        sql += " AND uf = ?"
        params.append(uf)
    if search:
        sql += " AND LOWER(nome_municipio) LIKE ?"
        params.append(f"%{search.lower()}%")
    sql += " ORDER BY nome_municipio"
    return query(sql, params)


def get_municipio(codigo_ibge: str) -> dict | None:
    return query_one(
        "SELECT * FROM dim_municipio WHERE codigo_ibge = ?",
        [codigo_ibge.zfill(7)],
    )


def list_doencas() -> list[dict]:
    return query("SELECT nome_doenca, categoria, tipo_transmissao, descricao FROM dim_doenca")


def get_risco_municipio(codigo_ibge: str, doenca: str | None = None) -> list[dict]:
    ibge = codigo_ibge.zfill(7)
    if doenca:
        return query(
            "SELECT * FROM mart_risco_municipal WHERE codigo_ibge = ? AND LOWER(doenca) = LOWER(?)",
            [ibge, doenca],
        )
    return query("SELECT * FROM mart_risco_municipal WHERE codigo_ibge = ?", [ibge])


def get_serie_temporal(codigo_ibge: str, doenca: str) -> list[dict]:
    ibge = codigo_ibge.zfill(7)
    return query(
        """SELECT data, quantidade_casos, taxa_por_100k
           FROM fato_casos_saude
           WHERE codigo_ibge = ? AND LOWER(doenca) = LOWER(?)
           ORDER BY data""",
        [ibge, doenca],
    )


def get_alertas(ativo: bool = True, uf: str | None = None) -> list[dict]:
    sql = """
        SELECT a.*, m.uf
        FROM mart_alertas_epidemiologicos a
        JOIN dim_municipio m ON a.codigo_ibge = m.codigo_ibge
        WHERE 1=1
    """
    params: list = []
    if uf:
        sql += " AND m.uf = ?"
        params.append(uf)
    if ativo:
        sql += " AND a.ativo = true"
    sql += " ORDER BY a.data_alerta DESC"
    rows = query(sql, params)
    for row in rows:
        if isinstance(row.get("indicadores_disparo"), str):
            try:
                row["indicadores_disparo"] = json.loads(row["indicadores_disparo"])
            except json.JSONDecodeError:
                row["indicadores_disparo"] = {}
    return rows


def get_ranking(doenca: str = "Dengue", limit: int = 20) -> list[dict]:
    return query(
        """SELECT codigo_ibge, nome_municipio, doenca, score_risco, nivel_risco, tendencia
           FROM mart_risco_municipal
           WHERE LOWER(doenca) = LOWER(?)
           ORDER BY score_risco DESC
           LIMIT ?""",
        [doenca, limit],
    )


def get_previsao(codigo_ibge: str, doenca: str) -> dict:
    from models.predict import predict_risk

    ibge = codigo_ibge.zfill(7)
    mun = get_municipio(ibge)
    risco = query_one(
        "SELECT * FROM mart_risco_municipal WHERE codigo_ibge = ? AND LOWER(doenca) = LOWER(?)",
        [ibge, doenca],
    )
    pred = predict_risk(ibge)

    return {
        "municipio": mun["nome_municipio"] if mun else ibge,
        "codigo_ibge": ibge,
        "doenca": doenca,
        "previsao_4_semanas": pred.get("previsao_casos_4_semanas", risco.get("previsao_4_semanas", 0) if risco else 0),
        "probabilidade_aumento": pred.get("probabilidade_aumento", 0.5),
        "anomalia_detectada": pred.get("anomalia", False),
        "confianca_modelo": risco.get("confianca_modelo", 0.7) if risco else 0.7,
    }
