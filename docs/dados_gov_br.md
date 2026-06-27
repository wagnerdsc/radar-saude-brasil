# Cadastro dados.gov.br — Texto para Reúso

## Título do Conjunto

Radar Saúde Brasil — Indicadores Epidemiológicos Municipais (Goiás)

## Descrição

Conjunto de dados tratados derivados de fontes públicas oficiais (DATASUS, IBGE, INMET) contendo indicadores epidemiológicos, scores de risco, alertas e previsões de dengue por município do estado de Goiás.

## Organização

Radar Saúde Brasil (projeto de código aberto)

## Licença

- Dados brutos: conforme licença das fontes originais (Dados Abertos — Ministério da Saúde, IBGE, INMET)
- Código e dados tratados: MIT

## Cobertura Temporal

Últimas 52 semanas epidemiológicas (atualização semanal via pipeline)

## Cobertura Espacial

Municípios do estado de Goiás (expansão nacional planejada)

## Formatos Disponíveis

- CSV (camadas trusted e analytics)
- DuckDB (warehouse analítico)
- API REST JSON (documentação OpenAPI em `/docs`)

## Campos Principais

| Campo | Descrição |
|-------|-----------|
| codigo_ibge | Código IBGE do município |
| nome_municipio | Nome do município |
| doenca | Agravo monitorado |
| quantidade_casos | Casos notificados |
| taxa_por_100k | Taxa por 100 mil habitantes |
| score_risco | Score composto 0–100 |
| nivel_risco | baixo, moderado, alto, crítico |
| tendencia | crescente, estável, decrescente |
| previsao_4_semanas | Previsão de casos |

## Metodologia

Documentada em [metodologia.md](metodologia.md). Pipeline reproduzível disponível no repositório GitHub.

## Contato

Repositório GitHub do projeto Radar Saúde Brasil
