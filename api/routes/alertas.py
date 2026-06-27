from fastapi import APIRouter, Query

from api.schemas.models import Alerta
from api.services.risco_service import get_alertas

router = APIRouter(prefix="/api/alertas", tags=["Alertas"])


@router.get("", response_model=list[Alerta])
def listar_alertas(
    ativo: bool = Query(True),
    uf: str | None = Query(None),
):
    return get_alertas(ativo=ativo, uf=uf)
