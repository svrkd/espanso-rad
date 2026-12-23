#!/usr/bin/env python3
"""Percentis obstétricos por idade gestacional (só biblioteca padrão).

Cada curva foi implementada a partir do artigo original (equação ou tabela
transcrita do PDF). Nenhum coeficiente vem de código de site ou de memória.
Fontes, unidades e faixas de IG ficam no dicionário CURVAS e em FONTES.md.

Uso:
    python3 percentis.py --ig 38s0d --cc 35,3 --ca 33 --cf 7,2 --dbp 9,3
    python3 percentis.py --ig 39s4d --ip-au 0,84 --ip-acm 1,24 --json
    python3 percentis.py --ig 22s0d --umero 36 --cisterna 6 --curva cisterna=snijders1994

Saída: valor, escore z, percentil, curva usada e alertas. --json para JSON.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import dataclass, field
from typing import Callable

# --------------------------------------------------------------------------
# Utilidades numéricas
# --------------------------------------------------------------------------

def phi(z: float) -> float:
    """Função de distribuição acumulada da normal padrão."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


Z95 = 1.6448536269514722  # quantil 95% da normal padrão


class ErroIG(ValueError):
    """IG fora da faixa da curva ou mal escrita."""


class ErroEntrada(ValueError):
    """Valor de medida inválido."""


def ler_numero(texto: str) -> float:
    """Aceita vírgula ou ponto decimal; ignora separador de milhar com ponto
    só quando houver vírgula decimal (ex.: '3.530' sem vírgula = 3530 g é
    ambíguo, então '3.530' é lido como 3530 apenas se tiver exatamente 3
    dígitos após o ponto e nenhuma vírgula)."""
    s = str(texto).strip().replace(" ", "")
    if not s:
        raise ErroEntrada("valor vazio")
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError as exc:
        raise ErroEntrada(f"valor não numérico: {texto!r}") from exc


def ler_ig(texto: str) -> tuple[int, int]:
    """'38s0d', '38+0', '38 0', '38s', '38' -> (semanas, dias)."""
    s = str(texto).strip().lower().replace(" ", "")
    m = re.fullmatch(r"(\d{1,2})(?:s|sem|w|\+)?(?:(\d)(?:d)?)?", s)
    if not m:
        raise ErroIG(f"IG mal escrita: {texto!r} (use 38s4d ou 38+4)")
    sem, dias = int(m.group(1)), int(m.group(2) or 0)
    if dias > 6:
        raise ErroIG(f"dias devem ir de 0 a 6: {texto!r}")
    return sem, dias


# --------------------------------------------------------------------------
# Modelos de distribuição
# --------------------------------------------------------------------------

@dataclass
class Resultado:
    z: float | None = None
    percentil: float | None = None
    faixa: str | None = None        # para tabelas empíricas (ex.: "P5–P50")
    esperado: float | None = None   # mediana/média esperada, na unidade da curva
    limites: dict = field(default_factory=dict)  # P5/P95 etc. na unidade da curva


def normal(media: float, dp: float, x: float) -> Resultado:
    z = (x - media) / dp
    return Resultado(z=z, percentil=100 * phi(z), esperado=media,
                     limites={"P5": media - Z95 * dp, "P95": media + Z95 * dp})


def transformada(mu: float, dp: float, x: float,
                 f: Callable[[float], float], finv: Callable[[float], float]) -> Resultado:
    """f(x) ~ N(mu, dp), f monotônica crescente (log, raiz)."""
    z = (f(x) - mu) / dp
    return Resultado(z=z, percentil=100 * phi(z), esperado=finv(mu),
                     limites={"P5": finv(mu - Z95 * dp), "P95": finv(mu + Z95 * dp)})


def normal_assimetrica(p5: float, p50: float, p95: float, x: float) -> Resultado:
    """Tabela com P5/P50/P95: normal com DP diferente abaixo e acima da
    mediana (DP = distância ao P5 ou ao P95 dividida por 1,645). É a única
    forma de obter percentil intermediário de uma tabela de três centis;
    fica registrada como ressalva da curva."""
    dp = (p50 - p5) / Z95 if x < p50 else (p95 - p50) / Z95
    z = (x - p50) / dp
    return Resultado(z=z, percentil=100 * phi(z), esperado=p50,
                     limites={"P5": p5, "P95": p95})


def faixa_empirica(centis: dict[float, float], x: float, mediana_chave: float = 50) -> Resultado:
    """Tabela empírica sem modelo: devolve só a faixa entre centis vizinhos."""
    pares = sorted(centis.items())
    if x < pares[0][1]:
        faixa = f"<P{fmt_p(pares[0][0])}"
    elif x > pares[-1][1]:
        faixa = f">P{fmt_p(pares[-1][0])}"
    else:
        faixa = None
        for (pa, va), (pb, vb) in zip(pares, pares[1:]):
            if va <= x <= vb:
                faixa = f"P{fmt_p(pa)}–P{fmt_p(pb)}"
                break
        if faixa is None:  # tabela não monotônica naquela semana
            faixa = "indeterminada (centis da tabela não são monotônicos nesta semana)"
    lim = {f"P{fmt_p(k)}": v for k, v in pares}
    return Resultado(faixa=faixa, esperado=centis.get(mediana_chave), limites=lim)


def fmt_p(p: float) -> str:
    return (f"{p:.1f}".rstrip("0").rstrip(".")).replace(".", ",")


# --------------------------------------------------------------------------
# Curvas
# --------------------------------------------------------------------------

@dataclass
class Curva:
    id: str
    medida: str
    unidade: str               # unidade da equação ("mm", "cm", "g", "")
    ig_min: float              # semanas exatas
    ig_max: float
    fonte: str                 # artigo
    onde: str                  # equação/tabela no artigo
    calcular: Callable[[float, float], Resultado]   # (ig_semanas_exatas, valor) -> Resultado
    ressalva: str = ""
    so_referencia: bool = False
    semana_completa: bool = False  # tabela por semana completa (floor)


L10 = math.log10


def _ig21(media_f, dp_f):
    return lambda g, x: normal(media_f(g), dp_f(g), x)


def ln(v):
    return math.log(v)


# Hadlock 1984, Radiology 152:497, Tabela III (rodapé): cm, DP fixo.
def _hadlock84(a, b, c, pot, dp):
    return lambda g, x: normal(a + b * g + c * g ** pot, dp, x)


# Snijders & Nicolaides 1994, UOG 4:34, Tabela 1: f(x) = const + A·IG + B·IG².
def _snij_log(const, a, b, desloc, dp):
    mu = lambda g: const + a * g + b * g * g
    return lambda g, x: transformada(mu(g), dp, x,
                                     lambda v: L10(v + desloc),
                                     lambda t: 10 ** t - desloc)


def _snij_raiz(const, a, b, dp):
    mu = lambda g: const + a * g + b * g * g
    return lambda g, x: transformada(mu(g), dp, x,
                                     lambda v: math.sqrt(v),
                                     lambda t: t * t)


# Chitty & Altman 2002, BJOG 109:919, Apêndice: mm, normal.
def _chitty(media_f, dp_a, dp_b):
    return lambda g, x: normal(media_f(g), dp_a * g + dp_b, x)


