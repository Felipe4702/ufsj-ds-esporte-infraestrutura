"""Renderiza o mesmo painel no Streamlit e na edição web estática."""
import json
from pathlib import Path

import numpy as np
from .analise import ALVO, CHAVE, PASTA, RAIZ, ler_recorte, ler_tabela

UFS = dict(zip("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split(),
               "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split()))


def gerar_html():
    d, paar = ler_recorte()
    prev = ler_tabela(PASTA, "previsoes_2025")
    # Uma previsão por município; nunca remover cidades silenciosamente.
    if set(d[CHAVE]) != set(prev[CHAVE]) or not prev[CHAVE].is_unique:
        raise ValueError("Previsões incompatíveis com o cadastro. Execute src.atualizar_painel.")
    d = d.merge(prev[[CHAVE, ALVO, "previsto"]].rename(columns={ALVO: "taxa_modelo"}),
                on=CHAVE, how="left", validate="one_to_one")
    if not np.isfinite(d.previsto).all() or not np.allclose(d[ALVO], d.taxa_modelo, rtol=1e-9, atol=1e-6):
        raise ValueError("Previsões ausentes ou desatualizadas. Execute src.atualizar_painel.")
    d = d.rename(columns={"nome_municipio_ibge":"nome","sg_uf":"uf","populacao_estimada":"pop",
                           "bolsa_valor_total":"valor","pct_escolas_quadra":"quadra",
                           "bolsa_pagamentos_qtd":"pag","bolsa_valor_per_100k_hab":"taxa"})
    cols = ["nome","uf","pop","valor","quadra","pag","taxa","previsto","faixa"]
    geografia = json.loads((RAIZ/"data/geo/ufs.geojson").read_text())
    caminhos = {}
    for feature in geografia["features"]:
        geom = feature["geometry"]
        poligonos = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        anel_svg = []
        for pol in poligonos:
            for anel in pol:
                pts = [f"{(lon+74)*10:.1f},{(6-lat)*10:.1f}" for lon,lat in anel]
                anel_svg.append("M"+"L".join(pts)+"Z")
        caminhos[UFS[str(feature["properties"]["codarea"])]] = "".join(anel_svg)
    registros = paar[["sg_uf","modalidade","codigo_ibge_7","arquivo_origem"]].copy()
    registros.columns = ["uf","modalidade","codigo","folha"]
    cols.append(CHAVE)
    dados = '{"municipios":'+d[cols].to_json(orient="records", force_ascii=False)+',"paar":'+registros.to_json(orient="records",force_ascii=False)+',"mapa":'+json.dumps(caminhos)+'}'
    template = (RAIZ/"dashboard/painel.html").read_text(encoding="utf-8")
    return template.replace("__DADOS__", dados.replace("</",r"<\/"))


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("destino",type=Path)
    destino=p.parse_args().destino
    destino.write_text(gerar_html(),encoding="utf-8")
