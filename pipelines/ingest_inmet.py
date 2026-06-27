"""
Pipeline de ingestão - Clima via Open-Meteo (dados abertos globais).
Complementa INMET com grade meteorológica por coordenada geográfica.
Fonte: https://open-meteo.com — dados de reanálise ERA5/ERA5-Land.
"""
import logging
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

from pipelines.api_clients import fetch_clima_openmeteo
from pipelines.config import API_MAX_MUNICIPIOS, API_REQUEST_DELAY, COBERTURA, DATA_RAW, UF_FOCO
from pipelines.ingest_datasus import save_metadata

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Coordenadas aproximadas das capitais (fallback quando IBGE não tem lat/lon)
CAPITAIS_COORDS = {
    "1100205": (-9.974, -67.824),   # Rio Branco
    "1302603": (-3.119, -60.021),   # Manaus
    "1200401": (-9.974, -67.824),   # Rio Branco
    "1600303": (-0.035, -51.070),   # Macapá
    "1501402": (-1.456, -48.504),   # Belém
    "1400100": (2.820, -60.672),    # Boa Vista
    "2211001": (-5.089, -42.801),   # Teresina
    "2304400": (-3.717, -38.543),   # Fortaleza
    "2507507": (-7.120, -34.881),   # João Pessoa
    "2408102": (-5.795, -35.209),   # Natal
    "2611606": (-8.054, -34.881),   # Recife
    "2704302": (-9.666, -35.735),   # Maceió
    "2800308": (-10.947, -37.073),  # Aracaju
    "2927408": (-12.971, -38.501),  # Salvador
    "3106200": (-19.916, -43.934),  # Belo Horizonte
    "3205309": (-20.315, -40.312),  # Vitória
    "3304557": (-22.907, -43.173),  # Rio de Janeiro
    "3550308": (-23.550, -46.633),  # São Paulo
    "4106902": (-25.429, -49.267),  # Curitiba
    "4205407": (-27.595, -48.548),  # Florianópolis
    "4314902": (-30.034, -51.217),  # Porto Alegre
    "5002704": (-20.469, -54.620),  # Campo Grande
    "5103403": (-15.601, -56.097),  # Cuiabá
    "5208707": (-16.687, -49.265),  # Goiânia
    "5300108": (-15.780, -47.929),  # Brasília
}


def _get_coords(ibge: str, nome: str, uf: str) -> tuple[float, float]:
    if ibge in CAPITAIS_COORDS:
        return CAPITAIS_COORDS[ibge]
    # Estimativa por região (centroide aproximado da UF)
    uf_centroids = {
        "AC": (-9.0, -70.0), "AL": (-9.5, -36.0), "AP": (1.0, -52.0),
        "AM": (-4.0, -63.0), "BA": (-12.0, -42.0), "CE": (-5.0, -39.0),
        "DF": (-15.8, -47.9), "ES": (-19.5, -40.5), "GO": (-16.0, -49.5),
        "MA": (-5.0, -45.0), "MT": (-13.0, -55.0), "MS": (-20.5, -54.5),
        "MG": (-18.5, -44.0), "PA": (-3.0, -52.0), "PB": (-7.0, -36.0),
        "PR": (-24.5, -51.0), "PE": (-8.5, -37.0), "PI": (-7.0, -42.0),
        "RJ": (-22.5, -43.0), "RN": (-5.5, -36.5), "RS": (-30.0, -53.0),
        "RO": (-11.0, -63.0), "RR": (2.0, -61.0), "SC": (-27.5, -50.0),
        "SP": (-22.0, -48.0), "SE": (-10.5, -37.5), "TO": (-10.0, -48.0),
    }
    return uf_centroids.get(uf, (-15.0, -47.0))


def ingest_clima_api(pop_path: Path | None = None) -> Path:
    """Coleta clima via Open-Meteo para municípios selecionados."""
    if pop_path is None:
        pop_files = sorted((DATA_RAW / "ibge" / "populacao").glob("**/*_api.csv"), reverse=True)
        pop_path = pop_files[0] if pop_files else DATA_RAW / "ibge" / "populacao" / "populacao_go.csv"

    pop_df = pd.read_csv(pop_path)
    pop_df["codigo_ibge"] = pop_df["codigo_ibge"].astype(str).str.zfill(7)
    if COBERTURA != "BR":
        pop_df = pop_df[pop_df["uf"] == UF_FOCO]
    muns = pop_df.nlargest(min(API_MAX_MUNICIPIOS, len(pop_df)), "populacao_estimada")

    from concurrent.futures import ThreadPoolExecutor, as_completed

    def _fetch_clima_mun(mun_row):
        ibge = mun_row["codigo_ibge"]
        lat = mun_row.get("latitude") or _get_coords(ibge, mun_row["nome_municipio"], mun_row["uf"])[0]
        lon = mun_row.get("longitude") or _get_coords(ibge, mun_row["nome_municipio"], mun_row["uf"])[1]
        if pd.isna(lat) or pd.isna(lon):
            lat, lon = _get_coords(ibge, mun_row["nome_municipio"], mun_row["uf"])
        rows = fetch_clima_openmeteo(float(lat), float(lon))
        return [{"codigo_ibge": ibge, **row} for row in rows]

    all_records = []
    mun_list = list(muns.to_dict(orient="records"))
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(_fetch_clima_mun, m): m for m in mun_list}
        for i, fut in enumerate(as_completed(futures), 1):
            try:
                all_records.extend(fut.result())
            except Exception as e:
                logger.warning("Open-Meteo erro: %s", e)
            if i % 10 == 0:
                logger.info("Open-Meteo progresso: %d/%d", i, len(mun_list))

    if not all_records:
        return ingest_local_clima()

    df = pd.DataFrame(all_records)
    year = datetime.now().year
    dest_dir = DATA_RAW / "inmet" / "clima" / f"ano={year}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    tag = COBERTURA if COBERTURA == "BR" else UF_FOCO
    dest = dest_dir / f"clima_{tag}_api.csv"
    df.to_csv(dest, index=False)
    save_metadata("OPEN-METEO-API", dest, {"records": len(df), "municipios": len(muns)})
    logger.info("Open-Meteo API: %d registros climáticos", len(df))
    return dest


def ingest_local_clima() -> Path:
    src = DATA_RAW / "inmet" / "clima" / "clima_go.csv"
    if not src.exists():
        raise FileNotFoundError(f"Execute scripts/generate_seed_data.py: {src}")
    year = datetime.now().year
    dest_dir = DATA_RAW / "inmet" / "clima" / f"ano={year}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"clima_{UF_FOCO}.csv"
    pd.read_csv(src).to_csv(dest, index=False)
    save_metadata("INMET-LOCAL", dest)
    return dest


def ingest_clima(pop_path: Path | None = None) -> Path:
    try:
        return ingest_clima_api(pop_path)
    except Exception as e:
        logger.warning("Clima API falhou (%s), fallback local.", e)
        return ingest_local_clima()


if __name__ == "__main__":
    ingest_clima()
