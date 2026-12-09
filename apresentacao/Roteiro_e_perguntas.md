# Roteiro — 16 minutos

Divisão sugerida: Bryan (slides 1 a 6, 9 min); Cassiuscray (slides 7 a 12, 7 min). Ajustar entre os integrantes.

| Slide | Tempo | Assunto |
|---|---:|---|
| 1. Tema | 0:30 | Contexto e objetivo. |
| 2. Fontes | 1:30 | Quatro fontes, referências temporais e unidades. |
| 3. Integração | 1:30 | Limpeza, agregação e código IBGE; PAAR separado. |
| 4. EDA | 1:30 | Escala, zeros, mediana, assimetria e normalidade. |
| 5. Pergunta 1 | 2:00 | Faixas de quadra, denominadores e Spearman. |
| 6. Pergunta 2 | 2:00 | Volume versus taxa; Kruskal–Wallis e efeito. |
| 7. PAAR | 1:00 | 186 com UF válida; 190 ausentes e 8 inválidos. Registros não são pessoas únicas. |
| 8. Pergunta 3 | 1:30 | Variáveis, Random Forest, cinco partições. |
| 9. Resultados do modelo | 1:00 | R², MAE e RMSE; comparação com média e mediana. |
| 10. Resíduos | 1:00 | Atalanta e Mirim Doce; interpretação cautelosa. |
| 11. Dashboard | 2:00 | Brasil, MG, São João del Rei, abas e filtros. |
| 12. Conclusão | 0:30 | Retomar as respostas e as limitações. |
| **Total** | **16:00** | |

## Perguntas que a professora pode fazer

**Por que 2025?** É o recorte principal com dados das fontes escolhidas; os valores representam folhas disponíveis, não o total anual comprovado. A infraestrutura escolar é explicitamente de 2024.

**Por que por 100 mil habitantes?** Para comparar territórios com populações diferentes. A taxa pode ficar alta em municípios pequenos mesmo com poucos pagamentos.

**Como integraram os dados?** Normalização de UF e município, uso do código IBGE, agregação de escola e pagamento e junção por município. A etapa analítica usa uma linha por município. O PAAR permanece separado.

**Por que Spearman e Kruskal–Wallis?** A distribuição é assimétrica e tem muitos zeros. Os testes baseados em postos evitam exigir normalidade, mas não eliminam limitações de dependência espacial. O teste global não identifica pares de UFs.

**Por que um R² tão baixo?** O perfil escolar, populacional e estadual explica pouco da variação dos valores registrados; a avaliação fora do treino e as referências simples dão uma comparação realista. O R² antigo foi calculado em outra escala e recorte, portanto não é diretamente comparável.

**O resíduo indica que o município deveria receber mais?** Não. Resíduo é observado menos previsto. Com um modelo pouco preciso, é apenas uma pista para investigar.

**Quantas pessoas receberam o Bolsa Atleta?** Não podemos inferir pessoas únicas das 46.707 linhas: são lançamentos. No PAAR, 384 são registros consolidados, não necessariamente atletas diferentes.

**Todos os dados brutos foram auditados?** Não. Os agregados foram conferidos; faltam os arquivos originais para conciliar competências e perdas antes da integração.

**O dashboard treina o modelo quando muda o filtro?** Não. As previsões fora do treino estão salvas; os filtros selecionam municípios e recalculam os indicadores/erros do recorte.

**O painel online está publicado?** O endereço está no README. Verificar em janela anônima; se necessário, usar o HTML offline na demonstração.
