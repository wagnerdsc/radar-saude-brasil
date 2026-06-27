from fastapi import APIRouter, HTTPException

from api.schemas.models import RiscoResponse
from api.services.risco_service import get_municipio, get_risco_municipio

router = APIRouter(prefix="/api/risco", tags=["Risco"])


def _format_risco(row: dict) -> RiscoResponse:
    variacao = row.get("variacao_percentual", 0)
    fatores = row.get("fatores_relevantes", [])
    if isinstance(fatores, str):
        import json
        try:
            fatores = json.loads(fatores)
        except json.JSONDecodeError:
            fatores = [fatores]

    return RiscoResponse(
        municipio=row["nome_municipio"],
        uf="GO",
        codigo_ibge=row["codigo_ibge"],
        doenca=row["doenca"],
        score_risco=row["score_risco"],
        nivel_risco=row.get("nivel_risco", row.get("risco_atual", "moderado")),
        tendencia=row["tendencia"],
        variacao_4_semanas=f"{variacao:.0f}%",
        previsao_4_semanas=row.get("previsao_4_semanas", 0),
        fatores_relevantes=fatores,
        recomendacao=row.get("recomendacao", row.get("recomendacao_cidadao", "")),
        confianca_modelo=row.get("confianca_modelo"),
        taxa_por_100k=row.get("taxa_por_100k"),
    )


@router.get("/{codigo_ibge}", response_model=list[RiscoResponse])
def risco_municipio(codigo_ibge: str):
    if not get_municipio(codigo_ibge):
        raise HTTPException(status_code=404, detail="Município não encontrado")
    rows = get_risco_municipio(codigo_ibge)
    if not rows:
        raise HTTPException(status_code=404, detail="Dados de risco não disponíveis")
    return [_format_risco(r) for r in rows]


@router.get("/{codigo_ibge}/{doenca}", response_model=RiscoResponse)
def risco_municipio_doenca(codigo_ibge: str, doenca: str):
    if not get_municipio(codigo_ibge):
        raise HTTPException(status_code=404, detail="Município não encontrado")
    rows = get_risco_municipio(codigo_ibge, doenca)
    if not rows:
        raise HTTPException(status_code=404, detail="Dados de risco não disponíveis para esta doença")
    return _format_risco(rows[0])
