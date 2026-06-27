"""
Gera dados sintéticos realistas para o MVP (Goiás + Dengue).
Baseado em padrões epidemiológicos sazonais e demografia real dos municípios.
"""
import json
import os
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

# Principais municípios de Goiás (dados demográficos aproximados)
MUNICIPIOS_GO = [
    {"codigo_ibge": "5208707", "nome": "Goiânia", "pop": 1437366, "lat": -16.6869, "lon": -49.2648},
    {"codigo_ibge": "5201405", "nome": "Aparecida de Goiânia", "pop": 601844, "lat": -16.8198, "lon": -49.2469},
    {"codigo_ibge": "5201108", "nome": "Anápolis", "pop": 398869, "lat": -16.3281, "lon": -48.9534},
    {"codigo_ibge": "5218805", "nome": "Rio Verde", "pop": 241518, "lat": -17.7975, "lon": -50.9261},
    {"codigo_ibge": "5200050", "nome": "Abadia de Goiás", "pop": 8942, "lat": -16.7570, "lon": -49.4419},
    {"codigo_ibge": "5200100", "nome": "Abadiânia", "pop": 19614, "lat": -16.1970, "lon": -48.7057},
    {"codigo_ibge": "5200209", "nome": "Acreúna", "pop": 21791, "lat": -17.3960, "lon": -50.3747},
    {"codigo_ibge": "5200308", "nome": "Adelândia", "pop": 2463, "lat": -16.4127, "lon": -50.1657},
    {"codigo_ibge": "5200506", "nome": "Águas Lindas de Goiás", "pop": 220397, "lat": -15.7617, "lon": -48.2816},
    {"codigo_ibge": "5200803", "nome": "Alexânia", "pop": 28046, "lat": -16.0834, "lon": -48.5076},
    {"codigo_ibge": "5200902", "nome": "Aloândia", "pop": 3841, "lat": -17.7292, "lon": -49.4769},
    {"codigo_ibge": "5201207", "nome": "Anhanguera", "pop": 10598, "lat": -18.3337, "lon": -48.2203},
    {"codigo_ibge": "5201306", "nome": "Anicuns", "pop": 20335, "lat": -16.4611, "lon": -49.9517},
    {"codigo_ibge": "5201454", "nome": "Aparecida do Rio Doce", "pop": 2892, "lat": -18.2812, "lon": -51.1507},
    {"codigo_ibge": "5201504", "nome": "Aporé", "pop": 3884, "lat": -18.9606, "lon": -51.9231},
    {"codigo_ibge": "5201603", "nome": "Araçu", "pop": 3888, "lat": -16.3275, "lon": -49.6800},
    {"codigo_ibge": "5201702", "nome": "Aragarças", "pop": 20607, "lat": -15.8973, "lon": -52.2509},
    {"codigo_ibge": "5201801", "nome": "Aragoiânia", "pop": 10528, "lat": -16.9072, "lon": -49.4475},
    {"codigo_ibge": "5202155", "nome": "Araguapaz", "pop": 7453, "lat": -15.7575, "lon": -50.6311},
    {"codigo_ibge": "5202502", "nome": "Arenópolis", "pop": 6918, "lat": -16.1945, "lon": -51.0011},
    {"codigo_ibge": "5202601", "nome": "Aruanã", "pop": 9182, "lat": -14.9167, "lon": -51.0833},
    {"codigo_ibge": "5202809", "nome": "Aurilândia", "pop": 3231, "lat": -16.6831, "lon": -50.4647},
    {"codigo_ibge": "5203104", "nome": "Barro Alto", "pop": 11672, "lat": -14.7667, "lon": -49.1833},
    {"codigo_ibge": "5203203", "nome": "Bela Vista de Goiás", "pop": 28412, "lat": -16.9722, "lon": -48.9519},
    {"codigo_ibge": "5203302", "nome": "Bom Jardim de Goiás", "pop": 8032, "lat": -16.2089, "lon": -52.1728},
    {"codigo_ibge": "5203401", "nome": "Bom Jesus de Goiás", "pop": 22628, "lat": -18.2172, "lon": -49.8225},
    {"codigo_ibge": "5203500", "nome": "Brazabrantes", "pop": 3601, "lat": -16.4267, "lon": -49.3856},
    {"codigo_ibge": "5203807", "nome": "Britânia", "pop": 5632, "lat": -15.2422, "lon": -51.1603},
    {"codigo_ibge": "5203906", "nome": "Buriti Alegre", "pop": 8954, "lat": -18.1400, "lon": -49.0431},
    {"codigo_ibge": "5204003", "nome": "Buriti de Goiás", "pop": 2801, "lat": -16.1831, "lon": -50.1589},
    {"codigo_ibge": "5204102", "nome": "Buritinópolis", "pop": 3162, "lat": -14.4700, "lon": -46.4200},
    {"codigo_ibge": "5204201", "nome": "Cabeceiras", "pop": 10582, "lat": -15.9936, "lon": -46.9264},
    {"codigo_ibge": "5204250", "nome": "Cachoeira Alta", "pop": 8132, "lat": -18.0619, "lon": -50.9419},
    {"codigo_ibge": "5204300", "nome": "Cachoeira de Goiás", "pop": 1285, "lat": -16.6656, "lon": -50.3139},
    {"codigo_ibge": "5204409", "nome": "Cachoeira Dourada", "pop": 8201, "lat": -18.5144, "lon": -49.5014},
    {"codigo_ibge": "5204508", "nome": "Caçu", "pop": 14231, "lat": -18.5567, "lon": -51.1378},
    {"codigo_ibge": "5204607", "nome": "Caiapônia", "pop": 16882, "lat": -16.9567, "lon": -51.8233},
    {"codigo_ibge": "5204656", "nome": "Caldas Novas", "pop": 93184, "lat": -17.7444, "lon": -48.6247},
    {"codigo_ibge": "5204706", "nome": "Caldazinha", "pop": 3452, "lat": -16.7128, "lon": -49.0019},
    {"codigo_ibge": "5204805", "nome": "Campestre de Goiás", "pop": 3581, "lat": -16.7628, "lon": -49.6819},
    {"codigo_ibge": "5204854", "nome": "Campinaçu", "pop": 3982, "lat": -13.7733, "lon": -48.5889},
    {"codigo_ibge": "5204904", "nome": "Campinorte", "pop": 11201, "lat": -14.3119, "lon": -49.1519},
    {"codigo_ibge": "5204953", "nome": "Campo Alegre de Goiás", "pop": 5812, "lat": -17.6361, "lon": -47.7769},
    {"codigo_ibge": "5205000", "nome": "Campo Limpo de Goiás", "pop": 6123, "lat": -16.2981, "lon": -49.3819},
]

