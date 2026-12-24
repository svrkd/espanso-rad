# Fontes das curvas pediátricas

Entrada só por idade e sexo (decisão do usuário, 2026-12-24). Tabela completa de curvas candidatas, com as que dependem de PDF ainda não recebido: `/mnt/project-files/espanso/medidas-pediatricas/curvas-fontes.md` (fora do repositório).

| Medida | Curva (id) | Artigo | Onde | Unidade | Idade | Saída | Ressalva |
|---|---|---|---|---|---|---|---|
| Rim, comprimento bipolar máximo | `obrycki2022` (padrão provisório) | Obrycki Ł et al. Pediatr Nephrol 2022;37:1075-1085. doi:10.1007/s00467-021-05303-5 (CC BY 4.0) | Tabela 2: P2,5, P10, P25, P50, P75, P90, P97,5 por ano completo e sexo | mm na tabela, cm na entrada | 0 a 18 anos completos | percentil por interpolação do escore z entre centis vizinhos; fora de P2,5/P97,5 só "<P2,5"/">P97,5" | uma linha por ano completo, sem interpolar entre anos (o primeiro ano inteiro é uma linha só); vale para cada rim (diferença direita-esquerda de 1 mm, irrelevante segundo os autores). Obrycki 2023 (LMS por idade e sexo) substitui quando o PDF chegar |
| Lobo hepático direito, eixo craniocaudal na linha hemiclavicular | `waelti2021` | Waelti S et al. BMC Pediatr 2021;21:276. doi:10.1186/s12887-021-02756-3 (CC BY 4.0) | Tabela 1: média, DP, P5, P95 por grupo | cm | 0 a 18 anos | faixa P5–P95 | sem percentil intermediário; tabela única para os dois sexos; P95 não monotônico entre grupos (8–9 anos 14,8; 9–10 anos 13,6), transcrito como publicado |
| Baço, comprimento no hilo | `waelti2021` | idem | Tabela 4 | cm | 0 a 18 anos | faixa P5–P95 | meninas têm baço 0,24 cm menor em média, mas os autores publicam tabela única |
| Testículo, volume | `liu2021` (só por escolha explícita) | Liu C et al. Front Pediatr 2021;9:648711. doi:10.3389/fped.2021.648711 (CC BY) | resumo e Tabela 3: z = [log10(C×L×A×0,71) − (−0,3524 − 0,01759x + 0,009417x² − 0,0001840x³)] / (0,1059 + 0,01434x − 0,0005324x²), x em anos | cm³ (Lambert 0,71) | 0 a 18 anos | percentil contínuo; corte P2,5/P97,5 | não recomendada: ver RELATORIO.md. O laudo mostra o volume 0,52 (máscaras do us.yml); a curva recebe 0,71 calculado dos mesmos eixos |
| Baço, comprimento coronal no hilo | `rosenberg1991` (alternativa) | Rosenberg HK et al. AJR 1991;157:119-121. doi:10.2214/ajr.157.1.2048509 | Tabela 2: P10, mediana, P90 e limite superior sugerido por grupo etário; 15–20 anos por sexo | cm | 0 a 20 anos | só referência: aumentado acima do limite sugerido | grupos de 12 a 39 crianças; limite = inteiro (ou meio inteiro) acima do P90, escolha dos autores |
| Tireoide, volume total | `zimmermann2004` (padrão provisório) | Zimmermann MB et al. Am J Clin Nutr 2004;79:231-237. doi:10.1093/ajcn/79.2.231 | Tabela 3: P50 e P97 por idade (6 a 12 anos) e sexo; métodos: normal na escala log, DP constante | cm³ (lobo = AP × LL × CC × 0,479, somados) | 6 a 12 anos completos | percentil contínuo (log-normal, DP = ln(P97/P50)/1,881 de cada linha); aumentado > P97 | o padrão escolhido é KiGGS (Hirtz 2024), pendente do PDF; a OMS dá limites cerca de 30% menores que o KiGGS |
| Parede vesical | `jequier1987` | Jequier S, Rousseau O. AJR 1987;149:563-566. doi:10.2214/ajr.149.3.563 | resumo e discussão: limite superior 5 mm com bexiga vazia e 3 mm distendida, sem efeito relevante de idade e sexo | mm | 1 dia a 19 anos | só referência | entre 3 e 5 mm sem a repleção informada, o script não decide |
| Útero, volume | `herter2002` | Herter LD et al. AJR 2002;178:1531-1536. doi:10.2214/ajr.178.6.1781531 | Tabela 1: n, média, DP e mediana por idade (C × T × AP × 0,5233) | cm³ | 1 a 13 anos | só referência, sem corte | 3 a 18 meninas por idade; telarca e Tanner pesam mais que a idade (Tabela 3 do artigo) |
| Ovário, volume | `herter2002` / `cohen1993` | Herter 2002 (média dos dois ovários, 2 a 13 anos); Cohen HL et al. AJR 1993;160:583-586. doi:10.2214/ajr.160.3.8430559 (cada ovário, 0 a 24 meses) | Herter Tabela 1; Cohen Tabela 1 (média, DP e intervalo publicado como "95% confidence interval") | cm³ | 0 a 13 anos | só referência, sem corte | Cohen: volumes acima de 1 cm³ são normais até 2 anos (conclusão dos autores) |
| Testículo, volume | `joustra2015` (padrão, pendente) | Joustra SD et al. Acta Paediatr 2015;104:e271-e278. doi:10.1111/apa.12972 | L, M e S na Tabela S1 (suplemento) | cm³ (elipsoide π/6, média dos dois testículos) | 0,5 a 19 anos | percentil contínuo | o PDF recebido (manuscrito aceito) não traz a Tabela S1; o modelo usa log(volume + 0,5) + 3 antes do LMS |
| Bexiga, capacidade esperada e resíduo pós-miccional | `iccs2016` | Austin PF et al. Neurourol Urodyn 2016;35:471-481. doi:10.1002/nau.22751 | texto: capacidade esperada = 30 × (idade + 1) ml; resíduo elevado 4–6 anos > 30 ml ou > 21% da capacidade vesical, 7–12 anos > 20 ml ou > 15% (P95 de 1.128 crianças, medida única) | ml | 4 a 12 anos | só referência | capacidade vesical = volume urinado + resíduo, aproximada pelo volume pré-miccional; a ICCS só valida o resíduo com repleção entre 50% e 115% da capacidade esperada (o script avisa) |

