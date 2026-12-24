#!/usr/bin/env python3
"""Gera validacao/casos.csv: casos sintéticos (sem dados de pacientes) cujo
resultado esperado sai direto da tabela ou equação do artigo, sem passar pela
lógica de medidas.py (só reaproveita as tabelas transcritas, conferidas contra
o XML dos artigos por conferir_transcricao.py).

Concentração perto dos cortes clínicos: em cada grupo, valores exatamente nos
centis publicados e 0,01 cm (0,005 cm³) dentro e fora dos centis extremos.
"""
import csv
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
import medidas as m  # noqa: E402

ANO = 365.25
MES = ANO / 12


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def linhas():
    # Rim (Obrycki 2022, Tabela 2): todos os centis + bordas, por ano e sexo
    for ano, por_sexo in m.OBRYCKI2022_IDADE.items():
        for sexo, vals in por_sexo.items():
            dias = round((ano + 0.37) * ANO, 1)
            for c, v in zip(m.CENTIS_OBRYCKI, vals):
                yield ("rim", "obrycki2022", dias, sexo, round(v / 10, 4), c, 0, f"T2 {ano} {sexo} P{c}")
            yield ("rim", "obrycki2022", dias, sexo, round(vals[0] / 10 - 0.01, 4), "", -1, f"T2 {ano} {sexo} <P2,5")
            yield ("rim", "obrycki2022", dias, sexo, round(vals[-1] / 10 + 0.01, 4), "", 1, f"T2 {ano} {sexo} >P97,5")
    # Fígado e baço (Waelti 2021, Tabelas 1 e 4)
    for medida, tab in (("figado", m.WAELTI2021_FIGADO), ("baco", m.WAELTI2021_BACO)):
        ant = 0
        for grupo, sup, n, media, dp, p5, p95 in tab:
            for dias in (round((ant + sup) / 2 * MES, 1), round(sup * MES - 0.5, 1)):
                for v, lado, nota in ((p5, 0, "=P5"), (p95, 0, "=P95"), (p5 + 0.01, 0, "P5+"),
                                      (p95 - 0.01, 0, "P95-"), (p5 - 0.01, -1, "<P5"), (p95 + 0.01, 1, ">P95")):
                    yield (medida, "waelti2021", dias, "", round(v, 4), "", lado, f"{grupo} {nota}")
            ant = sup
    # Tireoide (Zimmermann 2004, Tabela 3): P50 e P97 exatos, 1% acima do P97
    for ano, por_sexo in m.ZIMMERMANN2004_IDADE.items():
        for sexo, (p50, p97) in por_sexo.items():
            dias = round((ano + 0.6) * ANO, 1)
            yield ("tireoide", "zimmermann2004", dias, sexo, p50, 50, 0, f"T3 {ano} {sexo} P50")
            yield ("tireoide", "zimmermann2004", dias, sexo, p97, 97, 0, f"T3 {ano} {sexo} P97")
            yield ("tireoide", "zimmermann2004", dias, sexo, round(p97 * 1.01, 4), "", 1, f"T3 {ano} {sexo} >P97")
            yield ("tireoide", "zimmermann2004", dias, sexo, round(p97 * 0.99, 4), "", 0, f"T3 {ano} {sexo} <P97")
    # Testículo (Liu 2021): equação do resumo, idades de 0 a 18 anos
    zc = {3: -1.880794, 5: -1.644854, 10: -1.281552, 50: 0.0, 90: 1.281552, 95: 1.644854, 97: 1.880794}
    for i in range(37):
        x = i * 0.5 if i < 36 else 17.99
        mu = -0.3524 - 0.01759 * x + 0.009417 * x ** 2 - 0.0001840 * x ** 3
        dp = 0.1059 + 0.01434 * x - 0.0005324 * x ** 2
        for c, z in zc.items():
            yield ("testiculo", "liu2021", round(x * ANO, 1), "M", round(10 ** (mu + z * dp), 6), c, 0, f"Liu x={x} P{c}")
        for z, lado in ((-1.96 - 0.02, -1), (-1.96 + 0.02, 0), (1.96 - 0.02, 0), (1.96 + 0.02, 1)):
            yield ("testiculo", "liu2021", round(x * ANO, 1), "M", round(10 ** (mu + z * dp), 6),
                   round(100 * phi(z), 3), lado, f"Liu x={x} z={z:+.2f}")

    # Rim (Obrycki 2023, Tabelas 1 e 3): centis impressos (independentes do LMS)
    # e bordas ±0,1 mm em torno de P2,5 e P97,5 calculados pelo LMS
    def lms_x(z, L, M, S):
        return M * (1 + L * S * z) ** (1 / L)
    grupos = [(round((mes + 0.5) * MES, 1), "", lin, f"T3 {mes}m") for mes, lin in m.OBRYCKI2023_LACTENTE.items()]
    grupos += [(round((ano + 0.37) * ANO, 1), sx, lin, f"T1 {ano} {sx}")
               for ano, ps in m.OBRYCKI2023_IDADE.items() for sx, lin in ps.items()]
    for dias, sexo, lin, nome in grupos:
        L, M, S = lin[7:]
        for c, v in zip(m.CENTIS_OBRYCKI, lin[:7]):
            # no centil extremo impresso o lado fica indefinido (arredondamento de 0,1 mm)
            lado = "" if c in (2.5, 97.5) else 0
            yield ("rim", "obrycki2023", dias, sexo, round(v / 10, 4), c, lado, f"{nome} P{c} impresso")
        for z, lado in ((-1.959964, -1), (1.959964, 1)):
            x = lms_x(z, L, M, S)
            yield ("rim", "obrycki2023", dias, sexo, round((x - 0.1 * lado) / 10, 5), "", 0, f"{nome} dentro do corte")
            yield ("rim", "obrycki2023", dias, sexo, round((x + 0.1 * lado) / 10, 5), "", lado, f"{nome} fora do corte")
    # Tireoide (Hirtz 2024, Tabela 4): centis nas idades exatas da tabela e ±0,01 mL no P97
    for ano, por_sexo in m.HIRTZ2024_IDADE.items():
        if ano == 18:
            continue
        for sexo, vals in por_sexo.items():
            for c, v in zip(m.CENTIS_HIRTZ, vals):
                if vals.count(v) == 1:
                    yield ("tireoide", "hirtz2024", ano * ANO, sexo, v, c, 0, f"T4 {ano} {sexo} P{c}")
            yield ("tireoide", "hirtz2024", ano * ANO, sexo, round(vals[-1] + 0.01, 3), "", 1, f"T4 {ano} {sexo} >P97")
            yield ("tireoide", "hirtz2024", ano * ANO, sexo, round(vals[-1] - 0.01, 3), "", 0, f"T4 {ano} {sexo} <P97")
    # Testículo (Joustra 2015, Tabela S1): pontos da grade a cada 0,5 ano,
    # volume no centil pela fórmula do suplemento e ±0,02 z em torno dos cortes
    zc = {3: -1.880794, 10: -1.281552, 50: 0.0, 90: 1.281552, 97: 1.880794}
    for idade, L, M, S in m.JOUSTRA2015_US:
        if round(idade * 10) % 5:
            continue
        def vol(z):
            return 10 ** (M * (1 + L * S * z) ** (1 / L) - 3) - 0.5
        dias = round(idade * ANO, 3)
        for c, z in zc.items():
            yield ("testiculo", "joustra2015", dias, "M", round(vol(z), 6), c, 0, f"S1 {idade} P{c}")
        for z, lado in ((-1.96 - 0.02, -1), (-1.96 + 0.02, 0), (1.96 - 0.02, 0), (1.96 + 0.02, 1)):
            yield ("testiculo", "joustra2015", dias, "M", round(vol(z), 6), round(100 * phi(z), 3), lado,
                   f"S1 {idade} z={z:+.2f}")


def main():
    caminho = os.path.join(AQUI, "casos.csv")
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["medida", "curva", "idade_dias", "sexo", "valor", "percentil_esperado", "lado_esperado", "origem"])
        n = 0
        for lin in linhas():
            w.writerow(lin)
            n += 1
    print(f"{n} casos em {caminho}")


if __name__ == "__main__":
    main()