# Napolitano 2020, UOG 56:359, Tabela 3: mm.
def _napol_cm(g, x):
    # Média = EXP(...); o DP está na escala log: a Tabela 2E só é reproduzida
    # assim (C3 a 15s = 1,71 mm). Ver teste test_napolitano_cm_tabela.
    mu = 2.098095 - 239.0659 * g ** -2 - 0.0000001547 * g ** 3
    dp = 0.2297936 + 8.1872 * g ** -2
    return transformada(mu, dp, x, math.log, math.exp)


def _napol_pv(g, x):
    media = 4.389214 + 38.10015 / g + 0.0000020063 * g ** 3
    dp = 0.6707227 + 0.034258 * g
    return normal(media, dp, x)


# Hadlock 1991, Radiology 181:129: ln(peso) = 0,578 + 0,332·IG − 0,00354·IG²;
# DP = 12,7% do peso previsto.
def _hadlock91(g, x):
    media = math.exp(0.578 + 0.332 * g - 0.00354 * g * g)
    return normal(media, 0.127 * media, x)


# Arduini & Rizzo 1990, J Perinat Med 18:165, Tabela II/III (P5, P50, P95).
ARDUINI_AU = {  # semana: (P5, P50, P95)
    20: (1.04, 1.54, 2.03), 21: (0.98, 1.47, 1.96), 22: (0.92, 1.41, 1.90),
    23: (0.86, 1.35, 1.85), 24: (0.81, 1.30, 1.79), 25: (0.76, 1.25, 1.74),
    26: (0.71, 1.20, 1.69), 27: (0.67, 1.16, 1.65), 28: (0.63, 1.12, 1.61),
    29: (0.59, 1.08, 1.57), 30: (0.56, 1.05, 1.54), 31: (0.53, 1.02, 1.51),
    32: (0.50, 0.99, 1.48), 33: (0.48, 0.97, 1.46), 34: (0.46, 0.95, 1.44),
    35: (0.44, 0.94, 1.43), 36: (0.43, 0.92, 1.42), 37: (0.42, 0.92, 1.41),
    38: (0.42, 0.91, 1.40), 39: (0.42, 0.91, 1.40), 40: (0.42, 0.91, 1.40),
    41: (0.42, 0.92, 1.41), 42: (0.43, 0.93, 1.42),
}
ARDUINI_ACM = {
    20: (1.36, 1.83, 2.31), 21: (1.40, 1.87, 2.34), 22: (1.44, 1.91, 2.37),
    23: (1.47, 1.93, 2.40), 24: (1.49, 1.96, 2.42), 25: (1.51, 1.97, 2.44),
    26: (1.52, 1.98, 2.45), 27: (1.53, 1.99, 2.45), 28: (1.53, 1.99, 2.46),
    29: (1.53, 1.99, 2.45), 30: (1.52, 1.98, 2.44), 31: (1.51, 1.97, 2.43),
    32: (1.49, 1.95, 2.41), 33: (1.46, 1.93, 2.39), 34: (1.43, 1.90, 2.36),
    35: (1.40, 1.86, 2.32), 36: (1.36, 1.82, 2.28), 37: (1.32, 1.78, 2.24),
    38: (1.27, 1.73, 2.19), 39: (1.21, 1.67, 2.14), 40: (1.15, 1.61, 2.08),
    41: (1.08, 1.55, 2.01), 42: (1.01, 1.48, 1.94),
}
ARDUINI_AU_ACM = {  # razão AU/ACM (inverso da RCP)
    20: (0.24, 0.67, 1.11), 21: (0.23, 0.67, 1.10), 22: (0.22, 0.66, 1.09),
    23: (0.21, 0.65, 1.08), 24: (0.20, 0.64, 1.08), 25: (0.20, 0.63, 1.07),
    26: (0.19, 0.62, 1.06), 27: (0.18, 0.61, 1.05), 28: (0.17, 0.61, 1.04),
    29: (0.16, 0.60, 1.03), 30: (0.15, 0.59, 1.02), 31: (0.15, 0.58, 1.02),
    32: (0.14, 0.57, 1.01), 33: (0.13, 0.56, 1.00), 34: (0.12, 0.56, 0.99),
    35: (0.11, 0.55, 0.98), 36: (0.10, 0.54, 0.97), 37: (0.10, 0.53, 0.96),
    38: (0.09, 0.52, 0.96), 39: (0.08, 0.51, 0.95), 40: (0.07, 0.50, 0.94),
    41: (0.06, 0.50, 0.93), 42: (0.05, 0.49, 0.92),
}


def _interp_semana(tab, g):
    """Linha N da tabela = N semanas exatas; dias interpolados linearmente
    entre N e N+1 (a tabela vem de regressão contínua na IG)."""
    s = int(g)
    f = g - s
    if f == 0 or s + 1 not in tab:
        return tab[s]
    return tuple(a + (b - a) * f for a, b in zip(tab[s], tab[s + 1]))


def _arduini(tab):
    def f(g, x):
        p5, p50, p95 = _interp_semana(tab, g)
        return normal_assimetrica(p5, p50, p95, x)
    return f


def _arduini_rcp(g, x):
    """RCP = ACM/AU. P(RCP < r) = P(AU/ACM > 1/r): percentil = 100 − percentil
    de 1/r na tabela AU/ACM."""
    p5, p50, p95 = _interp_semana(ARDUINI_AU_ACM, g)
    inv = normal_assimetrica(p5, p50, p95, 1.0 / x)
    return Resultado(z=-inv.z, percentil=100 - inv.percentil, esperado=1 / p50,
                     limites={"P5": 1 / p95, "P95": 1 / p5})


# Baschat & Gembruch 2003, UOG 21:124: média por regressão (texto) e DP
# observado por semana (Tabela 1). O artigo não publica DP modelado.
BASCHAT_DP = {  # semana: (DP AU, DP ACM, DP RCP)
    20: (0.26, 0.24, 0.40), 21: (0.18, 0.20, 0.25), 22: (0.17, 0.33, 0.29),
    23: (0.12, 0.16, 0.23), 24: (0.14, 0.21, 0.22), 25: (0.16, 0.41, 0.48),
    26: (0.13, 0.43, 0.55), 27: (0.17, 0.68, 0.61), 28: (0.13, 0.41, 0.52),
    29: (0.19, 0.31, 0.43), 30: (0.23, 0.33, 0.55), 31: (0.13, 0.31, 0.34),
    32: (0.19, 0.19, 0.48), 33: (0.17, 0.38, 0.40), 34: (0.13, 0.27, 0.45),
    35: (0.11, 0.31, 0.34), 36: (0.18, 0.27, 0.46), 37: (0.24, 0.68, 0.66),
    38: (0.16, 0.30, 0.41), 39: (0.17, 0.26, 0.29), 40: (0.16, 0.21, 0.44),
}


