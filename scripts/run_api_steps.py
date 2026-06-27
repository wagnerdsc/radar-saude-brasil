# -*- coding: utf-8 -*-
"""Executa pipeline com APIs reais."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

os.environ.setdefault("COBERTURA", "BR")
os.environ.setdefault("API_MAX_MUNICIPIOS", "27")

POP_PATH = ROOT / "data/raw/ibge/populacao/ano=2026/populacao_BR_api.csv"


def main():
    if not POP_PATH.exists():
        from pipelines.ingest_ibge import ingest_ibge_api
        ingest_ibge_api()

    from pipelines.ingest_datasus import ingest_casos_saude
    from pipelines.ingest_inmet import ingest_clima
    from pipelines.ingest_influenza import ingest_influenza
    from pipelines.transform_saude import run_all as transform
    from pipelines.build_marts import build_warehouse

    pop = str(POP_PATH)
    print("[1/5] InfoDengue...")
    ingest_casos_saude(pop)
    print("[2/5] Open-Meteo...")
    clima = ingest_clima(pop)
    print("[3/5] Influenza/SRAG...")
    ingest_influenza(pop, clima)
    print("[4/5] Transform + Warehouse...")
    transform()
    build_warehouse()
    print("[5/5] RAG vector store...")
    try:
        from rag.build_vector_store import build_store
        build_store()
    except Exception as e:
        print(f"RAG aviso: {e}")
    print("=== CONCLUIDO ===")


if __name__ == "__main__":
    main()
