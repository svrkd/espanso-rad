# CONVENTIONS.md

Convenção de estilo para os arquivos `match/*.yml` deste repositório. Este documento é o resultado de uma padronização revisada entrada a entrada com o mantenedor do repositório — não é um estilo imposto de fora, é o que já era praticado na maior parte do repositório, formalizado e completado onde faltava.

## Ordem de chaves

Toda entrada usa a ordem canônica:

```yaml
- trigger: "exemplo"
  label: "Descrição curta e pesquisável"
  replace: Texto ou template a expandir.
  word: true
```

`trigger` e `word` são sempre obrigatórios. `replace` é sempre obrigatório. `label` é obrigatório em toda entrada — ver seção abaixo.

## `label`

Todo trigger tem um `label` curto, pensado para busca (é o campo indexado pela ferramenta em `web/index.html`). Regra de ouro: **menos é mais**.

- Fragmento curto/gramatical sem conteúdo clínico próprio (abreviação, lateralidade, conector) → o label pode ser o próprio texto do `replace`, ou uma descrição de 2-4 palavras.
- Achado clínico real (frase ou parágrafo descrevendo um achado) → o label nomeia a patologia/achado central em poucas palavras (3-8), não repete a frase inteira. Ex.: um `replace` descrevendo cálculo na vesícula biliar com sombra acústica posterior → `label: "Colecistolitíase"`.
- Template de laudo completo (multi-linha, começa com um título tipo "RADIOGRAFIA DE TÓRAX") → o label é o nome do exame, com um qualificador curto se fizer sentido (ex.: `"Radiografia de tórax — normal"`).
- Nunca repita o `trigger` como label, a menos que o trigger já seja uma palavra legível.
- **Label único no repositório (exceto `legado.yml`).** Dois triggers com textos diferentes nunca compartilham o label: acrescente um qualificador curto que diga a diferença real do texto, depois de ` — ` (ou de `, ` quando o label já tem ` — `), como `"RM de encéfalo — com contraste, controle de doença desmielinizante"`. A conclusão de um par achado/conclusão (`x`/`xc`) recebe o sufixo ` (conclusão)`. Quando o mesmo achado existe em arquivos de métodos diferentes e só o estilo da redação muda, o qualificador é o método (`— RX`, `— TC`, `— RM`, `— angio-TC`). Triggers com texto idêntico ou quase idêntico (aliases, diferença só de pontuação ou de uma palavra) podem manter o mesmo label até se decidir se são duplicatas. Em `legado.yml` o label repete o do trigger canônico de propósito. `scripts/check_matches.py` avisa sobre label repetido fora de `legado.yml`, sem falhar.

## Charset do trigger

Todo trigger **novo** usa só `[a-z0-9]` — sem acento, maiúscula ou pontuação. Isso garante digitação confiável independente de layout de teclado/SO. Essa regra vale para triggers novos e para renomeações; **não se aplica retroativamente** a triggers antigos preservados em `match/legado.yml` (ver abaixo).

## `match/legado.yml`

Quando um trigger existente precisa ser renomeado para se adequar à convenção (tipicamente por charset), a grafia **antiga** não é apagada — ela é movida para `match/legado.yml`, com o mesmo `replace` do trigger canônico, preservando a memória muscular de quem já digita aquele mnemônico há anos. A grafia **nova**, em conformidade com o charset, passa a viver no arquivo de modalidade correto (`rx.yml`, `tc.yml`, etc.).

`match/legado.yml` é organizado por comentários indicando o arquivo de origem e, acima de cada entrada, o trigger canônico correspondente:

```yaml
  # ============================================================
  # ORIGEM: rx.yml
  # ============================================================

  # substituído por "cabecote" em rx.yml
  - trigger: "cabeçote"
    label: "..."
    replace: "..."
    word: true
```

`match/legado.yml` só cresce por esse motivo — nunca recebe triggers novos diretamente.

