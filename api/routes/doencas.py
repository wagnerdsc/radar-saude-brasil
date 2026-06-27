from fastapi import APIRouter

from api.schemas.models import Doenca
from api.services.risco_service import list_doencas

router = APIRouter(prefix="/api/doencas", tags=["Doenças"])


@router.get("", response_model=list[Doenca])
def get_doencas():
    return list_doencas()
