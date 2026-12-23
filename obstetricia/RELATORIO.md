# Relatório de validação, 2026-12-23

Script: `percentis.py`. Comparação automatizada com o Fetalmed (calculadoras Barcelona Doppler e Biometria Fetal) e com a calculadora de Doppler do Fetal Medicine Barcelona (calc.fetalmedicinebarcelona.org), em ritmo baixo (≥ 1,5 s por caso, uma página por vez), sem dados de pacientes: todos os casos são sintéticos, gerados por `validacao/gerar_casos.py` e `validacao/gerar_bio.py`, concentrados perto dos cortes P3, P5, P10, P90, P95 e P97 e espalhados por toda a faixa de IG de cada curva.

Critério de aceite: diferença máxima de 1 ponto percentual e nenhuma troca de lado nos cortes P3/P5/P10/P90/P95/P97. Os sites mostram percentil inteiro, então parte de toda diferença é arredondamento deles (até 0,5 pp). Quando o site mostra só "<3" ou ">97", o caso conta como concordante se o script cai do mesmo lado. Nenhum coeficiente foi ajustado para fechar com os sites.

Casos em `validacao/casos_validacao.csv` (896 linhas) e `validacao/casos_validacao_mom.csv` (40 linhas); resumo em `validacao/resumo.json`; reprodução: `python3 validacao/comparar.py <saida> <fetalmed_doppler.json> <barcelona_doppler.json> <fetalmed_biometria.json>`, com os coletores de `validacao/coleta/`.

## Resultado por medida

| Medida | Curva | Site | Casos | Erro médio (pp) | Erro máximo (pp) | Trocas de lado | Veredito |
|---|---|---|--:|--:|--:|--:|---|
| DBP | Hadlock 1984 | Fetalmed | 39 | 0,27 | 0,5 | 0 | confiável |
| DBP | Snijders 1994 | Fetalmed | 39 | 0,25 | 0,5 | 0 | confiável |
| DBP | INTERGROWTH 2014 | Fetalmed | 39 | 0,25 | 0,5 | 0 | confiável |
| CC | Hadlock 1984 | Fetalmed | 39 | 0,23 | 0,5 | 0 | confiável |
| CC | Snijders 1994 | Fetalmed | 39 | 0,23 | 0,5 | 1* | confiável |
| CC | INTERGROWTH 2014 | Fetalmed | 39 | 0,23 | 0,5 | 0 | confiável |
| CA | Hadlock 1984 | Fetalmed | 39 | 0,21 | 0,5 | 0 | confiável com ressalva |
| CA | Snijders 1994 | Fetalmed | 39 | 0,18 | 0,5 | 0 | confiável |
| CA | INTERGROWTH 2014 | Fetalmed | 39 | 0,21 | 0,5 | 0 | confiável |
| CF | Hadlock 1984 | Fetalmed | 39 | 0,21 | 0,5 | 0 | confiável |
| CF | Snijders 1994 | Fetalmed | 39 | 0,22 | 0,5 | 0 | confiável |
| CF | INTERGROWTH 2014 | Fetalmed | 39 | 0,24 | 0,5 | 0 | confiável |
| Peso (Hadlock 1985) e percentil | Hadlock 1991 | Fetalmed | 84 | 0,18 | 0,5 | 1* | confiável com ressalva |
| IP AU | Arduini 1990 | Fetalmed | 43 | 0,09 | 1,0 | 0 | confiável |
| IP AU | Arduini 1990 | Barcelona | 43 | 0,11 | 0,8 | 0 | confiável |
| IP ACM | Baschat 2003 | Fetalmed | 43 | 0,09 | 0,4 | 0 | confiável com ressalva |
| IP ACM | Baschat 2003 | Barcelona | 43 | 0,09 | 0,4 | 0 | confiável com ressalva |
| RCP | Baschat 2003 | Fetalmed | 43 | 0,53 | 1,2 | 7 | confiável com ressalva |
| RCP | Baschat 2003 | Barcelona | 43 | 0,43 | 1,8 | 6 | confiável com ressalva |
| IP médio uterinas | Gómez 2008 | Fetalmed | 43 | 0,18 | 0,5 | 0 | confiável |
| IP médio uterinas | Gómez 2008 | Barcelona | 43 | 0,19 | 0,5 | 0 | confiável |
| PVS ACM (MoM) | Mari 2000, equação | Barcelona | 40 | ver abaixo | 0,01 MoM | 1 | confiável com ressalva |

\* Troca só de arredondamento: o escore z do script e o do site coincidem até a 3ª casa (CC Snijders 33s3d: z 1,251 × 1,25, percentil 89,5 × 89; peso 34s4d, 1.962 g: percentil 4,5 × 4). Não é divergência de curva.

Na biometria o Fetalmed também mostra o escore z com duas casas: a diferença máxima de z foi 0,005 em todas as curvas, e o peso estimado em gramas (Hadlock 1985, DBP+CC+CA+CF) foi idêntico nos 84 casos.

## Divergências explicadas

