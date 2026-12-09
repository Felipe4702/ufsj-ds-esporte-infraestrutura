from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd


UFS_BR = {
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS",
    "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC",
    "SP", "SE", "TO",
}

VARIACOES_MUNICIPIO = {
    ("SP", "EMBU"): "EMBU DAS ARTES",
    ("SP", "MOJI MIRIM"): "MOGI MIRIM",
    ("SP", "MOJI GUACU"): "MOGI GUACU",
    ("MG", "GOIABEIRA"): "GOIABEIRAS",
    ("MG", "ITABIRINHA"): "ITABIRINHA DE MANTENA",
    ("PI", "SANTA FILOMENA"): "SANTA FILOMENA",
    ("TO", "FORTALEZA DO TABOCAO"): "TABOCAO",
    ("RJ", "PARATI"): "PARATY",
    ("BA", "SANTA TERESINHA"): "SANTA TEREZINHA",
    ("RS", "WESTFALIA"): "WESTFALIA",
    ("SC", "PRESIDENTE CASTELO BRANCO"): "PRESIDENTE CASTELLO BRANCO",
}


def normalizar_texto(texto: str) -> str:
    """Remove acentos, padroniza espaços e converte para maiúsculas."""
    if pd.isna(texto):
        return ""
    s = str(texto).strip()
    if "Ã" in s:
        try:
            s = s.encode("latin1").decode("utf-8")
        except Exception:
            pass
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("utf-8")
    s = re.sub(r"[^A-Z0-9\s]", " ", s.upper())
    s = re.sub(r"\s+", " ", s).strip()
    return s


def limpar_moeda_br(serie: pd.Series) -> pd.Series:
    """Converte valores em formato BR ('R$ 1.025,00' / '1.025,00') ou US ('1025.00') em float."""
    s = (
        serie.astype(str)
        .str.replace("R$", "", regex=False)
        .str.replace("\u00a0", " ", regex=False)
        .str.strip()
        .str.extract(r"([-+]?[\d\.,]+)")[0]
        .fillna("")
    )

    def _parse_num(val: str) -> float:
        if not val:
            return np.nan
        tem_virgula = "," in val
        tem_ponto = "." in val
        if tem_virgula and tem_ponto:
            if val.rfind(",") > val.rfind("."):
                limpo = val.replace(".", "").replace(",", ".")
            else:
                limpo = val.replace(",", "")
        elif tem_virgula:
            limpo = val.replace(".", "").replace(",", ".")
        elif tem_ponto:
            partes = val.split(".")
            if len(partes[-1]) == 3 and len(partes) == 2 and len(partes[0]) <= 3:
                limpo = val.replace(".", "")
            else:
                limpo = val
        else:
            limpo = val
        try:
            return float(limpo)
        except ValueError:
            return np.nan

    return s.map(_parse_num)


def _listar_csvs_unicos(pasta: Path) -> list[Path]:
    """Lista arquivos .csv sem duplicação case-insensitive no Windows."""
    unicos = {p.resolve(): p for p in pasta.rglob("*") if p.is_file() and p.suffix.lower() == ".csv"}
    return sorted(unicos.values(), key=lambda p: p.name.lower())


def ler_csv_robusto(
    caminho: Path,
    seps: Iterable[str] = (";", ",", "\t", "|"),
    encodings: Iterable[str] = ("utf-8-sig", "cp1252", "latin1"),
    usecols: list[str] | None = None,
) -> pd.DataFrame:
    """Lê CSV testando separadores e encodings comuns em bases públicas brasileiras."""
    for sep in seps:
        for enc in encodings:
            try:
                kwargs = {"sep": sep, "encoding": enc, "low_memory": False}
                if usecols is not None:
                    cab = pd.read_csv(caminho, sep=sep, encoding=enc, nrows=0)
                    cols_validas = [c for c in cab.columns if c.strip() in set(usecols)]
                    if not cols_validas:
                        continue
                    kwargs["usecols"] = cols_validas
                df = pd.read_csv(caminho, **kwargs)
                if df.shape[1] > 1 or usecols is not None:
                    df.columns = [re.sub(r"\s+", " ", str(c)).strip() for c in df.columns]
                    return df
            except Exception:
                continue
    raise ValueError(f"Falha ao ler o arquivo CSV: {caminho}")


