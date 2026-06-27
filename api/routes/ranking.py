from fastapi import APIRouter, Query

from api.schemas.models import RankingItem
from api.services.risco_service import get_ranking

router = APIRouter(prefix="/api/ranking", tags=["Ranking"])


@router.get("/risco", response_model=list[RankingItem])
def ranking_risco(
    doenca: str = Query("Dengue"),
    limit: int = Query(20, ge=1, le=100),
):
    rows = get_ranking(doenca=doenca, limit=limit)
    return [
        RankingItem(
            posicao=i + 1,
            codigo_ibge=r["codigo_ibge"],
            nome_municipio=r["nome_municipio"],
            doenca=r["doenca"],
            score_risco=r["score_risco"],
            nivel_risco=r["nivel_risco"],
            tendencia=r["tendencia"],
        )
        for i, r in enumerate(rows)
    ]
