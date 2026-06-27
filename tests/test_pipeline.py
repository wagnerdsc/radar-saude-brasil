"""Testes dos pipelines de dados."""
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def test_seed_data_exists():
    raw = ROOT / "data" / "raw"
    if not (raw / "datasus" / "dengue" / "casos_dengue_go.csv").exists():
        from scripts.generate_seed_data import main
        main()
    assert (raw / "datasus" / "dengue" / "casos_dengue_go.csv").exists()


def test_pipeline_transform():
    from pipelines.transform_saude import run_all
    run_all()
    trusted = ROOT / "data" / "trusted"
    assert (trusted / "casos_dengue_trusted.csv").exists()
    df = pd.read_csv(trusted / "casos_dengue_trusted.csv")
    assert len(df) > 0
    assert df["codigo_ibge"].astype(str).str.len().min() == 7


def test_build_marts():
    from pipelines.build_marts import build_warehouse
    path = build_warehouse()
    assert path.exists()
    import duckdb
    conn = duckdb.connect(str(path), read_only=True)
    n = conn.execute("SELECT COUNT(*) FROM mart_risco_municipal").fetchone()[0]
    conn.close()
    assert n > 0
