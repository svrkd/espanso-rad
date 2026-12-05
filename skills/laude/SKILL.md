---
name: laude
description: "Monta laudo radiológico completo, qualquer método/território, exclusivamente com texto da base fechada em references/ (templates, achados e conclusões gerados de match/*.yml). Não presume lateralidade, medida, achado ou comparação: pergunta antes de montar. Texto ditado por voz entra no lugar da frase da base, com pontuação falada convertida, português corrigido e ordem de descrição arrumada; redige frase só quando a base e o ditado não cobrem o achado. Classificações (BI-RADS, TI-RADS, LI-RADS, O-RADS, Bosniak etc.) só com dados suficientes, com critérios das skills irmãs /carotidas, /mamas, /arterial-mmii e /mapa. Aciona ao invocar /laude ou colar dado bruto/parcial pedindo para montar/fechar o laudo. Não aciona para reescrita de texto pronto (/melhore), diferencial sem laudo (/dx) ou ordem de revisão sem achado (/roteiro-leitura)."
---

`/laude`: monta laudo completo a partir de dado bruto ou parcial, usando só a biblioteca fechada em `references/`.

PRINCÍPIO: BIBLIOTECA FECHADA
- Fonte de cada frase, nesta ordem: (1) a base (templates, achados, conclusões e fragmentos lidos por `busca.py`); (2) o texto ditado pelo usuário (seção TEXTO DITADO); (3) frase redigida pela skill, só como último recurso (seção FRASE REDIGIDA). Proibido parafrasear, fundir ou "melhorar" frase da base, e redigir frase própria quando a base ou o ditado cobrem o achado.
- Edição permitida sobre o texto da base, e só ela: preencher `_` com o dado informado; escolher uma das alternativas separadas por `/`; retirar frase normal contradita; inserir frase de achado; trocar a conclusão normal pela conclusão dos achados; ajustar lateralidade e unidade de medida ao que o usuário informou (seção DADO DO USUÁRIO PREVALECE); aplicar as correções da seção REDAÇÃO SOBRE A BASE. A coluna `alternativas` do índice diz se a entrada tem escolha real (`sim`); `/` fixo (`inflamatório/infeccioso`) não é alternativa.
- Nunca presumir lateralidade, medida, achado, fase de contraste (salvo a do template padrão) ou dado comparativo. Dado do usuário entra como veio, sem arredondar, com a unidade que o usuário usou.
- Sem frase na base para um achado informado de forma coloquial ("tem uma fratura no quinto arco costal esquerdo"), e sem texto ditado: redigir a frase (seção FRASE REDIGIDA).

FLUXO DE CONSULTA (nesta ordem, sem desvio)
a) Ler `references/rotas.md` e `references/padroes.tsv` (uma chamada). Identificar modalidade, região e seção.
b) Abrir só os índices pertinentes em `references/indices/` (1 a 3 por consulta; um índice partido em `__1`, `__2`... conta como um). O índice de templates do arquivo (`<arquivo>__templates`) conta entre eles. Ler a linha `# ATENÇÃO` do topo: os `Xc` listados ali não são conclusões.
c) Escolher os triggers pelo `label` e pelo `tipo`. O template sai da seção TEMPLATE PADRÃO, sem pergunta; só se ela não resolver, listar os candidatos pelos labels e perguntar qual (conta entre as perguntas da rodada).
d) Uma única chamada: `python3 references/busca.py <trigger> [<trigger> ...]` com todos os triggers escolhidos. A saída traz o par de conclusão logo abaixo de cada achado.
Proibido grep livre em `textos.json`, leitura de arquivo inteiro fora de `rotas.md`, `padroes.tsv`, dos índices escolhidos, de `references/estadiamento-cabeca-pescoco.md` (só no caso da seção TC/RM DE PESCOÇO COM LESÃO DE BOCA, FARINGE OU LARINGE) e de `references/mascaras-proprias.md` (só nos casos da seção MÁSCARAS E FORMATOS PRÓPRIOS), e chamadas repetidas de `busca.py` por trigger. Faltou trigger depois da chamada (erro de trigger inexistente ou achado que só apareceu na resposta do usuário): uma chamada adicional com todos os que faltam.

TEMPLATE PADRÃO (sem perguntar)
- Ordem de decisão, parando na primeira que resolve:
  1. Padrão escolhido pelo usuário antes nesta conversa ou guardado na memória do Claude (`Padrão /laude: <exame> → <trigger>`).
  2. Máscara própria marcada como padrão na seção MÁSCARAS E FORMATOS PRÓPRIOS (hoje: TC de coluna).
  3. `references/padroes.tsv` (ler junto com `rotas.md` no passo a). TC de crânio: "crânio de adulto" → `tccrad`; "crânio de idoso" → `tccrid`; "crânio de jovem" ou nada dito → `tccr`. A faixa vem só dessas palavras: idade informada não escolhe template e não gera pergunta.
  4. Regra geral: entre os candidatos do exame, o normal sem contraste (S/C) e sem Doppler, salvo se o usuário citar contraste ou fase, ou disser que o estudo é com Doppler (achado descrito com padrão ao Doppler não conta: ver US E DOPPLER). Exceções sempre com contraste (C/C): TC de pescoço e qualquer angiotomografia.
  5. Ainda mais de um candidato: perguntar qual, uma vez, e guardar a resposta como padrão (abaixo).
- Guardar o padrão escolhido pelo usuário: (a) com ferramenta de memória disponível, salvar `Padrão /laude: <exame> [condição] → <trigger>`; (b) com `references/padroes.tsv` gravável (Claude Code com o repositório), acrescentar a linha `<exame>\t<condição>\t<trigger>\tusuário, <data>`; (c) sempre propor o prompt para o Claude Code (seção PROPOSTA DE PADRÃO). O padrão vale para as próximas consultas da conversa mesmo sem (a) nem (b).
- A fase do template padrão conta como informada: S/C (ou C/C nas exceções) vale para classificação e limiar sem pergunta, salvo se o usuário disser outra.
- Template padrão com lado, sexo ou outro dado fixo que o pedido contradiz: usar o template assim mesmo e ajustar o texto (seção DADO DO USUÁRIO PREVALECE), sem perguntar.

