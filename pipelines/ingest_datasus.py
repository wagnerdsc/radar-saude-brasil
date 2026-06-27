"""
Pipeline de ingestão - DATASUS/InfoDengue (dengue, chikungunya, zika).
API real: https://info.dengue.mat.br
"""
import hashlib
import json
import logging
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

from pipelines.api_clients import (
    fetch_infodengue,
    get_capitals_ibge,
    parse_infodengue_records,
)
from pipelines.config import (
    API_MAX_MUNICIPIOS,
    API_REQUEST_DELAY,
    COBERTURA,
    DATA_RAW,
    DOENCAS_INFODENGUE,
    UF_FOCO,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

METADATA_DIR = DATA_RAW / "_metadata"
METADATA_DIR.mkdir(parents=True, exist_ok=True)

INFODENGUE_URL = "https://info.dengue.mat.br/api/alertcity"


def file_hash(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def save_metadata(source: str, filepath: Path, extra: dict | None = None):
    meta = {
        "source": source,
        "filepath": str(filepath),
        "collected_at": datetime.utcnow().isoformat(),
        "hash": file_hash(filepath) if filepath.exists() else None,
        "license": "Dados Abertos - Ministério da Saúde / InfoDengue Fiocruz",
        **(extra or {}),
    }
    meta_file = METADATA_DIR / f"{filepath.stem}_{datetime.utcnow().strftime('%Y%m%d')}.json"
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)


def _select_municipios(pop_df: pd.DataFrame) -> pd.DataFrame:
    """Seleciona municípios para ingestão API respeitando limites."""
    if COBERTURA == "BR":
        capitals = set(get_capitals_ibge())
        df = pop_df.copy()
        df["is_capital"] = df["codigo_ibge"].isin(capitals)
        df = df.sort_values(["is_capital", "populacao_estimada"], ascending=[False, False])
        selected = df.head(API_MAX_MUNICIPIOS)
        logger.info("BR: %d capitais + maiores municípios (limite %d)", selected["is_capital"].sum(), API_MAX_MUNICIPIOS)
        return selected
    return pop_df[pop_df["uf"] == UF_FOCO].head(API_MAX_MUNICIPIOS)


def ingest_infodengue_api(pop_path: Path | None = None) -> Path:
    """Coleta casos via API InfoDengue para múltiplas doenças."""
    if pop_path is None:
        pop_files = sorted((DATA_RAW / "ibge" / "populacao").glob("**/*_api.csv"), reverse=True)
        pop_path = pop_files[0] if pop_files else DATA_RAW / "ibge" / "populacao" / "populacao_go.csv"

    pop_df = pd.read_csv(pop_path)
    pop_df["codigo_ibge"] = pop_df["codigo_ibge"].astype(str).str.zfill(7)
    muns = _select_municipios(pop_df)

    from concurrent.futures import ThreadPoolExecutor, as_completed

    tasks = [
        (mun["codigo_ibge"], mun["nome_municipio"], disease)
        for _, mun in muns.iterrows()
        for disease in DOENCAS_INFODENGUE
    ]
    all_records = []

    def _fetch_one(args):
        ibge, nome, disease = args
        rows = fetch_infodengue(ibge, disease)
        return parse_infodengue_records(ibge, nome, disease, rows) if rows else []

    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(_fetch_one, t): t for t in tasks}
        for i, fut in enumerate(as_completed(futures), 1):
            try:
                all_records.extend(fut.result())
            except Exception as e:
                logger.warning("InfoDengue erro: %s", e)
            if i % 30 == 0:
                logger.info("InfoDengue progresso: %d/%d", i, len(tasks))

    if not all_records:
        logger.warning("API InfoDengue sem dados, usando fallback local.")
        return ingest_local_casos()

    df = pd.DataFrame(all_records)
    year = datetime.now().year
    dest_dir = DATA_RAW / "datasus" / "casos" / f"ano={year}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    tag = COBERTURA if COBERTURA == "BR" else UF_FOCO
    dest = dest_dir / f"casos_{tag}_api.csv"
    df.to_csv(dest, index=False)
    save_metadata("INFODENGUE-API", dest, {
        "cobertura": COBERTURA,
        "doencas": DOENCAS_INFODENGUE,
        "municipios": len(muns),
        "records": len(df),
    })
    logger.info("InfoDengue API: %d registros (%d municípios, %d doenças)", len(df), len(muns), len(DOENCAS_INFODENGUE))
    return dest


def ingest_local_casos() -> Path:
    """Fallback: dados locais seed."""
    candidates = [
        DATA_RAW / "datasus" / "dengue" / "casos_dengue_go.csv",
        DATA_RAW / "datasus" / "casos" / "casos_all.csv",
    ]
    src = next((c for c in candidates if c.exists()), None)
    if not src:
        raise FileNotFoundError("Execute scripts/generate_seed_data.py para gerar dados locais.")

    year = datetime.now().year
    dest_dir = DATA_RAW / "datasus" / "casos" / f"ano={year}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"casos_{UF_FOCO}_local.csv"
    pd.read_csv(src).to_csv(dest, index=False)
    save_metadata("DATASUS-LOCAL", dest)
    return dest


def ingest_casos_saude(pop_path: Path | None = None) -> Path:
    try:
        return ingest_infodengue_api(pop_path)
    except Exception as e:
        logger.warning("Ingestão API falhou (%s), fallback local.", e)
        return ingest_local_casos()


# Compatibilidade MVP
def ingest_local_dengue() -> Path:
    return ingest_local_casos()


if __name__ == "__main__":
    ingest_casos_saude()