def _criar_mapa_municipios(df_ibge: pd.DataFrame) -> pd.DataFrame:
    """Cria tabela de referência (sg_uf, mun_norm) -> codigo_ibge_7 incluindo variações conhecidas."""
    base = (
        df_ibge[["sg_uf", "mun_norm", "codigo_ibge_7"]]
        .dropna()
        .drop_duplicates(subset=["sg_uf", "mun_norm"])
        .copy()
    )
    base = base[base["mun_norm"] != ""]
    extras: list[dict] = []
    mapa_dict = {(r["sg_uf"], r["mun_norm"]): r["codigo_ibge_7"] for _, r in base.iterrows()}
    for (uf, alias), oficial in VARIACOES_MUNICIPIO.items():
        cod = mapa_dict.get((uf, normalizar_texto(oficial)))
        if cod:
            extras.append({"sg_uf": uf, "mun_norm": normalizar_texto(alias), "codigo_ibge_7": cod})
    if extras:
        base = pd.concat([base, pd.DataFrame(extras)], ignore_index=True).drop_duplicates(
            subset=["sg_uf", "mun_norm"]
        )
    return base


def carregar_ibge_populacao(pasta_ibge: Path) -> pd.DataFrame:
    """Carrega e padroniza planilhas de estimativa populacional do IBGE."""
    frames: list[pd.DataFrame] = []
    arquivos = sorted(
        {p.resolve(): p for p in pasta_ibge.rglob("*") if p.is_file() and p.suffix.lower() in {".xlsx", ".xls"}}.values(),
        key=lambda p: p.name.lower(),
    )

    for arq in arquivos:
        match_ano = re.search(r"(\d{4})", arq.name)
        ano_arq = int(match_ano.group(1)) if match_ano else None

        if arq.suffix.lower() == ".xlsx":
            engine = "openpyxl"
        else:
            try:
                import python_calamine  # noqa: F401
                engine = "calamine"
            except ImportError:
                engine = "xlrd"

        xl = pd.ExcelFile(arq, engine=engine)
        aba_mun = next((a for a in xl.sheet_names if "MUNIC" in normalizar_texto(a)), None)
        if not aba_mun:
            continue

        df = pd.read_excel(arq, sheet_name=aba_mun, engine=engine, header=1)
        df.columns = [re.sub(r"\s+", " ", str(c)).strip() for c in df.columns]

        col_uf = next((c for c in df.columns if c.upper() == "UF"), None)
        col_cod_uf = next((c for c in df.columns if "COD. UF" in c.upper() or "COD_UF" in c.upper()), None)
        col_cod_mun = next((c for c in df.columns if "COD. MUNIC" in c.upper() or "COD_MUN" in c.upper()), None)
        col_nome_mun = next(
            (
                c
                for c in df.columns
                if ("NOME" in normalizar_texto(c) and "MUNIC" in normalizar_texto(c))
                or (normalizar_texto(c).startswith("NOME") and "COD" not in normalizar_texto(c))
            ),
            None,
        )
        col_pop = next((c for c in df.columns if "POPULA" in normalizar_texto(c)), None)

        if not (col_cod_uf and col_cod_mun and col_pop):
            continue

        cod_uf_str = df[col_cod_uf].astype(str).str.extract(r"(\d+)")[0].str.strip().str.zfill(2)
        cod_mun_str = df[col_cod_mun].astype(str).str.extract(r"(\d+)")[0].str.strip().str.zfill(5)
        codigo_ibge_7 = cod_uf_str + cod_mun_str

        nome_serie = (
            df[col_nome_mun].astype(str).str.strip()
            if col_nome_mun is not None
            else pd.Series("", index=df.index)
        )
        nome_serie = nome_serie.where(~nome_serie.str.fullmatch(r"\d+(\.\d+)?"), "")
        pop_val = limpar_moeda_br(df[col_pop])

        temp = pd.DataFrame({
            "codigo_ibge_7": codigo_ibge_7,
            "sg_uf": df[col_uf].astype(str).str.strip().str.upper() if col_uf else "",
            "nome_municipio_ibge": nome_serie,
            "mun_norm": nome_serie.map(normalizar_texto),
            "ano": ano_arq,
            "populacao_estimada": pop_val,
        })
        temp = temp[temp["codigo_ibge_7"].str.fullmatch(r"\d{7}", na=False) & temp["populacao_estimada"].notna()]
        frames.append(temp)

    if not frames:
        raise FileNotFoundError(f"Nenhuma aba municipal válida encontrada em {pasta_ibge}")

    out = pd.concat(frames, ignore_index=True).drop_duplicates(subset=["codigo_ibge_7", "ano"])
    return out