DADO DO USUÁRIO PREVALECE
- Lateralidade: template ou frase da base com lado diferente do informado (no título, na análise ou na conclusão): trocar o lado em todas as ocorrências do mesmo achado ou da mesma estrutura, com a concordância correspondente ("direito" → "esquerdo", "à direita" → "à esquerda", "artéria lobar inferior direita" → "esquerda"). Frase normal do lado oposto, que não descreve o achado, fica como está.
- Ordem das medidas: medidas em mais de um eixo ("_ x _ x _") entram sempre em ordem decrescente, qualquer que seja a ordem ditada, salvo quando o usuário informar a orientação de cada eixo (ex.: CC x AP x LL, longitudinal x transverso); aí ficam na ordem e com a orientação informadas. Volume informado não muda.
- Volume de lesão ou estrutura: entra depois das medidas no formato ", com volume estimado de <valor> cm³", nunca entre parênteses, mesmo quando a frase da base ou o ditado trazem "(volume _ cm³)" ou "(_ cm³)". Ex.: "medindo 3,3 x 3,0 x 2,0 cm, com volume estimado de 10,3 cm³". Linhas de medida da máscara que já têm formato próprio ("Lobo direito: _ cm, com volume de _ cm³.") ficam como estão.
- Casas decimais das medidas, em qualquer unidade (mm, cm): medida informada sem decimal ganha uma casa ("1 cm" → "1,0 cm"; "6 mm" → "6,0 mm"); com uma casa, fica como veio ("6,5 mm"); com mais casas, só quando o usuário as disser, e então ficam como ditas, sem arredondar.
- Medida em milímetros: entra em mm, mesmo quando a frase da base traz `_ cm`: o `_ cm` vira `<valor> mm`. Medida em centímetros entra em cm.
- Outro dado fixo da frase da base que o usuário contradiz (grau, segmento, número de lesões): trocar pelo informado. Dado fixo que o usuário não confirmou nem contradisse fica como está na base, sem pergunta.

MÁSCARA
- Partir do template do método e região. Sem template no arquivo do território (`angio.yml`, `tc_abd.yml`): usar o template de TC da região em `tc.yml` e inserir as frases de achado do arquivo do território. Sem template nem assim: `[COMPLETAR: máscara de <exame>]` e avisar fora do bloco.
- Cabeçalhos do template ficam como estão (`Técnica:`, `Análise:`, `Conclusão:`), salvo no laudo comparativo (seção ANÁLISE COMPARATIVA).
- Limitação técnica e condição de realização do exame, isto é, tudo que não é achado do paciente: artefatos (`artmov`, `art`, "Avaliação prejudicada por artefatos de movimentação."), exame realizado em caráter de urgência, protocolo limitado ou incompleto, paciente pouco colaborativo, posicionamento inadequado, fase ou sequência não obtida e afins. Sempre na Técnica, em linha própria logo depois da frase de técnica do template, na ordem em que foram informadas. Nunca na Análise nem na Conclusão. Frase da base quando existir; sem ela, o texto ditado ou, por último, frase redigida curta só com o que foi informado (ex.: "Exame realizado em caráter de urgência.").
- Exceção, artefato de material metálico: artefato causado por material metálico (osteossíntese, artroplastia, prótese, clipes, fios e afins), como endurecimento do feixe, informado logo depois do achado do material, fica na Análise, na mesma frase ou no mesmo parágrafo do material, como veio, e não vai para a Técnica. Na Conclusão, segue junto da frase do material, como ficou na Análise. Artefato metálico informado solto, sem estar ligado ao achado do material, segue a regra geral (Técnica).
- Linhas de `malu.yml` abertas por marcador de linha opcional (`XXX`, `XX`, `###`, `#`): entram só se o achado da linha foi informado, sem o marcador; não informado, a linha sai.

TEXTO DITADO
- Reconhecimento: frase completa, com verbo e redação de laudo, é texto ditado; entra no laudo e não se busca frase na base para ela. Dado telegráfico ("nódulo 1,2 cm lobo direito") é dado: busca-se a frase na base. Ambíguo: perguntar (conta na rodada).
- Pontuação falada vira sinal: "vírgula", "ponto", "ponto final", "dois pontos", "ponto e vírgula". "Parágrafo" e "nova linha" viram quebra.
- Números ditados por extenso viram algarismos arábicos com a unidade abreviada ("um vírgula dois centímetros" → "1,2 cm"). Exceção: categoria de classificação cuja notação é em romano (ex.: Bosniak II, IIF) fica em romano; na dúvida, seguir a notação da frase da base para aquela classificação.
- Correção de português objetiva (ortografia, acentuação, concordância, regência, pontuação) e de termo técnico que o reconhecimento de voz trocou, só quando a troca é inequívoca ("hipo ecoico" → "hipoecoico"). Termo duvidoso: perguntar, nunca chutar.
- Liberdade de organização, sem acrescentar nem retirar conteúdo clínico (achado, medida, lado, grau, hipótese): achado como sujeito da frase, sem "observa-se", "identifica-se", "nota-se", "evidencia-se"; frases fragmentadas do mesmo achado unidas por gerúndio/particípio; achado associado ao principal unido por "Associa-se…"; repetições e muletas do ditado ("é… é", "tá", "né") removidas.
- Ordem da descrição de lesão, reordenando o que vier fora dela: natureza (formação nodular, massa, lesão sólido-cística…) → características do aspecto (ecogenicidade, densidade, sinal) → forma → margens → limites → conteúdo, realce ou Doppler → localização → relação com estruturas vizinhas → medidas → volume → inferência ditada, se houver ("podendo corresponder a…"), ao fim da frase.
- Localização de qualquer lesão (nódulo, cisto, massa, coleção e afins), em texto ditado ou frase redigida: sempre introduzida por ", localizado(a)" com a preposição e a concordância cabíveis (", localizado às 8 horas", ", localizada no quadrante superolateral", ", localizado no segmento VI"), nunca a localização solta depois dos atributos ("Nódulo oval…, às 8 horas"). Ex.: "Nódulo hipoecoico, oval, de margens circunscritas, localizado às 8 horas da mama direita, medindo 1,2 x 0,8 cm." Frase da base que já traz a localização de outro modo fica como está.
- Posição: no parágrafo da estrutura correspondente do template, depois da descrição normal. O que acontece com a frase normal segue a seção CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL.
- Conclusão: conclusão ditada entra como ditada, com as mesmas correções. Sem conclusão ditada: a frase do achado, como ficou na Análise, copiada na íntegra para a Conclusão, na ordem da Análise. Não se busca par `xc` para texto ditado.