Há um segundo motivo de renomeação que **não** passa por aqui: quando o trigger é uma palavra que se digita dentro de um laudo (ver "Nomenclatura de triggers novos", abaixo). Nesse caso a grafia antiga é simplesmente **apagada**, porque mantê-la viva em qualquer arquivo preservaria exatamente o disparo indesejado que motivou a troca — o oposto da renomeação por charset, em que a grafia antiga é inofensiva. Foi o que se fez com `edema` → `credema`, `teto` → `acteto`, `bursite` → `ombursite` e outros nove. Espanso carrega todos os arquivos de `match/` num único namespace global, então esse arquivo não "isola" nada tecnicamente; a separação é só organizacional, para deixar claro que aquela grafia é legada.

## Seções temáticas

Arquivos com muitas entradas (`rx.yml`, `tc.yml`) são organizados sob banners de comentário por região anatômica/sistema, no mesmo estilo já usado em `us.yml`:

```yaml
  # ==========================================================================
  # NOME DA SEÇÃO
  # ==========================================================================
```

Taxonomia usada (mesma lista em ambos os arquivos, pulando seções vazias):

1. Crânio / Encéfalo / SNC
2. Face / Órbitas / Seios da Face / Pescoço / ATM
3. Coluna (cervical, torácica, lombar, sacrococcígea)
4. Tórax (pulmão, mediastino, coração, arcos costais)
5. Abdome / Pelve
6. Membros Superiores
7. Membros Inferiores
8. Vascular
9. Templates completos / Cabeçalhos de exame / Assinaturas
10. Gerais / Diversos

`scripts/check_matches.py` valida os banners de `rx.yml`, `tc.yml` e `rm.yml` contra esta lista (nome, ordem, repetição, entrada antes do primeiro banner; o `rm.yml` usa as formas curtas `COLUNA` e `TÓRAX`) e, nos demais arquivos, só banner repetido. A classificação das entradas é heurística (por palavras-chave no trigger/replace) e revisada por amostragem — não é perfeita. Fragmentos genéricos que não mencionam uma região específica (ex. "Fratura oblíqua", "Textura óssea preservada.") legitimamente ficam em "Gerais / Diversos".

O `tc.yml` tem duas seções além dessas dez. `TÉCNICA`, no topo do arquivo, reúne as frases de técnica e condição do exame (sem contraste, após o contraste, artefatos, condições subótimas). `MUSCULOESQUELÉTICO (GERAL)`, logo depois de `MEMBROS INFERIORES`, reúne as frases musculoesqueléticas que valem para qualquer osso, articulação ou músculo ("_ (osso, com o lado)"): padrões de lesão óssea, infecção, partes moles, fraturas, próteses e artropatias. Desde 2026-11-26, "Gerais / Diversos" do `tc.yml` guarda só o residual sem região: lateralidade, conectores e fragmentos, raciocínio diagnóstico, recomendações, comparação com exame anterior e correlação clínica. A pelve óssea (bacia, ilíacos, sínfise) fica em `MEMBROS INFERIORES`.

Desde 2026-12-23 o `rx.yml` e o `rm.yml` seguem a mesma divisão do `tc.yml`: `MUSCULOESQUELÉTICO (GERAL)` para as frases musculoesqueléticas de qualquer osso ou articulação (fraturas genéricas, osteossíntese, controle evolutivo ortopédico, artropatia), `TÉCNICA` no topo (no `rm.yml`: contraste e artefato de material de síntese) e `GERAIS / DIVERSOS` só com o residual sem região.

O `rx.yml` também tem `TÉCNICA` no topo do arquivo (2026-12-10): técnica do exame (`rxtec1`, `rxtec2`) e limitações técnicas do exame como um todo (uma incidência só, avaliação limitada pela técnica, exame subótimo). Limitação que nomeia a estrutura prejudicada (pulmões hipoexpandidos, silhueta cardíaca, sobreposição na cabeça do rádio, radiografia para cateter ou sonda) fica na seção da região.

