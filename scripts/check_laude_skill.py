#!/usr/bin/env python3
"""
Confere o texto que a skill /laude guarda copiado de match/*.yml. Não corrige nada.

A via rápida do SKILL.md (EXAMES FREQUENTES) traz frases e máscaras copiadas da base, para a
skill laudar sem chamar o busca.py. Se um match muda, a cópia fica velha sem ninguém ver.
Este lint compara, por igualdade:

  1. cada frase `trigger` da via rápida, e a conclusão `C:`, com o replace do trigger e do par `Xc`;
  2. cada máscara com o template (título, Técnica, Análise e Conclusão);
  3. os triggers citados em references/frequentes/ (têm de existir na base);
  4. o GLOSSÁRIO DE VOZ do SKILL.md com references/glossario-voz.tsv.

O que a via rápida adapta de propósito está em ADAPTADOS, com o texto da base na data em que a
adaptação foi conferida: mudou a base, o lint pede para rever a adaptação.
Linha terminada em `°` é frase do usuário que não está na base: não é comparada.

Uso: python3 scripts/check_laude_skill.py
Também roda dentro de gen_laude_index.py --check (CI de PR e build_release.sh).
"""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "laude"
INICIO = "EXAMES FREQUENTES: VIA RÁPIDA"
FIM = "\nOUTROS EXAMES:"

# trigger -> texto da base quando a adaptação foi conferida.
ADAPTADOS = {
    "lalc": "Lesão de aspecto lacunar crônico",
    "lalcs": "Lesões de aspecto lacunar crônico",
    "dsn": "Desvio de septo ósseo nasal para a",
    "dsnce": "Desvio de septo com esporão ósseo nasal para a",
    "opanod": "Opacidade consolidativa, de configuração nodular, medindo _ cm, localizada",
    "padraoinfund": "Material com atenuação de partes moles no seio maxilar _ (direito; ou esquerdo), com "
                    "obliteração do infundíbulo etmoidal ipsilateral (padrão obstrutivo infundibular).",
    "padraoinfundc": "Sinusopatia maxilar _ (direita; ou esquerda), com padrão obstrutivo infundibular.",
    "aneuascendente": "Dilatação aneurismática fusiforme da aorta ascendente, com diâmetro máximo de _ cm (≥ 4,5 cm, "
                      "medido perpendicularmente ao eixo longo da aorta, de borda interna a borda interna), "
                      "estendendo-se por cerca de _ cm, sem comprometimento da raiz aórtica.",
    "esteat": "Fígado com forma, contornos e volume usuais apresentando redução difusa do coeficiente de atenuação "
              "de seu parênquima, representando esteatose.",
    "esteat1c": "Esteatose hepática leve.",
    # A via rápida acrescenta trechos que a base não tem (atelectasia, desvio mediastinal), entre
    # colchetes: entram só se ditados (decisão do usuário, 2026-12-27).
    "tcptx": "Pneumotórax à _ (direita; ou esquerda).",
    # A conclusão repete o achado; CDD só se ditada (decisão do usuário, 2026-12-28).
    "diverc": "Divertículos cólicos, sem sinais de complicação aguda (CDD tipo 0).",
    # Variantes do `subgalo`, descritas pelo sufixo numa linha só.
    "subgalof": "Aumento de partes moles extracranianas na região frontal direita, sugerindo hematoma.",
    "subgalofd": "Aumento de partes moles extracranianas na região frontal direita, sugerindo hematoma.",
    "subgalofe": "Aumento de partes moles extracranianas na região frontal esquerda, sugerindo hematoma.",
    "subgalofb": "Aumento de partes moles extracranianas na região frontal bilateralmente, sugerindo hematoma.",
    "subgalopd": "Aumento de partes moles extracranianas na região parietal direita, sugerindo hematoma subgaleal.",
    "subgalope": "Aumento de partes moles extracranianas na região parietal esquerda, sugerindo hematoma subgaleal.",
    "subgalopb": "Aumento de partes moles extracranianas na região parietal bilateralmente, sugerindo hematoma subgaleal.",
    "subgalood": "Aumento de partes moles extracranianas na região occipital direita, sugerindo hematoma subgaleal.",
    "subgalooe": "Aumento de partes moles extracranianas na região occipital esquerda, sugerindo hematoma subgaleal.",
    "subgalopo": "Aumento de partes moles extracranianas na região parieto-occipital direita, compatível com hematoma subgaleal.",
    "subgalocu": "Aumento de partes moles extracranianas na região frontal direita, sugerindo hematoma. Associa-se enfisema subcutâneo.",
    "subgalocu1": "Aumento de partes moles extracranianas na região parieto-occipital direita, sugerindo hematoma "
                  "subgaleal. Associa-se enfisema subcutâneo.",
}

