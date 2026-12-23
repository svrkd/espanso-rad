"""Gera casos sintéticos (sem dados de pacientes) para validação externa.
Valores escolhidos pela curva do script em percentis-alvo, concentrados
perto dos cortes clínicos 3, 5, 10, 90, 95 e 97, cobrindo a faixa de IG."""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import percentis as p

ALVOS = [2, 3, 4, 5, 6, 9, 10, 11, 50, 89, 90, 91, 94, 95, 96, 97, 98]


def inverso(medida, curva, g, pct):
    c = p.CURVAS[f"{medida}:{curva}"]
    lo, hi = 1e-4, 10000.0
    for _ in range(100):
        mid = (lo + hi) / 2
        r = c.calcular(g, mid)
        if r.percentil < pct:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def igs(a, b, n):
    out = []
    for i in range(n):
        g = a + (b - a) * i / (n - 1)
        s = int(g); d = int(round((g - s) * 7))
        if d == 7: s, d = s + 1, 0
        out.append((s, d))
    return out


def casos(medida, curva, faixa, casas, n_ig=10, alvos=ALVOS):
    out = []
    for i, (s, d) in enumerate(igs(*faixa, n_ig)):
        g = s + d / 7
        for a in alvos[i % 4::4]:
            out.append({"medida": medida, "s": s, "d": d,
                        "valor": round(inverso(medida, curva, g, a), casas), "alvo": a})
    return out


def casos_mom(faixa, n_ig=10):
    out = []
    moms = [1.0, 1.25, 1.28, 1.30, 1.48, 1.50, 1.52, 1.54, 1.56]
    for i, (s, d) in enumerate(igs(*faixa, n_ig)):
        med = p.CURVAS["pvs_acm:mari2000"].calcular(s + d / 7, 1).esperado
        for m in moms[i % 2::2]:
            out.append({"medida": "pvs_acm", "s": s, "d": d, "valor": round(m * med, 1), "alvo": m})
    return out


def rcp_pares(casos_rcp):
    for c in casos_rcp:  # IP AU fixo 1,00 => RCP = IP ACM
        c["au"], c["acm"] = 1.0, c["valor"]
    return casos_rcp


if __name__ == "__main__":
    site = sys.argv[1]
    lo = 24 if site == "fetalmed" else 20
    allc = []
    allc += casos("ip_au", "arduini1990", (lo, 41.86), 2)
    allc += casos("ip_acm", "baschat2003", (lo, 40.86), 2)
    allc += rcp_pares(casos("rcp", "baschat2003", (lo, 40.86), 2))
    allc += casos("ip_ut", "gomez2008", (max(lo, 11), 41), 2)
    if site == "barcelona":
        allc += casos_mom((18, 40))
    json.dump(allc, open(sys.argv[2], "w"))
    from collections import Counter
    print(len(allc), Counter(c["medida"] for c in allc))
