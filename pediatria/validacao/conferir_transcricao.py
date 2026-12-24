#!/usr/bin/env python3
"""Confere as tabelas de medidas.py contra o XML de acesso aberto dos artigos
(Europe PMC, fullTextXML). Os XML não ficam no repositório; baixe-os e passe
os caminhos:

    python3 conferir_transcricao.py obrycki2022.xml waelti2021.xml

Fontes: https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9023417/fullTextXML
        https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8194166/fullTextXML
"""
import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import medidas as m  # noqa: E402


def tabela(caminho, rotulo):
    raiz = ET.parse(caminho).getroot()
    for tw in raiz.iter("table-wrap"):
        if "".join(tw.find("label").itertext()).strip() == rotulo:
            return [[" ".join("".join(c.itertext()).split()) for c in tr if c.tag in ("td", "th")]
                    for tr in tw.iter("tr")]
    raise SystemExit(f"{rotulo} não encontrada em {caminho}")


def main(obr, wae):
    dif = 0
    linhas = tabela(obr, "Table 2")[1:]
    for i in range(0, len(linhas), 2):
        ano = int(linhas[i][0].split("–")[0])
        for sexo, vals in (("M", linhas[i][2:]), ("F", linhas[i + 1][1:])):
            if tuple(float(v) for v in vals) != m.OBRYCKI2022_IDADE[ano][sexo]:
                print("DIFERENTE Obrycki", ano, sexo)
                dif += 1
    for rot, tab in (("Table 1", m.WAELTI2021_FIGADO), ("Table 4", m.WAELTI2021_BACO)):
        for xml, nosso in zip(tabela(wae, rot)[2:], tab):
            if (float(xml[3]), float(xml[4]), float(xml[7]), float(xml[8])) != nosso[3:7] or int(xml[2]) != nosso[2]:
                print("DIFERENTE Waelti", rot, xml[0])
                dif += 1
    print("transcrição idêntica ao XML" if not dif else f"{dif} linhas diferentes")
    return 1 if dif else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