BILIAR = "Ausência de dilatação das vias biliares."
# Só entra se ditada, mesmo com contraste (decisão do usuário, 2026-12-28): fora da máscara `tcabdcc`.
PORTA = "Veias porta e hepáticas pérvias."
T_SC, T_CC = "sc", "cc"


def limpo(s):
    return re.sub(r"\s+", " ", s).strip()


def partes_template(texto):
    """título, técnica, linhas da Análise, linhas da Conclusão."""
    m = re.match(r"(?s)(.+?)\n+Técnica:\n(.+?)\n+Análise:\n(.+?)\n+Conclusão:\n(.+)", texto.strip())
    if not m:
        return None
    lin = lambda x: [limpo(y) for y in x.splitlines() if y.strip()]
    return limpo(m[1]), limpo(m[2]), lin(m[3]), lin(m[4])


def itens(linha):
    """(triggers, texto, conclusão) de cada item da linha; uma linha pode ter vários."""
    ini = [m for m in re.finditer(r"(?:^|(?<=[.)°:] ))`([a-z0-9|]+)` (?!e `)(?=[^\W\d_]|\{)", linha)
           if m.start() == 0 or linha[m.end()].isupper()]
    for i, m in enumerate(ini):
        txt = linha[m.end(): ini[i + 1].start() if i + 1 < len(ini) else len(linha)].strip()
        txt = re.sub(r"(?<=[.]) (?:[^.°]+\.° ?)+$", "", txt)  # frases `°` do usuário na mesma linha
        achado, _, concl = txt.partition(" C: ")
        yield m[1].split("|"), achado.strip(), concl.strip()


def escolher(txt, i, n):
    """`{a|b}` na posição do trigger, quando há tantas opções quantos triggers."""
    def troca(m):
        op = m[1].split("|")
        return op[i] if len(op) == n and n > 1 else m[0]
    return re.sub(r"\{([^{}]*\|[^{}]*)\}", troca, txt)


def sem_fase(titulo):
    """Título sem " S/C" ou " C/C": a skill tira a fase do título na saída (seção SAÍDA do SKILL.md)."""
    return re.sub(r"\s+[SC]/C$", "", titulo)


def opcoes_base(base):
    """`_ (a; b; ou c)` da base escrito como `{a|b|c}`, a notação da via rápida."""
    def troca(m):
        op = [re.sub(r"^ou ", "", x.strip()) for x in m[1].split(";")]
        return "{" + "|".join(op) + "}"
    return re.sub(r"_ \(([^()]*?; ou [^()]*?)\)", troca, base)


def candidatos(txt):
    """O texto com cada `{a|b}` que sobrou trocado por uma das opções (lado fixo na base troca pelo dito)."""
    m = re.search(r"\{([^{}]*\|[^{}]*)\}", txt)
    if not m:
        return [txt]
    return [c for op in m[1].split("|") for c in candidatos(txt[:m.start()] + op + txt[m.end():])]


def igual(txt, base):
    """Igual à base, com ou sem a instrução entre parênteses no fim da linha.

    `[…]` marca trecho que só entra se ditado (regra SÓ O QUE FOI DITADO): os colchetes saem e o
    texto dentro deles tem de estar na base."""
    txt, base = limpo(txt.replace("[", "").replace("]", "")), limpo(base)
    if base[-1:].isalnum():  # fragmento sem ponto na base (`traqueo`)
        base += "."
    for b in dict.fromkeys((base, opcoes_base(base))):
        for t in [txt] + candidatos(txt):
            if t == b or (t.startswith(b + " (") and t.endswith(")")):
                return True
    return False


def conferir_frases(secao, textos, erros):
    vistos, pulados = set(), set()
    for linha in secao.splitlines():
        for t, txt in re.findall(r'`([a-z0-9]+)`(?: \([^()]*\))? = "([^"]+)"', linha):
            if t in textos and not igual(txt, textos[t]):
                erros.append(f"via rápida: `{t}` difere da base\n    SKILL.md: {txt}\n    base:     {limpo(textos[t])}")
            vistos.add(t)
        for ts, achado, concl in itens(linha):
            for i, t in enumerate(ts):
                if t not in textos:
                    erros.append(f"via rápida: trigger inexistente na base: {t}")
                    continue
                pares = [(t, achado)] + ([(t + "c", concl)] if concl and "°" not in achado else [])
                for alvo, txt in pares:
                    if alvo in ADAPTADOS or txt.endswith("°") or "° (" in txt:
                        pulados.add(alvo)
                    elif alvo not in textos:
                        # conclusão da via rápida sem par na base: texto do usuário
                        pulados.add(alvo)
                    elif igual(escolher(txt, i, len(ts)), textos[alvo]):
                        vistos.add(alvo)
                    else:
                        erros.append(f"via rápida: `{alvo}` difere da base\n    SKILL.md: {limpo(escolher(txt, i, len(ts)))}"
                                     f"\n    base:     {limpo(textos[alvo])}")
    return vistos, pulados - vistos


