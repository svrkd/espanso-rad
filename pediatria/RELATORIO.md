# Validação das medidas pediátricas (2026-12-24, com os PDFs e o suplemento de Joustra enviados)

Não há calculadora pediátrica de referência na lista de sites liberados, então cada curva foi validada contra o que o próprio artigo imprime:

1. **Transcrição**: `validacao/conferir_transcricao.py` compara as tabelas de `medidas.py` com o XML de acesso aberto (Europe PMC) de Obrycki 2022 e Waelti 2021: idêntica. Zimmermann 2004 (7 linhas) e Herter 2002 (13 linhas) foram conferidas contra o texto extraído dos PDFs enviados: idênticas. Rosenberg 1991 e Cohen 1993 são PDFs escaneados: tabelas lidas da imagem em 250 dpi. Obrycki 2023 (Tabelas 1 e 3), Hirtz 2024 (Tabela 4) e Joustra 2015 (Tabela S1, 185 linhas) foram extraídos por script do texto dos PDFs e do .doc do suplemento e gerados direto no código, depois conferidos de novo contra a extração: idênticos. Os PDFs não entram no repositório.
2. **Cálculo**: `validacao/gerar_casos.py` gera 2.338 casos sintéticos (sem dados de pacientes), com o esperado tirado direto da tabela ou da equação impressa: cada centil publicado de cada grupo e valores 0,01 cm dentro e fora dos centis extremos (rim e fígado/baço), e sete centis mais ±0,02 DP em volta de P2,5/P97,5 a cada meio ano (testículo). Para Obrycki 2023 o esperado é o centil impresso, que não passa pela fórmula LMS: o erro mede ao mesmo tempo a transcrição de L, M e S e o arredondamento de 0,1 mm da tabela. `validacao/comparar.py` resume.

| Medida | Curva | Casos | Erro médio (pp) | Erro máximo (pp) | Trocas de lado nos cortes | Veredito |
|---|---|--:|--:|--:|--:|---|
| Rim | obrycki2023 (padrão) | 528 | 0,0652 | 0,3559 | 0 | confiável com ressalva |
| Rim | obrycki2022 | 342 | 0,0000 | 0,0000 | 0 | confiável com ressalva |
| Fígado | waelti2021 | 228 | — (só faixa) | — | 0 | confiável com ressalva |
| Baço | waelti2021 | 228 | — (só faixa) | — | 0 | confiável com ressalva |
| Tireoide | hirtz2024 (padrão) | 216 | 0,0000 | 0,0000 | 0 | confiável com ressalva |
| Tireoide | zimmermann2004 | 56 | 0,0000 | 0,0000 | 0 | confiável com ressalva |
| Testículo | joustra2015 (padrão) | 333 | 0,0001 | 0,0002 | 0 | confiável com ressalva |
| Testículo | liu2021 | 407 | 0,0004 | 0,0040 | 0 | não usar como padrão |
| Baço | rosenberg1991 | testes unitários (limite e limite + 0,01 cm em cada grupo; sexo aos 15–20 anos) | — | — | 0 | confiável com ressalva |
| Parede vesical | jequier1987 | testes unitários (3,0/3,1 mm cheia; 5,0/5,1 mm vazia) | — | — | 0 | confiável |
| Útero, ovários | herter2002, cohen1993 | testes unitários | — | — | — | só referência |
| Resíduo vesical | iccs2016 | testes unitários (bordas 30/31 ml, 21/22%, 20/21 ml) | — | — | 0 | confiável |

## Ressalvas

**Rim (Obrycki 2023, padrão).** L, M e S por faixa, sem interpolar entre faixas: o percentil salta na virada do ano (ou do mês, no primeiro ano). No primeiro ano o script usa a Tabela 3, mensal e com os sexos juntos, em vez da linha "<1" da Tabela 1, que separa os sexos mas junta o ano inteiro. A curva foi feita com a média dos dois rins; o script avalia cada rim e, com os dois medidos, também a média, que é o uso do artigo. Os centis extremos impressos (P2,5 e P97,5) caem a até 0,36 pp do centil pelo LMS por causa do arredondamento: em 51 das 124 bordas, o valor impresso exato sai como P2,4 ou P97,6 e vira alteração; esses casos ficam sem lado esperado na validação, e as bordas a ±0,1 mm do corte pelo LMS não trocam de lado. A altura prediz melhor que a idade, daí a nota de estatura no laudo.

