"""Treinamento de modelos preditivos de risco epidemiológico."""
import json
import logging
from pathlib import Path

import duckdb
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import (
    accuracy_score, f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import train_test_split

from pipelines.config import DATA_TRUSTED, DUCKDB_PATH

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ARTIFACTS_DIR = Path(__file__).parent / "artifacts"
ARTIFACTS_DIR.mkdir(exist_ok=True)


def build_features() -> pd.DataFrame:
    casos_path = DATA_TRUSTED / "casos_saude_trusted.csv"
    if not casos_path.exists():
        casos_path = DATA_TRUSTED / "casos_dengue_trusted.csv"
    casos = pd.read_csv(casos_path)
    clima = pd.read_csv(DATA_TRUSTED / "clima_trusted.csv")
    pop = pd.read_csv(DATA_TRUSTED / "populacao_trusted.csv")

    features = []
    for ibge in casos["codigo_ibge"].unique():
        mc = casos[casos["codigo_ibge"] == ibge].sort_values("data")
        if len(mc) < 8:
            continue

        pop_val = pop[pop["codigo_ibge"] == ibge]["populacao_estimada"].iloc[0]
        cl = clima[clima["codigo_ibge"] == ibge].sort_values("data")

        for i in range(4, len(mc)):
            window = mc.iloc[i - 4:i]
            future = mc.iloc[i:i + 4]["quantidade_casos"].sum() if i + 4 <= len(mc) else mc.iloc[i:]["quantidade_casos"].sum()
            current = window["quantidade_casos"].sum()
            variacao = (current - mc.iloc[i - 8:i - 4]["quantidade_casos"].sum()) / max(mc.iloc[i - 8:i - 4]["quantidade_casos"].sum(), 1)
            media_movel = window["quantidade_casos"].mean()
            taxa = (current / 4 / pop_val) * 100000

            cl_idx = min(i, len(cl) - 1)
            temp = cl.iloc[cl_idx]["temperatura_media"] if len(cl) else 25
            chuva = cl.iloc[cl_idx]["precipitacao_mm"] if len(cl) else 0
            umidade = cl.iloc[cl_idx]["umidade_media"] if len(cl) else 60

            target = 1 if future > current * 1.2 else 0

            features.append({
                "codigo_ibge": ibge,
                "media_movel": media_movel,
                "variacao_semanal": variacao,
                "taxa_100k": taxa,
                "temperatura": temp,
                "chuva": chuva,
                "umidade": umidade,
                "populacao": pop_val,
                "densidade": pop_val / 200,
                "semana_epidemiologica": mc.iloc[i]["semana_epidemiologica"],
                "target_aumento": target,
                "casos_futuros": future,
            })

    return pd.DataFrame(features)


FEATURE_COLS = [
    "media_movel", "variacao_semanal", "taxa_100k", "temperatura",
    "chuva", "umidade", "populacao", "densidade", "semana_epidemiologica",
]


def train():
    df = build_features()
    if len(df) < 20:
        logger.warning("Dados insuficientes para treino (%d amostras)", len(df))
        return None

    X = df[FEATURE_COLS].fillna(0)
    y = df["target_aumento"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    clf = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    y_prob = clf.predict_proba(X_test)[:, 1]

    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, y_pred, zero_division=0), 4),
        "roc_auc": round(roc_auc_score(y_test, y_prob) if len(set(y_test)) > 1 else 0.5, 4),
        "samples": len(df),
    }

    iso = IsolationForest(contamination=0.1, random_state=42)
    iso.fit(X)

    joblib.dump(clf, ARTIFACTS_DIR / "risk_classifier.joblib")
    joblib.dump(iso, ARTIFACTS_DIR / "anomaly_detector.joblib")
    joblib.dump(FEATURE_COLS, ARTIFACTS_DIR / "feature_cols.joblib")

    with open(ARTIFACTS_DIR / "metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    logger.info("Modelo treinado: F1=%.3f, AUC=%.3f, amostras=%d", metrics["f1"], metrics["roc_auc"], metrics["samples"])
    return metrics


if __name__ == "__main__":
    train()
