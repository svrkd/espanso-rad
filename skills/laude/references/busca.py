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
        6. glossario-voz.tsv (só com --glossario: ele já está no SKILL.md).

    python3 busca.py --rota <modalidade> <termo> [...] [--rota ...] --procura "<radicais>" ["<radicais>" ...]
                     [--textos <trigger> [...]] [--regras <arq> [...]] [--indice <nome> [...]]
        Modo rápido (preferido): abertura e textos numa chamada só. Além de padroes.tsv, das rotas,
        das regras e do glossário, imprime:
        a. TEMPLATES PADRÃO: o texto de cada template de padroes.tsv cujo exame casa com a --rota,
           com a frase normal já corrigida embaixo de cada uma (⇒ achado procurado aciona, se = condição);
        b. TEXTOS: o texto (e o par de conclusão) de cada trigger de --textos;
        c. ACHADOS: para cada grupo de --procura (um por achado ditado), as entradas da modalidade
           cujo label ou texto contém todos os radicais (sem acento, sem caixa, por início de
           palavra, com as trocas do glossário de voz aplicadas), as dos índices da rota primeiro:
           as melhores com texto e par, depois as outras e as variantes do mesmo trigger (lado,
           grau) em lista; sem nenhuma com todos os radicais, as parciais em lista;
        d. COMPLETUDE: as frases "Demais…"/"Restante…" dos índices da rota.
        Índices não são impressos inteiros nesse modo (só com --abrir ou --indice).
        --curto: só b, c e as regras (exame cuja máscara já está no SKILL.md).
        Regras de US, RX, MMG, musculoesquelético e frase redigida saem sozinhas pela rota.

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
    pares, tipos, comuns = {}, {}, []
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
            compartilhada = re.search(r"\((?:conclusão; também de|conclusão de) ([^()]+)\)", reg["label"])
            if compartilhada:
                comuns.append((reg["trigger"], compartilhada.group(1)))
    # Conclusão que serve a mais de um achado: o label dela lista os achados ("conclusão de x, y", "x1 a x4").
    for concl, lista in comuns:
        for item in re.split(r",\s*|\s+e\s+", lista):
            faixa = re.fullmatch(r"([a-z]+)(\d+) a \1(\d+)", item.strip())
            alvos = [f"{faixa[1]}{i}" for i in range(int(faixa[2]), int(faixa[3]) + 1)] if faixa else [item.strip()]
            for x in alvos:
                if x in textos and x not in pares and tipos.get(x) != "template":
                    pares[x] = concl
    return textos, pares, tipos


def triggers(lista):
    textos, pares, tipos = carregar()
    faltando = []
    for t in lista:
        if t not in textos:
            faltando.append(t)
            continue
        print(f"=== {t} ({tipos.get(t, '?')}) ===")
        print(titulo_sem_fase(textos[t].rstrip("\n")) if tipos.get(t) == "template" else textos[t].rstrip("\n"))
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
    # "PI-RADS", "PI RADS" e "PIRADS" viram a mesma palavra (idem LI, O, BI, TI)
    return re.findall(r"[a-z0-9]+", re.sub(r"\b(pi|li|o|bi|ti)[- ]rads\b", r"\1rads", norm(s)))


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


# Prefixos comuns a entidades diferentes: o radical de 6 letras misturaria pneumotórax com pneumonia.
PREFIXOS = (("pneumo", 2), ("tromboe", 1), ("espondilo", 2), ("colecist", 2), ("hidroce", 1))
SINONIMOS = ((" embolia pulmonar ", " tromboembolismo "), (" tep ", " tromboembolismo "), (" extradural ", " epidural "),
             (" extradurais ", " epidurais "), (" microssangramento ", " micro hemorragia "), (" microssangramentos ", " micro hemorragia "),
             (" microhemorragia ", " micro hemorragia "), (" microhemorragias ", " micro hemorragia "), (" condromalacia ", " condropatia "),
             (" acidente vascular cerebral ", " avc "), (" acidente vascular ", " avc "))

# RM: termo da --rota -> índices que valem como território, quando rotas.md não tem a região com esse nome
# ou só traz parte dela (frases de rm.yml e de malu.yml).
RM_INDICES = (
    (r"lomb", ["malu__coluna-lombossacra", "rm__coluna"]), (r"cervical", ["malu__coluna-cervical", "rm__coluna"]),
    (r"toracic|dorsal", ["malu__coluna-toracica", "rm__coluna"]),
    (r"encefal|cranio|hipofis|sela|venorm|veno", ["rm__cranio-encefalo-snc"]),
    (r"\bangio|vascular", ["rm__vascular", "rm__cranio-encefalo-snc"]),
    (r"ouvido|conduto", ["rm__cranio-encefalo-snc", "rm__face-orbitas-seios-da-face-pescoco-atm"]),
    (r"abdom|colangio|entero|pelve|prostat|reto\b|utero", ["rm__abdome-pelve"]), (r"mama", ["rm__torax"]),
    (r"plexo", ["malu__plexos-e-desfiladeiro-toracico"]),
    (r"ombro", ["malu__ombro", "rm__membros-superiores"]), (r"cotovelo", ["malu__cotovelo", "rm__membros-superiores"]),
    (r"punho|mao|dedo", ["malu__punho-mao-dedos", "rm__membros-superiores"]),
    (r"quadril|bacia", ["malu__quadril-bacia-sinfise-pubica", "rm__membros-inferiores"]),
    (r"coxa|perna", ["malu__coxa-perna", "rm__membros-inferiores"]), (r"joelho", ["malu__joelho", "rm__membros-inferiores"]),
    (r"tornozelo|\bpe\b|antepe", ["malu__tornozelo-pe", "rm__membros-inferiores"]),
)