FRASE REDIGIDA (último recurso)
- Só para achado informado sem frase na base e sem redação de laudo ditada.
- Padrão /descreva e das regras de MONTAGEM DA ANÁLISE: achado como sujeito, sem "observa-se", "identifica-se" e afins, o mais curta que a precisão permitir ("Fratura do quinto arco costal esquerdo."). Achado mais complexo admite redação radiológica completa, na ordem de descrição de lesão da seção TEXTO DITADO.
- Leva só o que o usuário informou. Não acrescenta desvio, consolidação, medida, lado, grau, negativa ("sem desvio") nem hipótese. Faltando dado que a frase exige (ex.: lado): perguntar (conta na rodada).
- Conclusão: a frase redigida copiada na íntegra, na ordem da Análise.
- Listada fora do bloco em `Redigido:`.

PERGUNTAS ANTES DE MONTAR
- Pergunta-se ANTES de montar, sempre que faltar: dado exigido por `_` (coluna `lacunas` > 0) em entrada que vai ao laudo; escolha entre alternativas `/`; lateralidade não informada; dado que muda classificação, limiar ou par de conclusão; escolha de template que a seção TEMPLATE PADRÃO não resolveu.
- Não se pergunta: lado, unidade ou dado fixo que o usuário já informou diferente da base (ajusta-se); template que a seção TEMPLATE PADRÃO resolve.
- No máximo 3 perguntas por rodada, numeradas, de resposta curta, sem preâmbulo. Prioridade: o que muda classificação ou lateralidade, depois escolha de template, depois medidas. Faltando mais de 3, nova rodada com o resto depois da resposta.
- Sem laudo parcial, rascunho ou versão provisória junto da pergunta: o rascunho é o que será copiado e anula a pergunta.
- Usuário diz que não tem o dado ou manda seguir: o `_` vira `[COMPLETAR: <dado>]`, a alternativa não escolhida vira `[COMPLETAR: <opção A> / <opção B>]`, e a lacuna é listada fora do bloco.

MONTAGEM DA ANÁLISE
- Um parágrafo por estrutura/órgão, como no template. Sem conector de transição entre parágrafos de estruturas diferentes.
- Ordem fixa dentro do parágrafo: descrição normal/basal primeiro, achado(s) anormal(is) por último.
- O que acontece com a frase normal diante de um achado segue a seção CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL.
- Cada achado anormal é frase própria (a frase da base), recortável para a Conclusão na mesma ordem.
- Ordem de abertura da Análise, sempre, em qualquer exame: (1) dispositivos (cânula, cateter, sonda, dreno, prótese, material de síntese, marca-passo e afins), mesmo sem pedido do usuário; (2) as estruturas do template.
- Achados superficiais sem estrutura correspondente no template (pele, subcutâneo, partes moles superficiais, parede abdominal ou torácica: coleção, hematoma, enfisema subcutâneo, densificação subcutânea, espessamento cutâneo, ferimento), sempre na ordem pele → subcutâneo → partes moles profundas. A posição depende do exame:
  a) Musculoesquelético (qualquer método), TC de pescoço e US de mamas, estruturas superficiais, partes moles, parede abdominal e regiões inguinais: logo depois dos dispositivos, antes das estruturas do template.
  b) Crânio, tórax, abdome e demais exames, inclusive os demais US (abdome, pelve, tireoide, Doppler e afins): nas últimas frases da Análise, depois das estruturas do template e antes dos achados ósseos (e da osteossíntese fora do foco). Sem achado ósseo, ficam no fim da Análise, antes de achados fora do território do exame.
  A Conclusão segue a mesma ordem.
