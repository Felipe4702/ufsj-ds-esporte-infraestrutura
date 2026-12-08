from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd
from scipy import stats


def resumo_descritivo(df: pd.DataFrame, colunas: Iterable[str]) -> pd.DataFrame:
    """Calcula métricas descritivas completas (tendência, dispersão, forma e outliers IQR)."""
    linhas: list[dict] = []

    for col in colunas:
        if col not in df.columns:
            continue
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if s.empty:
            continue

        q1 = float(np.percentile(s, 25))
        q3 = float(np.percentile(s, 75))
        iqr = q3 - q1
        limite_inf = q1 - 1.5 * iqr
        limite_sup = q3 + 1.5 * iqr
        n_outliers = int(((s < limite_inf) | (s > limite_sup)).sum())

        linhas.append({
            "variavel": col,
            "n": int(s.count()),
            "media": float(s.mean()),
            "mediana": float(s.median()),
            "desvio_padrao": float(s.std(ddof=1)) if len(s) > 1 else 0.0,
            "iqr": float(iqr),
            "minimo": float(s.min()),
            "maximo": float(s.max()),
            "assimetria_skew": float(stats.skew(s, bias=False)) if len(s) > 2 else np.nan,
            "curtose_excess": float(stats.kurtosis(s, fisher=True, bias=False)) if len(s) > 3 else np.nan,
            "outliers_iqr": n_outliers,
            "pct_outliers_iqr": float((n_outliers / len(s)) * 100.0),
        })

    return pd.DataFrame(linhas)


def testar_normalidade(df: pd.DataFrame, colunas: Iterable[str], max_amostra: int = 5000) -> pd.DataFrame:
    """Aplica teste de Shapiro-Wilk (em amostra se n > max_amostra) e normaltest."""
    resultados: list[dict] = []

    for col in colunas:
        if col not in df.columns:
            continue
        s = pd.to_numeric(df[col], errors="coerce").dropna()
        if len(s) < 8:
            continue

        sub = s.sample(n=min(len(s), max_amostra), random_state=42)
        sw_stat, sw_p = stats.shapiro(sub)

        if len(s) >= 20:
            k2_stat, k2_p = stats.normaltest(s)
        else:
            k2_stat, k2_p = np.nan, np.nan

        resultados.append({
            "variavel": col,
            "n_testado_shapiro": int(len(sub)),
            "shapiro_stat": float(sw_stat),
            "shapiro_p_valor": float(sw_p),
            "normal_shapiro_alpha_0_05": bool(sw_p > 0.05),
            "dagostino_k2_stat": float(k2_stat) if pd.notna(k2_stat) else np.nan,
            "dagostino_k2_p_valor": float(k2_p) if pd.notna(k2_p) else np.nan,
        })

    return pd.DataFrame(resultados)


def testar_correlacoes(df: pd.DataFrame, pares: list[tuple[str, str]]) -> pd.DataFrame:
    """Calcula correlações de Pearson e Spearman para pares de variáveis numéricas."""
    linhas: list[dict] = []

    for col_x, col_y in pares:
        if col_x not in df.columns or col_y not in df.columns:
            continue
        sub = df[[col_x, col_y]].apply(pd.to_numeric, errors="coerce").dropna()
        if len(sub) < 3:
            continue

        x = sub[col_x]
        y = sub[col_y]
        r_pear, p_pear = stats.pearsonr(x, y)
        rho_spear, p_spear = stats.spearmanr(x, y)

        linhas.append({
            "variavel_x": col_x,
            "variavel_y": col_y,
            "n": int(len(sub)),
            "pearson_r": float(r_pear),
            "pearson_p": float(p_pear),
            "spearman_rho": float(rho_spear),
            "spearman_p": float(p_spear),
        })

    return pd.DataFrame(linhas)


def testar_diferenca_grupos(df: pd.DataFrame, coluna_grupo: str, coluna_valor: str) -> dict:
    """Compara distribuição de uma variável numérica entre grupos usando Kruskal-Wallis."""
    if coluna_grupo not in df.columns or coluna_valor not in df.columns:
        return {}

    sub = df[[coluna_grupo, coluna_valor]].copy()
    sub[coluna_valor] = pd.to_numeric(sub[coluna_valor], errors="coerce")
    sub = sub.dropna(subset=[coluna_grupo, coluna_valor])

    grupos = [g[coluna_valor].to_numpy() for _, g in sub.groupby(coluna_grupo) if len(g) > 0]
    if len(grupos) < 2:
        return {"n_grupos": len(grupos), "kruskal_stat": np.nan, "kruskal_p": np.nan}

    stat_kw, p_kw = stats.kruskal(*grupos)
    return {
        "coluna_grupo": coluna_grupo,
        "coluna_valor": coluna_valor,
        "n_grupos": int(len(grupos)),
        "n_observacoes": int(len(sub)),
        "kruskal_stat": float(stat_kw),
        "kruskal_p": float(p_kw),
        "diferenca_significativa_alpha_0_05": bool(p_kw < 0.05),
    }