def indices_rm(termos):
    alvo = " ".join(termos)
    return next((nomes for rx, nomes in RM_INDICES if re.search(rx, alvo)), [])


def radical(w):
    for p, n in PREFIXOS:
        if w.startswith(p) and len(w) >= len(p) + n:
            return w[:len(p) + n]
    return w if (len(w) <= 4 or w.isdigit()) else w[:max(4, min(6, len(w) - 1))]


def radicais(grupo, trocas):
    g = " " + " ".join(palavras(grupo)) + " "
    for a, b in SINONIMOS:
        g = g.replace(a, b)
    for errado, certo in trocas:
        g = g.replace(" " + errado + " ", " " + certo + " ")
    rs = []
    for w in g.split():
        if w in STOP or (len(w) < 3 and not w.isdigit()):
            continue
        rs.append(radical(w))
    return rs


def casa(rad, toks):
    return any(t.startswith(rad) for t in toks)


# Frases normais já corrigidas: frase do template -> [(condição, gatilho nos grupos de --procura, texto pronto)].
# Texto pronto None: a frase sai. Vale a seção CONTRADIÇÃO do SKILL.md; aqui ela já vem aplicada.
SAI = "sai inteira"
FRAT = r"fratura|listese|luxac|colapso|acunham|esmagam"
FOCAL = r"nodul|cist|massa|lesao|hemangiom|metasta|tumor|adenom"
PULM = r"nodul|opacid|consolid|vidro|enfisem|estri|banda|atelect|bronquiect|cisto|massa|reticul|faveol|cavidad|escava"
SEIOS = r"mucos|sinus|retenc|polip|seio|velamento|secrec"
VASOS_MED = r"ectasia|aneurism|dilatac|calibre|dissecc"

DISCO = r"abaul|protrus|extrus|disc|herni"
ENCEF = r"microang|gliose|lacun|isquem|infart|avc|encefalomal|desmiel|metast|gliom|tumor|abscess|hemorrag|contus|focos|nodul|lesao"

