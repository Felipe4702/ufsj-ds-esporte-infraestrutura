import streamlit as st
from src.painel import gerar_html

st.set_page_config(page_title="Atlas do fomento esportivo", layout="wide")
html = st.cache_data(gerar_html)()
st.iframe(html, height=1500)