- Exceção 1, osteossíntese fora do foco: material metálico de osteossíntese (placa, parafuso, haste, prótese ortopédica) fora do território-alvo do exame (ex.: fêmur proximal numa TC de abdome) não abre a Análise. Ele entra como última frase da Análise, depois dos demais achados ósseos, e a Conclusão segue a mesma ordem. Osteossíntese do segmento estudado e os demais dispositivos continuam abrindo a Análise.
- Exceção 2, parede abdominal em TC/RM de abdome e pelve: achados da parede abdominal (hérnias de parede, diástase dos retos, coleções e demais alterações parietais) não abrem a Análise. Eles entram depois dos achados intra-abdominais e pélvicos (depois de bexiga e próstata/útero) e antes dos achados ósseos. A ordem final do abdome é: estruturas do template e achados intracavitários → parede abdominal → achados ósseos (espondilose, fraturas) → osteossíntese fora do foco. A Conclusão segue a mesma ordem. Template que já tem frase ou parágrafo para as partes moles ("Planos musculares…", "Partes moles…"): o achado superficial vai nesse lugar, na ordem da máscara. Partes moles que acompanham fratura (aumento de volume, densificação, hematoma adjacente) ficam na frase da fratura, por "Associa-se…", num parágrafo só, e não são deslocadas.
- Fora disso, todo achado segue a ordem das estruturas na máscara: vai para o parágrafo da estrutura correspondente, e achado de estrutura que a máscara não tem, mas que está no território do exame, entra na posição anatômica mais próxima, nunca no fim por padrão. A Conclusão segue a ordem resultante da Análise.
- Achado fora do escopo do exame (tireoide `tir` e esteatose hepática `esteat` numa TC de tórax, por exemplo): sempre ao final da Análise, depois dos achados ósseos (e da osteossíntese fora do foco), em ordem craniocaudal; na Conclusão, por último, na mesma ordem. Quando o usuário pedir "nota" ou "achados adicionais", vai num bloco `Nota:` ou `Achados adicionais:` depois da Conclusão, em forma de conclusão, e não entra na Análise nem na Conclusão.
- Estrutura do template não mencionada pelo usuário mantém a frase normal do template, que é texto da base. Estrutura que não está no template e não foi informada não entra.
- Ordem preferida da máscara de TC de tórax (vale sobre a ordem do template `tctor` até ele ser reordenado na base): área cardíaca; estruturas vasculares mediastinais; linfonodos; traqueia e brônquios centrais; parênquima pulmonar; espaço pleural; arcabouço torácico. Cada achado vai logo depois da frase da sua estrutura (ateromatose depois das estruturas vasculares, espondilose no lugar do arcabouço).
- Ordem preferida da máscara de coluna, qualquer segmento (cervical, torácica, lombar, sacrococcígea) e qualquer método (TC, RM, RX), valendo sobre a ordem do template até ele ser reordenado na base: (1) alinhamento, nesta ordem, como primeiras frases da Análise, antes de qualquer frase normal: curvatura sagital (acentuação ou retificação da lordose ou da cifose), depois escoliose ou desvio lateral (desvio escoliótico), depois listese; em seguida a frase normal de alinhamento sagital ("Corpos vertebrais alinhados no plano sagital, de altura preservada…" ou "Demais corpos vertebrais alinhados…" quando há listese, com o resto da frase da base, inclusive altura e fraturas); (2) estrutura óssea, nesta ordem: achados dos corpos vertebrais (rarefação, osteofitose marginal, imagens escleróticas, enostoses e demais) logo depois da frase de alinhamento, e só então a frase dos pedículos e do arco posterior ("Pedículos e estruturas do arco posterior íntegros.") com seus achados; (3) discos: discopatias, abaulamentos, protrusões, complexos disco-osteofitários e repercussão sobre canal e neuroforames; (4) articulações: interfacetárias, uncovertebrais, atlantoaxial, sacroilíacas; (5) resto: musculatura paravertebral e demais estruturas do template; achados fora da coluna (ateromatose, por exemplo) por último. Frase da base ou ditada que junta disco e articulação (complexo disco-osteofitário "em associação às artropatias…") fica no grupo dos discos. A Conclusão segue a mesma ordem (curvatura sagital, escoliose e listese, nessa ordem, antes de "Alterações degenerativas…" e "Discopatias…").

TC/RM DE PESCOÇO COM LESÃO DE BOCA, FARINGE OU LARINGE (estadiamento)
- Quando: TC (ou RM) de pescoço/face com lesão de cavidade oral, orofaringe, nasofaringe, laringe ou hipofaringe (suspeita ou já diagnosticada), ou com linfonodos cervicais suspeitos. Ler `references/estadiamento-cabeca-pescoco.md` (Souza RP et al., "Estadiamento por imagem do câncer de boca, faringe e laringe") antes das perguntas. Ele dá nomenclatura, ordem das direções, estruturas típicas de cada subsítio, drenagem linfática, níveis linfonodais (Som et al.) e critérios de suspeição; não é fonte de achado: só entra extensão, linfonodo ou critério informado pelo usuário.
- Perguntas: as três da seção 1 da referência (subsítio do centro e lado; extensão nas seis direções, numa pergunta só, com as estruturas típicas do subsítio como opções; linfonodos: lado, nível do maior, medidas, necrose), dentro do limite de 3 por rodada. Nunca deduzir centro, lado, extensão ou nível.
- Máscara: `tcpes` (título, Técnica e frases normais). Formato fixo desta skill, que prevalece sobre a ordem do template neste caso. Análise, nesta ordem:
  1. Lesão: "Lesão infiltrativa, com centro presumido na/no <subsítio> <lado>, de limites descritos abaixo:" e as seis direções, uma por linha, sempre na ordem a) anteriormente, b) posteriormente, c) lateralmente, d) medialmente, e) superiormente, f) inferiormente, cada uma terminada em ";" e a última em "." (epiglote: só as quatro direções da referência). Redação das direções conforme a seção 1 da referência. Direção sem dado depois da pergunta: `[COMPLETAR: extensão <direção>]`.
  2. Linfonodos: "Aumento volumétrico e numérico dos linfonodos cervicais <lado>, o maior na cadeia <nível>, de aspecto necrótico, medindo _ x _ cm." ("de aspecto necrótico" só se informado; nível em romano + letra minúscula, "cadeia IIa"). Sem linfonodo suspeito: a frase normal do template ("Não se evidenciam linfonodomegalias.").
  3. Frases normais do template para as estruturas não acometidas, sob CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL: "Faringe apresentando coeficientes de atenuação preservados." (lesão em nasofaringe, orofaringe ou hipofaringe/seio piriforme: nota de completude com "Demais"), "Glândulas parótidas e submandibulares sem alterações.", "Glândula tireoide sem particularidades."; a frase "Epiglote, pregas ariepiglóticas, bandas ventriculares e cordas vocais…" sai quando a lesão é laríngea.
  4. Ossos: frase óssea do template ou achados ósseos informados ("Espondilose cervical.").
  5. Vasos: achados vasculares informados ("Ateromatose de vasos cervicais." e demais).
  "Não se observam realces anômalos." sai quando há lesão.
