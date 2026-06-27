# Metodologia

## Score de Risco Municipal

O score de risco (0–100) combina múltiplos indicadores:

1. **Casos recentes** (peso até 40): taxa por 100 mil habitantes nas últimas 4 semanas
2. **Tendência** (peso até 25): variação percentual em relação ao período anterior
3. **Clima** (peso até 25): temperatura entre 22–32°C e precipitação acima de 50mm
4. **Componente estocástico** (até 5): variação para refletir incerteza

### Faixas de Risco

| Score | Nível |
|-------|-------|
| 0–24 | Baixo |
| 25–49 | Moderado |
| 50–74 | Alto |
| 75–100 | Crítico |

## Indicadores Calculados

- Casos por 100 mil habitantes
- Variação semanal e mensal
- Média móvel de 4 semanas
- Incidência acumulada
- Índice climático favorável ao vetor

## Machine Learning

### Classificação de Risco (Random Forest)

- **Target:** aumento de casos > 20% nas próximas 4 semanas
- **Features:** média móvel, variação semanal, taxa 100k, temperatura, chuva, umidade, população, sazonalidade
- **Métricas:** acurácia, precision, recall, F1, ROC-AUC

### Detecção de Anomalias (Isolation Forest)

- Identifica municípios com padrão atípico de casos
- Contaminação configurada em 10%

### Previsão

- Baseline: média móvel × 4 semanas × fator de tendência
- ML: ajuste pela probabilidade de aumento do classificador

## Explicabilidade

- Importância de features do Random Forest
- SHAP (quando modelo treinado com dados suficientes)
- Fatores em linguagem natural para o cidadão

## Motor de Alertas

Regras de disparo:
- Crescimento semanal > 30%
- Score de risco ≥ 75
- Taxa por 100k > 80
- Anomalia detectada pelo Isolation Forest
- Previsão de crescimento nas próximas 4 semanas

## Limitações

- Dados agregados por município (não individual)
- Subnotificação nos sistemas de vigilância
- Modelos dependem da qualidade e atualidade das fontes
- MVP com dados simulados — validação com dados reais em andamento
