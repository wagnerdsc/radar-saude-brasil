from fastapi import APIRouter, HTTPException, Query

from api.schemas.models import MunicipioBase, MunicipioDetail
from api.services.risco_service import get_municipio, list_municipios

router = APIRouter(prefix="/api/municipios", tags=["Municípios"])


@router.get("", response_model=list[MunicipioBase])
def get_municipios(
    uf: str | None = Query(None, description="Unidade federativa (vazio = Brasil inteiro)"),
    search: str | None = Query(None, description="Busca por nome"),
):
    return list_municipios(uf=uf, search=search)


@router.get("/{codigo_ibge}", response_model=MunicipioDetail)
def get_municipio_by_ibge(codigo_ibge: str):
    mun = get_municipio(codigo_ibge)
    if not mun:
        raise HTTPException(status_code=404, detail="Município não encontrado")
    return mun