# Linhas de máscara que a via rápida reescreve de propósito: base (na data da conferência) -> SKILL.md.
# Ovário: regra de volume da conta (2026-12-23), "com volume de _ cm³" em vez de "(volume: _ cm³)".
LINHAS_ADAPTADAS = {
    "Medidas do ovário direito: _ cm (volume: _ cm³).": "Medidas do ovário direito: _ cm, com volume de _ cm³.",
    "Medidas do ovário esquerdo: _ cm (volume: _ cm³).": "Medidas do ovário esquerdo: _ cm, com volume de _ cm³.",
}

# Idem na Conclusão. `tccrid`: a Análise perde "provavelmente relacionada", e a certeza passa para cá
# (decisão do usuário, 2026-12-28).
CONCLUSOES_ADAPTADAS = {"Microangiopatia/gliose.": "Provável microangiopatia/gliose."}


def bloco_mascara(secao, trigger):
    """(cabeçalho, linhas da Análise, conclusão) da máscara escrita por extenso."""
    m = re.search(rf"(?m)^Máscara `{trigger}`.*:\n((?:.+\n)+?)C: (.+)$", secao)
    if not m:
        return None
    linhas = [limpo(x) for x in m[1].splitlines()]
    cab = linhas.pop(0) if " | " in linhas[0] else None
    return cab, linhas, limpo(m[2])


def conferir_mascaras(secao, textos, erros):
    def erro(t, parte, skill, base):
        erros.append(f"via rápida: máscara `{t}`, {parte} difere da base\n    SKILL.md: {skill}\n    base:     {base}")

    base = {}
    nomes = list(dict.fromkeys(re.findall(r"(?m)^Máscara `(\w+)`|^Abdome superior S/C \(`(\w+)`\)", secao)))
    for t in [a or b for a, b in nomes]:
        base[t] = partes_template(textos.get(t, ""))
        if not base[t]:
            erros.append(f"via rápida: máscara `{t}` não existe na base ou perdeu os cabeçalhos")
    tecnica = {"T-SC": limpo(textos[T_SC]), "T-CC": limpo(textos[T_CC])}
    for sigla, txt in tecnica.items():
        if f'{sigla} = "{txt}"' not in secao and f'{sigla} (`cc`) = "{txt}"' not in secao:
            erros.append(f"via rápida: {sigla} difere de `{sigla[2:].lower()}` da base: {txt}")

    for t, b in base.items():
        if not b or t in ("tcabdsup", "tctora", "tccrad"):
            continue
        achada = bloco_mascara(secao, t)
        if not achada:
            erros.append(f"via rápida: máscara `{t}` sem bloco reconhecível no SKILL.md")
            continue
        cab, linhas, concl = achada
        titulo, tec, analise, conclusao = b
        if cab:
            tit, _, tc = cab.partition(" | ")
            tc = tecnica.get(tc, tc.removeprefix("Técnica: "))
            if tit != sem_fase(titulo):
                erro(t, "título", tit, titulo)
            if tc != tec:
                erro(t, "Técnica", tc, tec)
        if t == "tcabd":  # "já sem as vias biliares": sem contraste a linha nunca entra
            analise = [x for x in analise if x != BILIAR]
        if t == "tcabdcc":
            analise = [x for x in analise if x != PORTA]
        analise = [LINHAS_ADAPTADAS.get(x, x) for x in analise]
        if linhas != analise:
            for s, x in [(s, x) for s, x in zip(linhas + ["(falta)"] * len(analise), analise + ["(falta)"] * len(linhas))
                         if s != x][:1]:
                erro(t, "Análise", s, x)
        if t == "tccrid":
            conclusao = [CONCLUSOES_ADAPTADAS.get(x, x) for x in conclusao]
        if [x for x in concl.split(" / ") if not x.startswith("<")] != conclusao:
            erro(t, "Conclusão", concl, " / ".join(conclusao))

    # Máscaras descritas a partir de outra.
    if base.get("tccrad") and base.get("tccr"):
        m = re.search(r"Máscara `tccrad`.*três:\n(.+)\n(.+)\n(.+)\nC: (.+)", secao)
        novas, concl = ([m[1], m[2], m[3]], m[4]) if m else ([], "")
        if novas + base["tccr"][2][1:] != base["tccrad"][2] or base["tccr"][:2] != base["tccrad"][:2]:
            erro("tccrad", "Análise", novas, base["tccrad"][2])
        if not concl.startswith(" / ".join(base["tccrad"][3])):
            erro("tccrad", "Conclusão", concl, " / ".join(base["tccrad"][3]))
    if base.get("tctora") and base.get("tclom"):
        esperado = [x.replace("protrusões significativas", "protrusões discais significativas") for x in base["tclom"][2]]
        if (esperado, base["tclom"][1], base["tclom"][3]) != (base["tctora"][2], base["tctora"][1], base["tctora"][3]) \
                or f"(torácica): {sem_fase(base['tctora'][0])}," not in secao:
            erros.append("via rápida: `tctora` deixou de ser a `tclom` com \"protrusões discais significativas\"")
    if base.get("tcabdsup") and base.get("tcabd"):
        ate = next((i for i, x in enumerate(base["tcabd"][2]) if x.startswith("Aorta abdominal")), -1)
        m = re.search(r'\(`tcabdsup`\): (.+?), mesmas linhas até "Aorta abdominal…", depois "(.+?)"', secao)
        if not m or m[1] != sem_fase(base["tcabdsup"][0]) or base["tcabd"][2][:ate + 1] + [m[2]] != base["tcabdsup"][2]:
            erros.append("via rápida: `tcabdsup` deixou de ser a `tcabd` até a aorta mais a linha descrita no SKILL.md")
    return [t for t, b in base.items() if b]


