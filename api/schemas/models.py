"""Schemas Pydantic para a API."""
from datetime import date
from typing import Any

from pydantic import BaseModel, Field


class MunicipioBase(BaseModel):
    codigo_ibge: str
    nome_municipio: str
    uf: str = "GO"
    populacao_estimada: int | None = None
    latitude: float | None = None
    longitude: float | None = None


class MunicipioDetail(MunicipioBase):
    regiao: str | None = None
    regiao_saude: str | None = None
    densidade_demografica: float | None = None


class Doenca(BaseModel):
    nome_doenca: str
    categoria: str | None = None
    tipo_transmissao: str | None = None
    descricao: str | None = None


class RiscoResponse(BaseModel):
    municipio: str
    uf: str
    codigo_ibge: str
    doenca: str
    score_risco: float
    nivel_risco: str
    tendencia: str
    variacao_4_semanas: str
    previsao_4_semanas: int
    fatores_relevantes: list[str]
    recomendacao: str
    confianca_modelo: float | None = None
    taxa_por_100k: float | None = None


class SerieTemporal(BaseModel):
    data: str
    quantidade_casos: int
    taxa_por_100k: float | None = None


class SerieResponse(BaseModel):
    municipio: str
    codigo_ibge: str
    doenca: str
    series: list[SerieTemporal]


class Alerta(BaseModel):
    codigo_ibge: str
    nome_municipio: str
    doenca: str
    nivel_alerta: str
    data_alerta: str
    explicacao: str
    recomendacao: str
    indicadores_disparo: dict[str, Any] = {}
    fonte_dado: str | None = None
    ativo: bool = True


class RankingItem(BaseModel):
    posicao: int
    codigo_ibge: str
    nome_municipio: str
    doenca: str
    score_risco: float
    nivel_risco: str
    tendencia: str


class PrevisaoResponse(BaseModel):
    municipio: str
    codigo_ibge: str
    doenca: str
    previsao_4_semanas: int
    probabilidade_aumento: float
    anomalia_detectada: bool
    confianca_modelo: float


class AssistenteRequest(BaseModel):
    pergunta: str = Field(..., min_length=3, max_length=500)
    codigo_ibge: str | None = None


class AssistenteResponse(BaseModel):
    resposta: str
    fontes: list[str]
    aviso: str = (
        "O Radar Saúde Brasil utiliza dados públicos agregados para fins informativos e preventivos. "
        "As informações não substituem avaliação médica, diagnóstico ou orientação de profissionais de saúde."
    )


class HealthResponse(BaseModel):
    status: str
    versao: str
    uf_foco: str
    municipios: int
    alertas_ativos: int