EXATAS = {
    "Infundíbulos, recessos frontais e esfenoetmoidais pérvios.": [
        ("infundíbulo direito", None, "Infundíbulo esquerdo e recessos frontais e esfenoetmoidais pérvios."),
        ("infundíbulo esquerdo", None, "Infundíbulo direito e recessos frontais e esfenoetmoidais pérvios."),
        ("recesso frontal direito", None, "Infundíbulos, recesso frontal esquerdo e recessos esfenoetmoidais pérvios."),
        ("recesso frontal esquerdo", None, "Infundíbulos, recesso frontal direito e recessos esfenoetmoidais pérvios."),
        ("recesso esfenoetmoidal direito", None, "Infundíbulos, recessos frontais e recesso esfenoetmoidal esquerdo pérvios."),
        ("recesso esfenoetmoidal esquerdo", None, "Infundíbulos, recessos frontais e recesso esfenoetmoidal direito pérvios.")],
    "Glândulas parótidas e submandibulares sem alterações.": [
        ("parótida direita", None, "Glândula parótida esquerda e glândulas submandibulares sem alterações."),
        ("parótida esquerda", None, "Glândula parótida direita e glândulas submandibulares sem alterações."),
        ("submandibular direita", None, "Glândulas parótidas e glândula submandibular esquerda sem alterações."),
        ("submandibular esquerda", None, "Glândulas parótidas e glândula submandibular direita sem alterações.")],
    "Mastoides normopneumatizadas.": [("mastoide direita", None, "Mastoide esquerda normopneumatizada."),
                                      ("mastoide esquerda", None, "Mastoide direita normopneumatizada.")],
    "Caixas timpânicas normoaeradas.": [("caixa timpânica direita", None, "Caixa timpânica esquerda normoaerada."),
                                        ("caixa timpânica esquerda", None, "Caixa timpânica direita normoaerada.")],
    "Tronco cerebral e cerebelo de aspecto conservado.": [("cerebelo", r"cerebel", "Tronco cerebral de aspecto conservado."),
                                                          ("tronco cerebral", r"tronco|ponte|bulbo|mesencef", "Cerebelo de aspecto conservado.")],
    "Veias porta e hepáticas pérvias.": [("veia porta", None, "Veias hepáticas pérvias."), ("veias hepáticas", None, "Veia porta pérvia.")],
    "Adrenais com aspecto normal.": [("adrenal direita", None, "Adrenal esquerda com aspecto normal."), ("adrenal esquerda", None, "Adrenal direita com aspecto normal.")],
    "Adrenais de densidade e volume normais.": [("adrenal direita", None, "Adrenal esquerda de densidade e volume normais."), ("adrenal esquerda", None, "Adrenal direita de densidade e volume normais.")],
    "Adrenais de morfologia, dimensões e sinal usuais.": [("adrenal direita", None, "Adrenal esquerda de morfologia, dimensões e sinal usuais."), ("adrenal esquerda", None, "Adrenal direita de morfologia, dimensões e sinal usuais.")],
    "Adrenais, baço e pâncreas sem particularidades.": [
        ("adrenal direita", None, "Adrenal esquerda, baço e pâncreas sem particularidades."),
        ("adrenal esquerda", None, "Adrenal direita, baço e pâncreas sem particularidades."),
        ("baço", None, "Adrenais e pâncreas sem particularidades."), ("pâncreas", None, "Adrenais e baço sem particularidades.")],
    "Articulações interfacetárias e uncovertebrais de contornos regulares.": [
        ("só interfacetárias", None, "Articulações uncovertebrais de contornos regulares."), ("só uncovertebrais", None, "Articulações interfacetárias de contornos regulares.")],
    "Ausência de dilatações dos sistemas pielocalicinais.": [
        ("dilatação à direita", None, "Ausência de dilatação do sistema pielocalicinal esquerdo."), ("dilatação à esquerda", None, "Ausência de dilatação do sistema pielocalicinal direito.")],
    "Ligamentos cruzados e colaterais íntegros.": [
        ("cruzado anterior", None, "Ligamento cruzado posterior e colaterais íntegros."), ("cruzado posterior", None, "Ligamento cruzado anterior e colaterais íntegros."),
        ("colateral medial", None, "Ligamentos cruzados e colateral lateral íntegros."), ("colateral lateral", None, "Ligamentos cruzados e colateral medial íntegros.")],
    "Ligamentos cruzados e colaterais com continuidade, espessura e sinal conservados.": [
        ("cruzado anterior", None, "Ligamentos cruzado posterior e colaterais com continuidade, espessura e sinal conservados."),
        ("cruzado posterior", None, "Ligamentos cruzado anterior e colaterais com continuidade, espessura e sinal conservados."),
        ("colateral medial", None, "Ligamentos cruzados e colateral lateral com continuidade, espessura e sinal conservados."),
        ("colateral lateral", None, "Ligamentos cruzados e colateral medial com continuidade, espessura e sinal conservados.")],
    "Veias safenas magna e parva se apresentam com trajeto, calibre, compressibilidade e fluxo preservados, sem sinais de trombose.": [
        ("magna", None, "Veia safena parva se apresenta com trajeto, calibre, compressibilidade e fluxo preservados, sem sinais de trombose."),
        ("parva", None, "Veia safena magna se apresenta com trajeto, calibre, compressibilidade e fluxo preservados, sem sinais de trombose.")],
    "Veias cefálica e basílica se apresentam com trajeto, calibre, compressibilidade e fluxo preservados, sem sinais de trombose.": [
        ("cefálica", None, "Veia basílica se apresenta com trajeto, calibre, compressibilidade e fluxo preservados, sem sinais de trombose."),
        ("basílica", None, "Veia cefálica se apresenta com trajeto, calibre, compressibilidade e fluxo preservados, sem sinais de trombose.")],
    "Arcabouço torácico íntegro.": [("qualquer achado do arcabouço", r"espondil|fratura|costa|escoli|vertebr|escler", None)],
    "Espaço pleural livre.": [("derrame, espessamento pleural ou pneumotórax", r"derrame pleur|pleura|pneumotorax", None)],
    "Ausência de calcificações patológicas.": [("calcificação ou granuloma", r"calcif|granulom", None)],
    "Septo nasal centrado.": [("desvio", r"desvio|septo|esporao", None)],
    "Fóveas etmoidais simétricas.": [("assimetria", r"fove", None)],
    # RM de encéfalo
    "Parênquima encefálico de morfologia e características de sinal conservadas.": [("achado no parênquima", ENCEF, "Restante do parênquima encefálico de morfologia e características de sinal conservadas.")],
    "Distribuição e intensidade de sinal preservadas das substâncias branca e cinzenta.": [("lesão da substância branca ou cinzenta", ENCEF, None)],
    "Ausência de processo expansivo intracraniano, de lesão parenquimatosa focal ou de coleção extra-axial, acima e abaixo do tentório.": [
        ("lesão focal sem efeito expansivo", r"microang|gliose|lacun|isquem|infart|avc|encefalomal|desmiel|focos", "Ausência de processo expansivo intracraniano ou de coleção extra-axial, acima e abaixo do tentório."),
        ("processo expansivo", r"tumor|neoplas|metast|menin|gliom|schwan|expans|nodul", "Ausência de coleção extra-axial, acima e abaixo do tentório."),
        ("coleção extra-axial", r"subdural|epidural|colecao|higroma", "Ausência de processo expansivo intracraniano ou de lesão parenquimatosa focal, acima e abaixo do tentório.")],
    "Não se observa área de restrição na sequência difusão.": [("restrição à difusão, isquemia recente ou abscesso", r"restric|isquem|infart|avc|abscess|epidermo", None)],
    "Tronco cerebral e hemisférios cerebelares com sinal preservado.": [("cerebelo", r"cerebel", "Tronco cerebral com sinal preservado."), ("tronco cerebral", r"tronco|\bponte|bulbo|mesencef", "Hemisférios cerebelares com sinal preservado.")],
    "Tronco cerebral com sinal preservado.": [("tronco cerebral", r"tronco|\bponte|bulbo|mesencef", None)],
    "Sistema ventricular de morfologia e dimensões preservadas.": [("dilatação ventricular", r"hidrocef|ventricul|reducao volum|atrofi", None)],
    "Cisternas basais, fissuras encefálicas e sulcos corticais de aspecto normal.": [("acentuação ou apagamento dos sulcos, hemorragia subaracnoide", r"sulco|reducao volum|atrofi|subaracn", None)],
    "Estruturas da linha média centradas.": [("desvio da linha média", r"desvio|linha media", None)],
    "Após administração do contraste paramagnético não foram visibilizadas áreas de realce patológico.": [("realce", r"realce|impregn|metast|menin", None)],
    # RM de coluna
    "Lordose fisiológica lombar.": [("retificação ou acentuação da lordose", r"retific|lordose|acentuac", None)],
    "Os corpos vertebrais permanecem de altura e sinal da medular óssea conservados.": [("fratura, Modic, hemangioma ou outro achado em corpo vertebral", FRAT + r"|modic|hemangiom|schmorl|metast|edema", "Demais corpos vertebrais de altura e sinal da medular óssea conservados.")],
    "Corpos vertebrais alinhados, com morfologia, altura e sinal da medular óssea conservados. Não há sinais de fraturas ou lesões ósseas focais.": [
        ("fratura, Modic, hemangioma ou lesão óssea", r"fratura|colapso|acunham|modic|hemangiom|metast|lesao osse|edema", "Demais corpos vertebrais alinhados, com morfologia, altura e sinal da medular óssea conservados."),
        ("listese", r"listese", "Demais corpos vertebrais alinhados, com morfologia, altura e sinal da medular óssea conservados. Não há sinais de fraturas ou lesões ósseas focais.")],
    "Corpos vertebrais alinhados, de altura e sinal da medular óssea conservados, sem sinais de lesões ósseas focais.": [
        ("fratura, Modic, hemangioma ou lesão óssea", r"fratura|colapso|acunham|modic|hemangiom|metast|lesao osse|edema", "Demais corpos vertebrais alinhados, de altura e sinal da medular óssea conservados."),
        ("listese", r"listese", "Demais corpos vertebrais alinhados, de altura e sinal da medular óssea conservados, sem sinais de lesões ósseas focais.")],
    "Discos lombares normo-hidratados, sem evidências de protrusões ou extrusões discais significativas.": [
        ("nível discal descrito", DISCO, "Demais discos lombares normo-hidratados, sem evidências de protrusões ou extrusões discais significativas."),
        ("desidratação difusa", r"desidrat|hipo-?hidrat", "Demais discos lombares sem evidências de protrusões ou extrusões discais significativas.")],
    "Discos intervertebrais de altura e hidratação habituais, sem abaulamentos ou protrusões significativas.": [
        ("nível discal descrito", DISCO, "Demais discos intervertebrais de altura e hidratação habituais, sem abaulamentos ou protrusões significativas."),
        ("desidratação difusa", r"desidrat|hipo-?hidrat", "Demais discos intervertebrais de altura preservada, sem abaulamentos ou protrusões significativas.")],
    "Articulações interfacetárias de contornos regulares.": [("artropatia interfacetária", r"facet|interapof|artrop", None)],
    "Articulações interapofisárias de contornos regulares.": [("artropatia interapofisária", r"facet|interapof|artrop", None)],
    "Diâmetros normais do canal vertebral e forames de conjugação.": [("nível discal descrito ou estenose", DISCO + r"|estenos|foram", "Restante dos diâmetros do canal vertebral e forames de conjugação normais.")],
    "Medula espinhal de morfologia e sinal preservados.": [("alteração medular", r"mielo|mieli|siring|medular|medula", None)],
    "Medula espinhal de forma e sinal conservados.": [("alteração medular", r"mielo|mieli|siring|medular|medula", None)],
    "Espaços liquóricos livres.": [("estenose do canal ou compressão do saco dural", r"estenos|compress", None)],
    # RM de joelho e ombro
    "Superfícies condrais regulares, sem fissuras ou erosões evidentes.": [("condropatia", r"condr|cartilag", "Demais superfícies condrais regulares, sem fissuras ou erosões evidentes.")],
    "Meniscos com forma, contornos e sinal preservados, sem sinais de lesão.": [
        ("menisco medial", r"menisc\w* medi", "Menisco lateral com forma, contornos e sinal preservados, sem sinais de lesão."),
        ("menisco lateral", r"menisc\w* later", "Menisco medial com forma, contornos e sinal preservados, sem sinais de lesão.")],
    "Tendões quadricipital e patelar sem particularidades.": [("quadricipital", r"quadric", "Tendão patelar sem particularidades."), ("patelar", r"tend\w* patel|patelar", "Tendão quadricipital sem particularidades.")],
    "Ausência de derrame articular.": [("derrame", r"derrame|hemartr", None)],
    "Não há derrame articular glenoumeral.": [("derrame", r"derrame|hemartr", None)],
    "Articulação acromioclavicular preservada.": [("artropatia acromioclavicular", r"acromio", None)],
    "Relação glenoumeral mantida.": [("luxação ou migração cranial", r"luxac|migrac|ascens", None)],
    "Cabeça umeral de morfologia e sinal normais.": [("achado na cabeça umeral", r"cabeca umer|hill|fratura|tuberos", None)],
    "Tendão do cabo longo do bíceps braquial centrado no sulco bicipital, preservado nos trajetos intra e extra-articular.": [("bíceps", r"bicep|bicip|cabo longo", None)],
    "Estruturas do lábio glenoidal de contornos regulares e sinal preservado, sem lesões definidas.": [("lábio", r"labi|labr|slap|bankart", None)],
    "Ausência de líquido na bursa subacromial/subdeltoidea.": [("bursa", r"burs", None)],
    "Ausência de líquido na bursa subacromial / subdeltoidea.": [("bursa", r"burs", None)],
    "Ventres musculares com trofismo conservado.": [("lipossubstituição ou hipotrofia", r"liposs|hipotrof|atrof|goutal", None)],
    # RM de abdome
    "Fígado de dimensões normais, contornos regulares e bordos finos. Parênquima com intensidade de sinal habitual. Ausência de lesões focais detectáveis.": [
        ("lesão focal no fígado", r"(nodul|cist|hemangiom|metast|lesao|massa|adenom|hiperplas).*(figad|hepat|segment)|hemangiom|hepatocarc|\bhcc\b", "Fígado de dimensões normais, contornos regulares e bordos finos. Parênquima com intensidade de sinal habitual, exceto por formação {nodular|cística} assim descrita:"),
        ("esteatose", r"esteat|gordur", "Fígado com dimensões normais e contornos regulares, apresentando queda do sinal do parênquima na sequência out of phase."),
        ("hepatopatia crônica", r"hepatopat|cirros", None)],
    "Não há dilatação das vias biliares intra ou extra-hepáticas.": [("dilatação biliar", r"dilat|coledoc|klats|colang", None)],
    "Vesícula biliar com boa distensão, de paredes finas e conteúdo de sinal homogêneo. Ausência de falhas de enchimento sugestivas de cálculos.": [
        ("cálculo ou barro biliar", r"calcul|colelit|colecistol|barro|lama", "Vesícula biliar com boa distensão, de paredes finas."), ("colecistectomia ou colecistite", r"colecistect|colecistit", None)],
    "Pâncreas de dimensões normais e intensidade de sinal preservada. Não há dilatação do ducto pancreático principal.": [
        ("lesão focal no pâncreas, ducto normal", r"pancr|ipmn", "Pâncreas de dimensões normais e intensidade de sinal preservada, exceto por formação {nodular|cística} assim descrita: (depois do achado: \"Não há dilatação do ducto pancreático principal.\")"),
        ("dilatação do ducto", r"wirsung|ducto pancr", None)],
    "Ausência de linfonodomegalias ou de líquido livre na cavidade abdominal superior.": [
        ("líquido livre", r"liquido livre|ascite", "Ausência de linfonodomegalias na cavidade abdominal superior."), ("linfonodos", r"linfon", "Ausência de líquido livre na cavidade abdominal superior.")],
}

