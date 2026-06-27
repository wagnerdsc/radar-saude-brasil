"""Configuração compartilhada dos pipelines."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DATA_RAW = Path(os.getenv("DATA_RAW_DIR", ROOT / "data" / "raw"))
DATA_TRUSTED = Path(os.getenv("DATA_TRUSTED_DIR", ROOT / "data" / "trusted"))
DATA_ANALYTICS = Path(os.getenv("DATA_ANALYTICS_DIR", ROOT / "data" / "analytics"))
DUCKDB_PATH = Path(os.getenv("DUCKDB_PATH", DATA_ANALYTICS / "radar_saude.duckdb"))

# BR = Brasil inteiro | GO = apenas Goiás (legado MVP)
COBERTURA = os.getenv("COBERTURA", "BR").upper()
UF_FOCO = os.getenv("UF_FOCO", "GO")

# Limite de municípios para APIs com rate-limit (InfoDengue, Open-Meteo)
API_MAX_MUNICIPIOS = int(os.getenv("API_MAX_MUNICIPIOS", "27"))
API_REQUEST_DELAY = float(os.getenv("API_REQUEST_DELAY", "0.15"))

# Doenças monitoradas
DOENCAS_INFODENGUE = ["dengue", "chikungunya", "zika"]
DOENCAS_MODELO = ["influenza", "doencas_respiratorias"]
DOENCAS_TODAS = DOENCAS_INFODENGUE + DOENCAS_MODELO

DOENCAS_DIM = [
    ("Dengue", "Arbovirose", "Vetorial", "Doença viral transmitida pelo mosquito Aedes aegypti."),
    ("Chikungunya", "Arbovirose", "Vetorial", "Doença viral transmitida pelo mosquito Aedes, com dor articular intensa."),
    ("Zika", "Arbovirose", "Vetorial", "Doença viral transmitida pelo Aedes, associada a microcefalia congênita."),
    ("Influenza", "Respiratória", "Respiratória", "Infecção viral sazonal com pico no inverno em regiões temperadas."),
    ("Doencas Respiratorias", "Respiratória", "Respiratória", "Síndromes respiratórias agudas incluindo SRAG."),
]

for d in [DATA_RAW, DATA_TRUSTED, DATA_ANALYTICS]:
    d.mkdir(parents=True, exist_ok=True)
