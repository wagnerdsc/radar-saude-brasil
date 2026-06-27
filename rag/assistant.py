"""Assistente cidadão — RAG + dados epidemiológicos."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rag.retriever import retrieve

AVISO = (
    "O Radar Saúde Brasil utiliza dados públicos agregados para fins informativos e preventivos. "
    "As informações não substituem avaliação médica, diagnóstico ou orientação de profissionais de saúde. "
    "Em caso de sintomas graves, procure imediatamente um serviço de saúde."
)

NIVEL_PT = {"baixo": "baixo", "moderado": "moderado", "alto": "alto", "critico": "crítico"}


def _detect_municipio(pergunta: str, codigo_ibge: str | None) -> str | None:
    if codigo_ibge:
        return codigo_ibge.zfill(7)

    from api.services.risco_service import list_municipios
    muns = list_municipios()
    pergunta_lower = pergunta.lower()
    for m in muns:
        nome = str(m.get("nome_municipio", "")).lower()
        if nome and nome in pergunta_lower:
            return str(m["codigo_ibge"]).zfill(7)
    return None


def _detect_doenca(pergunta: str) -> str:
    doencas = ["dengue", "chikungunya", "zika", "influenza", "covid", "respiratória", "respiratoria"]
    pergunta_lower = pergunta.lower()
    for d in doencas:
        if d in pergunta_lower:
            return d.capitalize() if d not in ("respiratória", "respiratoria") else "Doenças Respiratórias"
    return "Dengue"


def answer_question(pergunta: str, codigo_ibge: str | None = None) -> dict:
    ibge = _detect_municipio(pergunta, codigo_ibge)
    doenca = _detect_doenca(pergunta)
    fontes = ["Radar Saúde Brasil — dados públicos agregados"]

    docs = retrieve(pergunta)
    fontes.extend([d["source"] for d in docs])

    risco_data = None
    if ibge:
        from api.services.risco_service import get_municipio, get_risco_municipio
        mun = get_municipio(ibge)
        riscos = get_risco_municipio(ibge, doenca if doenca != "Dengue" else "Dengue")
        if riscos:
            risco_data = riscos[0]
            nome = mun["nome_municipio"] if mun else ibge
        else:
            nome = mun["nome_municipio"] if mun else "município consultado"
    else:
        nome = None

    resposta = _build_response(pergunta, nome, doenca, risco_data, docs)
    return {"resposta": resposta, "fontes": list(set(fontes)), "aviso": AVISO}


def _build_response(pergunta: str, municipio: str | None, doenca: str, risco: dict | None, docs: list) -> str:
    p = pergunta.lower()

    if risco and municipio:
        nivel = NIVEL_PT.get(risco.get("nivel_risco", "moderado"), risco.get("nivel_risco", "moderado"))
        tendencia = risco.get("tendencia", "estável")
        score = risco.get("score_risco", 0)
        variacao = risco.get("variacao_percentual", 0)
        previsao = risco.get("previsao_4_semanas", 0)
        recomendacao = risco.get("recomendacao", "")

        if any(w in p for w in ["como está", "risco", "situação", "situacao"]):
            return (
                f"Em **{municipio}**, o risco de **{doenca}** está em nível **{nivel}** "
                f"(score {score:.0f}/100), com tendência **{tendencia}**. "
                f"Nas últimas 4 semanas, houve variação de {variacao:.0f}% nos casos. "
                f"A previsão para as próximas 4 semanas é de aproximadamente {previsao} casos.\n\n"
                f"**Recomendação:** {recomendacao}"
            )

        if any(w in p for w in ["por que", "porque", "motivo", "aumentou"]):
            fatores = risco.get("fatores_relevantes", [])
            if isinstance(fatores, str):
                fatores = [fatores]
            fatores_txt = ", ".join(fatores) if fatores else "múltiplos fatores epidemiológicos e climáticos"
            return (
                f"O risco de {doenca} em {municipio} pode estar elevado devido a: {fatores_txt}. "
                f"A tendência atual é {tendencia} com variação de {variacao:.0f}%."
            )

        if any(w in p for w in ["cuidado", "cuidados", "prevenir", "prevenção", "prevencao"]):
            base = docs[0]["text"][:300] if docs else recomendacao
            return f"Para {municipio} esta semana (risco {nivel}):\n\n{recomendacao}\n\n{base}"

    if any(w in p for w in ["crític", "critic", "alerta", "goiás", "goias"]):
        from api.services.risco_service import get_ranking
        ranking = get_ranking(limit=5)
        if ranking:
            linhas = [f"{r['nome_municipio']}: risco {r['nivel_risco']} (score {r['score_risco']:.0f})" for r in ranking]
            return "Municípios com maior risco de dengue em Goiás:\n\n" + "\n".join(f"• {l}" for l in linhas)

    if any(w in p for w in ["vacina", "vacinal", "cobertura"]):
        return (
            "A cobertura vacinal varia por município e por imunizante. "
            "Consulte a página do seu município no Radar Saúde Brasil para indicadores atualizados. "
            "Mantenha a caderneta de vacinação em dia e procure uma unidade de saúde para orientação."
        )

    if docs:
        return (
            f"Sobre sua pergunta: {docs[0]['text'][:500]}\n\n"
            f"Para informações específicas do seu município, informe o nome da cidade na pergunta."
        )

    return (
        "Sou o assistente do Radar Saúde Brasil. Posso ajudar com informações sobre risco de doenças "
        "por município, tendências epidemiológicas e recomendações preventivas. "
        "Pergunte, por exemplo: 'Como está o risco de dengue em Goiânia?'"
    )