np.random.seed(42)


def semana_epidemiologica(d: date) -> int:
    return d.isocalendar()[1]


def generate_casos_dengue(municipios: list, weeks: int = 52) -> pd.DataFrame:
    """Gera casos de dengue com sazonalidade (pico no verão/outono)."""
    end_date = date.today()
    start_date = end_date - timedelta(weeks=weeks)
    records = []

    for mun in municipios:
        base_rate = mun["pop"] / 100000 * np.random.uniform(5, 25)
        for w in range(weeks):
            d = start_date + timedelta(weeks=w)
            month = d.month
            # Sazonalidade: pico jan-abr (verão/outono no centro-oeste)
            seasonal = 1.0
            if month in [1, 2, 3, 4]:
                seasonal = np.random.uniform(1.5, 2.5)
            elif month in [5, 6, 7, 8]:
                seasonal = np.random.uniform(0.6, 1.0)
            else:
                seasonal = np.random.uniform(0.8, 1.3)

            trend = 1 + (w / weeks) * np.random.uniform(-0.1, 0.3)
            casos = max(0, int(base_rate * seasonal * trend * np.random.uniform(0.7, 1.3)))
            taxa = (casos / mun["pop"]) * 100000

            records.append({
                "codigo_ibge": mun["codigo_ibge"],
                "nome_municipio": mun["nome"],
                "data": d.isoformat(),
                "ano": d.year,
                "mes": d.month,
                "semana_epidemiologica": semana_epidemiologica(d),
                "doenca": "Dengue",
                "quantidade_casos": casos,
                "taxa_por_100k": round(taxa, 2),
                "fonte": "DATASUS/SIMULADO",
            })

    return pd.DataFrame(records)


