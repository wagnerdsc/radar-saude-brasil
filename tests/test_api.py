"""Testes da API REST."""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DUCKDB = ROOT / "data" / "analytics" / "radar_saude.duckdb"


@pytest.fixture(scope="module")
def client():
    if not DUCKDB.exists():
        pytest.skip("Execute o pipeline primeiro: python pipelines/run_all.py")
    from api.main import app
    return TestClient(app)


def test_root(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Radar Saúde Brasil" in r.json()["nome"]


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] in ("ok", "degraded")
    assert data["municipios"] > 0


def test_municipios(client):
    r = client.get("/api/municipios?uf=GO")
    assert r.status_code == 200
    assert len(r.json()) > 0


def test_municipio_ibge(client):
    r = client.get("/api/municipios/5208707")
    assert r.status_code == 200
    assert r.json()["nome_municipio"] == "Goiânia"


def test_doencas(client):
    r = client.get("/api/doencas")
    assert r.status_code == 200
    assert any(d["nome_doenca"] == "Dengue" for d in r.json())


def test_risco(client):
    r = client.get("/api/risco/5208707/Dengue")
    assert r.status_code == 200
    data = r.json()
    assert "score_risco" in data
    assert data["nivel_risco"] in ("baixo", "moderado", "alto", "critico")


def test_series(client):
    r = client.get("/api/series/5208707/Dengue")
    assert r.status_code == 200
    assert len(r.json()["series"]) > 0


def test_alertas(client):
    r = client.get("/api/alertas")
    assert r.status_code == 200


def test_ranking(client):
    r = client.get("/api/ranking/risco?limit=5")
    assert r.status_code == 200
    assert len(r.json()) <= 5


def test_previsao(client):
    r = client.get("/api/previsao/5208707/Dengue")
    assert r.status_code == 200
    assert "previsao_4_semanas" in r.json()


def test_assistente(client):
    r = client.post("/api/assistente/perguntar", json={"pergunta": "Como está o risco de dengue em Goiânia?"})
    assert r.status_code == 200
    assert "resposta" in r.json()
    assert "aviso" in r.json()
