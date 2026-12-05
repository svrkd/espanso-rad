# mascaras-proprias.md — Máscaras e formatos próprios do usuário (trazidos do /laudo)

Origem: modelos [MOD-*] do /laudo, marcados lá como padrão obrigatório (2026-11-13 a 2026-11-29); trazidos para o /laude em 2026-12-04. Mantido à mão: não é gerado por `scripts/gen_laude_index.py`.
Uso: as máscaras de coluna ([M-CERVICAL-IDOSO], [M-TORACICA-IDOSO], [M-LOMBAR-IDOSO]) e o formato [F-LOMBAR] são padrão; as demais são referências possíveis. A seção MÁSCARAS E FORMATOS PRÓPRIOS do SKILL.md diz quando usar e qual ordem de achados prevalece. Texto literal do usuário, com duas mudanças: título com "S/C" ou "C/C" conforme a técnica, como nos templates da base do /laude; no exemplo de fratura, partes moles unidas à frase da fratura, como manda o SKILL.md.
Uso de cada máscara: como template (frases normais, ordem, Técnica e Conclusão normal), sob as mesmas regras do SKILL.md que valem para os templates da base. Linhas "Nível _:" em branco: preenchidas só com o ditado; nível não ditado, a linha sai.

## Índice
1. [M-ABD-TOTAL-SC] TC de abdome total sem contraste
2. [M-ABD-TOTAL-CC] TC de abdome total com contraste
3. [M-ABD-SUP-SC] TC de abdome superior sem contraste
4. [M-CERVICAL-IDOSO] TC de coluna cervical, máscara de idoso
5. [M-TORACICA-IDOSO] TC de coluna torácica, máscara de idoso
6. [M-LOMBAR-IDOSO] TC de coluna lombar, máscara de idoso
7. [M-ANGIO-CERV-INTRA] Angio-TC arterial cervical e intracraniana, normal
8. [M-ANGIO-INTRA] Angio-TC arterial intracraniana, normal
9. [F-LOMBAR] TC de coluna lombar sem contraste com achados: formato de referência
10. [F-FRATURA] TC de extremidade com fratura: formato de referência

## 1. [M-ABD-TOTAL-SC] TC de abdome total sem contraste
```text
TOMOGRAFIA COMPUTADORIZADA DE ABDOME TOTAL S/C

Técnica:
Imagens volumétricas obtidas sem a administração intravenosa de meio de contraste iodado.

Análise:
Fígado com dimensões normais, contornos regulares e atenuação preservada.
Pâncreas com dimensões normais e atenuação habitual.
Baço com aspecto normal.
Adrenais com aspecto normal.
Rins tópicos, de dimensões e contornos habituais.
Aorta com trajeto e calibre preservados.
Ausência de líquido livre ou linfonodomegalias abdominais.
Bexiga com boa repleção, paredes finas e regulares, conteúdo homogêneo.

Conclusão:
Exame dentro dos parâmetros da normalidade.
```

## 2. [M-ABD-TOTAL-CC] TC de abdome total com contraste
```text
TOMOGRAFIA COMPUTADORIZADA DE ABDOME TOTAL C/C

Técnica:
Imagens volumétricas obtidas antes e após a administração intravenosa de meio de contraste iodado.

Análise:
Fígado com dimensões normais, contornos regulares e atenuação preservada.
Pâncreas com dimensões normais e atenuação habitual.
Baço com aspecto normal.
Adrenais com aspecto normal.
Rins tópicos, de dimensões e contornos habituais.
Aorta com trajeto e calibre preservados.
Ausência de líquido livre ou linfonodomegalias abdominais.
Bexiga com boa repleção, paredes finas e regulares, conteúdo homogêneo.

Conclusão:
Exame dentro dos parâmetros da normalidade.
```

## 3. [M-ABD-SUP-SC] TC de abdome superior sem contraste
```text
TOMOGRAFIA COMPUTADORIZADA DO ABDOME SUPERIOR S/C

Técnica:
Imagens obtidas em aparelho multislice sem a administração intravenosa de meio de contraste iodado.

Análise:
Fígado com dimensões normais, contornos regulares e atenuação preservada.
Pâncreas com dimensões normais e atenuação habitual.
Baço com aspecto normal.
Adrenais com aspecto normal.
Rins tópicos, de dimensões e contornos habituais.
Aorta com trajeto e calibre preservados.
Ausência de líquido livre ou linfonodomegalias abdominais.

Conclusão:
Exame dentro dos parâmetros da normalidade.
```

