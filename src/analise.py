"""Recorte transversal e indicadores usados no notebook e no painel."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kruskal, spearmanr
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

from .data_loader import UFS_BR

RAIZ = Path(__file__).resolve().parents[1]
PASTA = RAIZ / "data" / "processed"
FAIXAS = ["0–25%", ">25–50%", ">50–75%", ">75–100%"]
ALVO = "bolsa_valor_per_100k_hab"
ESCOLA = ["total_escolas", "escolas_com_quadra", "escolas_material_esportivo",
          "pct_escolas_quadra", "pct_escolas_material_esportivo"]
NUM = ["populacao_estimada", "total_escolas", "pct_escolas_quadra", "pct_escolas_material_esportivo"]
CHAVE = "codigo_ibge_7"


def ler_tabela(pasta, nome):
    """Prefere Parquet; usa o CSV equivalente se o motor Parquet não estiver disponível."""
    pasta = Path(pasta)
    try:
        tabela = pd.read_parquet(pasta / f"{nome}.parquet")
    except (ImportError, FileNotFoundError):
        tabela = pd.read_csv(pasta / f"{nome}.csv", sep=";", dtype={CHAVE: "string"})
    if CHAVE in tabela:
        # Os códigos são identificadores, não números para operações aritméticas.
        tabela[CHAVE] = tabela[CHAVE].astype("string").str.replace(r"\.0$", "", regex=True)
    return tabela


def ler_recorte(pasta=PASTA):
    painel = ler_tabela(pasta, "base_municipal_integrada")
    cadastro = painel.loc[painel.ano.eq(2025),
                          [CHAVE, "sg_uf", "nome_municipio_ibge", "populacao_estimada",
                           "bolsa_valor_total", "bolsa_pagamentos_qtd"]]
    escolas = painel.loc[painel.ano.eq(2024), [CHAVE, *ESCOLA]]
    d = cadastro.merge(escolas, on=CHAVE, how="left", validate="one_to_one")
    if d.empty or not d[CHAVE].str.fullmatch(r"[0-9]{7}", na=False).all():
        raise ValueError("Recorte vazio ou código municipal inválido.")
    if not d.populacao_estimada.gt(0).all() or d.bolsa_valor_total.isna().any():
        raise ValueError("População inválida ou cobertura de repasse ausente em 2025.")
    if d.sg_uf.isna().any() or d.nome_municipio_ibge.isna().any():
        raise ValueError("Cadastro municipal incompleto.")
    for coluna in ESCOLA[-2:]:
        if not d[coluna].dropna().between(0, 100).all():
            raise ValueError(f"Percentual fora de 0 a 100: {coluna}")
    d[ALVO] = d.bolsa_valor_total / d.populacao_estimada * 100_000
    d["com_repasse"] = d.bolsa_valor_total.gt(0)
    d["faixa"] = pd.cut(d.pct_escolas_quadra, [0,25,50,75,100], labels=FAIXAS, include_lowest=True)
    paar = ler_tabela(pasta, "paar_consolidado")
    paar = paar.loc[paar.ano_competencia.eq(2025)].copy()
    # Conserva a informação original para a auditoria e exclui códigos inválidos das UFs.
    uf = paar.sg_uf.astype("string").str.strip().str.upper()
    paar["uf_invalida"] = uf.notna() & uf.ne("") & ~uf.isin(UFS_BR)
    paar["sg_uf"] = uf.where(uf.isin(UFS_BR))
    return d, paar


def por_uf(d):
    g = d.groupby("sg_uf").agg(reais=("bolsa_valor_total","sum"), populacao=("populacao_estimada","sum"),
                               municipios=(CHAVE,"size"), com_repasse=("com_repasse","sum"))
    g["taxa"] = 100_000 * g.reais / g.populacao
    return g.sort_values("taxa", ascending=False)


def por_faixa(d):
    g = d.groupby("faixa", observed=False).com_repasse.agg(["size","sum","mean"])
    return g.rename(columns={"size":"municipios","sum":"com_repasse","mean":"proporcao"})


def correlacoes(d):
    linhas = []
    for coluna in NUM[-2:]:
        for recorte, base in [("Todos",d), ("Com repasse",d.loc[d.com_repasse])]:
            sub = base[[coluna, ALVO]].dropna()
            rho,p = spearmanr(sub[coluna],sub[ALVO])
            linhas.append([coluna,recorte,len(sub),rho,p])
    return pd.DataFrame(linhas,columns=["indicador","recorte","n","rho","p"])


def diferencas_ufs(d):
    grupos = [g[ALVO] for _,g in d.groupby("sg_uf")]
    h,p = kruskal(*grupos)
    return h,p,(h-len(grupos)+1)/(len(d)-len(grupos))


def prever(d):
    """Cada previsão e cada referência são calculadas sem o município avaliado."""
    assert d[CHAVE].is_unique
    X = d[[*NUM,"sg_uf"]]
    y = d[ALVO]
    prep = ColumnTransformer([("num", SimpleImputer(strategy="median"), NUM),
                              ("uf", OneHotEncoder(handle_unknown="ignore"), ["sg_uf"])])
    modelo = make_pipeline(prep, RandomForestRegressor(n_estimators=180, min_samples_leaf=10,
                                max_depth=12, random_state=42, n_jobs=2))
    cv = KFold(5, shuffle=True, random_state=42)
    estimadores = {"Floresta": modelo, "Média do treino": DummyRegressor(strategy="mean"),
                   "Mediana do treino": DummyRegressor(strategy="median")}
    previsoes, metricas = {}, []
    for nome, estimador in estimadores.items():
        previsto = cross_val_predict(clone(estimador), X, y, cv=cv)
        previsoes[nome] = previsto
        metricas.append([nome,r2_score(y,previsto),mean_absolute_error(y,previsto),
                         np.sqrt(mean_squared_error(y,previsto))])
    saida = d[[CHAVE,"sg_uf","nome_municipio_ibge",ALVO]].copy()
    saida["previsto"] = previsoes["Floresta"]
    saida["residuo"] = saida[ALVO] - saida.previsto
    return saida, pd.DataFrame(metricas,columns=["modelo","R2","MAE","RMSE"]).set_index("modelo")