**IP ACM e RCP (Baschat 2003).** O artigo publica a média por regressão e só o DP observado em cada semana (Tabela 1, 6 a 25 fetos por semana). Usado bruto, esse DP oscila tanto que o script divergia dos sites em até 15 pp. Deduzindo média e DP a partir dos percentis dos sites, a média é a do artigo e o DP é uma parábola de mínimos quadrados sobre os DPs da Tabela 1; o script faz o mesmo cálculo sobre a tabela do artigo, e a ACM fecha em ≤ 0,4 pp. A ressalva: esse DP suavizado é uma construção dos sites, não um número publicado. A versão bruta continua disponível como `baschat2003bruto`.

Na RCP, o DP que os sites usam fica 3% a 6% acima dessa parábola entre 30 e 37 semanas (testei parábola ponderada pelo número de casos e polinômios de grau 3 e 4: nenhum reproduz). Não copiei a regra deles, porque não sai da Tabela 1. Efeito: até 1,8 pp de diferença e 13 trocas de lado, todas em casos gerados para cair a menos de 1,2 pp de um corte (por exemplo, RCP 1,51 a 31s4d: script P9,0, Barcelona P10). Na prática, perto do P5 e do P10 o script tende a classificar como abaixo do corte um caso que os sites mostram no limite.

**IP AU (Arduini 1990).** O artigo dá só P5/P50/P95 por semana. Os sites interpolam por dia, e o script também. O erro de 1,0 pp é um caso exatamente na mediana (0,99 a 32s0d: script P50, Fetalmed P49), sem efeito em corte.

**PVS ACM (Mari 2000).** O Barcelona fecha com a equação do texto, e^(2,31 + 0,046·IG), com diferença ≤ 0,01 MoM (arredondamento). Por decisão do usuário, a equação é o padrão do script (`mari2000eq`); a mediana pela Tabela 3 do artigo fica 0,6% a 1,6% acima da equação (MoM até 0,02 menor) e segue disponível como `mari2000`. A troca de lado em 1,5 MoM é um caso no limite exato (85,2 cm/s a 37s4d: equação 1,502, Barcelona "1,50 Normal"), sinal de que o site usa "> 1,5" ou arredonda antes de comparar.

**CA de Hadlock 1984.** A equação do rodapé do artigo fica 0,08 a 0,17 cm abaixo da própria Tabela III. Fetalmed usa a equação, como o script; concordância total com o site, mas não com a tabela impressa.

**Peso (Hadlock 1991).** O texto diz DP de 12,7%; a Tabela 1 do artigo implica cerca de 13,3%. Script e Fetalmed usam 12,7%.

## Casos de referência do pedido

| Caso | Script | Site | Situação |
|---|---|---|---|
| 39s4d, IP AU 0,84 | P40,7 | P41 | concorda |
| 39s4d, IP ACM 1,24 | P30,1 | P30 | concorda |
| 39s4d, RCP 1,48 | P17,2 | P18 | concorda (0,8 pp) |
| 38s0d, IP AU 0,77 | P31,9 | P32 | concorda |
| 38s0d, IP ACM 1,91 | P86,8 | P87 | concorda |
| 38s0d, RCP 2,48 | P88,5 | P88 | concorda |
| 38s0d, CC 35,3 cm | P93,1 (Hadlock 1984) | Fetalmed P93 | o P94 informado não se confirma no site |
| 38s0d, peso 3.530 g | P76,2 | P76 | concorda |

## Medidas sem site de comparação

Fetalmed e Barcelona não calculam úmero, rádio, ulna, tíbia, fíbula, cerebelo, cisterna magna, átrio, diâmetros orbitários, osso nasal nem líquido amniótico. Essas curvas foram validadas só contra as tabelas impressas dos próprios artigos (`test_percentis.py`): Chitty 2002 (Tabelas 1, 2, 3, 5 e 6, ≤ 0,11 mm), Snijders 1994 (Tabela 7, cerebelo, ≤ 0,6 mm no meio da semana), Napolitano 2020 (Tabelas 2D e 2E, ≤ 0,011 mm), Sonek 2003 (faixas da Tabela 1), Bunduki 2003 (≤ 0,16 mm), Moore e Cayle 1990 (Tabela VI, exata) e Magann 2000 (Tabelas I e II, exatas). Veredito: confiável com ressalva, por falta de uma segunda implementação independente.

Jeanty 1982 (diâmetros interorbitários) só publica a média: o script dá o valor de referência, sem percentil. Sonek 2003 é tabela empírica: o script dá a faixa (por exemplo, "entre P5 e P50"), não um percentil exato.

## Fora do script

Prega nucal (sem artigo-fonte disponível com percentil por IG), peso INTERGROWTH 2020 e cerebelo INTERGROWTH 2021 (equações só nos suplementos, ausentes), peso Kato 2020 e González 2014 (sem PDF) e peso customizado de Figueras 2008 (exige dados maternos e a curva de Gardosi). Detalhes em `FONTES.md`.