def carregar_censo_escolar(pasta_censo: Path) -> pd.DataFrame:
    """Carrega microdados do Censo Escolar e agrega indicadores por município e ano."""
    cands = sorted(
        {p.resolve(): p for p in pasta_censo.rglob("microdados_ed_basica_*.csv")}.values(),
        key=lambda p: p.name.lower(),
    )
    if not cands:
        raise FileNotFoundError(f"Nenhum arquivo microdados_ed_basica_*.csv encontrado em {pasta_censo}")

    cols_alvo = [
        "NU_ANO_CENSO",
        "SG_UF",
        "CO_MUNICIPIO",
        "NO_MUNICIPIO",
        "TP_DEPENDENCIA",
        "IN_QUADRA_ESPORTES",
        "IN_QUADRA_ESPORTES_COBERTA",
        "IN_QUADRA_ESPORTES_DESCOBERTA",
        "IN_MATERIAL_PED_DESPORTIVA",
    ]

    frames: list[pd.DataFrame] = []
    for arq in cands:
        df = ler_csv_robusto(arq, usecols=cols_alvo)
        df["codigo_ibge_7"] = df["CO_MUNICIPIO"].astype(str).str.extract(r"(\d+)")[0].str.zfill(7)
        df["ano"] = pd.to_numeric(df["NU_ANO_CENSO"], errors="coerce").astype("Int64")
        df["sg_uf"] = df["SG_UF"].astype(str).str.strip().str.upper()

        for col_bin in [
            "IN_QUADRA_ESPORTES",
            "IN_QUADRA_ESPORTES_COBERTA",
            "IN_QUADRA_ESPORTES_DESCOBERTA",
            "IN_MATERIAL_PED_DESPORTIVA",
        ]:
            if col_bin in df.columns:
                df[col_bin] = pd.to_numeric(df[col_bin], errors="coerce")
            else:
                df[col_bin] = np.nan

        df["eh_publica"] = df["TP_DEPENDENCIA"].isin([1, 2, 3]).astype(int) if "TP_DEPENDENCIA" in df.columns else 0

        grp = (
            df.groupby(["codigo_ibge_7", "ano", "sg_uf"], as_index=False)
            .agg(
                total_escolas=("codigo_ibge_7", "count"),
                escolas_publicas=("eh_publica", "sum"),
                escolas_com_quadra=("IN_QUADRA_ESPORTES", "sum"),
                escolas_quadra_coberta=("IN_QUADRA_ESPORTES_COBERTA", "sum"),
                escolas_quadra_descoberta=("IN_QUADRA_ESPORTES_DESCOBERTA", "sum"),
                escolas_material_esportivo=("IN_MATERIAL_PED_DESPORTIVA", "sum"),
            )
        )
        grp["pct_escolas_quadra"] = np.where(
            grp["total_escolas"] > 0, (grp["escolas_com_quadra"] / grp["total_escolas"]) * 100.0, np.nan
        )
        grp["pct_escolas_material_esportivo"] = np.where(
            grp["total_escolas"] > 0,
            (grp["escolas_material_esportivo"] / grp["total_escolas"]) * 100.0,
            np.nan,
        )
        frames.append(grp)

    return pd.concat(frames, ignore_index=True)


