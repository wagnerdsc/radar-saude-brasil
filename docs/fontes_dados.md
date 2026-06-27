# Fontes de Dados

## Saúde

| Fonte | Dados | Licença | URL |
|-------|-------|---------|-----|
| DATASUS / OpenDataSUS | Casos notificados de dengue, chikungunya, zika | Dados Abertos — MS | https://opendatasus.saude.gov.br |
| InfoDengue (Fiocruz) | Alertas e séries de arboviroses | Dados Abertos | https://info.dengue.mat.br |
| SIM / SINAN | Notificações de agravos | Dados Abertos — MS | https://datasus.saude.gov.br |

## População e Território

| Fonte | Dados | Licença | URL |
|-------|-------|---------|-----|
| IBGE SIDRA | População estimada, IDHM | Dados Abertos | https://servicodados.ibge.gov.br |
| IBGE Malhas | Códigos IBGE, coordenadas | Dados Abertos | https://www.ibge.gov.br |

## Clima

| Fonte | Dados | Licença | URL |
|-------|-------|---------|-----|
| INMET / BDMEP | Temperatura, umidade, precipitação | Dados Abertos | https://portal.inmet.gov.br |
| NASA POWER | Variáveis ambientais complementares | Dados Abertos | https://power.larc.nasa.gov |

## MVP — Dados Simulados

No MVP, utilizamos dados sintéticos com padrões epidemiológicos realistas (sazonalidade, tendência, correlação clima-casos) para demonstração. O pipeline suporta substituição por dados reais via APIs públicas.

### Metadados de Coleta

Cada arquivo ingerido gera metadados em `data/raw/_metadata/` contendo:
- Fonte e licença
- Data de coleta (UTC)
- Hash MD5 do arquivo
- Número de registros

## Cadastro dados.gov.br

Este conjunto está preparado para cadastro como reúso aberto, com documentação de proveniência, transformações aplicadas e licença MIT para o código de processamento.
