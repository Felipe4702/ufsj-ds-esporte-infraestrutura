# Infraestrutura escolar e distribuição do Bolsa Atleta no Brasil

Trabalho final da disciplina Ferramentas para Data Science — UFSJ.

Autores: Bryan Luiz Veloso da Silva e Cassiuscray Felipe dos Santos.

## Objetivo

Analisar a relação entre infraestrutura esportiva escolar e os repasses do Bolsa Atleta, comparar a distribuição territorial dos pagamentos e avaliar a capacidade de previsão do perfil municipal.

A análise usa o Censo Escolar de 2024, as estimativas populacionais do IBGE de 2025 e as folhas disponíveis do Bolsa Atleta de 2025. O PAAR (março e julho de 2025) é analisado separadamente. São 5.571 municípios e R$ 95.717.307,56 em repasses integrados. Os valores não representam necessariamente o ano completo.

## Links

- [Repositório](https://github.com/bryan5719/ufsj-ds-esporte-infraestrutura)
- [Dashboard público](https://ufsj-atlas-fomento-esportivo.cuddlyhost256.chatgpt.site/)
- [Notebook de análise](notebooks/01_exploracao_e_analise.ipynb)
- [Relatório técnico](relatorio/Relatorio_final.pdf)
- [Apresentação](apresentacao/Apresentacao_final.pdf)

## Como executar

Clone o repositório ou extraia o ZIP. Na raiz do projeto, usando PowerShell e Python 3.12:

```powershell
git clone https://github.com/bryan5719/ufsj-ds-esporte-infraestrutura.git
cd ufsj-ds-esporte-infraestrutura
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
```

Se estiver usando o ZIP, ignore os comandos `git clone` e `cd`. Para abrir o notebook e executar a análise:

```powershell
.\.venv\Scripts\python -m jupyterlab notebooks/01_exploracao_e_analise.ipynb
```

O notebook lê os dados consolidados e recalcula os gráficos e o modelo. Para conferir os totais, testes e previsões, execute:

```powershell
.\.venv\Scripts\python -m src.validar_entrega
```

O notebook e o validador também foram executados em Python 3.13.5 usando os CSVs. A instalação completa em Python 3.12 com Streamlit e PyArrow deve ser conferida no ambiente de apresentação.

## Organização

- `data/processed/`: bases consolidadas e previsões em CSV e Parquet.
- `data/geo/`: malha simplificada das UFs do IBGE.
- `notebooks/`: inventário de coleta e análise exploratória, estatística e preditiva.
- `src/data_loader.py`: carga e integração dos dados originais.
- `src/analise.py` e `src/stats.py`: indicadores, testes estatísticos e Random Forest.
- `app.py`, `src/painel.py` e `dashboard/painel.html`: dashboard.
- `relatorio/` e `apresentacao/`: documentação e slides.

## Dados originais

Os brutos não estão no repositório. Para reconstruir os agregados, coloque os arquivos em `data/raw/censo_escolar`, `data/raw/ibge`, `data/raw/bolsa_atleta` e `data/raw/paar`. Ative `REPROCESSAR_BRUTOS` no notebook principal. A saída será gravada em `data/reprocessado`, com auditoria dos pagamentos por arquivo. A conferência das competências mensais e das perdas antes da consolidação depende desses arquivos.

A versão offline do painel pode ser gerada com `python -m src.painel painel_offline.html`, utilizando as previsões salvas. Para recalcular as previsões, use `python -m src.atualizar_painel painel_offline.html`. A publicação web é uma etapa separada.

## Fontes

- [INEP — Censo Escolar](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar)
- [IBGE — Estimativas populacionais](https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao.html)
- [Ministério do Esporte — Dados abertos](https://www.gov.br/esporte/pt-br/acesso-a-informacao/dados-abertos)
- [Ministério da Defesa — Dados abertos](https://www.gov.br/defesa/pt-br/acesso-a-informacao/dados-abertos)
- [IBGE — Malhas geográficas](https://servicodados.ibge.gov.br/api/docs/malhas?versao=3)
