from fastapi import APIRouter, HTTPException

from api.schemas.models import SerieResponse, SerieTemporal
from api.services.risco_service import get_municipio, get_serie_temporal

router = APIRouter(prefix="/api/series", tags=["Séries Temporais"])


@router.get("/{codigo_ibge}/{doenca}", response_model=SerieResponse)
def serie_temporal(codigo_ibge: str, doenca: str):
    mun = get_municipio(codigo_ibge)
    if not mun:
        raise HTTPException(status_code=404, detail="Município não encontrado")

    rows = get_serie_temporal(codigo_ibge, doenca)
    if not rows:
        raise HTTPException(status_code=404, detail="Série temporal não disponível")

    return SerieResponse(
        municipio=mun["nome_municipio"],
        codigo_ibge=codigo_ibge.zfill(7),
        doenca=doenca,
        series=[
            SerieTemporal(
                data=r["data"],
                quantidade_casos=int(r["quantidade_casos"]),
                taxa_por_100k=r.get("taxa_por_100k"),
            )
            for r in rows
        ],
    )
