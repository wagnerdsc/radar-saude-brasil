"""Predições de risco com modelos treinados."""
import logging
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from pipelines.config import DATA_TRUSTED, DUCKDB_PATH

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ARTIFACTS_DIR = Path(__file__).parent / "artifacts"


def _load_model():
    clf_path = ARTIFACTS_DIR / "risk_classifier.joblib"
    if not clf_path.exists():
        return None, None, None
    return (
        joblib.load(clf_path),
        joblib.load(ARTIFACTS_DIR / "anomaly_detector.joblib"),
        joblib.load(ARTIFACTS_DIR / "feature_cols.joblib"),
    )


def build_current_features(ibge: str) -> dict | None:
    casos_path = DATA_TRUSTED / "casos_saude_trusted.csv"
    if not casos_path.exists():
        casos_path = DATA_TRUSTED / "casos_dengue_trusted.csv"
    casos = pd.read_csv(casos_path)
    clima = pd.read_csv(DATA_TRUSTED / "clima_trusted.csv")
    pop = pd.read_csv(DATA_TRUSTED / "populacao_trusted.csv")

    mc = casos[casos["codigo_ibge"] == ibge].sort_values("data")
    if len(mc) < 4:
        return None

    pop_val = pop[pop["codigo_ibge"] == ibge]["populacao_estimada"].iloc[0]
    cl = clima[clima["codigo_ibge"] == ibge].sort_values("data")
    window = mc.tail(4)
    prev = mc.tail(8).head(4)

    current = window["quantidade_casos"].sum()
    prev_sum = prev["quantidade_casos"].sum() if len(prev) == 4 else current

    return {
        "media_movel": window["quantidade_casos"].mean(),
        "variacao_semanal": (current - prev_sum) / max(prev_sum, 1),
        "taxa_100k": (current / 4 / pop_val) * 100000,
        "temperatura": cl.tail(1)["temperatura_media"].iloc[0] if len(cl) else 25,
        "chuva": cl.tail(1)["precipitacao_mm"].iloc[0] if len(cl) else 0,
        "umidade": cl.tail(1)["umidade_media"].iloc[0] if len(cl) else 60,
        "populacao": pop_val,
        "densidade": pop_val / 200,
        "semana_epidemiologica": mc.tail(1)["semana_epidemiologica"].iloc[0],
    }


def predict_risk(ibge: str) -> dict:
    clf, iso, feature_cols = _load_model()
    features = build_current_features(ibge)

    if not features:
        return {"probabilidade_aumento": 0.5, "anomalia": False, "previsao_casos_4_semanas": 0}

    if clf is None:
        media = features["media_movel"]
        return {
            "probabilidade_aumento": min(0.95, features["variacao_semanal"] * 0.3 + 0.4),
            "anomalia": features["taxa_100k"] > 80,
            "previsao_casos_4_semanas": int(media * 4 * (1 + features["variacao_semanal"] * 0.5)),
        }

    X = pd.DataFrame([features])[feature_cols].fillna(0)
    prob = float(clf.predict_proba(X)[0][1])
    anomalia = bool(iso.predict(X)[0] == -1)
    previsao = int(features["media_movel"] * 4 * (1 + prob * 0.5))

    return {
        "probabilidade_aumento": round(prob, 3),
        "anomalia": anomalia,
        "previsao_casos_4_semanas": previsao,
    }


def run_predictions():
    import duckdb
    conn = duckdb.connect(str(DUCKDB_PATH))
    muns = conn.execute("SELECT codigo_ibge FROM dim_municipio").fetchdf()
    conn.close()

    results = []
    for ibge in muns["codigo_ibge"]:
        pred = predict_risk(ibge)
        pred["codigo_ibge"] = ibge
        results.append(pred)

    out = pd.DataFrame(results)
    out.to_csv(ARTIFACTS_DIR / "predictions.csv", index=False)
    logger.info("Predições geradas para %d municípios", len(results))
    return out


if __name__ == "__main__":
    run_predictions()
