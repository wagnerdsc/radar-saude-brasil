import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({ baseURL: API_URL });

export interface Municipio {
  codigo_ibge: string;
  nome_municipio: string;
  uf: string;
  populacao_estimada?: number;
  latitude?: number;
  longitude?: number;
}

export interface Risco {
  municipio: string;
  uf: string;
  codigo_ibge: string;
  doenca: string;
  score_risco: number;
  nivel_risco: string;
  tendencia: string;
  variacao_4_semanas: string;
  previsao_4_semanas: number;
  fatores_relevantes: string[];
  recomendacao: string;
  confianca_modelo?: number;
  taxa_por_100k?: number;
}

export interface Alerta {
  codigo_ibge: string;
  nome_municipio: string;
  doenca: string;
  nivel_alerta: string;
  data_alerta: string;
  explicacao: string;
  recomendacao: string;
  indicadores_disparo?: Record<string, unknown>;
  ativo: boolean;
}

export interface RankingItem {
  posicao: number;
  codigo_ibge: string;
  nome_municipio: string;
  doenca: string;
  score_risco: number;
  nivel_risco: string;
  tendencia: string;
}

export interface SerieTemporal {
  data: string;
  quantidade_casos: number;
  taxa_por_100k?: number;
}

export const fetchMunicipios = (search?: string, uf?: string) =>
  api.get<Municipio[]>('/api/municipios', { params: { uf: uf || undefined, search } }).then(r => r.data);

export const fetchMunicipio = (ibge: string) =>
  api.get<Municipio>(`/api/municipios/${ibge}`).then(r => r.data);

export const fetchRisco = (ibge: string, doenca?: string) =>
  doenca
    ? api.get<Risco>(`/api/risco/${ibge}/${doenca}`).then(r => r.data)
    : api.get<Risco[]>(`/api/risco/${ibge}`).then(r => r.data);

export const fetchAlertas = () =>
  api.get<Alerta[]>('/api/alertas').then(r => r.data);

export const fetchRanking = (limit = 10, doenca = 'Dengue') =>
  api.get<RankingItem[]>('/api/ranking/risco', { params: { doenca, limit } }).then(r => r.data);

export const fetchSerie = (ibge: string, doenca: string) =>
  api.get<{ series: SerieTemporal[]; municipio: string }>(`/api/series/${ibge}/${doenca}`).then(r => r.data);

export const fetchPrevisao = (ibge: string, doenca: string) =>
  api.get(`/api/previsao/${ibge}/${doenca}`).then(r => r.data);

export const perguntarAssistente = (pergunta: string, codigo_ibge?: string) =>
  api.post('/api/assistente/perguntar', { pergunta, codigo_ibge }).then(r => r.data);
