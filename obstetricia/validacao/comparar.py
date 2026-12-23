"""Compara os percentis do script com os lidos nos sites e gera CSV + resumo.

Uso: python3 comparar.py <saida_dir> fetalmed_doppler.json barcelona_doppler.json fetalmed_biometria.json
"""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import percentis as p  # noqa: E402

CORTES = (3, 5, 10, 90, 95, 97)


def ler_site(txt):
    """'P41', '41', 'P>97', '<1', '1.53' -> (valor, sinal)."""
    if txt is None:
        return None, ""
    s = str(txt).replace(" ", "").replace("P", "").replace(",", ".")
    m = re.fullmatch(r"([<>]?)(\d+(?:\.\d+)?)", s)
    if not m:
        return None, ""
    return float(m.group(2)), m.group(1)


def classe(pct, k):
    return pct < k


def linha(fonte, medida, curva, s, d, valor, site_txt, script_pct, script_z=None, site_z=None):
    site, sinal = ler_site(site_txt)
    if site is None:
        return None
    if sinal == ">" and script_pct > site:
        dif = 0.0
    elif sinal == "<" and script_pct < site:
        dif = 0.0
    else:
        dif = abs(script_pct - site)
    arred = int(script_pct + 0.5)
    trocas = [k for k in CORTES if not sinal and classe(arred, k) != classe(site, k)]
    return {"site": fonte, "medida": medida, "curva": curva, "ig": f"{s}s{d}d", "valor": valor,
            "percentil_site": site_txt, "percentil_script": round(script_pct, 2),
            "z_site": site_z, "z_script": None if script_z is None else round(script_z, 3),
            "dif_pp": round(dif, 2), "troca_corte": "/".join(f"P{k}" for k in trocas)}


def doppler(fonte, casos):
    out = []
    for c in casos:
        m = c["medida"]
        if m == "pvs_acm":
            continue
        curva = p.PADRAO[m]
        v = c["valor"]
        if m == "rcp" and fonte == "fetalmed":
            v = round(c["acm"] / c["au"], 2)
        try:
            r = p.avaliar(m, (c["s"], c["d"]), v, curva)
        except p.ErroIG:
            continue
        lin = linha(fonte, m, curva, c["s"], c["d"], v, c["site"]["v"], r["percentil"], r["z"])
        if lin:
            out.append(lin)
    return out


def mom(casos):
    out = []
    for c in casos:
        if c["medida"] != "pvs_acm":
            continue
        site, _ = ler_site(c["site"]["v"])
        r = p.avaliar("pvs_acm", (c["s"], c["d"]), c["valor"])
        req = p.avaliar("pvs_acm", (c["s"], c["d"]), c["valor"], "mari2000eq")
        if site is None:
            continue
        out.append({"site": "barcelona", "medida": "pvs_acm", "ig": f"{c['s']}s{c['d']}d",
                    "valor": c["valor"], "mom_site": site, "mom_tabela": r["mom"],
                    "mom_equacao": req["mom"], "resultado_site": c["site"].get("res")})
    return out


def biometria(casos):
    out = []
    for c in casos:
        m, curva = c["medida"], c["curva"]
        s, d = c["s"], c["d"]
        if m == "peso":
            peso, _ = p.peso_hadlock1985(*(c["mm"][k] / 10 for k in ("dbp", "cc", "ca", "cf")))
            try:
                r = p.avaliar("peso", (s, d), round(peso), "hadlock1991")
            except p.ErroIG:
                continue
            pct_s, z_s, ev = c["site"]["peso"]
            lin = linha("fetalmed", "peso", "hadlock1991", s, d, round(peso), pct_s, r["percentil"],
                        r["z"], ler_site(z_s.replace("−", "-").replace("+", ""))[0] if z_s else None)
            if lin:
                lin["peso_site_g"] = ev
                out.append(lin)
            continue
        v = c["mm"][m] / (10 if curva == "hadlock1984" else 1)
        un = "cm" if curva == "hadlock1984" else "mm"
        try:
            r = p.avaliar(m, (s, d), v, curva, unidade=un)
        except p.ErroIG:
            continue
        pct_s, z_s = c["site"][m]
        zs = None
        try:
            zs = float(z_s.replace("−", "-"))
        except (ValueError, AttributeError):
            pass
        lin = linha("fetalmed", m, curva, s, d, v, pct_s, r["percentil"], r["z"], zs)
        if lin:
            out.append(lin)
    return out


def resumo(linhas):
    from collections import defaultdict
    g = defaultdict(list)
    for l in linhas:
        g[(l["site"], l["medida"], l["curva"])].append(l)
    res = []
    for k, ls in sorted(g.items()):
        difs = [l["dif_pp"] for l in ls]
        zd = [abs(l["z_site"] - l["z_script"]) for l in ls if l.get("z_site") is not None]
        res.append({"site": k[0], "medida": k[1], "curva": k[2], "n": len(ls),
                    "erro_medio_pp": round(sum(difs) / len(difs), 2), "erro_max_pp": max(difs),
                    "trocas_corte": sum(1 for l in ls if l["troca_corte"]),
                    "dif_z_max": round(max(zd), 3) if zd else None})
    return res


if __name__ == "__main__":
    dst = sys.argv[1]
    fm, bc, bio = (json.load(open(f)) for f in sys.argv[2:5])
    linhas = doppler("fetalmed", fm) + doppler("barcelona", bc) + biometria(bio)
    campos = ["site", "medida", "curva", "ig", "valor", "percentil_site", "percentil_script",
              "z_site", "z_script", "dif_pp", "troca_corte", "peso_site_g"]
    with open(os.path.join(dst, "casos_validacao.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(linhas)
    moms = mom(bc)
    with open(os.path.join(dst, "casos_validacao_mom.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(moms[0].keys()))
        w.writeheader()
        w.writerows(moms)
    rs = resumo(linhas)
    json.dump({"resumo": rs}, open(os.path.join(dst, "resumo.json"), "w"), ensure_ascii=False, indent=1)
    for r in rs:
        print(r)
    dt = [abs(m["mom_site"] - m["mom_tabela"]) for m in moms]
    de = [abs(m["mom_site"] - m["mom_equacao"]) for m in moms]
    print("MoM n", len(moms), "dif max tabela", max(dt), "dif max equacao", max(de))
