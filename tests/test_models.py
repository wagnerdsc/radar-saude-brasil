"""Testes dos modelos de ML."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DUCKDB = ROOT / "data" / "analytics" / "radar_saude.duckdb"


@pytest.fixture(scope="module", autouse=True)
def setup_data():
    if not DUCKDB.exists():
        from scripts.generate_seed_data import main
        main()
        from pipelines.run_all import main as run_pipeline
        run_pipeline()


def test_train_model():
    from models.train_model import train
    metrics = train()
    if metrics:
        assert "f1" in metrics
        assert metrics["samples"] > 0


def test_predict():
    from models.predict import predict_risk
    result = predict_risk("5208707")
    assert "probabilidade_aumento" in result
    assert "previsao_casos_4_semanas" in result


def test_explain():
    from models.explain import global_importance
    imp = global_importance()
    assert isinstance(imp, dict)