def conferir_adaptados(textos, erros):
    for t, antes in ADAPTADOS.items():
        agora = limpo(textos.get(t, "(não existe mais)"))
        if agora != limpo(antes):
            erros.append(f"via rápida: a base de `{t}` mudou; rever a adaptação no SKILL.md e atualizar ADAPTADOS"
                         f"\n    antes: {antes}\n    agora: {agora}")


def conferir_frequentes(textos, erros):
    n = 0
    for p in sorted((SKILL / "references" / "frequentes").iterdir()):
        for linha in p.read_text(encoding="utf-8").splitlines():
            if linha.startswith(("@ ", "@M ")):
                for t in linha.split()[1:]:
                    n += 1
                    if t not in textos:
                        erros.append(f"frequentes/{p.name}: trigger inexistente na base: {t}")
    return n


def conferir_glossario(skill, erros):
    m = re.search(r"(?m)^GLOSSÁRIO DE VOZ \(.*\n(.+)$", skill)
    if not m:
        erros.append("glossário: seção GLOSSÁRIO DE VOZ não encontrada no SKILL.md")
        return 0
    inline = {limpo(x) for x in m[1].rstrip(". ").split("; ")}
    linhas = [x.split("\t") for x in (SKILL / "references" / "glossario-voz.tsv").read_text(encoding="utf-8").splitlines()
              if x.strip() and not x.startswith("#")][1:]
    tsv = {limpo(f"{x[0]} → {x[1]}") for x in linhas}
    erros += [f"glossário: só no SKILL.md: {x}" for x in sorted(inline - tsv)]
    erros += [f"glossário: só no glossario-voz.tsv: {x}" for x in sorted(tsv - inline)]
    return len(tsv)


def conferir(textos):
    """Lista de problemas e resumo do que foi comparado."""
    erros = []
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    if INICIO not in skill or FIM not in skill:
        return [f"SKILL.md sem os marcos da via rápida ({INICIO!r}, {FIM.strip()!r})"], ""
    secao = skill.split(INICIO, 1)[1].split(FIM, 1)[0]
    vistos, _ = conferir_frases(secao, textos, erros)
    mascaras = conferir_mascaras(secao, textos, erros)
    conferir_adaptados(textos, erros)
    n_freq = conferir_frequentes(textos, erros)
    n_glos = conferir_glossario(skill, erros)
    return erros, (f"via rápida: {len(vistos)} frases, {len(mascaras)} máscaras e {len(ADAPTADOS)} adaptações; "
                   f"{n_freq} triggers em frequentes/; {n_glos} trocas de voz")


def main():
    textos = json.loads((SKILL / "references" / "textos.json").read_text(encoding="utf-8"))
    erros, resumo = conferir(textos)
    if erros:
        print("\n".join(erros))
        print(f"{len(erros)} problema(s). Corrigir em skills/laude/ e levar a mesma mudança para a skill da conta no claude.ai.")
        sys.exit(1)
    print(f"OK: {resumo}")


if __name__ == "__main__":
    main()