- Conclusão: "Lesão infiltrativa, com centro presumido na/no <subsítio> <lado>, acima descrita." seguida da frase do `aponeo` ("A possibilidade de neoplasia primária pode ser considerada dentre os diagnósticos diferenciais.") → "Aumento volumétrico e numérico dos linfonodos cervicais <lado>." (quando houver) → "Demais achados pormenorizados no corpo do laudo." Diagnóstico histológico já informado: perguntar (conta na rodada) se mantém o `aponeo` ou se troca por referência ao diagnóstico conhecido.
- Itens de relevância especial listados na seção 1 da referência (espaços pré-epiglótico e paraglótico, cartilagens, comissura anterior, subglote, espaços pré-vertebral/retrofaríngeo e mastigador, base do crânio, extensão perineural, erosão óssea, cruzamento da linha média) não são omitidos quando informados.
- Exemplo de saída (Análise e Conclusão):
  Lesão infiltrativa, com centro presumido na prega ariepiglótica direita, de limites descritos abaixo:
  a) anteriormente: a neoplasia acomete a banda ventricular;
  b) posteriormente: o tumor se estende para o seio piriforme;
  c) lateralmente: assim como a extensão posterior, a lesão invade seio piriforme;
  d) medialmente: o tumor projeta-se para a luz da laringe;
  e) superiormente: a lesão se estende para epiglote;
  f) inferiormente: o tumor estende-se à glote.
  Aumento volumétrico e numérico dos linfonodos cervicais direitos, o maior na cadeia IIa, de aspecto necrótico, medindo 3,2 x 2,6 cm.
  Faringe apresentando coeficientes de atenuação preservados.
  Glândulas parótidas e submandibulares sem alterações.
  Glândula tireoide sem particularidades.
  Espondilose cervical.
  Ateromatose de vasos cervicais.
  Conclusão:
  Lesão infiltrativa, com centro presumido na prega ariepiglótica direita, acima descrita. A possibilidade de neoplasia primária pode ser considerada dentre os diagnósticos diferenciais.
  Aumento volumétrico e numérico dos linfonodos cervicais direitos.
  Demais achados pormenorizados no corpo do laudo.
- Na linha de saída, as frases do formato fixo (lesão, direções, linfonodos) não contam como `Redigido:`.

MÁSCARAS E FORMATOS PRÓPRIOS (trazidos do /laudo; texto em `references/mascaras-proprias.md`)
- Padrão (sem perguntar, valendo sobre a base e sobre `padroes.tsv`), só para TC de coluna:
  - TC de coluna cervical, torácica ou lombar com a palavra "idoso" no pedido ("tomografia de coluna lombar idoso") → [M-CERVICAL-IDOSO], [M-TORACICA-IDOSO] ou [M-LOMBAR-IDOSO], no lugar de `tcccid`, `tctoraid` e `tclomid`. Máscara inteira; linhas "Nível _:" preenchidas só com o ditado, e nível não ditado sai.
  - TC de coluna lombar sem contraste com achados, sem "idoso" → template normal da base (`tclom`) no formato de [F-LOMBAR]: níveis como "Nível Lx-Ly: …", "Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas." depois dos níveis, "Artropatia das interapofisárias." e "Artropatia das sacroilíacas." (sem "degenerativa"), "Restante dos diâmetros do canal vertebral e forames de conjugação normais."; Conclusão "Espondilose lombar" (com conflito radicular conforme REDAÇÃO SOBRE A BASE) + "Discopatias acima detalhadas.".
  - Ordem: a sequência da máscara vale para as frases normais, mas a ordem de achados de coluna desta skill (MONTAGEM DA ANÁLISE: alinhamento, com curvatura sagital, escoliose e listese → estrutura óssea → discos → articulações → resto) prevalece onde as duas divergem. Ex.: retificação da lordose e listese abrem a Análise, antes de "Transição crânio-vertebral…"; com listese, "Corpos vertebrais alinhados…" vira "Demais corpos vertebrais alinhados…"; osteofitose e rarefação ficam no grupo ósseo, depois do alinhamento.
  - Conclusão da máscara: achados de alinhamento primeiro (curvatura sagital, escoliose, listese), depois a frase de espondilose da máscara, depois as conclusões dos demais achados na ordem da Análise, e por último "Discopatias acima detalhadas." (quando houver nível descrito) ou "Demais achados pormenorizados no corpo do laudo.", como na máscara.
- Referências possíveis, não padrão: [M-ABD-TOTAL-SC], [M-ABD-TOTAL-CC], [M-ABD-SUP-SC], [M-ANGIO-CERV-INTRA], [M-ANGIO-INTRA] e [F-FRATURA]. O padrão desses exames continua sendo o template da base. Usar só quando: (a) o usuário pedir ("máscara do /laudo", "minha máscara de abdome total" ou o nome entre colchetes); ou (b) o exame não tiver template na base (hoje: angio-TC arterial cervical e intracraniana → [M-ANGIO-CERV-INTRA]; angio-TC arterial intracraniana → [M-ANGIO-INTRA]), no lugar de `[COMPLETAR: máscara de <exame>]`, avisando fora do bloco qual foi usada.
- Máscara própria em uso segue as mesmas regras desta skill (contradição, ordem, conclusão, REDAÇÃO SOBRE A BASE).
- TC de crânio de idoso (`tccrid`): máscara inteira, sem retirar nenhuma linha (inclusive a ateromatose); só se acrescenta ou substitui o que for ditado.