# (regex da frase, condição, gatilho, função que devolve o texto pronto ou None)
PADROES = [
    (r"^Corpos vertebrais\b.*(alinhad|fratura|altura)", "fratura ou listese", FRAT, lambda f: "Demais c" + f[1:]),
    (r"^Estruturas ósseas\b", "fratura ou outro achado ósseo (prótese: sai inteira)", FRAT + r"|lesao osse|osteocond", lambda f: "Demais e" + f[1:]),
    (r"^Estruturas vasculares\b", "ectasia, aneurisma ou calibre alterado (ateromatose: frase intacta)", VASOS_MED, lambda f: "Demais e" + f[1:]),
    (r"^Parênquima pulmonar\b", "achado no parênquima, até 3 frases (mais de 3: sai)", PULM, lambda f: "Restante do p" + f[1:]),
    (r"^Parênquima cerebral\b", "achado no parênquima, até 3 frases (mais de 3: sai)", r"lacun|encefalomal|gliose|isquem|hipoaten|granulom|nodul|lesao|hemorrag|calcif", lambda f: "Restante do p" + f[1:]),
    (r"^Cavidades paranasais\b", "achado em parte dos seios", SEIOS, lambda f: "Restante das c" + f[1:]),
    (r"^Discos intervertebrais\b", "nível discal descrito", r"abaul|protrus|extrus|disc|herni", lambda f: "Demais d" + f[1:]),
    (r"^Planos musculares\b", "achado em parte dos planos", r"muscul|mioadip|partes moles|densific", lambda f: "Demais p" + f[1:]),
    (r"^(Fígado|Baço|Tireoide|Glândula tireoide|Próstata|Pâncreas|Parênquima (hepático|esplênico|testicular|tireoid)|Ecotextura miometrial|Útero|Testículo)\b.*homogêne[^.]*\.$",
     "lesão focal neste órgão", FOCAL, lambda f: f[:-1] + ", exceto por formação nodular assim descrita:"),
]

