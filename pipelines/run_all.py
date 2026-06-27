"""Executa pipeline completo: ingestão API -> transformação -> marts -> ML -> RAG."""
import logging
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def main():
    from pipelines.config import COBERTURA, API_MAX_MUNICIPIOS
    logger.info("=== Radar Saúde Brasil - Pipeline Completo ===")
    logger.info("Cobertura: %s | Max municípios API: %d", COBERTURA, API_MAX_MUNICIPIOS)

    from pipelines.ingest_ibge import ingest_populacao
    from pipelines.ingest_datasus import ingest_casos_saude
    from pipelines.ingest_inmet import ingest_clima
    from pipelines.ingest_influenza import ingest_influenza
    from pipelines.transform_saude import run_all as transform
    from pipelines.build_marts import build_warehouse

    # 1. IBGE (API real)
    pop_path = ingest_populacao()

    # 2. InfoDengue — dengue, chikungunya, zika (API real)
    ingest_casos_saude(pop_path)

    # 3. Open-Meteo — clima (API real)
    clima_path = ingest_clima(pop_path)

    # 4. Influenza/SRAG — modelo sazonal complementar
    ingest_influenza(pop_path, clima_path)

    # 5. Transform + Warehouse
    transform()
    build_warehouse()

    try:
        from models.train_model import train
        train()
        from models.predict import run_predictions
        run_predictions()
    except Exception as e:
        logger.warning("ML pipeline: %s", e)

    try:
        from rag.build_vector_store import build_store
        build_store()
    except Exception as e:
        logger.warning("RAG build: %s", e)

    logger.info("=== Pipeline concluído com sucesso ===")


if __name__ == "__main__":
    main()