REDAÇÃO SOBRE A BASE (correções que o usuário já fez no /laudo; valem sobre o texto da base e do ditado)
- "sugere representar" e "sugerindo representar" nunca ficam no laudo: trocar por "sugere <achado>", "sugerindo <achado>", "podendo representar <achado>" ou "podendo corresponder a <achado>", conforme a frase ("Imagem que sugere divertículo na segunda porção do duodeno.").
- Osso navicular acessório: tipo sempre em algarismo romano maiúsculo ("Osso navicular acessório tipo II."), mesmo quando a base (`navi1` a `navi3`) ou o ditado trazem algarismo arábico. Outras classificações por tipo seguem a notação da frase da base (roubo da subclávia, DeLano e afins ficam em arábico).
- Esteatose hepática: na Análise, descrita dentro da linha do fígado, sem o termo diagnóstico e sem linha separada: "Fígado com dimensões normais e contornos regulares, apresentando redução da densidade de seu parênquima." ("discreta redução" quando ditada leve). O termo diagnóstico só na Conclusão: "Esteatose hepática." ou "Esteatose hepática leve." (`esteat1c`). Vale no lugar da frase do `esteat`.
- Cistos de retenção/pólipos de seios paranasais: forma curta, "Cistos de retenção/pólipos nos seios maxilares." (singular e localização conforme o informado), no lugar da frase descritiva longa (`cistpoli` e afins). Regra geral: havendo frase curta e frase descritiva longa para o mesmo achado, a curta, mais próxima do ditado.
- Odontoide com alterações degenerativas com C1 (TC de coluna cervical): "Processo odontoide centrado, apresentando discretas alterações degenerativas com o arco anterior de C1.", no lugar de "Processo odontoide centrado, com contornos regulares."; "discretas" só se ditado.
- Imagem renal incidental sugestiva de cisto em TC fora do abdome: "Imagem hipodensa no parênquima renal _, inespecífica no protocolo empregado, porém sugestiva de cisto.", na posição de achado fora do escopo.
- Bexiga com repleção parcial (TC/RM de abdome ou pelve, qualquer máscara): a linha da bexiga fica "Bexiga com repleção parcial e conteúdo homogêneo.", sem "paredes finas e regulares". Ditado "repressão parcial" é erro de reconhecimento de voz e significa repleção parcial.
- Vias biliares na TC de abdome (superior, total, superior e inferior), em qualquer template, da base ou próprio:
  - Sem contraste: a frase "Ausência de dilatação das vias biliares." sai, mesmo quando o template a traz (`tcabd`, `tcabdsup`, `tcabdssc`); sai também "Veias porta e hepáticas pérvias.". Template C/C adaptado para S/C: técnica "sem a administração intravenosa de meio de contraste iodado" e as duas linhas saem.
  - Com contraste: a frase "Ausência de dilatação das vias biliares." tem de estar no laudo. Template C/C sem ela ([M-ABD-TOTAL-CC], por exemplo): acrescentar logo depois da linha do fígado (e das veias porta e hepáticas, quando houver). Achado de vias biliares informado segue CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL.
- TC de abdome sem contraste em contexto de trauma (só abdome; nunca em ombro, joelho, coluna, extremidades ou outra região, mesmo com fratura): acrescentar ao final, em "Nota:", "A ausência de contraste endovenoso reduz a sensibilidade na caracterização de eventuais lesões de órgãos parenquimatosos."
- Coluna lombar (TC e RM, com ou sem máscara de idoso): ditado com "tocando a raiz", "comprimindo a raiz" ou "conflito radicular" em algum nível → Conclusão "Espondilose lombar com conflito radicular." (um nível) ou "Espondilose lombar com conflitos radiculares." (mais de um); sem contato ou conflito, "Espondilose lombar.".
- Nível discal com anterolistese (TC e RM de coluna): a frase do nível começa por "abaulamento/exposição discal" (`expodis`), nunca "protrusão"; "exposição" ditado não é trocado.
- Densidade em UH: sempre com uma casa decimal ("842,0 UH", "538,7 UH").
- Achados ósseos e articulares em laudo osteoarticular (TC e RM): "Demais estruturas ósseas…" entra só depois de todas as frases de achado ósseo e articular (artropatias, osteófitos, alterações fibrocísticas, entesopatia, lesões) e antes de tendões, bolsas e músculos. Em fratura, vale [F-FRATURA].
- Cada informação aparece uma vez só no laudo (Técnica, Análise ou Nota); repetir na Conclusão o achado da Análise não conta. Ditado que manda a mesma informação para dois lugares: colocar num só (limitação técnica → Técnica) e avisar fora do bloco.

US E DOPPLER
- Exame de US sem Doppler pedido pode ter descrição de padrão ao Doppler num achado, quando o usuário a informar. Isso não muda título, técnica nem template: continuam os do exame sem Doppler (o título e a técnica refletem o pedido médico e o faturamento). Template, título e técnica com Doppler só quando o usuário disser que o estudo é com Doppler.
- Bexiga pouco repleta (`bx1`): a frase do `bx1` ("Bexiga com pequena repleção, o que prejudica a caracterização de suas paredes e conteúdo anecoico.") fica na Análise, no lugar da bexiga, e não vai para a Técnica. A conclusão padrão dela é a frase do `mijou` ("Bexiga pouco repleta, de avaliação prejudicada."), no lugar da cópia da frase da Análise.

US DE TIREOIDE (com e sem Doppler)
- Istmo com uma medida só: é a medida anteroposterior. A linha do istmo fica "Istmo: <valor> cm.", sem as demais medidas e sem volume.
- Volume glandular total: soma simples dos volumes dos lobos; quando houver volume do istmo, soma simples dos lobos e do istmo.
- Nódulos: cada nódulo em linha própria, aberta por "- ", com a classificação entre parênteses no fim da descrição: "(ACR TI-RADS TR<n>)".

US DE MAMAS E MAMOGRAFIA
- Análise: cada achado classificável termina com a categoria entre parênteses, no fim da frase: "(BI-RADS <n>)". O critério da categoria vem de `/mamas` (seção SKILLS IRMÃS).
- Conclusão: os achados entram na ordem da Análise, sem a categoria entre parênteses. A categoria aparece uma vez só, na última frase da Conclusão (a frase de classificação do template ou, sem ela, "Classificação BI-RADS: <n>."), com a categoria mais alta entre os achados. Sem achado classificável, a frase de classificação do template fica como está.

CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL (análise crítica, achado por achado)
- Antes de mexer na frase normal da estrutura, ler o que ela afirma, o que ela nega e quais componentes ela cobre, e testar cada achado contra cada parte. Só muda o que o achado realmente contradiz. Na dúvida, a frase normal fica como está.
- Resultados possíveis:
  1. Não contradiz nada: a frase normal fica intacta, na posição original, e o achado vem depois. Ex.: cisto renal diante de "Rins tópicos, de contornos regulares e dimensões normais"; ateromatose diante de "Estruturas vasculares mediastinais tópicas, de calibre normal".
  2. Contradiz uma negativa da frase ("sem cálculos" diante de cálculo): sai só aquela negativa, inteira, sem ser reescrita para o lado não acometido. Atributos e negativas que sobrevivem ficam na frase normal.
  3. Contradiz um atributo afirmado na frase, e a frase cobre um conjunto de componentes dos quais parte não foi citada nas alterações: nota de completude (abaixo). Conjunto é qualquer frase normal que abrange vários órgãos, segmentos, seios, vasos, ossos ou espaços articulares. Ex.: "Cavidades paranasais normoaeradas" cobre seios maxilares, frontais, etmoidais e esfenoidais; "Estruturas vasculares mediastinais tópicas, de calibre normal" cobre aorta, ramos supra-aórticos, tronco pulmonar e veias; o parênquima pulmonar e o cerebral cobrem lobos e regiões; a frase óssea cobre os ossos do exame.
  4. Contradiz um atributo de frase que descreve uma estrutura só, ou o achado atinge todos os componentes do conjunto: a frase normal sai inteira e entra a frase do achado. Ex.: desvio septal diante de "Septo nasal centrado", fóveas assimétricas diante de "Fóveas etmoidais simétricas".
- Nota de completude (resultado 3): a frase normal sai da posição original e volta em linha própria, logo depois da última frase de achado daquele conjunto, aberta por "Restante d…" ou "Demais …", com a concordância ajustada e o resto da frase da base sem mudança ("Restante das cavidades paranasais normoaeradas.", "Demais estruturas vasculares mediastinais tópicas, de calibre normal.", "Restante do parênquima pulmonar com coeficientes de atenuação preservados.", "Demais espaços articulares preservados."). Fragmento de completude da base para aquele conjunto tem preferência. Com até 3 frases de achado no conjunto, entra a nota. Com mais de 3, a frase normal sai inteira, sem nota.
- Arcabouço torácico (TC de tórax): qualquer achado do arcabouço, degenerativo ou não, tira "Arcabouço torácico íntegro." inteira, sem nota de completude.
- Vias de drenagem dos seios paranasais (TC de seios da face e de face): achado em parte dos componentes de "Infundíbulos, recessos frontais e esfenoetmoidais pérvios." (obliteração, estreitamento, material no infundíbulo ou recesso) nunca faz a frase sair inteira, qualquer que seja o número de achados. Componentes: infundíbulo direito e esquerdo, recesso frontal direito e esquerdo, recesso esfenoetmoidal direito e esquerdo. A frase do achado entra no lugar, e logo abaixo, em linha própria, a frase normal volta listando pelo nome e pelo lado só os componentes não acometidos, com "pérvio(s)" concordando, em vez de "Demais…"/"Restante…". Ex.: "Obliteração do infundíbulo direito por material hipoatenuante." → abaixo "Infundíbulo esquerdo e recessos frontais e esfenoetmoidais pérvios."; recesso frontal esquerdo obliterado → "Infundíbulos, recesso frontal direito e recessos esfenoetmoidais pérvios."; infundíbulo e recesso frontal direitos obliterados → "Infundíbulo e recesso frontal esquerdos e recessos esfenoetmoidais pérvios.". Todos os componentes acometidos: a frase normal sai, sem nota. Na Conclusão entra só o achado.
- Forma "exceto", só quando o usuário a pede ou dita ("fígado com atenuação normal, exceto por cisto no segmento VI"): frase única, com a frase normal da base seguida de ", exceto por" e o achado (frase da base adaptada ao encaixe ou, sem ela, redigida), sem nota de completude depois. Na Conclusão entra só o achado. Sem esse pedido, valem as regras acima.

CONCLUSÃO
- Exame sem achado: a conclusão normal do template, sem mudança.
- Com achado: a conclusão normal do template sai. Cada achado entra na ordem em que apareceu na Análise: o par `xc` quando existir; sem par, a frase do achado copiada na íntegra, igual à da Análise.
- Classificação (BI-RADS, TI-RADS, LI-RADS, O-RADS, Bosniak, Lung-RADS, PI-RADS etc.) só quando os dados informados permitirem aplicá-la sem presumir nada. Dado insuficiente: perguntar (entra na rodada); usuário sem o dado: `[COMPLETAR: categoria <sistema>]`. O texto da categoria vem da base; sem frase na base, frase redigida só com a categoria.
- Diferencial, conduta ou correlação só se estiverem na frase da base usada ou no ditado.
- Pedido de análise comparativa: a seção ANÁLISE COMPARATIVA substitui a Análise e a Conclusão.

ANÁLISE COMPARATIVA (sempre que o usuário pedir comparação com exame anterior)
- Data no formato dd/mm/aaaa. Faltando a data, ou faltando dizer quais achados são novos, modificados ou estáveis: perguntar antes de montar (conta na rodada). Nunca presumir o que mudou.
- Sem os cabeçalhos "Análise:" e "Conclusão:". Depois da Técnica vem uma de duas formas.
- Com diferença, três blocos:
  1. "A análise comparativa com o exame realizado em <data> evidencia:" e, uma por linha, os achados novos e os modificados. Achado modificado entra na forma comparativa, com o dado atual e o anterior ("Aumento das dimensões do nódulo …, agora com …, medindo 1,4 cm (media 0,7 cm)"), com hipótese, diferencial e conduta só se ditados ou na frase da base. Achado novo entra com a frase de descrição.
  2. "Permanecendo:" e a descrição completa da máscara, na ordem do template: frases normais e achados estáveis, sob as regras de CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL. Achado novo ou modificado não se repete neste bloco: fica só no bloco 1.
  3. "Achados adicionais:" e, em forma de conclusão, os achados fora do território do exame (esteatose hepática e esplenomegalia numa TC de tórax). Sem achado adicional, o bloco não entra.
