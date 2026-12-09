"""Valida a edição consolidada entregue; não comprova a cobertura das folhas brutas."""
import json
import re

import numpy as np
from . import analise as a
from .painel import gerar_html


def main():
    d, paar = a.ler_recorte()
    assert d[a.CHAVE].is_unique and len(d) == 5571
    assert d.sg_uf.nunique() == 27 and d.com_repasse.sum() == 884
    assert np.isclose(d.bolsa_valor_total.sum(), 95717307.56, rtol=0, atol=.01)
    assert d.bolsa_pagamentos_qtd.sum() == 46707
    assert d.pct_escolas_quadra.isna().sum() == 1
    assert len(paar) == 384 and paar.sg_uf.notna().sum() == 186
    assert paar.uf_invalida.sum() == 8
    assert paar.sg_uf.isna().sum() == 198
    assert paar.sg_uf.dropna().isin(a.UFS_BR).all()
    assert a.por_faixa(d).municipios.sum() == 5570
    assert a.por_uf(d).index[0] == 'DF'
    assert a.por_uf(d).reais.idxmax() == 'SP'
    corr = a.correlacoes(d)
    assert np.isclose(corr.iloc[0].rho, .169253, atol=1e-6)
    assert np.isclose(corr.iloc[1].rho, .039082, atol=1e-6)
    h, p, efeito = a.diferencas_ufs(d)
    assert np.isclose(h, 303.1894, atol=.001)
    prev, metricas = a.prever(d)
    salvo = a.ler_tabela(a.PASTA, 'previsoes_2025')
    ver = prev.merge(salvo[[a.CHAVE, 'previsto']], on=a.CHAVE, validate='one_to_one', suffixes=('_novo','_salvo'))
    assert len(ver) == len(d)
    assert np.allclose(ver.previsto_novo, ver.previsto_salvo, rtol=1e-7, atol=1e-5)
    assert np.isclose(metricas.loc['Floresta','R2'], .015679, atol=1e-6)
    assert metricas.loc['Mediana do treino','MAE'] < metricas.loc['Floresta','MAE']
    html = gerar_html()
    dados = json.loads(re.search(r'<script type="application/json" id="dados">(.*?)</script>',html,re.S)[1])
    assert len(dados['municipios']) == len(d) and len(dados['mapa']) == 27
    assert len(dados['paar']) == len(paar)
    assert np.isclose(sum(r['valor'] for r in dados['municipios']),d.bolsa_valor_total.sum())
    print(metricas.round(3))
    print('OK: chaves, cobertura, totais, correlações, Kruskal–Wallis, previsões e dados do painel.')


if __name__ == '__main__':
    main()
