---
name: add-espanso
description: Adiciona um novo trigger/match ao repositório de configuração do Espanso (match/*.yml) a partir de um texto de "replace" fornecido pelo usuário. Use sempre que o usuário invocar `/add-espanso`, pedir para "adicionar um trigger novo", "criar um match", "adicionar esse texto ao espanso", "criar um snippet/atalho de laudo" ou colar um trecho de laudo (radiografia, tomografia, angiotomografia, ressonância magnética, ultrassom, mamografia) pedindo para transformá-lo em atalho de texto. Também use quando o usuário mencionar `tc.yml`, `tc_abd.yml`, `angio.yml`, `us.yml`, `rx.yml`, `rm.yml`, `mmg.yml` ou `geral.yml` no contexto de adicionar uma entrada nova.
---

# Adicionar match ao Espanso (`/add-espanso`)

Esta skill adiciona uma entrada `trigger`/`label`/`replace`/`word` a um dos arquivos em `match/*.yml` deste repositório, seguindo `CONVENTIONS.md` (leia esse arquivo agora: ele muda com frequência e prevalece sobre o resumo abaixo quando os dois divergirem).

As duas decisões que só o usuário pode tomar (qual mnemônico usar e em qual arquivo a entrada vive) são perguntadas a ele, salvo quando ele já respondeu no próprio prompt. Pergunte por pop-up (`AskUserQuestion`) quando a ferramenta existir; sem ela, numa pergunta direta e curta.

## 1. Interpretar o prompt

Tudo que vier depois de `/add-espanso` é, por padrão, o texto candidato ao `replace`. Antes, procure indicações explícitas de:

- **trigger**: "trigger: vb3", "trigger vb3", "atalho vb3";
- **arquivo/modalidade**: "arquivo: tc.yml", "vai pro us.yml", "é de tomografia", "coloca no rx".

O que o usuário já informou não é perguntado de novo. O que sobra do prompt é o `replace`.

## 2. Revisar o texto do `replace`

O texto entra como o usuário mandou, com correção só de português objetivo (concordância, regência, acentuação, crase, grafia). Antes de inserir, confira e aponte ao usuário (sem mudar por conta própria) o que fere as regras do repositório:

- **Template completo**: título em CAIXA ALTA sem `:`, linha em branco, e os cabeçalhos `Técnica:` → `Análise:` → `Conclusão:`, cada um com exatamente uma linha em branco antes e nenhuma depois. Nunca `Descrição:`, `Relatório:`, `Achados:`, `Opinião:`, `Impressão:` nem CAIXA ALTA.
- **Template de TC** (inclusive angiotomografia): o primeiro parágrafo da `Técnica:` é exatamente o texto do match `sc` (sem contraste) ou `cc` (antes e após o contraste) do `tc.yml`; sem MPR/3D, detectores, extensão ou espessura de corte. Protocolo (flexão do joelho, boca aberta, baixa dose, artefato, contexto clínico) vai em frase própria depois. O sufixo S/C ou C/C do título acompanha essa frase.
- **Template de US**: `Técnica:` sempre, antes de `Análise:`, no formato "Exame realizado com transdutor [linear/convexo/endocavitário] multifrequencial[, por via ...][, com estudo Doppler ...]." ("transdutores ... multifrequenciais" para dois). Sem MHz, "sonda", "equipamento" ou "que evidenciou:". Subtítulos anatômicos (`Rim direito:`) ficam dentro de `Análise:`.
- **Match de achado** contém só o achado que nomeia, nunca um laudo inteiro.
- **Conclusão nunca traz medida**, em nenhum arquivo ou método.
- **Lacuna `_`**: deixa óbvio o que vai nela (`_ cm`, `_ (lado)`); nunca abre frase; escolha não óbvia vira opções entre parênteses ou matches separados. Limiar diz o que mede ("redução luminal ≥ 50%", não "≥ 50%").
- **Sem** dica de instrução no texto ("(citar seios e lado)"), sem "(sinal do …)" na frase de achado (o nome do sinal vai só na conclusão que o nomeia), sem aparte explicativo longo, sem "Observação" como calco do ACR (use Nódulo/Imagem), sem "lesão obstrutiva" quando não há massa.
- **Inferência**: "podendo corresponder a" ou "sugerindo" quando não é inequívoca; "compatível com" só quando é.
- **Descrição concisa**: a apresentação mais comum, não a lista defensiva de todas as formas possíveis.
- **Conclusão enxuta**: sugere o diagnóstico e nomeia os diferenciais, sem "Correlacionar com …" de contexto clínico.
- **Critério nomeado**: quando a frase aplica um critério ou classificação diretamente (Lung-RADS, O-RADS, NASCET, Bosniak), o nome aparece no texto. Tabela de referência em nota de rodapé fica dentro do texto, nunca no `label`.
- **Grafia**: quando o termo tem duas grafias aceitas, use a que predomina no repositório (abdome, ureteropiélica, hidroureteronefrose, calicinal), salvo erro.
- **Número, limiar ou critério clínico** novo no texto: confira contra a evidência atual (diretriz, consenso, livro-texto consolidado) por busca, nunca de memória, e informe a fonte e o nível de confiança ao usuário.

## 3. Trigger

Se o trigger não foi informado, pergunte. Não decida sozinho: é o usuário quem vai memorizar e digitar o mnemônico.

Ao sugerir 1-2 candidatos (sempre com opção livre):

- Charset `[a-z0-9]` apenas.
- Fácil de falar e de escrever de ouvido, didático. Nunca uma palavra que se digita dentro de laudo (`word: true` dispararia no meio da frase): prefira junção de duas palavras, forma sem acento de palavra que no laudo leva acento, clipping silábico ou sigla.
- Padrão do arquivo de destino (detalhes em `CONVENTIONS.md`):
  - `us.yml`, `rx.yml`, `tc.yml`, `rm.yml`: código de órgão + número (`vb3`, `rv14`) ou mnemônico memorável; quando não for óbvio qual dos dois, pergunte.
  - `tc_abd.yml`: nome falado do achado, sem prefixo (`esteatosedifusa`, `calculovesicula`, `pielonefrite1`); só o LI-RADS de TC leva `tc` (`tclirads1`).
  - `angio.yml`: palavra curta falável, sem prefixo (`tepsela`, `flapb`, `arcoespelho`), com as famílias por prefixo (`tep*`, `aneu*`, `oclusao*`, `flap*`, `evar*`, `ponte*`, `stent*`, `trauma*`, `dialise*`, `nascet*`, `biffl*`).
- Sem prefixo de modalidade (`tc`/`us`/`rx`) por padrão; só para desfazer colisão real.
- **Par achado/conclusão** (`x`/`xc`): só quando há uma versão descritiva longa e uma conclusão curta útil em separado. Em TC (`tc.yml`, `tc_abd.yml`) frase nova é um match só, sem par `c`: o usuário escreve tudo num parágrafo. `us.yml` e `angio.yml` usam o par onde for útil.

Checagem de colisão, em todo `match/` (os arquivos não têm namespace: o Espanso carrega todos num conjunto global):

```
grep -rn 'trigger: "SEUTRIGGER"' match/
```

Colisão: avise onde já existe e peça outro trigger. Nunca sobrescreva.

## 4. Arquivo de destino

Mesmo quando o texto deixa a modalidade óbvia, **confirme o arquivo com o usuário**, salvo se ele já indicou. Mais provável primeiro, por palavras-chave do `replace`:

- `tc.yml`: tomografia computadorizada (exceto abdome em revisão e angiotomografia)
- `tc_abd.yml`: achado de TC de abdome (lote em revisão antes de ir para o `tc.yml`)
- `angio.yml`: angiotomografia (tórax, encéfalo, cervical, abdome, membros); sem coronárias
- `us.yml`: ultrassonografia e Doppler
- `rx.yml`: radiografia
- `rm.yml`: ressonância magnética ("RM", sinal em T1/T2, difusão)
- `mmg.yml`: mamografia
- `geral.yml`: não específico de modalidade (siglas, conectores, correlação clínica, atalhos de busca)

**Nunca ofereça** `legado.yml` (só recebe grafia antiga de trigger renomeado por charset) nem `malu.yml` (gerado por `scripts/build_malu.py`; não se edita à mão).

## 5. Label

Decida sozinho, pela "regra de ouro" de `CONVENTIONS.md` (menos é mais):

- Fragmento curto sem conteúdo clínico → o próprio texto ou 2-4 palavras.
- Achado → a patologia/achado central em 3-8 palavras.
- Template completo → nome do exame, com qualificador curto se fizer sentido ("Radiografia de tórax — normal").
- Nunca repita o trigger, salvo se ele já for palavra legível.
- **Único no repositório** (fora de `legado.yml`): se já existir, acrescente o qualificador que diz a diferença real, depois de ` — ` (ou `, ` se já houver ` — `). Conclusão de par recebe ` (conclusão)`. Mesmo achado em outro método: qualificador do método (`— TC`, `— RM`, `— angio-TC`). Confira com `grep -rn 'label: "SEULABEL"' match/`.

## 6. Inserir a entrada

Edite o arquivo como texto (ferramenta de edição), **nunca** com `yaml.dump`, que colapsa blocos multilinha em `"...\n..."`.

- Ordem: `trigger` → `label` → `replace` → `word: true`.
- `trigger` entre aspas duplas.
- `replace` multilinha em bloco literal (`|` ou `|-`), nunca `\n` escapado.
- Uma linha em branco entre entradas.

Onde inserir, no fim do bloco do banner `# === SEÇÃO ===` correspondente:

- `rx.yml`, `tc.yml`, `rm.yml`: taxonomia de 10 seções de `CONVENTIONS.md`. No `tc.yml`, também `TÉCNICA` (frases de técnica e condição do exame) e `MUSCULOESQUELÉTICO (GERAL)` (achado que vale para qualquer osso/articulação/músculo); pelve óssea em `MEMBROS INFERIORES`; `GERAIS / DIVERSOS` só para o que não tem região.
- `us.yml`: banner do órgão/região (o MSK é dividido por segmento; bolsa escrotal tem banner próprio).
- `tc_abd.yml`: banner do órgão.
- `angio.yml`: banner do segmento corporal; achado de planejamento de procedimento vai no segmento a que pertence, nunca numa seção de planejamento. TAVI e DIEP em mm; resto do arquivo em cm.
- `mmg.yml`: banner temático (massas, calcificações, assimetrias...).
- `geral.yml`: sem banners, no fim do arquivo.

## 7. Validar e regenerar

```
python3 -c "import yaml; yaml.safe_load(open('match/<arquivo>.yml'))"
python3 scripts/check_matches.py
python3 scripts/gen_laude_index.py
```

- `check_matches.py` hoje retorna `OK` sem nenhum problema: qualquer erro ou aviso novo é seu e precisa ser resolvido (o release aborta se ele falhar).
- `gen_laude_index.py` regenera `skills/laude/references/`; sem isso, `--check` falha no release.
- Entrada em `us.yml`: rode também `python3 scripts/check_poster_coverage.py`. Trigger novo que não está no pôster nem casa uma regra de `EXCLUSOES` de `docs/poster/poster_data.py` faz o release falhar. Incluir no pôster é decisão editorial: pergunte ao usuário se entra no pôster ou se ganha exclusão (com o motivo). Depois, `python3 scripts/gen_cheatsheet.py`.
- Opcional: `python3 scripts/espanso_to_beeftext.py`. O release regenera esse arquivo e as contagens do `CLAUDE.md` sozinho; nunca escreva contagem de entradas à mão.

## 8. Resumir

Em poucas linhas: trigger, label, arquivo e seção, o `replace` usado e o que foi apontado no passo 2, para o usuário conferir antes de usar.