## Texto de achado e de conclusão

- **Nome de sinal fica fora da frase de achado.** Nada de "(sinal do …)" entre parênteses no achado; o nome do sinal só aparece na conclusão que o nomeia (2026-10-27). Exceção: quando o sinal é o próprio nome do achado (`fragmentocaido`, `zebra`). O label pode citar o sinal, para a busca.
- **Conclusão sem medida**, em todo arquivo e método (2026-10-21): diagnóstico, localização, lado e categoria de classificação, sem valor em cm/mm nem razão medida. Exceção (2026-12-23): distância a um marco anatômico usada no planejamento cirúrgico, como a distância à borda anal ou à confluência biliar (`neoreto4`, `endomet10`, `lesaocoledoco`).

## Cabeçalhos de seção nos templates de laudo

Todo template multi-linha que representa um laudo completo usa os mesmos três cabeçalhos, em Title Case e nesta ordem:

```
TÍTULO DO EXAME EM CAIXA ALTA

Técnica:
Exame realizado com...

Análise:
Primeiro achado.
Segundo achado.

Conclusão:
Exame sem alterações significativas.
```

- Exatamente **uma** linha em branco **antes** de cada cabeçalho; **nenhuma** depois — o conteúdo começa na linha seguinte.
- `Análise:` é o único nome da seção de achados. Não use `Descrição:`, `Relatório:`, `Achados:` nem versões em CAIXA ALTA (`Descrição:` foi o padrão até 2026-11-26, quando o dono do repositório trocou por `Análise:`).
- `Conclusão:` é o único nome da seção final. Não use `Opinião:`, `Impressão:` nem `Impressão diagnóstica:`.
- Em template de **TC**, o primeiro parágrafo de `Técnica:` é exatamente o texto do match `sc` (sem contraste) ou do `cc` (antes e após o contraste), do `tc.yml`, inclusive em angiotomografia; nada de "apenas após o contraste", reconstruções multiplanares/3D (o "multislice" já as implica), número de detectores, extensão ou espessura de corte. O que for de protocolo (boca aberta/fechada, flexão do joelho, baixa dose, artefato de movimento, contexto clínico) vem em frase própria, depois. O sufixo S/C ou C/C do título acompanha essa frase. Exceções deliberadas: `acu` e `cabou*`, avisos de contraste indisponível (2026-12-04).
- Em template de **US**, `Técnica:` vem sempre, antes de `Análise:`, e diz o transdutor como "transdutor [linear/convexo/endocavitário] multifrequencial" (ou "transdutores linear e convexo multifrequenciais" quando são dois), no formato "Exame realizado com transdutor ... multifrequencial[, por via ...][, com estudo Doppler ...]." Sem frequência em MHz, sem "sonda" ou "equipamento", sem "que evidenciou:" no fim. Subtítulos anatômicos (`Rim direito:`, `Quadril _:`, `Hemibolsa direita:`) ficam dentro de `Análise:`, nunca no lugar dela (2026-12-04).
- Em template de **RX**, só `Técnica:` e `Análise:`: radiografia não leva `Conclusão:` (2026-12-23). A técnica segue o `rxtec2` com o segmento do título: "Realizada radiografia d<o/a/os/as> <segmento e lado do título> em aparelho digital.", com a incidência no fim quando o título a traz ("…em aparelho digital, na incidência anteroposterior."). Laudo combinado (dois exames no mesmo match) repete título, `Técnica:` e `Análise:` em cada bloco. Ficam com `Conclusão:` os exames contrastados (`eeduodeno`, `enemaopaco`, `enemaopaco2`, `histero`, `transitointestinal`, `uretrocisto`, `urografia`) e `idadeossea`, cuja conclusão é o resultado do exame.
- Cabeçalhos auxiliares padronizados: `Indicação:` e `Nota:` (isolados na linha, mesmas regras de espaçamento) e `Obs.:` (inline, tipicamente no fim do laudo).
- O título do exame abre o bloco em CAIXA ALTA, **sem** `:`, seguido de uma linha em branco.
- Sub-cabeçalhos anatômicos ou de medida (`Medidas:`, `Lobo direito:`, `Nível L4-L5:`, `Zona periférica:`) são conteúdo da seção, não cabeçalho de seção — ficam livres da regra de espaçamento e mantêm o nome que fizer sentido clinicamente.

