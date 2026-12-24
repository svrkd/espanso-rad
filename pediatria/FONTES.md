# Fontes das curvas pediátricas

Entrada só por idade e sexo (decisão do usuário, 2026-12-24). Tabela completa de curvas candidatas, com as que dependem de PDF ainda não recebido: `/mnt/project-files/espanso/medidas-pediatricas/curvas-fontes.md` (fora do repositório).

| Medida | Curva (id) | Artigo | Onde | Unidade | Idade | Saída | Ressalva |
|---|---|---|---|---|---|---|---|
| Rim, comprimento bipolar máximo | `obrycki2022` (padrão provisório) | Obrycki Ł et al. Pediatr Nephrol 2022;37:1075-1085. doi:10.1007/s00467-021-05303-5 (CC BY 4.0) | Tabela 2: P2,5, P10, P25, P50, P75, P90, P97,5 por ano completo e sexo | mm na tabela, cm na entrada | 0 a 18 anos completos | percentil por interpolação do escore z entre centis vizinhos; fora de P2,5/P97,5 só "<P2,5"/">P97,5" | uma linha por ano completo, sem interpolar entre anos (o primeiro ano inteiro é uma linha só); vale para cada rim (diferença direita-esquerda de 1 mm, irrelevante segundo os autores). Obrycki 2023 (LMS por idade e sexo) substitui quando o PDF chegar |
| Lobo hepático direito, eixo craniocaudal na linha hemiclavicular | `waelti2021` | Waelti S et al. BMC Pediatr 2021;21:276. doi:10.1186/s12887-021-02756-3 (CC BY 4.0) | Tabela 1: média, DP, P5, P95 por grupo | cm | 0 a 18 anos | faixa P5–P95 | sem percentil intermediário; tabela única para os dois sexos; P95 não monotônico entre grupos (8–9 anos 14,8; 9–10 anos 13,6), transcrito como publicado |
| Baço, comprimento no hilo | `waelti2021` | idem | Tabela 4 | cm | 0 a 18 anos | faixa P5–P95 | meninas têm baço 0,24 cm menor em média, mas os autores publicam tabela única |
| Testículo, volume | `liu2021` (só por escolha explícita) | Liu C et al. Front Pediatr 2021;9:648711. doi:10.3389/fped.2021.648711 (CC BY) | resumo e Tabela 3: z = [log10(C×L×A×0,71) − (−0,3524 − 0,01759x + 0,009417x² − 0,0001840x³)] / (0,1059 + 0,01434x − 0,0005324x²), x em anos | cm³ (Lambert 0,71) | 0 a 18 anos | percentil contínuo; corte P2,5/P97,5 | não recomendada: ver RELATORIO.md. O laudo mostra o volume 0,52 (máscaras do us.yml); a curva recebe 0,71 calculado dos mesmos eixos |
| Testículo, volume | `joustra2015` (padrão, pendente) | Joustra SD et al. Acta Paediatr 2015;104:e271-e278. doi:10.1111/apa.12972 | LMS (suplemento) | cm³ (elipsoide 0,52) | 0,5 a 19 anos | percentil contínuo | aguarda PDF e suplemento |
| Bexiga, capacidade esperada e resíduo pós-miccional | `iccs2016` | Austin PF et al. Neurourol Urodyn 2016;35:471-481. doi:10.1002/nau.22751 | texto: capacidade esperada = 30 × (idade + 1) ml; resíduo elevado 4–6 anos > 30 ml ou > 21% da capacidade vesical, 7–12 anos > 20 ml ou > 15% (P95 de 1.128 crianças, medida única) | ml | 4 a 12 anos | só referência | capacidade vesical = volume urinado + resíduo, aproximada pelo volume pré-miccional; a ICCS só valida o resíduo com repleção entre 50% e 115% da capacidade esperada (o script avisa) |

## Cortes de alteração

| Medida | Reduzido | Aumentado | Origem |
|---|---|---|---|
| Rim | < P2,5 | > P97,5 | limites de normalidade usados por Obrycki 2022 |
| Fígado, baço | < P5 | > P95 | únicos centis publicados por Waelti 2021 |
| Testículo (Liu) | < P2,5 | > P97,5 | escolha do script (±1,96 DP), a confirmar com o usuário |
| Resíduo pós-miccional | — | acima do limite em ml ou em % | ICCS |

## Pendentes (PDF não recebido ou não acessível daqui)

Obrycki 2023 (rim por idade e sexo, LMS), Joustra 2015 (testículo), Hirtz 2024 KiGGS (tireoide, padrão escolhido) e Zimmermann 2004 (tireoide, alternativa), Rosenberg 1991 e Megremis 2004 (baço), Herter 2002, Badouraki 2008, Orsini 1984 e Cohen 1993 (útero e ovários), Jequier 1987 (parede vesical), Nguyen 2014 (UTD), Hernanz-Schulman 1995 (colédoco), Blumhagen 1988 e Rohrschneider 1998 (piloro). Konuş 1998 está acessível, mas o OCR das tabelas é ilegível: transcrição manual pendente.