def carregar_bolsa_atleta(pasta_ba: Path, mapa_ibge: pd.DataFrame, auditoria: list | None = None) -> pd.DataFrame:
    """Carrega CSVs da folha do Bolsa Atleta, limpa valores e agrega por município e ano."""
    csvs = _listar_csvs_unicos(pasta_ba)
    if not csvs:
        raise FileNotFoundError(f"Nenhum CSV encontrado em {pasta_ba}")

    ref_mun = _criar_mapa_municipios(mapa_ibge)
    cods_validos = set(ref_mun["codigo_ibge_7"].dropna().astype(str))
    mapa_6_para_7 = {c[:6]: c for c in cods_validos}

    frames: list[pd.DataFrame] = []
    for arq in csvs:
        df = ler_csv_robusto(arq)
        col_valor = next((c for c in df.columns if "VALOR" in normalizar_texto(c)), None)
        col_cod = next((c for c in df.columns if "IBGE" in normalizar_texto(c) or "COD_MUN" in normalizar_texto(c)), None)
        col_mun = next((c for c in df.columns if "MUNIC" in normalizar_texto(c) or "CIDADE" in normalizar_texto(c)), None)
        col_uf = next((c for c in df.columns if normalizar_texto(c) in {"UF", "SG_UF", "ESTADO"}), None)
        col_ref = next((c for c in df.columns if "REFER" in normalizar_texto(c) or "COMPET" in normalizar_texto(c)), None)
        col_pag = next((c for c in df.columns if "PAGAMENTO" in normalizar_texto(c) or "DATA" in normalizar_texto(c)), None)
        col_mod = next((c for c in df.columns if "MODAL" in normalizar_texto(c)), None)
        col_cpf = next((c for c in df.columns if "CPF" in normalizar_texto(c) or "ATLETA" in normalizar_texto(c)), None)

        if not col_valor or not (col_mun or col_cod):
            print(f"[Bolsa Atleta] Aviso: colunas essenciais não encontradas em {arq.name}: {list(df.columns)}")
            continue

        raw_uf = df[col_uf].astype(str).str.strip().str.upper() if col_uf else pd.Series("", index=df.index)
        raw_mun = df[col_mun].astype(str).str.strip() if col_mun else pd.Series("", index=df.index)

        # Corrige arquivos onde Municipio e UF vieram invertidos (ex.: PDA202604)
        if col_uf and col_mun:
            prop_mun_eh_uf = raw_mun.str.upper().isin(UFS_BR).mean()
            prop_uf_eh_uf = raw_uf.isin(UFS_BR).mean()
            if prop_mun_eh_uf > 0.5 and prop_uf_eh_uf < 0.2:
                raw_uf, raw_mun = raw_mun.str.upper(), df[col_uf].astype(str).str.strip()

        temp = pd.DataFrame()
        temp["valor_pago"] = limpar_moeda_br(df[col_valor])
        temp["sg_uf"] = raw_uf.str.slice(0, 2)
        temp["mun_norm"] = raw_mun.map(normalizar_texto)
        temp["modalidade"] = df[col_mod].map(normalizar_texto) if col_mod else "NAO INFORMADO"
        temp["id_atleta"] = df[col_cpf].astype(str).str.strip() if col_cpf else ""

        ano_serie = pd.Series(pd.NA, index=temp.index, dtype="Int64")
        if col_ref:
            ext_ref = df[col_ref].astype(str).str.extract(r"\b(20\d{2})\b")[0]
            ano_serie = pd.to_numeric(ext_ref, errors="coerce").astype("Int64")
        if col_pag and ano_serie.isna().any():
            ext_pag = df[col_pag].astype(str).str.extract(r"(20\d{2})")[0]
            ano_serie = ano_serie.fillna(pd.to_numeric(ext_pag, errors="coerce").astype("Int64"))
        match_arq = re.search(r"(20\d{2})", arq.name)
        if match_arq:
            ano_serie = ano_serie.fillna(int(match_arq.group(1)))

        temp["ano"] = ano_serie

        cod_direto = pd.Series(np.nan, index=temp.index, dtype="object")
        if col_cod:
            digs = df[col_cod].astype(str).str.extract(r"(\d+)")[0].fillna("")
            cod_direto = digs.map(
                lambda d: d.zfill(7) if d.zfill(7) in cods_validos else mapa_6_para_7.get(d[:6], np.nan)
            )

        temp = temp.merge(ref_mun, on=["sg_uf", "mun_norm"], how="left", validate="many_to_one")
        temp["codigo_ibge_7"] = temp["codigo_ibge_7"].fillna(cod_direto)

        n_lidas = len(temp)
        n_com_cod = int(temp["codigo_ibge_7"].notna().sum())
        soma_bruta = float(temp["valor_pago"].sum(skipna=True))
        print(
            f"[Bolsa Atleta] {arq.name}: {n_lidas} linhas | {n_com_cod} com código IBGE | "
            f"soma bruta R$ {soma_bruta:,.2f} | anos: {sorted(temp['ano'].dropna().unique().tolist())}"
        )
        if auditoria is not None:
            qualidade = temp["codigo_ibge_7"].notna() & temp["ano"].notna() & temp["valor_pago"].notna()
            auditoria.append({"arquivo": arq.name, "linhas_lidas": n_lidas,
                              "linhas_integradas": int(qualidade.sum()),
                              "sem_codigo": int(temp["codigo_ibge_7"].isna().sum()),
                              "sem_valor": int(temp["valor_pago"].isna().sum()),
                              "valor_bruto_interpretavel": soma_bruta,
                              "valor_integrado": float(temp.loc[qualidade, "valor_pago"].sum()),
                              "valor_fora_do_cruzamento": float(temp.loc[~qualidade, "valor_pago"].sum())})
        frames.append(temp)

    if not frames:
        raise ValueError("Nenhum CSV válido do Bolsa Atleta pôde ser padronizado.")

    base_ba = pd.concat(frames, ignore_index=True)
    base_ba = base_ba[base_ba["codigo_ibge_7"].notna() & base_ba["ano"].notna() & base_ba["valor_pago"].notna()].copy()

    agg = (
        base_ba.groupby(["codigo_ibge_7", "ano", "sg_uf"], as_index=False)
        .agg(
            bolsa_valor_total=("valor_pago", "sum"),
            bolsa_pagamentos_qtd=("valor_pago", "count"),
            bolsa_atletas_unicos=("id_atleta", lambda s: s[s != ""].nunique()),
            bolsa_modalidades_qtd=("modalidade", lambda s: s[s != "NAO INFORMADO"].nunique()),
        )
    )
    print(f"[Bolsa Atleta] Agregado final: {len(agg)} pares município-ano | total R$ {agg['bolsa_valor_total'].sum():,.2f}")
    return agg


