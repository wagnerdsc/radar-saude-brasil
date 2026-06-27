"""Camada Trusted: limpeza, padronização e validação — multi-doença."""
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd

from pipelines.config import DATA_RAW, DATA_TRUSTED

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _latest_raw(pattern: str) -> Path | None:
    files = sorted(DATA_RAW.glob(pattern), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None


def padronizar_ibge(codigo) -> str:
    return str(codigo).zfill(7)


def padronizar_data(val) -> str:
    return pd.to_datetime(val).strftime("%Y-%m-%d")


def _normalize_casos(df: pd.DataFrame) -> pd.DataFrame:
    df["codigo_ibge"] = df["codigo_ibge"].astype(str).apply(padronizar_ibge)
    df["data"] = df["data"].apply(padronizar_data)
    if "nome_municipio" in df.columns:
        df["nome_municipio"] = df["nome_municipio"].astype(str).str.strip().str.title()
    df["quantidade_casos"] = pd.to_numeric(df["quantidade_casos"], errors="coerce").fillna(0).astype(int)
    df["taxa_por_100k"] = pd.to_numeric(
        df.get("taxa_por_100k", df.get("taxa_por_100k_habitantes", 0)), errors="coerce"
    ).fillna(0)
    if "doenca" not in df.columns:
        df["doenca"] = "Dengue"
    df["doenca"] = df["doenca"].astype(str).str.strip()
    df = df.drop_duplicates(subset=["codigo_ibge", "data", "doenca"])
    df["processed_at"] = datetime.utcnow().isoformat()
    return df


def transform_casos_saude() -> Path:
    """Unifica todas as fontes de casos (InfoDengue + influenza)."""
    frames = []

    api_file = _latest_raw("datasus/casos/**/*_api.csv")
    influenza_file = _latest_raw("datasus/influenza/**/*.csv")
    local_dengue = None if api_file else (_latest_raw("datasus/dengue/**/*.csv") or DATA_RAW / "datasus" / "dengue" / "casos_dengue_go.csv")

    for src in [api_file, influenza_file, local_dengue]:
        if src and Path(src).exists():
            df = pd.read_csv(src)
            frames.append(_normalize_casos(df))
            logger.info("  + %s: %d registros", Path(src).name, len(df))

    if not frames:
        raise FileNotFoundError("Nenhuma fonte de casos encontrada. Execute o pipeline de ingestão.")

    combined = pd.concat(frames, ignore_index=True)
    combined = combined.drop_duplicates(subset=["codigo_ibge", "data", "doenca"], keep="first")

    dest = DATA_TRUSTED / "casos_saude_trusted.csv"
    combined.to_csv(dest, index=False)
    logger.info("Trusted casos saúde: %d registros, %d doenças", len(combined), combined["doenca"].nunique())
    return dest


def transform_populacao() -> Path:
    src = _latest_raw("ibge/populacao/**/*_api.csv") or _latest_raw("ibge/populacao/**/*.csv")
    if not src:
        src = DATA_RAW / "ibge" / "populacao" / "populacao_go.csv"
    df = pd.read_csv(src)

    df["codigo_ibge"] = df["codigo_ibge"].astype(str).apply(padronizar_ibge)
    if "nome_municipio" in df.columns:
        df["nome_municipio"] = df["nome_municipio"].astype(str).str.strip().str.title()
    df["populacao_estimada"] = pd.to_numeric(df["populacao_estimada"], errors="coerce").fillna(0).astype(int)
    df = df.drop_duplicates(subset=["codigo_ibge"])
    df["processed_at"] = datetime.utcnow().isoformat()

    dest = DATA_TRUSTED / "populacao_trusted.csv"
    df.to_csv(dest, index=False)
    logger.info("Trusted população: %d registros", len(df))
    return dest


def transform_clima() -> Path:
    src = _latest_raw("inmet/clima/**/*_api.csv") or _latest_raw("inmet/clima/**/*.csv")
    if not src:
        src = DATA_RAW / "inmet" / "clima" / "clima_go.csv"
    df = pd.read_csv(src)

    df["codigo_ibge"] = df["codigo_ibge"].astype(str).apply(padronizar_ibge)
    df["data"] = df["data"].apply(padronizar_data)
    for col in ["temperatura_media", "temperatura_minima", "temperatura_maxima", "umidade_media", "precipitacao_mm"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.drop_duplicates(subset=["codigo_ibge", "data"])
    df["processed_at"] = datetime.utcnow().isoformat()

    dest = DATA_TRUSTED / "clima_trusted.csv"
    df.to_csv(dest, index=False)
    logger.info("Trusted clima: %d registros", len(df))
    return dest


def run_all():
    transform_casos_saude()
    transform_populacao()
    transform_clima()
    logger.info("Transformação Trusted concluída.")


# Compatibilidade
def transform_casos_dengue() -> Path:
    return transform_casos_saude()


if __name__ == "__main__":
    run_all()
