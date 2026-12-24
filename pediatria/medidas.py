#!/usr/bin/env python3
"""Medidas de órgãos pediátricos por idade e sexo (só biblioteca padrão).

Entrada: só idade e sexo (altura e peso não estão disponíveis na rotina).
Cada curva foi transcrita do artigo original (tabela ou equação); nenhum
coeficiente vem de memória ou de código de site. Fontes em FONTES.md.

Uso:
    python3 medidas.py --idade 8a4m --sexo M --rim-d 8,9 --rim-e 9,1 --figado 12,1 --baco 9
    python3 medidas.py --idade 14a --sexo M --testiculo-d 4,1x2,5x2,0 --curva testiculo=liu2021
    python3 medidas.py --idade 6a --bexiga-pre 180 --bexiga-pos 35 --json

Unidades: rim, fígado, baço e eixos do testículo em cm; bexiga em ml.
Vírgula decimal aceita. Idade: 8a4m, 2a, 7m, 20d, 1a2m10d ou 8,5 (anos).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field


# --------------------------------------------------------------------------
# Utilidades
# --------------------------------------------------------------------------

class ErroEntrada(ValueError):
    """Idade, sexo ou valor inválido, ou idade fora da faixa da curva."""


def phi(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def inv_phi(p: float) -> float:
    """Quantil da normal padrão por bisseção (p entre 0 e 1)."""
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def ler_numero(texto) -> float:
    s = str(texto).strip().replace(" ", "")
    if not s:
        raise ErroEntrada("valor vazio")
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError as exc:
        raise ErroEntrada(f"valor não numérico: {texto!r}") from exc


DIAS_ANO = 365.25
DIAS_MES = DIAS_ANO / 12


def ler_idade(texto: str) -> float:
    """Idade em dias. Aceita '8a4m', '2a', '7m', '20d', '1a2m10d' ou '8,5' (anos)."""
    s = str(texto).strip().lower().replace(" ", "")
    if re.fullmatch(r"\d+([.,]\d+)?", s):
        return ler_numero(s) * DIAS_ANO
    m = re.fullmatch(r"(?:(\d+)a(?:nos?)?)?(?:(\d+)m(?:eses?)?)?(?:(\d+)d(?:ias?)?)?", s)
    if not s or not m or not any(m.groups()):
        raise ErroEntrada(f"idade mal escrita: {texto!r} (use 8a4m, 7m, 20d ou 8,5)")
    a, me, d = (int(g or 0) for g in m.groups())
    return a * DIAS_ANO + me * DIAS_MES + d


def ler_sexo(texto: str | None) -> str | None:
    if texto is None:
        return None
    s = str(texto).strip().lower()
    if s in ("m", "masc", "masculino", "menino"):
        return "M"
    if s in ("f", "fem", "feminino", "menina"):
        return "F"
    raise ErroEntrada(f"sexo inválido: {texto!r} (use M ou F)")


def fmt_idade(dias: float) -> str:
    anos = int(dias // DIAS_ANO)
    meses = int((dias - anos * DIAS_ANO) // DIAS_MES)
    if anos == 0 and meses == 0:
        return f"{int(round(dias))} dias"
    partes = []
    if anos:
        partes.append(f"{anos} ano" + ("s" if anos > 1 else ""))
    if meses:
        partes.append(f"{meses} " + ("meses" if meses > 1 else "mês"))
    return " e ".join(partes)


def br(v: float, casas: int = 1) -> str:
    return f"{v:.{casas}f}".replace(".", ",")


def fmt_p(p: float) -> str:
    return (f"{p:.1f}".rstrip("0").rstrip(".")).replace(".", ",")


# --------------------------------------------------------------------------
# Tabelas transcritas
# --------------------------------------------------------------------------

# Obrycki Ł et al. Pediatr Nephrol 2022;37:1075-1085, doi:10.1007/s00467-021-05303-5
# (CC BY 4.0), Tabela 2 "Kidney length percentiles by age". Linha "0–1" = anos
# completos 0, ..., "18–19" = 18. Comprimento máximo polo a polo, em mm, vale
# para cada rim (diferença direita-esquerda de 1 mm, sem relevância clínica
# segundo os autores).
CENTIS_OBRYCKI = (2.5, 10, 25, 50, 75, 90, 97.5)
OBRYCKI2022_IDADE = {  # anos completos -> sexo -> centis acima, em mm
    0: {'M': (51.6, 53.6, 56.8, 60.1, 63.3, 67.4, 70.1), 'F': (47.4, 49.7, 53.4, 57.3, 62.3, 66.9, 69.5)},
    1: {'M': (56.3, 58.7, 62.3, 66.0, 69.2, 73.1, 75.6), 'F': (53.5, 56.3, 60.3, 64.0, 68.8, 73.1, 75.5)},
    2: {'M': (60.2, 62.9, 66.9, 70.7, 74.1, 77.9, 80.3), 'F': (58.6, 61.6, 65.7, 69.4, 74.0, 78.1, 80.4)},
    3: {'M': (63.7, 66.6, 70.8, 74.7, 78.5, 82.3, 84.6), 'F': (62.9, 66.0, 70.2, 73.9, 78.4, 82.5, 84.7)},
    4: {'M': (67.0, 70.1, 74.4, 78.4, 82.6, 86.5, 88.9), 'F': (66.8, 69.9, 74.1, 77.8, 82.2, 86.5, 88.9)},
    5: {'M': (69.8, 72.9, 77.4, 81.4, 86.0, 90.2, 92.8), 'F': (69.9, 72.8, 76.9, 80.8, 85.4, 89.9, 92.5)},
    6: {'M': (72.1, 75.1, 79.6, 83.7, 88.6, 93.1, 96.0), 'F': (72.3, 74.9, 79.0, 83.1, 87.8, 92.6, 95.5)},
    7: {'M': (74.2, 77.1, 81.6, 85.8, 90.8, 95.8, 99.0), 'F': (74.4, 76.8, 80.8, 85.2, 90.2, 95.3, 98.3)},
    8: {'M': (76.4, 79.1, 83.5, 87.9, 93.0, 98.4, 101.9), 'F': (76.6, 78.8, 82.9, 87.4, 92.8, 98.0, 101.1)},
    9: {'M': (79.0, 81.5, 85.9, 90.4, 95.6, 101.4, 105.2), 'F': (79.1, 81.3, 85.4, 90.3, 95.8, 101.1, 104.2)},
    10: {'M': (81.9, 84.4, 88.6, 93.2, 98.5, 104.6, 108.6), 'F': (81.9, 84.2, 88.4, 93.4, 99.0, 104.3, 107.2)},
    11: {'M': (84.8, 87.4, 91.5, 96.1, 101.5, 107.7, 111.6), 'F': (84.5, 87.0, 91.3, 96.3, 101.8, 106.9, 109.7)},
    12: {'M': (87.7, 90.4, 94.5, 99.3, 104.6, 110.7, 114.5), 'F': (87.0, 89.7, 94.0, 98.9, 104.3, 109.1, 111.9)},
    13: {'M': (90.8, 93.6, 97.8, 102.8, 108.0, 113.9, 117.5), 'F': (89.5, 92.3, 96.6, 101.3, 106.4, 111.2, 114.0)},
    14: {'M': (93.6, 96.4, 100.8, 105.9, 111.0, 116.7, 120.1), 'F': (91.4, 94.2, 98.4, 103.0, 108.0, 112.9, 115.8)},
    15: {'M': (95.7, 98.5, 103.1, 108.3, 113.5, 118.9, 122.2), 'F': (92.7, 95.4, 99.4, 104.0, 109.0, 114.2, 117.3)},
    16: {'M': (97.5, 100.3, 105.0, 110.4, 115.7, 121.0, 124.1), 'F': (93.6, 96.0, 99.9, 104.6, 109.8, 115.4, 118.6)},
    17: {'M': (99.2, 101.9, 106.6, 112.2, 117.9, 122.9, 125.9), 'F': (94.3, 96.4, 100.1, 105.0, 110.5, 116.4, 119.8)},
    18: {'M': (100.9, 103.5, 108.3, 114.2, 120.2, 125.0, 127.9), 'F': (94.8, 96.6, 100.0, 105.2, 111.4, 117.5, 121.0)},
}

# Waelti S et al. BMC Pediatr 2021;21:276, doi:10.1186/s12887-021-02756-3 (CC BY 4.0).
# Tabela 1 (lobo hepático direito, diâmetro craniocaudal na linha
# hemiclavicular) e Tabela 4 (baço, comprimento no hilo). Grupos por idade em
# dias: o primeiro vai de 0 a 1 mês; os demais são "> limite anterior até
# limite". Tabela única para os dois sexos (o baço das meninas é 0,24 cm menor
# em média; os autores julgaram irrelevante e não separaram).
# Campos: (grupo no artigo, limite superior em meses, n, média, DP, P5, P95), cm.
WAELTI2021_FIGADO = [
    ('0–1 mo*', 1, 22, 6.2, 0.95, 5.2, 8),
    ('> 1–6 mo', 6, 49, 6.8, 0.92, 5.2, 8.3),
    ('> 6–12 mo', 12, 45, 7.9, 1.34, 5.4, 10.0),
    ('> 1–2 yr', 24, 54, 8.4, 1.27, 6.2, 10.3),
    ('> 2–3 yr', 36, 33, 8.8, 1.16, 7.1, 10.8),
    ('> 3–4 yr', 48, 30, 9.6, 0.90, 8.3, 11.0),
    ('> 4–5 yr', 60, 34, 9.9, 0.85, 8.8, 11.2),
    ('> 5–6 yr', 72, 53, 10.5, 1.13, 8.9, 12.1),
    ('> 6–7 yr', 84, 39, 10.9, 1.17, 9.2, 13.0),
    ('> 7–8 yr', 96, 45, 11.0, 1.24, 9.2, 12.7),
    ('> 8–9 yr', 108, 46, 12.0, 1.40, 9.9, 14.8),
    ('> 9–10 yr', 120, 34, 12.0, 1.34, 10.2, 13.6),
    ('> 10–11 yr', 132, 42, 12.2, 1.10, 10.5, 13.7),
    ('> 11–12 yr', 144, 35, 12.2, 1.47, 10.2, 14.3),
    ('> 12–13 yr', 156, 41, 12.5, 1.59, 10.5, 14.8),
    ('> 13–14 yr', 168, 32, 13.5, 1.21, 11.9, 15.6),
    ('> 14–15 yr', 180, 40, 13.7, 1.32, 11.6, 15.8),
    ('> 15–16 yr', 192, 28, 13.4, 1.95, 9.4, 15.9),
    ('> 16–18 yr', 216, 34, 14.3, 1.36, 12.2, 16.4),
]
WAELTI2021_BACO = [
    ('0–1 mo', 1, 22, 4.8, 0.6, 4.1, 6),
    ('> 1–6 mo', 6, 49, 5.7, 0.9, 4.4, 6.8),
    ('> 6–12 mo', 12, 45, 6.2, 0.8, 5.2, 7.7),
    ('> 1–2 yr', 24, 54, 6.6, 0.8, 5.5, 8.2),
    ('> 2–3 yr', 36, 33, 7.4, 1.0, 6.0, 8.9),
    ('> 3–4 yr', 48, 30, 7.5, 0.8, 6.4, 8.7),
    ('> 4–5 yr', 60, 34, 8.1, 0.9, 6.9, 9.3),
    ('> 5–6 yr', 72, 53, 8.2, 0.9, 6.7, 9.6),
    ('> 6–7 yr', 84, 39, 8.4, 0.8, 7.4, 9.6),
    ('> 7–8 yr', 96, 45, 8.7, 1.2, 6.8, 10.3),
    ('> 8–9 yr', 108, 46, 9.2, 0.9, 7.9, 10.5),
    ('> 9–10 yr', 120, 34, 9.4, 1.1, 8.0, 11.6),
    ('> 10–11 yr', 132, 42, 9.8, 1.2, 8.3, 12.0),
    ('> 11–12 yr', 144, 35, 9.9, 1.4, 7.8, 11.7),
    ('> 12–13 yr', 156, 41, 10.2, 1.1, 8.8, 12.0),
    ('> 13–14 yr', 168, 32, 10.2, 1.3, 8.2, 12.3),
    ('> 14–15 yr', 180, 40, 10.5, 1.1, 8.8, 12.2),
    ('> 15–16 yr', 192, 28, 10.5, 1.2, 8.7, 12.2),
    ('> 16–18 yr', 216, 34, 10.9, 1.4, 8.8, 13.4),
]

# Liu C et al. Front Pediatr 2021;9:648711, doi:10.3389/fped.2021.648711 (CC BY).
# Tabela 3 e resumo: z = [log10(C × L × A × 0,71) − (−0,3524 − 0,01759x +
# 0,009417x² − 0,0001840x³)] / (0,1059 + 0,01434x − 0,0005324x²), x = idade em
# anos, 0 a 18 anos, 1.664 meninos chineses, volume pela fórmula de Lambert (0,71).
LIU2021_MEDIA = (-0.3524, -0.01759, 0.009417, -0.0001840)
LIU2021_DP = (0.1059, 0.01434, -0.0005324)

# ICCS: Austin PF et al. Neurourol Urodyn 2016;35:471-481, doi:10.1002/nau.22751.
# Capacidade vesical esperada = 30 × (idade em anos + 1) ml, de 4 a 12 anos.
# Resíduo pós-miccional elevado (P95 de 1.128 crianças, medida única):
# 4–6 anos > 30 ml ou > 21% da capacidade vesical; 7–12 anos > 20 ml ou > 15%.
# Capacidade vesical = volume urinado + resíduo (≈ volume pré-miccional).
# Medida válida com volume pré-miccional entre 50% e 115% da capacidade esperada.
ICCS_RESIDUO = ((4, 6, 30.0, 21.0), (7, 12, 20.0, 15.0))

FATOR_VOLUME_LAUDO = 0.52   # elipsoide, o mesmo das máscaras do us.yml
FATOR_VOLUME_LIU = 0.71     # Lambert, o da curva de Liu 2021


# --------------------------------------------------------------------------
# Curvas
# --------------------------------------------------------------------------

@dataclass
class Resultado:
    tipo: str                         # "percentil", "faixa" ou "referencia"
    percentil: float | None = None
    z: float | None = None
    faixa: str | None = None          # "<P2,5", ">P97,5", "P5–P95", "<P5", ">P95"
    direcao: int = 0                  # −1 reduzido, 0 normal, +1 aumentado
    limites: dict = field(default_factory=dict)
    esperado: float | None = None
    grupo: str | None = None


@dataclass
class Curva:
    id: str
    medida: str
    unidade: str
    idade_min_dias: float
    idade_max_dias: float          # exclusivo
    fonte: str
    onde: str
    precisa_sexo: bool
    ressalva: str
    calcular: object               # (idade_dias, sexo, valor) -> Resultado


def _tabela_centis(centis, valores, x, corte_baixo, corte_alto) -> Resultado:
    """Percentil por interpolação linear do escore z entre os centis
    publicados (o valor entre dois centis vizinhos recebe z proporcional).
    Fora do centil extremo não há extrapolação: devolve só '<P2,5'/'>P97,5'."""
    zs = [inv_phi(c / 100) for c in centis]
    lim = {f"P{fmt_p(c)}": v for c, v in zip(centis, valores)}
    if x < valores[0]:
        return Resultado("percentil", faixa=f"<P{fmt_p(centis[0])}", direcao=-1,
                         limites=lim, esperado=valores[centis.index(50)])
    if x > valores[-1]:
        return Resultado("percentil", faixa=f">P{fmt_p(centis[-1])}", direcao=+1,
                         limites=lim, esperado=valores[centis.index(50)])
    for (va, za), (vb, zb) in zip(zip(valores, zs), zip(valores[1:], zs[1:])):
        if va <= x <= vb:
            z = za if vb == va else za + (zb - za) * (x - va) / (vb - va)
            break
    p = 100 * phi(z)
    d = -1 if p < corte_baixo else (+1 if p > corte_alto else 0)
    return Resultado("percentil", percentil=p, z=z, direcao=d, limites=lim,
                     esperado=valores[centis.index(50)])


def _rim_obrycki(dias, sexo, x_cm):
    ano = int(dias // DIAS_ANO)
    vals = list(OBRYCKI2022_IDADE[ano][sexo])               # mm, como na tabela
    r = _tabela_centis(CENTIS_OBRYCKI, vals, round(x_cm * 10, 6), 2.5, 97.5)
    r.limites = {k: v / 10 for k, v in r.limites.items()}
    r.esperado = r.esperado / 10
    r.grupo = f"{ano}–{ano + 1} anos, sexo {sexo}"
    return r


def _faixa_waelti(tabela):
    def f(dias, sexo, x):
        meses = dias / DIAS_MES
        for grupo, sup, n, media, dp, p5, p95 in tabela:
            if meses <= sup:
                break
        lim = {"P5": p5, "P95": p95}
        if x < p5:
            fx, d = "<P5", -1
        elif x > p95:
            fx, d = ">P95", +1
        else:
            fx, d = "P5–P95", 0
        return Resultado("faixa", faixa=fx, direcao=d, limites=lim, esperado=media,
                         grupo=grupo.replace("*", "").replace("mo", "meses").replace("yr", "anos"))
    return f


def _testiculo_liu(dias, sexo, vol_071):
    x = dias / DIAS_ANO
    a0, a1, a2, a3 = LIU2021_MEDIA
    b0, b1, b2 = LIU2021_DP
    mu = a0 + a1 * x + a2 * x ** 2 + a3 * x ** 3
    dp = b0 + b1 * x + b2 * x ** 2
    z = (math.log10(vol_071) - mu) / dp
    p = 100 * phi(z)
    d = -1 if p < 2.5 else (+1 if p > 97.5 else 0)
    # limites expressos no volume do laudo (0,52), para comparação direta
    k = FATOR_VOLUME_LAUDO / FATOR_VOLUME_LIU
    lim = {"P2,5": k * 10 ** (mu - 1.959964 * dp), "P50": k * 10 ** mu,
           "P97,5": k * 10 ** (mu + 1.959964 * dp)}
    return Resultado("percentil", percentil=p, z=z, direcao=d, limites=lim, esperado=k * 10 ** mu)


CURVAS: dict[str, Curva] = {}


def _reg(c: Curva):
    CURVAS[f"{c.medida}:{c.id}"] = c


_reg(Curva("obrycki2022", "rim", "cm", 0, 19 * DIAS_ANO,
           "Obrycki 2022, Pediatr Nephrol 37:1075", "Tabela 2 (P2,5–P97,5 por ano e sexo)",
           True, "tabela por ano completo de idade (sem interpolar entre anos); percentil "
           "intermediário por interpolação do escore z entre os centis publicados",
           _rim_obrycki))
_reg(Curva("waelti2021", "figado", "cm", 0, 18 * DIAS_ANO + 1,
           "Waelti 2021, BMC Pediatr 21:276", "Tabela 1 (P5 e P95 por grupo etário)",
           False, "só faixa P5–P95, sem percentil intermediário; lobo direito, eixo "
           "craniocaudal na linha hemiclavicular", _faixa_waelti(WAELTI2021_FIGADO)))
_reg(Curva("waelti2021", "baco", "cm", 0, 18 * DIAS_ANO + 1,
           "Waelti 2021, BMC Pediatr 21:276", "Tabela 4 (P5 e P95 por grupo etário)",
           False, "só faixa P5–P95, sem percentil intermediário; tabela única para os dois sexos",
           _faixa_waelti(WAELTI2021_BACO)))
_reg(Curva("liu2021", "testiculo", "cm³", 0, 18 * DIAS_ANO + 1,
           "Liu 2021, Front Pediatr 9:648711", "Tabela 3 e resumo (equação do escore z)",
           False, "volume da curva pela fórmula de Lambert (0,71), calculado dos três eixos; "
           "o laudo mostra o volume pelo elipsoide (0,52); percentil por idade não "
           "substitui o estadiamento puberal; NÃO RECOMENDADA: a equação desloca a média "
           "da própria Tabela 1 do artigo entre P27 e P79 depois dos 6 anos", _testiculo_liu))

PADRAO = {"rim": "obrycki2022", "figado": "waelti2021", "baco": "waelti2021",
          "testiculo": "joustra2015"}
# Joustra 2015 é o padrão escolhido para o testículo, mas depende do PDF e do
# suplemento (LMS). Liu 2021 fica só por escolha explícita: a equação se afasta
# da própria Tabela 1 do artigo depois dos 6 anos (RELATORIO.md).
PENDENTES = {"testiculo:joustra2015": "PDF e suplemento de Joustra 2015 ainda não recebidos; "
                                      "Liu 2021 existe com --curva testiculo=liu2021, mas não é "
                                      "recomendada (ver RELATORIO.md)",
             "rim:obrycki2023": "PDF de Obrycki 2023 ainda não recebido"}

PLAUSIVEL = {  # (mínimo, máximo) na unidade de entrada, para aviso de unidade
    "rim": (2.5, 15.0), "figado": (3.0, 22.0), "baco": (2.5, 20.0),
    "testiculo": (0.2, 6.5), "bexiga": (1.0, 1500.0),
}
NOMES = {"rim_d": "Rim direito", "rim_e": "Rim esquerdo", "figado": "Lobo hepático direito",
         "baco": "Baço", "testiculo_d": "Testículo direito", "testiculo_e": "Testículo esquerdo"}


def _curva(medida, escolha):
    cid = escolha or PADRAO[medida]
    chave = f"{medida}:{cid}"
    if chave in PENDENTES:
        raise ErroEntrada(f"curva {chave} indisponível: {PENDENTES[chave]}")
    if chave not in CURVAS:
        opc = ", ".join(k.split(":")[1] for k in CURVAS if k.startswith(medida + ":"))
        raise ErroEntrada(f"curva desconhecida {chave!r}; disponíveis: {opc}")
    return CURVAS[chave]


def _aviso_unidade(medida, v):
    lo, hi = PLAUSIVEL[medida]
    if lo <= v <= hi:
        return None
    if medida != "bexiga" and lo <= v / 10 <= hi:
        return f"valor {br(v)} fora do plausível em cm; provavelmente digitado em mm ({br(v / 10)} cm?)"
    return f"valor {br(v)} fora da faixa plausível ({br(lo)}–{br(hi)})"


def ler_eixos(texto: str) -> tuple[float, float, float]:
    partes = re.split(r"\s*[x×X*]\s*", str(texto).strip())
    if len(partes) != 3:
        raise ErroEntrada(f"testículo espera três eixos em cm, ex.: 3,8x2,4x2,0 (recebido {texto!r})")
    return tuple(ler_numero(p) for p in partes)


def avaliar(medida: str, dias: float, sexo: str | None, valor: float, escolha: str | None = None) -> dict:
    """Avalia um valor já na unidade da curva (cm; testículo: volume 0,71 em cm³)."""
    c = _curva(medida, escolha)
    if not (c.idade_min_dias <= dias < c.idade_max_dias):
        raise ErroEntrada(f"idade {fmt_idade(dias)} fora da faixa da curva {c.id} "
                          f"({fmt_idade(c.idade_min_dias) if c.idade_min_dias else '0'} a "
                          f"{fmt_idade(c.idade_max_dias)}); sem extrapolação")
    if c.precisa_sexo and sexo is None:
        raise ErroEntrada(f"a curva {c.id} de {medida} depende do sexo: informe --sexo")
    r = c.calcular(dias, sexo, valor)
    return {"curva": c.id, "fonte": c.fonte, "onde": c.onde, "ressalva": c.ressalva,
            "tipo": r.tipo, "percentil": r.percentil, "z": r.z, "faixa": r.faixa,
            "direcao": r.direcao, "limites": r.limites, "esperado": r.esperado, "grupo": r.grupo}


def avaliar_bexiga(dias: float, pre: float | None, pos: float | None) -> dict:
    anos = dias / DIAS_ANO
    if not (4 <= anos < 13):
        raise ErroEntrada(f"bexiga: a referência ICCS vale de 4 a 12 anos (idade {fmt_idade(dias)})")
    ano = int(anos)
    esperada = 30 * (ano + 1)
    out = {"curva": "iccs2016", "fonte": "ICCS, Austin 2016, Neurourol Urodyn 35:471",
           "capacidade_esperada_ml": esperada, "avisos": []}
    if pre is not None:
        frac = 100 * pre / esperada
        out["pre_ml"] = pre
        out["pre_pct_esperada"] = frac
        if frac < 50 or frac > 115:
            out["avisos"].append(f"volume pré-miccional = {frac:.0f}% da capacidade esperada; "
                                 "a ICCS só valida o resíduo com repleção entre 50% e 115%")
    if pos is not None:
        lim_ml, lim_pct = next((ml, pc) for a, b, ml, pc in ICCS_RESIDUO if a <= ano <= b)
        out["pos_ml"] = pos
        out["limite_ml"] = lim_ml
        out["limite_pct"] = lim_pct
        acima = pos > lim_ml
        if pre is not None and pre > 0:
            pct = 100 * pos / pre
            out["pos_pct_capacidade"] = pct
            acima = acima or pct > lim_pct
        else:
            out["avisos"].append("sem volume pré-miccional: resíduo avaliado só em ml")
        out["direcao"] = 1 if acima else 0
    return out


# --------------------------------------------------------------------------
# Cálculo e texto
# --------------------------------------------------------------------------

def _ordem(r: dict) -> str:
    if r["percentil"] is not None:
        p = r["percentil"]
        return "P" + (f"{p:.0f}" if 1 <= p <= 99 else fmt_p(round(p, 1)))
    return r["faixa"]


def calcular(idade: str, sexo: str | None = None, medidas: dict | None = None,
             curvas: dict | None = None) -> dict:
    dias = ler_idade(idade)
    sexo = ler_sexo(sexo)
    medidas = medidas or {}
    curvas = curvas or {}
    saida = {"idade": fmt_idade(dias), "idade_dias": round(dias, 1), "sexo": sexo,
             "resultados": [], "bexiga": None, "erros": []}
    for chave in ("rim_d", "rim_e", "figado", "baco", "testiculo_d", "testiculo_e"):
        if medidas.get(chave) in (None, ""):
            continue
        medida = chave.split("_")[0]
        try:
            item = {"medida": chave, "nome": NOMES[chave], "avisos": []}
            if medida == "testiculo":
                eixos = ler_eixos(medidas[chave])
                for e in eixos:
                    av = _aviso_unidade("testiculo", e)
                    if av:
                        raise ErroEntrada(av)
                prod = eixos[0] * eixos[1] * eixos[2]
                item.update(valor=round(prod * FATOR_VOLUME_LAUDO, 2), unidade="cm³", eixos=eixos,
                            volume_curva=round(prod * FATOR_VOLUME_LIU, 2))
                if sexo == "F":
                    raise ErroEntrada("testículo informado com sexo feminino")
                item.update(avaliar(medida, dias, sexo, prod * FATOR_VOLUME_LIU, curvas.get(medida)))
            else:
                v = ler_numero(medidas[chave])
                av = _aviso_unidade(medida, v)
                if av:
                    raise ErroEntrada(av)
                item.update(valor=v, unidade="cm")
                item.update(avaliar(medida, dias, sexo, v, curvas.get(medida)))
            item["ordem"] = _ordem(item)
            saida["resultados"].append(item)
        except ErroEntrada as e:
            saida["erros"].append({"medida": chave, "erro": str(e)})
    pre, pos = medidas.get("bexiga_pre"), medidas.get("bexiga_pos")
    if pre not in (None, "") or pos not in (None, ""):
        try:
            pre_v = ler_numero(pre) if pre not in (None, "") else None
            pos_v = ler_numero(pos) if pos not in (None, "") else None
            saida["bexiga"] = avaliar_bexiga(dias, pre_v, pos_v)
        except ErroEntrada as e:
            saida["erros"].append({"medida": "bexiga", "erro": str(e)})
    saida["laudo"] = laudo(saida)
    return saida


NOTA_ESTATURA = ("Nota: a referência de normalidade utilizada para o comprimento {orgao} "
                 "considera a idade, sem ajuste para a estatura. Em crianças com estatura muito "
                 "abaixo ou acima do esperado para a idade, a medida pode ficar fora dessa faixa "
                 "sem corresponder a alteração do órgão.")


def _posicao(r: dict) -> str:
    """Trecho após a medida: percentil ou posição em relação à faixa."""
    if r["tipo"] == "percentil":
        if r["percentil"] is None:
            lado = "abaixo" if r["direcao"] < 0 else "acima"
            corte = r["faixa"][2:]
            return f"{lado} do percentil {corte} para a idade"
        p = r["percentil"]
        num = f"{p:.0f}" if 1 <= p <= 99 else ("menor que 1" if p < 1 else "maior que 99")
        return f"no percentil {num} para a idade"
    if r["direcao"] < 0:
        return "abaixo do percentil 5 para a idade"
    if r["direcao"] > 0:
        return "acima do percentil 95 para a idade"
    return "dentro da faixa normal para a idade"


def laudo(saida: dict) -> dict:
    """Frases de Análise e Conclusão, uma linha por estrutura."""
    analise, conclusao, nota_orgaos = [], [], []
    res = {r["medida"]: r for r in saida["resultados"]}
    for lado in ("d", "e"):
        r = res.get(f"rim_{lado}")
        if r:
            analise.append(f"{r['nome']} medindo {br(r['valor'])} cm no eixo bipolar, {_posicao(r)}.")
    rins = [res[k] for k in ("rim_d", "rim_e") if k in res and res[k]["direcao"]]
    if rins:
        nota_orgaos.append("renal")
        if len(rins) == 2 and rins[0]["direcao"] == rins[1]["direcao"]:
            conclusao.append("Rins de dimensões " + ("reduzidas" if rins[0]["direcao"] < 0 else "aumentadas")
                             + " para a idade.")
        else:
            for r in rins:
                conclusao.append(f"{r['nome']} de dimensões "
                                 + ("reduzidas" if r["direcao"] < 0 else "aumentadas") + " para a idade.")
    r = res.get("figado")
    if r:
        analise.append(f"Lobo hepático direito medindo {br(r['valor'])} cm no eixo craniocaudal, {_posicao(r)}.")
        if r["direcao"]:
            nota_orgaos.append("hepático")
            conclusao.append("Hepatomegalia." if r["direcao"] > 0
                             else "Fígado de dimensões reduzidas para a idade.")
    r = res.get("baco")
    if r:
        analise.append(f"Baço medindo {br(r['valor'])} cm no eixo longitudinal, {_posicao(r)}.")
        if r["direcao"]:
            conclusao.append("Esplenomegalia." if r["direcao"] > 0
                             else "Baço de dimensões reduzidas para a idade.")
    for lado in ("d", "e"):
        r = res.get(f"testiculo_{lado}")
        if r:
            c, l, a = (br(e) for e in r["eixos"])
            analise.append(f"{r['nome']} medindo {c} x {l} x {a} cm, com volume estimado de "
                           f"{br(r['valor'], 2)} cm³, {_posicao(r)}.")
    tes = [res[k] for k in ("testiculo_d", "testiculo_e") if k in res and res[k]["direcao"]]
    if len(tes) == 2 and tes[0]["direcao"] == tes[1]["direcao"]:
        conclusao.append("Testículos de volume " + ("reduzido" if tes[0]["direcao"] < 0 else "aumentado")
                         + " para a idade.")
    else:
        for r in tes:
            conclusao.append(f"{r['nome']} de volume "
                             + ("reduzido" if r["direcao"] < 0 else "aumentado") + " para a idade.")
    b = saida.get("bexiga")
    if b:
        if b.get("pre_ml") is not None:
            analise.append(f"Volume vesical pré-miccional de {b['pre_ml']:.0f} ml.")
        if b.get("pos_ml") is not None:
            pct = f" ({b['pos_pct_capacidade']:.0f}% da capacidade vesical)" if "pos_pct_capacidade" in b else ""
            estado = "acima do limite para a idade" if b["direcao"] else "dentro do limite para a idade"
            analise.append(f"Resíduo pós-miccional de {b['pos_ml']:.0f} ml{pct}, {estado}.")
            if b["direcao"]:
                conclusao.append("Resíduo pós-miccional aumentado para a idade.")
    nota = None
    if nota_orgaos:
        nota = NOTA_ESTATURA.format(orgao=" e ".join(nota_orgaos))
    return {"analise": analise, "conclusao": conclusao, "nota": nota}


def texto(saida: dict, com_laudo: bool = True) -> str:
    sx = f", sexo {saida['sexo']}" if saida["sexo"] else ""
    linhas = [f"Idade {saida['idade']}{sx}"]
    for r in saida["resultados"]:
        v = br(r["valor"], 2 if r["unidade"] == "cm³" else 1) + " " + r["unidade"]
        z = f" (z {r['z']:+.2f})".replace(".", ",") if r["z"] is not None else ""
        lim = ", ".join(f"{k} {br(val, 2 if r['unidade'] == 'cm³' else 1)}" for k, val in r["limites"].items())
        alt = {-1: " ALTERADO (reduzido)", 1: " ALTERADO (aumentado)"}.get(r["direcao"], "")
        grupo = f"; grupo {r['grupo']}" if r.get("grupo") else ""
        linhas.append(f"{r['nome']}: {v} = {r['ordem']}{z} [{r['curva']}; {lim}{grupo}]{alt}")
        if r["medida"].startswith("testiculo"):
            linhas.append(f"  volume da curva (0,71): {br(r['volume_curva'], 2)} cm³")
    b = saida.get("bexiga")
    if b:
        linhas.append(f"Bexiga: capacidade esperada {b['capacidade_esperada_ml']} ml [iccs2016]")
        if b.get("pos_ml") is not None:
            linhas.append(f"  resíduo {b['pos_ml']:g} ml; limite > {b['limite_ml']:g} ml ou > {b['limite_pct']:g}%"
                          + (" ALTERADO" if b["direcao"] else ""))
        for a in b["avisos"]:
            linhas.append(f"  AVISO: {a}")
    for e in saida["erros"]:
        linhas.append(f"ERRO {e['medida']}: {e['erro']}")
    if com_laudo and (saida["laudo"]["analise"]):
        lz = saida["laudo"]
        linhas += ["", "Análise:"] + lz["analise"]
        linhas += ["", "Conclusão:"] + (lz["conclusao"] or ["(sem alteração de dimensões para a idade)"])
        if lz["nota"]:
            linhas += ["", lz["nota"]]
    return "\n".join(linhas)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--idade", help="ex.: 8a4m, 7m, 20d, 8,5")
    ap.add_argument("--sexo", help="M ou F")
    ap.add_argument("--rim-d", help="comprimento do rim direito (cm)")
    ap.add_argument("--rim-e", help="comprimento do rim esquerdo (cm)")
    ap.add_argument("--figado", help="lobo hepático direito, eixo craniocaudal (cm)")
    ap.add_argument("--baco", help="comprimento do baço (cm)")
    ap.add_argument("--testiculo-d", help="três eixos em cm, ex.: 3,8x2,4x2,0")
    ap.add_argument("--testiculo-e", help="três eixos em cm")
    ap.add_argument("--bexiga-pre", help="volume vesical pré-miccional (ml)")
    ap.add_argument("--bexiga-pos", help="resíduo pós-miccional (ml)")
    ap.add_argument("--curva", action="append", default=[], help="medida=curva, ex.: testiculo=liu2021")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    ap.add_argument("--sem-laudo", action="store_true", help="omite as frases de Análise/Conclusão")
    ap.add_argument("--listar-curvas", action="store_true")
    a = ap.parse_args(argv)
    if a.listar_curvas:
        for k, c in sorted(CURVAS.items()):
            pad = " (padrão)" if PADRAO.get(c.medida) == c.id else ""
            print(f"{k}{pad}\t{c.unidade}\t{c.fonte}; {c.onde}")
        for k, motivo in sorted(PENDENTES.items()):
            print(f"{k}\tpendente: {motivo}")
        return 0
    if not a.idade:
        ap.error("--idade é obrigatório")
    curvas = {}
    for s in a.curva:
        if "=" not in s:
            ap.error(f"--curva espera medida=curva: {s!r}")
        k, v = s.split("=", 1)
        curvas[k.strip()] = v.strip()
    medidas = {"rim_d": a.rim_d, "rim_e": a.rim_e, "figado": a.figado, "baco": a.baco,
               "testiculo_d": a.testiculo_d, "testiculo_e": a.testiculo_e,
               "bexiga_pre": a.bexiga_pre, "bexiga_pos": a.bexiga_pos}
    try:
        saida = calcular(a.idade, a.sexo, medidas, curvas)
    except ErroEntrada as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    print(json.dumps(saida, ensure_ascii=False, indent=2) if a.json else texto(saida, not a.sem_laudo))
    return 1 if saida["erros"] else 0


if __name__ == "__main__":
    sys.exit(main())
