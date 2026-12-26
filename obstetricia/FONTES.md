# Curvas e fontes

Gerado a partir do registro `CURVAS` de `percentis.py` (rode `python3 percentis.py --listar-curvas` para a lista resumida). Toda equação e tabela foi transcrita do artigo original, conferida contra as tabelas impressas pelos testes de `test_percentis.py`. Nenhum coeficiente veio de código de site ou de memória.

Padrão por medida: `dbp` → `hadlock1984`, `cc` → `hadlock1984`, `ca` → `hadlock1984`, `cf` → `hadlock1984`, `peso` → `hadlock1991`, `umero` → `chitty2002`, `radio` → `chitty2002`, `ulna` → `chitty2002`, `tibia` → `chitty2002`, `fibula` → `chitty2002`, `cerebelo` → `snijders1994`, `cisterna` → `napolitano2020`, `atrio` → `napolitano2020`, `dio` → `jeanty1982`, `deo` → `jeanty1982`, `osso_nasal` → `sonek2003`, `ip_au` → `arduini1990`, `ip_acm` → `baschat2003`, `rcp` → `baschat2003`, `ip_ut` → `gomez2008`, `pvs_acm` → `mari2000eq`, `ila` → `magann2000`, `mbv` → `magann2000`.

| Medida | Curva | Unidade da equação | IG | Onde no artigo | Ressalva |
|---|---|---|---|---|---|
| atrio | `napolitano2020` (padrão) | mm | 15s a 36s | Tabela 3: média = 4,389214 + 38,10015·IG⁻¹ + 0,0000020063·IG³; DP = 0,6707227 + 0,034258·IG | — |
| atrio | `snijders1994` | mm | 14s a 40s | Tabela 1: Vp = 5,5165990 + 0,0841459·IG; DP 1,022 | Snijders mede o ventrículo posterior (Vp); confira se a técnica é a mesma do átrio. |
| ca | `hadlock1984` (padrão) | cm | 12s a 40s | Tabela III, rodapé: CA = −13,3 + 1,61·IG − 0,00998·IG²; DP 1,34 cm | DP fixo em toda a gestação (como no artigo). A equação do rodapé fica 0,08 a 0,17 cm abaixo da própria Tabela III do artigo (coeficientes arredondados). |
| ca | `intergrowth2014` | mm | 14s a 40s | Tabela 2 (CA) | — |
| ca | `snijders1994` | mm | 14s a 40s | Tabela 1: log10(CA+9) = 1,3257977 + 0,0552337·IG − 0,0006146·IG²; DP 0,02947 | — |
| cc | `hadlock1984` (padrão) | cm | 12s a 40s | Tabela III, rodapé: CC = −11,48 + 1,56·IG − 0,0002548·IG³; DP 1 cm | DP fixo em toda a gestação (como no artigo). |
| cc | `intergrowth2014` | mm | 14s a 40s | Tabela 2 (cabeça) | — |
| cc | `snijders1994` | mm | 14s a 40s | Tabela 1: log10(CC+1) = 1,3369692 + 0,0596493·IG − 0,0007494·IG²; DP 0,01997 | — |
| cerebelo | `snijders1994` (padrão) | mm | 14s a 40s | Tabela 1: log10(DTC+5) = 0,8129735 + 0,0367114·IG − 0,0003590·IG²; DP 0,02504 | — |
| cf | `hadlock1984` (padrão) | cm | 12s a 40s | Tabela III, rodapé: CF = −3,91 + 0,427·IG − 0,0034·IG²; DP 0,3 cm | DP fixo em toda a gestação (como no artigo). |
| cf | `intergrowth2014` | mm | 14s a 40s | Tabela 2 (CF) | — |
| cf | `snijders1994` | mm | 14s a 40s | Tabela 1: CF^0,5 = −1,1132444 + 0,4263429·IG − 0,0045992·IG²; DP 0,1852 | — |
| cisterna | `napolitano2020` (padrão) | mm | 15s a 36s | Tabela 3: média = EXP(2,098095 − 239,0659·IG⁻² − 0,0000001547·IG³); DP (escala ln) = 0,2297936 + 8,1872·IG⁻² | O artigo não diz que o DP está em escala log; isso foi deduzido da Tabela 2E, que só fecha assim. |
| cisterna | `snijders1994` | mm | 14s a 40s | Tabela 1: log10(CM+9) = 0,9062872 + 0,0160853·IG − 0,0002059·IG²; DP 0,03625 | — |
| dbp | `hadlock1984` (padrão) | cm | 12s a 40s | Tabela III, rodapé: DBP = −3,08 + 0,41·IG − 0,000061·IG³; DP 0,3 cm | DP fixo em toda a gestação (como no artigo). |
| dbp | `intergrowth2014` | mm | 14s a 40s | Tabela 2 (DBP) | DBP do INTERGROWTH é externo-externo; Hadlock e Snijders usam outra técnica. |
| dbp | `snijders1994` | mm | 14s a 40s | Tabela 1: log10(DBP+5) = 0,9446108 + 0,0509883·IG − 0,0006097·IG²; DP 0,02056 | — |
| deo | `jeanty1982` (padrão) | mm | 12s a 40s | Tabela I: distância biocular = 3,3446277·W − 0,034041701·W² − 20,085293 | Só média: o artigo não publica DP nem percentis numéricos. Faixa de IG não declarada no texto (dados das figuras de ~12 a 40 semanas). Só valor de referência. |
| dio | `jeanty1982` (padrão) | mm | 12s a 40s | Tabela I: distância interocular = 0,47266541·W + 3,3028424 | Só média: o artigo não publica DP nem percentis numéricos. Faixa de IG não declarada no texto (dados das figuras de ~12 a 40 semanas). Só valor de referência. |
| fibula | `chitty2002` (padrão) | mm | 12s a 42s | Apêndice: 13697/w² − 2458,0/w + 116,51; DP 0,053841w + 1,0451 | — |
| ila | `magann2000` (padrão) | cm | 14s a 41s | Tabela I: P5/P10/P50/P90/P95 por semana | Tabela por semana, interpolada nos dias e, entre centis, no escore z sobre log10 do valor (o artigo usa transformação log10). Fora do centil extremo só informa a faixa. Antes de 20 semanas o índice soma só os quadrantes inferiores (como no artigo). Na linha de 17 semanas o P10 impresso é menor que o P5 e foi descartado. As equações das figuras 1 e 2 têm sinais incoerentes e não foram usadas. |
| ila | `moore1990` | mm | 16s a 42s | Tabela VI: P2,5/P5/P50/P95/P97,5 por semana | Tabela por semana, interpolada nos dias e, entre centis, no escore z sobre log10 do valor (o artigo usa transformação log10). Fora do centil extremo só informa a faixa. Em outra população, os limites de Moore classificaram 35% das gestações normais como oligoâmnio (Magann 2000). |
| ip_acm | `arduini1990` | adimensional | 20s a 42s | Tabela II (artéria cerebral média) | Tabela com P5/P50/P95 por semana, interpolada linearmente nos dias; percentis intermediários supõem normal com DP distinto abaixo e acima da mediana. |
| ip_acm | `baschat2003` (padrão) | adimensional | 20s a 40s6d | Texto: IP ACM = −0,0058·IG² + 0,3335·IG − 2,7317; DP: parábola sobre a Tabela 1 | Média pela regressão do texto. O artigo não publica DP modelado, só o DP observado por semana (Tabela 1, 6 a 25 casos por semana); aqui o DP é uma parábola ajustada por mínimos quadrados a esses DPs semanais, o mesmo que o Fetalmed e o Barcelona fazem. |
| ip_acm | `baschat2003bruto` | adimensional | 20s a 40s6d | Texto: IP ACM = −0,0058·IG² + 0,3335·IG − 2,7317; DP da semana na Tabela 1 | Média pela regressão do texto; DP observado na semana completa (Tabela 1), sem suavizar: oscila muito entre semanas vizinhas. |
| ip_acm | `ebbing2007` | adimensional | 21s a 39s | Tabela 3 | Tabela longitudinal com 9 centis por semana (P2,5 a P97,5), interpolada nos dias e, entre centis, no escore z. Abaixo do P2,5 ou acima do P97,5 só informa a faixa. As equações estão em apêndice online não incluído no PDF. |
| ip_au | `arduini1990` (padrão) | adimensional | 20s a 42s | Tabela II (artéria umbilical) | Tabela com P5/P50/P95 por semana, interpolada linearmente nos dias; percentis intermediários supõem normal com DP distinto abaixo e acima da mediana. |
| ip_au | `baschat2003` | adimensional | 20s a 40s6d | Texto: IP AU = −0,0246·IG + 1,7791; DP: parábola sobre a Tabela 1 | Média pela regressão do texto. O artigo não publica DP modelado, só o DP observado por semana (Tabela 1, 6 a 25 casos por semana); aqui o DP é uma parábola ajustada por mínimos quadrados a esses DPs semanais, o mesmo que o Fetalmed e o Barcelona fazem. |
| ip_au | `baschat2003bruto` | adimensional | 20s a 40s6d | Texto: IP AU = −0,0246·IG + 1,7791; DP da semana na Tabela 1 | Média pela regressão do texto; DP observado na semana completa (Tabela 1), sem suavizar: oscila muito entre semanas vizinhas. |
| ip_ut | `gomez2008` (padrão) | adimensional | 11s a 41s | Resultados: ln(IP médio) = 1,39 − 0,012·IG + 0,0000198·IG²; DP(ln) = 0,272 − 0,000259·IG; IG em dias | 11 a 14 semanas por via transvaginal; 15 a 41 por via abdominal (como no artigo). O P95 das equações fica 0,01 a 0,02 acima da Tabela 2 do artigo (coeficientes arredondados). |
| mbv | `magann2000` (padrão) | cm | 14s a 41s | Tabela II: P5/P10/P50/P90/P95 por semana | Tabela por semana, interpolada nos dias e, entre centis, no escore z sobre log10 do valor (o artigo usa transformação log10). Fora do centil extremo só informa a faixa. |
| osso_nasal | `bunduki2003` | mm | 16s a 24s | Texto: ON = 0,27·IG + 1,41; DP dos resíduos 1,13 mm | Amostra brasileira (São Paulo), 16 a 24 semanas. |
| osso_nasal | `sonek2003` (padrão) | mm | 11s a 40s6d | Tabela 1: P2,5/P5/P50/P95/P97,5 por semana | Tabela empírica por semana, sem modelo: só dá a faixa de percentil, não um percentil exato. Poucos casos no 3º trimestre (6 a 13 por semana após 37s). |
| peso | `hadlock1991` (padrão) | g | 10s a 40s | Texto: ln(peso) = 0,578 + 0,332·IG − 0,00354·IG²; DP ±12,7% do previsto | A Tabela 1 do artigo implica DP ≈ 13,3% (P10 e P3 a 17% e 25% da mediana); o script usa os 12,7% do texto. |
| pvs_acm | `mari2000` | cm/s | 18s a 40s | Tabela 3: mediana por semana par, interpolada linearmente; cortes 1,29 / 1,50 / 1,55 MoM | MoM, não percentil. Mediana da Tabela 3 impressa, 0,6% a 1,6% acima da equação do texto (padrão mari2000eq). Falsos-positivos aumentam após 35 semanas. |
| pvs_acm | `mari2000eq` (padrão) | cm/s | 18s a 40s | Métodos: mediana = e^(2,31 + 0,046·IG); cortes 1,29 / 1,50 / 1,55 MoM | MoM, não percentil. Mediana pela equação do texto, a mesma do Fetal Medicine Barcelona; fica 0,6% a 1,6% abaixo da Tabela 3 (curva mari2000). Falsos-positivos aumentam após 35 semanas. |
| radio | `chitty2002` (padrão) | mm | 12s a 42s | Apêndice: 7983/w² − 1698,6/w + 91,634; DP 0,046386w + 1,1933 | — |
| rcp | `arduini1990` | adimensional | 20s a 42s | Tabela III (razão AU/ACM, invertida) | Tabela com P5/P50/P95 por semana, interpolada linearmente nos dias; percentis intermediários supõem normal com DP distinto abaixo e acima da mediana. RCP obtida invertendo a razão AU/ACM. |
| rcp | `baschat2003` (padrão) | adimensional | 20s a 40s6d | Texto: RCP = −0,0059·IG² + 0,383·IG − 4,0636; DP: parábola sobre a Tabela 1 | Média pela regressão do texto. O artigo não publica DP modelado, só o DP observado por semana (Tabela 1, 6 a 25 casos por semana); aqui o DP é uma parábola ajustada por mínimos quadrados a esses DPs semanais, o mesmo que o Fetalmed e o Barcelona fazem. Na RCP, os dois sites usam DP 3% a 6% maior que essa parábola entre 30 e 37 semanas (deduzido dos percentis deles); a regra deles não sai da Tabela 1 e não foi copiada, por isso a RCP pode diferir deles em até ~2 pontos percentuais. |
| rcp | `baschat2003bruto` | adimensional | 20s a 40s6d | Texto: RCP = −0,0059·IG² + 0,383·IG − 4,0636; DP da semana na Tabela 1 | Média pela regressão do texto; DP observado na semana completa (Tabela 1), sem suavizar: oscila muito entre semanas vizinhas. |
| rcp | `ebbing2007` | adimensional | 21s a 39s | Tabela 5 | Tabela longitudinal com 9 centis por semana (P2,5 a P97,5), interpolada nos dias e, entre centis, no escore z. Abaixo do P2,5 ou acima do P97,5 só informa a faixa. As equações estão em apêndice online não incluído no PDF. |
| tibia | `chitty2002` (padrão) | mm | 12s a 42s | Apêndice: 14451/w² − 2553,2/w + 120,05; DP 0,049978w + 1,1102 | — |
| ulna | `chitty2002` (padrão) | mm | 12s a 42s | Apêndice: 11120/w² − 2146,3/w + 108,94; DP 0,049218w + 1,2021 | — |
| umero | `chitty2002` (padrão) | mm | 12s a 42s | Apêndice: 11,459w − 2,2362w·ln(w) − 63,704; DP 0,040292w + 1,3464 | — |

