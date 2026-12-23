#!/usr/bin/env python3
"""
Lint somente-leitura para match/*.yml — verifica a convenção descrita em
CONVENTIONS.md. Não corrige nada, só reporta.

Uso:
    python3 scripts/check_matches.py
"""
import re
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MATCH_DIR = REPO / "match"
# Taxonomia de banners de seção (CONVENTIONS.md, "Seções temáticas"), em ordem.
# Cada posição aceita os nomes listados; o rm.yml usa as formas curtas.
TAXONOMIA = [
    {"TÉCNICA"},
    {"CRÂNIO / ENCÉFALO / SNC"},
    {"FACE / ÓRBITAS / SEIOS DA FACE / PESCOÇO / ATM"},
    {"COLUNA (CERVICAL, TORÁCICA, LOMBAR, SACROCOCCÍGEA)", "COLUNA"},
    {"TÓRAX (PULMÃO, MEDIASTINO, CORAÇÃO, ARCOS COSTAIS)", "TÓRAX"},
    {"ABDOME / PELVE"},
    {"MEMBROS SUPERIORES"},
    {"MEMBROS INFERIORES"},
    {"MUSCULOESQUELÉTICO (GERAL)"},
    {"VASCULAR"},
    {"TEMPLATES COMPLETOS / CABEÇALHOS DE EXAME / ASSINATURAS"},
    {"GERAIS / DIVERSOS"},
]
# Arquivos cujos banners seguem a taxonomia acima. Nos demais (us.yml tem
# taxonomia própria por órgão), só se checa banner repetido.
SECTIONED_FILES = {"rx.yml", "tc.yml", "rm.yml"}
LEGADO_FILE = "legado.yml"


def parse_entries(path):
    """Retorna lista de (trigger, has_label, has_word, key_order, line_no)."""
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    starts = [i for i, l in enumerate(lines) if re.match(r'^  - trigger: "', l)]
    starts.append(len(lines))
    entries = []
    for k in range(len(starts) - 1):
        block = lines[starts[k]:starts[k + 1]]
        while block and block[-1].strip() == "":
            block.pop()
        m = re.match(r'^  - trigger: "((?:[^"\\]|\\.)*)"', block[0])
        trigger = m.group(1)
        keys = []
        label = None
        for line in block:
            if line.startswith("    label:"):
                keys.append("label")
                label = line[len("    label:"):].strip()
                if len(label) >= 2 and label[0] == label[-1] == '"':
                    label = label[1:-1]
            elif line.startswith("    replace:"):
                keys.append("replace")
            elif line.strip() == "word: true":
                keys.append("word")
        entries.append({
            "trigger": trigger,
            "has_label": "label" in keys,
            "has_word": "word" in keys,
            "key_order": keys,
            "label": label,
            "line_no": starts[k] + 1,
        })
    return entries


BANNER_RULE = re.compile(r"^\s*#\s*={10,}\s*$")


def parse_banners(path):
    """Retorna (banners, linha_da_primeira_entrada, linhas_soltas): banners = [(nome, linha)].

    Banner é uma caixa de comentário entre duas linhas `# ====`; o nome é a
    primeira linha de dentro (caixas de índice com várias linhas contam pelo nome).
    """
    lines = path.read_text(encoding="utf-8").split("\n")
    banners, first_entry, i = [], None, 0
    soltas = []
    while i < len(lines):
        if BANNER_RULE.match(lines[i]):
            j = i + 1
            while j < len(lines) and lines[j].lstrip().startswith("#") and not BANNER_RULE.match(lines[j]):
                j += 1
            if j < len(lines) and BANNER_RULE.match(lines[j]) and j > i + 1:
                banners.append((re.sub(r"^\s*#\s*", "", lines[i + 1]).strip(), i + 2))
                i = j + 1
                continue
            soltas.append(i + 1)
        if first_entry is None and re.match(r'^  - trigger: "', lines[i]):
            first_entry = i + 1
        i += 1
    return banners, first_entry, soltas


