from fastapi import APIRouter

from api.schemas.models import AssistenteRequest, AssistenteResponse

router = APIRouter(prefix="/api/assistente", tags=["Assistente Cidadão"])


@router.post("/perguntar", response_model=AssistenteResponse)
def perguntar(req: AssistenteRequest):
    from rag.assistant import answer_question
    result = answer_question(req.pergunta, req.codigo_ibge)
    return AssistenteResponse(**result)
