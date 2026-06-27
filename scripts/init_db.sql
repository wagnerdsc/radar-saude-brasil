-- Radar Saúde Brasil - Schema PostgreSQL

CREATE TABLE IF NOT EXISTS dim_municipio (
    id_municipio SERIAL PRIMARY KEY,
    codigo_ibge VARCHAR(7) UNIQUE NOT NULL,
    nome_municipio VARCHAR(100) NOT NULL,
    uf CHAR(2) NOT NULL,
    regiao VARCHAR(20),
    regiao_saude VARCHAR(100),
    populacao_estimada INTEGER,
    densidade_demografica FLOAT,
    latitude FLOAT,
    longitude FLOAT
);

CREATE TABLE IF NOT EXISTS dim_tempo (
    id_tempo SERIAL PRIMARY KEY,
    data DATE UNIQUE NOT NULL,
    ano INTEGER NOT NULL,
    mes INTEGER NOT NULL,
    semana_epidemiologica INTEGER,
    trimestre INTEGER,
    semestre INTEGER
);

CREATE TABLE IF NOT EXISTS dim_doenca (
    id_doenca SERIAL PRIMARY KEY,
    nome_doenca VARCHAR(50) UNIQUE NOT NULL,
    categoria VARCHAR(50),
    tipo_transmissao VARCHAR(50),
    descricao TEXT
);

CREATE TABLE IF NOT EXISTS fato_casos_saude (
    id SERIAL PRIMARY KEY,
    id_municipio INTEGER REFERENCES dim_municipio(id_municipio),
    id_tempo INTEGER REFERENCES dim_tempo(id_tempo),
    id_doenca INTEGER REFERENCES dim_doenca(id_doenca),
    quantidade_casos INTEGER DEFAULT 0,
    taxa_por_100k_habitantes FLOAT,
    fonte_dado VARCHAR(100),
    data_atualizacao TIMESTAMP DEFAULT NOW(),
    UNIQUE(id_municipio, id_tempo, id_doenca)
);

CREATE TABLE IF NOT EXISTS fato_clima (
    id SERIAL PRIMARY KEY,
    id_municipio INTEGER REFERENCES dim_municipio(id_municipio),
    id_tempo INTEGER REFERENCES dim_tempo(id_tempo),
    temperatura_media FLOAT,
    temperatura_minima FLOAT,
    temperatura_maxima FLOAT,
    umidade_media FLOAT,
    precipitacao_mm FLOAT,
    UNIQUE(id_municipio, id_tempo)
);

CREATE TABLE IF NOT EXISTS fato_indicadores_sociais (
    id SERIAL PRIMARY KEY,
    id_municipio INTEGER REFERENCES dim_municipio(id_municipio),
    ano INTEGER,
    idhm FLOAT,
    renda_media FLOAT,
    cobertura_saneamento FLOAT,
    cobertura_vacinal FLOAT,
    UNIQUE(id_municipio, ano)
);

CREATE TABLE IF NOT EXISTS mart_risco_municipal (
    id SERIAL PRIMARY KEY,
    id_municipio INTEGER REFERENCES dim_municipio(id_municipio),
    id_tempo INTEGER REFERENCES dim_tempo(id_tempo),
    id_doenca INTEGER REFERENCES dim_doenca(id_doenca),
    risco_atual VARCHAR(20),
    score_risco FLOAT,
    tendencia VARCHAR(20),
    variacao_percentual FLOAT,
    previsao_4_semanas INTEGER,
    nivel_alerta VARCHAR(20),
    justificativa_modelo TEXT,
    recomendacao_cidadao TEXT,
    confianca_modelo FLOAT,
    UNIQUE(id_municipio, id_tempo, id_doenca)
);

CREATE TABLE IF NOT EXISTS mart_alertas_epidemiologicos (
    id SERIAL PRIMARY KEY,
    id_municipio INTEGER REFERENCES dim_municipio(id_municipio),
    id_doenca INTEGER REFERENCES dim_doenca(id_doenca),
    nivel_alerta VARCHAR(20),
    data_alerta DATE,
    indicadores_disparo JSONB,
    explicacao TEXT,
    recomendacao TEXT,
    fonte_dado VARCHAR(100),
    ativo BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_casos_municipio ON fato_casos_saude(id_municipio);
CREATE INDEX idx_casos_tempo ON fato_casos_saude(id_tempo);
CREATE INDEX idx_risco_municipio ON mart_risco_municipal(id_municipio);
CREATE INDEX idx_alertas_ativo ON mart_alertas_epidemiologicos(ativo);
