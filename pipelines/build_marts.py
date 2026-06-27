"""Constrói Data Warehouse analítico (DuckDB) e marts de risco/alertas — multi-doença."""
import json
import logging

import duckdb
import numpy as np
import pandas as pd

from pipelines.config import DATA_TRUSTED, DOENCAS_DIM, DUCKDB_PATH

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RECOMENDACOES = {
    "Dengue": {
        "critico": "Risco crítico de dengue: elimine água parada, use repelente e procure atendimento imediato em caso de febre.",
        "alto": "Elimine criadouros do Aedes, use repelente e procure atendimento em caso de febre persistente.",
        "moderado": "Mantenha vigilância contra o mosquito Aedes.",
        "baixo": "Risco baixo, mas mantenha cuidados básicos de prevenção.",
    },
    "Chikungunya": {
        "critico": "Risco crítico: use repelente, evite áreas com mosquitos e procure atendimento para febre e dores articulares intensas.",
        "alto": "Use repelente e elimine água parada. Dores articulares intensas requerem avaliação médica.",
        "moderado": "Redobre cuidados contra picadas de mosquito.",
        "baixo": "Risco baixo. Mantenha prevenção básica.",
    },
    "Zika": {
        "critico": "Risco crítico: gestantes devem seguir acompanhamento pré-natal rigoroso. Use repelente.",
        "alto": "Gestantes: consulte seu médico. Elimine criadouros e use repelente.",
        "moderado": "Atenção especial para gestantes. Use repelente.",
        "baixo": "Risco baixo. Gestantes devem manter acompanhamento pré-natal.",
    },
    "Influenza": {
        "critico": "Risco crítico de influenza: vacine-se, evite aglomerações e procure atendimento se tiver dificuldade para respirar.",
        "alto": "Vacine-se contra a gripe. Evite contato com pessoas doentes.",
        "moderado": "Considere vacinação e higiene das mãos.",
        "baixo": "Risco baixo. Mantenha vacinação em dia.",
    },
    "Doencas Respiratorias": {
        "critico": "Risco crítico: procure atendimento imediato se tiver falta de ar ou febre alta.",
        "alto": "Evite aglomerações, use máscara se sintomático e procure atendimento se piorar.",
        "moderado": "Higiene das mãos e evitar locais fechados.",
        "baixo": "Risco baixo. Mantenha hábitos de prevenção respiratória.",
    },
}


def nivel_risco(score: float) -> str:
    if score >= 75:
        return "critico"
    if score >= 50:
        return "alto"
    if score >= 25:
        return "moderado"
    return "baixo"


def tendencia(variacao: float) -> str:
    if variacao > 10:
        return "crescente"
    if variacao < -10:
        return "decrescente"
    return "estavel"


def calcular_risco(casos_df: pd.DataFrame, clima_df: pd.DataFrame, pop_df: pd.DataFrame) -> pd.DataFrame:
    latest_date = casos_df["data"].max()
    records = []

    for (ibge, doenca), group in casos_df.groupby(["codigo_ibge", "doenca"]):
        mun_casos = group.sort_values("data")
        if len(mun_casos) < 4:
            continue

        pop_row = pop_df[pop_df["codigo_ibge"] == ibge]
        pop = int(pop_row["populacao_estimada"].iloc[0]) if len(pop_row) else 100000

        recent = mun_casos.tail(4)
        prev = mun_casos.tail(8).head(4)
        casos_recent = recent["quantidade_casos"].sum()
        casos_prev = prev["quantidade_casos"].sum() if len(prev) == 4 else casos_recent
        variacao = ((casos_recent - casos_prev) / max(casos_prev, 1)) * 100

        taxa = (casos_recent / 4 / pop) * 100000
        media_movel = mun_casos["quantidade_casos"].tail(4).mean()

        clima_recent = clima_df[clima_df["codigo_ibge"] == ibge].tail(4)
        temp_media = clima_recent["temperatura_media"].mean() if len(clima_recent) else 25
        chuva_media = clima_recent["precipitacao_mm"].mean() if len(clima_recent) else 0

        score_casos = min(40, taxa * 2)
        score_tendencia = min(25, max(0, variacao * 0.5))
        score_clima = 0
        is_arbovirose = doenca in ("Dengue", "Chikungunya", "Zika")
        if is_arbovirose:
            if 22 <= temp_media <= 32:
                score_clima += 15
            if chuva_media > 50:
                score_clima += 10
        else:
            if temp_media < 22:
                score_clima += 15

        score = min(100, score_casos + score_tendencia + score_clima + np.random.uniform(0, 5))
        previsao = int(media_movel * 4 * (1 + variacao / 200))

        fatores = []
        if variacao > 20:
            fatores.append("aumento de casos nas últimas semanas")
        if is_arbovirose and chuva_media > 60:
            fatores.append("volume de chuvas acima da média")
        if is_arbovirose and 24 <= temp_media <= 30:
            fatores.append("temperatura favorável ao vetor")
        if not is_arbovirose and temp_media < 20:
            fatores.append("temperaturas baixas favorecem transmissão respiratória")
        if taxa > 50:
            fatores.append("taxa de incidência elevada")
        if not fatores:
            fatores.append("padrão epidemiológico dentro da média sazonal")

        nivel = nivel_risco(score)
        recs = RECOMENDACOES.get(doenca, RECOMENDACOES["Dengue"])

        records.append({
            "codigo_ibge": ibge,
            "nome_municipio": mun_casos["nome_municipio"].iloc[-1],
            "data": latest_date,
            "doenca": doenca,
            "score_risco": round(score, 1),
            "nivel_risco": nivel,
            "tendencia": tendencia(variacao),
            "variacao_percentual": round(variacao, 1),
            "previsao_4_semanas": previsao,
            "taxa_por_100k": round(taxa, 2),
            "fatores_relevantes": fatores,
            "recomendacao": recs.get(nivel, recs["moderado"]),
            "confianca_modelo": round(min(0.95, 0.6 + len(mun_casos) / 100), 2),
        })

    return pd.DataFrame(records)