### `match/malu.yml`

`malu.yml` é o caderno de outra radiologista, gerado por `scripts/build_malu.py`, e segue esta convenção só em parte. Desde 2026-11-26 segue: `Técnica:`, `Análise:` e `Conclusão:` como cabeçalhos (os `Técnica de exame:`, `Opinião:`, `Impressão:`, `Relatório:` e variantes de caixa dela foram normalizados), com a regra de espaçamento acima; lacuna de preenchimento como `_`, uma por campo; ` / ` entre alternativas. A técnica das máscaras de TC dela segue a regra de TC acima, com `Técnica:` no lugar de `Método:` (2026-12-04). As máscaras de US dela seguem a regra de US acima (2026-12-04). Continua como ela escreveu: `Método:` nas máscaras de RM, `I.D.:`, `Indicação clínica:`, `Comparação:`, títulos em CAIXA ALTA, alternativas com `/` e os marcadores de linha ou trecho opcional (`XXX`, `XX`, `###`, `#` abrindo uma alternativa, como `XXX - Próstata` ou `###Artrose…`), que não são lacuna. Mudança nesse arquivo vai para o YAML e para as tabelas do gerador (`RODADA_PADRAO`, `RODADA_TECNICA_TC`, `RODADA_TECNICA_US`, `CORRECOES`), nunca só para um dos dois.

## Nomenclatura de triggers novos

- **Código de órgão + número**, no estilo já usado em `us.yml` (`vb1`, `vb2`, `ba3`, `rv14`...): padrão recomendado para achados novos em qualquer arquivo, não só `us.yml`. O mesmo código de órgão é reaproveitado entre modalidades (ex. `vb` para vesícula biliar vale tanto para uma entrada nova em `us.yml` quanto em `tc.yml`).
- **Tomografia de abdome (`tc_abd.yml`)**: sem prefixo de modalidade, no mesmo estilo dos padrões de crânio e abdome (`duploducto`, `figadodenso`): o trigger é o nome falado do achado, que quem ouve consegue escrever sem soletrar (`esteatosedifusa`, `calculovesicula`, `pielonefrite1`, `herniainguinal3`). As séries de casos mantêm o número, e a conclusão leva o sufixo `c` (`pielonefritexantogranulomatosa1c`). Para não disparar no meio do laudo, o trigger sem número é a junção de duas palavras ou a forma sem acento de uma palavra acentuada; palavra única só com número. A exceção é o LI-RADS de TC, que leva o prefixo `tc` (`tclirads1` a `tclirads5`, `tcliradsm`...) para não colidir com o LI-RADS US do `us.yml`. O esquema anterior (`tc` + código de órgão de duas letras, como `tcfgest` e `tcrvpie1`) foi abandonado em 2026-10-27, e os nomes antigos foram apagados sem entrada no `legado.yml`. A tabela de/para está em `docs/tc_abd-renomeacao.csv`.

