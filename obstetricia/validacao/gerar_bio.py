import json, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import percentis as p
from gerar_casos import inverso, igs, ALVOS
random.seed(7)
UNI = {"hadlock1984": 10.0, "snijders1994": 1.0, "intergrowth2014": 1.0}  # fator para mm
out = []
for curva, faixa in (("hadlock1984", (14, 40)), ("snijders1994", (14, 39.86)), ("intergrowth2014", (14, 40))):
    for m in ("dbp", "cc", "ca", "cf"):
        for i, (s, d) in enumerate(igs(*faixa, 9)):
            g = s + d / 7
            base = {mm: round(inverso(mm, curva, g, 50) * UNI[curva]) for mm in ("dbp", "cc", "ca", "cf")}
            for a in ALVOS[i % 4::4]:
                v = inverso(m, curva, g, a) * UNI[curva]
                c = dict(base); c[m] = round(v)
                out.append({"curva": curva, "medida": m, "s": s, "d": d, "mm": c, "alvo": a})
# peso (Hadlock 1985 + 1991): biometria proporcional para cobrir P1-P99
for i, (s, d) in enumerate(igs(20, 40, 12)):
    g = s + d / 7
    for a in (3, 5, 10, 50, 90, 95, 97):
        f = 1 + (a - 50) / 50 * 0.09
        c = {mm: round(inverso(mm, "hadlock1984", g, 50) * 10 * f) for mm in ("dbp", "cc", "ca", "cf")}
        out.append({"curva": "hadlock1991", "medida": "peso", "s": s, "d": d, "mm": c, "alvo": a})
json.dump(out, open(sys.argv[1], "w"))
from collections import Counter
print(len(out), Counter((c["curva"], c["medida"]) for c in out))
