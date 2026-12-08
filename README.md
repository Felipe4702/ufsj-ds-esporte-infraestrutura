# 🏅 Acesso ao Esporte e Infraestrutura Escolar no Brasil

Projeto desenvolvido para a disciplina **Tecnologias para Data Science (UFSJ — 2026/2)** com o objetivo de investigar a relação entre infraestrutura esportiva escolar, contexto demográfico/regional e acesso a políticas públicas de fomento esportivo (**Bolsa Atleta** e **PAAR**).

## Perguntas de Pesquisa

1. **Infraestrutura escolar vs. apoio esportivo:** Municípios com maior proporção de escolas com quadra esportiva e material desportivo apresentam maior acesso per capita ao Bolsa Atleta?
2. **Disparidades regionais (UFs) e alto rendimento:** Existem diferenças estatisticamente significativas entre as Unidades Federativas no repasse per capita do Bolsa Atleta e na distribuição do PAAR?
3. **Modelagem preditiva e anomalias:** Até que ponto variáveis demográficas, escolares e estaduais explicam o apoio esportivo municipal per capita, e quais municípios se destacam como outliers positivos ou negativos?

## Arquitetura do Projeto

```text
esporte-infraestrutura/
├── app.py                             # Dashboard interativo em Streamlit
├── notebooks/
│   └── 01_exploracao_e_analise.ipynb  # Pipeline didático: EDA, testes estatísticos e ML
├── src/
│   ├── data_loader.py                 # Ingestão, limpeza e integração (IBGE + Censo + Bolsa Atleta + PAAR)
│   ├── stats.py                       # Estatística descritiva, normalidade, correlações e Kruskal-Wallis
│   └── modeling.py                    # RandomForestRegressor, validação cruzada e análise de resíduos
├── data/
│   ├── raw/                           # Dados brutos locais (ignorados no Git pelo tamanho >100 MB)
│   └── processed/                     # Bases consolidadas prontas para análise e dashboard (.parquet/.csv)
├── requirements.txt
└── README.md
```

## Principais Resultados

* **Base consolidada:** 22.284 registros município-ano cobrindo os 5.571 municípios brasileiros e 27 UFs (2023–2026), somando R$ 230.005.745,68 em pagamentos consolidados do Bolsa Atleta (1.965 pares município-ano contemplados) e 3.096 registros consolidados do PAAR.
* **Infraestrutura vs. Bolsa Atleta:** Correlação positiva, porém fraca ($\rho \approx 0{,}10$ a $0{,}12$, $p < 0{,}001$), indicando que infraestrutura escolar ajuda, mas não determina isoladamente o acesso ao fomento de alto rendimento.
* **Desigualdade entre UFs:** O teste de Kruskal-Wallis confirma forte heterogeneidade estadual ($H = 544{,}47$, $p < 10^{-97}$), com liderança de DF, SP, SC e RJ na taxa agregada por 100 mil habitantes.
* **Modelo Preditivo:** `RandomForestRegressor` alcançou $R^2 \approx 0{,}54$ na validação cruzada, destacando `ano`, `populacao_estimada` e indicadores de material/quadra escolar como principais preditores.

## Como Executar

### 1. Clonar o repositório e acessar a pasta do projeto

```bash
git clone [https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git](https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git)
cd esporte-infraestrutura
```

### 2. Instalar dependências