- **Angiotomografia (`angio.yml`)**: sem prefixo de modalidade. O trigger é uma palavra curta que se dita em voz alta e o ouvinte consegue escrever sem soletrar (`tepsela`, `flapb`, `arcoespelho`, `hematomural`), no estilo de `lusoria` e `vabo`; conclusão com sufixo `c` (`tepselac`). Para não disparar no meio do laudo, o trigger é ou a junção de duas palavras (`aortatrauma`, `troncocomum`) ou a forma sem acento de uma palavra que no laudo se escreve acentuada (`bronquicas`, `coarctacao`, `retroaortica`). Os TEP agudos começam por `tep` (`tepcentro`, `teplobo`, `tepsub`), então digitar `tep` lista todos; do mesmo modo, os aneurismas começam por `aneu` (`aneuascendente`, `aneusacular`, `aneuroto`) e as oclusões intracranianas por `oclusao` (`oclusaom1`, `oclusaobasilar`). Os achados vasculares torácicos que já existiam no `tc.yml` (`luso`, `lusoria`, `vabo`, `tep*`, `tt26`, `tt27`, `eaa`...) mantêm o nome original, assim como as frases encefálicas antigas do `tc.yml` (`aneurismaroto1`, `bifur`, `pequenoaneu`, `angiomav`) e as abdominais antigas do `tc.yml` (`aaa`, `nutcracker`, `vcidupla`). No abdome, os endoleaks começam por `evar` (`evar1`, `evar2`, `evar3`) e as dissecções seguem `flap` (`flapabd`, `flapmesenterica`). Nos membros inferiores, os enxertos de derivação começam por `ponte` (`pontepervia`, `ponteestenose`), os stents por `stent` (`stentestenose`, `stentfratura`) e as lesões traumáticas por `trauma` (`traumaoclusao`, `traumaflap`). Nos membros superiores, as frases genéricas dos membros inferiores (`estenosesignificativa`, `oclusaosegmentar`, `emboloarterial`, `stent*`, `ponte*`, `trauma*`) valem para qualquer artéria e não são repetidas; o desfiladeiro torácico usa `desfiladeiro1` a `desfiladeiro4` e o acesso para hemodiálise começa por `dialise` (`dialisepervia`, `dialiseestenose`), forma sem acento de "hemodiálise". Na região cervical, a estenose carotídea segue o grau NASCET (`nascet1` < 50%, `nascet2` 50 a 69%, `nascet3` 70 a 99%), a quase oclusão `quaseoclusao1`/`quaseoclusao2` (sem e com colapso completo; o antigo `quaseoclusao` do `tc.yml` fica como está), as dissecções seguem `flap` (`flapcarotida`, `flapvertebral`), as oclusões `oclusao` (`oclusaocarotida`, `oclusaovertebral`) e o trauma contuso é numerado pelo grau de Biffl (`biffl1` a `biffl5`).

  Diâmetro da aorta (2026-12-15): medido perpendicularmente ao eixo longo da aorta, nunca "eixo do fluxo" (TC e RM não medem fluxo); raiz e aorta ascendente de borda interna a borda interna, parede anormal (trombo, hematoma, espessamento) e aorta abdominal de borda externa a borda externa (ACC/AHA 2022; SVS 2018). Limiares por segmento, não "limite normal + 50%": ascendente dilatada de 4,0 a 4,4 cm e aneurismática a partir de 4,5 cm; descendente e toracoabdominal aneurismáticas a partir de 4,0 cm; infrarrenal a partir de 3,0 cm; arco e raiz sem limiar no texto. As máscaras normais de angio-TC (`angiotep`, `angioaortatorax`, `angioaortatotal`, `angiocranio`, `angioaortaabd`, `angiomembrosinf`, `angiomembrossup`, `angiopescoco`) ficam no topo da seção do seu segmento.

- **Densitometria óssea (`do.yml`)**: prefixo `do` (de densitometria óssea, nome do arquivo) + uma palavra do achado (`donl`, `dopenia`, `doporose`, `dofratura`, `doprotese`), então digitar `do` lista todos; sufixo `z` para a versão só com Z-score (`dolombarz`) e `c` para a conclusão de um par (`doaumentoc`). `do` sozinho nunca é trigger, por ser palavra do português.