## 4. [M-CERVICAL-IDOSO] TC de coluna cervical, máscara de idoso
```text
TOMOGRAFIA COMPUTADORIZADA DA COLUNA CERVICAL S/C

Técnica:
Foram obtidas imagens por aquisição volumétrica multislice, sem a administração endovenosa de contraste, com reformatações multiplanares.

Análise:
Transição crânio-vertebral sem alterações.
Processo odontoide centrado, apresentando alterações degenerativas com o arco anterior de C1.
Corpos vertebrais alinhados, de altura preservada, sem sinais de fraturas, apresentando osteófitos marginais.
Pedículos e estruturas do arco posterior sem anormalidades.
Nível C3-C4:
Nível C4-C5:
Nível C5-C6:
Nível C6-C7:
Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas.
Artropatia das interfacetárias e uncovertebrais.
Demais diâmetros do canal vertebral e forames de conjugação normais.
Musculatura paravertebral sem alterações.

Conclusão:
Espondilose cervical.
Demais achados pormenorizados no corpo do laudo.
```

## 5. [M-TORACICA-IDOSO] TC de coluna torácica, máscara de idoso
```text
TOMOGRAFIA COMPUTADORIZADA DA COLUNA TORÁCICA S/C

Técnica:
Foram obtidas imagens por aquisição volumétrica multislice, sem a administração endovenosa de contraste, com reformatações multiplanares.

Análise:
Corpos vertebrais alinhados no plano sagital, de altura preservada, sem sinais de fraturas, apresentando osteófitos marginais.
Pedículos e estruturas do arco posterior íntegros.
Discos intervertebrais de altura preservada, sem abaulamentos ou protrusões discais significativas.
Artropatia degenerativa das interapofisárias.
Diâmetros normais do canal vertebral e forames de conjugação.
Musculatura paravertebral sem alterações.

Conclusão:
Espondilose torácica.
Demais achados pormenorizados no corpo do laudo.
```

## 6. [M-LOMBAR-IDOSO] TC de coluna lombar, máscara de idoso
```text
TOMOGRAFIA COMPUTADORIZADA DA COLUNA LOMBAR S/C

Técnica:
Foram obtidas imagens por aquisição volumétrica, sem a administração endovenosa de contraste.

Análise:
Corpos vertebrais alinhados no plano sagital, de altura preservada, sem sinais de fraturas, apresentando osteófitos marginais.
Pedículos e estruturas do arco posterior íntegros.
Nível L3-L4:
Nível L4-L5:
Nível L5-S1:
Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas.
Artropatia degenerativa das interapofisárias.
Demais diâmetros do canal vertebral e forames de conjugação normais.
Musculatura paravertebral sem alterações.

Conclusão:
Espondilose lombar.
Demais achados pormenorizados no corpo do laudo.
```

## 7. [M-ANGIO-CERV-INTRA] Angio-TC arterial cervical e intracraniana, normal
```text
ANGIOTOMOGRAFIA ARTERIAL CERVICAL E INTRACRANIANA C/C

Técnica:
Realizada aquisição axial por técnica helicoidal "multislice" durante a injeção do meio de contraste endovenoso, com reconstruções tridimensionais.

Análise:
Arco aórtico, tronco braquiocefálico e porções proximais das artérias subclávias com trajeto e calibre preservados.
Origem habitual dos vasos no arco aórtico.
Artérias carótidas comuns, internas e externas de calibre e contornos normais.
Artérias basilar e vertebrais de calibre e contornos normais.
Artérias cerebrais anteriores, médias e posteriores de calibre, trajeto e contornos preservados.
Demais artérias intracranianas detectadas por esta técnica apresentando calibre, trajeto e contornos preservados.
Ausência de estenoses hemodinamicamente significativas ou dilatações aneurismáticas.

Conclusão:
Exame sem alterações significativas.
```

## 8. [M-ANGIO-INTRA] Angio-TC arterial intracraniana, normal
```text
ANGIOTOMOGRAFIA ARTERIAL INTRACRANIANA C/C

Técnica:
Realizada aquisição axial por técnica helicoidal multislice durante a injeção do meio de contraste endovenoso.

Análise:
Segmentos intracranianos das artérias carótidas internas, artérias cerebrais anteriores, médias e posteriores de calibre, trajeto e contornos preservados.
Segmento intracraniano das artérias vertebrais e artéria basilar de calibre, trajeto e contornos preservados.
Demais artérias intracranianas detectadas por esta técnica apresentando calibre, trajeto e contornos preservados.
Ausência de estenoses hemodinamicamente significativas ou dilatações aneurismáticas.

Conclusão:
Exame sem alterações significativas.
```

