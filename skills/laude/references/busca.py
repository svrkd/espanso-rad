#!/usr/bin/env python3
"""
Consulta a base do /laude. Só stdlib.

Uso:
    python3 busca.py <trigger> [<trigger> ...]
        Texto (replace) de cada trigger, com o par de conclusão logo abaixo.

    python3 busca.py --rota <modalidade> <termo> [<termo> ...] [--rota ...]
                     [--abrir] [--templates] [--regras <arq> [...]] [--indice <nome> [...]]
                     [--sem-glossario]
        Abertura do laudo numa chamada só:
        1. padroes.tsv inteiro;
        2. as linhas de rotas.md da modalidade cuja região contém todos os termos (sem acento
           e sem caixa); sem nenhuma, as linhas cuja região + seção os contêm; uma --rota por
           segmento, em exame de mais de um segmento;
        3. com --abrir, o conteúdo dos índices dessas linhas (sem os de templates, salvo
           --templates); acima de LIMITE caracteres, só a lista, para abrir com --indice;
        4. os arquivos pedidos em --regras (nome sem .md), procurados em regras/ e depois em
           references/ (estadiamento-cabeca-pescoco, mascaras-proprias);
        5. os índices pedidos em --indice (nome base, sem __1/__2 e sem .tsv);
        6. glossario-voz.tsv (salvo --sem-glossario).

    python3 busca.py --rota <modalidade> <termo> [...] [--rota ...] --procura "<radicais>" ["<radicais>" ...]
                     [--textos <trigger> [...]] [--regras <arq> [...]] [--indice <nome> [...]]
        Modo rápido (preferido): abertura e textos numa chamada só. Além de padroes.tsv, das rotas,
        das regras e do glossário, imprime:
        a. TEMPLATES PADRÃO: o texto de cada template de padroes.tsv cujo exame casa com a --rota,
           com LEMBRETES de contradição embaixo de cada frase normal;
        b. TEXTOS: o texto (e o par de conclusão) de cada trigger de --textos;
        c. ACHADOS: para cada grupo de --procura (um por achado ditado), as entradas da modalidade
           cujo label ou texto contém todos os radicais (sem acento, sem caixa, por início de
           palavra, com as trocas do glossário de voz aplicadas), as dos índices da rota primeiro:
           as melhores com texto e par, depois as outras e as variantes do mesmo trigger (lado,
           grau) em lista; sem nenhuma com todos os radicais, as parciais em lista;
        d. COMPLETUDE: as frases "Demais…"/"Restante…" dos índices da rota.
        Índices não são impressos inteiros nesse modo (só com --abrir ou --indice).

Trigger inexistente, índice ou regra inexistente: erro em stderr e saída 1 (o resto é impresso).
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LIMITE = 40000
TETO_SAIDA = 27000  # abaixo do ponto em que o shell grava a saída em arquivo
MAX_TXT = None


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def carregar():
    textos = json.loads((AQUI / "textos.json").read_text(encoding="utf-8"))
    pares, tipos = {}, {}
    for tsv in sorted((AQUI / "indices").glob("*.tsv")):
        cab = None
        for linha in tsv.read_text(encoding="utf-8").splitlines():
            if not linha or linha.startswith("#"):
                continue
            campos = linha.split("\t")
            if cab is None:
                cab = campos
                continue
            reg = dict(zip(cab, campos))
            tipos[reg["trigger"]] = reg["tipo"]
            if reg["par"]:
                pares[reg["trigger"]] = reg["par"]
    return textos, pares, tipos


def triggers(lista):
    textos, pares, tipos = carregar()
    faltando = []
    for t in lista:
        if t not in textos:
            faltando.append(t)
            continue
        print(f"=== {t} ({tipos.get(t, '?')}) ===")
        print(textos[t].rstrip("\n"))
        par = pares.get(t)
        if par and tipos.get(t) != "conclusão":
            print(f"--- conclusão: {par} ---")
            print(textos[par].rstrip("\n"))
        print()
    for t in faltando:
        print(f"ERRO: trigger inexistente: {t}", file=sys.stderr)
    return not faltando


def linhas_rotas():
    out = []
    for linha in (AQUI / "rotas.md").read_text(encoding="utf-8").splitlines():
        if not linha.startswith("| ") or linha.startswith("| modalidade") or linha.startswith("|---"):
            continue
        c = [x.strip() for x in linha.strip("|").split("|")]
        if len(c) < 6:
            continue
        nomes = re.findall(r"`([^`]+)`", c[3])
        base = re.sub(r"__\d+$", "", nomes[0]) if nomes else ""
        out.append({"mod": c[0], "regiao": c[1], "secao": c[2], "indice": base, "linha": linha})
    return out


def casa_mod(mod_pedida, mod_linha):
    m = norm(mod_pedida)
    partes = [norm(p) for p in re.split(r"[/ ()]+", mod_linha) if p]
    return m in partes or m == norm(mod_linha)


def arquivos_indice(nome):
    p = AQUI / "indices" / f"{nome}.tsv"
    if p.exists():
        return [p]
    return sorted((AQUI / "indices").glob(f"{nome}__*.tsv"), key=lambda x: int(x.stem.rsplit("__", 1)[1]))


def imprimir_indice(nome, ok):
    arqs = arquivos_indice(nome)
    if not arqs:
        print(f"ERRO: índice inexistente: {nome}", file=sys.stderr)
        return False
    for a in arqs:
        print(f"##### ÍNDICE {a.stem}")
        print(a.read_text(encoding="utf-8").rstrip("\n"))
        print()
    return ok


STOP = {"de", "da", "do", "das", "dos", "e", "em", "no", "na", "nos", "nas", "com", "sem", "a", "o",
        "as", "os", "por", "para", "um", "uma", "ao", "à", "que"}


def palavras(s):
    return [w for w in re.findall(r"[a-z0-9]+", norm(s))]


def carregar_indices(nomes):
    """[(indice, reg)] na ordem dos nomes."""
    out = []
    for n in nomes:
        for a in arquivos_indice(n):
            cab = None
            for linha in a.read_text(encoding="utf-8").splitlines():
                if not linha or linha.startswith("#"):
                    continue
                c = linha.split("\t")
                if cab is None:
                    cab = c
                    continue
                out.append((n, dict(zip(cab, c))))
    return out


def glossario_trocas():
    trocas = []
    for linha in (AQUI / "glossario-voz.tsv").read_text(encoding="utf-8").splitlines():
        if not linha or linha.startswith("#") or linha.startswith("ditado\t"):
            continue
        c = linha.split("\t")
        if len(c) >= 2 and c[0].strip() and c[1].strip():
            trocas.append((norm(c[0].strip()), norm(c[1].strip())))
    return trocas


def radicais(grupo, trocas):
    g = " " + " ".join(palavras(grupo)) + " "
    for errado, certo in trocas:
        g = g.replace(" " + errado + " ", " " + certo + " ")
    rs = []
    for w in g.split():
        if w in STOP or (len(w) < 3 and not w.isdigit()):
            continue
        rs.append(w if (len(w) <= 4 or w.isdigit()) else w[:max(4, min(6, len(w) - 1))])
    return rs


def casa(rad, toks):
    return any(t.startswith(rad) for t in toks)


# Lembretes de contradição: frase normal do template -> achados que a derrubam.
# Somam à varredura frase a frase do SKILL.md, nunca a substituem.
LEMBRETES = [
    (r"sem (sinais de )?fraturas?|sem traços de fratura|íntegr", "fratura no campo: frase da fratura primeiro, esta volta abaixo como \"Demais …\" | prótese/artroplastia: a frase óssea sai inteira"),
    (r"alinhad|alinhamento", "listese, subluxação ou escoliose: sai ou vira \"Demais …\""),
    (r"homogêne", "lesão focal neste órgão: a frase fica e termina em \", exceto por formação nodular/cística assim descrita:\""),
    (r"^(Infundíbulos|Glândulas parótidas|Cócleas|Traqueia e brônquios|Tronco cerebral e cerebelo|Veias porta|Adrenais|Artérias carótidas|Articulações interfacetárias|Articulações sacroilíacas|Ligamentos cruzados|Tendões |Veias femoral|Veias safenas|Veias axilar|Veias cefálica|Mastoides|Caixas timpânicas|Rins |Ausência de dilatações dos sistemas|Não se observam linfonodomegalias)|ambos os|bilateralmente",
     "nomeia componentes/par bilateral: só se o achado contradiz o que a frase afirma ou nega de parte deles → abaixo do achado, listar os poupados pelo nome e lado, nunca \"Demais/Restante\" (achado que não contradiz: frase intacta)"),
    (r"^Epiglote", "lesão laríngea na TC/RM de pescoço: esta frase sai inteira, sem linha de completude"),
]


def lembretes_template(texto):
    """Lembretes só nas frases da Análise; somam à varredura do SKILL.md, não a substituem."""
    out, na_analise = [], False
    for frase in texto.splitlines():
        out.append(frase)
        f = frase.strip()
        if f.endswith(":"):
            cab = norm(f)
            if cab.startswith("analise"):
                na_analise = True
            elif re.match(r"(tecnica|conclusao|impressao|medidas|nota|observacao|opiniao|achados adicionais)", cab):
                na_analise = False
            continue
        if not na_analise or not f or "_" in f or f.startswith("- "):
            continue
        for rx, msg in LEMBRETES:
            if re.search(rx, f, re.I if not rx.startswith("^(") else 0):
                out.append(f"    ↳ lembrete: {msg}")
    return "\n".join(out)


def imprimir_texto(t, textos, pares, tipos, com_lembrete=False):
    tipo = tipos.get(t, "?")
    print(f"=== {t} ({tipo}) ===")
    txt = textos[t].rstrip("\n")
    print(lembretes_template(txt) if (com_lembrete and tipo == "template") else txt)
    par = pares.get(t)
    if par and tipo != "conclusão" and par in textos:
        print(f"--- conclusão: {par} ---")
        print(textos[par].rstrip("\n"))
    print()


def templates_padrao(rotas):
    linhas = []
    for linha in (AQUI / "padroes.tsv").read_text(encoding="utf-8").splitlines():
        if not linha or linha.startswith("#") or linha.startswith("exame\t"):
            continue
        c = linha.split("\t")
        if len(c) >= 3:
            linhas.append(c)
    achados = []
    for r in rotas:
        if not r:
            continue
        mod, termos = norm(r[0]), [norm(t) for t in r[1:]]
        for c in linhas:
            ex = palavras(c[0])
            if ex and ex[0] == mod and all(any(w.startswith(t[:5]) for w in ex) for t in termos):
                if c[2] not in achados:
                    achados.append(c[2])
    return achados


def curto(label, n=120):
    return label if len(label) <= n else label[:n - 1] + "…"


def templates_candidatos(rotas, textos, tipos, n=3):
    """Templates cujo label contém todos os termos da rota (normal primeiro), quando padroes.tsv não resolve."""
    out = []
    for r in rotas:
        if not r or len(r) < 2:
            continue
        mod, termos = norm(r[0]), [norm(t)[:5] for t in r[1:]]
        cand = []
        for a in sorted((AQUI / "indices").glob("*templates*.tsv")) + sorted((AQUI / "indices").glob("*.tsv")):
            for linha in a.read_text(encoding="utf-8").splitlines():
                c = linha.split("\t")
                if len(c) < 3 or linha.startswith("#") or c[2] != "template" or c[0] in out:
                    continue
                lab = palavras(c[1])
                if not (lab and (lab[0] == mod or mod in lab[:3] or a.name.startswith(mod.lower() + "_"))):
                    continue
                lab = lab + palavras(c[-1])
                acertos = sum(any(w.startswith(t) for w in lab) for t in termos)
                if acertos and c[0] in textos:
                    normal = 0 if re.search(r"normal|padr", norm(c[1])) else 1
                    cand.append((-acertos, normal, len(c[1]), c[0]))
        for *_, t in sorted(set(cand))[:n]:
            if t not in out:
                out.append(t)
    return out


def procurar(grupos, nomes_rota, nomes_mod, textos, pares, tipos):
    trocas = glossario_trocas()
    regs = carregar_indices(nomes_rota) + carregar_indices([n for n in nomes_mod if n not in nomes_rota])
    da_rota = set(nomes_rota)
    vistos, base = set(), []
    for n, reg in regs:
        if reg["trigger"] in vistos:
            continue
        vistos.add(reg["trigger"])
        lab = palavras(reg["label"])
        txt = palavras(textos.get(reg["trigger"], ""))
        base.append((n, reg, lab, txt))
    for g in grupos:
        rads = radicais(g, trocas)
        print(f"##### ACHADOS: \"{g}\" → radicais {' '.join(rads) or '(nenhum)'}")
        if not rads:
            print("(sem radical útil: refazer o grupo)\n")
            continue
        cand = []
        for n, reg, lab, txt in base:
            if reg["tipo"] == "conclusão":
                continue
            toks = lab + txt
            nok = sum(casa(r, toks) for r in rads)
            if not nok:
                continue
            nlab = sum(casa(r, lab) for r in rads)
            ntxt = sum(casa(r, txt) for r in rads)
            ulab = [w for w in lab if w not in STOP and len(w) > 2]
            cobre = sum(any(w.startswith(r) for r in rads) for w in ulab) / max(1, len(ulab))
            score = (nok == len(rads), n in da_rota, nlab, round(cobre, 2), ntxt, reg["tipo"] != "template", -len(textos.get(reg["trigger"], "")))
            cand.append((score, n, reg))
        cand.sort(key=lambda x: x[0], reverse=True)
        completos = [c for c in cand if c[0][0] and c[0][1]]
        fora = [c for c in cand if c[0][0] and not c[0][1]]
        if not completos and fora:
            print("(nada nos índices da rota; entradas de outros territórios da modalidade:)")
            completos, fora = fora, []
        if completos:
            mostrados = set()
            base_n = MAX_TXT if MAX_TXT is not None else (4 if len(grupos) <= 5 else (3 if len(grupos) <= 8 else 2))
            orc = 2200 if MAX_TXT is None else 300 * max(1, MAX_TXT)
            n_txt, gasto = 0, 0
            for _, _, reg in completos[:8]:
                tam = len(textos.get(reg["trigger"], "")) + len(textos.get(pares.get(reg["trigger"], ""), ""))
                if n_txt >= base_n and gasto + tam > orc:
                    break
                n_txt += 1
                gasto += tam
            for _, n, reg in completos[:n_txt]:
                t = reg["trigger"]
                print(f"[{n}]")
                imprimir_texto(t, textos, pares, tipos)
                mostrados.add(t)
            n_lista = 12 if (MAX_TXT is None or MAX_TXT >= 3) else (8 if MAX_TXT == 2 else 5)
            resto = completos[n_txt:n_txt + n_lista]
            if resto:
                print("outras (só label; texto pela chamada de triggers):")
                for _, n, reg in resto:
                    print(f"  {reg['trigger']}\t{curto(reg['label'])}\t{reg['tipo']}\t{n}")
                    mostrados.add(reg["trigger"])
            # variantes do mesmo trigger (lado, grau): mesmo radical sem dígitos finais
            raizes = {(c[1], re.sub(r"\d+[a-z]?$", "", c[2]["trigger"])) for c in completos[:n_txt]}
            var = [(n, reg) for n, reg, _, _ in base
                   if reg["trigger"] not in mostrados and reg["tipo"] != "conclusão"
                   and (n, re.sub(r"\d+[a-z]?$", "", reg["trigger"])) in raizes
                   and len(re.sub(r"\d+[a-z]?$", "", reg["trigger"])) >= 3]
            if var:
                print("variantes do mesmo trigger (lado, grau; só label):")
                for n, reg in var[:(8 if (MAX_TXT is None or MAX_TXT >= 2) else 4)]:
                    print(f"  {reg['trigger']}\t{curto(reg['label'])}\t{reg['tipo']}\t{n}")
        elif cand:
            print("(nenhuma entrada com todos os radicais; parciais, só label:)")
            for _, n, reg in cand[:12]:
                print(f"  {reg['trigger']}\t{curto(reg['label'])}\t{reg['tipo']}\t{n}")
        if fora and (MAX_TXT is None or MAX_TXT >= 2):
            print("também em outros territórios (só label):")
            for _, n, reg in fora[:5]:
                print(f"  {reg['trigger']}\t{curto(reg['label'])}\t{reg['tipo']}\t{n}")
        if not cand:
            print("SEM RESULTADO: refazer com outro radical ou abrir o índice da rota com --indice")
        print()


def completude(nomes_rota):
    regs = carregar_indices(nomes_rota)
    ls = [(n, r) for n, r in regs if re.match(r"(Demais|Restante|Restantes)\b", r["label"])]
    if ls:
        print("##### COMPLETUDE (frases \"Demais…\"/\"Restante…\" da base nos índices da rota)")
        for n, r in ls:
            print(f"  {r['trigger']}\t{r['label']}\t{r['tipo']}\t{n}")
        print()


def abertura(args):
    rotas, regras, indices, procura, pedidos, mascaras = [], [], [], [], [], []
    abrir = "--abrir" in args
    com_templates = "--templates" in args
    glossario = "--sem-glossario" not in args
    alvo = None
    for a in args:
        if a in ("--abrir", "--templates", "--sem-glossario"):
            continue
        if a == "--rota":
            rotas.append([]); alvo = rotas[-1]
        elif a == "--regras":
            alvo = regras
        elif a == "--indice":
            alvo = indices
        elif a == "--procura":
            alvo = procura
        elif a == "--textos":
            alvo = pedidos
        elif a == "--mascara":
            alvo = mascaras
        elif alvo is None:
            sys.exit("uso: python3 busca.py --rota <modalidade> <termo> [...] (ver o topo do arquivo)")
        else:
            alvo.append(a)
    ok = True

    print("##### PADRÕES (padroes.tsv)")
    print((AQUI / "padroes.tsv").read_text(encoding="utf-8").rstrip("\n"))
    print()

    todas = linhas_rotas()
    abertos = set(indices)
    grupos = []
    for r in rotas:
        if not r:
            continue
        mod, termos = r[0], [norm(t) for t in r[1:]]
        da_mod = [l for l in todas if casa_mod(mod, l["mod"])]
        achadas = [l for l in da_mod if all(t in norm(l["regiao"]) for t in termos)]
        if not achadas:
            achadas = [l for l in da_mod if all(t in norm(l["regiao"] + " " + l["secao"]) for t in termos)]
        print(f"##### ROTAS: {' '.join(r)}")
        if not achadas:
            print("(nenhuma linha com esses termos; regiões e seções da modalidade, para refazer a --rota ou abrir com --indice:)")
            for l in da_mod:
                print(f"  {l['regiao']} | {l['secao']} | {l['indice']}")
            ok = False
        grupo = []
        for l in achadas:
            print(l["linha"])
            eh_tpl = "templates" in l["indice"]
            if l["indice"] and l["indice"] not in grupo and l["indice"] not in abertos and (com_templates or not eh_tpl):
                grupo.append(l["indice"])
        print()
        grupos.append((" ".join(r), grupo))

    if mascaras:
        txt = (AQUI / "mascaras-proprias.md").read_text(encoding="utf-8")
        partes = re.split(r"(?m)^(?=## \d+\. \[)", txt)
        cab = partes[0].split("## Índice")[0].rstrip()
        sel = [p for p in partes[1:] if any(norm(m).upper() in norm(re.search(r"\[([^\]]+)\]", p).group(1)).upper() for m in mascaras)]
        print(f"##### MÁSCARAS PRÓPRIAS ({' '.join(mascaras)}; trecho de mascaras-proprias.md)")
        print(cab)
        print()
        if not sel:
            print(f"ERRO: nenhuma máscara com código contendo: {' '.join(mascaras)}", file=sys.stderr)
            ok = False
        for p in sel:
            print(p.rstrip())
            print()
    rapido = bool(procura or pedidos)
    if rapido:
        textos, pares, tipos = carregar()
        tpls = templates_padrao(rotas)
        if not tpls and not mascaras:
            tpls = templates_candidatos(rotas, textos, tipos)
            if tpls:
                print("##### (sem padrão em padroes.tsv para esta rota: templates candidatos pelo label; escolher pela seção TEMPLATE PADRÃO)")
        if tpls:
            print("##### TEMPLATES PADRÃO da rota (padroes.tsv; escolher pela condição; lembretes somam à varredura, não a substituem)")
            for t in tpls:
                if t in textos:
                    imprimir_texto(t, textos, pares, tipos, com_lembrete=True)
        if pedidos:
            print("##### TEXTOS (--textos)")
            for t in pedidos:
                if t not in textos:
                    print(f"ERRO: trigger inexistente: {t}", file=sys.stderr)
                    ok = False
                    continue
                imprimir_texto(t, textos, pares, tipos, com_lembrete=True)
        nomes_rota = []
        for _, grupo in grupos:
            for n in grupo:
                if n not in nomes_rota:
                    nomes_rota.append(n)
        nomes_mod = []
        for r in rotas:
            if r:
                for l in todas:
                    if casa_mod(r[0], l["mod"]) and l["indice"] and l["indice"] not in nomes_mod:
                        nomes_mod.append(l["indice"])
        for extra in ("geral__sem-secao",):
            if extra not in nomes_mod:
                nomes_mod.append(extra)
        if procura:
            procurar(procura, nomes_rota, nomes_mod, textos, pares, tipos)
        completude(nomes_rota)

    if abrir:
        for nome_rota, grupo in grupos:
            if not grupo:
                continue
            total = sum(f.stat().st_size for n in grupo for f in arquivos_indice(n))
            if total > LIMITE:
                print(f"##### ÍNDICES NÃO ABERTOS de '{nome_rota}' ({total} caracteres, acima de {LIMITE}): escolher e abrir com --indice")
                print("\n".join(grupo))
                print()
                continue
            for n in grupo:
                if n not in abertos:
                    abertos.add(n)
                    ok = imprimir_indice(n, ok)

    for n in indices:
        ok = imprimir_indice(n, ok)

    for n in regras:
        nome = n.removesuffix(".md")
        p = AQUI / "regras" / f"{nome}.md"
        if not p.exists():
            p = AQUI / f"{nome}.md"
        if not p.exists():
            print(f"ERRO: regra inexistente: {n}", file=sys.stderr)
            ok = False
            continue
        print(f"##### REGRAS {p.stem}")
        print(p.read_text(encoding="utf-8").rstrip("\n"))
        print()

    if glossario:
        print("##### GLOSSÁRIO DE VOZ (glossario-voz.tsv)")
        print((AQUI / "glossario-voz.tsv").read_text(encoding="utf-8").rstrip("\n"))
    return ok


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit("uso: python3 busca.py <trigger> [...]  |  python3 busca.py --rota <modalidade> <termo> [...]")
    if any(a in ("--rota", "--regras", "--indice", "--procura", "--textos", "--mascara") for a in args):
        global MAX_TXT
        import io
        for nivel in (None, 3, 2, 1, 0):
            MAX_TXT = nivel
            buf, real = io.StringIO(), sys.stdout
            sys.stdout = buf
            try:
                ok = abertura(args)
            finally:
                sys.stdout = real
            saida = buf.getvalue()
            if len(saida) <= TETO_SAIDA or "--procura" not in args:
                break
        print(saida, end="")
        if len(saida) > TETO_SAIDA:
            print(f"\nAVISO: saída com {len(saida)} caracteres; dividir os grupos em duas chamadas se a leitura vier cortada", file=sys.stderr)
    else:
        ok = triggers(args)
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