def _minimos_quadrados(xs, ys, grau):
    """Ajuste polinomial por mínimos quadrados (eliminação de Gauss)."""
    n = grau + 1
    A = [[sum(x ** (i + j) for x in xs) for j in range(n)] for i in range(n)]
    b = [sum(y * x ** i for x, y in zip(xs, ys)) for i in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            f = A[j][i] / A[i][i]
            for k in range(n):
                A[j][k] -= f * A[i][k]
            b[j] -= f * b[i]
    c = [0.0] * n
    for i in reversed(range(n)):
        c[i] = (b[i] - sum(A[i][k] * c[k] for k in range(i + 1, n))) / A[i][i]
    return c


_SEM_BASCHAT = sorted(BASCHAT_DP)
BASCHAT_DP_QUAD = [  # DP suavizado: parábola ajustada aos DPs semanais da Tabela 1
    _minimos_quadrados(_SEM_BASCHAT, [BASCHAT_DP[w][i] for w in _SEM_BASCHAT], 2) for i in range(3)
]


def _baschat(i, media_f, suavizado=True):
    def f(g, x):
        if suavizado:
            c = BASCHAT_DP_QUAD[i]
            dp = c[0] + c[1] * g + c[2] * g * g
        else:
            dp = BASCHAT_DP[int(g)][i]
        return normal(media_f(g), dp, x)
    return f


# Sonek 2003, UOG 21:152, Tabela 1: P2,5/P5/P50/P95/P97,5 por semana (empírica).
SONEK = {
    11: (1.3, 1.4, 2.3, 3.3, 3.4), 12: (1.7, 1.8, 2.8, 4.2, 4.3),
    13: (2.2, 2.3, 3.1, 4.6, 4.8), 14: (2.2, 2.5, 3.8, 5.3, 5.7),
    15: (2.8, 3.0, 4.3, 5.7, 6.0), 16: (3.2, 3.4, 4.7, 6.2, 6.2),
    17: (3.7, 4.0, 5.3, 6.6, 6.9), 18: (4.0, 4.3, 5.7, 7.0, 7.3),
    19: (4.6, 5.0, 6.3, 7.9, 8.2), 20: (5.0, 5.2, 6.7, 8.3, 8.6),
    21: (5.1, 5.6, 7.1, 9.0, 9.3), 22: (5.6, 5.8, 7.5, 9.3, 10.2),
    23: (6.0, 6.4, 7.9, 9.6, 9.9), 24: (6.6, 6.8, 8.3, 10.0, 10.3),
    25: (6.3, 6.5, 8.5, 10.7, 10.8), 26: (6.8, 7.4, 8.9, 10.9, 11.3),
    27: (7.0, 7.5, 9.2, 11.3, 11.6), 28: (7.2, 7.6, 9.8, 12.1, 13.4),
    29: (7.2, 7.7, 9.8, 11.8, 12.3), 30: (7.3, 7.9, 10.0, 12.6, 13.2),
    31: (7.9, 8.2, 10.4, 12.6, 13.2), 32: (8.1, 8.6, 10.5, 13.6, 13.7),
    33: (8.6, 8.7, 10.8, 12.8, 13.0), 34: (9.0, 9.1, 10.9, 12.8, 13.5),
    35: (7.5, 8.5, 11.0, 14.1, 15.0), 36: (7.3, 7.8, 10.8, 12.8, 13.6),
    37: (8.4, 8.7, 11.4, 14.5, 15.0), 38: (9.2, 9.3, 11.7, 15.7, 16.6),
    39: (9.1, 9.2, 10.9, 14.0, 14.8), 40: (10.3, 10.4, 12.1, 14.5, 14.7),
}


def _sonek(g, x):
    v = SONEK[int(g)]
    return faixa_empirica(dict(zip((2.5, 5, 50, 95, 97.5), v)), x)


def _jeanty(media_f):
    return lambda g, x: Resultado(esperado=media_f(g))



def _inv_phi(p):
    """Inverso da normal padrão (bisseção; precisão 1e-12)."""
    lo, hi = -10.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def tabela_centis(centis: tuple, tab: dict, g: float, x: float) -> Resultado:
    """Tabela com vários centis por semana: interpola na IG (dias) e, entre
    centis vizinhos, linearmente no escore z. Fora do centil extremo da tabela
    devolve só a faixa (não extrapola)."""
    linha = _interp_semana(tab, g)
    zs = [_inv_phi(c / 100) for c in centis]
    lim = {f"P{fmt_p(c)}": v for c, v in zip(centis, linha)}
    i50 = centis.index(50)
    if x < linha[0]:
        return Resultado(faixa=f"<P{fmt_p(centis[0])}", esperado=linha[i50], limites=lim)
    if x > linha[-1]:
        return Resultado(faixa=f">P{fmt_p(centis[-1])}", esperado=linha[i50], limites=lim)
    for j in range(len(linha) - 1):
        a, b = linha[j], linha[j + 1]
        if a <= x <= b:
            z = zs[j] + (zs[j + 1] - zs[j]) * ((x - a) / (b - a) if b > a else 0)
            return Resultado(z=z, percentil=100 * phi(z), esperado=linha[i50], limites=lim)
    raise ErroEntrada("tabela não monotônica")


# Ebbing, Rasmussen & Kiserud 2007, UOG 30:287, Tabelas 3 e 5 (longitudinais,
# 21-39 semanas). Centis: 2,5 5 10 25 50 75 90 95 97,5.
EBBING_CENTIS = (2.5, 5, 10, 25, 50, 75, 90, 95, 97.5)
EBBING_ACM = {
    21: (1.12, 1.18, 1.26, 1.41, 1.60, 1.82, 2.04, 2.19, 2.33),
    22: (1.18, 1.25, 1.33, 1.49, 1.69, 1.92, 2.15, 2.30, 2.45),
    23: (1.24, 1.32, 1.41, 1.57, 1.78, 2.01, 2.25, 2.41, 2.56),
    24: (1.31, 1.38, 1.47, 1.64, 1.86, 2.10, 2.35, 2.52, 2.67),
    25: (1.36, 1.44, 1.54, 1.71, 1.94, 2.19, 2.45, 2.62, 2.78),
    26: (1.42, 1.50, 1.60, 1.78, 2.01, 2.26, 2.53, 2.71, 2.87),
    27: (1.46, 1.55, 1.65, 1.83, 2.06, 2.33, 2.60, 2.78, 2.95),
    28: (1.50, 1.58, 1.69, 1.88, 2.11, 2.38, 2.66, 2.84, 3.01),
    29: (1.53, 1.61, 1.71, 1.91, 2.15, 2.42, 2.70, 2.88, 3.05),
    30: (1.54, 1.62, 1.73, 1.92, 2.16, 2.44, 2.72, 2.90, 3.07),
    31: (1.54, 1.62, 1.73, 1.92, 2.16, 2.43, 2.71, 2.90, 3.07),
    32: (1.52, 1.61, 1.71, 1.90, 2.14, 2.41, 2.69, 2.87, 3.04),
    33: (1.49, 1.58, 1.68, 1.87, 2.10, 2.37, 2.64, 2.82, 2.98),
    34: (1.45, 1.53, 1.63, 1.81, 2.04, 2.30, 2.57, 2.74, 2.90),
    35: (1.39, 1.47, 1.56, 1.74, 1.96, 2.21, 2.47, 2.64, 2.80),
    36: (1.32, 1.39, 1.48, 1.65, 1.86, 2.11, 2.36, 2.52, 2.67),
    37: (1.23, 1.30, 1.39, 1.55, 1.75, 1.98, 2.22, 2.38, 2.52),
    38: (1.14, 1.20, 1.29, 1.44, 1.63, 1.85, 2.07, 2.22, 2.36),
    39: (1.04, 1.10, 1.18, 1.32, 1.49, 1.70, 1.91, 2.05, 2.18),
}
EBBING_RCP = {
    21: (0.82, 0.90, 1.00, 1.18, 1.41, 1.67, 1.94, 2.11, 2.27),
    22: (0.90, 0.98, 1.09, 1.28, 1.52, 1.79, 2.07, 2.25, 2.42),
    23: (0.98, 1.07, 1.18, 1.38, 1.63, 1.92, 2.20, 2.39, 2.56),
    24: (1.06, 1.16, 1.27, 1.48, 1.74, 2.04, 2.33, 2.52, 2.70),
    25: (1.14, 1.24, 1.36, 1.58, 1.85, 2.15, 2.46, 2.65, 2.83),
    26: (1.22, 1.32, 1.45, 1.67, 1.95, 2.26, 2.58, 2.78, 2.96),
    27: (1.30, 1.40, 1.53, 1.76, 2.05, 2.37, 2.69, 2.90, 3.08),
    28: (1.37, 1.47, 1.60, 1.84, 2.14, 2.46, 2.79, 3.00, 3.19),
    29: (1.42, 1.53, 1.67, 1.91, 2.21, 2.55, 2.88, 3.09, 3.29),
    30: (1.47, 1.58, 1.72, 1.97, 2.28, 2.62, 2.95, 3.17, 3.37),
    31: (1.51, 1.62, 1.76, 2.01, 2.32, 2.67, 3.01, 3.23, 3.43),
    32: (1.53, 1.64, 1.78, 2.04, 2.35, 2.70, 3.05, 3.27, 3.47),
    33: (1.53, 1.65, 1.79, 2.05, 2.36, 2.72, 3.07, 3.29, 3.49),
    34: (1.52, 1.63, 1.78, 2.04, 2.35, 2.71, 3.06, 3.29, 3.49),
    35: (1.49, 1.60, 1.74, 2.00, 2.32, 2.68, 3.03, 3.26, 3.46),
    36: (1.44, 1.55, 1.69, 1.95, 2.27, 2.62, 2.97, 3.20, 3.41),
    37: (1.37, 1.48, 1.62, 1.88, 2.19, 2.54, 2.89, 3.12, 3.33),
    38: (1.29, 1.40, 1.53, 1.78, 2.09, 2.44, 2.79, 3.01, 3.22),
    39: (1.19, 1.29, 1.43, 1.67, 1.97, 2.31, 2.66, 2.88, 3.09),
}


# Gómez et al. 2008, UOG 32:128: ln(IP médio) = 1,39 − 0,012·IG + 0,0000198·IG²,
# DP(ln) = 0,272 − 0,000259·IG, IG em DIAS.
def _gomez(g, x):
    d = g * 7
    mu = 1.39 - 0.012 * d + 0.0000198 * d * d
    dp = 0.272 - 0.000259 * d
    return transformada(mu, dp, x, math.log, math.exp)


# Mari et al. 2000, NEJM 342:9. Mediana do PVS-ACM: texto = e^(2,31 + 0,046·IG);
# Tabela 3 traz a mediana por semana par (18-40).
MARI_TABELA = {18: 23.2, 20: 25.5, 22: 27.9, 24: 30.7, 26: 33.6, 28: 36.9, 30: 40.5,
               32: 44.4, 34: 48.7, 36: 53.5, 38: 58.7, 40: 64.4}


def _mari_mom(mediana_f):
    return lambda g, x: _ResMoM(x / mediana_f(g), mediana_f(g))


def _mari_tab(g):
    s0 = int(g) - int(g) % 2
    if s0 >= 40:
        return MARI_TABELA[40]
    a, b = MARI_TABELA[s0], MARI_TABELA[s0 + 2]
    return a + (b - a) * (g - s0) / 2


class _ResMoM(Resultado):
    def __init__(self, mom, med):
        super().__init__(esperado=med, limites={"1,29 MoM": 1.29 * med, "1,50 MoM": 1.50 * med,
                                                "1,55 MoM": 1.55 * med})
        self.mom = mom


CURVAS: dict[str, Curva] = {}


def _reg(c: Curva):
    CURVAS[f"{c.medida}:{c.id}"] = c


# ---- Biometria ----
_H84 = ("Hadlock FP et al. Radiology 1984;152(2):497-501. "
        "doi:10.1148/radiology.152.2.6739822")
_reg(Curva("hadlock1984", "dbp", "cm", 12, 40, _H84, "Tabela III, rodapé: DBP = −3,08 + 0,41·IG − 0,000061·IG³; DP 0,3 cm",
           _hadlock84(-3.08, 0.41, -0.000061, 3, 0.3),
           "DP fixo em toda a gestação (como no artigo)."))
_reg(Curva("hadlock1984", "cc", "cm", 12, 40, _H84, "Tabela III, rodapé: CC = −11,48 + 1,56·IG − 0,0002548·IG³; DP 1 cm",
           _hadlock84(-11.48, 1.56, -0.0002548, 3, 1.0),
           "DP fixo em toda a gestação (como no artigo)."))
_reg(Curva("hadlock1984", "ca", "cm", 12, 40, _H84, "Tabela III, rodapé: CA = −13,3 + 1,61·IG − 0,00998·IG²; DP 1,34 cm",
           _hadlock84(-13.3, 1.61, -0.00998, 2, 1.34),
           "DP fixo em toda a gestação (como no artigo). A equação do rodapé fica 0,08 a 0,17 cm "
           "abaixo da própria Tabela III do artigo (coeficientes arredondados)."))
_reg(Curva("hadlock1984", "cf", "cm", 12, 40, _H84, "Tabela III, rodapé: CF = −3,91 + 0,427·IG − 0,0034·IG²; DP 0,3 cm",
           _hadlock84(-3.91, 0.427, -0.0034, 2, 0.3),
           "DP fixo em toda a gestação (como no artigo)."))

_SN = ("Snijders RJM, Nicolaides KH. Ultrasound Obstet Gynecol 1994;4(1):34-48. "
       "doi:10.1046/j.1469-0705.1994.04010034.x")
_reg(Curva("snijders1994", "dbp", "mm", 14, 40, _SN, "Tabela 1: log10(DBP+5) = 0,9446108 + 0,0509883·IG − 0,0006097·IG²; DP 0,02056",
           _snij_log(0.9446108, 0.0509883, -0.0006097, 5, 0.02056)))
_reg(Curva("snijders1994", "cc", "mm", 14, 40, _SN, "Tabela 1: log10(CC+1) = 1,3369692 + 0,0596493·IG − 0,0007494·IG²; DP 0,01997",
           _snij_log(1.3369692, 0.0596493, -0.0007494, 1, 0.01997)))
_reg(Curva("snijders1994", "ca", "mm", 14, 40, _SN, "Tabela 1: log10(CA+9) = 1,3257977 + 0,0552337·IG − 0,0006146·IG²; DP 0,02947",
           _snij_log(1.3257977, 0.0552337, -0.0006146, 9, 0.02947)))
_reg(Curva("snijders1994", "cf", "mm", 14, 40, _SN, "Tabela 1: CF^0,5 = −1,1132444 + 0,4263429·IG − 0,0045992·IG²; DP 0,1852",
           _snij_raiz(-1.1132444, 0.4263429, -0.0045992, 0.1852)))

_IG = ("Papageorghiou AT et al. Lancet 2014;384(9946):869-879. "
       "doi:10.1016/S0140-6736(14)61490-2")
_reg(Curva("intergrowth2014", "cc", "mm", 14, 40, _IG, "Tabela 2 (cabeça)",
           _ig21(lambda g: -28.2849 + 1.69267 * g ** 2 - 0.397485 * g ** 2 * ln(g),
                 lambda g: 1.98735 + 0.0136772 * g ** 3 - 0.00726264 * g ** 3 * ln(g)
                 + 0.000976253 * g ** 3 * ln(g) ** 2)))
_reg(Curva("intergrowth2014", "dbp", "mm", 14, 40, _IG, "Tabela 2 (DBP)",
           _ig21(lambda g: 5.60878 + 0.158369 * g ** 2 - 0.00256379 * g ** 3,
                 lambda g: math.exp(0.101242 + 0.00150557 * g ** 3 - 0.000771535 * g ** 3 * ln(g)
                                    + 0.0000999638 * g ** 3 * ln(g) ** 2)),
           "DBP do INTERGROWTH é externo-externo; Hadlock e Snijders usam outra técnica."))
_reg(Curva("intergrowth2014", "ca", "mm", 14, 40, _IG, "Tabela 2 (CA)",
           _ig21(lambda g: -81.3243 + 11.6772 * g - 0.000561865 * g ** 3,
                 lambda g: -4.36302 + 0.121445 * g ** 2 - 0.0130256 * g ** 3
                 + 0.00282143 * g ** 3 * ln(g))))
_reg(Curva("intergrowth2014", "cf", "mm", 14, 40, _IG, "Tabela 2 (CF)",
           _ig21(lambda g: -39.9616 + 4.32298 * g - 0.0380156 * g ** 2,
                 lambda g: math.exp(0.605843 - 42.0014 * g ** -2 + 0.00000917972 * g ** 3))))

_H91 = ("Hadlock FP et al. Radiology 1991;181(1):129-133. "
        "doi:10.1148/radiology.181.1.1887021")
_reg(Curva("hadlock1991", "peso", "g", 10, 40, _H91,
           "Texto: ln(peso) = 0,578 + 0,332·IG − 0,00354·IG²; DP ±12,7% do previsto",
           _hadlock91,
           "A Tabela 1 do artigo implica DP ≈ 13,3% (P10 e P3 a 17% e 25% da mediana); "
           "o script usa os 12,7% do texto."))

# ---- Morfológico ----
_CH = ("Chitty LS, Altman DG. BJOG 2002;109(8):919-929. "
       "doi:10.1111/j.1471-0528.2002.01022.x")
_reg(Curva("chitty2002", "umero", "mm", 12, 42, _CH, "Apêndice: 11,459w − 2,2362w·ln(w) − 63,704; DP 0,040292w + 1,3464",
           _chitty(lambda w: 11.459 * w - 2.2362 * w * ln(w) - 63.704, 0.040292, 1.3464)))
_reg(Curva("chitty2002", "radio", "mm", 12, 42, _CH, "Apêndice: 7983/w² − 1698,6/w + 91,634; DP 0,046386w + 1,1933",
           _chitty(lambda w: 7983 / w ** 2 - 1698.6 / w + 91.634, 0.046386, 1.1933)))
_reg(Curva("chitty2002", "ulna", "mm", 12, 42, _CH, "Apêndice: 11120/w² − 2146,3/w + 108,94; DP 0,049218w + 1,2021",
           _chitty(lambda w: 11120 / w ** 2 - 2146.3 / w + 108.94, 0.049218, 1.2021)))
_reg(Curva("chitty2002", "tibia", "mm", 12, 42, _CH, "Apêndice: 14451/w² − 2553,2/w + 120,05; DP 0,049978w + 1,1102",
           _chitty(lambda w: 14451 / w ** 2 - 2553.2 / w + 120.05, 0.049978, 1.1102)))
_reg(Curva("chitty2002", "fibula", "mm", 12, 42, _CH, "Apêndice: 13697/w² − 2458,0/w + 116,51; DP 0,053841w + 1,0451",
           _chitty(lambda w: 13697 / w ** 2 - 2458.0 / w + 116.51, 0.053841, 1.0451)))

_reg(Curva("snijders1994", "cerebelo", "mm", 14, 40, _SN, "Tabela 1: log10(DTC+5) = 0,8129735 + 0,0367114·IG − 0,0003590·IG²; DP 0,02504",
           _snij_log(0.8129735, 0.0367114, -0.0003590, 5, 0.02504)))
_reg(Curva("snijders1994", "cisterna", "mm", 14, 40, _SN, "Tabela 1: log10(CM+9) = 0,9062872 + 0,0160853·IG − 0,0002059·IG²; DP 0,03625",
           _snij_log(0.9062872, 0.0160853, -0.0002059, 9, 0.03625)))
_reg(Curva("snijders1994", "atrio", "mm", 14, 40, _SN, "Tabela 1: Vp = 5,5165990 + 0,0841459·IG; DP 1,022",
           lambda g, x: normal(5.5165990 + 0.0841459 * g, 1.022, x),
           "Snijders mede o ventrículo posterior (Vp); confira se a técnica é a mesma do átrio."))

_NA = ("Napolitano R et al. Ultrasound Obstet Gynecol 2020;56(3):359-370. "
       "doi:10.1002/uog.21990")
_reg(Curva("napolitano2020", "cisterna", "mm", 15, 36, _NA,
           "Tabela 3: média = EXP(2,098095 − 239,0659·IG⁻² − 0,0000001547·IG³); DP (escala ln) = 0,2297936 + 8,1872·IG⁻²",
           _napol_cm,
           "O artigo não diz que o DP está em escala log; isso foi deduzido da Tabela 2E, que só fecha assim."))
_reg(Curva("napolitano2020", "atrio", "mm", 15, 36, _NA,
           "Tabela 3: média = 4,389214 + 38,10015·IG⁻¹ + 0,0000020063·IG³; DP = 0,6707227 + 0,034258·IG",
           _napol_pv))

_JE = ("Jeanty P et al. Radiology 1982;143(2):513-516. "
       "doi:10.1148/radiology.143.2.6803295")
_reg(Curva("jeanty1982", "dio", "mm", 12, 40, _JE, "Tabela I: distância interocular = 0,47266541·W + 3,3028424",
           _jeanty(lambda w: 0.47266541 * w + 3.3028424),
           "Só média: o artigo não publica DP nem percentis numéricos. Faixa de IG não declarada no texto "
           "(dados das figuras de ~12 a 40 semanas).", so_referencia=True))
_reg(Curva("jeanty1982", "deo", "mm", 12, 40, _JE, "Tabela I: distância biocular = 3,3446277·W − 0,034041701·W² − 20,085293",
           _jeanty(lambda w: 3.3446277 * w - 0.034041701 * w ** 2 - 20.085293),
           "Só média: o artigo não publica DP nem percentis numéricos. Faixa de IG não declarada no texto "
           "(dados das figuras de ~12 a 40 semanas).", so_referencia=True))

_SO = ("Sonek JD et al. Ultrasound Obstet Gynecol 2003;21(2):152-155. doi:10.1002/uog.41")
_reg(Curva("sonek2003", "osso_nasal", "mm", 11, 40 + 6 / 7, _SO, "Tabela 1: P2,5/P5/P50/P95/P97,5 por semana",
           _sonek,
           "Tabela empírica por semana, sem modelo: só dá a faixa de percentil, não um percentil exato. "
           "Poucos casos no 3º trimestre (6 a 13 por semana após 37s).", semana_completa=True))
_BU = ("Bunduki V et al. Ultrasound Obstet Gynecol 2003;21(2):156-160. doi:10.1002/uog.31")
_reg(Curva("bunduki2003", "osso_nasal", "mm", 16, 24, _BU, "Texto: ON = 0,27·IG + 1,41; DP dos resíduos 1,13 mm",
           lambda g, x: normal(0.27 * g + 1.41, 1.13, x),
           "Amostra brasileira (São Paulo), 16 a 24 semanas."))

# ---- Doppler ----
_AR = ("Arduini D, Rizzo G. J Perinat Med 1990;18(3):165-172. "
       "doi:10.1515/jpme.1990.18.3.165")
_BA = ("Baschat AA, Gembruch U. Ultrasound Obstet Gynecol 2003;21(2):124-127. doi:10.1002/uog.20")
_RES_AR = ("Tabela com P5/P50/P95 por semana, interpolada linearmente nos dias; percentis "
           "intermediários supõem normal com DP distinto abaixo e acima da mediana.")
_reg(Curva("arduini1990", "ip_au", "", 20, 42, _AR, "Tabela II (artéria umbilical)",
           _arduini(ARDUINI_AU), _RES_AR))
_reg(Curva("arduini1990", "ip_acm", "", 20, 42, _AR, "Tabela II (artéria cerebral média)",
           _arduini(ARDUINI_ACM), _RES_AR))
_reg(Curva("arduini1990", "rcp", "", 20, 42, _AR, "Tabela III (razão AU/ACM, invertida)",
           _arduini_rcp, _RES_AR + " RCP obtida invertendo a razão AU/ACM."))
_RES_BA = ("Média pela regressão do texto. O artigo não publica DP modelado, só o DP observado por "
           "semana (Tabela 1, 6 a 25 casos por semana); aqui o DP é uma parábola ajustada por mínimos "
           "quadrados a esses DPs semanais, o mesmo que o Fetalmed e o Barcelona fazem.")
_RES_BAB = ("Média pela regressão do texto; DP observado na semana completa (Tabela 1), sem suavizar: "
            "oscila muito entre semanas vizinhas.")
_RES_BA_RCP = (" Na RCP, os dois sites usam DP 3% a 6% maior que essa parábola entre 30 e 37 semanas "
               "(deduzido dos percentis deles); a regra deles não sai da Tabela 1 e não foi copiada, "
               "por isso a RCP pode diferir deles em até ~2 pontos percentuais.")
_MED_AU = lambda g: -0.0246 * g + 1.7791
_MED_ACM = lambda g: -0.0058 * g * g + 0.3335 * g - 2.7317
_MED_RCP = lambda g: -0.0059 * g * g + 0.383 * g - 4.0636
for _i, _m, _f, _txt in ((0, "ip_au", _MED_AU, "IP AU = −0,0246·IG + 1,7791"),
                         (1, "ip_acm", _MED_ACM, "IP ACM = −0,0058·IG² + 0,3335·IG − 2,7317"),
                         (2, "rcp", _MED_RCP, "RCP = −0,0059·IG² + 0,383·IG − 4,0636")):
    _reg(Curva("baschat2003", _m, "", 20, 40 + 6 / 7, _BA, f"Texto: {_txt}; DP: parábola sobre a Tabela 1",
               _baschat(_i, _f, True), _RES_BA + (_RES_BA_RCP if _m == "rcp" else "")))
    _reg(Curva("baschat2003bruto", _m, "", 20, 40 + 6 / 7, _BA, f"Texto: {_txt}; DP da semana na Tabela 1",
               _baschat(_i, _f, False), _RES_BAB, semana_completa=True))

_EB = ("Ebbing C, Rasmussen S, Kiserud T. Ultrasound Obstet Gynecol 2007;30(3):287-296. "
       "doi:10.1002/uog.4088")
_RES_EB = ("Tabela longitudinal com 9 centis por semana (P2,5 a P97,5), interpolada nos dias e, "
           "entre centis, no escore z. Abaixo do P2,5 ou acima do P97,5 só informa a faixa. "
           "As equações estão em apêndice online não incluído no PDF.")
_reg(Curva("ebbing2007", "ip_acm", "", 21, 39, _EB, "Tabela 3",
           lambda g, x: tabela_centis(EBBING_CENTIS, EBBING_ACM, g, x), _RES_EB))
_reg(Curva("ebbing2007", "rcp", "", 21, 39, _EB, "Tabela 5",
           lambda g, x: tabela_centis(EBBING_CENTIS, EBBING_RCP, g, x), _RES_EB))
_GO = ("Gómez O et al. Ultrasound Obstet Gynecol 2008;32(2):128-132. doi:10.1002/uog.5315")
_reg(Curva("gomez2008", "ip_ut", "", 11, 41, _GO,
           "Resultados: ln(IP médio) = 1,39 − 0,012·IG + 0,0000198·IG²; DP(ln) = 0,272 − 0,000259·IG; IG em dias",
           _gomez, "11 a 14 semanas por via transvaginal; 15 a 41 por via abdominal (como no artigo). "
           "O P95 das equações fica 0,01 a 0,02 acima da Tabela 2 do artigo (coeficientes arredondados)."))
_MA = ("Mari G et al. N Engl J Med 2000;342(1):9-14. doi:10.1056/NEJM200001063420102")
_reg(Curva("mari2000", "pvs_acm", "cm/s", 18, 40, _MA,
           "Tabela 3: mediana por semana par, interpolada linearmente; cortes 1,29 / 1,50 / 1,55 MoM",
           _mari_mom(_mari_tab),
           "MoM, não percentil. Mediana da Tabela 3 impressa, 0,6% a 1,6% acima da equação do texto "
           "(padrão mari2000eq). Falsos-positivos aumentam após 35 semanas."))
_reg(Curva("mari2000eq", "pvs_acm", "cm/s", 18, 40, _MA, "Métodos: mediana = e^(2,31 + 0,046·IG); cortes 1,29 / 1,50 / 1,55 MoM",
           _mari_mom(lambda g: math.exp(2.31 + 0.046 * g)),
           "MoM, não percentil. Mediana pela equação do texto, a mesma do Fetal Medicine Barcelona; fica "
           "0,6% a 1,6% abaixo da Tabela 3 (curva mari2000). Falsos-positivos aumentam após 35 semanas."))

# Curva padrão por medida (pendente de aprovação do usuário onde os sites divergem).
PADRAO = {
    "dbp": "hadlock1984", "cc": "hadlock1984", "ca": "hadlock1984", "cf": "hadlock1984",
    "peso": "hadlock1991",
    "umero": "chitty2002", "radio": "chitty2002", "ulna": "chitty2002",
    "tibia": "chitty2002", "fibula": "chitty2002",
    "cerebelo": "snijders1994", "cisterna": "napolitano2020", "atrio": "napolitano2020",
    "dio": "jeanty1982", "deo": "jeanty1982", "osso_nasal": "sonek2003",
    "ip_au": "arduini1990", "ip_acm": "baschat2003", "rcp": "baschat2003",
    "ip_ut": "gomez2008", "pvs_acm": "mari2000eq",
}

NOMES = {
    "dbp": "Diâmetro biparietal", "cc": "Circunferência cefálica",
    "ca": "Circunferência abdominal", "cf": "Comprimento do fêmur",
    "peso": "Peso fetal estimado", "umero": "Úmero", "radio": "Rádio", "ulna": "Ulna",
    "tibia": "Tíbia", "fibula": "Fíbula", "cerebelo": "Diâmetro transverso do cerebelo",
    "cisterna": "Cisterna magna", "atrio": "Átrio ventricular",
    "dio": "Diâmetro interorbitário interno", "deo": "Diâmetro interorbitário externo",
    "osso_nasal": "Osso nasal", "ip_au": "IP da artéria umbilical",
    "ip_acm": "IP da artéria cerebral média", "rcp": "Relação cérebro-placentária",
    "ip_ut": "IP médio das artérias uterinas", "pvs_acm": "Pico de velocidade sistólica da ACM",
}

# Unidade em que o usuário digita cada medida (convertida para a da curva).
UNIDADE_ENTRADA = {"dbp": "cm", "cc": "cm", "ca": "cm", "cf": "cm", "peso": "g"}
for _m in ("umero", "radio", "ulna", "tibia", "fibula", "cerebelo", "cisterna",
           "atrio", "dio", "deo", "osso_nasal"):
    UNIDADE_ENTRADA[_m] = "mm"
for _m in ("ip_au", "ip_acm", "rcp", "ip_ut"):
    UNIDADE_ENTRADA[_m] = ""
UNIDADE_ENTRADA["pvs_acm"] = "cm/s"

# Direção clínica do alerta: "baixo", "alto" ou "ambos".
DIRECAO = {"ip_ut": "alto", "ip_au": "alto", "ip_acm": "baixo", "rcp": "baixo", "osso_nasal": "baixo",
           "cisterna": "alto", "atrio": "alto"}
CORTES = (3, 5, 10, 90, 95, 97)

# --------------------------------------------------------------------------
# Hadlock 1985 (peso fetal estimado), Am J Obstet Gynecol 151:333, Tabela III
# (fórmulas em cm).
# --------------------------------------------------------------------------
_H85 = ("Hadlock FP et al. Am J Obstet Gynecol 1985;151(3):333-337. "
        "doi:10.1016/0002-9378(85)90298-4")


def peso_hadlock1985(dbp=None, cc=None, ca=None, cf=None) -> tuple[float, str]:
    """Escolhe a fórmula com mais parâmetros disponíveis. Medidas em cm."""
    if ca is None or cf is None:
        raise ErroEntrada("peso estimado exige pelo menos CA e CF")
    if dbp is not None and cc is not None:
        lg = 1.3596 - 0.00386 * ca * cf + 0.0064 * cc + 0.00061 * dbp * ca + 0.0424 * ca + 0.174 * cf
        f = "Hadlock 1985 DBP+CC+CA+CF"
    elif cc is not None:
        lg = 1.326 - 0.00326 * ca * cf + 0.0107 * cc + 0.0438 * ca + 0.158 * cf
        f = "Hadlock 1985 CC+CA+CF"
    elif dbp is not None:
        lg = 1.335 - 0.0034 * ca * cf + 0.0316 * dbp + 0.0457 * ca + 0.1623 * cf
        f = "Hadlock 1985 DBP+CA+CF"
    else:
        lg = 1.304 + 0.05281 * ca + 0.1938 * cf - 0.004 * ca * cf
        f = "Hadlock 1985 CA+CF"
    return 10 ** lg, f


# --------------------------------------------------------------------------
# Cálculo
# --------------------------------------------------------------------------

def converter(valor: float, de: str, para: str) -> float:
    if de == para or not de or not para:
        return valor
    fator = {("cm", "mm"): 10.0, ("mm", "cm"): 0.1}[(de, para)]
    return valor * fator


def avaliar(medida: str, ig: tuple[int, int], valor: float, curva_id: str | None = None,
            unidade: str | None = None) -> dict:
    sem, dias = ig
    g = sem + dias / 7.0
    cid = curva_id or PADRAO[medida]
    chave = f"{medida}:{cid}"
    if chave not in CURVAS:
        opcoes = sorted(k.split(":")[1] for k in CURVAS if k.startswith(medida + ":"))
        raise ErroEntrada(f"curva {cid!r} não existe para {medida}; opções: {', '.join(opcoes)}")
    c = CURVAS[chave]
    if not (c.ig_min <= g <= c.ig_max):
        raise ErroIG(f"{NOMES[medida]}: IG {sem}s{dias}d fora da faixa da curva {c.id} "
                     f"({fmt_ig(c.ig_min)} a {fmt_ig(c.ig_max)}); não extrapolo.")
    un_in = unidade if unidade is not None else UNIDADE_ENTRADA[medida]
    x = converter(valor, un_in, c.unidade)
    if x <= 0:
        raise ErroEntrada(f"{NOMES[medida]}: valor deve ser positivo")
    r = c.calcular(g, x)
    avisos = []
    if r.z is not None and abs(r.z) > 4:
        sugestao = _sugerir_unidade(c, g, x, un_in)
        avisos.append(f"valor implausível (z = {r.z:.1f})" + (f"; {sugestao}" if sugestao else ""))
    elif r.z is None and r.esperado and r.faixa is None:
        razao = x / r.esperado
        if razao > 5 or razao < 0.2:
            avisos.append("valor muito distante do esperado; confira a unidade (mm/cm)")
    alertas = _alertas(medida, r)
    mom = getattr(r, "mom", None)
    if mom is not None:
        if mom >= 1.55:
            alertas.append("≥ 1,55 MoM: sugere anemia grave (Mari 2000)")
        elif mom >= 1.50:
            alertas.append("≥ 1,50 MoM: sugere anemia moderada (Mari 2000)")
        elif mom >= 1.29:
            alertas.append("≥ 1,29 MoM: sugere anemia leve (Mari 2000)")
    fator_saida = 1.0 if c.unidade == un_in or not un_in else converter(1.0, c.unidade, un_in)
    saida = {
        "medida": medida,
        "nome": NOMES[medida],
        "valor": valor,
        "unidade": un_in,
        "ig": f"{sem}s{dias}d",
        "curva": c.id,
        "fonte": c.fonte,
        "origem": c.onde,
        "faixa_ig": f"{fmt_ig(c.ig_min)} a {fmt_ig(c.ig_max)}",
        "z": None if r.z is None else round(r.z, 3),
        "percentil": None if r.percentil is None else round(r.percentil, 1),
        "faixa_percentil": r.faixa,
        "esperado": None if r.esperado is None else round(r.esperado * fator_saida, 3),
        "limites": {k: round(v * fator_saida, 3) for k, v in r.limites.items()},
        "mom": None if mom is None else round(mom, 2),
        "so_referencia": c.so_referencia,
        "ressalva": c.ressalva,
        "alertas": alertas,
        "avisos": avisos,
    }
    return saida


def _sugerir_unidade(c: Curva, g: float, x: float, un_in: str) -> str:
    if c.unidade not in ("mm", "cm"):
        return ""
    for fator, txt in ((10.0, "multiplicado por 10"), (0.1, "dividido por 10")):
        try:
            r2 = c.calcular(g, x * fator)
        except (ValueError, ZeroDivisionError):
            continue
        if r2.z is not None and abs(r2.z) < 3:
            return (f"unidade provavelmente trocada (mm/cm): {txt} o valor ficaria plausível; "
                    f"esta medida é digitada em {un_in}")
    return ""


def _alertas(medida: str, r: Resultado) -> list[str]:
    if r.percentil is None:
        if r.faixa and (r.faixa.startswith("<") or r.faixa.startswith(">")):
            return [f"fora da faixa da tabela ({r.faixa})"]
        return []
    p = r.percentil
    d = DIRECAO.get(medida, "ambos")
    out = []
    if d in ("baixo", "ambos"):
        for corte in (3, 5, 10):
            if p < corte:
                out.append(f"abaixo do P{corte}")
                break
    if d in ("alto", "ambos"):
        for corte in (97, 95, 90):
            if p > corte:
                out.append(f"acima do P{corte}")
                break
    return out


def fmt_ig(g: float) -> str:
    s = int(g)
    d = int(round((g - s) * 7))
    if d >= 7:
        s, d = s + 1, 0
    return f"{s}s{d}d" if d else f"{s}s"


def calcular(ig: str, medidas: dict[str, str], curvas: dict[str, str] | None = None,
             peso_formula_auto: bool = True) -> dict:
    """medidas: {medida: texto do valor}. Devolve resultados e erros."""
    curvas = curvas or {}
    sem_dias = ler_ig(ig)
    res, erros = [], []
    vals: dict[str, float] = {}
    for m, txt in medidas.items():
        try:
            vals[m] = ler_numero(txt)
        except ErroEntrada as e:
            erros.append({"medida": m, "erro": str(e)})
    if peso_formula_auto and "peso" not in vals and "ca" in vals and "cf" in vals:
        try:
            p, f = peso_hadlock1985(vals.get("dbp"), vals.get("cc"), vals["ca"], vals["cf"])
            vals["peso"] = round(p)
            res_peso_formula = f
        except ErroEntrada as e:
            erros.append({"medida": "peso", "erro": str(e)})
            res_peso_formula = None
    else:
        res_peso_formula = None
    if "rcp" not in vals and "ip_au" in vals and "ip_acm" in vals and vals["ip_au"] > 0:
        vals["rcp"] = round(vals["ip_acm"] / vals["ip_au"], 2)
    for m, v in vals.items():
        if m not in PADRAO:
            erros.append({"medida": m, "erro": "medida desconhecida"})
            continue
        try:
            r = avaliar(m, sem_dias, v, curvas.get(m))
            if m == "peso" and res_peso_formula:
                r["formula_peso"] = res_peso_formula + " (" + _H85 + ")"
            if m == "rcp" and "rcp" not in medidas:
                r["calculada"] = "ACM/AU"
            res.append(r)
        except (ErroIG, ErroEntrada) as e:
            erros.append({"medida": m, "erro": str(e)})
    return {"ig": f"{sem_dias[0]}s{sem_dias[1]}d", "resultados": res, "erros": erros}


def texto(saida: dict) -> str:
    linhas = [f"IG {saida['ig']}"]
    for r in saida["resultados"]:
        v = f"{r['valor']:g}".replace(".", ",") + (f" {r['unidade']}" if r["unidade"] else "")
        if r.get("mom") is not None:
            pct = f"{r['mom']:.2f} MoM".replace(".", ",") + f" (mediana {r['esperado']:.1f} cm/s)".replace(".", ",")
        elif r["percentil"] is not None:
            pct = f"P{r['percentil']:.1f}".replace(".", ",") + f" (z {r['z']:+.2f})".replace(".", ",")
        elif r["faixa_percentil"]:
            pct = r["faixa_percentil"]
        else:
            esp = f"{r['esperado']:g}".replace(".", ",")
            pct = f"sem percentil publicado; valor esperado {esp} {r['unidade']}"
        al = ("; ALERTA: " + ", ".join(r["alertas"])) if r["alertas"] else ""
        av = ("; AVISO: " + ", ".join(r["avisos"])) if r["avisos"] else ""
        linhas.append(f"{r['nome']}: {v} = {pct} [{r['curva']}]{al}{av}")
        if r.get("formula_peso"):
            linhas.append(f"  fórmula do peso: {r['formula_peso']}")
    for e in saida["erros"]:
        linhas.append(f"ERRO {e['medida']}: {e['erro']}")
    return "\n".join(linhas)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ig", help="idade gestacional, ex.: 38s4d")
    for m in PADRAO:
        un = UNIDADE_ENTRADA[m]
        ap.add_argument("--" + m.replace("_", "-"), dest=m, help=f"{NOMES[m]}" + (f" ({un})" if un else ""))
    ap.add_argument("--curva", action="append", default=[], help="medida=curva, ex.: cc=snijders1994")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    ap.add_argument("--listar-curvas", action="store_true", help="lista curvas e sai")
    a = ap.parse_args(argv)
    if a.listar_curvas:
        for k, c in sorted(CURVAS.items()):
            print(f"{k}\t{c.unidade}\t{fmt_ig(c.ig_min)}–{fmt_ig(c.ig_max)}\t{c.fonte}")
        return 0
    if not a.ig:
        ap.error("--ig é obrigatório")
    medidas = {m: getattr(a, m) for m in PADRAO if getattr(a, m) is not None}
    curvas = {}
    for s in a.curva:
        if "=" not in s:
            ap.error(f"--curva espera medida=curva: {s!r}")
        k, v = s.split("=", 1)
        curvas[k.strip()] = v.strip()
    try:
        saida = calcular(a.ig, medidas, curvas)
    except ErroIG as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(saida, ensure_ascii=False, indent=2))
    else:
        print(texto(saida))
    return 1 if saida["erros"] else 0


if __name__ == "__main__":
    sys.exit(main())
