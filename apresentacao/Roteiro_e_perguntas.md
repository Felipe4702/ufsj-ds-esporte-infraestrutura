# Roteiro da apresentação — aproximadamente 16 minutos

Sugestão de divisão (ajustem entre vocês): Bryan, slides 1–5; Cassiuscray, slides 6–10. Troquem as partes se preferirem. Os números abaixo descrevem exclusivamente as folhas disponíveis de 2025, a infraestrutura de 2024 e a população de 2025.

| Slide | Tempo | Fala sugerida |
|---|---:|---|
| 1 — Tema | 0:30 | Investigamos se a infraestrutura esportiva escolar acompanha o fomento e como os repasses identificados se distribuem pelo Brasil. Não estamos medindo o efeito causal das quadras. |
| 2 — Perguntas | 1:00 | Apresentem as três perguntas: infraestrutura e alcance, distribuição territorial e PAAR, e capacidade de previsão municipal. |
| 3 — Fontes | 2:00 | INEP fornece infraestrutura; IBGE, código e população; Ministério do Esporte, pagamentos; Defesa, registros PAAR. Agregamos as escolas e os pagamentos por município e mantemos o PAAR separado para não duplicar valores. |
| 4 — Cobertura | 1:30 | São 5.571 municípios, 46.707 lançamentos e R$ 95,72 milhões integrados. 884 apresentam repasse positivo. Anos sem folhas identificadas não significam que o programa não pagou. Os indicadores escolares vêm de 2024. |
| 5 — Infraestrutura | 2:00 | Mostrem os denominadores das faixas e a queda na última faixa. Spearman 0,169 indica associação fraca. Entre contemplados cai para 0,039, p=0,246; não é evidência de associação com quadra nesse grupo ao nível de 5%. A medida usa todas as redes de ensino. |
| 6 — Território | 2:00 | SP lidera em reais; DF em reais por 100 mil. A taxa estadual divide soma dos repasses pela soma da população. Kruskal–Wallis: H=303,19, p≈4,86×10⁻⁴⁹, efeito≈0,05; mostra heterogeneidade global, não quais estados diferem. |
| 7 — PAAR | 1:00 | 384 registros, 194 com UF, 190 sem UF; entre localizáveis, SP tem 74 e RJ 45. Registros não são necessariamente atletas únicos. |
| 8 — Modelo | 2:00 | Random Forest de 180 árvores, 5 partições, previsões fora do treino e duas referências simples. R²≈0,016; RMSE R$ 57.017, melhoria de apenas 0,79% sobre média; mediana tem MAE menor. O modelo não sustenta previsão forte nem diagnóstico causal. |
| 9 — Demonstração | 3:00 | Abrir painel offline se a página pública falhar. Mostrar Brasil; clicar MG; pesquisar Sao Joao del Rei; mostrar 9 lançamentos, R$ 11.275 e taxa ≈R$ 11.935/100 mil. Alternar as quatro abas e limpar filtros. Explicar que as previsões são pré-calculadas. |
| 10 — Conclusão | 1:00 | Associação fraca, distribuição desigual e capacidade preditiva limitada. Reconhecer cobertura parcial e indicar conciliação mensal e novas variáveis como trabalho futuro. |
| **Total** | **16:00** | |

## Perguntas que a professora pode fazer

**Por que 2025?** É o recorte principal com dados das fontes escolhidas; os valores representam folhas disponíveis, não o total anual comprovado. A infraestrutura escolar é explicitamente de 2024.

**Por que por 100 mil habitantes?** Para comparar territórios com populações diferentes. A taxa pode ficar alta em municípios pequenos mesmo com poucos pagamentos.

**Como integraram os dados?** Normalização de UF e município, uso do código IBGE, agregação de escola e pagamento e junção por município. A etapa analítica usa uma linha por município. O PAAR permanece separado.

**Por que Spearman e Kruskal–Wallis?** A distribuição é assimétrica e tem muitos zeros. Os testes baseados em postos evitam exigir normalidade, mas não eliminam limitações de dependência espacial. O teste global não identifica pares de UFs.

**Por que um R² tão baixo?** O perfil escolar, populacional e estadual explica pouco da variação dos valores registrados; a avaliação fora do treino e as referências simples dão uma comparação realista. O R² antigo foi calculado em outra escala e recorte, portanto não é diretamente comparável.

**O resíduo indica que o município deveria receber mais?** Não. Resíduo é observado menos previsto. Com um modelo pouco preciso, é apenas uma pista para investigar.

**Quantas pessoas receberam o Bolsa Atleta?** Não podemos inferir pessoas únicas das 46.707 linhas: são lançamentos. No PAAR, 384 são registros consolidados, não necessariamente atletas diferentes.

**Todos os dados brutos foram auditados?** Não. Os agregados foram conferidos; faltam os arquivos originais para conciliar competências e perdas antes da integração. O código de reprocessamento está disponível, mas não foi validado com os brutos nesta revisão.

**O dashboard treina o modelo quando muda o filtro?** Não. As previsões fora do treino estão salvas; os filtros selecionam municípios e recalculam os indicadores/erros do recorte.

**O painel online está publicado?** O README traz um endereço, mas a revisão não confirmou o acesso externo. Demonstrem o HTML offline se necessário e verifiquem o endereço em janela anônima antes da entrega.