## Cortes de alteração

| Medida | Reduzido | Aumentado | Origem |
|---|---|---|---|
| Rim | < P2,5 | > P97,5 | limites de normalidade usados por Obrycki 2022 |
| Fígado, baço | < P5 | > P95 | únicos centis publicados por Waelti 2021 |
| Testículo (Liu) | < P2,5 | > P97,5 | escolha do script (±1,96 DP), a confirmar com o usuário |
| Resíduo pós-miccional | — | acima do limite em ml ou em % | ICCS |
| Baço (Rosenberg) | — | acima do limite superior sugerido | Rosenberg 1991 |
| Tireoide (OMS) | — | > P97 | Zimmermann 2004 (definição de bócio na criança) |
| Parede vesical | — | > 5 mm vazia, > 3 mm distendida | Jequier 1987 |
| Útero, ovários | — | — | só referência |

## Pendentes (PDF não recebido ou não acessível daqui)

Obrycki 2023 (rim por idade e sexo, LMS), Tabela S1 de Joustra 2015 (testículo), Hirtz 2024 KiGGS (tireoide, padrão escolhido), Megremis 2004 (baço), Badouraki 2008 e Orsini 1984 (útero e ovários), Nguyen 2014 (UTD), Hernanz-Schulman 1995 (colédoco), Blumhagen 1988 e Rohrschneider 1998 (piloro). Konuş 1998 está acessível, mas o OCR das tabelas é ilegível: transcrição manual pendente.
