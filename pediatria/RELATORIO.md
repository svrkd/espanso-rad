# Validação das medidas pediátricas (2026-12-24)

Não há calculadora pediátrica de referência na lista de sites liberados, então cada curva foi validada contra o que o próprio artigo imprime:

1. **Transcrição**: `validacao/conferir_transcricao.py` compara as tabelas de `medidas.py` com o XML de acesso aberto (Europe PMC) de Obrycki 2022 e Waelti 2021. Resultado: idêntica.
2. **Cálculo**: `validacao/gerar_casos.py` gera 1.205 casos sintéticos (sem dados de pacientes), com o esperado tirado direto da tabela ou da equação impressa: cada centil publicado de cada grupo e valores 0,01 cm dentro e fora dos centis extremos (rim e fígado/baço), e sete centis mais ±0,02 DP em volta de P2,5/P97,5 a cada meio ano (testículo). `validacao/comparar.py` resume.

| Medida | Curva | Casos | Erro médio (pp) | Erro máximo (pp) | Trocas de lado nos cortes | Veredito |
|---|---|--:|--:|--:|--:|---|
| Rim | obrycki2022 | 342 | 0,0000 | 0,0000 | 0 | confiável com ressalva |
| Fígado | waelti2021 | 228 | — (só faixa) | — | 0 | confiável com ressalva |
| Baço | waelti2021 | 228 | — (só faixa) | — | 0 | confiável com ressalva |
| Testículo | liu2021 | 407 | 0,0004 | 0,0040 | 0 | não usar como padrão |
| Resíduo vesical | iccs2016 | testes unitários (bordas 30/31 ml, 21/22%, 20/21 ml) | — | — | 0 | confiável |

## Ressalvas

**Rim.** Tabela por ano completo: uma criança de 1 mês e outra de 11 meses usam a mesma linha (P50 60,1 mm nos meninos). Percentil entre centis é interpolado linearmente no escore z, escolha do script; nos centis publicados o resultado é exato. A altura prediz melhor que a idade (r² maior, segundo os autores), daí a nota de estatura no laudo.

**Fígado e baço.** Grupos de 22 a 54 crianças, com P5/P95 empíricos: os limites oscilam entre grupos vizinhos (P95 hepático 14,8 cm aos 8–9 anos e 13,6 cm aos 9–10). O script não suaviza; perto da troca de grupo, o mesmo valor pode mudar de lado.

**Testículo (Liu 2021).** A equação reproduz o resumo com erro numérico desprezível, mas se afasta da própria Tabela 1 do artigo: a média observada de cada faixa etária, que numa distribuição log-normal deveria cair perto do P55–P60, cai entre P27 (7–8 e 17–18 anos) e P79 (12–13 anos) da equação. Na prática, um testículo pré-puberal normal aos 8 anos sairia perto do P27, e um normal aos 12 anos perto do P79. Fica disponível só com `--curva testiculo=liu2021`; o padrão é Joustra 2015, pendente do PDF.

| Idade (anos) | Mediana da equação (cm³, 0,71) | Média da Tabela 1 (cm³) | Percentil da média na equação |
|---|--:|--:|--:|
| 0–1 | 0,44 | 0,44 | P49 |
| 4–5 | 0,55 | 0,64 | P65 |
| 7–8 | 0,93 | 0,78 | P33 |
| 8–9 | 1,16 | 0,89 | P27 |
| 12–13 | 3,47 | 5,07 | P79 |
| 17–18 | 17,28 | 13,47 | P29 |

**Bexiga.** O limite de resíduo vem de crianças taiwanesas com fluxo em sino e volume urinado > 50 ml; a ICCS pede validação em outras populações.