def generate_clima(municipios: list, weeks: int = 52) -> pd.DataFrame:
    end_date = date.today()
    start_date = end_date - timedelta(weeks=weeks)
    records = []

    for mun in municipios:
        for w in range(weeks):
            d = start_date + timedelta(weeks=w)
            month = d.month
            temp_base = 26 + np.random.uniform(-2, 2)
            if month in [12, 1, 2, 3]:
                temp_base += 2
            elif month in [6, 7, 8]:
                temp_base -= 3

            chuva = 0
            if month in [11, 12, 1, 2, 3, 4]:
                chuva = np.random.uniform(30, 120)
            else:
                chuva = np.random.uniform(0, 30)

            records.append({
                "codigo_ibge": mun["codigo_ibge"],
                "data": d.isoformat(),
                "temperatura_media": round(temp_base, 1),
                "temperatura_minima": round(temp_base - np.random.uniform(3, 6), 1),
                "temperatura_maxima": round(temp_base + np.random.uniform(3, 8), 1),
                "umidade_media": round(np.random.uniform(45, 85), 1),
                "precipitacao_mm": round(chuva, 1),
                "fonte": "INMET/SIMULADO",
            })

    return pd.DataFrame(records)


def generate_populacao(municipios: list) -> pd.DataFrame:
    records = []
    for mun in municipios:
        records.append({
            "codigo_ibge": mun["codigo_ibge"],
            "nome_municipio": mun["nome"],
            "uf": "GO",
            "regiao": "Centro-Oeste",
            "regiao_saude": f"RS {mun['nome'][:3].upper()}",
            "populacao_estimada": mun["pop"],
            "densidade_demografica": round(mun["pop"] / np.random.uniform(50, 500), 2),
            "latitude": mun["lat"],
            "longitude": mun["lon"],
            "ano": 2024,
            "fonte": "IBGE/SIMULADO",
        })
    return pd.DataFrame(records)


def generate_indicadores_sociais(municipios: list) -> pd.DataFrame:
    records = []
    for mun in municipios:
        records.append({
            "codigo_ibge": mun["codigo_ibge"],
            "ano": 2024,
            "idhm": round(np.random.uniform(0.55, 0.82), 3),
            "renda_media": round(np.random.uniform(800, 2500), 2),
            "cobertura_saneamento": round(np.random.uniform(0.4, 0.95), 2),
            "cobertura_vacinal": round(np.random.uniform(0.65, 0.98), 2),
            "fonte": "IBGE/SIMULADO",
        })
    return pd.DataFrame(records)


def main():
    print("Gerando dados seed para Radar Saúde Brasil (Goiás)...")

    casos = generate_casos_dengue(MUNICIPIOS_GO)
    clima = generate_clima(MUNICIPIOS_GO)
    pop = generate_populacao(MUNICIPIOS_GO)
    social = generate_indicadores_sociais(MUNICIPIOS_GO)

    raw_dir = DATA_DIR / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    casos.to_csv(raw_dir / "datasus" / "dengue" / "casos_dengue_go.csv", index=False)
    clima.to_csv(raw_dir / "inmet" / "clima" / "clima_go.csv", index=False)
    pop.to_csv(raw_dir / "ibge" / "populacao" / "populacao_go.csv", index=False)
    social.to_csv(raw_dir / "ibge" / "populacao" / "indicadores_sociais_go.csv", index=False)

    with open(raw_dir / "municipios_go.json", "w", encoding="utf-8") as f:
        json.dump(MUNICIPIOS_GO, f, ensure_ascii=False, indent=2)

    print(f"  Casos dengue: {len(casos)} registros")
    print(f"  Clima: {len(clima)} registros")
    print(f"  Municípios: {len(pop)} registros")
    print("Dados seed gerados com sucesso!")


if __name__ == "__main__":
    main()