NOMES = ["supraespinhal", "infraespinhal", "subescapular", "redondo menor", "tibial anterior", "tibial posterior", "fibulares",
         "extensores", "flexores", "reto femoral", "retos femorais", "iliopsoas", "isquiotibiais", "glúteos médios", "glúteos mínimos",
         "femoral comum", "femoral profunda", "femoral", "poplítea", "tibiais anteriores e posteriores", "fibulares",
         "axilar", "braquiais", "radiais", "ulnares", "quadricipital", "patelar"]


def lista(itens):
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


def poupados(f):
    """'Tendões a, b, c e d <pred>' -> [(item, frase sem o item)], só com nomes conhecidos e 3 ou mais itens."""
    m = re.match(r"^(Tendões|Veias) ", f)
    if not m or f.count(". ") or not f.endswith("."):
        return []
    resto, itens = f[m.end():], []
    nomes = sorted(set(NOMES), key=len, reverse=True)
    while True:
        n = next((x for x in nomes if re.match(re.escape(x) + r"(?![a-zà-ú])", resto)), None)
        if not n:
            return []
        itens.append(n)
        resto = resto[len(n):]
        sep = re.match(r"(, | e )", resto)
        if not sep or not any(resto[sep.end():].startswith(x) for x in nomes):
            break
        resto = resto[sep.end():]
    if len(itens) < 3:
        return []
    return [(x, f"{m.group(1)} {lista([y for y in itens if y != x])}{resto}") for x in itens]