## Texto do líquido amniótico

`laudo_liquido()` (e a CLI, com `--ila` e/ou `--mbv`) devolve a frase de Análise e, quando cabe, a de Conclusão, com o texto das máscaras do `us.yml` (`usobd`, `oligoamnio`, `polidramnio`). A classificação segue os cortes absolutos das máscaras; no texto, só o percentil entra entre parênteses ("índice de líquido amniótico de 6,5 cm (percentil 22)"), sem citar a curva nem repetir os cortes, a pedido do usuário.

| Critério | Corte | Fonte |
|---|---|---|
| Oligoâmnio, maior bolsão vertical | < 2 cm | Chamberlain et al., Am J Obstet Gynecol 1984;150:245-249, doi:10.1016/s0002-9378(84)90359-4 (citado em Whittington et al., Int J Womens Health 2023;15:117-124) |
| Oligoâmnio, índice de líquido amniótico | ≤ 5 cm | Magann 2000 (mesmo corte, na introdução e nos resultados); Whittington 2023 atribui o corte a Phelan 1987 e Morris 2003, que não conferi |
| Polidrâmnio, maior bolsão vertical ou índice | ≥ 8 cm ou ≥ 24 cm | SMFM Consult Series #46 (Dashe et al.), Am J Obstet Gynecol 2018;219(4):B2-B8, doi:10.1016/j.ajog.2018.07.016 |

