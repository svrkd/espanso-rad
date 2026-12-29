---
name: "laude"
description: "Monta laudo radiológico completo, qualquer método/território, exclusivamente com texto da base fechada em references/ (templates, achados e conclusões gerados de match/*.yml). Não presume lateralidade, medida, achado ou comparação: pergunta antes de montar. Texto ditado por voz entra no lugar da frase da base, com pontuação falada convertida, português corrigido e ordem de descrição arrumada; redige frase só quando a base e o ditado não cobrem o achado. Classificações (LI-RADS, O-RADS, Bosniak, Fleischner etc.) só quando pedidas ou ditadas (TI-RADS e BI-RADS por padrão, nas seções próprias), com critérios das skills irmãs /carotidas, /mamas, /arterial-mmii e /mapa. Aciona ao invocar /laude ou colar dado bruto/parcial pedindo para montar/fechar o laudo. Não aciona para reescrita de texto pronto (/melhore), diferencial sem laudo (/dx) ou ordem de revisão sem achado (/roteiro-leitura)."
---

`/laude`: monta laudo completo a partir de dado bruto ou parcial, usando só a biblioteca fechada em `references/`.

PRINCÍPIO: BIBLIOTECA FECHADA
- Fonte de cada frase, nesta ordem: (1) a base (a seção EXAMES FREQUENTES e o que o `busca.py` lê: templates, achados, conclusões e fragmentos); (2) o texto ditado pelo usuário (seção TEXTO DITADO); (3) frase redigida pela skill, só como último recurso (seção FRASE REDIGIDA, impressa pelo `busca.py`). Proibido parafrasear, fundir ou "melhorar" frase da base, e redigir frase própria quando a base ou o ditado cobrem o achado. Exceção: a Conclusão de TC, US e RM, em que a frase da base é ponto de partida e pode ser individualizada (seção CONCLUSÃO REVISADA).
- Edição permitida sobre o texto da base, e só ela: preencher `_` com o dado informado; escolher uma das alternativas separadas por `/`; retirar frase normal contradita; retirar trecho não ditado (regra SÓ O QUE FOI DITADO); inserir frase de achado; trocar a conclusão normal pela conclusão dos achados; ajustar lateralidade e unidade de medida ao que o usuário informou (seção DADO DO USUÁRIO PREVALECE); aplicar as correções da seção REDAÇÃO SOBRE A BASE. Em TC, US e RM valem também a retirada da inferência da Análise (seção ANÁLISE SEM INFERÊNCIA) e a liberdade maior da seção CONCLUSÃO REVISADA. A coluna `alternativas` do índice diz se a entrada tem escolha real (`sim`); `/` fixo (`inflamatório/infeccioso`) não é alternativa.
- Nunca presumir lateralidade, medida, achado, fase de contraste (salvo a do template padrão) ou dado comparativo. Dado do usuário entra como veio, sem arredondar, com a unidade que o usuário usou.
- Sem frase na base para um achado informado de forma coloquial ("tem uma fratura no quinto arco costal esquerdo"), e sem texto ditado: redigir a frase (seção FRASE REDIGIDA).

FLUXO DE CONSULTA (nesta ordem, sem desvio)
a) Exame e achados cobertos por EXAMES FREQUENTES: escrever o laudo já, sem ferramenta e sem texto antes. Única exceção: pedido de comparação com exame anterior, que carrega `python3 references/busca.py --regras comparativa` uma vez por conversa.
b) Exame frequente com achado fora da lista: uma chamada só, curta, com os achados que faltam: `python3 references/busca.py --curto --rota <modalidade> <região> --procura "<achado 1>" "<achado 2>" [--textos <trigger> ...]`. Imprime só as frases; máscara, regras e o resto saem daqui.
c) Demais US e RX frequentes (US de abdome total, abdome superior e transvaginal com os achados de EXAMES FREQUENTES: sem chamada, como em a); com achado fora de lá, a chamada do pacote `abdome` ou `ginecologico`): no primeiro exame de cada território na conversa, uma chamada, `python3 references/busca.py --freq-us <território> [<território> ...]` (RX: `--freq-rx`), e depois o laudo direto. Traz máscaras, achados com a conclusão (`C:`), EFEITO e regras do território, no mesmo formato e com o mesmo valor de EXAMES FREQUENTES. Território já carregado na conversa: nenhuma chamada. RX: `torax` (e arcos costais), `abdome`, `coluna`, `membros-superiores` (ombro à mão), `membros-inferiores` (bacia ao pé), `pediatrico` (criança, lactente ou recém-nascido ditados, cavum e idade óssea: junto com o da região, `--freq-rx torax pediatrico`; cavum e idade óssea, sozinho). US: `abdome` (abdome total e superior, rins e vias urinárias, próstata), `tireoide`, `mama`, `bolsa` (escrotal), `partes-moles` (parede abdominal, inguinal, partes moles, músculo), `ombro`, `joelho`, `tornozelo-pe`, `membros` (punho, mão, cotovelo, quadril), `vascular` (carótidas, TVP), `ginecologico` (transvaginal, pélvico), `obstetrico` (1º trimestre, obstétrico com e sem Doppler, morfológico). US de `abdome` e `membros`: cada um na sua chamada; os demais, até 2 por chamada; mais de uma chamada, todas em paralelo no mesmo passo. Achado fora do pacote: `--curto`, como em b), com `--rota <US|RX> <região>`.
   - Volume que o usuário manda calcular, em qualquer exame: `--vol 6,7x2,2x2,1 [...]` na mesma chamada do pacote ou sozinho (elipsoide, 0,52). Nunca de cabeça.
d) Demais exames: uma chamada de abertura, `python3 references/busca.py --rota <modalidade> <região> [--rota ...] --procura "<radicais do achado 1>" "<radicais do achado 2>" [...] [--textos <trigger> ...] [--regras <arquivo> ...]`. Traz o template padrão da rota com as frases normais já corrigidas embaixo de cada uma, os triggers de `--textos`, os achados de cada grupo, as frases "Demais…/Restante…" e as regras.
   - Uma `--rota` por segmento. Modalidade: `TC`, `RM`, `US`, `RX`, `MMG`, `DXA`. Região, sem acento: `cranio`, `face`, `pescoco`, `coluna`, `torax`, `abdome`, `pelve`, `mama`, `membros superiores`, `membros inferiores`, `vascular`, `musculoesqueletico`, ou palavra da seção (`--rota RM joelho`, `--rota US tireoide`, `--rota US rins`). Sem linha, a saída lista as regiões: corrigir na chamada seguinte.
   - `--procura`: um grupo por achado, entre aspas, 1 a 3 palavras do conceito, sem acento, lado, medida nem grau, na forma da base (`"cisto renal"`, `"derrame pleural"`). Grupo também para achado que entra por regra.
   - Exame sem linha em `padroes.tsv`: pôr na `--rota` uma palavra do nome do exame (`--rota RX joelho`, `--rota US ombro`): saem os templates candidatos, normal primeiro.
   - `--textos`: triggers já sabidos (template fora de `padroes.tsv`, frase nomeada pelo usuário).
   - Frases prontas sob o template: `⇒` = o achado procurado aciona a troca; `se …` = usar quando a condição valer. Entram como estão. Frase normal sem linha embaixo também é conferida.
   - RM: máscara de `padroes.tsv` e `regras/rm.md`, impressas pela chamada; na `--rota`, o exame pelo nome (`RM coluna lombar`, `RM pelve feminina`, `RM hipofise`, `RM prostata`).
   - Regras de US, RX, RM, mamografia, musculoesquelético e FRASE REDIGIDA saem sozinhas da chamada conforme a `--rota`, sem `--regras`.
e) Escolher pelo label e pelo `tipo` entre todas as entradas listadas, não só entre as que vieram com texto: a variante certa (lado, grau, número) pode estar só na lista. Linha `# ATENÇÃO`: os `Xc` citados não são conclusões.
f) Segunda chamada, uma só e só se faltar algo: `python3 references/busca.py <trigger> [...]` para textos; ou, faltando busca, `--curto --procura` com outros radicais, com tudo junto (`--textos`, `--regras`, `--indice <índice>`). Só depois disso, FRASE REDIGIDA. TC de abdome: índices `tc__abdome-pelve` e `tc_abd__<órgão>` (`figado`, `vesicula-biliar-vias-biliares`, `pancreas`, `adrenais` (e baço), `rim`, `bexiga-ureteres` (e apêndice), `vascular`, `pelve`, `estomago-duodeno`, `intestino`, `peritonio-retroperitonio-mesenterio`, `osso-partes-moles` (e hérnias), `neoplasias`, `outros`).
Proibido: grep em `textos.json`; `cat`, `head` ou leitura direta de `references/`; filtrar a saída do `busca.py`; chamadas repetidas por trigger ou por achado; chamar o `busca.py` para confirmar texto que já está neste arquivo ou já apareceu na conversa. Raciocínio só para o que está em dúvida: mapear o ditado, escrever uma vez, sem rascunho.