def _normalizar_possui_ba(val: str) -> str:
    norm = normalizar_texto(val)
    if norm in {"SIM", "S", "1", "TRUE", "YES"}:
        return "SIM"
    if norm in {"NAO", "N", "0", "FALSE", "NO"}:
        return "NAO"
    return "NAO INFORMADO" if not norm else norm


def carregar_paar_consolidado(pasta_paar: Path, mapa_ibge: pd.DataFrame | None = None) -> pd.DataFrame:
    """Consolida os CSVs mensais do PAAR, ignora arquivos duplicados e padroniza campos."""
    csvs = _listar_csvs_unicos(pasta_paar)
    nomes_set = {p.name.lower() for p in csvs}
    csvs_filtrados: list[Path] = []
    for p in csvs:
        sem_copia = re.sub(r"\s*\(\d+\)(?=\.[^.]+$)", "", p.name).lower()
        if " (" in p.name and sem_copia in nomes_set:
            continue
        csvs_filtrados.append(p)

    if not csvs_filtrados:
        raise FileNotFoundError(f"Nenhum CSV do PAAR encontrado em {pasta_paar}")

    ref_mun = _criar_mapa_municipios(mapa_ibge) if mapa_ibge is not None else None

    frames: list[pd.DataFrame] = []
    for arq in csvs_filtrados:
        df = ler_csv_robusto(arq)
        col_sexo = next((c for c in df.columns if normalizar_texto(c) == "SEXO"), None)
        col_uf = next((c for c in df.columns if normalizar_texto(c) in {"UF", "ESTADO"}), None)
        col_cid = next((c for c in df.columns if normalizar_texto(c) in {"CIDADE", "MUNICIPIO"}), None)
        col_forca = next((c for c in df.columns if "FORCA" in normalizar_texto(c)), None)
        col_grad = next((c for c in df.columns if "GRAD" in normalizar_texto(c)), None)
        col_mod = next((c for c in df.columns if "MODAL" in normalizar_texto(c)), None)
        col_ba = next((c for c in df.columns if "BOLSA ATLETA" in normalizar_texto(c)), None)
        col_paar = next((c for c in df.columns if normalizar_texto(c) == "PAAR"), None)

        match_ano = re.search(r"(20\d{2})", arq.name)
        ano_arq = int(match_ano.group(1)) if match_ano else pd.NA

        temp = pd.DataFrame({
            "arquivo_origem": arq.name,
            "ano_competencia": ano_arq,
            "sexo": df[col_sexo].map(normalizar_texto).replace("", "NAO INFORMADO") if col_sexo else "NAO INFORMADO",
            "sg_uf": df[col_uf].astype(str).str.strip().str.upper().str.slice(0, 2) if col_uf else "",
            "cidade": df[col_cid].astype(str).str.strip() if col_cid else "",
            "mun_norm": df[col_cid].map(normalizar_texto) if col_cid else "",
            "forca": df[col_forca].map(normalizar_texto).replace("", "NAO INFORMADO") if col_forca else "NAO INFORMADO",
            "graduacao": df[col_grad].map(normalizar_texto).replace("", "NAO INFORMADO") if col_grad else "NAO INFORMADO",
            "modalidade": df[col_mod].map(normalizar_texto).replace("", "NAO INFORMADO") if col_mod else "NAO INFORMADO",
            "possui_bolsa_atleta": df[col_ba].map(_normalizar_possui_ba) if col_ba else "NAO INFORMADO",
            "indicador_paar": df[col_paar].map(normalizar_texto).replace("", "SIM") if col_paar else "SIM",
        })
        temp.loc[temp["sg_uf"].isin(["", "NA", "NO"]), "sg_uf"] = pd.NA

        if ref_mun is not None:
            temp = temp.merge(ref_mun, on=["sg_uf", "mun_norm"], how="left", validate="many_to_one")
        else:
            temp["codigo_ibge_7"] = pd.NA

        frames.append(temp)

    consolidado = pd.concat(frames, ignore_index=True).drop_duplicates()
    return consolidado


