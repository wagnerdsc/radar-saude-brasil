"""
Dashboard analítico Streamlit — Radar Saúde Brasil
Execute: streamlit run dashboard/streamlit_app.py
"""
import sys
from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

DUCKDB = ROOT / "data" / "analytics" / "radar_saude.duckdb"

st.set_page_config(page_title="Radar Saúde Brasil", page_icon="🏥", layout="wide")

st.title("Radar Saúde Brasil — Dashboard Analítico")
st.caption("Inteligência pública para prevenção em saúde · MVP Goiás · Dengue")

if not DUCKDB.exists():
    st.error("Execute o pipeline primeiro: `python pipelines/run_all.py`")
    st.stop()

conn = duckdb.connect(str(DUCKDB), read_only=True)

risco = conn.execute("SELECT * FROM mart_risco_municipal ORDER BY score_risco DESC").fetchdf()
alertas = conn.execute("SELECT * FROM mart_alertas_epidemiologicos WHERE ativo = true").fetchdf()
casos = conn.execute(
    "SELECT nome_municipio, data, quantidade_casos FROM fato_casos_saude ORDER BY data"
).fetchdf()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Municípios", len(risco))
col2.metric("Alertas ativos", len(alertas))
col3.metric("Score médio", f"{risco['score_risco'].mean():.0f}")
col4.metric("Risco alto+", f"{len(risco[risco['score_risco'] >= 50])}")

st.subheader("Ranking de Risco")
st.bar_chart(risco.set_index("nome_municipio")["score_risco"].head(15))

st.subheader("Série Temporal — Top Município")
top = risco.iloc[0]["nome_municipio"]
serie = casos[casos["nome_municipio"] == top]
st.line_chart(serie.set_index("data")["quantidade_casos"])

if len(alertas):
    st.subheader("Alertas Epidemiológicos")
    st.dataframe(alertas[["nome_municipio", "doenca", "nivel_alerta", "explicacao"]], use_container_width=True)

st.info(
    "O Radar Saúde Brasil utiliza dados públicos agregados para fins informativos e preventivos. "
    "As informações não substituem avaliação médica."
)

conn.close()
