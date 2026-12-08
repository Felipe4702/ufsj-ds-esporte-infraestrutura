from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


COLUNAS_NUMERICAS_PADRAO = [
    "populacao_estimada",
    "total_escolas",
    "escolas_publicas",
    "escolas_com_quadra",
    "escolas_quadra_coberta",
    "escolas_quadra_descoberta",
    "escolas_material_esportivo",
    "pct_escolas_quadra",
    "pct_escolas_material_esportivo",
    "ano",
]

COLUNAS_CATEGORICAS_PADRAO = [
    "sg_uf",
]


def construir_pipeline_rf(
    colunas_numericas: list[str],
    colunas_categoricas: list[str],
    n_estimators: int = 200,
    random_state: int = 42,
) -> Pipeline:
    """Cria pipeline Scikit-Learn com pré-processamento e RandomForestRegressor."""
    transformador_num = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    transformador_cat = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessador = ColumnTransformer(
        transformers=[
            ("num", transformador_num, colunas_numericas),
            ("cat", transformador_cat, colunas_categoricas),
        ],
        remainder="drop",
    )

    modelo = RandomForestRegressor(
        n_estimators=n_estimators,
        max_depth=14,
        min_samples_leaf=5,
        random_state=random_state,
        n_jobs=-1,
    )

    return Pipeline(
        steps=[
            ("preprocessador", preprocessador),
            ("modelo", modelo),
        ]
    )


def treinar_e_avaliar_modelo(
    df: pd.DataFrame,
    alvo: str = "bolsa_valor_per_100k_hab",
    usar_log_alvo: bool = True,
    colunas_numericas: Iterable[str] = COLUNAS_NUMERICAS_PADRAO,
    colunas_categoricas: Iterable[str] = COLUNAS_CATEGORICAS_PADRAO,
    test_size: float = 0.2,
    random_state: int = 42,
) -> dict:
    """Treina o modelo, calcula métricas de teste/CV, importância de features e resíduos."""
    if alvo not in df.columns:
        raise ValueError(f"Coluna alvo '{alvo}' não encontrada no DataFrame.")

    num_cols = [c for c in colunas_numericas if c in df.columns]
    cat_cols = [c for c in colunas_categoricas if c in df.columns]
    features = num_cols + cat_cols

    base = df.copy()
    base[alvo] = pd.to_numeric(base[alvo], errors="coerce")
    base = base.dropna(subset=[alvo]).copy()

    # Evita valores negativos caso existam; aplica log1p para reduzir assimetria extrema do alvo
    y_bruto = base[alvo].clip(lower=0.0)
    y_treino_alvo = np.log1p(y_bruto) if usar_log_alvo else y_bruto

    X = base[features]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_treino_alvo, test_size=test_size, random_state=random_state
    )

    pipeline = construir_pipeline_rf(num_cols, cat_cols, random_state=random_state)
    pipeline.fit(X_train, y_train)

    y_pred_test = pipeline.predict(X_test)
    r2 = float(r2_score(y_test, y_pred_test))
    mae = float(mean_absolute_error(y_test, y_pred_test))
    rmse = float(np.sqrt(mean_squared_error(y_test, y_pred_test)))

    cv = KFold(n_splits=5, shuffle=True, random_state=random_state)
    cv_scores = cross_val_score(pipeline, X, y_treino_alvo, cv=cv, scoring="r2", n_jobs=-1)

    # Nomes das features após OneHotEncoder
    prep = pipeline.named_steps["preprocessador"]
    nomes_num = num_cols
    nomes_cat: list[str] = []
    if cat_cols:
        ohe = prep.named_transformers_["cat"].named_steps["onehot"]
        nomes_cat = list(ohe.get_feature_names_out(cat_cols))
    nomes_features = nomes_num + nomes_cat

    importancias = pipeline.named_steps["modelo"].feature_importances_
    df_importancias = (
        pd.DataFrame({"feature": nomes_features, "importancia": importancias})
        .sort_values("importancia", ascending=False)
        .reset_index(drop=True)
    )

    # Previsão e resíduo em todo o conjunto válido para identificar anomalias/outliers
    y_pred_total = pipeline.predict(X)
    df_residuos = base[
        [c for c in ["codigo_ibge_7", "ano", "sg_uf", "nome_municipio_ibge", "populacao_estimada", alvo] if c in base.columns]
    ].copy()
    df_residuos["y_real_modelado"] = y_treino_alvo.to_numpy()
    df_residuos["y_previsto_modelado"] = y_pred_total
    df_residuos["residuo"] = df_residuos["y_real_modelado"] - df_residuos["y_previsto_modelado"]

    if usar_log_alvo:
        df_residuos["previsto_escala_original"] = np.expm1(np.clip(y_pred_total, a_min=0.0, a_max=None))
    else:
        df_residuos["previsto_escala_original"] = y_pred_total

    top_positivos = df_residuos.sort_values("residuo", ascending=False).head(10).reset_index(drop=True)
    top_negativos = df_residuos.sort_values("residuo", ascending=True).head(10).reset_index(drop=True)

    return {
        "pipeline": pipeline,
        "alvo": alvo,
        "usar_log_alvo": usar_log_alvo,
        "metricas_teste": {
            "r2": r2,
            "mae": mae,
            "rmse": rmse,
            "cv_r2_media": float(np.mean(cv_scores)),
            "cv_r2_dp": float(np.std(cv_scores)),
            "n_linhas": int(len(base)),
            "n_features_codificadas": int(len(nomes_features)),
        },
        "importancias": df_importancias,
        "residuos": df_residuos,
        "top_acima_esperado": top_positivos,
        "top_abaixo_esperado": top_negativos,
    }