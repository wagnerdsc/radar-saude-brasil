"""Clientes HTTP para APIs públicas oficiais."""
import logging
import time
from datetime import datetime, timedelta

import pandas as pd
import requests

from pipelines.config import API_REQUEST_DELAY

logger = logging.getLogger(__name__)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "RadarSaudeBrasil/1.0 (dados-publicos; +https://github.com/radar-saude-brasil)"})


def get_json(url: str, timeout: int = 60, retries: int = 3) -> dict | list | None:
    for attempt in range(retries):
        try:
            resp = SESSION.get(url, timeout=timeout)
            if resp.status_code == 200:
                return resp.json()
            logger.warning("HTTP %s para %s", resp.status_code, url[:80])
        except requests.RequestException as e:
            logger.warning("Tentativa %d falhou: %s", attempt + 1, e)
        time.sleep(API_REQUEST_DELAY * (attempt + 1))
    return None


def fetch_municipios_ibge(uf: str | None = None) -> pd.DataFrame:
    """Lista municípios via API IBGE com coordenadas aproximadas."""
    if uf and uf != "BR":
        url = f"https://servicodados.ibge.gov.br/api/v1/localidades/estados/{uf}/municipios"
    else:
        url = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"

    data = get_json(url)
    if not data:
        raise RuntimeError("API IBGE municípios indisponível")

    records = []
    for m in data:
        micro = m.get("microrregiao") or {}
        meso = micro.get("mesorregiao") or {}
        uf_obj = meso.get("UF") or {}
        uf_sigla = uf_obj.get("sigla", "")
        regiao = (uf_obj.get("regiao") or {}).get("nome", "")
        records.append({
            "codigo_ibge": str(m["id"]).zfill(7),
            "nome_municipio": m["nome"],
            "uf": uf_sigla,
            "regiao": regiao,
            "latitude": None,
            "longitude": None,
        })
    return pd.DataFrame(records)


def fetch_populacao_ibge() -> pd.DataFrame:
    """População estimada 2022 por município — agregado SIDRA 4714."""
    url = (
        "https://servicodados.ibge.gov.br/api/v3/agregados/4714"
        "/periodos/2022/variaveis/93?localidades=N6[all]"
    )
    data = get_json(url, timeout=120)
    if not data:
        raise RuntimeError("API IBGE população indisponível")

    records = []
    for serie in data[0]["resultados"][0]["series"]:
        loc = serie["localidade"]
        pop = int(str(serie["serie"].get("2022", "0")).replace("-", "0") or 0)
        records.append({
            "codigo_ibge": str(loc["id"]).zfill(7),
            "nome_municipio": loc["nome"],
            "populacao_estimada": pop,
            "ano": 2022,
        })
    return pd.DataFrame(records)


def fetch_infodengue(ibge: str, disease: str, weeks: int = 52) -> list[dict]:
    """Casos semanais via API InfoDengue (Fiocruz/DATASUS)."""
    year_end = datetime.now().year
    year_start = year_end - 1
    url = (
        f"https://info.dengue.mat.br/api/alertcity"
        f"?geocode={ibge}&disease={disease}&format=json"
        f"&ew_start=1&ew_end=53&ey_start={year_start}&ey_end={year_end}"
    )
    data = get_json(url, timeout=30)
    return data if isinstance(data, list) else []


def parse_infodengue_records(ibge: str, nome: str, disease: str, rows: list[dict]) -> list[dict]:
    """Normaliza resposta InfoDengue para schema interno."""
    records = []
    disease_label = disease.replace("_", " ").title()
    if disease == "dengue":
        disease_label = "Dengue"
    elif disease == "chikungunya":
        disease_label = "Chikungunya"
    elif disease == "zika":
        disease_label = "Zika"

    for row in rows:
        ts = row.get("data_iniSE")
        if ts:
            data = datetime.utcfromtimestamp(ts / 1000).strftime("%Y-%m-%d")
        else:
            se = row.get("SE", 0)
            year = int(str(se)[:4]) if se else datetime.now().year
            week = int(str(se)[4:]) if se and len(str(se)) > 4 else 1
            data = (datetime(year, 1, 1) + timedelta(weeks=week - 1)).strftime("%Y-%m-%d")

        casos = int(row.get("casos", row.get("casos_est", 0)) or 0)
        taxa = float(row.get("p_inc100k", 0) or 0)

        records.append({
            "codigo_ibge": str(ibge).zfill(7),
            "nome_municipio": row.get("municipio_nome", nome),
            "data": data,
            "ano": int(data[:4]),
            "mes": int(data[5:7]),
            "semana_epidemiologica": int(row.get("SE", 0)) % 100 if row.get("SE") else 0,
            "doenca": disease_label,
            "quantidade_casos": casos,
            "taxa_por_100k": round(taxa, 2),
            "fonte": "INFODENGUE/API",
        })
    return records


def fetch_clima_openmeteo(lat: float, lon: float, weeks: int = 26) -> list[dict]:
    """Dados climáticos semanais via Open-Meteo (dados abertos, grade global)."""
    end = datetime.now().date()
    start = end - timedelta(weeks=weeks)
    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={lat}&longitude={lon}"
        f"&start_date={start}&end_date={end}"
        "&daily=temperature_2m_max,temperature_2m_min,temperature_2m_mean,"
        "precipitation_sum,relative_humidity_2m_mean"
        "&timezone=America%2FSao_Paulo"
    )
    data = get_json(url, timeout=60)
    if not data or "daily" not in data:
        return []

    daily = data["daily"]
    records = []
    for i, dt in enumerate(daily["time"]):
        records.append({
            "data": dt,
            "temperatura_media": daily["temperature_2m_mean"][i],
            "temperatura_minima": daily["temperature_2m_min"][i],
            "temperatura_maxima": daily["temperature_2m_max"][i],
            "umidade_media": daily["relative_humidity_2m_mean"][i],
            "precipitacao_mm": daily["precipitation_sum"][i],
        })

    # Agregar diário -> semanal
    df = pd.DataFrame(records)
    df["data"] = pd.to_datetime(df["data"])
    df["semana"] = df["data"].dt.to_period("W").apply(lambda r: r.start_time)
    weekly = df.groupby("semana").agg({
        "temperatura_media": "mean",
        "temperatura_minima": "min",
        "temperatura_maxima": "max",
        "umidade_media": "mean",
        "precipitacao_mm": "sum",
    }).reset_index()
    weekly["data"] = weekly["semana"].dt.strftime("%Y-%m-%d")
    weekly["fonte"] = "OPEN-METEO/API"
    return weekly.drop(columns=["semana"]).to_dict(orient="records")


CAPITAIS_IBGE = [
    "1100205", "2704302", "1600303", "1302603", "2927408", "2304400", "5300108",
    "3205309", "5208707", "2111300", "5103403", "5002704", "3106200", "1501402",
    "2507507", "4106902", "2611606", "2211001", "3304557", "2408102", "4314902",
    "1100023", "1400100", "4205407", "3550308", "2800308", "1721000",
]


def get_capitals_ibge() -> list[str]:
    """Retorna códigos IBGE das 27 capitais brasileiras."""
    return list(dict.fromkeys(CAPITAIS_IBGE))
