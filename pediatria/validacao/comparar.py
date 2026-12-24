#!/usr/bin/env python3
"""Roda medidas.py sobre casos.csv e resume por medida: casos, erro médio e
máximo do percentil (pontos percentuais), trocas de lado no corte."""
import csv
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
import medidas as m  # noqa: E402


def main():
    res = {}
    with open(os.path.join(AQUI, "casos.csv"), encoding="utf-8") as f:
        for c in csv.DictReader(f):
            r = m.avaliar(c["medida"], float(c["idade_dias"]), c["sexo"] or None, float(c["valor"]),
                          c["curva"])
            d = res.setdefault(f'{c["medida"]}:{c["curva"]}', {"n": 0, "erros": [], "trocas": 0})
            d["n"] += 1
            if c["lado_esperado"] != "" and r["direcao"] != int(c["lado_esperado"]):
                d["trocas"] += 1
            if c["percentil_esperado"] and r["percentil"] is not None:
                d["erros"].append(abs(r["percentil"] - float(c["percentil_esperado"])))
    print("| Medida | Casos | Erro médio (pp) | Erro máximo (pp) | Trocas de lado |")
    print("|---|--:|--:|--:|--:|")
    for k, d in res.items():
        e = d["erros"]
        med = f"{sum(e) / len(e):.4f}" if e else "—"
        mx = f"{max(e):.4f}" if e else "—"
        print(f"| {k} | {d['n']} | {med} | {mx} | {d['trocas']} |")


if __name__ == "__main__":
    main()
