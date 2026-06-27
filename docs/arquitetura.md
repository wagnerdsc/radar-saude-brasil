# Arquitetura — Radar Saúde Brasil

## Visão Geral

O sistema segue uma arquitetura em camadas orientada a dados, com separação clara entre ingestão, armazenamento, processamento analítico, modelagem preditiva e exposição via API.

```
┌─────────────────────────────────────────────────────────────┐
│                    Fontes Públicas                          │
│  DATASUS · IBGE · INMET · dados.gov.br · Secretarias       │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              Camada de Ingestão (pipelines/)                │
│  ingest_datasus · ingest_ibge · ingest_inmet               │
│  Agendamento · Logs · Versionamento · Metadados            │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   Raw Zone (data/raw/)                      │
│  Dados brutos sem alteração, particionados por ano/fonte     │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│           Trusted Zone (data/trusted/)                      │
│  Padronização IBGE · Datas · Deduplicação · Validação      │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│         Analytics Zone (DuckDB / PostgreSQL)                  │
│  dim_municipio · dim_tempo · dim_doenca                    │
│  fato_casos_saude · fato_clima · mart_risco_municipal      │
└──────────┬──────────────────────────────┬───────────────────┘
           ▼                              ▼
┌──────────────────────┐    ┌──────────────────────────────┐
│   ML (models/)       │    │   RAG (rag/)                 │
│  Random Forest       │    │  ChromaDB + documentos MS    │
│  Isolation Forest    │    │  Assistente cidadão          │
└──────────┬───────────┘    └──────────┬───────────────────┘
           ▼                           ▼
┌─────────────────────────────────────────────────────────────┐
│                  API REST (api/) — FastAPI                  │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              Frontend (frontend/) — Next.js                   │
│  Cidadão · Dashboard · Assistente · Alertas                │
└─────────────────────────────────────────────────────────────┘
```

## Componentes

| Componente | Tecnologia | Função |
|----------|-----------|--------|
| Ingestão | Python, Pandas, Requests | Coleta automatizada |
| Raw/Trusted | CSV, particionamento | Zonas de dados |
| Warehouse | DuckDB (MVP), PostgreSQL | Modelo dimensional |
| ML | scikit-learn, XGBoost | Risco e previsão |
| RAG | ChromaDB, LangChain | Assistente cidadão |
| API | FastAPI, Pydantic | Exposição REST |
| Frontend | Next.js, Tailwind, Recharts | Interface web |
| Infra | Docker Compose, MinIO | Orquestração |

## Expansão Planejada

- Orquestração com Airflow/Prefect
- Expansão nacional (todos os estados)
- Novas doenças: chikungunya, zika, influenza, SRAG
- pgvector para RAG em produção
- Metabase/Superset para BI avançado
