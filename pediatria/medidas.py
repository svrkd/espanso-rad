#!/usr/bin/env python3
"""Medidas de órgãos pediátricos por idade e sexo (só biblioteca padrão).

Entrada: só idade e sexo (altura e peso não estão disponíveis na rotina).
Cada curva foi transcrita do artigo original (tabela ou equação); nenhum
coeficiente vem de memória ou de código de site. Fontes em FONTES.md.

Uso:
    python3 medidas.py --idade 8a4m --sexo M --rim-d 8,9 --rim-e 9,1 --figado 12,1 --baco 9
    python3 medidas.py --idade 14a --sexo M --testiculo-d 4,1x2,5x2,0 --curva testiculo=liu2021
    python3 medidas.py --idade 6a --bexiga-pre 180 --bexiga-pos 35 --json

Unidades: rim, fígado, baço e eixos (testículo, tireoide, útero, ovário) em
cm; volumes vesicais em ml; parede vesical em mm.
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

# Rosenberg HK et al. AJR 1991;157:119-121, doi:10.2214/ajr.157.1.2048509.
# Tabela 2: P10, mediana, P90 e limite superior sugerido do comprimento do baço
# (corte coronal no hilo), 230 crianças. Grupos: (idade inicial, final em
# meses, P10, mediana, P90, limite); 15–20 anos separado por sexo.
ROSENBERG1991_BACO = [
    ("0–3 meses", 0, 3, 3.3, 4.5, 5.8, 6.0),
    ("3–6 meses", 3, 6, 4.9, 5.3, 6.4, 6.5),
    ("6–12 meses", 6, 12, 5.2, 6.2, 6.8, 7.0),
    ("1–2 anos", 12, 24, 5.4, 6.9, 7.5, 8.0),
    ("2–4 anos", 24, 48, 6.4, 7.4, 8.6, 9.0),
    ("4–6 anos", 48, 72, 6.9, 7.8, 8.8, 9.5),
    ("6–8 anos", 72, 96, 7.0, 8.2, 9.6, 10.0),
    ("8–10 anos", 96, 120, 7.9, 9.2, 10.5, 11.0),
    ("10–12 anos", 120, 144, 8.6, 9.9, 10.9, 11.5),
    ("12–15 anos", 144, 180, 8.7, 10.1, 11.4, 12.0),
]
ROSENBERG1991_BACO_15_20 = {"F": (9.0, 10.0, 11.7, 12.0), "M": (10.1, 11.2, 12.6, 13.0)}

# Zimmermann MB et al. Am J Clin Nutr 2004;79:231-237, doi:10.1093/ajcn/79.2.231
# (OMS/ICCIDD). Tabela 3: P50 e P97 do volume tireoidiano total (mL) por idade
# (6 a 12 anos) e sexo, 3.529 crianças de áreas suficientes em iodo. Volume de
# cada lobo = AP × LL × CC × 0,479 (Brunn), somado. Os autores ajustam a
# distribuição como normal na escala log, com DP constante por sexo; o script
# usa o mesmo modelo, DP log = ln(P97/P50)/z(0,97) de cada linha.
ZIMMERMANN2004_IDADE = {  # idade: {sexo: (P50, P97)}
    6: {"M": (1.60, 2.91), "F": (1.57, 2.84)},
    7: {"M": (1.80, 3.29), "F": (1.81, 3.26)},
    8: {"M": (2.03, 3.71), "F": (2.08, 3.76)},
    9: {"M": (2.30, 4.19), "F": (2.40, 4.32)},
    10: {"M": (2.59, 4.73), "F": (2.76, 4.98)},
    11: {"M": (2.92, 5.34), "F": (3.17, 5.73)},
    12: {"M": (3.30, 6.03), "F": (3.65, 6.59)},
}
FATOR_TIREOIDE = 0.479

# Jequier S, Rousseau O. AJR 1987;149:563-566, doi:10.2214/ajr.149.3.563.
# 410 crianças de 1 dia a 19 anos: espessura da parede vesical independe da
# idade e do sexo e varia com a repleção; limites superiores 5 mm com a bexiga
# vazia e 3 mm com a bexiga distendida (resumo e discussão).
JEQUIER1987_LIMITE_MM = {"vazia": 5.0, "cheia": 3.0}

# Herter LD et al. AJR 2002;178:1531-1536, doi:10.2214/ajr.178.6.1781531
# (Porto Alegre). Tabela 1: volume uterino (C × T × AP × 0,5233) e volume
# ovariano (média dos dois ovários, mesma fórmula) por idade, em cm³:
# idade: (n útero, média, DP, mediana, n ovário, média, DP, mediana).
HERTER2002_IDADE = {
    1: (8, 0.91, 0.40, 0.91, 3, 0.26, 0.12, 0.24),
    2: (14, 1.30, 0.68, 1.10, 10, 0.38, 0.11, 0.38),
    3: (18, 1.26, 0.44, 1.22, 13, 0.37, 0.11, 0.32),
    4: (14, 1.48, 0.79, 1.35, 14, 0.46, 0.14, 0.47),
    5: (10, 1.81, 0.44, 1.77, 10, 0.52, 0.22, 0.49),
    6: (14, 1.84, 1.09, 2.03, 12, 0.65, 0.23, 0.70),
    7: (12, 2.27, 1.23, 2.41, 11, 0.59, 0.25, 0.47),
    8: (8, 2.07, 1.38, 1.55, 8, 0.69, 0.30, 0.65),
    9: (7, 3.43, 1.08, 2.97, 6, 0.93, 0.23, 0.95),
    10: (6, 3.50, 2.70, 2.50, 5, 1.15, 0.18, 0.70),
    11: (12, 4.63, 2.70, 3.85, 11, 1.12, 0.43, 1.21),
    12: (7, 10.92, 5.27, 9.94, 7, 1.88, 1.56, 1.37),
    13: (3, 16.15, 10.78, 14.56, 3, 2.94, 1.30, 3.03),
}
FATOR_UTERO_OVARIO = 0.5233

# Cohen HL et al. AJR 1993;160:583-586, doi:10.2214/ajr.160.3.8430559.
# Tabela 1: volume de cada ovário (0,523 × três eixos), 77 meninas de 1 dia a
# 24 meses: (grupo, mês completo inicial, final, n ovários, média, DP,
# intervalo publicado como "95% confidence interval").
COHEN1993_OVARIO = [
    ("1 dia a 3 meses", 0, 3, 34, 1.06, 0.96, (0.03, 3.56)),
    ("4–12 meses", 4, 12, 34, 1.05, 0.67, (0.18, 2.71)),
    ("13–24 meses", 13, 24, 30, 0.67, 0.35, (0.15, 1.68)),
]

# Obrycki Ł et al. Pediatr Nephrol 2023;38:1765-1779 (atenção: o PDF recebido
# chama-se obrycki2022, mas é o artigo de 2023), doi:10.1007/s00467-022-05667-2.
# Tabela 1 (por ano completo e sexo, 1 a 18 anos; a linha "<1" fica de fora,
# coberta pela Tabela 3) e Tabela 3 (lactentes, por mês completo, sexos juntos).
# Comprimento renal em mm; os autores usaram a média dos dois rins (sem
# diferença clínica entre os lados). Escore z = ((x/M)^L − 1)/(L·S).
OBRYCKI2023_IDADE = {  # anos completos (1 a 18) -> sexo -> (P2,5 ... P97,5, L, M, S), em mm
    1: {"M": (54.6, 58.1, 61.4, 65.2, 69.1, 72.7, 76.8, 0.466, 65.2, 0.087),
        "F": (51.6, 55.9, 59.8, 64.3, 68.9, 73.0, 77.8, 0.695, 64.3, 0.104)},
    2: {"M": (57.7, 61.4, 64.8, 68.7, 72.8, 76.5, 80.9, 0.417, 68.7, 0.086),
        "F": (55.4, 59.8, 63.8, 68.4, 73.1, 77.5, 82.4, 0.617, 68.4, 0.101)},
    3: {"M": (60.9, 64.8, 68.4, 72.5, 76.8, 80.8, 85.4, 0.361, 72.5, 0.086),
        "F": (58.4, 62.9, 67.0, 71.7, 76.6, 81.1, 86.2, 0.553, 71.7, 0.099)},
    4: {"M": (64.5, 68.5, 72.2, 76.5, 81.0, 85.2, 90.0, 0.3, 76.5, 0.085),
        "F": (62.3, 66.8, 71.0, 75.8, 80.8, 85.4, 90.8, 0.466, 75.8, 0.096)},
    5: {"M": (67.4, 71.5, 75.3, 79.7, 84.3, 88.6, 93.7, 0.249, 79.7, 0.084),
        "F": (65.3, 69.8, 74.0, 78.9, 83.9, 88.6, 94.1, 0.398, 78.9, 0.093)},
    6: {"M": (70.4, 74.5, 78.5, 83.0, 87.8, 92.2, 97.4, 0.193, 83.0, 0.083),
        "F": (67.9, 72.4, 76.7, 81.6, 86.7, 91.5, 97.0, 0.336, 81.6, 0.091)},
    7: {"M": (73.0, 77.3, 81.3, 85.9, 90.8, 95.3, 100.7, 0.141, 85.9, 0.082),
        "F": (71.2, 75.7, 80.0, 84.9, 90.1, 94.9, 100.5, 0.255, 84.9, 0.088)},
    8: {"M": (76.0, 80.4, 84.4, 89.2, 94.2, 98.9, 104.4, 0.079, 89.2, 0.081),
        "F": (74.1, 78.7, 82.9, 87.8, 93.0, 97.8, 103.5, 0.18, 87.8, 0.085)},
    9: {"M": (78.0, 82.4, 86.5, 91.3, 96.4, 101.1, 106.7, 0.04, 91.3, 0.08),
        "F": (77.1, 81.6, 85.8, 90.8, 96.0, 100.9, 106.7, 0.098, 90.8, 0.083)},
    10: {"M": (80.5, 85.0, 89.3, 94.2, 99.4, 104.4, 110.2, -0.016, 94.2, 0.08),
        "F": (79.4, 83.9, 88.1, 93.1, 98.3, 103.3, 109.1, 0.031, 93.1, 0.081)},
    11: {"M": (83.1, 87.6, 91.9, 96.9, 102.2, 107.3, 113.2, -0.068, 96.9, 0.079),
        "F": (80.9, 85.8, 90.4, 95.9, 101.7, 107.2, 113.8, -0.055, 95.9, 0.087)},
    12: {"M": (85.9, 90.5, 94.8, 99.9, 105.3, 110.5, 116.6, -0.129, 99.9, 0.078),
        "F": (84.5, 88.9, 93.0, 97.9, 103.1, 108.0, 113.8, -0.122, 97.9, 0.076)},
    13: {"M": (88.3, 92.9, 97.3, 102.5, 108.0, 113.2, 119.4, -0.18, 102.5, 0.077),
        "F": (86.8, 91.1, 95.3, 100.1, 105.3, 110.2, 116.0, -0.204, 100.1, 0.074)},
    14: {"M": (90.5, 95.2, 99.6, 104.8, 110.3, 115.6, 121.9, -0.227, 104.8, 0.076),
        "F": (88.6, 92.9, 97.0, 101.8, 106.9, 111.8, 117.6, -0.273, 101.8, 0.072)},
    15: {"M": (93.2, 97.9, 102.5, 107.8, 113.5, 119.0, 125.5, -0.289, 107.8, 0.076),
        "F": (90.5, 94.7, 98.8, 103.5, 108.5, 113.4, 119.1, -0.344, 103.5, 0.07)},
    16: {"M": (95.6, 100.3, 104.9, 110.3, 116.1, 121.6, 128.3, -0.342, 110.3, 0.075),
        "F": (92.4, 96.6, 100.5, 105.2, 110.2, 115.0, 120.7, -0.42, 105.2, 0.068)},
    17: {"M": (98.0, 102.8, 107.4, 112.8, 118.6, 124.2, 131.0, -0.396, 112.8, 0.074),
        "F": (94.6, 98.6, 102.5, 107.0, 111.9, 116.5, 122.1, -0.505, 107.0, 0.065)},
    18: {"M": (100.6, 105.5, 110.1, 115.6, 121.5, 127.2, 134.0, -0.456, 115.6, 0.073),
        "F": (95.9, 100.0, 103.8, 108.3, 113.1, 117.8, 123.4, -0.568, 108.3, 0.064)},
}
OBRYCKI2023_LACTENTE = {  # meses completos (0 a 11), sexos juntos -> (P2,5 ... P97,5, L, M, S), em mm
    0: (42.1, 44.9, 47.6, 50.6, 53.8, 56.7, 60.1, 0.387, 50.6, 0.0908),
    1: (43.6, 46.6, 49.3, 52.4, 55.6, 58.6, 62.0, 0.491, 52.4, 0.0892),
    2: (45.2, 48.3, 51.0, 54.2, 57.4, 60.4, 63.8, 0.596, 54.2, 0.0876),
    3: (46.9, 50.0, 52.9, 56.1, 59.4, 62.3, 65.7, 0.743, 56.1, 0.0854),
    4: (48.0, 51.2, 54.1, 57.3, 60.5, 63.5, 66.8, 0.857, 57.3, 0.0837),
    5: (49.2, 52.5, 55.4, 58.6, 61.8, 64.7, 68.0, 0.999, 58.6, 0.0817),
    6: (50.2, 53.5, 56.5, 59.7, 62.9, 65.8, 69.0, 1.12, 59.7, 0.08),
    7: (51.3, 54.6, 57.6, 60.8, 64.0, 66.8, 70.0, 1.24, 60.8, 0.0784),
    8: (52.2, 55.6, 58.6, 61.8, 65.0, 67.8, 70.9, 1.37, 61.8, 0.0767),
    9: (53.1, 56.5, 59.5, 62.7, 65.8, 68.6, 71.6, 1.514, 62.7, 0.0748),
    10: (53.9, 57.3, 60.3, 63.5, 66.6, 69.3, 72.2, 1.632, 63.5, 0.0733),
    11: (54.6, 58.1, 61.0, 64.2, 67.3, 69.9, 72.8, 1.758, 64.2, 0.0717),
}

# Hirtz R et al. J Clin Endocrinol Metab 2025;110(2):e382-e392 (KiGGS 2003–2006,
# publicado online em 2024), doi:10.1210/clinem/dgae194. Tabela 4, parte por
# idade: volume tireoidiano total (soma dos lobos, Brunn 0,479, sem istmo), em
# mL, por idade e sexo. A amostra vai de 6,00 a 17,98 anos e a tabela tem
# linha para 18, sinal de que cada linha é a curva LMS na idade exata; entre
# linhas, interpolação linear na idade. O artigo não publica L, M e S.
CENTIS_HIRTZ = (3, 10, 25, 50, 75, 90, 97)
HIRTZ2024_IDADE = {  # idade exata em anos -> sexo -> centis acima, em mL
    6: {"M": (1.0, 1.3, 1.6, 2.0, 2.5, 3.0, 3.6), "F": (1.0, 1.2, 1.5, 1.9, 2.4, 2.8, 3.4)},
    7: {"M": (1.1, 1.4, 1.8, 2.3, 2.9, 3.5, 4.2), "F": (1.2, 1.5, 1.8, 2.3, 2.9, 3.4, 4.0)},
    8: {"M": (1.3, 1.7, 2.1, 2.7, 3.4, 4.1, 4.9), "F": (1.3, 1.7, 2.1, 2.6, 3.3, 4.0, 4.7)},
    9: {"M": (1.5, 1.9, 2.4, 3.1, 3.9, 4.7, 5.6), "F": (1.5, 1.9, 2.4, 3.1, 3.8, 4.6, 5.5)},
    10: {"M": (1.8, 2.2, 2.8, 3.5, 4.4, 5.3, 6.4), "F": (1.7, 2.2, 2.8, 3.6, 4.4, 5.3, 6.3)},
    11: {"M": (2.0, 2.6, 3.2, 4.1, 5.1, 6.2, 7.4), "F": (2.0, 2.6, 3.3, 4.2, 5.3, 6.3, 7.5)},
    12: {"M": (2.3, 2.9, 3.7, 4.7, 5.9, 7.2, 8.6), "F": (2.4, 3.2, 4.1, 5.2, 6.5, 7.8, 9.3)},
    13: {"M": (2.7, 3.4, 4.4, 5.6, 7.1, 8.6, 10.3), "F": (3.0, 3.8, 4.8, 6.1, 7.6, 9.1, 10.8)},
    14: {"M": (3.2, 4.2, 5.3, 6.7, 8.3, 10.0, 11.9), "F": (3.4, 4.3, 5.4, 6.8, 8.3, 9.9, 11.7)},
    15: {"M": (3.9, 4.9, 6.1, 7.6, 9.4, 11.1, 13.0), "F": (3.7, 4.7, 5.7, 7.1, 8.8, 10.4, 12.3)},
    16: {"M": (4.4, 5.5, 6.8, 8.4, 10.2, 12.0, 13.9), "F": (3.9, 4.8, 5.9, 7.4, 9.1, 10.8, 12.8)},
    17: {"M": (4.8, 6.1, 7.4, 9.2, 11.1, 12.9, 14.9), "F": (3.9, 4.9, 6.0, 7.5, 9.3, 11.1, 13.2)},
    18: {"M": (5.2, 6.6, 8.1, 9.9, 11.9, 13.8, 15.9), "F": (3.8, 4.8, 5.9, 7.5, 9.4, 11.4, 13.6)},
}

# Joustra SD et al. Acta Paediatr 2015;104:e271-e278, doi:10.1111/apa.12972.
# Tabela S1 do suplemento (apa12972-sup-0003-tables1.doc), colunas de
# ultrassonografia: volume = π/6 × três eixos, média dos dois testículos;
# y = log10(x + 0,5) + 3 e SDS = ((y/M)^L − 1)/(L·S). Grade de 0,1 ano, de 0,6
# a 19,0 anos; entre pontos, interpolação linear de L, M e S.
JOUSTRA2015_US = (  # (idade em anos, L, M, S), ultrassonografia, y = log10(x + 0,5) + 3
    (0.6, -10.34901, 2.95210, 0.01722),
    (0.7, -10.33299, 2.95331, 0.01730),
    (0.8, -10.31643, 2.95455, 0.01738),
    (0.9, -10.29953, 2.95583, 0.01747),
    (1.0, -10.28239, 2.95712, 0.01756),
    (1.1, -10.26536, 2.95840, 0.01764),
    (1.2, -10.24888, 2.95964, 0.01773),
    (1.3, -10.23316, 2.96083, 0.01781),
    (1.4, -10.21826, 2.96195, 0.01789),
    (1.5, -10.20439, 2.96300, 0.01796),
    (1.6, -10.19153, 2.96396, 0.01803),
    (1.7, -10.17934, 2.96488, 0.01809),
    (1.8, -10.16774, 2.96575, 0.01815),
    (1.9, -10.15669, 2.96659, 0.01821),
    (2.0, -10.14601, 2.96739, 0.01827),
    (2.1, -10.13581, 2.96816, 0.01832),
    (2.2, -10.12599, 2.96889, 0.01837),
    (2.3, -10.11651, 2.96961, 0.01842),
    (2.4, -10.10716, 2.97031, 0.01847),
    (2.5, -10.09806, 2.97099, 0.01852),
    (2.6, -10.08947, 2.97163, 0.01857),
    (2.7, -10.0813, 2.97225, 0.01861),
    (2.8, -10.07428, 2.97277, 0.01865),
    (2.9, -10.06827, 2.97322, 0.01868),
    (3.0, -10.06264, 2.97365, 0.01871),
    (3.1, -10.05663, 2.97410, 0.01875),
    (3.2, -10.04969, 2.97462, 0.01878),
    (3.3, -10.04162, 2.97522, 0.01883),
    (3.4, -10.0322, 2.97593, 0.01888),
    (3.5, -10.021, 2.97676, 0.01894),
    (3.6, -10.00789, 2.97774, 0.01901),
    (3.7, -9.99234, 2.97890, 0.01910),
    (3.8, -9.97511, 2.98019, 0.01919),
    (3.9, -9.95562, 2.98164, 0.01930),
    (4.0, -9.93447, 2.98321, 0.01942),
    (4.1, -9.91196, 2.98488, 0.01954),
    (4.2, -9.8881, 2.98665, 0.01968),
    (4.3, -9.86338, 2.98847, 0.01982),
    (4.4, -9.83736, 2.99039, 0.01996),
    (4.5, -9.81044, 2.99236, 0.02012),
    (4.6, -9.78293, 2.99437, 0.02027),
    (4.7, -9.75546, 2.99637, 0.02043),
    (4.8, -9.72862, 2.99832, 0.02059),
    (4.9, -9.70291, 3.00018, 0.02073),
    (5.0, -9.67833, 3.00194, 0.02088),
    (5.1, -9.65447, 3.00365, 0.02102),
    (5.2, -9.63095, 3.00533, 0.02115),
    (5.3, -9.60786, 3.00697, 0.02129),
    (5.4, -9.58539, 3.00855, 0.02142),
    (5.5, -9.56354, 3.01009, 0.02155),
    (5.6, -9.54206, 3.01160, 0.02168),
    (5.7, -9.52094, 3.01307, 0.02180),
    (5.8, -9.50022, 3.01451, 0.02193),
    (5.9, -9.47971, 3.01593, 0.02205),
    (6.0, -9.45925, 3.01733, 0.02217),
    (6.1, -9.43853, 3.01875, 0.02229),
    (6.2, -9.41735, 3.02020, 0.02242),
    (6.3, -9.39608, 3.02164, 0.02255),
    (6.4, -9.37537, 3.02304, 0.02267),
    (6.5, -9.35571, 3.02436, 0.02279),
    (6.6, -9.33738, 3.02559, 0.02290),
    (6.7, -9.3206, 3.02671, 0.02300),
    (6.8, -9.30569, 3.02770, 0.02309),
    (6.9, -9.29298, 3.02854, 0.02317),
    (7.0, -9.28223, 3.02925, 0.02323),
    (7.1, -9.27348, 3.02982, 0.02328),
    (7.2, -9.26596, 3.03031, 0.02333),
    (7.3, -9.259, 3.03077, 0.02337),
    (7.4, -9.25227, 3.03121, 0.02341),
    (7.5, -9.24569, 3.03164, 0.02345),
    (7.6, -9.23917, 3.03207, 0.02349),
    (7.7, -9.2325, 3.03250, 0.02353),
    (7.8, -9.22524, 3.03297, 0.02357),
    (7.9, -9.21674, 3.03352, 0.02363),
    (8.0, -9.20653, 3.03418, 0.02369),
    (8.1, -9.194, 3.03499, 0.02376),
    (8.2, -9.17811, 3.03601, 0.02386),
    (8.3, -9.1586, 3.03726, 0.02398),
    (8.4, -9.13471, 3.03877, 0.02412),
    (8.5, -9.10576, 3.04060, 0.02430),
    (8.6, -9.07273, 3.04267, 0.02450),
    (8.7, -9.03463, 3.04502, 0.02473),
    (8.8, -8.99153, 3.04766, 0.02499),
    (8.9, -8.94359, 3.05056, 0.02528),
    (9.0, -8.89063, 3.05371, 0.02559),
    (9.1, -8.83238, 3.05711, 0.02594),
    (9.2, -8.76935, 3.06073, 0.02632),
    (9.3, -8.7, 3.06463, 0.02673),
    (9.4, -8.62384, 3.06882, 0.02717),
    (9.5, -8.53989, 3.07335, 0.02766),
    (9.6, -8.44741, 3.07822, 0.02820),
    (9.7, -8.34641, 3.08343, 0.02878),
    (9.8, -8.23591, 3.08899, 0.02941),
    (9.9, -8.11546, 3.09490, 0.03010),
    (10.0, -7.98473, 3.10115, 0.03084),
    (10.1, -7.84313, 3.10774, 0.03163),
    (10.2, -7.68753, 3.11478, 0.03249),
    (10.3, -7.52487, 3.12194, 0.03339),
    (10.4, -7.34661, 3.12956, 0.03436),
    (10.5, -7.15505, 3.13755, 0.03539),
    (10.6, -6.94862, 3.14594, 0.03649),
    (10.7, -6.72696, 3.15480, 0.03767),
    (10.8, -6.488, 3.16421, 0.03892),
    (10.9, -6.23018, 3.17431, 0.04026),
    (11.0, -5.95427, 3.18511, 0.04167),
    (11.1, -5.65803, 3.19678, 0.04318),
    (11.2, -5.34238, 3.20940, 0.04476),
    (11.3, -5.01257, 3.22288, 0.04641),
    (11.4, -4.66632, 3.23747, 0.04813),
    (11.5, -4.30695, 3.25321, 0.04991),
    (11.6, -3.93684, 3.27021, 0.05172),
    (11.7, -3.55874, 3.28850, 0.05355),
    (11.8, -3.17325, 3.30812, 0.05538),
    (11.9, -2.78424, 3.32888, 0.05716),
    (12.0, -2.39278, 3.35068, 0.05886),
    (12.1, -1.99774, 3.37357, 0.06048),
    (12.2, -1.60061, 3.39737, 0.06198),
    (12.3, -1.20217, 3.42195, 0.06333),
    (12.4, -0.80367, 3.44709, 0.06451),
    (12.5, -0.40565, 3.47256, 0.06549),
    (12.6, -0.01031, 3.49815, 0.06625),
    (12.7, 0.3806, 3.52364, 0.06678),
    (12.8, 0.76499, 3.54891, 0.06706),
    (12.9, 1.13945, 3.57386, 0.06711),
    (13.0, 1.50222, 3.59840, 0.06691),
    (13.1, 1.85194, 3.62245, 0.06650),
    (13.2, 2.18619, 3.64592, 0.06587),
    (13.3, 2.50413, 3.66882, 0.06504),
    (13.4, 2.80525, 3.69114, 0.06405),
    (13.5, 3.09022, 3.71287, 0.06290),
    (13.6, 3.36118, 3.73399, 0.06161),
    (13.7, 3.62157, 3.75444, 0.06022),
    (13.8, 3.87396, 3.77416, 0.05873),
    (13.9, 4.11749, 3.79315, 0.05719),
    (14.0, 4.35011, 3.81145, 0.05559),
    (14.1, 4.56945, 3.82900, 0.05397),
    (14.2, 4.77433, 3.84584, 0.05235),
    (14.3, 4.96414, 3.86198, 0.05073),
    (14.4, 5.13909, 3.87749, 0.04913),
    (14.5, 5.2981, 3.89231, 0.04756),
    (14.6, 5.44325, 3.90654, 0.04604),
    (14.7, 5.57543, 3.92018, 0.04456),
    (14.8, 5.6951, 3.93320, 0.04314),
    (14.9, 5.80339, 3.94563, 0.04179),
    (15.0, 5.90249, 3.95755, 0.04050),
    (15.1, 5.99336, 3.96889, 0.03928),
    (15.2, 6.0775, 3.97969, 0.03814),
    (15.3, 6.15583, 3.98992, 0.03706),
    (15.4, 6.22908, 3.99958, 0.03606),
    (15.5, 6.29865, 4.00875, 0.03512),
    (15.6, 6.36415, 4.01735, 0.03424),
    (15.7, 6.4263, 4.02543, 0.03343),
    (15.8, 6.48536, 4.03302, 0.03268),
    (15.9, 6.54169, 4.04018, 0.03198),
    (16.0, 6.59542, 4.04692, 0.03133),
    (16.1, 6.64681, 4.05328, 0.03073),
    (16.2, 6.6957, 4.05925, 0.03017),
    (16.3, 6.74265, 4.06490, 0.02965),
    (16.4, 6.78716, 4.07020, 0.02917),
    (16.5, 6.8294, 4.07518, 0.02873),
    (16.6, 6.86979, 4.07989, 0.02831),
    (16.7, 6.90795, 4.08430, 0.02792),
    (16.8, 6.94429, 4.08846, 0.02757),
    (16.9, 6.97871, 4.09237, 0.02723),
    (17.0, 7.01215, 4.09615, 0.02691),
    (17.1, 7.04355, 4.09968, 0.02662),
    (17.2, 7.07364, 4.10304, 0.02634),
    (17.3, 7.1021, 4.10620, 0.02609),
    (17.4, 7.12898, 4.10917, 0.02585),
    (17.5, 7.15374, 4.11190, 0.02563),
    (17.6, 7.17768, 4.11452, 0.02542),
    (17.7, 7.19942, 4.11690, 0.02523),
    (17.8, 7.21959, 4.11910, 0.02506),
    (17.9, 7.23844, 4.12115, 0.02490),
    (18.0, 7.25598, 4.12306, 0.02475),
    (18.1, 7.27216, 4.12481, 0.02462),
    (18.2, 7.28713, 4.12643, 0.02449),
    (18.3, 7.3009, 4.12793, 0.02438),
    (18.4, 7.31381, 4.12932, 0.02427),
    (18.5, 7.32667, 4.13071, 0.02417),
    (18.6, 7.3385, 4.13199, 0.02407),
    (18.7, 7.35001, 4.13323, 0.02398),
    (18.8, 7.36129, 4.13445, 0.02389),
    (18.9, 7.37245, 4.13565, 0.02380),
    (19.0, 7.38352, 4.13685, 0.02371),
)

FATOR_VOLUME_LAUDO = 0.52   # elipsoide, o mesmo das máscaras do us.yml
FATOR_VOLUME_LIU = 0.71     # Lambert, o da curva de Liu 2021
FATOR_VOLUME_JOUSTRA = math.pi / 6  # elipsoide, o da curva de Joustra 2015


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
    fator: float | None = None     # testículo: fator de volume que a curva usa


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


def _baco_rosenberg(dias, sexo, x):
    meses = dias / DIAS_MES
    if meses >= 180:
        if sexo is None:
            raise ErroEntrada("baço (Rosenberg 1991) dos 15 aos 20 anos depende do sexo: informe --sexo")
        grupo, (p10, med, p90, lim) = f"15–20 anos, sexo {sexo}", ROSENBERG1991_BACO_15_20[sexo]
    else:
        grupo, _, _, p10, med, p90, lim = next(g for g in ROSENBERG1991_BACO if g[1] <= meses < g[2])
    fx = ">limite" if x > lim else ("<P10" if x < p10 else (">P90" if x > p90 else "P10–P90"))
    return Resultado("referencia", faixa=fx, direcao=1 if x > lim else 0,
                     limites={"P10": p10, "P50": med, "P90": p90, "limite superior": lim},
                     esperado=med, grupo=grupo)


def _tireoide_zimmermann(dias, sexo, x):
    ano = int(dias // DIAS_ANO)
    p50, p97 = ZIMMERMANN2004_IDADE[ano][sexo]
    dp = math.log(p97 / p50) / inv_phi(0.97)
    z = (math.log(x) - math.log(p50)) / dp
    p = 100 * phi(z)
    return Resultado("percentil", percentil=p, z=z, direcao=1 if p > 97 else 0,
                     limites={"P50": p50, "P97": p97}, esperado=p50, grupo=f"{ano} anos, sexo {sexo}")


def _lms_z(x, L, M, S):
    return math.log(x / M) / S if L == 0 else ((x / M) ** L - 1) / (L * S)


def _lms_x(z, L, M, S):
    return M * math.exp(S * z) if L == 0 else M * (1 + L * S * z) ** (1 / L)


def _resultado_lms(z, L, M, S, volta=lambda v: v, baixo=2.5, alto=97.5, grupo=None):
    p = 100 * phi(z)
    d = -1 if p < baixo else (+1 if p > alto else 0)
    zb, za = inv_phi(baixo / 100), inv_phi(alto / 100)
    lim = {f"P{fmt_p(baixo)}": volta(_lms_x(zb, L, M, S)), "P50": volta(M),
           f"P{fmt_p(alto)}": volta(_lms_x(za, L, M, S))}
    return Resultado("percentil", percentil=p, z=z, direcao=d, limites=lim,
                     esperado=volta(M), grupo=grupo)


def _rim_obrycki2023(dias, sexo, x_cm):
    meses = int(dias // DIAS_MES)
    if meses < 12:
        L, M, S = OBRYCKI2023_LACTENTE[meses][7:]
        grupo = f"{meses}–{meses + 1} meses, sexos juntos"
    else:
        if sexo is None:
            raise ErroEntrada("a curva obrycki2023 de rim depende do sexo a partir de 1 ano: informe --sexo")
        ano = int(dias // DIAS_ANO)
        L, M, S = OBRYCKI2023_IDADE[ano][sexo][7:]
        grupo = f"{ano}–{ano + 1} anos, sexo {sexo}"
    z = _lms_z(x_cm * 10, L, M, S)
    return _resultado_lms(z, L, M, S, volta=lambda v: v / 10, grupo=grupo)


def _tireoide_hirtz(dias, sexo, x):
    a = dias / DIAS_ANO
    i = min(int(a), 17)
    t = a - i
    va, vb = HIRTZ2024_IDADE[i][sexo], HIRTZ2024_IDADE[i + 1][sexo]
    vals = [p + (q - p) * t for p, q in zip(va, vb)]
    r = _tabela_centis(CENTIS_HIRTZ, vals, x, 3, 97)
    r.direcao = 1 if r.direcao > 0 else 0       # só o aumento tem uso clínico, como na OMS
    r.grupo = f"{br(a, 1)} anos (interpolado entre {i} e {i + 1}), sexo {sexo}"
    return r


def _testiculo_joustra(dias, sexo, vol):
    a = dias / DIAS_ANO
    k = min(int(round((a - 0.6) * 10, 9)), len(JOUSTRA2015_US) - 2)
    (a0, *p0), (a1, *p1) = JOUSTRA2015_US[k], JOUSTRA2015_US[k + 1]
    t = (a - a0) / (a1 - a0)
    L, M, S = (u + (v - u) * t for u, v in zip(p0, p1))
    y = math.log10(vol + 0.5) + 3
    z = _lms_z(y, L, M, S)
    k52 = FATOR_VOLUME_LAUDO / FATOR_VOLUME_JOUSTRA   # limites no volume do laudo (0,52)
    return _resultado_lms(z, L, M, S, volta=lambda v: k52 * (10 ** (v - 3) - 0.5))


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
           "da própria Tabela 1 do artigo entre P27 e P79 depois dos 6 anos", _testiculo_liu,
           FATOR_VOLUME_LIU))

_reg(Curva("rosenberg1991", "baco", "cm", 0, 20 * DIAS_ANO,
           "Rosenberg 1991, AJR 157:119", "Tabela 2 (P10, mediana, P90, limite superior sugerido)",
           False, "aumentado só acima do limite superior sugerido pelos autores; sexo exigido "
           "dos 15 aos 20 anos", _baco_rosenberg))
_reg(Curva("zimmermann2004", "tireoide", "cm³", 6 * DIAS_ANO, 13 * DIAS_ANO,
           "Zimmermann 2004 (OMS/ICCIDD), Am J Clin Nutr 79:231", "Tabela 3 (P50 e P97 por idade e sexo)",
           True, "log-normal com DP constante, como no artigo; corte de aumento no P97; volume "
           "pela fórmula de Brunn (0,479 por lobo); 6 a 12 anos completos", _tireoide_zimmermann))

_reg(Curva("obrycki2023", "rim", "cm", 0, 19 * DIAS_ANO,
           "Obrycki 2023, Pediatr Nephrol 38:1765", "Tabelas 1 (L, M, S por ano e sexo) e 3 (por mês, até 1 ano)",
           False, "LMS publicado por faixa (ano completo; mês completo no 1º ano, sexos juntos), "
           "sem interpolar entre faixas; curva feita com a média dos dois rins, aplicada a cada rim; "
           "corte P2,5–P97,5", _rim_obrycki2023))
_reg(Curva("hirtz2024", "tireoide", "cm³", 6 * DIAS_ANO, 18 * DIAS_ANO,
           "Hirtz 2025 (KiGGS, online 2024), J Clin Endocrinol Metab 110:e382",
           "Tabela 4 (P3–P97 por idade e sexo)", True,
           "centis tabelados com uma casa decimal (abaixo do P10 a resolução do percentil é grosseira); "
           "interpolação linear na idade entre linhas; corte de aumento no P97; volume pela fórmula "
           "de Brunn (0,479 por lobo), sem istmo; 6 a 17 anos", _tireoide_hirtz))
_reg(Curva("joustra2015", "testiculo", "cm³", 0.6 * DIAS_ANO, 19 * DIAS_ANO + 1,
           "Joustra 2015, Acta Paediatr 104:e271", "Tabela S1 do suplemento (L, M, S por 0,1 ano, ultrassom)",
           False, "curva feita com a média dos dois testículos, aplicada a cada um; volume da curva "
           "π/6 × três eixos; corte P2,5–P97,5; percentil por idade não substitui o estadiamento "
           "puberal; 0,6 a 19 anos", _testiculo_joustra, FATOR_VOLUME_JOUSTRA))

PADRAO = {"rim": "obrycki2023", "figado": "waelti2021", "baco": "waelti2021",
          "testiculo": "joustra2015", "tireoide": "hirtz2024"}
# Liu 2021 fica só por escolha explícita: a equação se afasta da própria
# Tabela 1 do artigo depois dos 6 anos (RELATORIO.md).
PENDENTES: dict[str, str] = {}

PLAUSIVEL = {  # (mínimo, máximo) na unidade de entrada, para aviso de unidade
    "rim": (2.5, 15.0), "figado": (3.0, 22.0), "baco": (2.5, 20.0),
    "testiculo": (0.2, 6.5), "bexiga": (1.0, 1500.0), "tireoide": (0.3, 6.0),
    "utero": (0.5, 10.0), "ovario": (0.3, 6.0), "parede": (0.3, 15.0),
}
NOMES = {"rim_d": "Rim direito", "rim_e": "Rim esquerdo", "figado": "Lobo hepático direito",
         "baco": "Baço", "testiculo_d": "Testículo direito", "testiculo_e": "Testículo esquerdo",
         "tireoide": "Tireoide"}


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
    if medida not in ("bexiga", "parede") and lo <= v / 10 <= hi:
        return f"valor {br(v)} fora do plausível em cm; provavelmente digitado em mm ({br(v / 10)} cm?)"
    return f"valor {br(v)} fora da faixa plausível ({br(lo)}–{br(hi)})"


def ler_eixos(texto: str, nome: str = "testículo") -> tuple[float, float, float]:
    partes = re.split(r"\s*[x×X*]\s*", str(texto).strip())
    if len(partes) != 3:
        raise ErroEntrada(f"{nome} espera três eixos em cm, ex.: 3,8x2,4x2,0 (recebido {texto!r})")
    return tuple(ler_numero(p) for p in partes)


def avaliar(medida: str, dias: float, sexo: str | None, valor: float, escolha: str | None = None) -> dict:
    """Avalia um valor já na unidade da curva (cm; testículo: volume pelo fator da curva, em cm³)."""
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


def avaliar_parede(espessura_mm: float, replecao: str | None) -> dict:
    """Jequier 1987: limite superior 5 mm (vazia) e 3 mm (distendida), sem depender da idade."""
    rep = None if replecao is None else str(replecao).strip().lower()
    if rep in ("vazia", "vazio", "v"):
        rep = "vazia"
    elif rep in ("cheia", "distendida", "repleta", "c"):
        rep = "cheia"
    elif rep is not None:
        raise ErroEntrada(f"repleção vesical inválida: {replecao!r} (use vazia ou cheia)")
    out = {"curva": "jequier1987", "fonte": "Jequier 1987, AJR 149:563", "espessura_mm": espessura_mm,
           "replecao": rep, "limites_mm": JEQUIER1987_LIMITE_MM, "avisos": []}
    if rep:
        out["direcao"] = 1 if espessura_mm > JEQUIER1987_LIMITE_MM[rep] else 0
    elif espessura_mm > JEQUIER1987_LIMITE_MM["vazia"]:
        out["direcao"] = 1
    elif espessura_mm <= JEQUIER1987_LIMITE_MM["cheia"]:
        out["direcao"] = 0
    else:
        out["direcao"] = None
        out["avisos"].append("entre 3 e 5 mm o resultado depende da repleção: informe --replecao vazia ou cheia")
    return out


def referencia_pelvica(dias: float, utero=None, ovario_d=None, ovario_e=None) -> dict:
    """Só valor de referência (média ± DP por idade): Herter 2002 (útero de 1 a 13
    anos; ovário de 2 a 13 anos, média dos dois ovários) e Cohen 1993 (cada ovário,
    até 24 meses). Sem corte de alteração: as séries são pequenas e o estádio
    puberal pesa mais que a idade."""
    meses = int(dias // DIAS_MES)
    anos = int(dias // DIAS_ANO)
    out = {"avisos": ["referência por idade apenas; telarca e estádio de Tanner pesam mais que a idade"]}
    if utero is not None:
        c, l, a = utero
        vol = c * l * a * FATOR_UTERO_OVARIO
        item = {"eixos": utero, "volume": round(vol, 2)}
        if anos in HERTER2002_IDADE:
            n, med, dp, mediana = HERTER2002_IDADE[anos][:4]
            item["referencia"] = {"curva": "herter2002", "grupo": f"{anos} anos", "n": n,
                                  "media": med, "dp": dp, "mediana": mediana}
        else:
            item["referencia"] = None
            out["avisos"].append(f"útero: Herter 2002 cobre 1 a 13 anos (idade {fmt_idade(dias)})")
        out["utero"] = item
    ovs = {k: v for k, v in (("d", ovario_d), ("e", ovario_e)) if v is not None}
    if ovs:
        vols = {k: v[0] * v[1] * v[2] * FATOR_UTERO_OVARIO for k, v in ovs.items()}
        item = {"eixos": ovs, "volumes": {k: round(v, 2) for k, v in vols.items()}}
        if meses <= 24 and anos < 2:
            g = next(g for g in COHEN1993_OVARIO if g[1] <= meses <= g[2])
            item["referencia"] = {"curva": "cohen1993", "grupo": g[0], "n": g[3], "media": g[4],
                                  "dp": g[5], "intervalo_publicado": g[6], "por": "cada ovário"}
        elif anos in HERTER2002_IDADE:
            n, med, dp, mediana = HERTER2002_IDADE[anos][4:]
            item["media_dos_ovarios"] = round(sum(vols.values()) / len(vols), 2)
            item["referencia"] = {"curva": "herter2002", "grupo": f"{anos} anos", "n": n, "media": med,
                                  "dp": dp, "mediana": mediana, "por": "média dos dois ovários"}
            if len(vols) == 1:
                out["avisos"].append("Herter 2002 usa a média dos dois ovários; só um foi informado")
        else:
            item["referencia"] = None
            out["avisos"].append(f"ovário: referência só até 13 anos (idade {fmt_idade(dias)})")
        out["ovarios"] = item
    return out


# --------------------------------------------------------------------------
# Cálculo e texto
# --------------------------------------------------------------------------

def _ordem(r: dict) -> str:
    if r["percentil"] is not None:
        p = r["percentil"]
        return "P" + (f"{p:.0f}" if 1 <= p <= 99 else fmt_p(round(p, 1)))
    return r["faixa"]


def _medias(saida, dias, sexo, curvas):
    """Com os dois rins ou os dois testículos, avalia também a média: é a
    medida com que Obrycki 2023 e Joustra 2015 montaram as curvas."""
    res = {r["medida"]: r for r in saida["resultados"]}
    for base, nome in (("rim", "Média renal"), ("testiculo", "Média testicular")):
        d, e = res.get(f"{base}_d"), res.get(f"{base}_e")
        if not (d and e):
            continue
        item = {"medida": f"{base}_media", "nome": nome, "avisos": []}
        try:
            if base == "rim":
                v = (d["valor"] + e["valor"]) / 2
                item.update(valor=round(v, 2), unidade="cm")
            else:
                v = (d["volume_curva"] + e["volume_curva"]) / 2
                item.update(valor=round((d["valor"] + e["valor"]) / 2, 2), unidade="cm³",
                            volume_curva=round(v, 2), fator_curva=d["fator_curva"])
            item.update(avaliar(base, dias, sexo, v, curvas.get(base)))
            item["ordem"] = _ordem(item)
            saida["resultados"].append(item)
        except ErroEntrada as ex:
            saida["erros"].append({"medida": item["medida"], "erro": str(ex)})


def calcular(idade: str, sexo: str | None = None, medidas: dict | None = None,
             curvas: dict | None = None) -> dict:
    dias = ler_idade(idade)
    sexo = ler_sexo(sexo)
    medidas = medidas or {}
    curvas = curvas or {}
    saida = {"idade": fmt_idade(dias), "idade_dias": round(dias, 1), "sexo": sexo,
             "resultados": [], "bexiga": None, "pelve": None, "parede_vesical": None, "erros": []}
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
                fator = _curva("testiculo", curvas.get(medida)).fator
                item.update(valor=round(prod * FATOR_VOLUME_LAUDO, 2), unidade="cm³", eixos=eixos,
                            volume_curva=round(prod * fator, 2), fator_curva=round(fator, 4))
                if sexo == "F":
                    raise ErroEntrada("testículo informado com sexo feminino")
                item.update(avaliar(medida, dias, sexo, prod * fator, curvas.get(medida)))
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
    _medias(saida, dias, sexo, curvas)
    ld, le = medidas.get("tireoide_ld"), medidas.get("tireoide_le")
    if ld not in (None, "") or le not in (None, ""):
        try:
            if ld in (None, "") or le in (None, ""):
                raise ErroEntrada("tireoide: informe os dois lobos (três eixos em cm cada)")
            lobos = []
            for t in (ld, le):
                eixos = ler_eixos(t, "lobo tireoidiano")
                for e in eixos:
                    av = _aviso_unidade("tireoide", e)
                    if av:
                        raise ErroEntrada(av)
                lobos.append(eixos)
            vols = [e[0] * e[1] * e[2] * FATOR_TIREOIDE for e in lobos]
            item = {"medida": "tireoide", "nome": "Tireoide", "avisos": [], "valor": round(sum(vols), 2),
                    "unidade": "cm³", "lobos": lobos, "volumes_lobos": [round(v, 2) for v in vols]}
            item.update(avaliar("tireoide", dias, sexo, sum(vols), curvas.get("tireoide")))
            # Sem curva escolhida: mostra também a OMS quando a idade cabe nela,
            # para o texto apontar a divergência (aumentado pela OMS, normal pelo KiGGS)
            if not curvas.get("tireoide") and item["curva"] == "hirtz2024":
                try:
                    item["oms"] = avaliar("tireoide", dias, sexo, sum(vols), "zimmermann2004")
                except ErroEntrada:
                    item["oms"] = None
            item["ordem"] = _ordem(item)
            saida["resultados"].append(item)
        except ErroEntrada as e:
            saida["erros"].append({"medida": "tireoide", "erro": str(e)})
    ut, od, oe = medidas.get("utero"), medidas.get("ovario_d"), medidas.get("ovario_e")
    if any(v not in (None, "") for v in (ut, od, oe)):
        try:
            if sexo == "M":
                raise ErroEntrada("útero/ovário informado com sexo masculino")
            def eixos(v, nome, medida):
                if v in (None, ""):
                    return None
                e = ler_eixos(v, nome)
                for x in e:
                    av = _aviso_unidade(medida, x)
                    if av:
                        raise ErroEntrada(f"{nome}: {av}")
                return e
            saida["pelve"] = referencia_pelvica(dias, eixos(ut, "útero", "utero"),
                                                eixos(od, "ovário direito", "ovario"),
                                                eixos(oe, "ovário esquerdo", "ovario"))
        except ErroEntrada as e:
            saida["erros"].append({"medida": "pelve", "erro": str(e)})
    pv = medidas.get("parede_vesical")
    if pv not in (None, ""):
        try:
            v = ler_numero(pv)
            av = _aviso_unidade("parede", v)
            if av:
                raise ErroEntrada(av)
            saida["parede_vesical"] = avaliar_parede(v, medidas.get("replecao"))
        except ErroEntrada as e:
            saida["erros"].append({"medida": "parede_vesical", "erro": str(e)})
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
    if r["tipo"] == "referencia":
        return ("acima do limite superior para a idade" if r["direcao"] > 0
                else "dentro do limite para a idade")
    if r["tipo"] == "percentil":
        if r["percentil"] is None:
            lado = "abaixo" if r["faixa"].startswith("<") else "acima"
            corte = r["faixa"][2:]
            return f"{lado} do percentil {corte} para a idade"
        p = r["percentil"]
        if p < 1:
            return "abaixo do percentil 1 para a idade"
        if p > 99:
            return "acima do percentil 99 para a idade"
        if r["direcao"]:   # perto do corte, o inteiro arredondado esconderia de que lado está
            chaves = list(r["limites"])
            corte = chaves[0] if r["direcao"] < 0 else chaves[-1]     # "P2,5", "P97,5"
            c = float(corte[1:].replace(",", "."))
            if (r["direcao"] < 0 and round(p, 1) >= c) or (r["direcao"] > 0 and round(p, 1) <= c):
                return f"{'abaixo' if r['direcao'] < 0 else 'acima'} do percentil {corte[1:]} para a idade"
            return f"no percentil {br(p, 1)} para a idade"
        return f"no percentil {p:.0f} para a idade"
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
    rm = res.get("rim_media")
    if rm:
        analise.append(f"Comprimento renal médio de {br(rm['valor'])} cm, {_posicao(rm)}.")
    rins = [res[k] for k in ("rim_d", "rim_e") if k in res and res[k]["direcao"]]
    ambos = len(rins) == 2 and rins[0]["direcao"] == rins[1]["direcao"]
    if rins or (rm and rm["direcao"]):
        nota_orgaos.append("renal")
    if ambos:
        conclusao.append("Rins de dimensões " + ("reduzidas" if rins[0]["direcao"] < 0 else "aumentadas")
                         + " para a idade.")
    else:
        for r in rins:
            conclusao.append(f"{r['nome']} de dimensões "
                             + ("reduzidas" if r["direcao"] < 0 else "aumentadas") + " para a idade.")
    if rm and rm["direcao"] and not ambos:
        conclusao.append("Comprimento renal médio " + ("reduzido" if rm["direcao"] < 0 else "aumentado")
                         + " para a idade.")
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
    r = res.get("tireoide")
    if r:
        oms = r.get("oms")
        if oms and oms["direcao"] > 0 and not r["direcao"]:
            analise.append(f"Volume tireoidiano total de {br(r['valor'], 2)} cm³, acima do percentil 97 "
                           f"para a idade pela referência da OMS (2004), porém {_posicao(r)[:-len(' para a idade')]} "
                           "pela referência do KiGGS (2024), mais recente.")
            conclusao.append("Volume tireoidiano aumentado para a idade pela referência da OMS, "
                             "porém normal pela referência mais recente (KiGGS).")
        else:
            analise.append(f"Volume tireoidiano total de {br(r['valor'], 2)} cm³, {_posicao(r)}.")
            if r["direcao"] > 0:
                conclusao.append("Volume tireoidiano aumentado para a idade.")
    pel = saida.get("pelve")
    if pel:
        if "utero" in pel:
            c, l, a = (br(e) for e in pel["utero"]["eixos"])
            analise.append(f"Útero medindo {c} x {l} x {a} cm, com volume de {br(pel['utero']['volume'], 2)} cm³.")
        for lado, nome in (("d", "Ovário direito"), ("e", "Ovário esquerdo")):
            if "ovarios" in pel and lado in pel["ovarios"]["eixos"]:
                c, l, a = (br(e) for e in pel["ovarios"]["eixos"][lado])
                analise.append(f"{nome} medindo {c} x {l} x {a} cm, com volume de "
                               f"{br(pel['ovarios']['volumes'][lado], 2)} cm³.")
    for lado in ("d", "e"):
        r = res.get(f"testiculo_{lado}")
        if r:
            c, l, a = (br(e) for e in r["eixos"])
            analise.append(f"{r['nome']} medindo {c} x {l} x {a} cm, com volume estimado de "
                           f"{br(r['valor'], 2)} cm³, {_posicao(r)}.")
    tm = res.get("testiculo_media")
    if tm:
        analise.append(f"Volume testicular médio de {br(tm['valor'], 2)} cm³, {_posicao(tm)}.")
    tes = [res[k] for k in ("testiculo_d", "testiculo_e") if k in res and res[k]["direcao"]]
    ambos = len(tes) == 2 and tes[0]["direcao"] == tes[1]["direcao"]
    if ambos:
        conclusao.append("Testículos de volume " + ("reduzido" if tes[0]["direcao"] < 0 else "aumentado")
                         + " para a idade.")
    else:
        for r in tes:
            conclusao.append(f"{r['nome']} de volume "
                             + ("reduzido" if r["direcao"] < 0 else "aumentado") + " para a idade.")
    if tm and tm["direcao"] and not ambos:
        conclusao.append("Volume testicular médio " + ("reduzido" if tm["direcao"] < 0 else "aumentado")
                         + " para a idade.")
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
    pv = saida.get("parede_vesical")
    if pv:
        analise.append(f"Paredes vesicais com espessura de {br(pv['espessura_mm'])} mm"
                       + (" (bexiga vazia)" if pv["replecao"] == "vazia" else
                          " (bexiga distendida)" if pv["replecao"] == "cheia" else "") + ".")
        if pv["direcao"] == 1:
            conclusao.append("Espessamento parietal vesical.")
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
            linhas.append(f"  volume da curva (fator {br(r['fator_curva'], 4)}): {br(r['volume_curva'], 2)} cm³")
        o = r.get("oms")
        if o:
            p = o["percentil"]
            ordem = "<P1" if p < 1 else (">P99" if p > 99 else f"P{fmt_p(round(p, 1))}")
            alt = " ALTERADO (aumentado)" if o["direcao"] > 0 else ""
            linhas.append(f"  pela OMS: {ordem} [zimmermann2004; P50 {br(o['limites']['P50'], 2)}, "
                          f"P97 {br(o['limites']['P97'], 2)}]{alt}")
    pel = saida.get("pelve")
    if pel:
        for chave, nome in (("utero", "Útero"), ("ovarios", "Ovários")):
            it = pel.get(chave)
            if not it:
                continue
            vol = (br(it["volume"], 2) if chave == "utero"
                   else ", ".join(f"{k.upper()} {br(v, 2)}" for k, v in it["volumes"].items()))
            ref = it["referencia"]
            if ref:
                extra = (f"; intervalo publicado {br(ref['intervalo_publicado'][0], 2)}–"
                         f"{br(ref['intervalo_publicado'][1], 2)}" if "intervalo_publicado" in ref else
                         f"; mediana {br(ref['mediana'], 2)}")
                por = f", {ref['por']}" if ref.get("por") else ""
                linhas.append(f"{nome}: {vol} cm³ = só referência [{ref['curva']}; {ref['grupo']}, n {ref['n']}{por}: "
                              f"média {br(ref['media'], 2)} ± {br(ref['dp'], 2)}{extra}]")
            else:
                linhas.append(f"{nome}: {vol} cm³ = sem referência para a idade")
        for a in pel["avisos"]:
            linhas.append(f"  AVISO: {a}")
    pv = saida.get("parede_vesical")
    if pv:
        est = {1: " ALTERADO", 0: "", None: " (indeterminado)"}[pv["direcao"]]
        linhas.append(f"Parede vesical: {br(pv['espessura_mm'])} mm [jequier1987; limite 5 mm vazia, 3 mm cheia]{est}")
        for a in pv["avisos"]:
            linhas.append(f"  AVISO: {a}")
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
    ap.add_argument("--tireoide-ld", help="lobo direito, três eixos em cm (AP x LL x CC)")
    ap.add_argument("--tireoide-le", help="lobo esquerdo, três eixos em cm")
    ap.add_argument("--utero", help="três eixos em cm (só referência)")
    ap.add_argument("--ovario-d", help="três eixos em cm (só referência)")
    ap.add_argument("--ovario-e", help="três eixos em cm (só referência)")
    ap.add_argument("--parede-vesical", help="espessura da parede vesical (mm)")
    ap.add_argument("--replecao", help="repleção vesical na medida da parede: vazia ou cheia")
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
               "bexiga_pre": a.bexiga_pre, "bexiga_pos": a.bexiga_pos,
               "tireoide_ld": a.tireoide_ld, "tireoide_le": a.tireoide_le, "utero": a.utero,
               "ovario_d": a.ovario_d, "ovario_e": a.ovario_e,
               "parede_vesical": a.parede_vesical, "replecao": a.replecao}
    try:
        saida = calcular(a.idade, a.sexo, medidas, curvas)
    except ErroEntrada as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2
    print(json.dumps(saida, ensure_ascii=False, indent=2) if a.json else texto(saida, not a.sem_laudo))
    return 1 if saida["erros"] else 0


if __name__ == "__main__":
    sys.exit(main())
