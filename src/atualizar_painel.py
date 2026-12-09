"""Atualiza as previsões validadas e exporta o painel sem dependências de rede."""
import argparse
from pathlib import Path
from .analise import PASTA, ler_recorte, prever
from .painel import gerar_html

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    dados, _ = ler_recorte()
    previsoes, metricas = prever(dados)
    previsoes.to_parquet(PASTA / "previsoes_2025.parquet", index=False)
    previsoes.to_csv(PASTA / "previsoes_2025.csv", index=False, sep=";", encoding="utf-8-sig")
    args.destino.write_text(gerar_html(), encoding="utf-8")
    print(metricas.round(3))