def frases_prontas(f, grupos=()):
    """Linhas a imprimir sob a frase normal f."""
    out, g = [], " | ".join(norm(x) for x in grupos)
    regras = [(c, gat, t) for c, gat, t in EXATAS.get(f, [])]
    if not regras:
        for rx, cond, gat, fn in PADROES:
            if re.search(rx, f):
                regras.append((cond, gat, fn(f)))
    for cond, gat, txt in regras:
        aciona = bool(gat and g and re.search(gat, g))
        if aciona and gat == FOCAL:
            org = {"f": r"figad|hepat", "b": r"bac|esplen", "t": r"tireo|testic", "g": r"tireo", "p": r"prost|pancr|parenq|hepat|esplen|testic|tireo", "e": r"mioma|miomet|uter", "u": r"mioma|miomet|uter"}
            aciona = bool(re.search(org.get(norm(f)[0], "."), g))
        out.append(f"    {'⇒' if aciona else 'se'} {cond}: " + (f"\"{txt}\"" if txt else SAI))
    ps = poupados(f) if not regras else []
    if ps:
        out.append("    se um componente acometido: a mesma frase sem ele, ex. " + ps[0][0] + f": \"{ps[0][1]}\"")
    if not regras and not ps and re.search(r"ambos os|bilateralmente|^(Cócleas|Artérias carótidas|Traqueia e brônquios|Articulações sacroilíacas|Não se observam linfonodomegalias)", f):
        out.append("    se parte dos componentes acometida: listar os poupados pelo nome e lado, nunca \"Demais/Restante\"")
    if f.startswith("Epiglote"):
        out.append("    se lesão laríngea na TC/RM de pescoço: sai inteira")
    return out