## 9. [F-LOMBAR] TC de coluna lombar sem contraste com achados: formato de referência
Regras: níveis discais como "Nível Lx-Ly: ..."; "Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas." depois dos níveis; "Artropatia das interapofisárias." e "Artropatia das sacroilíacas." (sem "degenerativa"); "Restante dos diâmetros do canal vertebral e forames de conjugação normais."; Conclusão: "Espondilose lombar" (com conflito(s) radicular(es) conforme a seção REDAÇÃO SOBRE A BASE) + "Discopatias acima detalhadas.". Exemplo (Análise e Conclusão; ordem da coluna conforme o SKILL.md):
```text
Corpos vertebrais alinhados no plano sagital, de altura preservada, sem sinais de fraturas.
Osteofitose marginal nos corpos vertebrais.
Pedículos e estruturas do arco posterior íntegros.
Nível L1-L2: abaulamento discal simétrico que retifica a face ventral do saco dural e se estende para as bases foraminais, reduzindo suas amplitudes, porém sem conflitos radiculares evidentes.
Nível L2-L3: abaulamento discal assimétrico com maior componente subarticular/foraminal esquerdo, que retifica a face ventral do saco dural e reduz a amplitude neuroforaminal bilateralmente, porém sem evidentes conflitos radiculares.
Nível L3-L4: abaulamento discal simétrico que retifica a face ventral do saco dural e se estende para as bases foraminais, reduzindo suas amplitudes, porém sem conflitos radiculares evidentes.
Nível L4-L5: abaulamento discal simétrico que retifica a face ventral do saco dural e se estende para as bases foraminais, reduzindo suas amplitudes e tocando as raízes emergentes correspondentes.
Nível L5-S1: abaulamento discal assimétrico com maior componente subarticular/foraminal direito, que retifica a face ventral do saco dural e reduz a amplitude neuroforaminal ipsilateral, porém sem evidentes conflitos radiculares.
Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas.
Artropatia das interapofisárias.
Restante dos diâmetros do canal vertebral e forames de conjugação normais.
Musculatura paravertebral sem alterações.
Artropatia das sacroilíacas.

Conclusão:
Espondilose lombar com conflito radicular.
Discopatias acima detalhadas.
```

## 10. [F-FRATURA] TC de extremidade com fratura (punho, tornozelo, calcâneo, cotovelo e afins): formato de referência
Ordem da Análise: dispositivo (tala gessada) → fratura, com as partes moles adjacentes ao sítio de fratura no mesmo parágrafo, por "Associa-se…" (regra do SKILL.md, MONTAGEM DA ANÁLISE, Exceção 2) → outros achados ósseos → "Demais estruturas ósseas de forma conservada, sem sinais de fraturas." → derrame → "Restante das partes moles sem alterações." → "Tendões e ligamentos de avaliação limitada nesse estudo.". As linhas normais da região ficam para as estruturas não acometidas. Conclusão: achados na ordem da Análise, com a tala gessada por último. Exemplo:
```text
TOMOGRAFIA COMPUTADORIZADA DO PUNHO DIREITO S/C

Técnica:
Foram obtidas imagens por aquisição volumétrica multislice, sem a administração endovenosa de contraste, com reformatações multiplanares.

Análise:
Tala gessada.
Fratura cominutiva do rádio distal, com extensão para as articulações radioulnar distal e radiocarpal, com desvio entre os principais fragmentos. Associa-se aumento de volume e densificação de planos mioadiposos adjacentes ao sítio de fratura, sugerindo edema/hematoma.
Demais estruturas ósseas de forma conservada, sem sinais de fraturas.
Derrame articular.
Restante das partes moles sem alterações.
Tendões e ligamentos de avaliação limitada nesse estudo.

Conclusão:
Fratura cominutiva do rádio distal, com extensão para as articulações radioulnar distal e radiocarpal, com desvio entre os principais fragmentos. Associa-se aumento de volume e densificação de planos mioadiposos adjacentes ao sítio de fratura, sugerindo edema/hematoma.
Derrame articular.
Tala gessada.
```