def construir_base_integrada(
    pasta_raw: Path = Path("data/raw"),
    pasta_processada: Path = Path("data/processed"),
) -> pd.DataFrame:
    """Integra IBGE, Censo Escolar e Bolsa Atleta por município e ano e salva em data/processed/."""
    pasta_processada.mkdir(parents=True, exist_ok=True)

    df_ibge = carregar_ibge_populacao(pasta_raw / "ibge")
    df_censo = carregar_censo_escolar(pasta_raw / "censo_escolar")
    auditoria = []
    df_ba = carregar_bolsa_atleta(pasta_raw / "bolsa_atleta", df_ibge, auditoria)
    pd.DataFrame(auditoria).to_csv(pasta_processada / "auditoria_bolsa.csv", index=False)

    anos_base = sorted(
        set(df_censo["ano"].dropna().astype(int).tolist())
        | set(df_ba["ano"].dropna().astype(int).tolist())
    )
    municipios_ref = (
        df_ibge[["codigo_ibge_7", "sg_uf"]]
        .dropna()
        .drop_duplicates(subset=["codigo_ibge_7"])
        .copy()
    )
    grade = (
        municipios_ref.assign(key=1)
        .merge(pd.DataFrame({"ano": anos_base, "key": 1}), on="key")
        .drop(columns=["key"])
    )

    df = grade.merge(df_censo.drop(columns=["sg_uf"], errors="ignore"), on=["codigo_ibge_7", "ano"], how="left", validate="one_to_one")
    df = df.merge(
        df_ibge[["codigo_ibge_7", "ano", "nome_municipio_ibge", "populacao_estimada"]],
        on=["codigo_ibge_7", "ano"],
        how="left",
        validate="one_to_one",
    )

    # Ausências do Censo e do IBGE permanecem ausentes no ano de referência.
    df = df.merge(
        df_ba.drop(columns=["sg_uf"], errors="ignore"),
        on=["codigo_ibge_7", "ano"],
        how="left",
        validate="one_to_one",
    )

    for col_ba in ["bolsa_valor_total", "bolsa_pagamentos_qtd", "bolsa_atletas_unicos", "bolsa_modalidades_qtd"]:
        df[col_ba] = pd.to_numeric(df[col_ba], errors="coerce").fillna(0.0).astype(float)

    df["bolsa_valor_per_100k_hab"] = np.where(
        df["populacao_estimada"] > 0,
        (df["bolsa_valor_total"] / df["populacao_estimada"]) * 100_000.0,
        np.nan,
    )
    df["bolsa_pagamentos_per_100k_hab"] = np.where(
        df["populacao_estimada"] > 0,
        (df["bolsa_pagamentos_qtd"] / df["populacao_estimada"]) * 100_000.0,
        np.nan,
    )

    # A ausência de uma folha anual difere de um município sem repasse identificado.
    sem_folhas = ~df["ano"].isin(df_ba["ano"].unique())
    df.loc[sem_folhas, [c for c in df if c.startswith("bolsa_")]] = np.nan

    saida_parquet = pasta_processada / "base_municipal_integrada.parquet"
    saida_csv = pasta_processada / "base_municipal_integrada.csv"
    df.to_parquet(saida_parquet, index=False)
    df.to_csv(saida_csv, index=False, sep=";", encoding="utf-8-sig")

    if (pasta_raw / "paar").exists():
        df_paar = carregar_paar_consolidado(pasta_raw / "paar", df_ibge)
        df_paar.to_parquet(pasta_processada / "paar_consolidado.parquet", index=False)
        df_paar.to_csv(pasta_processada / "paar_consolidado.csv", index=False, sep=";", encoding="utf-8-sig")

    return df


if __name__ == "__main__":
    base = construir_base_integrada()
    print(f"Base integrada gerada com {base.shape[0]} linhas e {base.shape[1]} colunas.")