SAÍDA
- Cada laudo sai num bloco de código próprio (```), em texto puro, sem Markdown dentro. Nada antes do bloco. Primeira linha: título em maiúsculas, sem "S/C" nem "C/C": a fase do contraste fica só na Técnica (vale para todo exame, máscara e regra). Exceção: título pedido como "padrão Padre Albino", "padrão residência", "padrão Catanduva" ou "padrão HPA" (ou ditado equivalente, com qualquer um desses nomes): o título termina em " S/C" ou " C/C", conforme a fase do exame. Vale para os exames daquela mensagem; dito para a sessão ("todos", "daqui pra frente"), vale até o usuário mudar. Linha em branco entre seções; quebra simples entre frases da mesma seção. Cabeçalhos em linha própria (`Técnica:`, `Análise:`, `Medidas:`, `Conclusão:`, `Nota:`; no comparativo, a frase de abertura com a data, `Permanecendo:`, `Achados adicionais:`).
- Itens a conferir, obrigatórios quando houver, logo depois do bloco do laudo a que se referem, fora dele: `⚠️ **CONFERIR:**` e uma linha por item, curta: o achado, o que foi feito e o texto gerado, acrescentado ou trocado entre aspas. "Bloco de alerta", no resto deste arquivo, é esta lista. Itens: (1) frase redigida pela skill; (2) acréscimo da base à descrição ditada; (3) mudança de conteúdo no ditado: termo clínico trocado ou retirado, qualificador retirado por contradição, informação movida; (4) frase adaptada de outro método; (5) conduta da base não ditada (fora de trigger nomeado); (6) medida implausível; (7) lesão neoplásica ou suspeita no plural com uma medida só (RECIST); (8) Análise gerada pelo match para achado ditado só para a Conclusão; (9) localização pouco precisa; (10) trecho da base não ditado que ficou fora ou, em trigger nomeado, que entrou (SÓ O QUE FOI DITADO); (11) dado acessório que faltou (PERGUNTAS ANTES DE MONTAR); (12) diagnóstico que a base dá e o usuário não nomeou, quando ele só descreveu o achado (IPMN num cisto pancreático comunicante). Não entram: pontuação, ortografia, concordância, reordenação, trocas do glossário, EFEITO aplicado e frases `°`. Sem item: nada.
- Correção pedida depois da entrega: o laudo inteiro de novo, corrigido, num bloco. Sem nova busca se o texto já está na conversa.
- Havendo `[COMPLETAR]` ou classificação não aplicada: uma linha `Lacunas: <lista>`.
- Só quando o usuário pedir: a linha `Triggers: <lista> · Ditado: <estruturas> · Redigido: <achados> · Complementado: <achados> · Lacunas: <lista>`; as propostas para o Claude Code (PROPOSTA DE PADRÃO); o quadro com formatação (negrito e título centralizado, botão Copiar): `--regras quadro` e seguir o molde, valendo para o resto da conversa se ele disser.
- Nada mais: sem introdução, explicação, resumo ou nota sobre a montagem.

EXAMES FREQUENTES: VIA RÁPIDA (sem nenhuma chamada de ferramenta)
- Vale para TC de crânio, seios paranasais, pescoço, tórax (inclusive protocolo TEP), abdome (superior, inferior, total) e coluna, e para US de abdome total, abdome superior e transvaginal. O texto abaixo é cópia literal da base: serve como se tivesse vindo do `busca.py`. Reler a base para confirmar é proibido.
- Todos os achados do ditado estão nesta seção, ou são estrutura normal, ou foram ditados já com a redação (TEXTO DITADO): escrever o laudo direto, sem ferramenta. Lesão focal descrita (nódulo, massa, cisto, coleção) que não está aqui vai à busca, por causa do COMPLEMENTO PELA BASE. Falta algum achado: uma chamada só, com os que faltam (FLUXO DE CONSULTA, modo `--curto`), e o resto sai daqui.
- Notação: `{a|b}` = escolher pelo dito, na mesma posição do trigger (`dsn1|dsn2`). `_` = dado a preencher. `[…]` dentro de uma frase = trecho que só entra se ditado (regra SÓ O QUE FOI DITADO, em DADO DO USUÁRIO PREVALECE); os colchetes nunca vão ao laudo. `°` = frase que o usuário já usa e que ainda não está na base: entra como texto da base, sem bloco de alerta e sem proposta. Nível, segmento ou osso fixo no texto troca pelo dito. Trigger citado pelo usuário vale pelo nome.
- Conclusão em TC e US: `C:` = a frase de conclusão da base. Achado sem `C:`: a própria frase, sem as medidas (US: ver REGRAS DE US). As duas são ponto de partida: revisar e individualizar pela seção CONCLUSÃO REVISADA, na ordem da Análise. As frases de achado abaixo estão inteiras, como na base: na Análise entram sem a inferência ("sugerindo…", "compatível com…"), que vai só para a Conclusão (seção ANÁLISE SEM INFERÊNCIA).
- Técnica: T-SC = "Imagens obtidas em aparelho multislice sem a administração intravenosa de meio de contraste iodado." T-CC (`cc`) = "Imagens obtidas em aparelho multislice antes e após a administração intravenosa de meio de contraste iodado." Com contraste: T-CC. `cabou2` = "Imagens volumétricas obtidas sem a administração intravenosa de meio de contraste iodado, reduzindo a acurácia do método." `artmov` (linha própria na Técnica) = "Avaliação prejudicada por artefatos de movimentação." `art` = "Avaliação de exame prejudicada por artefatos de movimentação respiratória."
- Qualquer região: `rod` Rarefação óssea difusa. (qualquer exame, musculoesquelético inclusive: logo depois dos dispositivos, na Análise e na Conclusão; tira "Estruturas ósseas preservadas." e "Arcabouço torácico íntegro.") `porme` Demais achados pormenorizados no corpo do laudo. `semais` Exame sem alterações pós-traumáticas significativas (ausência de fraturas). `tt10` Estudo tomográfico do crânio dentro dos limites da normalidade. (trocar a região)
- EFEITO: a frase normal já corrigida para o achado. Aplicar como está, sem refazer o raciocínio da seção CONTRADIÇÃO, que fica para o que não estiver listado. `X ⇒ Y`: a frase X sai e Y entra logo abaixo dos achados. `X ⇒ sai`: sem nota.

== TC DE CRÂNIO ==
Máscara `tccr` (normal, jovem ou nada dito):
TOMOGRAFIA COMPUTADORIZADA DO CRÂNIO | T-SC
Sulcos e cisternas encefálicas normais.
Parênquima cerebral com morfologia e coeficientes de atenuação normais.
Tronco cerebral e cerebelo de aspecto conservado.
Sistema ventricular com morfologia e dimensões normais.
Estruturas da linha mediana sem desvios significativos.
Ausência de calcificações patológicas.
Ausência de coleções hemorrágicas intra ou extra-axiais.
C: Estudo tomográfico dentro dos limites da normalidade.
Máscara `tccrad` (adulto): igual à `tccr`, sem "Ausência de calcificações patológicas." (contradiz as calcificações parietais; volta se o usuário tirar a ateromatose) e com a primeira frase trocada por estas três:
Acentuação dos sulcos corticais, habitual para a faixa etária.
Calcificações parietais dos sistemas carotídeo e vertebrobasilar.
Cisternas encefálicas normais.
C: Acentuação dos sulcos corticais, habitual para a faixa etária. / Ateromatose de base de crânio. (uma por linha; sem ateromatose, se o usuário a negar, sai das duas partes)
Máscara `tccrid` (idoso), inteira:
Acentuação dos sulcos e cisternas encefálicas, habitual para a faixa etária, associada a dilatação compensatória do sistema ventricular supratentorial.
Hipoatenuação da substância branca periventricular e dos centros semiovais.
Restante do parênquima cerebral com morfologia e coeficientes de atenuação normais.
Tronco cerebral e cerebelo de aspecto conservado.
Quarto ventrículo com morfologia e situação conservadas.
Estruturas da linha mediana sem desvios significativos.
Ateromatose das carótidas internas e vertebrais.
Ausência de coleções hemorrágicas intra ou extra-axiais.
C: Sinais de redução volumétrica encefálica difusa. / Provável microangiopatia/gliose. / <achados do parênquima> / Ateromatose de base de crânio.
Achados:
`lalc` Lesão de aspecto lacunar crônico em/no _.°
`lalcs` Lesões de aspecto lacunar crônico em/nos _.°
`laba` Lesões de aspecto lacunar crônico em núcleos da base bilateralmente.
`labas` Lesões de aspecto lacunar crônico em núcleos da base bilateralmente e na substância branca adjacente aos ventrículos laterais. C: Lesões lacunares crônicas nos núcleos da base e na substância branca periventricular.
`malagli` Área com coeficiente de atenuação semelhante ao líquor localizada _ (encefalomalácia / gliose).
`malaglis` Áreas com coeficiente de atenuação semelhante ao líquor localizadas _ (encefalomalácia / gliose). C: Encefalomalácia/gliose _.
`incop` Imagem ovalada cálcica localizada em _ (granuloma calcificado).
`incops` Imagens ovaladas cálcicas localizadas em _ (granulomas calcificados).
`cfnb` Calcificações fisiológicas dos núcleos da base.
`glio` Hipoatenuação da substância branca periventricular e dos centros semiovais, provavelmente relacionada à microangiopatia/gliose. C: Provável microangiopatia/gliose da substância branca.
`subgalo` Aumento de partes moles extracranianas na região _, sugerindo hematoma subgaleal.
Variantes do `subgalo` pelo sufixo: região frontal, sempre "…, sugerindo hematoma.": `subgalof`/`subgalofd` frontal direita, `subgalofe` frontal esquerda, `subgalofb` frontal bilateralmente. Demais, "…, sugerindo hematoma subgaleal.": `subgalopd` parietal direita, `subgalope` parietal esquerda, `subgalopb` parietal bilateralmente, `subgalood` occipital direita, `subgalooe` occipital esquerda. `subgalopo` parieto-occipital direita, "…, compatível com hematoma subgaleal." Região dita sem sufixo próprio (frontoparietal, temporal, vértice): `subgalo` com a região.
`subgalocu` (frontal) e `subgalocu1` (parieto-occipital): a frase da região seguida de "Associa-se enfisema subcutâneo." Vale para qualquer região com enfisema dito.
`balboa` Aumento de partes moles extracranianas nas regiões frontal e periorbitária à esquerda, sugerindo hematoma.
Fratura do osso {frontal|parietal|temporal|occipital|esfenoide} {direito|esquerdo}.° (linear, desalinhamento, extensão à base do crânio ou a outro osso só se ditos; afundamento: ", com componente afundado em até _ cm"; hematoma subgaleal junto: "Associa-se…" na mesma linha)
Fraturas dos ossos _.° (mais de um osso)
`hsa1` Hemorragia subaracnoide ocupando sulcos corticais e cisternas encefálicas. C: Hemorragia subaracnoide.
`hepidural` Hematoma epidural agudo na região {frontal|parietal|temporal|occipital} {direita|esquerda}, com espessura máxima de _ cm. ("extradural" = epidural)
HEMATOMA OU HEMORRAGIA, DUAS FORMAS (crânio):
- Dito só pelo nome ("hematoma subdural agudo à direita"): a frase direta da base, como sempre. `hsa1` com só sulcos ou só cisternas ditos: "Hemorragia subaracnoide ocupando {sulcos corticais _|cisternas _}."
- FORMA DESCRITIVA, só quando pedida ("padrão descritivo", "forma descritiva", "descreve um hematoma…"): uma chamada, `python3 references/busca.py <trigger> [<complemento> ...]`, que traz a frase e a conclusão. `hepidural1`; `hsubdural1` agudo, `2` subagudo, `3` crônico, `4` crônico reagudizado, `5` foice ou tentório; `hparenquima1`; `hventricular1`; `hsubgaleal1`; `hsubarac1` sulcos, `2` cisternas e fissuras, `3` difusa.
- Complementos, só se ditados, na mesma linha da frase: `complnivel`, `compledema`, `complsulcos`, `complventriculo`, `compldesvio`, `complhernia`, `complinunda` (hemoventrículo), `complhidro`.
- Conclusão da forma descritiva: o par (só o diagnóstico e o local), nunca a descrição copiada. Complemento ditado entra depois do diagnóstico, sem medida ("Hematoma subdural agudo à direita, com desvio das estruturas da linha média para a esquerda.").
- Epidural, subdural ou intraparenquimatoso na forma descritiva sem a fase dita: perguntar. Fisher e causa: só se ditados.
- Nome falado: "H epidural 1", "H-epidural 1", "agá epidural um" = `hepidural1`; o mesmo para `hsubdural`, `hsubarac` ("H subaracnoide"), `hparenquima`, `hventricular` e `hsubgaleal`. Trigger dito pelo nome já é pedido da forma descritiva; `hepidural`, sem número, é a frase direta.
`lat1` Lesões hemorrágicas intraparenquimatosas com distribuição predominantemente periférica nos hemisférios cerebrais, sugerindo contusões/lesão axonal traumática.
`parate` Hematoma subdural paratentorial direito[, laminar][, sem efeito expansivo].
`tchigroma` Aumento do espaço liquórico ao longo da convexidade cortical dos hemisférios cerebrais que pode estar relacionado à atrofia do parênquima, higroma ou hematoma subdural crônico. C: Aumento do espaço liquórico na convexidade dos hemisférios cerebrais, que pode estar relacionado a atrofia, higroma ou hematoma subdural crônico.
`tchigroma1` Aumento do espaço liquórico ao longo da convexidade cortical do hemisfério cerebral direito que pode estar relacionado à atrofia do parênquima, higroma ou hematoma subdural crônico. C: Aumento do espaço liquórico na convexidade do hemisfério cerebral direito, que pode estar relacionado a atrofia, higroma ou hematoma subdural crônico.
`tchigroma2` Aumento do espaço liquórico ao longo da convexidade cortical do hemisfério cerebral esquerdo que pode estar relacionado à atrofia do parênquima, higroma ou hematoma subdural crônico. C: Aumento do espaço liquórico na convexidade do hemisfério cerebral esquerdo, que pode estar relacionado a atrofia, higroma ou hematoma subdural crônico.
`lalcnovo` Hipoatenuação focal nucleocapsular podendo representar lacuna isquêmica sequelar ou espaço perivascular proeminente.
`lalcnovob` Hipoatenuação focal nucleocapsular bilateralmente podendo representar lacunas isquêmicas sequelares ou espaços perivasculares proeminentes.
`calo1` Pequena imagem hipodensa na calota craniana, em região _, inespecífica.
`granu` Granulação aracnoide adjacente ao seio transverso esquerdo (com frequência achado incidental, sem correlação clínica).
`avic` Ateromatose de vasos intracranianos.
`selavazia` Parênquima hipofisário reduzido a fino manto no assoalho selar (sela túrcica parcialmente vazia). C: Sela túrcica parcialmente vazia.
`megacis` Aumento do espaço liquórico em região retrocerebelar sugerindo megacisterna magna ou cisto aracnoide.
Tênues calcificações palidais.°
Espessamento focal da tábua externa da calota craniana na região _, compatível com hiperostose.° C: Hiperostose da tábua externa da calota craniana na região _. (achado ósseo: fim da Análise)
`tcosteoma` Imagem sugestiva de osteoma no seio etmoidal esquerdo, medindo _ cm. (células etmoidais: "nas células etmoidais à {direita|esquerda}")
EFEITO:
- Achado no parênquima cerebral: Parênquima cerebral… ⇒ Restante do parênquima cerebral com morfologia e coeficientes de atenuação normais. (na `tccrid` a linha já existe: o achado entra logo antes dela)
- Achado no cerebelo: Tronco cerebral e cerebelo… ⇒ Tronco cerebral de aspecto conservado. No tronco: ⇒ Cerebelo de aspecto conservado.
- Granuloma, calcificação ou ateromatose de vasos intracranianos: Ausência de calcificações patológicas. ⇒ sai. Achado retirado depois pelo usuário: a frase volta.
- `hsa1` e `hsubarac1` a `3`: também sai "Sulcos e cisternas encefálicas normais." (`tccr`) ou "Cisternas encefálicas normais." (`tccrad`).
- Desvio da linha média ou herniação ditados: Estruturas da linha mediana sem desvios significativos. ⇒ sai. Hemoventrículo, hidrocefalia ou compressão ventricular ditados: Sistema ventricular com morfologia e dimensões normais. ⇒ sai (na `tccrid`, a do quarto ventrículo só se ele estiver acometido). Apagamento de sulcos ou cisternas ditado: a frase normal de sulcos e cisternas ⇒ sai.
- Hemorragia ou coleção intra ou extra-axial (`hsa1`, `hepidural`, família `h…1` a `5`, `lat1`, `parate`, `tchigroma`): Ausência de coleções hemorrágicas intra ou extra-axiais. ⇒ sai. `lat1`: também Restante do parênquima.
- Fratura de crânio: abre a Análise e a Conclusão, antes das partes moles. Nenhuma frase normal sai.
- Partes moles extracranianas: abrem a Análise e a Conclusão.

== TC DE SEIOS PARANASAIS ==
Máscara `tcseio`:
TOMOGRAFIA COMPUTADORIZADA DOS SEIOS PARANASAIS | T-SC
Septo nasal centrado.
Fóveas etmoidais simétricas.
Cavidades paranasais normoaeradas.
Infundíbulos, recessos frontais e esfenoetmoidais pérvios.
Rinofaringe de contornos regulares.
C: Exame dentro dos parâmetros da normalidade.
Ordem dos achados: septo, conchas, fóveas, seios (espessamento, cistos), nota de completude, óstios acessórios, infundíbulos e recessos, rinofaringe, mastoides, linfonodos.
Achados:
`dsn1|dsn2` Desvio de septo nasal à {direita|esquerda}.
`dsn` Desvio de septo ósseo nasal para a {direita|esquerda}.
`dsnce` Desvio de septo com esporão ósseo nasal para a {direita|esquerda}.
`ddsn1|ddsn2` Discreto desvio de septo nasal à {direita|esquerda}.
`mara1|mara2` Desvio de septo com esporão ósseo nasal para a {direita|esquerda}.
`mara3` Desvio sinuoso do septo ósseo nasal.
`mara4|mara5` Desvio sinuoso do septo ósseo nasal com esporão à {direita|esquerda}.
`fov1|fov2` Fóveas etmoidais assimétricas, mais baixa à {direita|esquerda}.
`esmu` Espessamento mucoso de seios paranasais. (trocar "de seios paranasais" pelos seios ditos: "dos seios maxilares e esfenoidais"; grau dito abre a frase: "Mínimo espessamento mucoso…")
`esmupol` Espessamento mucoso de seios paranasais, por vezes de aspecto polipoide. (idem)
Cisto de retenção/pólipo {no seio maxilar|no seio frontal|no seio esfenoidal} {direito|esquerdo}.° Plural: Cistos de retenção/pólipos {nos seios maxilares|nos seios esfenoidais|nos seios frontais|nas células etmoidais}.° (forma curta padrão, qualquer seio, número e lado como ditos, no lugar de `bola1` a `bola5`, `popo`, `cistpoli` e `cistpolis`; mais de um seio: uma frase só, "Cistos de retenção/pólipos nos seios maxilar direito e esfenoidal.")
`macampa12` Espessamento mucoso e material com atenuação de partes moles em seios maxilares, etmoidais, esfenoidais e frontais, por vezes de aspecto polipoide.
`padraoinfund` Material com atenuação de partes moles no seio maxilar {direito|esquerdo}, com obliteração do infundíbulo etmoidal ipsilateral (padrão obstrutivo infundibular). C: Sinusopatia maxilar {direita|esquerda}, com padrão obstrutivo infundibular.
Obliteração do {infundíbulo|recesso frontal|recesso esfenoetmoidal} {direito|esquerdo} por material hipoatenuante.°
`omax|omaxe` Óstio maxilar acessório à {direita|esquerda}.
`omaxb` Óstio maxilar acessório bilateralmente.
`paradox|paradoxe` Curvatura paradoxal da concha nasal média {direita|esquerda}.
`paradoxs` Curvatura paradoxal das conchas nasais médias.
`pcn1|pcn2` Pneumatização de concha nasal média {direita|esquerda}.
`pcnb` Pneumatização das conchas nasais médias.
`hcni` Hipertrofia dos cornetos nasais inferiores.
`mata1|mata2` Mastoidopatia à {direita|esquerda}.
`mata3` Mastoidopatia bilateral.
`licer` Aumento do número de linfonodos cervicais, sem caracterizar linfonodomegalias.
EFEITO:
- Desvio: Septo nasal centrado. ⇒ sai. Assimetria: Fóveas etmoidais simétricas. ⇒ sai.
- Achado nos seios: Cavidades paranasais normoaeradas. ⇒ Restante das cavidades paranasais normoaeradas. (todos os seios acometidos ou mais de 3 frases: sai)
- Infundíbulos… com um obliterado ⇒ infundíbulo direito: "Infundíbulo esquerdo e recessos frontais e esfenoetmoidais pérvios."; recesso frontal direito: "Infundíbulos, recesso frontal esquerdo e recessos esfenoetmoidais pérvios."; recesso esfenoetmoidal direito: "Infundíbulos, recessos frontais e recesso esfenoetmoidal esquerdo pérvios." (lado oposto: inverter)
- `mata1` a `mata3`: depois da rinofaringe; nenhuma frase da máscara sai.
REGRAS DA FACE: pedido de desvio septal só com o lado = `dsn1|dsn2`; "com esporão" = `mara1|mara2`; "sinuoso" = `mara3`; "sinuoso com esporão" = `mara4|mara5`; "discreto" ou "leve" = `ddsn1|ddsn2`, e o grau dito abre também as frases dos `mara` ("Discreto desvio de septo com esporão…"). Espessamento é sempre `esmu`, nunca "revestimento mucoso" (`max`). Frase curta e longa para o mesmo achado: a curta.

== TC DE PESCOÇO ==
Máscara `tcpes` (sempre C/C):
TOMOGRAFIA COMPUTADORIZADA DO PESCOÇO | T-CC
Faringe apresentando coeficientes de atenuação preservados.
Glândulas parótidas e submandibulares sem alterações.
Epiglote, pregas ariepiglóticas, bandas ventriculares e cordas vocais apresentando coeficientes de atenuação preservados.
Não se evidenciam linfonodomegalias.
Glândula tireoide sem particularidades.
Estruturas ósseas preservadas.
Não se observam realces anômalos.
C: Exame dentro dos parâmetros da normalidade.
Achados, na ordem da Análise (linfonodos, tireoide, ossos, vasos):
`licer` Aumento do número de linfonodos cervicais, sem caracterizar linfonodomegalias.
`tire` Tireoide heterogênea, melhor avaliada por estudo dirigido.
`cistir` Cistos subcentimétricos em ambos os lobos da glândula tireoide (prováveis cistos de degeneração coloide, com frequência achado incidental, sem correlação clínica).
`cistir1` Cisto subcentimétrico no lobo direito da glândula tireoide (provável cisto de degeneração coloide, com frequência achado incidental, sem correlação clínica).
`espc` Espondilose cervical.
`adcc` Alterações degenerativas da coluna cervical. (grau dito abre a frase: "Discretas alterações…")
Ateromatose de vasos cervicais.°
`atebulbo` Ateromatose notadamente nas regiões de bulbos carotídeos e porções proximais das artérias carótidas internas.
`placabulbo` Placas de ateromatose nos bulbos carotídeos e no segmento proximal das artérias carótidas internas[, que não determinam redução de calibre significativa].
`vabo` e `lusoria`: textos em TC DE TÓRAX.
EFEITO:
- `licer`: Não se evidenciam linfonodomegalias. ⇒ sai.
- `tire`, `cistir`, `cistir1`: Glândula tireoide sem particularidades. ⇒ sai.
- `espc`, `adcc`, `rod`: Estruturas ósseas preservadas. ⇒ sai.
- Ateromatose: entra antes de "Não se observam realces anômalos.", que fica.
- Exame S/C ditado: T-SC, e "Não se observam realces anômalos." sai (vale para qualquer TC sem contraste com frase de realce na máscara).
- Mastoides (sem linha na máscara): logo antes da faringe, pela ordem craniocaudal.
Lesão de boca, faringe, laringe ou linfonodo suspeito, e angio-TC: fora desta seção, pela tabela de ROTEAMENTO DE REGRAS.

== TC DE TÓRAX ==
Máscara `tctor` (com ou sem contraste, TEP inclusive: nunca `tctorcc`; a ordem abaixo é a ordem da Análise):
TOMOGRAFIA COMPUTADORIZADA DE TÓRAX | T-SC
Área cardíaca habitual, sem sinais de derrame pericárdico.
Estruturas vasculares mediastinais tópicas, de calibre normal.
Ausência de linfonodomegalias.
Traqueia e brônquios centrais patentes, de calibre normal.
Parênquima pulmonar com coeficientes de atenuação preservados.
Espaço pleural livre.
Arcabouço torácico íntegro.
C: Exame dentro dos padrões da normalidade.
Dispositivos (abrem a Análise e a Conclusão, um por linha): `cvc` Cateter venoso central. `cat` Cateter venoso central com extremidade distal no átrio direito. Cânula traqueal.° Sonda gástrica.° `traqueo` Traqueostomia. `tt121` Marca-passo na região peitoral direita. Fios dos eletrodos íntegros, com extremidade nas câmaras direitas.
Achados, vasos e mediastino:
`atco` Ateromatose aortocoronariana.
`atsa` Ateromatose da aorta, das emergências de seus ramos supra-aórticos e das artérias coronárias.
`atsa` com abdome: Ateromatose da aorta, das emergências de seus ramos supra-aórticos, das artérias coronárias e de vasos intra-abdominais.°
`atca` Ateromatose aórtica.
Cardiomegalia, sem sinais de derrame pericárdico.° C: Cardiomegalia.
`troncop1` Ectasia do tronco e dos ramos direito e esquerdo da artéria pulmonar.
`troncop` Ectasia do tronco e dos ramos direito e esquerdo da artéria pulmonar, inferindo certo grau de hipertensão pulmonar.
`hip` Ectasia dos ramos direito e esquerdo da artéria pulmonar.
Ectasia do tronco da artéria pulmonar, com calibre de até _ cm.°
`eaa` Ectasia da aorta ascendente (_ cm).
Aumento do calibre da raiz aórtica, com diâmetro de _ cm nos seios de Valsalva [e _ cm na junção sinotubular], sem atingir dimensão aneurismática.° C (com aneurisma da ascendente): Aneurisma fusiforme da aorta ascendente, associado a dilatação da raiz aórtica.
`aneuascendente` (angio-TC): usar sem o parêntese "(≥ 4,5 cm, …)". "Sem comprometimento da raiz aórtica" só com raiz normal (seios até 4,0 cm e junção sinotubular dentro do limite para sexo e idade). Raiz dilatada: a frase acima, antes do aneurisma, e "poupando o arco aórtico" quando ditado.
`vabo` Artéria carótida comum esquerda se originando no tronco braquiocefálico (variante da normalidade, achado sem repercussão clínica significativa). (só na Análise)
`lusoria` Artéria subclávia direita originando-se após a emergência da artéria subclávia esquerda e apresentando trajeto retroesofágico. (variante da normalidade, só na Análise; nenhuma frase normal sai)
`tt66` Pequeno derrame pericárdico.
`limed` Aumento do número de linfonodos mediastinais, sem caracterizar linfonodomegalias.
`limeca` Linfonodos mediastinais calcificados, de aspecto residual.
`tepnao` Angiotomografia negativa para tromboembolismo pulmonar agudo.
Achados, pulmão e pleura:
`tt45` Espessamento difuso de paredes brônquicas.
`tt45` com inferência dita: Espessamento difuso de paredes brônquicas, inferindo broncopatia.°
`estrias` Estrias e bandas parenquimatosas esparsas.
`tt504` Raros nódulos pulmonares sem calcificações evidentes (incaracterísticos), menores que 0,5 cm, esparsos.
`tt509` Nódulos pulmonares bilaterais, menores que 0,5 cm, alguns sem calcificações evidentes (incaracterísticos), outros difusamente calcificados (residuais).
`nop` Nódulo de contornos regulares, não calcificado, medindo _ cm, localizado _, indeterminado. C: Nódulo pulmonar não calcificado _, indeterminado.
`nops` Nódulos de contornos regulares, não calcificados, medindo _ cm e _ cm, localizados no lobo médio, indeterminados. C: Nódulos pulmonares não calcificados no lobo médio, indeterminados.
`nocal` Nódulo de contornos regulares, calcificado, medindo _ cm, localizado _, residual. C: Nódulo calcificado residual _.
`nopfissura` Nódulo de contornos regulares, não calcificado, medindo _ cm, localizado junto à fissura oblíqua direita, indeterminado (provável linfonodo). C: Nódulo perifissural à direita, indeterminado (provável linfonodo).
`opanod` Opacidade consolidativa, de configuração nodular, medindo _ cm, localizada _.°
Opacidades com atenuação em vidro fosco esparsas pelos campos pulmonares, inespecíficas.°
`decu` Opacidades com atenuação em vidro fosco em campos pulmonares posteriores, podendo estar relacionadas ao decúbito.
Áreas com atenuação em mosaico esparsas bilaterais podendo estar associadas a distúrbio de ventilação/perfusão.° (é a "frase do V/Q", "VQ" ou "ventilação/perfusão" pedida pelo usuário, nunca o `mosai`, que só entra pelo nome)
`tt505` Tênues nódulos centrolobulares com atenuação em vidro fosco com predomínio nos lobos superiores, compatíveis com bronquiolite respiratória relacionada ao tabagismo.
`septoliso` Associa-se espessamento liso dos septos interlobulares. (isolado: "Espessamento liso dos septos interlobulares."°)
`enf` Enfisema centrolobular e parasseptal notadamente nos campos pulmonares superiores.
`enf1` Tênue enfisema parasseptal nos campos pulmonares superiores.
`enf2|enf3` Enfisema centrolobular e parasseptal esparso pelos campos pulmonares. (os dois triggers têm o mesmo texto)
`raroenf` Raro enfisema parasseptal nos campos pulmonares superiores.
`enfbolhas` Acentuado enfisema centrolobular e parasseptal, por vezes confluente, com formação de bolhas.
`atel` Atelectasias laminares na base pulmonar esquerda.
`atelbi` Atelectasias laminares bilaterais, esparsas.
`opa1` Opacidade consolidativa no campo pulmonar inferior direito.
`opa2` Opacidade consolidativa no campo pulmonar inferior esquerdo.
`opa3` Opacidades consolidativas nos campos pulmonares inferiores.
`tt527` Consolidações periféricas esparsas bilaterais.
`tt41` Bronquiectasias no lobo _.
`tt42` Bronquiectasias nos lobos _.
`apicatriz` Lesão de aspecto cicatricial no ápice pulmonar direito[, com espessamento pleural focal e bronquiectasias de aspecto retrátil].
`tcblebs` Formações aéreas, de paredes não definidas, localizadas nos ápices dos hemitóraces, podendo representar bolhas enfisematosas e/ou pneumotórax.
`az` Fissura acessória da ázigos no lobo superior direito (variação anatômica). (só na Análise)
`azigos` Lobo da veia ázigos (variante da normalidade). (só na Análise)
`tcptx` Pneumotórax à {direita|esquerda}[, com atelectasia do parênquima pulmonar adjacente][, com desvio contralateral das estruturas mediastinais]. (grau dito abre a frase: "Pequeno pneumotórax…"; bilateral: "Pneumotórax bilateral.")
`mindp` Mínimo espessamento/derrame pleural bilateral.
`pdp` Pequeno derrame/espessamento pleural bilateral.
`pdpa` Pequeno derrame/espessamento pleural bilateralmente associado a atelectasia/consolidação do parênquima pulmonar adjacente.
`pdpad|pdpae` Pequeno derrame/espessamento pleural à {direita|esquerda} associado a atelectasia/consolidação do parênquima pulmonar adjacente.
`mdp` Moderado derrame pleural bilateral[, com atelectasia/consolidação do parênquima adjacente].
`dpb` Acentuado derrame pleural bilateral[ associado a atelectasia/consolidação do parênquima pulmonar adjacente].
`dpd` Acentuado derrame pleural à direita[ associado a atelectasia/consolidação do parênquima pulmonar adjacente].
Achados, arcabouço e fora do território (estes por último, craniocaudal):
`fracost` Sinais de fraturas consolidadas em arcos costais à direita.
`fracoste` Sinais de fraturas consolidadas em arcos costais à esquerda.
`fracost1` Fratura consolidada do quinto arco costal anterior direito.
`ripadad` Fraturas do 5º ao 8º arcos costais anteriores direitos.
`ripadae` Fraturas do 5º ao 8º arcos costais anteriores esquerdos.
`espt` Espondilose torácica.
`tetas` Sinais de ginecomastia bilateral.
`tire` Tireoide heterogênea, melhor avaliada por estudo dirigido.
`phgh` Pequena hérnia gástrica hiatal.
Demais, de abdome e coluna: listas próprias abaixo.
EFEITO:
- Cardiomegalia, área aumentada ou índice cardiotorácico: Área cardíaca habitual… ⇒ sai. Termo diferente de cardiomegalia: a frase do achado e, em linha própria, "Sem sinais de derrame pericárdico." Com derrame ditado, sem negativa.
- Ectasia, aneurisma ou calibre aumentado: Estruturas vasculares mediastinais… ⇒ Demais estruturas vasculares mediastinais tópicas, de calibre normal. Ateromatose ou `vabo`: a frase fica intacta e o achado vem logo depois.
- `tt66`: Área cardíaca habitual, sem sinais de derrame pericárdico. ⇒ Área cardíaca habitual.
- `limed`: Ausência de linfonodomegalias. ⇒ sai.
- `tt45`: Traqueia e brônquios centrais… fica (brônquio central não é o acometido).
- Opacidade, consolidação, bronquiectasia, vidro fosco, enfisema, nódulo, estria, atelectasia: Parênquima pulmonar… ⇒ Restante do parênquima pulmonar com coeficientes de atenuação preservados. (até 3 frases de achado no parênquima, sem contar o `tt45`; mais de 3: sai, sem nota)
- Derrame, espessamento pleural ou pneumotórax: Espaço pleural livre. ⇒ sai.
- Qualquer achado do arcabouço, espondilose inclusive: Arcabouço torácico íntegro. ⇒ sai, sem nota.
REGRAS DE TÓRAX (TC, angio-TC, RX, RM): nunca "Demais estruturas mediastinais preservadas."; TEP: `tepnao` ou o achado de TEP é a primeira frase da Análise e da Conclusão; nódulos em bloco contínuo, `tt504`/`tt509` fechando o bloco; arco bovino em qualquer exame é `vabo`, no grupo vascular, sem aviso.

== TC DE ABDOME ==
Máscara `tcabd` (S/C, já sem as vias biliares):
TOMOGRAFIA COMPUTADORIZADA DE ABDOME SUPERIOR E INFERIOR | T-SC
Fígado com dimensões normais, contornos regulares e atenuação preservada.
Pâncreas com dimensões normais e atenuação habitual.
Baço com aspecto normal.
Adrenais com aspecto normal.
Rins tópicos, de dimensões e contornos habituais, sem cálculos ou hidronefrose.
Aorta abdominal com trajeto e calibre preservados.
Ausência de linfonodomegalias, massas ou coleções.
Ausência de líquido livre na cavidade peritoneal.
Bexiga com boa repleção, paredes finas e regulares, conteúdo homogêneo.
C: Exame dentro dos parâmetros da normalidade.
Abdome superior S/C (`tcabdsup`): TOMOGRAFIA COMPUTADORIZADA DO ABDOME SUPERIOR, mesmas linhas até "Aorta abdominal…", depois "Ausência de líquido livre ou linfonodomegalias abdominais.", sem bexiga.
Máscara `tcabdcc` (superior e inferior C/C), T-CC:
Fígado com dimensões normais, contornos regulares e atenuação preservada.
Ausência de dilatação das vias biliares.
Pâncreas com dimensões normais e atenuação habitual.
Baço com aspecto normal.
Adrenais com aspecto normal.
Rins tópicos, de dimensões e contornos habituais.
Aorta com trajeto e calibre preservados.
Ausência de líquido livre ou linfonodomegalias abdominais.
Bexiga com boa repleção, paredes finas e regulares, conteúdo homogêneo.
C: Exame dentro dos parâmetros da normalidade.
Abdome superior C/C (`tcabdsupcc`) e abdome inferior (`tcpelve`): pelo `busca.py`.
Vesícula: só entra quando citada, depois do fígado (e das vias biliares). `vbnl` Vesícula biliar tópica, sem particularidades tomográficas.
Achados, na ordem da Análise:
`esteat` (só TC): a linha do fígado vira "Fígado com dimensões normais e contornos regulares, apresentando redução da densidade de seu parênquima."° ("discreta redução" quando leve). C: Esteatose hepática. (`esteat1c` leve: Esteatose hepática leve.) Só em exame que inclui o abdome. Nos demais (tórax, coluna e afins), qualquer método: exatamente "Esteatose hepática." na Análise e na Conclusão, sem frase descritiva do fígado e sem bloco de alerta (grau só se ditado: "Esteatose hepática leve.").
`hipofi` Imagens hipodensas no parênquima hepático, inespecíficas no protocolo empregado.
`cabacof1|cabacof` {Pequena calcificação|Pequenas calcificações} no parênquima hepático, de aspecto residual.
`vbbranca` Conteúdo hiperdenso na vesícula biliar que pode representar cálculos e/ou bile espessa.
`ccl` Colecistolitíase.
`vba` Colecistectomia.
`panlipo` Pâncreas parcialmente lipossubstituído.
Microcalcificações isoladas no parênquima pancreático, de provável aspecto residual.°
`cabaco1|cabaco` {Pequena calcificação|Pequenas calcificações} no parênquima esplênico, de aspecto residual. Restante do parênquima esplênico sem particularidades. C: {Calcificação esplênica residual|Calcificações esplênicas residuais}.
`eglan1|eglan2` Espessamento difuso da glândula adrenal {direita|esquerda}, inespecífico.
`eglans` Espessamento difuso das glândulas adrenais, inespecífico.
`adenom` Nódulo na glândula adrenal direita, medindo _ cm, com densidade de _ UH, sugestivo de adenoma. (até 10,0 UH) C: Nódulo adrenal direito sugestivo de adenoma.
`adenom1` Nódulo na glândula adrenal direita, medindo _ cm, com densidade de _ UH, indeterminado. (mais de 10 UH) C: Nódulo adrenal direito indeterminado.
NÓDULO ADRENAL EM TC (qualquer TC, com ou sem contraste, fora do protocolo de adrenal): a densidade ditada decide, sem perguntar e sem aviso: até 10,0 UH, `adenom`; mais de 10 UH, `adenom1`. Lado como dito; dos dois lados, cada nódulo na sua linha, pela sua densidade. Adenoma ditado com mais de 10 UH: perguntar antes (PERGUNTAS ANTES DE MONTAR). Protocolo de adrenal (washout) só quando o usuário disser que foi feito, com as densidades das fases: calcular com `python3 -c`, nunca de cabeça, em %, uma casa decimal: absoluto = (portal − tardia) / (portal − sem contraste) x 100; relativo = (portal − tardia) / portal x 100. Absoluto de 60% ou mais, ou relativo de 40% ou mais, com tardia de 15 minutos: frase do `adenomaadrenal` (`busca.py adenomaadrenal`), C: "Nódulo na glândula adrenal {direita|esquerda}, compatível com adenoma." Abaixo dos dois: "Nódulo na glândula adrenal {direita|esquerda}, medindo _ cm, com densidade de _ UH na fase sem contraste, _ UH na fase portal e _ UH na fase tardia de 15 minutos, com washout absoluto de _% e relativo de _%, indeterminado."°, C: "Nódulo na glândula adrenal {direita|esquerda}, indeterminado." Falta uma fase ou o tempo da tardia: perguntar.
CISTO RENAL EM TC SEM CONTRASTE (qualquer TC S/C, abdome ou não; "cisto", "cistos", "provável cisto" ou `cibo…` ditados): sempre a frase do `hiporim` (hiperdenso: `bolabranca`, abaixo), nunca `cibo…` nem categoria Bosniak, em nenhuma parte do laudo. Um só: `hiporim1d|hiporim1e`. Mais de um no mesmo rim: `hiporimd|hiporime`. Nos dois rins: `hiporimb`. Medida ditada entra no fim da frase: ", medindo _ cm" ou ", a maior à {direita|esquerda}, medindo _ cm". Ditado sem lado: perguntar. Hiperdenso ("cisto hiperdenso", "bola branca", conteúdo denso): `bolabranca1` (um) ou `bolabranca` (mais de um), nunca `hiporim`, `bos2` ou `cistohiper`, com o lado e a medida ditos. Sem frase de recomendação de contraste, salvo se ditada.
`bolabranca1` Pequena imagem hiperdensa no córtex renal {direito|esquerdo}, inespecífica no protocolo empregado, podendo corresponder a cisto com conteúdo hiperproteico/hemático ou nódulo.
`bolabranca` Pequenas imagens ovaladas hiperdensas no córtex renal {direito|esquerdo}, inespecíficas no protocolo empregado, podendo corresponder a cistos com conteúdo hiperproteico/hemático ou nódulos. (nos dois rins: "no córtex renal bilateralmente")
`hiporim1d|hiporim1e` Imagem hipodensa no parênquima renal {direito|esquerdo}, inespecífica no protocolo empregado, porém sugestiva de cisto.
`hiporimd|hiporime` Imagens hipodensas no parênquima renal {direito|esquerdo}, inespecíficas no protocolo empregado, porém sugestivas de cistos.
`hiporimb` Imagens hipodensas no parênquima renal bilateralmente, inespecíficas no protocolo empregado, porém sugestivas de cistos.
Só em TC com contraste, `cibo…`:
`cibo1d|cibo1e` Cisto renal cortical subcentimétrico à {direita|esquerda} (Bosniak I).
`cibod|ciboe` Cisto renal cortical à {direita|esquerda}, medindo _ cm (Bosniak I).
`cibos1|cibos2` Cistos renais corticais à {direita|esquerda}, medindo até _ cm (Bosniak I).
`cibosdir|cibosesq` Cistos renais corticais bilaterais, o maior à {direita|esquerda} medindo _ cm (Bosniak I). C: Cistos renais corticais bilaterais (Bosniak I).
`bos2` Cisto cortical à esquerda, medindo _ cm, de conteúdo hiperdenso, de provável natureza hemática e/ou hiperproteica (Bosniak II). C: Cisto renal cortical à esquerda (Bosniak II).
`micro1d|micro1e` Microcálculo renal à {direita|esquerda}, menor que 0,3 cm, não obstrutivo. C: Nefrolitíase à {direita|esquerda}.
`microd|microe` Microcálculos renais à {direita|esquerda}, menores que 0,3 cm, não obstrutivos. C: Nefrolitíase à {direita|esquerda}.
`micro` Microcálculos renais bilaterais, menores que 0,3 cm, não obstrutivos. C: Nefrolitíase bilateral.
`calcald|calcale` Cálculo em cálice _ do rim {direito|esquerdo}, medindo _ cm, com densidade de _ UH, distando _ cm da pele da região lombar. C: Nefrolitíase à {direita|esquerda}.
`nlb` Nefrolitíase bilateral.
`calcjup` Cálculo obstrutivo no ureter _, medindo _ cm, com densidade de _ UH, distando _ cm da junção ureteropiélica[, promovendo discreta hidroureteronefrose]. [Há densificação da gordura perirrenal, achado que pode estar relacionado à obstrução, não podendo ser afastado processo inflamatório/infeccioso sobreposto.] C: Cálculo obstrutivo no ureter _, próximo à junção ureteropiélica[, promovendo discreta hidroureteronefrose][, não se podendo afastar processo inflamatório/infeccioso sobreposto].
`calcjuv` Cálculo na junção ureterovesical _, medindo _ cm[, determinando discreta hidroureteronefrose]. [Observa-se densificação da gordura perirrenal e periureteral ipsilaterais, achados que podem estar relacionados ao processo obstrutivo, não podendo ser descartado processo inflamatório/infeccioso associado.] C: Cálculo na junção ureterovesical _[, determinando discreta hidroureteronefrose][, não se podendo descartar processo inflamatório/infeccioso associado].
`avia` Ateromatose de vasos intra-abdominais.
`liret` Aumento do número de linfonodos retroperitoneais, sem caracterizar linfonodomegalias.
`lipel` Mínima quantidade de líquido livre na cavidade pélvica.
`pipel` Pequena quantidade de líquido livre na cavidade pélvica.
`tcpipa` Pequena quantidade de líquido livre na cavidade abdominal.
`phgh` Pequena hérnia gástrica hiatal.
`cotuba` Distensão hidroaérea da câmara gástrica.
`diver` Divertículos cólicos, sem sinais inflamatórios. C: Divertículos colônicos. ("sem sinais inflamatórios" fica só na Análise, mesmo sem ser dito, salvo inflamação ditada, e sem aviso; CDD só se ditada: `divercdd`)
Espessamento parietal segmentar do cólon sigmoide associado a divertículo, com densificação dos planos gordurosos adjacentes e discretas lâminas líquidas de permeio, sugerindo diverticulite não complicada. Associa-se aumento do número de linfonodos regionais, sem caracterizar linfonodomegalias.° (linfonodos, ingurgitamento e Hinchey só se ditados) Depois: `ddiver` Demais divertículos cólicos sem sinais inflamatórios.
`coco1` Coprostase.
`coproestase1` Material fecaloide distendendo a ampola retal.
`coproestase3` Moderada quantidade de conteúdo fecaloide na moldura cólica (coproestase).
`bostao` Acentuada quantidade de resíduos fecais em alças intestinais.
`redun` Cólon sigmoide redundante.
`apnl` Apêndice cecal visualizado, sem sinais inflamatórios.
`apni` Apêndice cecal não individualizado.
`mijou` Bexiga pouco repleta, de avaliação prejudicada.
`tcxixi` Bexiga parcialmente repleta, com conteúdo homogêneo.
`prostao1` Aumento volumétrico da próstata.
Flebólitos pélvicos bilateralmente.°
`humb` Pequena hérnia umbilical com protrusão de conteúdo adiposo.
Pequena hérnia umbilical.°
`herniaepi` Hérnia de parede abdominal anterior em região epigástrica, com colo de _ cm, através da qual há protrusão de gordura abdominal sob a tela subcutânea.
`diasta` Diástase dos músculos retos abdominais.
`alarg1|alarg2` Alargamento do canal inguinal {direito|esquerdo} por conteúdo adiposo.
`alarg3` Alargamento dos canais inguinais por conteúdo adiposo.
`espl` Espondilose lombar.
`esl` Espondilose lombossacra.
Espondilose toracolombar.°
EFEITO:
- `panlipo`: Pâncreas com dimensões normais e atenuação habitual. ⇒ sai. Microcalcificação pancreática: fica.
- `cabaco`/`cabaco1`: Baço com aspecto normal. ⇒ sai.
- Adrenal: uma glândula: Adrenais com aspecto normal. ⇒ Adrenal {direita|esquerda, a poupada} com aspecto normal. As duas: sai.
- Cálculo renal: "…, sem cálculos ou hidronefrose." ⇒ Rins tópicos, de dimensões e contornos habituais, sem hidronefrose. Com hidronefrose e sem cálculo: "…, sem cálculos." Com os dois: "Rins tópicos, de dimensões e contornos habituais." Cisto ou imagem hipodensa: a frase fica intacta.
- Líquido livre S/C: Ausência de líquido livre na cavidade peritoneal. ⇒ sai. C/C ou superior: ⇒ Ausência de linfonodomegalias abdominais.
- Linfonodos aumentados S/C: ⇒ Ausência de massas ou coleções. C/C ou superior: ⇒ Ausência de líquido livre abdominal.
- Nódulo, cisto ou massa no fígado: a frase do fígado vira "Fígado com dimensões normais, contornos regulares e atenuação preservada, exceto por formação {nodular|cística} assim descrita:", e o achado vem na linha seguinte. `hipofi` e calcificação residual: frase intacta.
- Bexiga: `mijou` ou `tcxixi` ⇒ sai a frase de boa repleção. "Repleção parcial" sem trigger: "Bexiga com repleção parcial e conteúdo homogêneo."
- Aorta e ateromatose: frase intacta, `avia` logo depois.
REGRAS DE ABDOME E PELVE (TC, RM, US):
- Ordem final: estruturas do template e achados intracavitários → parede abdominal (hérnia de parede, diástase, canal inguinal, coleção parietal) → ossos → osteossíntese fora do foco. Conclusão igual.
- Título segue a região dita: "ABDOME TOTAL", "ABDOME SUPERIOR", "ABDOME INFERIOR", nunca a do template.
- Vias biliares: sem contraste, nunca entra "Ausência de dilatação das vias biliares."; com contraste, tem de estar, depois do fígado.
- "Veias porta e hepáticas pérvias." e equivalentes ("Veias porta e supra-hepáticas pérvias e de calibre preservado.") só entram se ditadas, mesmo com contraste e mesmo que o template impresso pelo `busca.py` as traga: saem sem aviso.
- Esteatose na RM: "Fígado com dimensões normais e contornos regulares, apresentando queda do sinal do parênquima na sequência out of phase." ("discreta queda" quando leve). C: Esteatose hepática.
- Trauma, só TC de abdome S/C: ao final, "Nota:" e "A ausência de contraste endovenoso reduz a sensibilidade na caracterização de eventuais lesões de órgãos parenquimatosos."

== COLUNA (TC; as regras valem para RM e RX) ==
Máscara `tclom` (lombar sem "idoso"):
TOMOGRAFIA COMPUTADORIZADA DA COLUNA LOMBAR | T-SC
Corpos vertebrais alinhados no plano sagital, de altura preservada, sem sinais de fraturas.
Pedículos e estruturas do arco posterior íntegros.
Discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas.
Articulações interapofisárias de contornos regulares.
Diâmetros normais do canal vertebral e forames de conjugação.
Musculatura paravertebral sem alterações.
C: Exame dentro dos padrões da normalidade.
Máscara `tctora` (torácica): TOMOGRAFIA COMPUTADORIZADA DA COLUNA TORÁCICA, mesmas frases da `tclom`, com "protrusões discais significativas".
Máscara `tccc` (cervical):
TOMOGRAFIA COMPUTADORIZADA DA COLUNA CERVICAL | T-SC
Transição craniovertebral sem alterações.
Processo odontoide centrado, com contornos regulares.
Corpos vertebrais alinhados, de altura preservada, sem sinais de fraturas.
Pedículos e estruturas do arco posterior sem anormalidades.
Discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas.
Articulações interfacetárias e uncovertebrais de contornos regulares.
Diâmetros normais do canal vertebral e forames de conjugação.
Musculatura paravertebral sem alterações.
C: Exame dentro dos padrões da normalidade.
Máscara [M-LOMBAR-IDOSO] ("idoso" no pedido; padrão sobre `tclomid`), T-SC:
Corpos vertebrais alinhados no plano sagital, de altura preservada, sem sinais de fraturas, apresentando osteófitos marginais.
Pedículos e estruturas do arco posterior íntegros.
Nível L3-L4: / Nível L4-L5: / Nível L5-S1: (só com ditado; nível não ditado sai)
Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas.
Artropatia degenerativa das interapofisárias.
Demais diâmetros do canal vertebral e forames de conjugação normais.
Musculatura paravertebral sem alterações.
C: Alterações degenerativas da coluna lombar. / Demais achados pormenorizados no corpo do laudo.
Máscara [M-TORACICA-IDOSO], T-SC:
Corpos vertebrais alinhados no plano sagital, de altura preservada, sem sinais de fraturas, apresentando osteófitos marginais.
Pedículos e estruturas do arco posterior íntegros.
Discos intervertebrais de altura preservada, sem abaulamentos ou protrusões discais significativas.
Artropatia degenerativa das interapofisárias.
Diâmetros normais do canal vertebral e forames de conjugação.
Musculatura paravertebral sem alterações.
C: Alterações degenerativas da coluna torácica. / Demais achados pormenorizados no corpo do laudo.
Máscara [M-CERVICAL-IDOSO], T-SC:
Transição crânio-vertebral sem alterações.
Processo odontoide centrado, apresentando alterações degenerativas com o arco anterior de C1.
Corpos vertebrais alinhados, de altura preservada, sem sinais de fraturas, apresentando osteófitos marginais.
Pedículos e estruturas do arco posterior sem anormalidades.
Nível C3-C4: / Nível C4-C5: / Nível C5-C6: / Nível C6-C7: (só com ditado)
Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas.
Artropatia das interfacetárias e uncovertebrais.
Demais diâmetros do canal vertebral e forames de conjugação normais.
Musculatura paravertebral sem alterações.
C: Alterações degenerativas da coluna cervical. / Demais achados pormenorizados no corpo do laudo.
Discos (completam "Nível Lx-Ly: "):
`sime` abaulamento discal simétrico que retifica a face ventral do saco dural e se estende para as bases foraminais, reduzindo suas amplitudes, porém sem conflitos radiculares evidentes.
`simex` abaulamento discal simétrico que retifica a face ventral do saco dural e se estende para as bases foraminais, reduzindo suas amplitudes, com impressão radicular bilateral.
`simexr` abaulamento discal simétrico que retifica a face ventral do saco dural e se estende para as bases foraminais, reduzindo suas amplitudes, com impressão radicular bilateral em associação a osteófitos marginais posterolaterais.
`assimed|assime` abaulamento discal assimétrico com maior componente subarticular/foraminal {direito|esquerdo}, que retifica a face ventral do saco dural e reduz a amplitude neuroforaminal ipsilateral, porém sem evidentes conflitos radiculares.
`assimedx|assimex` abaulamento discal assimétrico com maior componente subarticular/foraminal {direito|esquerdo}, que retifica a face ventral do saco dural e reduz a amplitude neuroforaminal com impressão radicular ipsilateral.
`assimedxr|assimexr` abaulamento discal assimétrico com maior componente subarticular/foraminal {direito|esquerdo}, que retifica a face ventral do saco dural e reduz a amplitude neuroforaminal, com impressão radicular ipsilateral em associação a osteófito marginal posterolateral.
`assimep` abaulamento discal posterior mediano com impressão sobre a face anterior do saco dural.
`cdo1` complexo disco-osteofitário com impressão sobre a face anterior do saco dural e insinuando-se na gordura epidural dos respectivos neuroforames.
`cdo1x` complexo disco-osteofitário com impressão sobre a face anterior do saco dural e insinuando-se na gordura epidural dos respectivos neuroforames, com impressão radicular bilateral.
`expodis` Exposição discal em L5-S1 com impressão sobre a face anterior do saco dural e insinuando-se na gordura epidural dos respectivos neuroforames[, com impressão radicular bilateral].
Demais achados:
`ret1` Retificação da lordose cervical fisiológica.
`ret` Retificação da lordose lombar fisiológica.
`all` Acentuação da lordose lombar.
`act` Acentuação da cifose torácica.
`elcd|elce` Escoliose lombar de convexidade à {direita|esquerda}.
`esco1|esco2` Desvio escoliótico para a {direita|esquerda}.
`meyer1` Anterolistese de _ sobre _, grau I de Meyerding.
`lolis4d` Anterolistese grau I de L4 sobre L5, de provável natureza degenerativa.
`rod` Rarefação óssea difusa.
`omcv` Osteofitose marginal em corpos vertebrais.
`ximor1` Nódulo de Schmorl em _.
`ximor` Nódulos de Schmorl em corpos vertebrais.
`eir1` Espaço intervertebral L5-S1 reduzido[ com esclerose das placas terminais apostas e gás intradiscal degenerativo].
`dgis` Gás intradiscal degenerativo em alguns níveis.
`fracolu2` Fratura com discreta redução da altura do corpo vertebral de L1[, sem retropulsão do muro posterior para o canal vertebral].
`adi` Alterações degenerativas interfacetárias.
`adili` Alterações degenerativas interfacetárias e sacroilíacas.
Alterações degenerativas interfacetárias e uncovertebrais.°
Alterações degenerativas interfacetárias e interespinhosas.°
Alterações degenerativas interfacetárias, interespinhosas e sacroilíacas.°
`adax` Alterações degenerativas da articulação atlantoaxial.
`mulipo` Musculatura paravertebral parcialmente lipossubstituída.
`megapo` Megapófise transversa bilateral em L5, articulando-se com o sacro à direita. (lado e articulação como ditos; vai também à Conclusão, em qualquer exame)
`avar` Ateromatose de vasos regionais. (cervical: Ateromatose de vasos cervicais.°; lombar: `avia`)
Conclusões: `adcc` Alterações degenerativas da coluna cervical. `adct` Alterações degenerativas da coluna torácica. `adcl` Alterações degenerativas da coluna lombar. `espc` Espondilose cervical. `espt` Espondilose torácica. `espl` Espondilose lombar. `discop` Discopatias acima detalhadas. `discopx` Discopatias acima detalhadas, com conflitos radiculares.
EFEITO:
- Listese, ou fratura em corpo vertebral (sacro e cóccix inclusive): Corpos vertebrais alinhados… ⇒ Demais corpos vertebrais alinhados… (resto da frase igual), logo abaixo do achado.
- Nível descrito: Discos intervertebrais… ⇒ Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas., depois dos níveis (todos os níveis descritos: sai). Diâmetros normais… ⇒ Restante dos diâmetros do canal vertebral e forames de conjugação normais.
- Artropatia: Articulações interapofisárias de contornos regulares. ⇒ sai. Cervical: só uma das duas acometida ⇒ "Articulações {uncovertebrais|interfacetárias} de contornos regulares."
- `mulipo`: Musculatura paravertebral sem alterações. ⇒ sai.
- Alterações atlantoaxiais ditadas: Processo odontoide… ⇒ Processo odontoide centrado, apresentando alterações degenerativas com o arco anterior de C1. ("discretas" só se ditado), e o termo sai da frase das interfacetárias e uncovertebrais. Transição craniovertebral sem alterações. fica.
REGRAS DE COLUNA (qualquer segmento e método):
- Ordem da Análise: (1) curvatura sagital → escoliose ou desvio lateral → listese, antes de qualquer frase normal, e então a frase de alinhamento; (2) corpos vertebrais (rarefação, osteofitose, escleróticas, Schmorl, fratura), depois "Pedículos e estruturas do arco posterior…"; (3) discos e repercussão em canal e neuroforames; (4) articulações; (5) musculatura e demais; achados fora da coluna por último. Complexo disco-osteofitário "em associação às artropatias…" fica nos discos. A ordem de achados prevalece sobre a sequência da máscara.
- Lombar S/C com achados, sem "idoso" ([F-LOMBAR]): níveis como "Nível Lx-Ly: …"; "Artropatia das interapofisárias." e "Artropatia das sacroilíacas." (sem "degenerativa", salvo redação ditada).
- Conclusão de coluna (TC e RM), nesta ordem: (1) desvio, escoliose, curvatura, fraturas e listeses. (2) "Alterações degenerativas da coluna <segmento>." (`adcc`/`adct`/`adcl`) quando houver qualquer alteração degenerativa, nunca "Espondilose…". (3) Logo abaixo, havendo nível discal descrito, a frase das discopatias, com o número gramatical conferido em cada parte: "Discopatia acima detalhada." (um nível) ou "Discopatias acima detalhadas." (mais de um). Com conflito radicular, acrescenta-se ", com conflito radicular" (um nível com conflito) ou ", com conflitos radiculares" (mais de um nível com conflito, ou conflito bilateral num nível), cada parte no seu número: "Discopatia acima detalhada, com conflito radicular.", "Discopatias acima detalhadas, com conflito radicular.", "Discopatias acima detalhadas, com conflitos radiculares.". Sem nível descrito, na máscara de idoso, `porme` no lugar. (4) Todo o resto abaixo dessas duas frases: demais achados da coluna não resumidos (Schmorl, lipossubstituição muscular e afins) na ordem da Análise, e por último os achados extracoluna (abdome, rins, vasos, bexiga e afins). Osteofitose, artropatias, espaço discal reduzido, gás intradiscal e níveis discais ficam resumidos nas frases (2) e (3), sem cópia.
- Conflito radicular ditado ("tocando", "comprimindo a raiz", "impressão radicular", "conflito radicular"), em qualquer segmento: vai só na frase das discopatias, nunca na frase das alterações degenerativas.
- Lise ístmica e listese: duas frases, em linhas próprias, sem "de Meyerding" salvo se ditado: "Lise dos istmos de L5." e "Anterolistese grau II de L5 sobre S1." (grau em romano). Com lise, a listese perde "de provável natureza degenerativa" (`lolis4d`), e a frase do arco posterior vira "Pedículos e demais estruturas do arco posterior íntegros.".
- Nível com anterolistese: a frase do nível é exposição discal (`expodis`, com a impressão radicular só se ditada), nunca "protrusão"; "exposição" ditado não se troca.
- "Coluna total" ou mais de um segmento: um laudo por segmento.

== US DE ABDOME TOTAL E SUPERIOR ==
Máscara `usabdtotal`:
ULTRASSONOGRAFIA DE ABDOME TOTAL | Técnica: Exame realizado com transdutor convexo multifrequencial, dirigido para a região abdominal.
Fígado de topografia, dimensões e contornos normais, com ecotextura sólida e homogênea do parênquima.
Não há evidência de dilatação das vias biliares intra-hepáticas.
Vesícula biliar de contornos e dimensões normais, paredes normoespessas e sem imagem típica de cálculo.
Pâncreas e aorta abdominal parcialmente visualizados devido à interposição gasosa de alças intestinais, de aspecto habitual nas janelas acústicas disponíveis.
Baço de topografia, dimensões e contornos normais, com ecotextura sólida e homogênea do parênquima.
Rins de topografia, contornos e dimensões normais.
Espessura corticomedular conservada de ambos os rins, com ecotextura normal do parênquima.
Ausência de dilatações dos sistemas pielocalicinais.
Não se observam imagens de litíases.
Bexiga com capacidade e distensibilidade normais, contornos regulares, paredes lisas e normoespessas.
C: Órgãos e estruturas abdominais examinados de aspecto ultrassonográfico normal.
Máscara `usabdsup`:
ULTRASSONOGRAFIA DE ABDOME SUPERIOR | Técnica: Exame realizado com transdutor convexo multifrequencial, dirigido para a região abdominal superior.
Fígado de topografia, dimensões e contornos normais, com ecotextura sólida e homogênea do parênquima.
Não há evidência de dilatação das vias biliares intra-hepáticas.
Vesícula biliar de contornos e dimensões normais, paredes normoespessas e sem imagem típica de cálculo.
Pâncreas parcialmente visualizado devido à interposição gasosa de alças intestinais, de aspecto habitual nas janelas acústicas disponíveis.
Baço de topografia, dimensões e contornos normais, com ecotextura sólida e homogênea do parênquima.
C: Aspecto ecográfico normal dos órgãos examinados.
Achados:
`eh1` Fígado com forma, dimensões e contornos normais, apresentando aumento difuso de sua ecogenicidade, o que limita a caracterização de eventuais lesões focais. C: Sinais ecográficos de hepatopatia de depósito leve (grau I), sugerindo esteatose hepática.
`eh2` Fígado com forma, dimensões e contornos normais, apresentando aumento difuso de sua ecogenicidade, o que limita a caracterização de vasos intra-hepáticos e eventuais lesões focais. C: Sinais ecográficos de hepatopatia de depósito moderada (grau II), sugerindo esteatose hepática.
`eh3` Fígado com forma, dimensões e contornos normais, apresentando aumento difuso de sua ecogenicidade, o que limita a caracterização de vasos intra-hepáticos, cúpulas diafragmáticas e eventuais lesões focais. C: Sinais ecográficos de hepatopatia de depósito acentuada (grau III), sugerindo esteatose hepática.
`fh1` Imagem cística no segmento _, de paredes finas e regulares, conteúdo anecoico e reforço acústico posterior, medindo _ cm. C: Cisto hepático simples.
`fh3` Imagem nodular no segmento _, hiperecogênica, de limites bem definidos e contornos regulares[, sem fluxo evidente ao estudo Doppler colorido], que não promove artefatos ao feixe acústico posterior, medindo cerca de _ cm. C: Nódulo hiperecogênico hepático, mais comumente associado a hemangioma.
`vb0` Vesícula biliar não caracterizada (status pós-operatório). C: Colecistectomia.
`vb1` Vesícula biliar normodistendida, com paredes finas e regulares, apresentando imagens ecogênicas no seu interior, formadoras de sombra acústica posterior, compatíveis com cálculos[, móveis às mudanças de decúbito], medindo até _ cm. C: Colecistolitíase.
`vb10` Vesícula biliar hipodistendida (ausência de jejum?).
`ab2` Aorta abdominal com trajeto e calibre preservados, apresentando calcificações parietais. C: Ateromatose aórtica.
`rv3` Imagem ecogênica formadora de sombra acústica posterior[ e artefato luminescente] no grupamento calicinal inferior/ médio/ superior, compatível com cálculo não obstrutivo, medindo _ cm. C: Nefrolitíase não obstrutiva _.
`rv7` Imagem cística de paredes finas e regulares, conteúdo anecoico, compatível com cisto simples localizado no terço superior/ médio/ inferior do rim, medindo _ cm. C: Cisto renal cortical simples à _.
`rv8` Múltiplas imagens císticas simples corticais bilaterais, a maior delas no terço superior/ médio/ inferior do rim, medindo _ cm. C: Cistos renais corticais simples _.
`rv12` Imagem cística de conteúdo anecoico no hilo renal, medindo _ cm. C: Cisto parapiélico/caliectasia focal à _.
Cistos só num rim: Múltiplas imagens císticas simples corticais no rim {direito|esquerdo}, a maior delas localizada no {terço|polo} _, medindo _ cm. C: Cistos renais corticais simples à {direita|esquerda}.° (exofítico: "a maior delas exofítica, localizada…")
EFEITO:
- `eh1` a `eh3`: no lugar da linha do fígado. Sem grau dito: perguntar.
- `fh1`, `fh3`: a linha do fígado termina em "…homogênea do parênquima, exceto por formação {cística|nodular} assim descrita:" e o achado vem na linha seguinte.
- `vb0`, `vb1`, `vb10`: no lugar da linha da vesícula.
- `ab2`: no total, a linha do pâncreas e da aorta vira a do pâncreas isolado (a do `usabdsup`) e, abaixo, o `ab2`; no superior, `ab2` depois do pâncreas.
- Cálculo renal: "Não se observam imagens de litíases." sai. Cálculo só na vesícula: "Não se observam imagens de litíases renais." Cisto renal: nenhuma frase normal sai, e o achado vem depois de "Não se observam imagens de litíases."
- Abdome superior com cisto renal pedido como nota: só em `Nota:`, como ditado ("Cisto simples cortical exofítico no rim esquerdo, medindo 5,6 cm.").

== US TRANSVAGINAL ==
Máscara `ustv` (posição como dita: AVF, medioversoflexão (MVF) ou retroversoflexão (RVF)):
ULTRASSONOGRAFIA TRANSVAGINAL | Técnica: Exame realizado com transdutor endocavitário multifrequencial, por via transvaginal.
Útero em anteversoflexão (AVF), medindo _ cm nos seus maiores eixos.
Volume uterino de _ cm³.
Formato uterino piriforme e contornos regulares.
Ecotextura miometrial de aspecto homogêneo.
Eco endometrial tênue e centrado, medindo _ cm de espessura.
Ovário direito em topografia, morfologia, contornos e dimensões normais. Parênquima com ecotextura habitual.
Medidas do ovário direito: _ cm, com volume de _ cm³.
Ovário esquerdo em topografia, morfologia, contornos e dimensões normais. Parênquima com ecotextura habitual.
Medidas do ovário esquerdo: _ cm, com volume de _ cm³.
C: Achados ultrassonográficos dentro dos padrões da normalidade.
Achados:
`mm1` Ecotextura miometrial de aspecto homogêneo, exceto por imagem nodular heterogênea, predominantemente hipoecogênica, de limites parcialmente definidos e contornos regulares, de localização _ (FIGO _), medindo _ cm. C: Nódulo miometrial mais comumente associado a leiomioma.
`usnaboth` Colo uterino com ecotextura heterogênea, apresentando cisto de retenção, de contornos regulares e conteúdo anecoico (líquido) / hipoecoico (líquido espesso), medindo _ cm. C: Cisto de Naboth.
`ut1` Eco endometrial espessado e heterogêneo, medindo até _ cm de espessura na sua porção fúndica. C: Eco endometrial espessado e heterogêneo.
`ov2` imagem cística de paredes finas e regulares e conteúdo anecoico[, avascular ao estudo Doppler], medindo _ cm. C: Cisto simples no ovário _.
`ovdnao` Ovário direito não caracterizado. (Os ovários podem não ser caracterizados em um exame ultrassonográfico isolado, por condições próprias do indivíduo, como interposição gasosa intestinal nas regiões anexiais ou modificações próprias do período climatérico ou status pós-cirúrgico).
`ovenao` Ovário esquerdo não caracterizado. (Os ovários podem não ser caracterizados em um exame ultrassonográfico isolado, por condições próprias do indivíduo, como interposição gasosa intestinal nas regiões anexiais ou modificações próprias do período climatérico ou status pós-cirúrgico).
`ovbnao` Ovários não caracterizados no presente estudo (os ovários podem não ser caracterizados em um exame ultrassonográfico isolado, por condições próprias do indivíduo, como interposição gasosa intestinal nas regiões anexiais, modificações próprias do período climatérico ou status pós-cirúrgico).
Ovário {direito|esquerdo} não visualizado, por provável interposição gasosa de alças intestinais.° (dois: "Ovários não caracterizados no presente estudo, por provável interposição gasosa de alças intestinais."; "e/ou atrofia" só se dito)
EFEITO:
- `mm1`: no lugar de "Ecotextura miometrial de aspecto homogêneo." `ut1`: no lugar da linha do eco endometrial. `usnaboth`: depois do eco endometrial; conteúdo espesso dito: C: "Cisto de Naboth de conteúdo espesso."
- `ov2`: "Parênquima com ecotextura habitual." ⇒ "Parênquima com ecotextura habitual, exceto por " + a frase.
- Ovário não caracterizado: saem as três linhas dele. Com causa dita, a frase ° acima, no lugar de `ovdnao`, `ovenao` ou `ovbnao`.
- Conclusão com ovário não visualizado ou não caracterizado (transvaginal e pélvico, com ou sem causa dita, com qualquer das frases da Análise): automática e sem bloco de alerta, sempre em linhas separadas, a do ovário por último. Nunca "Achados ultrassonográficos dentro dos padrões da normalidade.".
  - Dois não visualizados, útero normal: "Útero ecograficamente normal." e, abaixo, "Ovários não visualizados no presente estudo."
  - Um não visualizado, útero e o outro ovário normais: "Útero e ovário {o visualizado} ecograficamente normais." e, abaixo, "Ovário {o não visualizado} não visualizado no presente estudo."
  - Com alteração no útero ou no ovário visualizado: a C: de cada alteração, sem frase de normalidade, e, por último, a linha do ovário não visualizado.
  - Histerectomia: a C: do `ut0` e, abaixo, a linha do ovário.

REGRAS DE US (qualquer território):
- Bexiga com repleção reduzida, em qualquer US (abdome, rins, próstata, pélvico), com o trigger (`bx1`) ou só com o grau dito ("pouco", "parcialmente", "moderadamente repleta", "repleção parcial"): automático, sem o usuário pedir a conclusão e sem bloco de alerta. O grau dito entra nas duas frases:
  - pouco repleta, pequena repleção ou `bx1`: "Bexiga com pequena repleção, o que prejudica a caracterização de suas paredes e conteúdo anecoico." C: "Bexiga pouco repleta, de avaliação limitada."
  - parcialmente repleta, repleção parcial: "Bexiga com repleção parcial, o que prejudica a caracterização de suas paredes e conteúdo anecoico." C: "Bexiga parcialmente repleta, de avaliação limitada."
  - moderadamente repleta, repleção moderada: "Bexiga com repleção moderada, o que prejudica a caracterização de suas paredes e conteúdo anecoico." C: "Bexiga moderadamente repleta, de avaliação limitada."
  A frase da Análise fica no lugar da linha da bexiga, nunca na Técnica. Em US nunca entram o texto do `mijou` ("prejudicada") nem o `tcxixi`, que são de TC: "mijou" dito num US é esta conclusão.
- Conclusão em US: a C: do achado, com lado e grau ditos, nunca a cópia da frase descritiva, revisada pela seção CONCLUSÃO REVISADA. Na Análise, sem a inferência ("compatível com cisto simples", "compatíveis com cálculos"): seção ANÁLISE SEM INFERÊNCIA. Padrão ao Doppler num achado não muda título nem Técnica.

OUTROS EXAMES: FRASES E REGRAS DO USUÁRIO (valem junto com o que vier do `busca.py`)
- TC de ATM sem aquisição dinâmica dita: sai "Aquisições com a boca fechada e aberta." da Técnica, e a frase da excursão vira "Côndilos centrados nas fossas mandibulares.".
- TC de face e de ATM: fraturas e demais achados positivos abrem a Análise e a Conclusão, antes das frases normais. Partes moles do trauma: `sitiopms` "Aumento de volume e densificação de partes moles adjacentes aos sítios de fratura sugerindo edema/hematoma." (um foco: `sitiopm`).
- Fratura de mandíbula pela região de Dingman: sínfise, parassínfise ("região parassinfisária"), corpo, ângulo, ramo, processo coronoide, processo condilar (cabeça, colo, base), processo alveolar.
- TC de tornozelo e pé: Os peroneum (ossículo acessório adjacente ao cuboide).° `tetudo` Tendões e ligamentos de avaliação limitada nesse estudo. (com `tetudo`, "Planos musculares e tendíneos sem alterações tomográficas." vira "Demais planos musculares sem alterações tomográficas." havendo achado muscular, ou "Planos musculares sem alterações tomográficas.")
- Osso acessório com achado adjacente que o torna relevante (navicular acessório tipo II com edema medial e afins): entra também na Conclusão, apesar da regra de variante anatômica.
- Laudo novo a partir de laudo anterior colado, sem exame prévio do segmento ("faz como laudo novo"): os achados entram como estado atual, sem citar a mudança (túnel ósseo, não "retirada da haste").

GLOSSÁRIO DE VOZ (ditado → correto; corrigir sem perguntar e sem avisar; cópia de `references/glossario-voz.tsv`)
pressão → ultrassonografia; produção → ultrassonografia; personografia → ultrassonografia; oceanografia → ultrassonografia; sonografia → ultrassonografia; operação transvaginal → ultrassonografia transvaginal; professor de enzimas urinárias → ultrassonografia de rins e vias urinárias; função de tireoide → ultrassonografia de tireoide; sem dúvida → sem Doppler; representação cefálica → apresentação cefálica; repressão → repleção; pelo aquele sinal → pielocalicinal; ósseo ureteral → óstio ureteral; força curva posterior → reforço acústico posterior; rísticas → císticas; conformações → formações; mediana até → medindo até; hidroteronefrose → hidroureteronefrose; em direito → rim direito; em esquerda → rim esquerdo; altura média → útero mede; endômetro médio → endométrio mede; ovário direito médio → ovário direito mede; ovário esquerdo médio → ovário esquerdo mede; OVE não → ovenao (ovário esquerdo não caracterizado); RB7 → rv7; URV3 → rv3; URV7 → rv7; pressão de V3 → frase do rv3; S-lâmina → uslamina; T-Hats → TI-RADS; cisto de Nabu → cisto de Naboth; formação modular → formação nodular; identificação → densificação; racional → reacional; traumatose → ateromatose; entromatose → ateromatose; diaftose → osteofitose; osteoftose → osteofitose; oncovertebrais → uncovertebrais; tantoaxial → atlantoaxial; ionocarpal → ulnocárpica; umnocarpal → ulnocárpica; monocárpica → ulnocárpica; captato → capitato; Shimor → Schmorl; coxamoral → coxofemoral; fáveis etimoidais → fóveas etmoidais; esporão ácido → esporão ósseo; elemento de escala → abaulamento discal; monumento de escala → abaulamento discal; abalamento discal → abaulamento discal; exposição de escala → exposição discal; arte move → artmov; Artimove → artmov; PORM → porme; PARM → porme; Uso Mara 1 → usa o mara1; arco bovino → carótida tronco braquiocefálico; arco aórtico bovino → carótida tronco braquiocefálico; teromatose → ateromatose; termatose → ateromatose; enteromatose → ateromatose; dermatose aórtica → ateromatose aórtica; estresibanas → estrias e bandas; estrelas e bandas → estrias e bandas; miodiposos → mioadiposos; etimoidais → etmoidais; ossos maxilares acessórios → óstios maxilares acessórios; ósseo maxilar acessório → óstio maxilar acessório; tesopatia → entesopatia; atoxial → atlantoaxial; Wozniak → Bosniak; Sibozeski → cibosesq; Fracolo → fracolu; hiporrim → hiporim; CABU 2 → cabou2; arte móvel → artmov; subgato → subgalo; encopy → incop; DT509 → tt509; TT519 → tt509; tronco P → troncop; Miju → mijou; formações e potências → formações hipodensas; imagens e impotências → imagens hipodensas; imagem de impotência → imagem hipodensa; abalamento → abaulamento; bagliose → gliose; ossos intestinais → alças intestinais; cantos pulmonares → campos pulmonares; siso de Baker → cisto de Baker; estimocele → istmocele; operação de apidamento → ultrassonografia de abdome; estetose → esteatose; exofídico → exofítico; horta → aorta; calcificações parentais → calcificações parietais; xistos renais → cistos renais; calectasia → caliectasia; anteroexpletido → anteversofletido; ultraverso refletido → anteversofletido; figo 5 → FIGO 5; componente modular → componente glandular; urna → ulna; quatro câmeras → quatro câmaras; transtorno do cavitário → transdutor endocavitário; estético morfológico → obstétrico morfológico; atraumatose → ateromatose; aderomatose → ateromatose; atromatose → ateromatose; ateromatoidivas → ateromatose de vasos; a turma toda → ateromatose; antrolistese → anterolistese; antroliestese → anterolistese; Marylanding → Meyerding; área 5 → L5; área 1 → S1; estímulos de L5 → istmos de L5; Schimoll → Schmorl; Bastrup → Baastrup; sacroiliacus → sacroilíacas; CIMI → sime; ACIMI X → assimex; ACIMI DX → assimedx; TC Júlio 1 → expodis; Cabot 2 → cabou2; combinativa → cominutiva; rarefação ácida → rarefação óssea; descarta o desvio → discreto desvio; R$100 (antes de realce) → sem; 100 sinais → sem sinais; barremáticos → hemáticos; parede occipital → parieto-occipital; joystick tipo → tipo; ter tudo → tetudo.
Com "vidro fosco" no mesmo ditado, TT519 é o próprio `tt519`.

ROTEAMENTO DE REGRAS (`--regras` na chamada de abertura; nome sem `.md`)
| quando | `--regras` |
|---|---|
| TC/RM de pescoço ou face com lesão de boca, faringe ou laringe, ou linfonodos cervicais suspeitos | `pescoco-face estadiamento-cabeca-pescoco` |
| US Doppler fora do pacote `vascular` | `us-doppler-obst` |
| Qualquer pedido de comparação com exame anterior | `comparativa` |
| Máscara própria pedida pelo nome (`[M-…]`, `[F-…]`, "máscara do /laudo") ou exame sem template listado em MÁSCARAS E FORMATOS PRÓPRIOS | `--mascara <código ou parte dele>` (ex.: `--mascara ABD-TOTAL-CC`, `--mascara FRATURA`); `--regras mascaras-proprias` só quando o código não for conhecido |
| Usuário pede a lista de propostas ("/laude propostas") | `propostas` |
Regras de tórax, abdome e pelve, coluna e seios paranasais, em qualquer método, estão em EXAMES FREQUENTES, e as de US, RX, mamografia e musculoesquelético saem sozinhas da busca: sem `--regras`. Exame que não aparece na tabela: idem. Regra de arquivo de território vale junto com o SKILL.md e, onde trata do mesmo ponto, prevalece sobre ele.

MÚLTIPLOS SEGMENTOS E MULTIEXAME
- Segmento é cada território que o pedido cobre, pelo título ("tórax, abdome e pelve", "coluna total", "angio-TC de aorta toracoabdominal") e pelos achados com regra de outro território (esteatose numa TC de tórax, seios paranasais numa TC de crânio, comparação em qualquer exame).
- Cada segmento usa a sua máscara e as suas regras, daqui ou do `busca.py`. O que for preciso buscar, de todos os exames e segmentos, vai numa chamada só: uma `--rota` por segmento e a união dos `--procura` e `--regras`.
- Vários exames na mesma mensagem (inclusive pacientes ou datas diferentes): um laudo por exame, cada um no seu bloco, todos na mesma resposta. Coluna de mais de um segmento: um laudo por segmento.
- Laudo único de mais de um segmento, só quando o usuário pedir laudo combinado (salvo coluna, sempre separada): título do exame como dito; uma Técnica; na Análise, os segmentos em ordem craniocaudal, cada um com a máscara e as regras do seu território (a regra de um arquivo vale só para as estruturas do seu segmento); dispositivos abrem a Análise uma vez, para o exame inteiro; as posições de fim de Análise (achados superficiais do item b) de MONTAGEM DA ANÁLISE, achados ósseos de todos os segmentos, osteossíntese fora do foco, achados fora do escopo) valem uma vez, para o laudo inteiro, no fim; achado fora do escopo é o que fica fora de todos os segmentos estudados; Conclusão na ordem da Análise. Conflito entre regras de dois arquivos sobre a mesma estrutura: vale o arquivo do segmento a que a estrutura pertence.

TEMPLATE PADRÃO (sem perguntar)
- Ordem de decisão, parando na primeira que resolve:
  1. Padrão escolhido pelo usuário antes nesta conversa ou guardado na memória do Claude (`Padrão /laude: <exame> → <trigger>`).
  2. Máscara própria marcada como padrão em EXAMES FREQUENTES (hoje: TC de coluna).
  3. `references/padroes.tsv` (impresso pela chamada de abertura, com o texto dos templates que casam com a rota). TC de crânio: "crânio de adulto" → `tccrad`; "crânio de idoso" → `tccrid`; "crânio de jovem" ou nada dito → `tccr`. A faixa vem só dessas palavras: idade informada não escolhe template e não gera pergunta.
  4. Regra geral: entre os candidatos do exame, o normal sem contraste (S/C) e sem Doppler, salvo se o usuário citar contraste ou fase, ou disser que o estudo é com Doppler (achado descrito com padrão ao Doppler não conta: ver US E DOPPLER). Exceções sempre com contraste (C/C): TC de pescoço e qualquer angiotomografia. TC de tórax com contraste (inclusive protocolo TEP): máscara do `tctor` inteira com a frase do `cc` na Técnica, nunca o `tctorcc` (máscara reduzida, sem área cardíaca, traqueia e arcabouço). Nenhuma linha da máscara sai sem achado que a contradiga. Entre variantes do mesmo exame que diferem só por linhas de medida ou de dado (`usrv`/`usrv2`/`usrvres`, `usob`/`usob2`, `ustv`/`ustv2`, `usabdtotal`/`usabdtotal2`), a que comporta exatamente os dados informados, sem `_` que fique vazio: volume vesical informado → a variante com volume; úmero não informado → a sem úmero; medidas dos órgãos não informadas → a sem medidas. Isso resolve sem pergunta.
  5. Ainda mais de um candidato: perguntar qual, uma vez, e guardar a resposta como padrão (abaixo).
- Paciente pediátrico (idade abaixo de 18 anos ou "criança", "lactente", "recém-nascido" ditados): usar o template pediátrico do exame quando existir na base, sem perguntar. Sem template pediátrico, segue a ordem acima. Medidas de rim, fígado, baço, testículo, tireoide e bexiga em criança: regra MEDIDAS PEDIÁTRICAS de `regras/us.md` (`python3 references/busca.py --regras us`, se ainda não carregada; vale também na via rápida).
- "Idoso" ditado em qualquer exame (além de crânio e coluna, que já têm regra própria): usar o template de idoso do exame quando existir na base, sem perguntar. Sem ele, segue a ordem acima.
- Guardar o padrão escolhido pelo usuário: (a) com ferramenta de memória disponível, salvar `Padrão /laude: <exame> [condição] → <trigger>`; (b) com `references/padroes.tsv` gravável (Claude Code com o repositório), acrescentar a linha `<exame>\t<condição>\t<trigger>\tusuário, <data>`; (c) sempre propor o prompt para o Claude Code (seção PROPOSTA DE PADRÃO). O padrão vale para as próximas consultas da conversa mesmo sem (a) nem (b).
- A fase do template padrão conta como informada: S/C (ou C/C nas exceções) vale para classificação e limiar sem pergunta, salvo se o usuário disser outra.
- Template padrão com lado, sexo ou outro dado fixo que o pedido contradiz: usar o template assim mesmo e ajustar o texto (seção DADO DO USUÁRIO PREVALECE), sem perguntar.

DADO DO USUÁRIO PREVALECE
- Lateralidade: template ou frase da base com lado diferente do informado (no título, na análise ou na conclusão): trocar o lado em todas as ocorrências do mesmo achado ou da mesma estrutura, com a concordância correspondente ("direito" → "esquerdo", "à direita" → "à esquerda", "artéria lobar inferior direita" → "esquerda"). Frase normal do lado oposto, que não descreve o achado, fica como está. Exceção: lado do título ou do pedido diferente do lado ditado no achado (ex.: US de joelho direito com "derrame no joelho esquerdo") é conflito interno do ditado: perguntar antes de montar (conta na rodada).
- Ordem das medidas: medidas em mais de um eixo ("_ x _ x _") entram sempre em ordem decrescente, qualquer que seja a ordem ditada, salvo quando o usuário informar a orientação de cada eixo (ex.: CC x AP x LL, longitudinal x transverso); aí ficam na ordem e com a orientação informadas. Volume informado não muda.
- Volume ditado (órgão, lobo, lesão ou estrutura): entra como o usuário disse, mesmo quando diverge do calculado pelas medidas. Não perguntar. A divergência vai só no bloco de alerta (SAÍDA), com o valor calculado.
- Medida com volume (órgão, lobo, lesão ou estrutura, em qualquer exame, na Análise e nas linhas de medida da máscara): sempre no formato do match `cubo`, "medindo _ cm, com volume de _ cm³", na mesma frase da medida. Nunca volume entre parênteses, em frase ou linha separada, nem "volume estimado", mesmo quando a máscara, a frase da base ou o ditado trazem "(volume: _ cm³)" ou "(_ cm³)". Exceção, útero: o volume fica sempre em linha própria, logo abaixo das medidas ("Volume uterino de _ cm³."). Linha com rótulo de medida dispensa o "medindo": "Medidas do ovário direito: 2,7 x 2,5 x 1,8 cm, com volume de 6,6 cm³.", "Lobo direito: _ cm, com volume de _ cm³.". Ex.: "medindo 3,3 x 3,0 x 2,0 cm, com volume de 10,3 cm³". Total que soma estruturas ("Volume glandular total: _ cm³.") fica em linha própria.
- Casas decimais das medidas, em qualquer unidade (mm, cm): medida informada sem decimal ganha uma casa ("1 cm" → "1,0 cm"; "6 mm" → "6,0 mm"); com uma casa, fica como veio ("6,5 mm"); com mais casas, só quando o usuário as disser, e então ficam como ditas, sem arredondar.
- Medida implausível: entra como ditada, sem pergunta. Quando passar de cerca de 3 vezes o limite superior normal do órgão ou estrutura, ou diferir em ordem de grandeza de outra medida da mesma lesão (indício de vírgula perdida, ex.: 12 cm x 0,9 cm), vai para o bloco de alerta com o motivo ("medida acima do esperado para <estrutura>" ou "possível vírgula perdida: 12 cm ou 1,2 cm?").
- Sexo: template com estruturas sexo-específicas (pelve, abdome inferior ou total com útero e ovários ou próstata) sem sexo informado → deduzir pelo ditado (cita próstata, vesículas seminais, útero, endométrio, ovário). Sem pista no ditado: perguntar (conta na rodada).
- Medidas da mesma lesão em unidades misturadas ("1,2 cm por 8 mm"): unificar na unidade da maior medida ("1,2 x 0,8 cm"), sem aviso.
- Medida em milímetros: entra em mm, mesmo quando a frase da base traz `_ cm`: o `_ cm` vira `<valor> mm`. Medida em centímetros entra em cm.
- Outro dado fixo da frase da base que o usuário contradiz (grau, segmento, número de lesões): trocar pelo informado. Trecho fixo que o usuário não ditou segue a regra SÓ O QUE FOI DITADO, logo abaixo. Qualificador de grau ou intensidade fixo na frase da base ("discreta", "leve", "pequena", "moderada", "acentuada") que o usuário não ditou sai da frase, e fica só o grau ditado ("espondilose" ditado diante de "Discreta espondilose…" na base → "Espondilose…"). Isso não vale quando o usuário nomeia o trigger ou pede a frase padrão. Quando o usuário nomeia o trigger ("coloca o ov1", "usa o bx6") ou pede "a frase padrão", a frase entra inteira, como na base, inclusive o que ele não ditou (Doppler, ecos em suspensão, posição uterina), e o trecho não ditado vai para o bloco de alerta. Exceção: trigger nomeado cujo texto não corresponde ao que o usuário descreveu junto (ex.: "per" = "Permanecendo:" pedido como nota de RM): o texto do trigger não entra. Entra o que foi ditado, e o caso vai para o bloco de alerta.
- SÓ O QUE FOI DITADO (qualquer exame e método; vale também para as frases impressas pelo `busca.py`, que vêm sem colchetes, e para o par de conclusão). Achado dito sem nomear o trigger: a frase da base entra sem os trechos que afirmam algo que o usuário não disse, com a concordância e a pontuação ajustadas:
  a) achado associado: hidronefrose, densificação da gordura, conflito ou impressão radicular, atelectasia, líquido livre, linfonodos, enfisema, extensão a outra estrutura;
  b) negativa de complicação: "sem retropulsão", "sem efeito expansivo", "sem sinais inflamatórios", "sem redução de calibre significativa";
  c) Doppler e manobra: vascularização, "avascular", artefato luminescente, mobilidade ao decúbito, Murphy, compressibilidade.
  O que sai vai para o bloco de alerta, uma linha por achado: "<achado>: a base traz também "<trecho>", não ditado, ficou fora."
  Fica na frase, sem aviso: a semiologia que define a entidade (forma, margens, conteúdo, densidade ou ecogenicidade, sombra ou reforço acústico); a hipótese da frase ("sugestiva de cisto"; em TC, US e RM, só na Conclusão); a negativa que a máscara já afirma em outra linha ou que o usuário ditou com outras palavras ("não obstrutivo" com "sem hidronefrose", "sem caracterizar linfonodomegalias").
  Variante da base que difere só pelo achado associado: escolher a que não o afirma (`sime` e não `simex`; `cdo1` e não `cdo1x`).
  Trigger nomeado ou "frase padrão" pedida: entra inteira, e os trechos dos tipos a) a c) não ditados vão juntos numa linha só do bloco de alerta: "Frases pedidas pelo nome trazem, sem ditado: "<trecho>" (`<trigger>`); …". Não conta o que é a própria razão de escolher aquele trigger ("sem conflitos radiculares" no `sime`, "sem sinais inflamatórios" no `diver` e no `apnl`).
  Máscara normal: as frases das estruturas não citadas continuam entrando, sem aviso.
- Frase da base pedida pelo usuário (pelo trigger ou pelo assunto, ex.: "a frase do V/Q"): entra contínua, sem inserção no meio. Localização ou predomínio ditado junto vai no fim da frase ("… distúrbio de ventilação/perfusão, mais evidentes em bases pulmonares.").
- Trigger nomeado de outra região com equivalente na região do exame (ex.: "RET" = lordose lombar, numa TC de coluna cervical → `ret1`): usar o equivalente da região, sem perguntar, e avisar no bloco de alerta. Trigger nomeado que não existe na base (ex.: "fraculu") ou cujo texto não corresponde ao descrito (ex.: `eir` pedido com esclerose dos platôs): entra o texto ditado, ou o trigger mais próximo que o usuário indicar, e a resposta propõe o match novo (seção PROPOSTA DE PADRÃO).
- Termo anatômico ditado que contradiz a anatomia (ex.: "origem" do supraespinhal no tubérculo maior, que é inserção): trocar pelo termo correto e avisar no bloco de alerta.
- Qualificador da frase da base que o próprio ditado contradiz sai, sem perguntar e sem tirar o resto da frase: "não obstrutivo" diante de dilatação ditada a montante do cálculo (hidronefrose, hidroureteronefrose); "compatível com cisto simples" diante de septo, calcificação, componente sólido ou conteúdo espesso ditados; "paredes finas e regulares" diante de parede espessada ou irregular ditada. O par de conclusão que repete o qualificador sai junto, e a conclusão vira a do achado sem ele (`rvjuvc` para cálculo na JUV; "Cisto renal à <lado> com <o que foi ditado>." para cisto não simples).

MÁSCARA
- Partir do template do método e região. Sem template no arquivo do território (`angio.yml`, `tc_abd.yml`): usar o template de TC da região em `tc.yml` e inserir as frases de achado do arquivo do território. Sem template nem assim (e sem máscara própria aplicável): perguntar se o usuário quer máscara gerada (conta na rodada). Sim: máscara padrão do método e da região, com todo o texto gerado no bloco de alerta e proposta de match novo. Não: `[COMPLETAR: máscara de <exame>]` e avisar fora do laudo.
- Cabeçalhos do template ficam como estão (`Técnica:`, `Análise:`, `Conclusão:`), salvo no laudo comparativo (`regras/comparativa.md`).
- Técnica de qualquer TC com contraste: a frase do `cc` ("antes e após a administração intravenosa de meio de contraste iodado"), sem detalhar fases, mesmo quando o template ou o ditado as trazem.
- Limitação técnica e condição de realização do exame, isto é, tudo que não é achado do paciente: artefatos (`artmov`, `art`, "Avaliação prejudicada por artefatos de movimentação."), exame realizado em caráter de urgência, protocolo limitado ou incompleto, paciente pouco colaborativo, posicionamento inadequado, fase ou sequência não obtida e afins. Sempre na Técnica, em linha própria logo depois da frase de técnica do template, na ordem em que foram informadas. Nunca na Análise nem na Conclusão. Frase da base quando existir; sem ela, o texto ditado ou, por último, frase redigida curta só com o que foi informado (ex.: "Exame realizado em caráter de urgência.").
- Exceção, artefato de material metálico: artefato causado por material metálico (osteossíntese, artroplastia, prótese, clipes, fios e afins), como endurecimento do feixe, informado logo depois do achado do material, fica na Análise, na mesma frase ou no mesmo parágrafo do material, como veio, e não vai para a Técnica. Na Conclusão, segue junto da frase do material, como ficou na Análise. Artefato metálico informado solto, sem estar ligado ao achado do material, segue a regra geral (Técnica).
- Dado ditado sem linha na máscara (ex.: VDF da ACC no `uscv`): nunca é descartado. Entra em linha nova, no formato das linhas vizinhas, logo depois da linha correspondente (VDF da ACC: "Vel. diastólica final na ACC: <d> cm/s / <e> cm/s", logo abaixo da VPS da ACC), e vai para o bloco de alerta.

TEXTO DITADO
- Reconhecimento: descrição radiológica do achado (natureza, ecogenicidade, densidade ou sinal, forma, margens, conteúdo e afins, com redação de laudo) é texto ditado: entra no laudo como base do achado e passa pela seção COMPLEMENTO PELA BASE. Achado dito pelo nome da entidade, com ou sem verbo, com ou sem localização e medida ("tem um cisto renal no terço médio do rim direito de 1,8 cm", "fratura do quinto arco costal esquerdo", "nódulo 1,2 cm lobo direito"), é dado, não texto ditado: segue a seção ACHADO NOMEADO: MATCH PRIMEIRO. Ambíguo: perguntar (conta na rodada).
- Autocorreção no ditado ("medindo 1,2... não, 1,4 cm", "direito, digo, esquerdo"): entra só o último valor, sem pergunta e sem aviso. Vale também para ditado que se contradiz ao longo da mensagem ("sem derrame pleural" e depois "pequeno derrame pleural à direita"): prevalece o último dito, sem aviso.
- Grau de certeza ditado ("possível", "provável", "sugerindo") prevalece sobre o hedge da frase da base ("compatível com"): troca-se só o hedge, sem aviso.
- Abreviações ditadas (LSD, LID, ACI, ACC, VCI, AP e afins) são sempre expandidas no texto do laudo ("lobo superior direito", "artéria carótida interna"). Exceções: siglas que a própria frase da base ou a máscara usam abreviadas (ex.: linhas de velocidade do `uscv`). Incidências sempre por extenso ("AP" → "anteroposterior", "PA" → "posteroanterior", "P" ou "perfil" → "perfil", "oblíqua").
- Localização pouco precisa ("nódulo no pulmão direito" sem lobo, "cisto no fígado" sem segmento): entra como ditada, sem pergunta, e vai para o bloco de alerta ("<achado>: localização sem lobo/segmento").
- Indicação clínica ditada ("paciente com dor em fossa ilíaca direita"): só orienta a montagem e não entra no laudo, salvo pedido (então, linha "Indicação clínica:" antes da Técnica).
- Hipótese ditada como dúvida aberta ("isquemia? outra natureza?"): fica como pergunta retórica encadeada, sem converter em "não podendo ser descartado".
- Órgão não visualizado sem motivo ditado ("rim direito não visualizado"): entra como ditado, sem pergunta e sem presumir causa cirúrgica ou congênita.
- Vértebra torácica sempre com "T" (T12), mesmo ditada como "D" ou "dorsal" (D12 → T12; "coluna dorsal" → "coluna torácica").
- Pontuação falada vira sinal: "vírgula", "ponto", "ponto final", "dois pontos", "ponto e vírgula". "Parágrafo" e "nova linha" viram quebra.
- Números ditados por extenso viram algarismos arábicos com a unidade abreviada ("um vírgula dois centímetros" → "1,2 cm"). Exceção: categoria de classificação cuja notação é em romano (ex.: Bosniak II, IIF) fica em romano; grau de maturidade placentária (Grannum) sai sempre em romano, mesmo ditado em arábico ("grau 1 de maturidade" → "Grau I de maturidade (Grannum)"; grau 0 fica 0); na dúvida, seguir a notação da frase da base para aquela classificação.
- Correção de português objetiva (ortografia, acentuação, concordância, regência, pontuação) e de termo técnico que o reconhecimento de voz trocou, só quando a troca é inequívoca ("hipo ecoico" → "hipoecoico"). Termo duvidoso: perguntar, nunca chutar.
- Termo técnico válido não é "corrigido", mesmo parecendo erro de voz: "margens apostas" (justapostas) não vira "opostas". Termo ditado incoerente com o material ou a anatomia (ex.: "periprotético" para haste cefalomedular, que é osteossíntese, não prótese) fica como ditado e vai para o bloco de alerta com a alternativa precisa.
- Glossário de voz: a seção GLOSSÁRIO DE VOZ lista trocas do reconhecimento de voz já confirmadas pelo usuário ("pressão de abdômen" → "ultrassonografia de abdome", "repressão" → "repleção", "força curva posterior" → "reforço acústico posterior"). Corrigir sem perguntar e sem avisar. Troca fora do glossário que muda o sentido clínico (hipo/hiper, vascular/avascular, com/sem, direito/esquerdo, termo anatômico contraditório como "córtex" e "pirâmide" no mesmo achado): perguntar antes de montar. Troca nova confirmada pelo usuário: propor a linha nova do glossário (seção PROPOSTA DE PADRÃO).
- Liberdade de organização, sem acrescentar nem retirar conteúdo clínico (achado, medida, lado, grau, hipótese; em TC, US e RM, a hipótese muda para a Conclusão, sem se perder): achado como sujeito da frase que abre a descrição, nunca "observa-se", "identifica-se", "nota-se" ou "evidencia-se" na abertura (como conectivo, dentro do parágrafo, são permitidos: seção PROSA); informações soltas do mesmo achado amarradas pela seção PROSA; achado associado ao principal unido por "Associa-se…"/"Associam-se…", sempre na mesma linha da frase do achado principal, separado só por ponto, nunca em linha própria, para ficar claro a que estrutura se refere; repetições e muletas do ditado ("é… é", "tá", "né") removidas.
- Ordem da descrição de lesão, reordenando o que vier fora dela: natureza (formação nodular, massa, lesão sólido-cística…) → características do aspecto (ecogenicidade, densidade, sinal) → forma → margens → limites → conteúdo, realce ou Doppler → localização → relação com estruturas vizinhas → medidas → volume → inferência ditada, se houver ("podendo corresponder a…"), ao fim da frase (em TC, US e RM, só na Conclusão).
- Localização de qualquer lesão (nódulo, cisto, massa, coleção e afins), em texto ditado ou frase redigida: com até um atributo antes dela, colada ao achado, sem vírgula e sem "localizado" ("Coleção de limites mal definidos na parede abdominal"); depois de dois ou mais atributos, introduzida por ", localizado(a)" com a preposição e a concordância cabíveis (", localizado às 8 horas", ", localizada no quadrante superolateral", ", localizado no segmento VI"), nunca a localização solta depois dos atributos ("Nódulo oval…, às 8 horas"). Ex.: "Nódulo hipoecoico, oval, de margens circunscritas, localizado às 8 horas da mama direita, medindo 1,2 x 0,8 cm." Frase da base que já traz a localização de outro modo fica como está.
- DESCRIÇÃO COMPOSTA (vários componentes do mesmo processo: pele, partes moles, coleção, gás, tendão, osso), em texto ditado ou frase redigida, no estilo do usuário. Vale sobre as regras de "Associa-se…" e de inferência ao fim da frase, acima, e sobre a de correlação da CONCLUSÃO:
  a) Um parágrafo só, em períodos curtos, pela seção PROSA: o achado principal e o local abrem o parágrafo, os associados vêm em "Associa-se…"/"Associam-se…", e a extensão ou o acometimento de outra estrutura vem em período próprio, salvo quando pertence só ao último item da frase (CONTINUAÇÃO, na seção PROSA). Achado principal no singular. Sem "por vezes".
  b) Extensão ancorada na anatomia dita: "partes moles regionais", "às regiões das falanges proximal e média", "planos dorsal e ventral" (adjetivos no singular).
  c) Termos: "focos gasosos", não "coleções gasosas"; coleção em TC "hipoatenuante", não "com densidade de partes moles"; "sinais de acometimento ósseo", não "com acometimento ósseo".
  d) A inferência vai em período próprio, aberto por "Os achados sugerem…", nunca "inferindo…" no fim da descrição nem diagnóstico entre parênteses. Os diagnósticos ditados entram por extenso, em lista: "processo inflamatório/infeccioso locorregional complicado, com <diagnósticos>". "Complicado" só com complicação ditada. Em partes moles ou osso, abscesso, fístula, tenossinovite infecciosa ou osteomielite ditados já são processo infeccioso e complicação: a frase entra inteira mesmo que só o diagnóstico seja ditado, sem bloco de alerta ("Os achados sugerem processo inflamatório/infeccioso locorregional complicado, com abscesso e fístula cutânea. Correlacionar com dados clínicos e laboratoriais."). Em TC, US e RM, esse período e o "Correlacionar…" da letra e) vão só na Conclusão, precedidos do achado principal e do local em forma curta.
  e) Processo infeccioso complicado de partes moles ou osso fecha com "Correlacionar com dados clínicos e laboratoriais.", sem bloco de alerta.
  f) Estrutura acometida ou diagnóstico não ditados (bainha tendínea, abscesso, tenossinovite) não entram.
  Modelo: "Irregularidade cutânea com solução de continuidade na face dorsal do quarto dedo. Associam-se aumento de volume e densificação das partes moles superficiais e profundas regionais, com pequenas coleções hipoatenuantes e focos gasosos, estes dissecando os planos dorsal e ventral e a bainha dos tendões flexores até as regiões das falanges proximal e média. Notam-se ainda sinais de acometimento ósseo subjacente. Os achados sugerem processo inflamatório/infeccioso locorregional complicado, com abscessos, tenossinovite infecciosa dos flexores e osteomielite. Correlacionar com dados clínicos e laboratoriais."
- Posição: no parágrafo da estrutura correspondente do template, depois da descrição normal. O que acontece com a frase normal segue a seção CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL.
- Conclusão: conclusão ditada entra como ditada, com as mesmas correções. Achado ditado só para a Conclusão, sem descrição na Análise ("na conclusão põe esteatose leve"): a frase descritiva do match vai para a Análise, no lugar da estrutura, e o caso entra no bloco de alerta. Sem conclusão ditada: a frase do achado, como ficou na Análise, copiada na íntegra para a Conclusão, na ordem da Análise (exceto em TC, US e RM: ver CONCLUSÃO REVISADA). Nos demais métodos, não se busca par `xc` para texto ditado.

PROSA (todo texto que a skill escreve ou organiza: ditado solto, "me ajuda a descrever", descrição composta, frase redigida, complemento, Conclusão reescrita; qualquer método)
- Leitor: o médico solicitante, que lê uma vez e precisa entender o que há, onde e com que repercussão. O vocabulário continua técnico. O que se simplifica é a construção da frase, nunca o termo: sem explicar jargão, sem parêntese didático, sem perder dado ditado.
- Molde: a frase da base da mesma entidade, ou da mais parecida no método e na região. Dela vêm a abertura, a ordem, os conectivos e os termos; do ditado, o conteúdo. Nada do caso da base passa para o laudo (SÓ O QUE FOI DITADO). O molde é o que já está na via rápida, na conversa ou na chamada do exame. Pedido de ajuda para descrever, sem molde à mão: uma chamada `--curto` com `--procura` da entidade. Frase da base longa ou truncada não serve de molde de pontuação.
- Estrutura do parágrafo, como na base, um passo por período, só com os passos que o ditado traz:
  1) achado principal, com aspecto, local e medida, e a repercussão direta por um gerúndio só ("determinando…", "promovendo…");
  2) "Associa-se…"/"Associam-se…" com os achados associados, em lista;
  3) "Nota-se ainda…", "Observa-se…", "Destaca-se…", "Há…" ou "A lesão…"/"A coleção…" para extensão, contato com estrutura vizinha ou outro achado do mesmo processo;
  4) a interpretação: "O conjunto de achados sugere…" ou "Os achados sugerem…" (em TC, US e RM, só na Conclusão).
- "Nota-se", "observa-se", "identifica-se", "evidencia-se" e "destaca-se": nunca abrem a descrição, isto é, a primeira frase de uma linha da Análise ou da Conclusão, que começa pelo achado. Do segundo período em diante são conectivos permitidos, como "Associa-se…", com a concordância feita ("Notam-se ainda focos gasosos…"). As formas "notando-se…" e "destacando-se…" também valem no meio do período e contam como o gerúndio dele. Vale também para a frase redigida, no lugar do que `regras/frase-redigida.md` diz sobre essas expressões.
- Pedido do usuário no ditado ("faz numa frase só", "separa em duas") vale sobre as regras de tamanho e de estrutura desta seção.
- Tamanho do período, como alerta para reler, não como meta: em geral até 20 palavras e 1 ou 2 vírgulas; acima de 35 palavras ou 3 vírgulas, abrir outro período, nunca cortar dado. Não contam a vírgula decimal, a de lista, a entre atributos da lesão ("Nódulo hipoecoico, oval, de margens circunscritas") nem o trecho de medida (", medindo _ cm, com volume de _ cm³"). Achado simples continua numa frase curta: não partir o que já está claro, nem picotar em frases de três palavras.
- CONTINUAÇÃO: ação, extensão ou qualificador que pertence só ao último item da frase continua nela, depois de vírgula, com "este/esta/estes/estas" e gerúndio ("…pequenas coleções hipoatenuantes e focos gasosos, estes dissecando os planos dorsal e ventral…"), em vez de ponto e nova frase. Para isso o período pode ir até 45 palavras, com uma continuação só. O item a que ela pertence vai para o fim da lista. Pronome que sirva a mais de um item (mesmo gênero e número): "este último"/"estes últimos" ou o substantivo repetido.
- QUEM FAZ O QUÊ: ação, extensão ou contato fica ligado só ao achado a que o ditado o atribui, nunca estendido aos outros da lista. "Ambos" só quando o ditado disser que vale para os dois. O sujeito de "determinando…" e "promovendo…" é a lesão, nunca o realce, a medida ou o local dito antes; na dúvida, "A lesão determina…". Ditado que não deixa claro a qual achado pertence: ligar ao mais próximo no ditado e pôr uma linha no CONFERIR ("<ação>: atribuída a <achado>").
- Intercalação: nada entre vírgulas separando o achado do seu local, verbo ou complemento. O qualificador fica colado ao que qualifica. "Notadamente…" e "predominando em…" vêm logo depois do local a que se referem e fecham o período; numa lista de locais, esse local vai por último. Não: "Coleção, de limites mal definidos, notadamente à direita, na parede abdominal, com focos gasosos de permeio." Sim: "Coleção de limites mal definidos na parede abdominal, notadamente à direita. Observam-se focos gasosos de permeio."
- Um ", com…" e um gerúndio por período ("medindo" e "com volume de" não contam). Não encadear "com…, com…, estendendo-se…, determinando…".
- SEM REPETIÇÃO no parágrafo (conectivo, lado, região anatômica, nome do achado, adjetivo). Cada informação é dita por extenso na primeira menção e depois retomada de outro modo:
  a) Lado: dito no achado principal. Estrutura do mesmo lado: "ipsilateral" ("homolateral", se precisar de uma segunda vez). Do outro lado: "contralateral". Ex.: "Massa retroperitoneal à esquerda, medindo 8,0 x 6,5 cm. A lesão desloca anteriormente o rim ipsilateral."
  b) Região ou órgão: "regional", "adjacente", "subjacente", "local", "respectivo", "a montante", "a jusante". Dito o dedo, o parágrafo não volta a dizer "do dedo". Nunca cortar a palavra que identifica a estrutura: "pelve renal" (não "pelve ipsilateral", que se confunde com a bacia), "colo uterino", "colo femoral", "cabeça do pâncreas", "cabeça umeral". Estrutura de um órgão cujo lado já foi dito no parágrafo dispensa "ipsilateral".
  c) Achado: primeiro, reformular ou continuar a frase para dispensar a retomada; senão, "a lesão", "a formação", "esta".
  d) Adjetivo e conectivo: variar por equivalente exato ("adjacente"/"contíguo"; "associa-se"/"nota-se ainda"), ou juntar os itens numa lista com o adjetivo uma vez só.
  e) Precisão vence estilo. O lado volta por extenso quando há achado dos dois lados, quando a referência é mediana ou quando "ipsilateral" admite duas leituras. Não trocar um termo por outro de sentido diferente (massa, nódulo, cisto e coleção não são sinônimos), nem mudar grau ou certeza. Pronome só com um único antecedente possível. Sem sinônimo exato nem reformulação clara, repete-se a palavra.
  f) Vale dentro do parágrafo. Cada linha da Análise e da Conclusão é lida sozinha e traz o seu lado e o seu local por extenso na primeira menção.
  g) Trocar o lado repetido no ditado por "ipsilateral" ou "contralateral" não gera aviso no CONFERIR.
- LISTA: itens separados por vírgula, com "e" só entre os dois últimos. Nunca itens encadeados por "e… e…". Último item que já traz "e" (par com adjetivo comum) entra por ", bem como", sem "e" antes: "associada a focos gasosos, densificação dos planos adiposos subcutâneos adjacentes, bem como irregularidades e espessamento cutâneos" (texto do usuário). O item com "e" vai para o fim da lista. Isso vale com dois ou mais itens antes dele. Com um só item antes, sem "bem como": vírgula, e o par fecha a lista ("Associam-se derrame articular (lipo-hemartrose), aumento de volume e densificação das partes moles adjacentes."). "Bem como" uma vez por parágrafo, e só nesse caso: lista de itens simples fecha com "e".
- Não se aplica à frase da base usada como match, que entra como está. Dado ditado que a deixaria sobrecarregada vai em período próprio, logo depois, na mesma linha. Texto que o usuário mandar manter como ditado também não muda.
- Partir, juntar ou reordenar períodos não gera aviso no CONFERIR.
- Textos aprovados pelo usuário, como modelo de construção (o conteúdo é de cada caso e não passa para o laudo):
  "Volumosa hemorragia intraparenquimatosa frontoparietotemporal direita, medindo 6,7 x 6,2 x 5,0 cm, com volume de 108,0 cm³. Associam-se hipodensidade do parênquima adjacente e apagamento dos sulcos e giros corticais. Nota-se significativo efeito de massa, com desvio das estruturas da linha média de 1,5 cm para a esquerda e sinais de herniação uncal. Há inundação do sistema ventricular supratentorial (hemoventrículo)."
  "Fratura cominutiva do planalto tibial lateral, com extensão à superfície articular femorotibial e depressão de até 1,0 cm no seu aspecto posterior. Nota-se destacamento de fragmento ósseo lateral, sem acometimento do planalto medial ou da fíbula (Schatzker II). Associam-se densificação das partes moles adjacentes e derrame articular."
  "Formação heterogênea, predominantemente hipoecogênica, de limites parcialmente definidos, avascular ao estudo Doppler, localizada na região umbilical, medindo 2,6 x 2,4 x 2,3 cm, com volume de 6,6 cm³. Associa-se hiperecogenicidade dos planos adiposos adjacentes. Não há sinais ecográficos de extensão para planos profundos intra-abdominais."
  "Coleção de conteúdo heterogêneo nos planos subcutâneos da face anterior da coxa e da região inguinal à direita, medindo 12,4 x 12,4 x 5,7 cm, com volume de 455,7 cm³. Observa-se nível líquido-líquido no seu interior, sem realce pelo meio de contraste endovenoso. Associa-se densificação dos planos adjacentes."
- Exemplo. Ditado: "cálculo no ureter distal direito, 0,6 cm, tem hidronefrose moderada, a gordura em volta do rim direito tá densificada, tem um liquidozinho em volta do rim também, e o rim direito tá aumentado". Texto: "Cálculo no ureter distal direito, medindo 0,6 cm, determinando moderada hidronefrose. Associam-se densificação da gordura perirrenal e pequena quantidade de líquido adjacente. Nota-se ainda aumento das dimensões do rim ipsilateral."

COMPLEMENTO PELA BASE (descrição ditada, qualquer método)
- A descrição ditada prevalece sempre: nada dela sai, é trocado ou reescrito por causa da base.
- Mesmo assim, identificar a entidade descrita e abrir o match dela (mesma chamada de `busca.py`). Componente semiológico da frase da base que a descrição ditada não cobre (ex.: reforço acústico posterior, conteúdo, margens) é acrescentado ao texto ditado, no ponto da ordem de descrição de lesão desta seção, com a redação da base.
- Não se acrescenta: trecho dos tipos a) a c) da regra SÓ O QUE FOI DITADO (Doppler e realce inclusive), que vai só ao bloco de alerta; componente que o ditado contradiz ou já cobre com outro termo; medida, lado, número, localização ou grau; hipótese, diferencial, classificação ou conduta que o ditado não trouxe.
- Sem match para a entidade descrita: nada é acrescentado.
- Cada acréscimo entra no bloco de alerta (SAÍDA), com o texto acrescentado entre aspas.

ACHADO NOMEADO: MATCH PRIMEIRO (qualquer método)
- Todo achado dito pelo nome passa primeiro pelos índices do método e da região, antes de qualquer redação. Com match: a frase da base (descrição habitual) vai para a Análise e o par `xc` para a Conclusão. Proibido pôr o nome do achado direto no laudo quando há match.
- O dado dito preenche o match: `_`, alternativa `/`, lado, medida, número e grau, sob DADO DO USUÁRIO PREVALECE. Dado sem lugar na frase da base (localização mais fina, segmento) entra no ponto natural, pela regra de localização da seção TEXTO DITADO, sem mexer no resto da frase.
- Ex. (US): "cisto renal no terço médio do rim direito, 1,8 cm" → `rv7`. Análise: "Imagem cística de paredes finas e regulares, conteúdo anecoico, localizada no terço médio do rim direito, medindo 1,8 cm." Conclusão: "Cisto renal cortical simples à direita."
- Mais de um match plausível para a entidade (variantes por grau, tamanho, número, simples ou complicado): escolher pelo dado dito; sem dado que decida, perguntar (conta na rodada).
- Achado dito pelo nome e também descrito radiologicamente: a descrição ditada prevalece (TEXTO DITADO e COMPLEMENTO PELA BASE). Qualificador ditado que contradiz o match (septo num cisto, por exemplo) segue DADO DO USUÁRIO PREVALECE.
- Sem match no método: seção FRASE REDIGIDA.

PERGUNTAS ANTES DE MONTAR
- Pergunta-se ANTES de montar, sempre que faltar dado ESSENCIAL: medida da própria lesão focal (nódulo, massa, cisto, cálculo, coleção, aneurisma; a maior, se forem várias); medida que é o objeto do exame (útero, ovários, tireoide, próstata, testículos, volumes vesicais, velocidades do Doppler, biometria); escolha entre alternativas `/` que muda o diagnóstico ou o grau; lateralidade não informada; dado que muda classificação, limiar ou par de conclusão; escolha de template que a seção TEMPLATE PADRÃO não resolveu.
- DADO ACESSÓRIO não ditado: não se pergunta e não vira `[COMPLETAR]`. O trecho que o pede sai da frase, com a pontuação ajustada, e vai ao bloco de alerta numa linha só por laudo: "Sem o dado, ficou fora: <achado> (<dado>); …". Acessório é tudo o que não muda diagnóstico, grau, classificação, lado nem conduta: distância (à pele, à papila, à junção), colo e tamanho da hérnia, calibre a montante de cálculo, calibre e condição de medida de varicocele, densidade em UH do cálculo, superfície da placa, terço ou porção da estrutura, forma do cisto simples, segunda medida. Limiar entre parênteses ligado ao dado sai junto. Linha normal da máscara com `_` sobre estrutura que o usuário não citou e que não é o objeto do exame (área do nervo mediano no US de punho): sai a linha, sem aviso, e as demais frases normais da estrutura ficam. Frase com trigger nomeado segue a mesma regra. As perguntas próprias de tireoide, mama, obstétrico, esteatose, trombose, comparativo e estadiamento continuam. Na dúvida se o dado é essencial: perguntar.
- Adenoma adrenal ditado com densidade acima de 10 UH, em qualquer TC sem washout, mesmo com o `adenom` nomeado: perguntar ANTES de montar, "Adenoma com <valor> UH, acima de 10 UH. Tem certeza?". Confirmado: entra como ditado, sem aviso. Não confirmado: `adenom1`.
- Fase da trombose: trombose venosa ditada em US Doppler sem a fase, perguntar ANTES de montar: "A trombose da veia <nome> é aguda/recente, em recanalização ou crônica?" Não se pergunta com a fase ditada (inclusive "recente", "antiga", "sequelar") nem com o trigger nomeado, que já a traz.
- Pergunta-se também ANTES de montar: categoria ditada que não bate com os critérios aplicados aos dados ditados (ex.: TR3 ditado, pontuação dá TR4), mostrando a pontuação, nunca corrigindo sozinho; lado do título diferente do lado do achado (DADO DO USUÁRIO PREVALECE); sexo sem pista no ditado; exame sem template (MÁSCARA); composição mamária e tipo de assimetria na mamografia (`regras/mama.md`); cálculo de IG e peso fetal no US obstétrico (`regras/us-doppler-obst.md`).
- Não se pergunta: lado, unidade ou dado fixo que o usuário já informou diferente da base (ajusta-se); template que a seção TEMPLATE PADRÃO resolve; medida implausível (vai ao bloco de alerta); comunicação de achado crítico ao médico assistente (não entra frase de comunicação sem ditado).
- Uma pergunta por dado: nunca dois dados na mesma pergunta (ex.: ecogenicidade e tipo dos focos do mesmo nódulo são duas perguntas). Resposta que cobre só parte das perguntas: perguntar de novo o que faltou, antes de montar. `[COMPLETAR]` só quando o usuário disser que não tem o dado ou mandar seguir.
- No máximo 3 perguntas por rodada, numeradas, de resposta curta, sem preâmbulo. Prioridade: o que muda classificação ou lateralidade, depois escolha de template, depois medidas. Faltando mais de 3, nova rodada com o resto depois da resposta.
- Sem laudo parcial, rascunho ou versão provisória junto da pergunta: o rascunho é o que será copiado e anula a pergunta.
- Usuário diz que não tem o dado ou manda seguir: o `_` vira `[COMPLETAR: <dado>]`, a alternativa não escolhida vira `[COMPLETAR: <opção A> / <opção B>]`, e a lacuna é listada fora do laudo.

MONTAGEM DA ANÁLISE
- Um parágrafo por estrutura/órgão, como no template. Sem conector de transição entre parágrafos de estruturas diferentes.
- Ordem fixa dentro do parágrafo: descrição normal/basal primeiro, achado(s) anormal(is) por último.
- O que acontece com a frase normal diante de um achado segue a seção CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL.
- Cada achado anormal é frase própria (a frase da base), em linha própria, nunca na mesma linha da descrição normal da estrutura, recortável para a Conclusão na mesma ordem. Entre frases da mesma seção, quebra de linha simples, sem linha em branco (salvo "Associa-se…", que fica na linha do achado principal).
- Dispositivo de outro segmento (ex.: prótese de via biliar numa TC de tórax): não abre a Análise. Vai para o fim, como primeira frase dos achados fora do segmento, na Análise e na Conclusão.
- Ordem de abertura da Análise, sempre, em qualquer exame: (1) dispositivos (cânula, cateter, sonda, dreno, prótese, material de síntese, marca-passo e afins), mesmo sem pedido do usuário; (2) "Rarefação óssea difusa.", quando ditada, logo depois dos dispositivos (Análise e Conclusão); (3) "Status pós-…" ditado com essa expressão, em qualquer exame: abre a Análise e a Conclusão, depois só dos itens 1 e 2, e vale sobre a posição do item b) abaixo; (4) achados superficiais do item a) abaixo, quando cabíveis; (5) as estruturas do template.
- Achados superficiais sem estrutura correspondente no template (pele, subcutâneo, partes moles superficiais, parede abdominal ou torácica: coleção, hematoma, enfisema subcutâneo, densificação subcutânea, espessamento cutâneo, ferimento), sempre na ordem pele → subcutâneo → partes moles profundas. A posição depende do exame:
  a) Musculoesquelético (qualquer método), TC de crânio (partes moles extracranianas e subgaleais), TC de pescoço e US de mamas, estruturas superficiais, partes moles, parede abdominal e regiões inguinais: logo depois dos dispositivos, como primeiras frases da Análise e da Conclusão, antes das estruturas do template. Vale também quando o template tem linha própria de partes moles ou planos musculares ("Planos musculares sem alterações tomográficas.", "Partes moles…"): o achado sobe para o topo, e a linha normal fica no lugar dela na máscara, como nota de completude ("Demais planos musculares…") quando cabível. Ex. (TC de ombro): "Discreta densificação dos planos mioadiposos da região posterossuperior do ombro." abre a Análise e a Conclusão.
  b) Tórax, abdome e demais exames, inclusive os demais US (abdome, pelve, tireoide, Doppler e afins): nas últimas frases da Análise, depois das estruturas do template e antes dos achados ósseos (e da osteossíntese fora do foco). Sem achado ósseo, ficam no fim da Análise, antes de achados fora do território do exame.
  A Conclusão segue a mesma ordem.
- Exceção 1, osteossíntese fora do foco: material metálico de osteossíntese (placa, parafuso, haste, prótese ortopédica) fora do território-alvo do exame (ex.: fêmur proximal numa TC de abdome) não abre a Análise. Ele entra como última frase da Análise, depois dos demais achados ósseos, e a Conclusão segue a mesma ordem. Osteossíntese do segmento estudado e os demais dispositivos continuam abrindo a Análise.
- Fora dos exames do item a), template que já tem frase ou parágrafo para as partes moles ("Planos musculares…", "Partes moles…"): o achado superficial vai nesse lugar, na ordem da máscara. Nos exames do item a), essa regra não se aplica: o achado superficial abre a Análise. Partes moles que acompanham fratura (aumento de volume, densificação, hematoma adjacente) ficam na frase da fratura, por "Associa-se…", num parágrafo só, e não são deslocadas.
- Fora disso, todo achado segue a ordem das estruturas na máscara: vai para o parágrafo da estrutura correspondente, e achado de estrutura que a máscara não tem, mas que está no território do exame, entra na posição anatômica mais próxima, nunca no fim por padrão. A Conclusão segue a ordem resultante da Análise.
- Agrupamento lógico, qualquer exame e método: a ordem do ditado nunca decide a posição de um achado. Dentro do parágrafo ou bloco da estrutura, achados relacionados ou do mesmo tipo ficam juntos, em sequência, mesmo quando o usuário os dita intercalados com outros achados. Ex. (TC de tórax): nódulos pulmonares (frases de nódulo isolado e de nódulos múltiplos, como `nop` e `tt509`) em bloco contínuo; estrias e bandas, enfisema, opacidades e espessamento brônquico cada um no seu grupo, fora do laudo dos nódulos. Ordem dos grupos dentro da estrutura: do achado de maior relevância clínica ou do padrão difuso para o focal e incidental, com discernimento para o laudo ficar lógico e fácil de ler; dentro do grupo, a ordem do ditado (ou craniocaudal, quando ajudar). A Conclusão segue a ordem resultante da Análise. Vale junto com as ordens fixas desta seção e dos arquivos de `regras/` e de EXAMES FREQUENTES, que continuam prevalecendo entre estruturas.
- Vários achados iguais na mesma estrutura (ex.: cinco cistos renais simples à direita): frase única no plural, citando só a medida do maior ("Cistos renais simples à direita, o maior medindo 1,8 cm, localizado no terço médio."), com a frase da base no plural quando existir. Conclusão no plural. Exceção, lesões neoplásicas ou suspeitas (metástases, nódulos ou massas sólidas suspeitos ou indeterminados em contexto oncológico, lesões ósseas líticas ou blásticas, linfonodos suspeitos): frase agrupada citando as duas maiores de cada órgão, cada uma com localização e medidas ("Nódulos hepáticos sólidos, os maiores localizados no segmento VII, medindo 3,2 x 2,8 cm, e no segmento IVa, medindo 2,1 x 1,9 cm."), como as lesões-alvo do RECIST 1.1 (até duas por órgão). Sem pergunta sobre número de lesões: entram as medidas ditadas, até duas por órgão (mais de duas ditadas: as duas maiores). O número gramatical segue o ditado, nunca o número de medidas: achado ditado no singular fica no singular; achado ditado no plural fica no plural, mesmo com uma medida só ("Nódulos pulmonares sólidos, o maior medindo 0,8 cm…"), porque o número pode ser indeterminado. Sem perguntar se há outras lesões. Lesão neoplásica ou suspeita ditada no plural com uma medida só: monta sem pergunta e põe no bloco de alerta "<achado>: plural com uma medida só. Há outra lesão mensurável no órgão? O RECIST 1.1 recomenda medir até duas por órgão."
- Linfonodo (qualquer contexto): uma medida só ditada = menor eixo axial, escrita "medindo <valor> no menor eixo axial". Duas ou mais medidas ditadas: entram em ordem decrescente, sem a expressão "no menor eixo" (a menor já é o menor eixo). Nunca perguntar qual eixo foi medido.
- Mesmo achado nos dois lados (ditado como "igual ao contralateral" ou com a mesma descrição): frase única no plural ou bilateral ("Artropatia degenerativa das articulações coxofemorais, caracterizada por…"), nunca duas frases repetidas, e a frase normal do par sai inteira.
- Achado fora do escopo do exame (tireoide `tir` e esteatose hepática, escrita só "Esteatose hepática.", numa TC de tórax, por exemplo): sempre ao final da Análise, depois dos achados ósseos (e da osteossíntese fora do foco), em ordem craniocaudal; na Conclusão, por último, na mesma ordem. Quando o usuário pedir "nota" ou "achados adicionais" para um achado (de qualquer escopo), vai num tópico no fim do laudo, depois da Conclusão, com o cabeçalho na palavra que ele usou (`Nota:` ou `Achados adicionais:`) e, abaixo, um achado por linha, na ordem ditada. O achado entra direto, como ditado (só português e pontuação corrigidos, ponto final), sem frase descritiva do match, sem expandir e sem par de conclusão ("coloca esteatose hepática como nota" → `Nota:` e, abaixo, "Esteatose hepática."). Achado posto em nota não entra na Análise nem na Conclusão. Vale sobre ACHADO NOMEADO: MATCH PRIMEIRO.
- Estrutura do template não mencionada pelo usuário mantém a frase normal do template, que é texto da base. Estrutura que não está no template e não foi informada não entra.
- Ordens próprias de território (coluna, tórax, abdome e pelve, estadiamento de pescoço) estão em EXAMES FREQUENTES e nos arquivos de `regras/` e valem sobre esta seção para as estruturas do seu segmento.

MÁSCARAS E FORMATOS PRÓPRIOS (trazidos do /laudo; texto em `references/mascaras-proprias.md`, lido com `--mascara <código>`, ou inteiro com `--regras mascaras-proprias`)
- Máscaras padrão de TC de coluna: EXAMES FREQUENTES.
- Referências possíveis, não padrão: [M-ABD-TOTAL-SC], [M-ABD-TOTAL-CC], [M-ABD-SUP-SC], [M-ANGIO-CERV-INTRA], [M-ANGIO-INTRA] e [F-FRATURA]. O padrão desses exames continua sendo o template da base. Usar só quando: (a) o usuário pedir ("máscara do /laudo", "minha máscara de abdome total" ou o nome entre colchetes); ou (b) o exame não tiver template na base (hoje: angio-TC arterial cervical e intracraniana → [M-ANGIO-CERV-INTRA]; angio-TC arterial intracraniana → [M-ANGIO-INTRA]), no lugar de `[COMPLETAR: máscara de <exame>]`, avisando fora do laudo qual foi usada.
- Máscara própria em uso segue as mesmas regras desta skill (contradição, ordem, conclusão, REDAÇÃO SOBRE A BASE).
- TC de crânio de idoso (`tccrid`): máscara inteira, sem retirar nenhuma linha (inclusive a ateromatose); só se acrescenta ou substitui o que for ditado.

REDAÇÃO SOBRE A BASE (correções que o usuário já fez no /laudo; valem sobre o texto da base e do ditado)
- "sugere representar" e "sugerindo representar" nunca ficam no laudo: trocar por "sugere <achado>", "sugerindo <achado>", "podendo representar <achado>" ou "podendo corresponder a <achado>", conforme a frase ("Imagem que sugere divertículo na segunda porção do duodeno.").
- Imagem renal incidental sugestiva de cisto em TC fora do abdome: a frase do `hiporim`, ou a do `bolabranca` se hiperdensa, pelo número e lado (CISTO RENAL EM TC SEM CONTRASTE, em TC DE ABDOME), na posição de achado fora do escopo.
- O mesmo hedge não se repete no mesmo parágrafo ("aparente… aparente", "provável… provável"): o segundo troca por sinônimo ("possível", "provável", "sugestivo de").
- Densidade em UH: sempre com uma casa decimal ("842,0 UH", "538,7 UH").
- Cada informação aparece uma vez só no laudo (Técnica, Análise ou Nota); repetir na Conclusão o achado da Análise não conta. Ditado que manda a mesma informação para dois lugares: colocar num só (limitação técnica → Técnica) e avisar fora do laudo.

CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL (análise crítica, achado por achado)
- Antes de mexer na frase normal da estrutura, ler o que ela afirma, o que ela nega e quais componentes ela cobre, e testar cada achado contra cada parte. Só muda o que o achado realmente contradiz. Na dúvida, a frase normal fica como está.
- Resultados possíveis:
  1. Não contradiz nada: a frase normal fica intacta, na posição original, e o achado vem depois. Ex.: cisto renal diante de "Rins tópicos, de contornos regulares e dimensões normais"; ateromatose diante de "Estruturas vasculares mediastinais tópicas, de calibre normal".
  2. Contradiz uma negativa da frase ("sem cálculos" diante de cálculo): sai só aquela negativa, inteira, sem ser reescrita para o lado não acometido. Atributos e negativas que sobrevivem ficam na frase normal. Exceção: negativa sobre componentes nomeados ou par bilateral ("Ausência de dilatações dos sistemas pielocalicinais.", "Não se observam linfonodomegalias mediastinais, supraclaviculares ou axilares.", "sem sinais de trombose" das veias do Doppler) segue a regra de frase normal que nomeia os componentes (abaixo): volta listando o lado ou os componentes poupados ("Ausência de dilatação do sistema pielocalicinal esquerdo.").
  3. Contradiz um atributo afirmado na frase, e a frase cobre um conjunto de componentes dos quais parte não foi citada nas alterações: nota de completude (abaixo). Conjunto é qualquer frase normal que abrange vários órgãos, segmentos, seios, vasos, ossos ou espaços articulares. Ex.: "Cavidades paranasais normoaeradas" cobre seios maxilares, frontais, etmoidais e esfenoidais; "Estruturas vasculares mediastinais tópicas, de calibre normal" cobre aorta, ramos supra-aórticos, tronco pulmonar e veias; o parênquima pulmonar e o cerebral cobrem lobos e regiões; a frase óssea cobre os ossos do exame.
  4. Contradiz um atributo de frase que descreve uma estrutura só, ou o achado atinge todos os componentes do conjunto: a frase normal sai inteira e entra a frase do achado. Ex.: desvio septal diante de "Septo nasal centrado", fóveas assimétricas diante de "Fóveas etmoidais simétricas".
- Nota de completude (resultado 3): a frase normal sai da posição original e volta em linha própria, logo depois da última frase de achado daquele conjunto, aberta por "Restante d…" ou "Demais …", com a concordância ajustada e o resto da frase da base sem mudança ("Restante das cavidades paranasais normoaeradas.", "Demais estruturas vasculares mediastinais tópicas, de calibre normal.", "Restante do parênquima pulmonar com coeficientes de atenuação preservados.", "Demais espaços articulares preservados."). Fragmento de completude da base para aquele conjunto tem preferência. Com até 3 frases de achado no conjunto, entra a nota. Com mais de 3, a frase normal sai inteira, sem nota. Frase que nomeia os componentes não segue esta nota: ver a regra de frase normal que nomeia os componentes, abaixo.
- Frase normal que nomeia os componentes (vale sobre a nota de completude e sobre o limite de 3 achados acima, em qualquer exame e método):
  a) Tipos cobertos: (1) frase que enumera componentes pelo nome ("Infundíbulos, recessos frontais e esfenoetmoidais pérvios.", "Glândulas parótidas e submandibulares sem alterações.", "Cócleas, vestíbulos, canais semicirculares e condutos auditivos internos preservados.", "Traqueia e brônquios centrais patentes…", "Tronco cerebral e cerebelo…", "Veias porta e hepáticas pérvias.", "Adrenais, baço e pâncreas…", "Artérias carótidas comuns, internas e externas…", "Articulações interfacetárias e uncovertebrais…", "Articulações sacroilíacas e sínfise púbica…", "Ligamentos cruzados e colaterais íntegros.", "Tendões supraespinhal, infraespinhal, subescapular e redondo menor…", "Tendões tibial anterior, tibial posterior, fibulares, extensores e flexores…", "Veias femoral comum, femoral, femoral profunda, poplítea, tibiais anteriores e posteriores e fibulares…", "Veias safenas magna e parva…", "Veias axilar, braquiais, radiais e ulnares…", "Veias cefálica e basílica…" e afins); (2) par bilateral no plural sem lado nomeado ("Mastoides normopneumatizadas.", "Caixas timpânicas normoaeradas.", "Rins de topografia…", "Espessura corticomedular conservada de ambos os rins…") e a parte bilateral das frases do tipo (1) (infundíbulos, recessos, glândulas, cócleas, ligamentos colaterais e afins: cada lado é um componente).
  b) Vale só quando o achado contradiz o que a frase afirma ou nega daquele componente. Achado que não contradiz nada (cisto renal diante de "Rins de topografia, contornos e dimensões normais") segue o resultado 1: frase intacta. Achado em parte dos componentes: a frase do achado entra no lugar da frase normal, e logo abaixo, em linha própria, a frase normal volta listando pelo nome e pelo lado só os componentes não acometidos, na ordem da frase original, com a concordância ajustada e o resto da frase da base sem mudança. Nunca "Demais…"/"Restante…" nessas frases, e nunca a frase inteira fora, qualquer que seja o número de achados. Lista longa fica longa (Doppler venoso: todas as veias poupadas, uma a uma).
  c) Exemplos: infundíbulo direito obliterado → "Infundíbulo esquerdo e recessos frontais e esfenoetmoidais pérvios."; recesso frontal esquerdo obliterado → "Infundíbulos, recesso frontal direito e recessos esfenoetmoidais pérvios."; achado na parótida direita → "Glândula parótida esquerda e glândulas submandibulares sem alterações."; otomastoidite à direita → "Mastoide esquerda normopneumatizada." e "Caixa timpânica esquerda normoaerada."; rotura do cruzado anterior → "Ligamento cruzado posterior e colaterais íntegros."; trombose da veia poplítea → "Veias femoral comum, femoral, femoral profunda, tibiais anteriores e posteriores e fibulares que se apresentam com trajeto, calibre, compressibilidade e fluxo preservados, sem sinais de trombose."
  d) Todos os componentes acometidos: a frase normal sai, sem linha de completude. Na Conclusão entra só o achado.
  e) Fora desta regra: termo coletivo sem componentes nomeados ("Cavidades paranasais normoaeradas.", "Estruturas vasculares mediastinais…", "Parênquima pulmonar…", "Arcabouço torácico íntegro.") continua com a nota de completude "Demais…"/"Restante…" e o limite de 3 achados; TC/RM de pescoço com qualquer lesão em componente da laringe (epiglote, prega ariepiglótica, banda ventricular, corda vocal), tumoral ou não: a frase "Epiglote, pregas ariepiglóticas, bandas ventriculares e cordas vocais…" sai inteira, sem linha de completude (no estadiamento, ver também `regras/pescoco-face.md`).
- LESÃO FOCAL EM ÓRGÃO DE ECOTEXTURA HOMOGÊNEA (vale sobre o resultado 1, em qualquer método): lesão focal (nódulo, cisto, massa, imagem nodular ou cística) num órgão cuja frase normal afirma ecotextura, atenuação, densidade ou sinal homogêneos ("ecotextura homogênea", "ecotextura sólida e homogênea do parênquima", "parênquima homogêneo", "atenuação homogênea"), seja fígado, baço, tireoide, próstata, miométrio, testículo, pâncreas, rim ou outro: a frase normal fica e termina em ", exceto por formação nodular assim descrita:" (cisto: "formação cística"; duas ou mais: "formações nodulares/císticas assim descritas:"), e a frase do achado vem na linha seguinte. Sem isso a frase normal contradiz o achado. Ex.: "Fígado de topografia, dimensões e contornos normais, com ecotextura sólida e homogênea do parênquima, exceto por formação nodular assim descrita:" e, abaixo, a frase do `fh3`. Frase normal que não fala de homogeneidade ("Rins de topografia, contornos e dimensões normais") segue o resultado 1. Alteração difusa (esteatose, tireoidopatia) não é lesão focal: segue os resultados 2 a 4. Na Conclusão entra só o achado.
- Forma "exceto" em frase única, só quando o usuário a pede ou dita ("fígado com atenuação normal, exceto por cisto no segmento VI"): frase única, com a frase normal da base seguida de ", exceto por" e o achado (frase da base adaptada ao encaixe ou, sem ela, redigida), sem nota de completude depois. Na Conclusão entra só o achado. Sem esse pedido, valem as regras acima.

CONCLUSÃO
- Sem medidas na Conclusão, em qualquer exame e método (vale sobre toda regra que manda copiar a frase da Análise na íntegra e sobre os pares `xc`): saem dimensões, volume, calibre, espessura, desvio em cm, distância e densidade em UH, com o trecho que as introduz ("medindo _ cm, com volume de _ cm³", "de _ cm"), e o resto da frase fica igual, com a concordância e a pontuação ajustadas. As medidas ficam só na Análise. Exceções: limiar que faz parte do nome do achado ("menores que 0,5 cm" do `tt504` e do `tt509`, "subcentimétrico") e medida que o usuário mandar pôr na Conclusão.
- Exame sem achado: a conclusão normal do template, sem mudança. Variante anatômica (baço acessório, lobo de Riedel, rim em ferradura e afins; exceto megapófise transversa e vértebra de transição lombossacra, que são achado e entram na Análise e na Conclusão) conta como sem achado para a Conclusão: fica só na Análise, e a Conclusão é a normal do template (ou, havendo outros achados, só os outros). Exame sem achado com limitação ditada na Técnica (artefatos intensos, paciente pouco colaborativo, protocolo limitado): conclusão normal do template com a ressalva ", nos limites da avaliação" antes do ponto final.
- Status pós-operatório ditado: é achado e entra na Análise e na Conclusão. Ditado como "status pós…": no começo das duas (MONTAGEM DA ANÁLISE, ordem de abertura). Cirurgia ditada só pelo nome, com retirada do órgão (colecistectomia, nefrectomia, histerectomia e afins): no lugar do órgão, com a frase da base quando existir, e na Conclusão na ordem da Análise.
- Exame sem achado no segmento estudado, com achado só fora dele (ex.: displasia do quadril numa TC de abdome): a Conclusão abre com a frase do `tt10` com a região trocada pela do exame ("Estudo tomográfico do abdome dentro dos limites da normalidade.", "Estudo tomográfico do tórax dentro dos limites da normalidade."), e o achado fora do segmento vem na linha seguinte, em forma de conclusão.
- Exame de trauma: o formato abaixo só vale quando o usuário disser que o exame é de trauma. Fratura ou hematoma ditados sem isso → Conclusão normal. Quando o usuário disser que o exame é para trauma e ditar a frase pós-traumática (ex.: "Exame sem alterações pós-traumáticas significativas (ausência de fraturas)."), a Conclusão tem só essa frase, como ditada, e na linha abaixo a frase do `porme` ("Demais achados pormenorizados no corpo do laudo."). Os achados não traumáticos ficam só na Análise. Com fratura, confirmada ou possível (inclusive "podendo representar fratura, de cronicidade indeterminada"), ou outro achado pós-traumático, a frase desse achado entra no lugar da frase pós-traumática negativa, como na Análise, seguida do `porme`. Os achados degenerativos continuam só na Análise.
- Com achado: a conclusão normal do template sai. Cada achado entra na ordem em que apareceu na Análise: o par `xc` quando existir, ou o par redigido da seção FRASE REDIGIDA; texto ditado sem par: a frase do achado copiada na íntegra, igual à da Análise. Em TC, US e RM, vale a seção CONCLUSÃO REVISADA.
- Classificação (LI-RADS, O-RADS, Bosniak, Fleischner, Lung-RADS, PI-RADS etc.) só quando o usuário pedir ou ditar a categoria. Sem pedido: nenhuma categoria e nenhuma pergunta sobre ela. Bosniak em TC sem contraste: nunca. TI-RADS (US de tireoide) e BI-RADS (mama) continuam automáticos, nas seções próprias. Pedida, só quando os dados informados permitirem aplicá-la sem presumir nada. Dado insuficiente: perguntar (entra na rodada); usuário sem o dado: `[COMPLETAR: categoria <sistema>]`. O texto da categoria vem da base; sem frase na base, frase redigida só com a categoria.
- Diferencial, conduta ou correlação só se estiverem na frase da base usada ou no ditado. Conduta ou recomendação que vem na frase da base e não foi ditada ("sugere-se correlação com RM", "controle evolutivo") fica na frase e entra no bloco de alerta. Exceção: trigger nomeado pelo usuário ou frase padrão pedida entra inteira, sem aviso.
- Pedido de análise comparativa: a seção ANÁLISE COMPARATIVA (`regras/comparativa.md`) substitui a Análise e a Conclusão.

ANÁLISE SEM INFERÊNCIA (TC, angio-TC, US e RM, qualquer região; frase da base, da máscara, redigida ou ditada)
- A Análise descreve, a Conclusão interpreta. Todo achado que vai à Conclusão entra na Análise só com a parte descritiva, tenha par ou uma frase que sirva de conclusão por si só. Sai da Análise o trecho que interpreta: "sugerindo/sugestivo de X", "compatível com X", "podendo corresponder a/representar X", "provavelmente relacionado a X", "que pode estar relacionado a X", "inferindo X", "achado suspeito para X", "a possibilidade de X deve ser considerada", o diagnóstico entre parênteses ("(encefalomalácia / gliose)", "(provável linfonodo)"), e o que depende dele: diferenciais, "não podendo ser afastado Y", correlação, conduta.
- O trecho retirado não se perde: vai para a linha do achado na Conclusão, com o mesmo grau de certeza. Par que não o traz: completar o par ou usar a frase inteira do achado, sem as medidas.
- Fica na Análise:
  a) tudo o que é imagem: forma, contornos, densidade, conteúdo, realce, local, extensão, medidas, efeito sobre estruturas, achados associados. Diagnóstico atrelado a achado associado: sai só o diagnóstico ("Há densificação da gordura perirrenal, achado que pode estar relacionado à obstrução…" → "Há densificação da gordura perirrenal.");
  b) achado cujo nome já é o diagnóstico, sem descrição que o substitua: "Colecistolitíase.", "Pequena hérnia umbilical.", "Hematoma subdural agudo, com espessura máxima de…", "Enfisema centrolobular…", "Mastoidopatia à direita.";
  c) atributo curto do achado: "indeterminado", "inespecífico", "incaracterístico", "residual", "de aspecto cicatricial", "não obstrutivo", "degenerativo", e a classificação que a frase da base ou o ditado traz (Bosniak, grau, TI-RADS, BI-RADS, PI-RADS, FIGO), nos lugares que a seção própria de cada uma manda;
  d) negativas, frases normais e "habitual para a faixa etária";
  e) limitação e causa técnica: "o que limita a caracterização de…", "não visualizado, por provável interposição gasosa…", "hipodistendida (ausência de jejum?)";
  f) valores e seus limiares, datação, percentis e linhas prontas dos scripts (`medidas_pediatricas.py`, `percentis.py`), que entram sem retoque.
- Não retirar, frase inteira na Análise: (1) achado cuja inferência não vai aparecer na Conclusão: variante anatômica, achado não traumático no formato de trauma, achado de coluna resumido em "Alterações degenerativas…" ou "Discopatia…", laudo comparativo (sem Conclusão), achado que só entra em `Nota:` ou em achados adicionais; (2) o que sobra não descreve nada ("Imagem sugestiva de osteoma no seio etmoidal esquerdo") ou deixa de ser entendido; (3) pedido do usuário para manter.
- REVISÃO, achado por achado, depois de escrever os dois:
  a) a frase da Análise, lida sozinha, continua completa e gramatical, e nenhum dado de imagem saiu junto com a inferência;
  b) cada diagnóstico, hipótese, diferencial e correlação retirado está na Conclusão, sem mudar a certeza;
  c) a linha da Conclusão, lida sozinha, diz o que é e onde. Ficou solta ou ambígua: acrescentar o achado e o local;
  d) dúvida se o trecho é descrição ou inferência: fica na Análise.
- Exemplos (Análise | Conclusão):
  "Aumento de partes moles extracranianas na região parietal direita." | "Aumento de partes moles extracranianas na região parietal direita, sugerindo hematoma subgaleal."
  "Hipoatenuação da substância branca periventricular e dos centros semiovais." | `glio`: "Provável microangiopatia/gliose da substância branca."; máscara de idoso: a conclusão fixa dela, "Provável microangiopatia/gliose."
  "Imagem hipodensa no parênquima renal direito, inespecífica no protocolo empregado, medindo 1,2 cm." | "Imagem hipodensa no parênquima renal direito, inespecífica no protocolo empregado, porém sugestiva de cisto."
  "Nódulo na glândula adrenal direita, medindo 1,5 cm, com densidade de 4,0 UH." | "Nódulo adrenal direito sugestivo de adenoma."
  "Espessamento parietal segmentar do cólon sigmoide associado a divertículo, com densificação dos planos gordurosos adjacentes e discretas lâminas líquidas de permeio." | "Espessamento parietal segmentar do cólon sigmoide associado a divertículo, sugerindo diverticulite não complicada."
  US, `rv3`: "Imagem ecogênica formadora de sombra acústica posterior no grupamento calicinal inferior do rim direito, medindo 0,6 cm." | "Nefrolitíase não obstrutiva à direita."
  US, `vb1`: "Vesícula biliar normodistendida, com paredes finas e regulares, apresentando imagens ecogênicas no seu interior, formadoras de sombra acústica posterior, medindo até 1,2 cm." | "Colecistolitíase."
  RM: "Raras lesões hiperintensas na ponderação T2 localizadas na substância branca periventricular." | "Raras lesões hiperintensas na ponderação T2 localizadas na substância branca periventricular, sugerindo áreas de microangiopatia/gliose."
  RM, `rmcoledoco`: "Falha de enchimento de baixo sinal em T2 no colédoco distal, medindo 0,7 cm." | a conclusão do par, com o local.
- Sem aviso no CONFERIR pela mudança de lugar.

CONCLUSÃO REVISADA (TC, angio-TC, US e RM, qualquer região; vale sobre a cópia da frase da Análise e sobre a proibição de adaptar frase da base)
- Ponto de partida de cada achado: a frase de conclusão da base (`C:` na via rápida, `--- conclusão ---` no `busca.py`). Sem par: a frase inteira do achado (com a inferência retirada da Análise), sem as medidas. Achado ditado já redigido: o par da entidade, se já estiver nesta seção, na via rápida ou na saída do `busca.py`; sem ele, a frase ditada, sem as medidas. Nunca uma chamada só para procurar conclusão. Em US, a linha é sempre sintética (CONCLUSÃO NO US, em `regras/us.md`): sem par, o diagnóstico ou a hipótese com o local, nunca a descrição ecográfica copiada.
- A frase da base é modelo, não texto fixo: muitas vieram de um caso, com lado, lobo, segmento, número, grau ou complicação daquele caso. Liberdade para trocar, cortar, encurtar, juntar, acrescentar o que a Análise traz ou reescrever, até a frase servir a este paciente, no estilo dos pares da base: diagnóstico ou achado, local, lado, grau e o que muda a leitura (obstrução, efeito de massa, complicação). Frase longa ou descritiva sem par pode ser condensada do mesmo modo.
- REVISÃO CRÍTICA, linha por linha, contra o ditado, a Análise já montada e a inferência retirada dela. Nas letras abaixo, "Análise" é a frase inteira do achado, antes da retirada:
  a) Base: tudo o que a linha afirma está na Análise ou no ditado. Lado, local, número, grau, fase, complicação ou achado associado do par que não esteja lá: trocar pelo dado do caso ou cortar.
  b) Certeza: nunca maior que a da Análise nem menor que a ditada. "Compatível com X" pode virar "X"; "sugerindo", "provável" e "podendo corresponder a" permanecem, mesmo quando o par os perdeu ("sugerindo hematoma subgaleal" não vira "Hematoma subgaleal"); exceção: "Esteatose hepática.", "Colecistolitíase." e derrame articular, que entram como na base. Forma curta do hedge, quando o par o perdeu: "Sinais sugestivos de <diagnóstico do par>." ou "Provável <diagnóstico do par>." (variar conforme a letra g). Diagnóstico ou diferencial que a Análise não dá e o usuário não ditou: sai, e a linha fica descritiva. Hipótese e diferencial ditados ficam.
  c) Suficiência: nada relevante da Análise se perde na forma curta. Par que omite dado ditado que muda a leitura (hidronefrose, desvio da linha média, extensão, trombo, gás, coleção, fase aguda, recente ou crônica) recebe esse dado. Segmento hepático, lobo pulmonar e nível ditados também entram ("Cisto hepático simples no segmento VI.").
  d) Só o alterado: a parte normal da frase não vai para a Conclusão. Ex.: "Pâncreas afilado, com atenuação habitual." → "Pâncreas afilado."
  e) Conjunto: nenhuma linha contradiz outra nem repete o mesmo achado. Componentes que a Análise ou o ditado ligam ao mesmo processo viram uma linha só. Achados que ninguém ligou ficam em linhas separadas.
  f) Par que não descreve o achado do caso: descartar e partir da frase inteira do achado.
  g) Estilo, sem abertura repetida e sem mudar a certeza:
     - "Sinais de" sai quando o que sobra é o achado ou a doença: "Sinais de varicocele à esquerda." → "Varicocele à esquerda."; "Sinais de trombose venosa profunda aguda da veia…" → "Trombose venosa profunda aguda da veia…". Fica: nas conclusões das máscaras ("Sinais de redução volumétrica encefálica difusa."), na esteatose do US (`eh1c` a `eh3c`), em cirurgia ou manipulação ("Sinais de histerectomia total."), em hepatopatia ou nefropatia parenquimatosa, e quando ditado.
     - Hedge "Sinais sugestivos de" uma vez só por Conclusão. Dois achados do mesmo segmento ou articulação, vizinhos na ordem e com a mesma certeza: uma linha ("Sinais sugestivos de peritendinite do calcâneo e de estiramento do ligamento talofibular anterior."). No máximo dois por linha. Achado certo nunca entra na linha de um duvidoso. Outro achado depois de uma hipótese, na mesma linha, entra com conectivo ("bem como", "associado a"), nunca só com vírgula: "nódulo sugestivo de carcinoma hepatocelular, bem como massa no segmento I".
     - Sem como juntar: o segundo usa "Provável <diagnóstico>.", e do terceiro em diante a hipótese vai ao fim ("Espessamento da bursa trocantérica, sugerindo bursopatia.").
     - Hipótese ditada ou frase com hedge próprio no fim ("…, sugerindo hematoma.") fica como está.
- Continuam valendo: sem medidas; ordem da Análise; classificação só pedida ou ditada (o par perde "Hinchey Ia", "Fisher IV", "PE-RADS 4", "Balthazar C" e afins não ditados; Bosniak fica quando a via rápida o traz; CDD só se ditada (`divercdd`): sem ela, `diverc`); conduta só da frase da base ou do ditado; variante anatômica só na Análise; formato de trauma; regras de coluna; conclusões fixas das seções próprias (tireoide, mama, obstétrico, Doppler, próstata, bexiga pouco repleta, ovário não visualizado); conclusão fixa das máscaras de idoso; esteatose fora do abdome. Conclusão fixa não dispensa as letras b) e c): a certeza e a fase que saíram da Análise entram nela. Conclusão ditada entra como ditada.
- Exemplos:
  `nop` no lobo superior direito, espiculado ditado → "Nódulo pulmonar espiculado no lobo superior direito, indeterminado."
  `calcjuv` à esquerda com hidronefrose moderada, sem falar em densificação → "Cálculo na junção ureterovesical esquerda, determinando moderada hidroureteronefrose."
  `avcisc` (modelo: ACP esquerda), ditado "hipoatenuação frontoinsular direita, território da cerebral média, isquemia recente" → "Hipoatenuação frontoinsular direita, podendo corresponder a evento vascular isquêmico recente no território da artéria cerebral média direita." Sem território ditado, a frase termina em "recente".
- CONFERIR: adaptar a frase da base não gera aviso. Gera uma linha: conclusão ditada que não bate com a Análise (entra como ditada, com a divergência apontada); achados da Análise que se contradizem ou que não sustentam o diagnóstico ditado; dado que falta para fechar a conclusão. A skill aponta, não muda o diagnóstico sozinha.

PROPOSTA DE PADRÃO
- Durante a conversa, guardar como proposta (sem mostrar): template escolhido depois de pergunta; frase redigida ou texto ditado sem frase na base; frase da base corrigida pelo usuário; dado fixo do template trocado pelo ditado; pergunta que dependia de preferência e não de dado do exame; frase da base com dado fixo que gerou pergunta ou `[COMPLETAR]`; troca do reconhecimento de voz confirmada e ausente do glossário.
- Só quando o usuário pedir ("/laude propostas" ou equivalente): carregar `--regras propostas` e listar todas, no formato de lá.

CONFERÊNCIA ANTES DA SAÍDA (uma passada só, antes de escrever; sem listar na resposta)
1. Nada no laudo afirma achado associado, negativa de complicação ou Doppler que o usuário não ditou (SÓ O QUE FOI DITADO). Todo achado, medida, lado, qualificador ditado ("leve", "parcial", "nos segmentos passíveis de avaliação", "a maior") e pedido de formato (nota, conclusão, frase nomeada) está no laudo, junto da estrutura a que se refere.
2. Limitação técnica na Técnica e, quando atinge só parte do exame, também como ressalva na frase das estruturas atingidas. A Conclusão não afirma mais do que a Análise (em TC, US e RM, mais do que a frase inteira do achado, antes da retirada da inferência).
3. Nenhuma frase normal contradiz achado do laudo: aplicar EFEITO e as frases prontas e testar as demais negativa por negativa. Fixos: fratura (sacro e cóccix inclusive) → "Demais corpos vertebrais…"/"Demais estruturas ósseas…" abaixo dela; prótese articular → saem a frase óssea normal e a da articulação operada; listese → "Demais corpos vertebrais alinhados…"; componente nomeado → lista dos poupados.
4. Conclusão de TC, US e RM: a revisão crítica das seções CONCLUSÃO REVISADA e ANÁLISE SEM INFERÊNCIA feita em cada achado (nada descritivo a menos na Análise, toda inferência retirada presente na Conclusão, cada linha entendida sozinha) e todo achado anormal da Análise representado, na mesma ordem. Achados do mesmo tipo agrupados.
5. Texto escrito pela skill, lido como o médico solicitante: períodos dentro do limite da seção PROSA, sem intercalação, sem referência ambígua, sem "nota-se"/"observa-se" na abertura, sem lado, região ou palavra repetidos no parágrafo e com cada ação ligada ao achado certo, com todo dado ditado presente.
6. Um laudo por exame ou segmento, cada achado no seu. Comparativo: a conferência de `regras/comparativa.md`.