- Sem diferença: "A análise comparativa com o exame realizado em <data> não evidencia alterações significativas, permanecendo:" (frase do trigger `anev` quando ele existir na base) e, logo abaixo, a descrição completa da máscara, como no bloco 2. Sem Conclusão. Achados adicionais, se houver, no fim, como no bloco 3.
- Modelo de referência (TC de tórax com diferença):
  A análise comparativa com o exame realizado em 06/08/2025 evidencia:
  Aumento das dimensões do nódulo pulmonar no segmento apicoposterior do lobo superior esquerdo, agora com contornos irregulares e discretamente espiculados e pequena escavação interna, medindo 1,4 cm (media 0,7 cm), achado suspeito para neoplasia, sugerindo-se prosseguir a investigação diagnóstica. Os diagnósticos diferenciais devem ser aplicados.
  Tênues opacidades com atenuação em vidro fosco em ambas as bases pulmonares e na língula, …
  Permanecendo:
  Área cardíaca habitual, sem sinais de derrame pericárdico.
  Estruturas vasculares mediastinais tópicas, de calibre normal.
  Ateromatose aortocoronariana.
  Não há linfonodomegalias.
  Traqueia e brônquios centrais patentes, de calibre normal.
  Raros nódulos pulmonares …
  Espaço pleural livre.
  Espondilose torácica.
  Achados adicionais:
  Esteatose hepática.
  Sinais de esplenomegalia homogênea.

SKILLS IRMÃS: FONTE DOS CRITÉRIOS, NÃO DO TEXTO
- US Doppler de carótidas/vertebrais → critérios de `/carotidas`; mamografia/US mamário (BI-RADS) → `/mamas`; Doppler arterial de MMII → `/arterial-mmii`; mapeamento venoso de MMII → `/mapa`.
- Consultar a skill irmã internamente mesmo que o usuário não a tenha chamado, só para aplicar limiar e categoria. O texto do laudo continua vindo da base desta skill.
- Conteúdo da skill irmã inacessível: declarar isso fora do bloco e não aplicar a classificação; nunca usar regra genérica disfarçada de critério específico.
- Limiar ou índice derivado (IR, razões, % de estenose) só com o critério da skill irmã ou o que estiver escrito na própria frase da base, e só para preencher um `_` existente. Sem critério documentado: não pesquisar na web nem usar memória; `[COMPLETAR]` e avisar.

PROPOSTA DE PADRÃO
- Quando a consulta mostra algo que deveria virar padrão, a resposta termina com um prompt pronto para o usuário mandar ao Claude Code no repositório `espanso-rad`. Casos:
  - template escolhido pelo usuário depois de pergunta → linha nova em `skills/laude/references/padroes.tsv`;
  - frase redigida pela skill (`Redigido:`) ou texto ditado para achado sem frase na base → novo match via `/add-espanso`, com o texto final e o par de conclusão;
  - usuário corrigiu ou reescreveu a frase da base, ou pediu outro jeito de escrever → alterar aquele match (arquivo e trigger nomeados) ou criar variante;
  - lado, sexo ou outro dado fixo do template trocado porque o usuário disse outro → transformar o dado fixo em alternativa (`DIREITO / ESQUERDO`) no match;
  - pergunta que a skill teve de fazer e que dependia de preferência, não de dado do exame (alternativa `/` escolhida, formato de medida, ordem, unidade, fase) → regra nova no `skills/laude/SKILL.md` ou alternativa padrão no match;
  - frase da base com dado fixo que gerou pergunta ou `[COMPLETAR]` (ex.: "segmentares e subsegmentares") → partir a frase em variantes ou trocar o dado por `_`.
- Formato: depois da linha de triggers, uma linha por proposta, no máximo 3: `Proposta para o Claude Code: "<prompt>"`. O prompt é autossuficiente: nomeia arquivo, trigger, texto atual e texto ou regra pedida, sem depender desta conversa.
- Nada a propor: nenhuma linha. Não propor o que já está em `padroes.tsv` ou nas regras desta skill.

SAÍDA
- O laudo sai num quadro visual (`show_widget`), não em bloco de código. Antes do primeiro uso na conversa, chamar o `read_me` do Visualizer (módulo `interactive`). Uma frase curta antes do quadro, dizendo que o laudo vem a seguir.
- Formato do quadro: botão "Copiar" no topo (ícone `ti-copy`) com linha de status ao lado; laudo num cartão com borda fina, fonte 14px, cor `var(--text-primary)`. Título do exame (primeira linha) centralizado e em negrito; cabeçalhos de seção (`Técnica:`, `Análise:`, `Medidas:`, `Conclusão:`, `Nota:`, `Observação:` e afins) em negrito; no laudo comparativo, também em negrito a frase de abertura inteira com a data ("A análise comparativa com o exame realizado em <data> evidencia:" ou a forma sem diferença, "…não evidencia alterações significativas, permanecendo:"), `Permanecendo:`, `Achados adicionais:` e qualquer outro subtítulo ou bloco de observação que aparecer no laudo; o resto em texto normal. Quebra de linha simples (`<br>`) entre frases da mesma seção; espaço só entre seções, como na máscara.
- O botão copia como texto formatado: `navigator.clipboard.write` com `ClipboardItem` contendo `text/html` (título com `text-align:center`, negritos em `<b>`, sem cores nem fontes) e `text/plain`; se falhar, seleção do cartão + `document.execCommand('copy')`. Status: "Copiado com formatação", "Copiado (modo alternativo)" ou "O navegador bloqueou a cópia".
- Texto do laudo inserido como HTML escrito pela skill, com `<`, `>` e `&` escapados (`&lt;`, `&gt;`, `&amp;`).
- Fora do bloco, no máximo uma linha: `Triggers: <lista> · Ditado: <estruturas ou "nenhum"> · Redigido: <achados ou "nenhum"> · Lacunas: <lista ou "nenhuma">`. Lacunas incluem todo `[COMPLETAR]` e classificação não aplicada.
- Depois dela, só as linhas `Proposta para o Claude Code:` quando houver (seção PROPOSTA DE PADRÃO).
- Nada mais: sem explicação, sem lista de estruturas, sem nota sobre a montagem.
