"""Explicabilidade com importância de features (SHAP simplificado)."""
import json
import logging
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ARTIFACTS_DIR = Path(__file__).parent / "artifacts"

FEATURE_LABELS = {
    "media_movel": "média móvel de casos",
    "variacao_semanal": "variação semanal de casos",
    "taxa_100k": "taxa por 100 mil habitantes",
    "temperatura": "temperatura média",
    "chuva": "volume de chuvas",
    "umidade": "umidade relativa",
    "populacao": "população do município",
    "densidade": "densidade demográfica",
    "semana_epidemiologica": "sazonalidade (semana epidemiológica)",
}


def explain_features(ibge: str, features: dict) -> list[str]:
    clf_path = ARTIFACTS_DIR / "risk_classifier.joblib"
    if not clf_path.exists():
        fatores = []
        if features.get("variacao_semanal", 0) > 0.2:
            fatores.append("aumento de casos nas últimas semanas")
        if features.get("chuva", 0) > 60:
            fatores.append("volume de chuvas acima da média")
        if 22 <= features.get("temperatura", 0) <= 32:
            fatores.append("temperatura favorável ao vetor")
        return fatores or ["padrão epidemiológico dentro da média sazonal"]

    clf = joblib.load(clf_path)
    feature_cols = joblib.load(ARTIFACTS_DIR / "feature_cols.joblib")
    importances = clf.feature_importances_

    ranked = sorted(zip(feature_cols, importances), key=lambda x: x[1], reverse=True)
    fatores = []
    for feat, imp in ranked[:3]:
        if imp > 0.05:
            label = FEATURE_LABELS.get(feat, feat)
            val = features.get(feat, 0)
            fatores.append(f"{label} (importância: {imp:.0%}, valor atual: {val:.1f})")

    return fatores or ["fatores múltiplos contribuindo para o risco"]


def global_importance() -> dict:
    clf_path = ARTIFACTS_DIR / "risk_classifier.joblib"
    if not clf_path.exists():
        return {}
    clf = joblib.load(clf_path)
    feature_cols = joblib.load(ARTIFACTS_DIR / "feature_cols.joblib")
    return {
        FEATURE_LABELS.get(f, f): round(float(imp), 4)
        for f, imp in zip(feature_cols, clf.feature_importances_)
    }


if __name__ == "__main__":
    print(json.dumps(global_importance(), indent=2, ensure_ascii=False))