Quando as duas medidas são informadas e só uma cruza o corte, o texto descreve a divergência, a pedido do usuário: "Líquido amniótico em quantidade reduzida pelo critério do índice de líquido amniótico, que mede 4,5 cm (…), porém dentro da normalidade pelo critério do maior bolsão vertical, que mede 2,6 cm (…)." e "Oligoâmnio pelo critério do índice de líquido amniótico, porém com maior bolsão vertical dentro da normalidade.". Se a outra medida não cruza o corte mas está além do P5/P95 da curva, o texto diz "sem atingir o critério … pelo maior bolsão vertical, que se encontra abaixo do percentil 5 para a idade gestacional", em vez de chamá-la de normal.

Quando os cortes absolutos dão normal mas o percentil passa do P5 ou do P95, a conclusão diz só isso ("… abaixo do percentil 5 para a idade gestacional."), sem nomear oligoâmnio ou polidrâmnio. Com quantidade normal e percentil dentro da faixa, não há frase de conclusão (as máscaras não trazem uma). O percentil do texto é arredondado para a cauda (piso abaixo da mediana, teto acima), para não cair do outro lado de um corte.

## Texto da biometria

`laudo_biometria()` (e a CLI) escreve DBP, CC, CA, CF e peso no formato definido pelo usuário: "Diâmetro biparietal medindo _ cm, no percentil _." … "Peso fetal estimado (Hadlock): _ gramas (variação de +/- 15%), no percentil _ para a idade gestacional.". Fora da faixa de IG da curva a linha sai só com o valor.