def gerar_alertas(risco_df: pd.DataFrame) -> pd.DataFrame:
    alertas = []
    for _, row in risco_df.iterrows():
        disparar = False
        indicadores = {}
        if row["variacao_percentual"] > 20:
            disparar = True
            indicadores["crescimento_semanal"] = f"{row['variacao_percentual']}%"
        if row["score_risco"] >= 45:
            disparar = True
            indicadores["score_risco"] = row["score_risco"]
        if row["taxa_por_100k"] > 50:
            disparar = True
            indicadores["taxa_100k"] = row["taxa_por_100k"]
        if disparar:
            alertas.append({
                "codigo_ibge": row["codigo_ibge"],
                "nome_municipio": row["nome_municipio"],
                "doenca": row["doenca"],
                "nivel_alerta": row["nivel_risco"],
                "data_alerta": row["data"],
                "indicadores_disparo": indicadores,
                "explicacao": (
                    f"Alerta de {row['doenca']} em {row['nome_municipio']}: "
                    f"risco {row['nivel_risco']} com tendência {row['tendencia']}."
                ),
                "recomendacao": row["recomendacao"],
                "fonte_dado": "INFODENGUE/IBGE/OPEN-METEO",
                "ativo": True,
            })
    cols = ["codigo_ibge", "nome_municipio", "doenca", "nivel_alerta", "data_alerta",
            "indicadores_disparo", "explicacao", "recomendacao", "fonte_dado", "ativo"]
    return pd.DataFrame(alertas, columns=cols) if alertas else pd.DataFrame(columns=cols)


def build_warehouse():
    casos_path = DATA_TRUSTED / "casos_saude_trusted.csv"
    if not casos_path.exists():
        casos_path = DATA_TRUSTED / "casos_dengue_trusted.csv"
    casos = pd.read_csv(casos_path)
    pop = pd.read_csv(DATA_TRUSTED / "populacao_trusted.csv")
    clima = pd.read_csv(DATA_TRUSTED / "clima_trusted.csv")

    risco = calcular_risco(casos, clima, pop)
    risco["fatores_relevantes"] = risco["fatores_relevantes"].apply(json.dumps)
    alertas = gerar_alertas(risco)
    if len(alertas) and "indicadores_disparo" in alertas.columns:
        alertas["indicadores_disparo"] = alertas["indicadores_disparo"].apply(json.dumps)

    for df in [pop, casos, clima, risco]:
        df["codigo_ibge"] = df["codigo_ibge"].astype(str).str.zfill(7)
    if len(alertas):
        alertas["codigo_ibge"] = alertas["codigo_ibge"].astype(str).str.zfill(7)

    conn = duckdb.connect(str(DUCKDB_PATH))
    conn.register("pop_df", pop)
    conn.register("casos_df", casos)
    conn.register("clima_df", clima)
    conn.register("risco_df", risco)
    conn.register("alertas_df", alertas)

    conn.execute("CREATE OR REPLACE TABLE dim_municipio AS SELECT * FROM pop_df")

    doenca_values = ", ".join(
        f"('{n}', '{c}', '{t}', '{d}')" for n, c, t, d in DOENCAS_DIM
    )
    conn.execute(
        f"CREATE OR REPLACE TABLE dim_doenca AS SELECT * FROM (VALUES {doenca_values}) "
        "AS t(nome_doenca, categoria, tipo_transmissao, descricao)"
    )
    conn.execute("CREATE OR REPLACE TABLE fato_casos_saude AS SELECT * FROM casos_df")
    conn.execute("CREATE OR REPLACE TABLE fato_clima AS SELECT * FROM clima_df")
    conn.execute("CREATE OR REPLACE TABLE mart_risco_municipal AS SELECT * FROM risco_df")
    conn.execute("CREATE OR REPLACE TABLE mart_alertas_epidemiologicos AS SELECT * FROM alertas_df")

    conn.close()
    logger.info("Warehouse: %d municípios | %d riscos | %d alertas | %d doenças",
                len(pop), len(risco), len(alertas), casos["doenca"].nunique())
    return DUCKDB_PATH


if __name__ == "__main__":
    build_warehouse()
