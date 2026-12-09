# Infraestrutura escolar e distribuição do Bolsa Atleta no Brasil

Trabalho final de Tecnologias para Data Science · UFSJ. Bryan Luiz Veloso da Silva e Cassiuscray Felipe dos Santos.

- [Dashboard público](https://ufsj-atlas-fomento-esportivo.cuddlyhost256.chatgpt.site/)
- [Repositório de origem](https://github.com/bryan5719/ufsj-ds-esporte-infraestrutura)
- [Notebook executado](notebooks/01_exploracao_e_analise.ipynb)
- [Relatório técnico](relatorio/Relatorio_final.pdf) e [apresentação com notas de fala](apresentacao/Apresentacao_final.pptx)

## O recorte

Uma linha por município. Cruzamos o Censo Escolar de 2024, a população estimada pelo IBGE em 2025 e os repasses das folhas disponíveis de 2025. Descrevemos separadamente os registros consolidados do Programa de Atletas de Alto Rendimento (PAAR) de março e julho de 2025. As competências mensais não foram preservadas no agregado do Bolsa; os valores representam o recorte disponível, e a comparação anual de crescimento exigiria meses equivalentes.

| Pergunta | Resultado |
|---|---|
| A infraestrutura escolar acompanha o alcance do fomento? | Associação fraca entre quadra e repasse por 100 mil habitantes (Spearman 0,169); entre contemplados, 0,039. |
| Como o repasse e o PAAR se distribuem por UF? | SP concentra R$ 36,13 milhões e o DF lidera em taxa (R$ 103.825 por 100 mil). No PAAR, 194 de 384 registros têm UF informada. |
| Quanto o perfil municipal permite prever? | Floresta aleatória, cinco partições municipais e alvo em escala monetária: R² = 0,016, MAE = R$ 15.163 e RMSE = R$ 57.017 por 100 mil. A referência da mediana tem MAE menor. |

## Executar a versão entregue

Extraia o ZIP e abra o terminal no diretório que contém este README. O ambiente foi validado com Python 3.12. No PowerShell:

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
~~~

Para abrir o notebook (selecione **Restart Kernel and Run All** para recalcular a análise):

~~~powershell
.\.venv\Scripts\python -m jupyterlab notebooks/01_exploracao_e_analise.ipynb
~~~

Em outro sistema, os mesmos comandos funcionam com o executável Python do ambiente local. Para usar o painel sem instalar Python, abra a versão pública ou o arquivo painel_offline.html do ZIP. O aplicativo Streamlit e o HTML offline são gerados a partir de dashboard/painel.html com os mesmos dados e filtros. A publicação online precisa ser atualizada e verificada separadamente após qualquer revisão.

## Validação rápida

Na raiz do projeto, execute `python -m src.validar_entrega` para verificar a versão consolidada, as métricas e a correspondência entre o painel e as previsões. O script usa os dados da entrega; não baixa dados pessoais nem necessita de internet. Os CSVs equivalentes permitem validar os agregados e executar o notebook sem PyArrow; para reprocessar e exportar Parquet, instale as dependências completas.

A versão offline é gerada com `python -m src.atualizar_painel painel_offline.html`. Para testar sem depender do deploy, abra esse HTML diretamente e navegue por Território, Infraestrutura, Modelo e Municípios. O botão **Limpar filtros** restaura o Brasil inteiro.

## Dados e reprodução

- data/processed contém os agregados históricos em Parquet e CSV usados pelo grupo. Os zeros históricos dos anos sem folhas e os preenchimentos escolares do painel legado estão documentados na seção 1 do notebook. src/analise.py seleciona explicitamente 2024 para escola e 2025 para população e fomento.
- src/data_loader.py contém a ingestão original revisada. Para a rota opcional de reconstrução, distribua os brutos em data/raw/censo_escolar (CSV escolar extraído), ibge (XLS/XLSX), bolsa_atleta (CSV mensais) e paar (CSV). Ative REPROCESSAR_BRUTOS na seção 1. A reconstrução usa uma pasta separada e produz auditoria_bolsa.csv com linhas e valores por arquivo, além dos agregados. Os brutos não estão no repositório.
- src/stats.py calcula descritiva, forma, outliers IQR e normalidade. src/analise.py calcula correlações, taxas por UF, teste global e previsões fora do treino. O notebook refaz o modelo, e o painel carrega previsões pré-calculadas para abrir rapidamente.
- Para atualizar previsões e a edição offline, execute na raiz: `python -m src.atualizar_painel painel_offline.html`. A malha simplificada das UFs está em data/geo, dispensando conexão com serviços cartográficos durante a apresentação.

### Fontes

[Censo Escolar/INEP](https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar) · [IBGE/Estimativas](https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao.html) · [Ministério do Esporte](https://www.gov.br/esporte/pt-br/acesso-a-informacao/dados-abertos) · [Ministério da Defesa](https://www.gov.br/defesa/pt-br/acesso-a-informacao/dados-abertos) · [Malha estadual/IBGE](https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo%2Bjson&qualidade=minima&intrarregiao=UF).
