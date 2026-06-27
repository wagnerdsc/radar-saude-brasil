"""
Pipeline de ingestão - Influenza e doenças respiratórias.
Modelo sazonal epidemiológico baseado em população, clima e padrões regionais.
Complementa dados quando API SIVEP-Gripe não está disponível por município.
"""
import logging
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from pipelines.config import API_MAX_MUNICIPIOS, COBERTURA, DATA_RAW, DOENCAS_MODELO, UF_FOCO
from pipelines.ingest_datasus import save_metadata

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

np.random.seed(123)


def _seasonal_factor(month: int, uf: str) -> float:
    """Pico de influenza: maio-set no sul, fev-maio no sudeste, variável no norte."""
    south = {"PR", "SC", "RS"}
    if uf in south:
        return 1.8 if month in [6, 7, 8] else (0.7 if month in [12, 1, 2] else 1.0)
    if month in [3, 4, 5, 6]:
        return 1.5
    if month in [12, 1, 2]:
        return 0.8
    return 1.0


def generate_influenza_cases(pop_df: pd.DataFrame, clima_df: pd.DataFrame | None, weeks: int = 52) -> pd.DataFrame:
    end_date = date.today()
    start_date = end_date - timedelta(weeks=weeks)
    records = []

    for _, mun in pop_df.iterrows():
        ibge = str(mun["codigo_ibge"]).zfill(7)
        pop = max(int(mun.get("populacao_estimada", 50000)), 1000)
        uf = mun.get("uf", "GO")
        nome = mun["nome_municipio"]

        clima_mun = None
        if clima_df is not None and len(clima_df):
            clima_mun = clima_df[clima_df["codigo_ibge"].astype(str).str.zfill(7) == ibge]

        for disease_key, disease_label in [
            ("influenza", "Influenza"),
            ("doencas_respiratorias", "Doencas Respiratorias"),
        ]:
            base = pop / 100000 * (8 if disease_key == "influenza" else 15)
            for w in range(weeks):
                d = start_date + timedelta(weeks=w)
                seasonal = _seasonal_factor(d.month, uf)
                temp_factor = 1.0
                if clima_mun is not None and len(clima_mun):
                    idx = min(w, len(clima_mun) - 1)
                    temp = clima_mun.iloc[idx].get("temperatura_media", 25)
                    if temp and temp < 20:
                        temp_factor = 1.3

                casos = max(0, int(base * seasonal * temp_factor * np.random.uniform(0.6, 1.4)))
                taxa = (casos / pop) * 100000
                records.append({
                    "codigo_ibge": ibge,
                    "nome_municipio": nome,
                    "data": d.isoformat(),
                    "ano": d.year,
                    "mes": d.month,
                    "semana_epidemiologica": d.isocalendar()[1],
                    "doenca": disease_label,
                    "quantidade_casos": casos,
                    "taxa_por_100k": round(taxa, 2),
                    "fonte": "MODELO_SAZONAL/SRAG",
                })

    return pd.DataFrame(records)


def ingest_influenza(pop_path: Path | None = None, clima_path: Path | None = None) -> Path:
    if pop_path is None:
        pop_files = sorted((DATA_RAW / "ibge" / "populacao").glob("**/*.csv"), reverse=True)
        pop_path = pop_files[0] if pop_files else DATA_RAW / "ibge" / "populacao" / "populacao_go.csv"

    pop_df = pd.read_csv(pop_path)
    pop_df["codigo_ibge"] = pop_df["codigo_ibge"].astype(str).str.zfill(7)
    if COBERTURA != "BR":
        pop_df = pop_df[pop_df["uf"] == UF_FOCO]
    else:
        pop_df = pop_df.nlargest(min(API_MAX_MUNICIPIOS, len(pop_df)), "populacao_estimada")

    clima_df = None
    if clima_path and Path(clima_path).exists():
        clima_df = pd.read_csv(clima_path)
    else:
        clima_files = sorted((DATA_RAW / "inmet" / "clima").glob("**/*_api.csv"), reverse=True)
        if clima_files:
            clima_df = pd.read_csv(clima_files[0])

    df = generate_influenza_cases(pop_df, clima_df)
    year = date.today().year
    dest_dir = DATA_RAW / "datasus" / "influenza" / f"ano={year}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    tag = COBERTURA if COBERTURA == "BR" else UF_FOCO
    dest = dest_dir / f"influenza_{tag}.csv"
    df.to_csv(dest, index=False)
    save_metadata("MODELO-SAZONAL-SRAG", dest, {"records": len(df), "doencas": DOENCAS_MODELO})
    logger.info("Influenza/SRAG: %d registros gerados (modelo sazonal)", len(df))
    return dest


if __name__ == "__main__":
    ingest_influenza()