def check_banners(path):
    fname = path.name
    banners, first_entry, soltas = parse_banners(path)
    problems = [f"{fname}:{n}: linha `# ====` solta, fora de uma caixa de banner" for n in soltas]
    vistos = {}
    for nome, n in banners:
        if nome in vistos:
            problems.append(f"{fname}:{n}: banner {nome!r} repetido (primeiro na linha {vistos[nome]})")
        vistos.setdefault(nome, n)
    if fname not in SECTIONED_FILES:
        return problems
    if not banners or (first_entry is not None and first_entry < banners[0][1]):
        problems.append(f"{fname}:{first_entry}: entrada antes do primeiro banner de seção")
    ultima = -1
    for nome, n in banners:
        pos = next((k for k, nomes in enumerate(TAXONOMIA) if nome in nomes), None)
        if pos is None:
            problems.append(f"{fname}:{n}: banner {nome!r} fora da taxonomia do CONVENTIONS.md")
        elif pos < ultima:
            problems.append(f"{fname}:{n}: banner {nome!r} fora da ordem da taxonomia")
        else:
            ultima = pos
    return problems


def is_ascii_lower(trigger):
    return bool(re.fullmatch(r"[a-z0-9]+", trigger))


def main():
    files = sorted(MATCH_DIR.glob("*.yml"))
    all_entries = {}  # trigger -> list of (filename, line_no)
    all_labels = {}  # label -> list of (filename, trigger), fora de legado.yml
    problems = []

    for path in files:
        fname = path.name
        entries = parse_entries(path)

        seen_in_file = {}
        for e in entries:
            t = e["trigger"]
            seen_in_file.setdefault(t, []).append(e["line_no"])
            all_entries.setdefault(t, []).append((fname, e["line_no"]))
            if fname != LEGADO_FILE and e["label"]:
                all_labels.setdefault(e["label"], []).append((fname, t))

            if not e["has_word"]:
                problems.append(f"{fname}:{e['line_no']}: trigger {t!r} sem `word: true`")
            if not e["has_label"]:
                problems.append(f"{fname}:{e['line_no']}: trigger {t!r} sem `label`")

            expected = ["label", "replace", "word"] if e["has_label"] else ["replace", "word"]
            if e["key_order"] != expected:
                problems.append(
                    f"{fname}:{e['line_no']}: trigger {t!r} fora da ordem canônica "
                    f"(encontrado {e['key_order']}, esperado {expected})"
                )

            if fname != LEGADO_FILE and not is_ascii_lower(t):
                problems.append(
                    f"{fname}:{e['line_no']}: trigger {t!r} fora do charset [a-z0-9] "
                    f"fora de match/{LEGADO_FILE}"
                )

        if fname != LEGADO_FILE:
            problems.extend(check_banners(path))

        dups = {t: lines for t, lines in seen_in_file.items() if len(lines) > 1}
        for t, lines in dups.items():
            problems.append(f"{fname}: trigger {t!r} duplicado dentro do arquivo (linhas {lines})")

    cross_dups = {t: locs for t, locs in all_entries.items() if len(set(f for f, _ in locs)) > 1}
    for t, locs in cross_dups.items():
        loc_str = ", ".join(f"{f}:{n}" for f, n in locs)
        problems.append(f"trigger {t!r} duplicado entre arquivos ({loc_str})")

    # Label repetido fora de legado.yml: só aviso, não altera o código de saída
    # (aliases de texto idêntico ainda aguardam decisão; ver CONVENTIONS.md).
    label_dups = {l: locs for l, locs in all_labels.items() if len(locs) > 1}
    if label_dups:
        print(f"AVISO: {len(label_dups)} label(s) repetido(s) fora de match/{LEGADO_FILE} "
              f"({sum(len(v) for v in label_dups.values())} entradas):")
        for l, locs in sorted(label_dups.items()):
            print(f"   ~ {l!r}: " + ", ".join(f"{f}:{t}" for f, t in locs))
        print()

    if not problems:
        print(f"OK — {sum(len(parse_entries(p)) for p in files)} entradas em {len(files)} arquivos, nenhum problema encontrado.")
        return 0

    print(f"{len(problems)} problema(s) encontrado(s):\n")
    for p in problems:
        print(" -", p)
    return 1


if __name__ == "__main__":
    sys.exit(main())
