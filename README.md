# Radar Saúde Brasil

**Inteligência pública para prevenção em saúde**

O Radar Saúde Brasil é uma plataforma aberta que utiliza dados públicos, inteligência artificial e modelos preditivos para informar cidadãos e gestores sobre riscos de saúde pública por município.

## Cobertura Atual

- **Território:** Brasil inteiro (5.571 municípios no cadastro IBGE)
- **Doenças:** Dengue, Chikungunya, Zika, Influenza, Doenças Respiratórias
- **APIs reais:** IBGE (população), InfoDengue/Fiocruz (arboviroses), Open-Meteo (clima)
- **Casos monitorados via API:** 27 capitais (configurável via `API_MAX_MUNICIPIOS`)

## Arquitetura

```
Fontes públicas → Ingestão → Raw Zone → Trusted Zone → Analytics (DuckDB)
    → ML (risco/previsão) → RAG (assistente) → API FastAPI → Frontend Next.js
```

## Início Rápido

### 1. Pré-requisitos

- Python 3.11+
- Node.js 20+
- (Opcional) Docker e Docker Compose

### 2. Configuração

```bash
cd radar-saude-brasil
cp .env.example .env
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Executar pipeline com APIs reais

```bash
# Brasil inteiro — 27 capitais via API (padrão, ~2 min)
python scripts/run_api_steps.py

# Ou pipeline completo configurável
set COBERTURA=BR
set API_MAX_MUNICIPIOS=100
python pipelines/run_all.py

# Fallback local (sem internet)
python scripts/generate_seed_data.py
python pipelines/run_all.py
```

### 4. Iniciar API

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Documentação interativa: http://localhost:8000/docs

### 5. Iniciar Frontend

```bash
cd frontend
npm install
npm run dev
```

Acesse: http://localhost:3000

### 6. Docker Compose (stack completa)

```bash
docker compose up --build
```

## Endpoints da API

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/api/municipios` | Lista municípios |
| GET | `/api/municipios/{ibge}` | Detalhe do município |
| GET | `/api/doencas` | Lista doenças monitoradas |
| GET | `/api/risco/{ibge}` | Risco por município |
| GET | `/api/risco/{ibge}/{doenca}` | Risco por doença |
| GET | `/api/series/{ibge}/{doenca}` | Série temporal |
| GET | `/api/alertas` | Alertas epidemiológicos |
| GET | `/api/ranking/risco` | Ranking de risco |
| GET | `/api/previsao/{ibge}/{doenca}` | Previsão 4 semanas |
| POST | `/api/assistente/perguntar` | Assistente cidadão |

## Estrutura do Projeto

```
radar-saude-brasil/
├── api/              # API REST (FastAPI)
├── pipelines/        # Ingestão e transformação
├── models/           # Machine Learning
├── rag/              # Assistente e base vetorial
├── frontend/         # Interface web (Next.js)
├── data/             # Raw, Trusted, Analytics
├── docs/             # Documentação técnica
├── notebooks/        # Análises exploratórias
└── tests/            # Testes automatizados
```

## Público-alvo

1. **Cidadão** — consulta por município, alertas e recomendações
2. **Gestores** — dashboard, ranking, monitoramento de surtos
3. **Pesquisadores** — datasets, APIs, modelos e metodologia

## Aviso Legal

O Radar Saúde Brasil utiliza dados públicos agregados para fins informativos e preventivos. As informações **não substituem** avaliação médica, diagnóstico ou orientação de profissionais de saúde.

## Licença

MIT — veja [LICENSE](LICENSE)

## Documentação

- [Arquitetura](docs/arquitetura.md)
- [Fontes de Dados](docs/fontes_dados.md)
- [Metodologia](docs/metodologia.md)
- [Ética e IA Responsável](docs/etica_ia_responsavel.md)
- [Artigo Científico (base)](docs/artigo_base.md)
