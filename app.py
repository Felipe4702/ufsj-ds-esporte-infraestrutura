from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from src import modeling, stats


st.set_page_config(
    page_title="Acesso ao Esporte e Infraestrutura Escolar no Brasil",
    page_icon="🏅",
    layout="wide",
)

PASTA_PROC = Path("data/processed")


@st.cache_data
def carregar_dados():
    df_mun = pd.read_parquet(PASTA_PROC / "base_municipal_integrada.parquet")
    arq_paar = PASTA_PROC / "paar_consolidado.parquet"
    df_paar = pd.read_parquet(arq_paar) if arq_paar.exists() else pd.DataFrame()
    return df_mun, df_paar


@st.cache_resource
def treinar_modelo_cache(df_mun: pd.DataFrame):
    return modeling.treinar_e_avaliar_modelo(df_mun, alvo="bolsa_valor_per_100k_hab", usar_log_alvo=True)


df_mun, df_paar = carregar_dados()

st.title("🏅 Acesso ao Esporte e Infraestrutura Escolar no Brasil")
st.caption(
    "Análise integrada entre Censo Escolar (INEP), Estimativas Populacionais (IBGE), "
    "Bolsa Atleta e Programa de Atletas de Alto Rendimento (PAAR)."
)

# --- Barra Lateral: Filtros Dinâmicos ---
st.sidebar.header("Filtros de Exploração")

anos_disp = sorted(df_mun["ano"].dropna().astype(int).unique().tolist())
anos_sel = st.sidebar.multiselect("Ano de referência", anos_disp, default=anos_disp)

ufs_disp = sorted(df_mun["sg_uf"].dropna().unique().tolist())
ufs_sel = st.sidebar.multiselect("Unidade Federativa (UF)", ufs_disp, default=ufs_disp)

busca_mun = st.sidebar.text_input("Buscar município (opcional)", value="").strip()

faixas_quadra = ["Todas", "0–25%", "25–50%", "50–75%", "75–100%"]
faixa_sel = st.sidebar.selectbox("Faixa de escolas com quadra", faixas_quadra, index=0)

df_f = df_mun.copy()
if anos_sel:
    df_f = df_f[df_f["ano"].isin(anos_sel)]
if ufs_sel:
    df_f = df_f[df_f["sg_uf"].isin(ufs_sel)]
if busca_mun:
    df_f = df_f[df_f["nome_municipio_ibge"].fillna("").str.contains(busca_mun, case=False, regex=False)]

df_f["faixa_quadra"] = pd.cut(
    df_f["pct_escolas_quadra"],
    bins=[-0.1, 25, 50, 75, 100.1],
    labels=["0–25%", "25–50%", "50–75%", "75–100%"],
)
if faixa_sel != "Todas":
    df_f = df_f[df_f["faixa_quadra"] == faixa_sel]

# --- KPIs Principais ---
k1, k2, k3, k4 = st.columns(4)
k1.metric("Municípios únicos", f"{df_f['codigo_ibge_7'].nunique():,}".replace(",", "."))
k2.metric("Média escolas c/ quadra", f"{df_f['pct_escolas_quadra'].mean():.1f}%")
k3.metric(
    "Total Bolsa Atleta (recorte)",
    f"R$ {df_f['bolsa_valor_total'].sum():,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
)
k4.metric(
    "Média per 100 mil hab.",
    f"R$ {df_f['bolsa_valor_per_100k_hab'].mean():,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
)

st.divider()

aba1, aba2, aba3, aba4 = st.tabs([
    "1. Infraestrutura vs. Apoio",
    "2. Disparidades Regionais (UF) e PAAR",
    "3. Modelo Preditivo e Anomalias",
    "4. Explorador de Municípios",
])

# --- ABA 1: Pergunta 1 ---
with aba1:
    st.subheader("Infraestrutura Esportiva Escolar vs. Acesso ao Bolsa Atleta")
    c1, c2 = st.columns(2)

    with c1:
        resumo_faixa = (
            df_f.dropna(subset=["faixa_quadra"])
            .groupby("faixa_quadra", observed=False, as_index=False)
            .agg(
                municipios_ano=("codigo_ibge_7", "count"),
                pct_com_bolsa=("bolsa_valor_total", lambda s: (s > 0).mean() * 100),
                media_per_100k=("bolsa_valor_per_100k_hab", "mean"),
            )
        )
        fig_f = px.bar(
            resumo_faixa,
            x="faixa_quadra",
            y="pct_com_bolsa",
            text=resumo_faixa["pct_com_bolsa"].round(1).astype(str) + "%",
            title="% de Municípios-Ano com Bolsistas por Faixa de Quadras",
            labels={"faixa_quadra": "% de Escolas com Quadra", "pct_com_bolsa": "% com Bolsa Atleta"},
            color_discrete_sequence=["#1f77b4"],
        )
        st.plotly_chart(fig_f, use_container_width=True)

    with c2:
        amostra = df_f[df_f["bolsa_valor_per_100k_hab"] > 0].copy()
        if len(amostra) > 0:
            fig_sc = px.scatter(
                amostra,
                x="pct_escolas_quadra",
                y="bolsa_valor_per_100k_hab",
                color="sg_uf",
                log_y=True,
                hover_data=["nome_municipio_ibge", "ano", "populacao_estimada"],
                title="Municípios Contemplados: % Quadras vs. Valor per 100k hab (Escala Log)",
                labels={
                    "pct_escolas_quadra": "% de Escolas com Quadra",
                    "bolsa_valor_per_100k_hab": "R$ por 100 mil hab. (log)",
                },
            )
            st.plotly_chart(fig_sc, use_container_width=True)
        else:
            st.info("Nenhum município com repasse positivo no recorte atual.")

    st.dataframe(resumo_faixa, use_container_width=True, hide_index=True)

