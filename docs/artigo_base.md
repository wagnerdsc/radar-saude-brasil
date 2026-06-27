# Artigo Científico — Texto Base

## Título Proposto

**Radar Saúde Brasil: Plataforma Aberta de Inteligência Epidemiológica Municipal com Dados Públicos, Machine Learning e IA Generativa**

## Resumo

Introduzimos o Radar Saúde Brasil, uma plataforma aberta que integra dados públicos de saúde (DATASUS), demografia (IBGE) e clima (INMET) para calcular scores de risco epidemiológico por município. O sistema combina indicadores estatísticos, modelos de machine learning (Random Forest, Isolation Forest) e um assistente baseado em RAG para comunicar riscos em linguagem acessível ao cidadão. No MVP, validamos a abordagem com dados de dengue em Goiás, demonstrando pipeline reproduzível, API REST e interface web. Resultados preliminares indicam capacidade de antecipar aumentos de casos com F1-score competitivo e detecção de anomalias epidemiológicas. A plataforma é disponibilizada como software livre (MIT) para reúso em políticas públicas de vigilância em saúde.

## Palavras-chave

Saúde pública; vigilância epidemiológica; dados abertos; machine learning; dengue; inteligência artificial responsável; Goiás

## 1. Introdução

A vigilância epidemiológica municipal enfrenta desafios de integração de fontes heterogêneas, comunicação com o cidadão e antecipação de surtos. O Radar Saúde Brasil propõe uma arquitetura em camadas que transforma dados públicos em alertas acionáveis.

## 2. Metodologia

- Ingestão automatizada com metadados e versionamento
- Modelo dimensional (dim_municipio, dim_tempo, dim_doenca, fatos e marts)
- Score de risco composto e classificação ML
- RAG com documentos oficiais do Ministério da Saúde
- API REST e frontend responsivo

## 3. Resultados

- Pipeline reproduzível para 50+ municípios de Goiás
- Métricas de classificação: acurácia, F1, ROC-AUC
- Motor de alertas com regras epidemiológicas e ML
- Assistente cidadão com respostas contextualizadas

## 4. Discussão

Limitações incluem subnotificação, resolução municipal e dependência de atualização das fontes. A abordagem é escalável para cobertura nacional e múltiplos agravos.

## 5. Conclusão

O Radar Saúde Brasil demonstra viabilidade de uma plataforma aberta de inteligência em saúde, alinhada a princípios de IA responsável e reúso de dados públicos.

## Disponibilidade

Código: repositório GitHub (MIT)
Dados: dados públicos agregados via DATASUS, IBGE, INMET