**Rim (Obrycki 2022, alternativa).** Tabela por ano completo: uma criança de 1 mês e outra de 11 meses usam a mesma linha (P50 60,1 mm nos meninos). Percentil entre centis é interpolado linearmente no escore z, escolha do script; nos centis publicados o resultado é exato.

**Fígado e baço.** Grupos de 22 a 54 crianças, com P5/P95 empíricos: os limites oscilam entre grupos vizinhos (P95 hepático 14,8 cm aos 8–9 anos e 13,6 cm aos 9–10). O script não suaviza; perto da troca de grupo, o mesmo valor pode mudar de lado.

**Testículo (Liu 2021).** A equação reproduz o resumo com erro numérico desprezível, mas se afasta da própria Tabela 1 do artigo: a média observada de cada faixa etária, que numa distribuição log-normal deveria cair perto do P55–P60, cai entre P27 (7–8 e 17–18 anos) e P79 (12–13 anos) da equação. Na prática, um testículo pré-puberal normal aos 8 anos sairia perto do P27, e um normal aos 12 anos perto do P79. Fica disponível só com `--curva testiculo=liu2021`; o padrão é Joustra 2015.

| Idade (anos) | Mediana da equação (cm³, 0,71) | Média da Tabela 1 (cm³) | Percentil da média na equação |
|---|--:|--:|--:|
| 0–1 | 0,44 | 0,44 | P49 |
| 4–5 | 0,55 | 0,64 | P65 |
| 7–8 | 0,93 | 0,78 | P33 |
| 8–9 | 1,16 | 0,89 | P27 |
| 12–13 | 3,47 | 5,07 | P79 |
| 17–18 | 17,28 | 13,47 | P29 |

**Tireoide (KiGGS, padrão).** A Tabela 4 traz P3 a P97 por idade com uma casa decimal: abaixo do P10 a resolução do percentil é grosseira (aos 6 anos, P3 1,0 e P10 1,3 mL), mas o corte que importa é o P97. Cada linha parece ser a curva na idade exata (a tabela tem linha para 18 anos e a amostra vai até 17,98), por isso o script interpola entre linhas; se as linhas fossem anos completos, a diferença seria de no máximo meio ano de curva (confiança moderada nessa leitura). Só o aumento vira conclusão. O P97 do KiGGS fica 20% a 43% acima do da OMS na mesma idade (6 anos: 3,6 contra 2,9 mL nos meninos; 12 anos: 8,6 contra 6,0), diferença que os próprios autores mostram na Figura 4: o mesmo volume pode ser bócio pela OMS e normal pelo KiGGS. Volume sem o istmo.

Por isso, sem `--curva`, o script calcula as duas: volume acima do P97 da OMS e abaixo do P97 do KiGGS sai como "aumentado pela referência da OMS, porém normal pela referência mais recente (KiGGS)" (pedido do usuário, 2026-12-24).

**Tireoide (OMS, alternativa).** Entre o P50 e o P97 publicados, o percentil sai do modelo log-normal que os próprios autores usaram para gerar a tabela; nos dois centis publicados o resultado é exato. Linha por ano completo, 6 a 12 anos.

**Baço (Rosenberg).** Só o limite superior sugerido vira alteração. Grupos pequenos (12 a 39 crianças).

**Útero e ovários.** Séries de 3 a 18 meninas por idade; o script mostra a média, o DP e a mediana da idade e nunca transforma isso em conclusão.

**Testículo (Joustra, padrão).** A fórmula reproduz a Tabela S1 com erro numérico desprezível, e a mediana aos 11,6 anos (1,36 mL) bate com o texto do artigo (1,4 mL na idade em que o orquidômetro marca 4 mL). A curva foi feita com a média dos dois testículos; o script avalia cada testículo (uso clínico) e, com os dois medidos, também a média (desenho do estudo). O volume da curva é π/6 × três eixos (0,5236); o laudo mostra o volume pelo fator 0,52 das máscaras, diferença de 0,7%. Holandeses de 0,6 a 19 anos; abaixo de 0,6 ano, erro (a tabela começa ali). O corte P2,5/P97,5 é escolha do script; o artigo desenha ±2 DP (P2,3/P97,7).

**Bexiga.** O limite de resíduo vem de crianças taiwanesas com fluxo em sino e volume urinado > 50 ml; a ICCS pede validação em outras populações.