## Texto do Doppler obstétrico

`laudo_doppler()` (e a CLI; `--ir-acm` e `--ir-au` só entram no texto, e sem eles o IR sai como `[COMPLETAR]`) monta o bloco "Doppler obstétrico:". Normal: as linhas da máscara `usobd`, com o percentil. Alterado: as frases do `us.yml` (`umbilicalip`, `centralizacao`, `uterinasalteradas`, `anemiafetal`) e as conclusões pareadas. Cortes: IP AU > P95, IP ACM < P5, RCP < P5, IP médio das uterinas > P95, PVS da ACM ≥ 1,5 MoM. Frases novas, sem par no `us.yml`: ACM com IP abaixo do P5 ("As artérias cerebrais médias apresentam redução da resistência ao fluxo, com:" / conclusão "Redução da resistência ao fluxo nas artérias cerebrais médias.") e PVS da ACM abaixo de 1,5 MoM. A conclusão junta resistência e centralização num parágrafo corrido; a suspeita de anemia vai em parágrafo próprio. Diástole zero ou reversa e ducto venoso continuam nas máscaras próprias (`umbilicalzero`, `umbilicalreversa`, `ductovenoso`), porque não dependem de percentil.

## Percentis do relatório do aparelho

`--percentil medida=valor` (repetível; `calcular(..., informados=...)`) usa o percentil lido no relatório do aparelho, por exemplo de uma foto, em vez de recalcular: `cc=94`, `ip_au=>95`, `mbv=<5`; no PVS da ACM o valor é o MoM. Só as medidas sem percentil no relatório são calculadas pelas curvas padrão. Os textos de biometria, Doppler e líquido usam o percentil informado; a curva aparece como `informado`.

