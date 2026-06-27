from fastapi import APIRouter, HTTPException

from api.schemas.models import PrevisaoResponse
from api.services.risco_service import get_municipio, get_previsao

router = APIRouter(prefix="/api/previsao", tags=["Previsão"])


@router.get("/{codigo_ibge}/{doenca}", response_model=PrevisaoResponse)
def previsao(codigo_ibge: str, doenca: str):
    if not get_municipio(codigo_ibge):
        raise HTTPException(status_code=404, detail="Município não encontrado")
    result = get_previsao(codigo_ibge, doenca)
    return PrevisaoResponse(**result)