def lembretes_template(texto, grupos=()):
    """Frases prontas só sob as frases da Análise; somam à conferência do SKILL.md."""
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
        out += frases_prontas(f, grupos)
    return "\n".join(out)


def titulo_sem_fase(txt):
    """Tira S/C e C/C da linha de título (padrão da seção SAÍDA do SKILL.md)."""
    linhas = txt.split("\n")
    for i, x in enumerate(linhas):
        if x.strip():
            if x == x.upper():
                linhas[i] = re.sub(r"\s+[SC]/C\b", "", x) if not re.search(r"[-–]\s*[SC]/C\s*$", x) else re.sub(r"\s*[-–]\s*[SC]/C\s*$", "", x)
            break
    return "\n".join(linhas)


def imprimir_texto(t, textos, pares, tipos, com_lembrete=False, grupos=()):
    tipo = tipos.get(t, "?")
    print(f"=== {t} ({tipo}) ===")
    txt = textos[t].rstrip("\n")
    if tipo == "template":
        txt = titulo_sem_fase(txt)
    print(lembretes_template(txt, grupos) if (com_lembrete and tipo == "template") else txt)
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
            if ex and ex[0] == mod and all(any((w == t if len(t) < 3 else w.startswith(t[:5])) for w in ex) for t in termos):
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
    if any(n.startswith("tc_") for n in nomes_mod) and any(re.search(r"cist", norm(g)) and re.search(r"\bren|\brim|\brins", norm(g)) for g in grupos):
        print("LEMBRETE: TC sem contraste com cisto renal → hiporim1d/hiporim1e (um), hiporimd/hiporime (vários, um rim), hiporimb (dois rins); hiperdenso → bolabranca1 (um), bolabranca (vários); nunca cibo… nem Bosniak.\n")
    regs = carregar_indices(nomes_rota) + carregar_indices([n for n in nomes_mod if n not in nomes_rota])
    da_rota = set(nomes_rota)
    so_rm = any(n.startswith("rm_") for n in nomes_mod) and not any(n.startswith("tc_") for n in nomes_mod)
    vistos, base = set(), []
    for n, reg in regs:
        if reg["trigger"] in vistos:
            continue
        vistos.add(reg["trigger"])
        if so_rm and re.match(r"(TC|US)\b", reg["label"]):
            continue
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
    so_achados = "--curto" in args
    com_templates = "--templates" in args
    glossario = "--glossario" in args
    alvo = None
    for a in args:
        if a in ("--abrir", "--templates", "--sem-glossario", "--glossario", "--curto"):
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

    if not so_achados:
        mods = {norm(r[0]) for r in rotas if r}
        print("##### PADRÕES (padroes.tsv, modalidade da rota)")
        casados = templates_padrao(rotas) if mods == {"rm"} else []
        for linha in (AQUI / "padroes.tsv").read_text(encoding="utf-8").splitlines():
            if linha and not linha.startswith("#") and (not mods or norm(linha.split()[0]) in mods) and (not casados or linha.split("\t")[2] in casados):
                print("\t".join(linha.split("\t")[:3]))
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
        extra_rm = indices_rm(termos) if norm(mod) == "rm" else []
        if extra_rm and not (len(achadas) > 1 and all(l["indice"] in extra_rm for l in achadas)):
            achadas = [l for n in extra_rm for l in da_mod if l["indice"] == n][:4]
        if not so_achados or not achadas:
            print(f"##### ROTAS: {' '.join(r)}")
        if not achadas:
            print("(nenhuma linha com esses termos; regiões e seções da modalidade, para refazer a --rota ou abrir com --indice:)")
            for l in da_mod:
                print(f"  {l['regiao']} | {l['secao']} | {l['indice']}")
            ok = False
        grupo = []
        for l in achadas:
            if not so_achados:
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
        tpls = [] if so_achados else templates_padrao(rotas)
        if not tpls and not mascaras and not so_achados:
            tpls = templates_candidatos(rotas, textos, tipos)
            if tpls:
                print("##### (sem padrão em padroes.tsv para esta rota: templates candidatos pelo label; escolher pela seção TEMPLATE PADRÃO)")
        if tpls:
            print("##### TEMPLATES PADRÃO da rota (padroes.tsv; escolher pela condição; sob cada frase, a versão já corrigida: ⇒ = achado procurado aciona, confirmar; se = quando a condição valer)")
            for t in tpls:
                if t in textos:
                    imprimir_texto(t, textos, pares, tipos, com_lembrete=True, grupos=procura)
        if pedidos:
            print("##### TEXTOS (--textos)")
            for t in pedidos:
                if t not in textos:
                    print(f"ERRO: trigger inexistente: {t}", file=sys.stderr)
                    ok = False
                    continue
                imprimir_texto(t, textos, pares, tipos, com_lembrete=True, grupos=procura)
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
        if not so_achados:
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

    # regras que saem sozinhas, pela rota
    auto = []
    if rapido or not (indices or pedidos):
        for r in rotas:
            if not r:
                continue
            m, resto = norm(r[0]), norm(" ".join(r[1:]))
            if m == "us" and not so_achados:
                auto += ["us", "irmas"]
            if m in ("mmg", "mamografia"):
                auto += ["irmas", "mama"]
            if m == "rx":
                auto.append("rx")
            if m == "rm" and not so_achados:
                auto.append("rm")
            if re.search(r"membro|musculo|msk|joelho|ombro|quadril|bacia|punho|mao|dedo|tornozelo|pe\b|cotovelo|coxa|perna|antebraco|braco|sacro|costa", resto):
                auto.append("msk")
        if procura:
            auto.append("frase-redigida")
    regras = list(dict.fromkeys(regras + [a for a in auto if a not in regras]))
    for n in regras:
        nome = n.removesuffix(".md")
        if nome in ("torax", "abdome", "coluna"):
            print(f"##### REGRAS {nome}: já estão no SKILL.md, seção EXAMES FREQUENTES\n")
            continue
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