## Quais percentis entram no texto

`--mostrar-percentis` (`calcular(..., mostrar=...)`) escolhe os percentis que aparecem no texto do laudo; o cálculo e a classificação não mudam. `alterados`: só as medidas fora da faixa normal (biometria e peso fora de P10–P90; IP da AU e das uterinas acima do P95; IP da ACM e RCP abaixo do P5; PVS da ACM ≥ 1,5 MoM; líquido fora de P5–P95 ou cruzando o corte absoluto; demais fora de P5–P95). Lista (`cc,peso`): só essas. Sem percentil, a linha da biometria sai só com o valor, a linha normal do Doppler sai sem parênteses, e a frase alterada do Doppler mantém só o corte ("acima do percentil 95"). Pedido do usuário, 2026-12-23.

O percentil do peso fetal estimado entra sempre, em qualquer escolha, inclusive `nenhum` (pedido do usuário, 2026-12-24 e 2026-12-26). Exceção, `--sem-datacao` (`sem_datacao=True`): sem DUM nem ultrassonografia prévia, com a idade gestacional dada só pela biometria do próprio exame, toda a biometria (DBP, CC, CA, CF, peso e medidas da morfologia) sai sem percentil, porque seriam calculados contra a própria biometria (circulares); os do Doppler e do líquido seguem a escolha.

