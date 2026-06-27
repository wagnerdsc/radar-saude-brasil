"""Radar Saúde Brasil - API REST."""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.database import query
from api.routes import alertas, assistente, doencas, municipios, previsao, ranking, risco, series
from api.schemas.models import HealthResponse

VERSION = "1.0.0-mvp"
UF_FOCO = os.getenv("UF_FOCO", "GO")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

DISCLAIMER = (
    "O Radar Saúde Brasil utiliza dados públicos agregados para fins informativos e preventivos. "
    "As informações não substituem avaliação médica, diagnóstico ou orientação de profissionais de saúde."
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="Radar Saúde Brasil",
    description="Inteligência pública para prevenção em saúde — API de dados epidemiológicos, risco e alertas.",
    version=VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(municipios.router)
app.include_router(doencas.router)
app.include_router(risco.router)
app.include_router(series.router)
app.include_router(alertas.router)
app.include_router(ranking.router)
app.include_router(previsao.router)
app.include_router(assistente.router)


@app.get("/", tags=["Root"])
def root():
    return {
        "nome": "Radar Saúde Brasil",
        "subtitulo": "Inteligência pública para prevenção em saúde",
        "versao": VERSION,
        "uf_foco": UF_FOCO,
        "docs": "/docs",
        "aviso": DISCLAIMER,
    }


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
def health():
    try:
        n_mun = query("SELECT COUNT(*) as n FROM dim_municipio")[0]["n"]
        n_alertas = query("SELECT COUNT(*) as n FROM mart_alertas_epidemiologicos WHERE ativo = true")[0]["n"]
        status = "ok"
    except Exception:
        n_mun, n_alertas, status = 0, 0, "degraded"

    return HealthResponse(
        status=status,
        versao=VERSION,
        uf_foco=UF_FOCO,
        municipios=n_mun,
        alertas_ativos=n_alertas,
    )