def volumes(itens):
    """--vol 6,7x2,2x2,1 [...]: elipsoide, 0,52."""
    for it in itens:
        v = [float(x.replace(",", ".")) for x in re.split(r"[xX×*]", it)]
        if len(v) != 3:
            print(f"ERRO: volume pede três medidas: {it}", file=sys.stderr)
            continue
        r = f"{v[0] * v[1] * v[2] * 0.52:.1f}".replace(".", ",")
        print(f"VOLUME {it}: {r} (cm³ se em cm)")


REGRAS_FREQ = {"tireoide": ["us-tireoide"], "mama": ["mama"], "vascular": ["us-doppler-obst"],
               "rx-membros-superiores": ["msk"], "rx-membros-inferiores": ["msk"]}


def frequentes(nomes, mod="us"):
    """Pacotes de references/frequentes/<us|rx>-<nome>.md. @I inclui arquivo; @M máscara; @ triggers; @P prefixos; o resto sai como está."""
    textos, pares, tipos = carregar()
    ok, regras = True, [mod]

    def frase(t):
        txt = " / ".join(x for x in textos[t].strip().splitlines() if x.strip())
        par = pares.get(t)
        c = ""
        if par and par in textos and tipos.get(t) != "conclusão":
            c = " C: " + " / ".join(x for x in textos[par].strip().splitlines() if x.strip())
        elif t == "bx1":
            c = " C: " + textos["mijou1"].strip()
        print(f"`{t}` {txt}{c}")

    for n in nomes:
        p = AQUI / "frequentes" / f"{mod}-{norm(n).replace(' ', '-')}.md"
        if not p.exists():
            print(f"ERRO: pacote inexistente: {n}. Existem: " + ", ".join(sorted(x.stem[3:] for x in (AQUI / 'frequentes').glob(mod + '-*.md'))), file=sys.stderr)
            ok = False
            continue
        corpo_p = re.sub(r"(?m)^@I (.+)$", lambda x: (AQUI / "frequentes" / x.group(1).strip()).read_text(encoding="utf-8").strip(), p.read_text(encoding="utf-8"))
        for linha in corpo_p.splitlines():
            if linha.startswith("@M "):
                t = linha[3:].strip()
                print(f"--- `{t}`\n" + textos[t].strip())
            elif linha.startswith("@P "):
                for pre in linha[3:].split():
                    for t in textos:
                        if re.fullmatch(pre + r"\d+", t):
                            frase(t)
            elif linha.startswith("@ "):
                for t in linha[2:].split():
                    if t in textos:
                        frase(t)
                    else:
                        print(f"ERRO: trigger inexistente no pacote {n}: {t}", file=sys.stderr)
                        ok = False
            else:
                print(linha)
        print()
        regras += REGRAS_FREQ.get(norm(n) if mod == 'us' else 'rx-' + norm(n).replace(' ', '-'), [])
    for r in dict.fromkeys(regras):
        corpo = (AQUI / "regras" / f"{r}.md").read_text(encoding="utf-8").split("\n", 4)[-1].strip()
        print(f"##### REGRAS {r}\n{corpo}\n")
    return ok


def main():
    args = sys.argv[1:]
    if args and args[0] in ("--freq-us", "--freq-rx", "--vol"):
        alvo, grupos = None, {"--freq-us": [], "--freq-rx": [], "--vol": []}
        for a in args:
            if a in grupos:
                alvo = a
            elif a.startswith("--"):
                sys.exit("--freq-us, --freq-rx e --vol só combinam entre si")
            else:
                grupos[alvo].append(a)
        volumes(grupos["--vol"])
        ok = [frequentes(grupos["--freq-" + m], m) for m in ("us", "rx") if grupos["--freq-" + m]]
        if not all(ok):
            sys.exit(1)
        return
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