- **Mnemônico memorável (opção alternativa)**: em vez de padronizar por código de órgão + número, priorizar o que for mais fácil de lembrar na hora de digitar — acrônimos, siglas, "resumo" informal do achado, mesmo sem número (ex.: uma frase descrevendo tendinopatia do ligamento patelar sugere `tendpat` — mas esse trigger específico já existe em `match/rm.yml` para o mesmo achado, exatamente o tipo de colisão a resolver pelo desempate abaixo). Havendo colisão entre mnemônicos parecidos, pode-se recorrer ao formato letras+número só para diferenciá-los (ex. `tendpat2`) — isso é desempate de nomenclatura, não uma regra de sempre criar uma entrada numerada por variante do achado.
  - Evite usar como trigger uma palavra que aparece corriqueiramente dentro do próprio texto de um laudo (ex. "deltoide", "capsulite", "artrodese": qualquer laudo que mencione a palavra dispara a expansão sem querer) — como todo trigger tem `word: true`, digitar a palavra no meio de uma frase dispara a expansão à toa. Prefira abreviar/contrair (sigla, clipping silábico) em vez de usar a palavra por extenso.
  - Se o mnemônico óbvio já estiver ocupado (ver grep de colisão abaixo), escolha um mnemônico alternativo livre; se necessário, desempate com sufixo numérico.
- Quando não for óbvio qual dos dois padrões acima (órgão+número vs. mnemônico memorável) usar numa entrada nova, pergunte ao usuário qual ele prefere para aquele caso, em vez de decidir sozinho.
- **Par achado + conclusão** (`trigger` / `triggerc`): use quando o achado tiver uma versão descritiva longa (para o corpo do laudo) E uma frase-conclusão curta útil separadamente (para a seção de conclusão). Se não houver essa separação natural, não force o par.
- **Conclusão em TC** (`tc.yml`, `tc_abd.yml`, desde 2026-12-27): a conclusão nunca tem mais certeza que a frase de análise. "Sugerindo X" continua "sugerindo X"; "pode ser considerada" ou "possibilidade de" vira "podendo corresponder a X"; sem diagnóstico que a análise não dá (fica descritiva). Nada de interrogação solta ("Lipoma?" vira "Provável lipoma…") nem dois-pontos antes dos diferenciais: texto corrido ("podendo corresponder a X, tendo como diferenciais Y"; "provavelmente relacionada a X, não se podendo excluir lesão de outra natureza"). Quando a conclusão sairia igual à análise (frase de uma linha, sem medida), não se cria par: a mesma frase serve nas duas seções. Frase já existente que serve de conclusão de outro achado não é duplicada: só o label ganha "(conclusão de x, y)". Aliases de texto idêntico compartilham uma conclusão, no nome do primeiro. Se `x` + `c` já for outro trigger (`hsd` → `hsdc`, hematoma subdural crônico), reaproveita-se uma conclusão existente.
- **Conclusão em US e angio-TC** (`us.yml`, `angio.yml`, desde 2026-12-29): vale a mesma regra, a conclusão nunca tem mais certeza que a frase de análise ("sugerindo X" não vira "X"). Em todos os métodos, a Análise descreve e a Conclusão interpreta; "Sinais de" sai quando não acrescenta nada ("Sinais de varicocele à _." vira "Varicocele à _."); outro achado depois de uma hipótese, na mesma linha, entra com conectivo ("bem como", "associado a"), nunca só com vírgula ("nódulo no segmento IVa, sugestivo de carcinoma hepatocelular, bem como massa no segmento I").
- **Sem prefixo de modalidade por padrão** (`rx`/`tc`/`us`). Prefixo só entra como válvula de escape para desambiguar uma colisão real entre modalidades — não é obrigatório em todo trigger novo.
- Antes de adicionar um trigger novo, sempre grep em todos os `match/*.yml` para evitar colisão silenciosa:
  ```
  grep -rn 'trigger: "seutrigger"' match/
  ```

## O que preservar ao editar

- Blocos literais (`|`, `|-`) para `replace` multilinha — preserva quebras de linha e linhas em branco do template do jeito que aparecem no arquivo.
- Uma linha em branco entre entradas.
- Triggers sempre entre aspas duplas.