Crie e ative um ambiente virtual (opcional, recomendado) e instale as bibliotecas listadas em `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 3. Executar o Dashboard Interativo

Com os dados processados já disponíveis em `data/processed/`, inicie a aplicação Streamlit:

```bash
streamlit run app.py
```

### 4. Executar o Notebook de Exploração e Análise

Para acompanhar passo a passo a exploração de dados, os testes estatísticos e o treinamento do modelo:

```bash
jupyter notebook notebooks/01_exploracao_e_analise.ipynb
```

### 5. Reprocessar os dados brutos (opcional)

Os arquivos tratados já estão versionados em `data/processed/` (`base_municipal_integrada.parquet` e `paar_consolidado.parquet`). Caso queira reprocessar tudo do zero a partir das bases brutas (INEP Censo Escolar, IBGE Estimativas Populacionais, Bolsa Atleta e PAAR), posicione os arquivos em `data/raw/` e rode:

```bash
python src/data_loader.py
```# 🏅 Acesso ao Esporte e Infraestrutura Escolar no Brasil

Projeto desenvolvido para a disciplina **Tecnologias para Data Science (UFSJ — 2026/2)** com o objetivo de investigar a relação entre infraestrutura esportiva escolar, contexto demográfico/regional e acesso a políticas públicas de fomento esportivo (**Bolsa Atleta** e **PAAR**).

## Perguntas de Pesquisa

1. **Infraestrutura escolar vs. apoio esportivo:** Municípios com maior proporção de escolas com quadra esportiva e material desportivo apresentam maior acesso per capita ao Bolsa Atleta?
2. **Disparidades regionais (UFs) e alto rendimento:** Existem diferenças estatisticamente significativas entre as Unidades Federativas no repasse per capita do Bolsa Atleta e na distribuição do PAAR?
3. **Modelagem preditiva e anomalias:** Até que ponto variáveis demográficas, escolares e estaduais explicam o apoio esportivo municipal per capita, e quais municípios se destacam como outliers positivos ou negativos?

## Arquitetura do Projeto

```text
esporte-infraestrutura/
├── app.py                             # Dashboard interativo em Streamlit
├── notebooks/
│   └── 01_exploracao_e_analise.ipynb  # Pipeline didático: EDA, testes estatísticos e ML
├── src/
│   ├── data_loader.py                 # Ingestão, limpeza e integração (IBGE + Censo + Bolsa Atleta + PAAR)
│   ├── stats.py                       # Estatística descritiva, normalidade, correlações e Kruskal-Wallis
│   └── modeling.py                    # RandomForestRegressor, validação cruzada e análise de resíduos
├── data/
│   ├── raw/                           # Dados brutos locais (ignorados no Git pelo tamanho >100 MB)
│   └── processed/                     # Bases consolidadas prontas para análise e dashboard (.parquet/.csv)
├── requirements.txt
└── README.md
```

## Principais Resultados

* **Base consolidada:** 22.284 registros município-ano cobrindo os 5.571 municípios brasileiros e 27 UFs (2023–2026), somando R$ 230.005.745,68 em pagamentos consolidados do Bolsa Atleta (1.965 pares município-ano contemplados) e 3.096 registros consolidados do PAAR.
* **Infraestrutura vs. Bolsa Atleta:** Correlação positiva, porém fraca ($\rho \approx 0{,}10$ a $0{,}12$, $p < 0{,}001$), indicando que infraestrutura escolar ajuda, mas não determina isoladamente o acesso ao fomento de alto rendimento.
* **Desigualdade entre UFs:** O teste de Kruskal-Wallis confirma forte heterogeneidade estadual ($H = 544{,}47$, $p < 10^{-97}$), com liderança de DF, SP, SC e RJ na taxa agregada por 100 mil habitantes.
* **Modelo Preditivo:** `RandomForestRegressor` alcançou $R^2 \approx 0{,}54$ na validação cruzada, destacando `ano`, `populacao_estimada` e indicadores de material/quadra escolar como principais preditores.

## Como Executar

### 1. Clonar o repositório e acessar a pasta do projeto

```bash
git clone [https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git](https://github.com/SEU-USUARIO/SEU-REPOSITORIO.git)
cd esporte-infraestrutura
```

### 2. Instalar dependências

Crie e ative um ambiente virtual (opcional, recomendado) e instale as bibliotecas listadas em `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 3. Executar o Dashboard Interativo

Com os dados processados já disponíveis em `data/processed/`, inicie a aplicação Streamlit:

```bash
streamlit run app.py
```

### 4. Executar o Notebook de Exploração e Análise

Para acompanhar passo a passo a exploração de dados, os testes estatísticos e o treinamento do modelo:

```bash
jupyter notebook notebooks/01_exploracao_e_analise.ipynb
```

### 5. Reprocessar os dados brutos (opcional)

Os arquivos tratados já estão versionados em `data/processed/` (`base_municipal_integrada.parquet` e `paar_consolidado.parquet`). Caso queira reprocessar tudo do zero a partir das bases brutas (INEP Censo Escolar, IBGE Estimativas Populacionais, Bolsa Atleta e PAAR), posicione os arquivos em `data/raw/` e rode:

```bash
python src/data_loader.py
```