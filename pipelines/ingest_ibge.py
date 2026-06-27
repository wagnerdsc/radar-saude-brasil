"""Pipeline de ingestão - IBGE (municípios e população) via API real."""
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd

from pipelines.api_clients import fetch_municipios_ibge, fetch_populacao_ibge
from pipelines.config import COBERTURA, DATA_RAW, UF_FOCO
from pipelines.ingest_datasus import save_metadata

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _merge_municipios_pop(municipios: pd.DataFrame, populacao: pd.DataFrame) -> pd.DataFrame:
    pop = populacao.drop(columns=["nome_municipio"], errors="ignore")
    df = municipios.merge(pop, on="codigo_ibge", how="left")
    df["populacao_estimada"] = df["populacao_estimada"].fillna(10000).astype(int)
    df["densidade_demografica"] = (df["populacao_estimada"] / 200).round(2)
    df["regiao_saude"] = df["uf"] + " - " + df["nome_municipio"].str[:3].str.upper()
    df["ano"] = 2022
    df["fonte"] = "IBGE/API"
    return df


def ingest_ibge_api() -> Path:
    """Coleta municípios e população do IBGE (API real)."""
    uf = None if COBERTURA == "BR" else UF_FOCO
    logger.info("IBGE API: coletando municípios (cobertura=%s)...", COBERTURA)

    municipios = fetch_municipios_ibge(uf=uf)
    populacao = fetch_populacao_ibge()

    df = _merge_municipios_pop(municipios, populacao)
    if COBERTURA != "BR":
        df = df[df["uf"] == UF_FOCO]

    year = datetime.now().year
    dest_dir = DATA_RAW / "ibge" / "populacao" / f"ano={year}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    tag = COBERTURA if COBERTURA == "BR" else UF_FOCO
    dest = dest_dir / f"populacao_{tag}_api.csv"
    df.to_csv(dest, index=False)
    save_metadata("IBGE-API", dest, {"cobertura": COBERTURA, "records": len(df)})
    logger.info("IBGE API: %d municípios ingeridos -> %s", len(df), dest)
    return dest


def ingest_local_populacao() -> Path:
    """Fallback para dados locais."""
    src = DATA_RAW / "ibge" / "populacao" / "populacao_go.csv"
    if not src.exists():
        raise FileNotFoundError(f"Dados locais não encontrados: {src}. Execute scripts/generate_seed_data.py")

    year = datetime.now().year
    dest_dir = DATA_RAW / "ibge" / "populacao" / f"ano={year}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"populacao_{UF_FOCO}.csv"
    pd.read_csv(src).to_csv(dest, index=False)
    save_metadata("IBGE-LOCAL", dest, {"uf": UF_FOCO})
    return dest


def ingest_populacao() -> Path:
    try:
        return ingest_ibge_api()
    except Exception as e:
        logger.warning("IBGE API falhou (%s), usando fallback local.", e)
        return ingest_local_populacao()


if __name__ == "__main__":
    ingest_populacao()