# --- ABA 2: Pergunta 2 ---
with aba2:
    st.subheader("Desigualdades entre Estados (UFs) e Perfil do PAAR")
    df_uf = stats.resumo_por_uf(df_f).sort_values("taxa_agregada_per_100k", ascending=True)

    fig_uf = px.bar(
        df_uf,
        x="taxa_agregada_per_100k",
        y="sg_uf",
        orientation="h",
        title="Taxa Agregada do Bolsa Atleta por 100 mil Habitantes por UF",
        labels={"taxa_agregada_per_100k": "R$ por 100 mil habitantes", "sg_uf": "UF"},
        color="taxa_agregada_per_100k",
        color_continuous_scale="Teal",
    )
    fig_uf.update_layout(height=620)
    st.plotly_chart(fig_uf, use_container_width=True)

    if not df_paar.empty:
        st.markdown("#### Programa de Atletas de Alto Rendimento (PAAR)")
        paar_f = df_paar[df_paar["sg_uf"].isin(ufs_sel)] if ufs_sel else df_paar
        p1, p2 = st.columns(2)
        with p1:
            top_mod = paar_f["modalidade"].value_counts().head(10).reset_index()
            top_mod.columns = ["modalidade", "registros"]
            fig_mod = px.bar(
                top_mod.sort_values("registros"),
                x="registros",
                y="modalidade",
                orientation="h",
                title="Top 10 Modalidades no PAAR",
            )
            st.plotly_chart(fig_mod, use_container_width=True)
        with p2:
            dist_ba = paar_f["possui_bolsa_atleta"].value_counts().reset_index()
            dist_ba.columns = ["possui_bolsa_atleta", "registros"]
            fig_ba = px.pie(
                dist_ba,
                names="possui_bolsa_atleta",
                values="registros",
                title="Atletas do PAAR que também possuem Bolsa Atleta",
            )
            st.plotly_chart(fig_ba, use_container_width=True)

# --- ABA 3: Pergunta 3 ---
with aba3:
    st.subheader("Modelagem Preditiva (Random Forest) e Municípios Fora da Curva")
    res_ml = treinar_modelo_cache(df_mun)
    m = res_ml["metricas_teste"]

    mc1, mc2, mc3 = st.columns(3)
    mc1.metric("R² (Teste)", f"{m['r2']:.4f}")
    mc2.metric("CV R² Médio (5-fold)", f"{m['cv_r2_media']:.4f}")
    mc3.metric("RMSE (escala log1p)", f"{m['rmse']:.4f}")

    top_imp = res_ml["importancias"].head(10).sort_values("importancia")
    fig_imp = px.bar(
        top_imp,
        x="importancia",
        y="feature",
        orientation="h",
        title="Top 10 Variáveis Mais Importantes na Previsão",
        color_discrete_sequence=["#ff7f0e"],
    )
    st.plotly_chart(fig_imp, use_container_width=True)

    col_pos, col_neg = st.columns(2)
    with col_pos:
        st.markdown("**Top 10 Acima do Esperado (Resíduos Positivos)**")
        st.dataframe(res_ml["top_acima_esperado"], use_container_width=True, hide_index=True)
    with col_neg:
        st.markdown("**Top 10 Abaixo do Esperado (Resíduos Negativos)**")
        st.dataframe(res_ml["top_abaixo_esperado"], use_container_width=True, hide_index=True)

# --- ABA 4: Tabela Detalhada ---
with aba4:
    st.subheader("Base Municipal Filtrada")
    cols_ver = [
        "codigo_ibge_7",
        "nome_municipio_ibge",
        "sg_uf",
        "ano",
        "populacao_estimada",
        "total_escolas",
        "pct_escolas_quadra",
        "pct_escolas_material_esportivo",
        "bolsa_valor_total",
        "bolsa_atletas_unicos",
        "bolsa_valor_per_100k_hab",
    ]
    st.dataframe(
        df_f[cols_ver].sort_values("bolsa_valor_per_100k_hab", ascending=False),
        use_container_width=True,
        hide_index=True,
    )