## Referências

- Arduini D, Rizzo G. J Perinat Med 1990;18(3):165-172. doi:10.1515/jpme.1990.18.3.165
- Baschat AA, Gembruch U. Ultrasound Obstet Gynecol 2003;21(2):124-127. doi:10.1002/uog.20
- Bunduki V et al. Ultrasound Obstet Gynecol 2003;21(2):156-160. doi:10.1002/uog.31
- Chitty LS, Altman DG. BJOG 2002;109(8):919-929. doi:10.1111/j.1471-0528.2002.01022.x
- Ebbing C, Rasmussen S, Kiserud T. Ultrasound Obstet Gynecol 2007;30(3):287-296. doi:10.1002/uog.4088
- Gómez O et al. Ultrasound Obstet Gynecol 2008;32(2):128-132. doi:10.1002/uog.5315
- Hadlock FP et al. Radiology 1984;152(2):497-501. doi:10.1148/radiology.152.2.6739822
- Hadlock FP et al. Radiology 1991;181(1):129-133. doi:10.1148/radiology.181.1.1887021
- Jeanty P et al. Radiology 1982;143(2):513-516. doi:10.1148/radiology.143.2.6803295
- Magann EF, Sanderson M, Martin JN, Chauhan S. Am J Obstet Gynecol 2000;182(6):1581-1588. doi:10.1067/mob.2000.107325
- Mari G et al. N Engl J Med 2000;342(1):9-14. doi:10.1056/NEJM200001063420102
- Moore TR, Cayle JE. Am J Obstet Gynecol 1990;162(5):1168-1173. doi:10.1016/0002-9378(90)90009-v
- Napolitano R et al. Ultrasound Obstet Gynecol 2020;56(3):359-370. doi:10.1002/uog.21990
- Papageorghiou AT et al. Lancet 2014;384(9946):869-879. doi:10.1016/S0140-6736(14)61490-2
- Snijders RJM, Nicolaides KH. Ultrasound Obstet Gynecol 1994;4(1):34-48. doi:10.1046/j.1469-0705.1994.04010034.x
- Sonek JD et al. Ultrasound Obstet Gynecol 2003;21(2):152-155. doi:10.1002/uog.41

## Fora do script

- Prega nucal: sem artigo-fonte com percentil por IG disponível; a medida ficou de fora.
- Peso fetal INTERGROWTH-21st 2020 (Stirnemann): as equações LMS estão na Tabela S1 suplementar, que não está no PDF.
- Cerebelo INTERGROWTH-21st (Rodriguez-Sibaja 2021): equações na Tabela S3 suplementar, ausente; usado Snijders 1994.
- Peso Kato 2020 e González 2014: sem o PDF.
- Peso customizado Figueras 2008 (Barcelona): exige dados maternos e a curva de proporcionalidade de Gardosi, que não está no artigo.
- Líquido amniótico: Owen 2019 (NICHD) e Peixoto 2015/2016 (população brasileira) sem PDF; gemelares fora (cortes diferentes).
