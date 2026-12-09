# Revisão final — versão candidata

Base: ZIP do SIGAA do Drive, correspondente ao conteúdo consultado da main (f6f4bfa). Nenhuma mudança no repositório original: a API recusou a criação de branch (403).

## Alterações

- Notebook principal: explicação da integração, tabela de qualidade calculada, normalidade de Shapiro e D'Agostino, dois rankings por UF, comparação de erros com baselines, esclarecimento de validação e limitações do reprocessamento. Todas as 21 células foram executadas com os CSVs equivalentes.
- `src/analise.py`: leitura centralizada dos agregados com fallback CSV quando não há motor Parquet; códigos como identificadores; validação de cobertura, chaves, população e percentuais.
- `src/painel.py`: junção validada com as previsões, sem remover municípios silenciosamente; rejeita previsões ausentes e taxas divergentes. CSV de previsões gerado a partir do mesmo algoritmo e comparado com os números do painel original (diferença máxima da ordem de 10^-10).
- `dashboard/painel.html`: limpeza de filtros, clique no estado alterna seleção, códigos PAAR normalizados, indicação de escala recalculada, explicação do modelo fixo.
- `src/validar_entrega.py`: valida a edição consolidada (totais, métricas, previsões e conteúdo do painel), com `python -m src.validar_entrega`.
- `src/atualizar_painel.py`: exporta também as previsões em CSV ao atualizar a versão oficial em Parquet.
- README, notebook HTML e painel offline atualizados; apresentação passou de nove para dez slides, com as três perguntas explícitas. PDF dos slides regenerado, todos os slides inspecionados visualmente. Roteiro e perguntas possíveis incluídos.
- Relatório técnico original mantido: seus resultados, fontes, interpretações e capturas continuam representando a análise; as capturas não mostram o novo botão de limpeza de filtros.

## Testes realizados

- Notebook: todas as 21 células, sem erros (Python 3.13.5, pandas 2.2.3, sklearn 1.8.0, scipy 1.17.0; CSV, sem PyArrow). O ambiente recomendado do projeto continua Python 3.12.
- Validador: 5.571 municípios únicos, 27 UFs, 884 com repasse, R$ 95.717.307,56, 46.707 lançamentos; 384 PAAR, 194 com UF; Spearman, Kruskal–Wallis e métricas do Random Forest conferidos.
- Chromium headless com conteúdo HTML carregado localmente: mapa 27 UFs, clique em MG, busca São João del Rei sem acento, quatro abas, busca sem resultados, faixa 0–25%, reset e alternância da UF; nenhuma exceção JavaScript.
- Apresentação: conferência visual das dez páginas exportadas. ZIP contém README, notebook, código, relatório, slides e versão offline.

## Limites e pendências antes da entrega definitiva

- Arquivos brutos ausentes: competências mensais e perdas anteriores à consolidação permanecem sem confirmação. Não foram alteradas as bases originais nem o integrador de dados brutos.
- Não foi possível instalar as dependências de Streamlit/PyArrow nem validar a instalação limpa no Python 3.12 neste ambiente. A rota Parquet e o servidor Streamlit precisam de teste local com requirements.txt; a alternativa CSV e o HTML foram executados.
- O link público não pôde ser acessado pela ferramenta de consulta. Testar em janela anônima, publicar a revisão se for o caso e confirmar acesso externo. O relatório e os slides ainda apontam para o endereço existente.
- Não foi possível criar branch no GitHub; não existe commit nem PR desta revisão. O patch separado pode ser aplicado em branch local sobre a main original, sem incluir arquivos auxiliares de distribuição (HTML offline e HTML do notebook).
