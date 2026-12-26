"""Testes: cada curva reproduz a tabela publicada no próprio artigo.

Rodar: python3 -m unittest -v obstetricia/test_percentis.py
"""
import json
import math
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import percentis as p  # noqa: E402

Z = {3: -1.8807936081512509, 5: -1.6448536269514722, 10: -1.2815515655446004,
     50: 0.0, 90: 1.2815515655446004, 95: 1.6448536269514722, 97: 1.8807936081512509}


def centil(medida, curva, g, pct):
    """Valor no centil pct, invertendo a curva por bisseção."""
    c = p.CURVAS[f"{medida}:{curva}"]
    lo, hi = 1e-6, 10000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if c.calcular(g, mid).percentil < pct:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


class TabelasPublicadas(unittest.TestCase):
    def conf(self, medida, curva, linhas, centis, tol):
        for g, valores in linhas:
            for pct, esperado in zip(centis, valores):
                with self.subTest(medida=medida, ig=g, centil=pct):
                    self.assertAlmostEqual(centil(medida, curva, g, pct), esperado, delta=tol)

    def test_hadlock1984_tabela3(self):
        # Tabela III: medidas médias (cm) a 20, 30 e 40 semanas.
        for g, vals in ((20.0, (4.6, 17.7, 15.0, 3.3)), (30.0, (7.6, 28.4, 26.1, 5.8)),
                        (40.0, (9.4, 34.6, 35.3, 7.7))):
            for m, v in zip(("dbp", "cc", "ca", "cf"), vals):
                # A equação da CA no rodapé não reproduz a própria Tabela III: fica
                # 0,08 a 0,17 cm abaixo (coeficientes arredondados no artigo).
                tol = 0.17 if m == "ca" else 0.051
                with self.subTest(m=m, g=g):
                    self.assertAlmostEqual(p.CURVAS[f"{m}:hadlock1984"].calcular(g, v).esperado, v, delta=tol)

    def test_hadlock1991_tabela1_mediana(self):
        for g, v in ((20, 331), (30, 1559), (40, 3619)):
            self.assertAlmostEqual(p.CURVAS["peso:hadlock1991"].calcular(g, v).esperado, v, delta=1.0)

    def test_snijders_cc_tabela6(self):
        # Tabela 6 dá a semana 20+0–20+6 pela metade da semana; valores inteiros.
        self.conf("cc", "snijders1994", ((20.5, (162, 175, 189)), (30.5, (266, 287, 309)),
                                         (39.5, (309, 333, 359))), (5, 50, 95), 0.6)

    def test_snijders_cerebelo_tabela7(self):
        self.conf("cerebelo", "snijders1994", ((20.5, (19, 21, 24)), (30.5, (31, 35, 39)),
                                               (39.5, (41, 45, 51))), (5, 50, 95), 0.6)

    def test_chitty_tabelas(self):
        tab = {  # semana: (P3, P10, P50, P90, P97) das Tabelas 1, 2, 3, 5 e 6
            "umero": ((12, (3.7, 4.8, 7.1, 9.5, 10.6)), (20, (27.4, 28.7, 31.5, 34.2, 35.5)),
                      (30, (47.1, 48.6, 51.9, 55.2, 56.7)), (42, (60.8, 62.6, 66.5, 70.4, 72.2))),
            "radio": ((12, (2.2, 3.3, 5.5, 7.8, 8.8)), (20, (22.7, 23.9, 26.7, 29.4, 30.7)),
                      (30, (39.0, 40.6, 43.9, 47.2, 48.7)), (42, (49.8, 51.7, 55.7, 59.7, 61.6))),
            "ulna": ((12, (3.9, 5.0, 7.3, 9.6, 10.7)), (20, (25.3, 26.6, 29.4, 32.2, 33.5)),
                     (30, (44.7, 46.3, 49.8, 53.2, 54.8)), (42, (58.0, 60.0, 64.1, 68.3, 70.3))),
            "tibia": ((12, (4.4, 5.4, 7.6, 9.8, 10.8)), (20, (24.5, 25.8, 28.5, 31.2, 32.5)),
                      (30, (46.1, 47.7, 51.0, 54.3, 55.9)), (42, (61.4, 63.3, 67.4, 71.6, 73.5))),
            "fibula": ((12, (3.6, 4.6, 6.8, 9.0, 10.0)), (20, (23.9, 25.1, 27.9, 30.6, 31.8)),
                       (30, (44.8, 46.4, 49.8, 53.2, 54.8)), (42, (59.5, 61.5, 65.8, 70.0, 72.0))),
        }
        for m, linhas in tab.items():
            self.conf(m, "chitty2002", linhas, (3, 10, 50, 90, 97), 0.11)

    def test_napolitano_atrio_tabela2d(self):
        self.conf("atrio", "napolitano2020", ((15, (4.71, 4.99, 6.94, 8.88, 9.16)),
                                              (25, (3.07, 3.43, 5.94, 8.46, 8.82)),
                                              (36, (1.96, 2.41, 5.54, 8.67, 9.12))),
                  (3, 5, 50, 95, 97), 0.011)

    def test_napolitano_cm_tabela2e(self):
        self.conf("cisterna", "napolitano2020", ((15, (1.71, 1.82, 2.82, 4.36, 4.64)),
                                                 (25, (3.51, 3.72, 5.55, 8.27, 8.76)),
                                                 (30, (3.97, 4.20, 6.22, 9.22, 9.75)),
                                                 (36, (4.32, 4.56, 6.73, 9.92, 10.49))),
                  (3, 5, 50, 95, 97), 0.011)

    def test_arduini_reproduz_tabela(self):
        for g in (20, 30, 39, 42):
            p5, p50, p95 = p.ARDUINI_AU[g]
            c = p.CURVAS["ip_au:arduini1990"]
            self.assertAlmostEqual(c.calcular(g, p5).percentil, 5, places=6)
            self.assertAlmostEqual(c.calcular(g, p50).percentil, 50, places=6)
            self.assertAlmostEqual(c.calcular(g, p95).percentil, 95, places=6)

    def test_gomez_tabela2(self):
        linhas = ((11, (1.18, 1.79, 2.70)), (20, (0.74, 1.10, 1.61)),
                  (34, (0.50, 0.70, 0.99)), (41, (0.47, 0.65, 0.89)))
        self.conf("ip_ut", "gomez2008", [(g, v[:2]) for g, v in linhas], (5, 50), 0.011)
        # O P95 das equações publicadas fica 0,01 a 0,02 acima da Tabela 2
        # (coeficientes arredondados no artigo).
        self.conf("ip_ut", "gomez2008", [(g, v[2:]) for g, v in linhas], (95,), 0.02)

    def test_ebbing_reproduz_tabela(self):
        for m, tab in (("ip_acm", p.EBBING_ACM), ("rcp", p.EBBING_RCP)):
            c = p.CURVAS[f"{m}:ebbing2007"]
            for g in (21, 30, 39):
                for pct, v in zip(p.EBBING_CENTIS, tab[g]):
                    r = c.calcular(g, v)
                    if r.percentil is not None:
                        self.assertAlmostEqual(r.percentil, pct, places=6)

    def test_mari_tabela3(self):
        c = p.CURVAS["pvs_acm:mari2000"]
        for g, med in ((18, 23.2), (30, 40.5), (40, 64.4)):
            r = c.calcular(g, 1.5 * med)
            self.assertAlmostEqual(r.mom, 1.5, places=9)
        self.assertAlmostEqual(c.calcular(31, 1).esperado, (40.5 + 44.4) / 2, places=9)

    def test_mari_equacao_padrao(self):
        # Padrão = equação do texto; MoM lido no Fetal Medicine Barcelona (arredondado a 0,01).
        self.assertEqual(p.PADRAO["pvs_acm"], "mari2000eq")
        for ig, v, mom in (((20, 3), 32.5, 1.26), ((20, 3), 39.0, 1.51), ((37, 4), 85.2, 1.50)):
            r = p.avaliar("pvs_acm", ig, v)
            self.assertAlmostEqual(r["mom"], mom, delta=0.0051)

    def test_bunduki_tabela1(self):
        # Tabela 1 (P2,5/P5/P50) por semana; a equação reproduz com até 0,15 mm.
        self.conf("osso_nasal", "bunduki2003", ((16.5, (3.7, 4.1, 5.9)), (20.5, (4.8, 5.2, 7.0)),
                                                (24.0, (5.8, 6.1, 8.0))), (2.5, 5, 50), 0.16)

    def test_sonek_faixa(self):
        c = p.CURVAS["osso_nasal:sonek2003"]
        self.assertEqual(c.calcular(20, 6.0).faixa, "P5–P50")
        self.assertEqual(c.calcular(20, 4.9).faixa, "<P2,5")


class CasosConhecidos(unittest.TestCase):
    """Casos do usuário lidos no Fetalmed. Tolerância de 1 ponto percentual."""

    def pct(self, medida, ig, v, curva=None):
        return p.avaliar(medida, ig, v, curva)["percentil"]

    def test_39s4d(self):
        self.assertAlmostEqual(self.pct("ip_au", (39, 4), 0.84), 41, delta=1)
        self.assertAlmostEqual(self.pct("ip_acm", (39, 4), 1.24), 30, delta=1)

    def test_38s0d(self):
        self.assertAlmostEqual(self.pct("ip_au", (38, 0), 0.77), 32, delta=1)
        self.assertAlmostEqual(self.pct("ip_acm", (38, 0), 1.91), 87, delta=1)
        self.assertAlmostEqual(self.pct("cc", (38, 0), 35.3), 94, delta=1)
        self.assertAlmostEqual(self.pct("peso", (38, 0), 3530), 76, delta=1)

    def test_rcp(self):
        self.assertAlmostEqual(self.pct("rcp", (39, 4), 1.48), 18, delta=1)
        self.assertAlmostEqual(self.pct("rcp", (38, 0), 2.48), 88, delta=1)

    def test_uterinas_39s4d(self):
        # Fetalmed e Barcelona: média 0,80 = P83.
        self.assertAlmostEqual(self.pct("ip_ut", (39, 4), 0.80), 83, delta=1)


class Seguranca(unittest.TestCase):
    def test_ig_fora_da_faixa(self):
        with self.assertRaises(p.ErroIG):
            p.avaliar("cisterna", (37, 0), 6)
        with self.assertRaises(p.ErroIG):
            p.avaliar("ip_au", (19, 6), 1.2)
        with self.assertRaises(p.ErroIG):
            p.ler_ig("38s7d")

    def test_virgula_decimal(self):
        self.assertEqual(p.ler_numero("35,3"), 35.3)
        self.assertEqual(p.ler_numero("3.530"), 3530)
        self.assertEqual(p.ler_numero("3.530,5"), 3530.5)
        self.assertEqual(p.ler_numero("0.84"), 0.84)
        self.assertEqual(p.ler_ig("38+4"), (38, 4))
        self.assertEqual(p.ler_ig("38s4d"), (38, 4))

    def test_unidade_trocada(self):
        r = p.avaliar("cc", (30, 0), 284)  # digitado em mm, esperado cm
        self.assertTrue(any("unidade provavelmente trocada" in a for a in r["avisos"]))
        r = p.avaliar("umero", (30, 0), 5.2)  # digitado em cm, esperado mm
        self.assertTrue(any("unidade provavelmente trocada" in a for a in r["avisos"]))

    def test_peso_e_rcp_calculados(self):
        s = p.calcular("38s0d", {"cc": "33,5", "ca": "33", "cf": "7,2", "dbp": "9,2",
                                 "ip_au": "0,8", "ip_acm": "1,6"})
        nomes = {r["medida"]: r for r in s["resultados"]}
        self.assertIn("peso", nomes)
        self.assertEqual(nomes["rcp"]["calculada"], "ACM/AU")
        self.assertEqual(nomes["rcp"]["valor"], 2.0)

    def test_cli_json(self):
        out = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "percentis.py"),
                              "--ig", "39s4d", "--ip-au", "0,84", "--json"],
                             capture_output=True, text=True, check=True).stdout
        d = json.loads(out)
        self.assertEqual(d["resultados"][0]["curva"], "arduini1990")


class LiquidoAmniotico(unittest.TestCase):
    def test_moore_tabela6(self):
        c = p.CURVAS["ila:moore1990"]
        for g in (16, 27, 36, 42):
            for pct, v in zip(p.MOORE_CENTIS, p.MOORE_ILA[g]):
                r = c.calcular(g, v)
                if r.percentil is not None:
                    self.assertAlmostEqual(r.percentil, pct, places=6)
        # entrada em cm: 14,7 cm a 24s = P50 (147 mm)
        self.assertAlmostEqual(p.avaliar("ila", (24, 0), 14.7, "moore1990")["percentil"], 50, places=1)

    def test_magann_tabelas(self):
        for m, tab in (("ila", p.MAGANN_ILA), ("mbv", p.MAGANN_MBV)):
            c = p.CURVAS[f"{m}:magann2000"]
            for g in (14, 20, 30, 41):
                for pct, v in zip(p.MAGANN_CENTIS, tab[g]):
                    r = c.calcular(g, v)
                    if r.percentil is not None:
                        self.assertAlmostEqual(r.percentil, pct, places=6)

    def test_magann_17_semanas_sem_p10(self):
        c = p.CURVAS["ila:magann2000"]
        r = c.calcular(17, 6.3)
        self.assertAlmostEqual(r.percentil, 50, places=6)
        self.assertNotIn("P10", r.limites)
        r = c.calcular(17 + 3 / 7, 5.0)  # entre 17 e 18 semanas: P10 de 18 também sai
        self.assertNotIn("P10", r.limites)
        self.assertTrue(5 < r.percentil < 50)

    def test_texto_normal(self):
        t = p.laudo_liquido((32, 0), 12.3, 4.8)
        self.assertTrue(t["analise"].startswith("Líquido amniótico com aspecto e quantidade normais, com "
                                                "índice de líquido amniótico de 12,3 cm (percentil 40) e "
                                                "maior bolsão vertical de 4,8 cm (percentil 50)."))
        self.assertIsNone(t["conclusao"])

    def test_divergencia_entre_criterios(self):
        t = p.laudo_liquido((40, 0), 6.0, 1.8)
        self.assertTrue(t["analise"].startswith("Líquido amniótico em quantidade reduzida pelo critério do "
                                                "maior bolsão vertical, que mede 1,8 cm ("))
        self.assertIn("porém dentro da normalidade pelo critério do índice de líquido amniótico, "
                      "que mede 6,0 cm (", t["analise"])
        self.assertEqual(t["conclusao"], "Oligoâmnio pelo critério do maior bolsão vertical, porém com "
                                         "índice de líquido amniótico dentro da normalidade.")
        t = p.laudo_liquido((30, 0), 18.0, 8.2)
        self.assertEqual(t["conclusao"], "Polidrâmnio pelo critério do maior bolsão vertical, porém com "
                                         "índice de líquido amniótico dentro da normalidade.")
        t = p.laudo_liquido((34, 0), 4.5, 2.6)
        self.assertEqual(t["conclusao"], "Oligoâmnio pelo critério do índice de líquido amniótico, sem atingir "
                                         "o critério pelo maior bolsão vertical, que se encontra abaixo do "
                                         "percentil 5 para a idade gestacional.")

    def test_texto_oligo_e_poli(self):
        self.assertEqual(p.laudo_liquido((40, 0), 4.5, 1.8)["conclusao"], "Oligoâmnio.")
        self.assertIn("quantidade reduzida", p.laudo_liquido((40, 0), 4.5, 1.8)["analise"])
        self.assertEqual(p.laudo_liquido((30, 0), 25, 8.5)["conclusao"], "Polidrâmnio.")
        self.assertEqual(p.laudo_liquido((30, 0), None, 8.0)["conclusao"], "Polidrâmnio.")
        self.assertEqual(p.laudo_liquido((30, 0), 24.0, None)["conclusao"], "Polidrâmnio.")
        self.assertEqual(p.laudo_liquido((30, 0), 5.0, None)["conclusao"], "Oligoâmnio.")
        self.assertEqual(p.laudo_liquido((30, 0), None, 2.0)["conclusao"],
                         "Maior bolsão vertical abaixo do percentil 5 para a idade gestacional.")

    def test_texto_percentil_extremo(self):
        t = p.laudo_liquido((36, 0), 20, 7.5)
        self.assertEqual(t["conclusao"], "Índice de líquido amniótico e maior bolsão vertical acima do "
                                         "percentil 95 para a idade gestacional.")

    def test_fora_da_faixa_usa_corte_absoluto(self):
        t = p.laudo_liquido((13, 0), None, 3)
        self.assertNotIn("percentil", t["analise"])
        self.assertTrue(any("não extrapolo" in n for n in t["notas"]))

    def test_medidas_incoerentes(self):
        with self.assertRaises(p.ErroEntrada):
            p.laudo_liquido((30, 0), 3, 4)
        with self.assertRaises(p.ErroEntrada):
            p.laudo_liquido((30, 0), 50, 2.5)



class TextoBiometria(unittest.TestCase):
    def test_formato(self):
        s = p.calcular("36s0d", {"dbp": "8,4", "cc": "31", "ca": "28,8", "cf": "6,5"})
        self.assertEqual(s["laudo_biometria"], [
            "Diâmetro biparietal medindo 8,4 cm, no percentil 7.",
            "Circunferência cefálica medindo 31,0 cm, no percentil 3.",
            "Circunferência abdominal medindo 28,8 cm, no percentil 1.",
            "Comprimento femoral fetal medindo 6,5 cm, no percentil 3.",
            "Peso fetal estimado (Hadlock): 2.163 gramas (variação de +/- 15%), no percentil 3 para a "
            "idade gestacional.",
        ])

    def test_fora_da_curva_sai_sem_percentil(self):
        s = p.calcular("41s0d", {"cc": "34"})
        self.assertEqual(s["laudo_biometria"], ["Circunferência cefálica medindo 34,0 cm."])
        self.assertTrue(s["erros"])



class TextoDoppler(unittest.TestCase):
    def test_normal_usa_mascara(self):
        s = p.calcular("32s0d", {"ip_au": "0,95", "ip_acm": "1,95", "ip_ut": "0,80"},
                       ir={"ir_acm": "0,82", "ir_au": "0,62"})
        d = s["laudo_doppler"]
        self.assertIn(" IR = 0,82. IP = 1,95 (percentil 44).", d["analise"])
        s2 = p.calcular("32s0d", {"ip_au": "0,95"})
        self.assertIn(" IR = [COMPLETAR]. IP = 0,95 (percentil 44).", s2["laudo_doppler"]["analise"])
        self.assertIn("Artérias uterinas com índice de pulsatilidade médio de 0,80 (percentil 65; normal abaixo "
                      "do percentil 95).", d["analise"])
        self.assertEqual(d["conclusao"], "Estudo Doppler-sonográfico dentro da normalidade para a fase da gestação.")

    def test_alterado_usa_frases_do_us_yml(self):
        s = p.calcular("36s0d", {"ip_au": "1,25", "ip_acm": "1,05", "ip_ut": "1,10"})
        d = s["laudo_doppler"]
        self.assertEqual(d["conclusao"], "Aumento da resistência ao fluxo nas artérias uterinas e redução da "
                                         "resistência ao fluxo nas artérias cerebrais médias, com centralização "
                                         "hemodinâmica fetal.")
        self.assertTrue(any(l.endswith("caracterizando redistribuição do fluxo sanguíneo fetal.") for l in d["analise"]))

    def test_umbilical_e_anemia(self):
        s = p.calcular("30s0d", {"ip_au": "1,60", "pvs_acm": "75"})
        d = s["laudo_doppler"]
        self.assertEqual(d["conclusao"], "Aumento da resistência ao fluxo nas artérias umbilicais.\nPico de "
                                         "velocidade sistólica da artéria cerebral média aumentado, sugerindo anemia "
                                         "fetal moderada a grave (critério de Mari).")



class MostrarPercentis(unittest.TestCase):
    ARGS = dict(dbp="8,1", cc="29,5", ca="26,1", cf="6,2", ip_au="1,35", ip_acm="1,5", ila="4,5", mbv="2,6")

    def test_so_alterados(self):
        s = p.calcular("32s3d", self.ARGS, mostrar="alterados")
        bio = s["laudo_biometria"]
        self.assertEqual(bio[0], "Diâmetro biparietal medindo 8,1 cm.")
        self.assertEqual(bio[2], "Circunferência abdominal medindo 26,1 cm, no percentil 4.")
        self.assertIn(", no percentil ", bio[4])  # peso sempre mostrado
        dop = s["laudo_doppler"]["analise"]
        self.assertIn(" IR = [COMPLETAR]. IP = 1,50.", dop)
        self.assertTrue(any("(percentil 1; abaixo do percentil 5)" in l for l in dop))

    def test_sem_datacao(self):
        s = p.calcular("32s3d", self.ARGS, sem_datacao=True)
        self.assertTrue(s["laudo_biometria"][4].endswith("(variação de +/- 15%)."))
        self.assertEqual(s["laudo_biometria"][0], "Diâmetro biparietal medindo 8,1 cm.")
        self.assertIn("(percentil", " ".join(s["laudo_doppler"]["analise"]))

    def test_nenhum(self):
        s = p.calcular("32s3d", self.ARGS, mostrar="nenhum")
        self.assertEqual(s["laudo_biometria"][2], "Circunferência abdominal medindo 26,1 cm.")
        self.assertIn(", no percentil ", s["laudo_biometria"][4])

    def test_lista(self):
        s = p.calcular("32s3d", self.ARGS, mostrar={"cc"})
        self.assertEqual(s["laudo_biometria"][1], "Circunferência cefálica medindo 29,5 cm, no percentil 17.")
        self.assertEqual(s["laudo_biometria"][2], "Circunferência abdominal medindo 26,1 cm.")
        self.assertNotIn("percentil", s["laudo_liquido"]["analise"])
        self.assertNotIn("percentil", s["laudo_liquido"]["conclusao"])


class PercentilInformado(unittest.TestCase):
    def test_usa_o_do_relatorio_e_calcula_o_resto(self):
        s = p.calcular("36s0d", {"cc": "31", "ca": "28,8", "cf": "6,5", "ip_au": "1,25", "ip_acm": "1,05",
                                 "ila": "9", "mbv": "2,6"},
                       informados={"cc": "12", "ip_au": ">95", "mbv": "<5"})
        por = {r["medida"]: r for r in s["resultados"]}
        self.assertEqual(por["cc"]["curva"], "informado")
        self.assertEqual(por["cc"]["percentil"], 12)
        self.assertEqual(por["ca"]["curva"], "hadlock1984")
        self.assertIn("Circunferência cefálica medindo 31,0 cm, no percentil 12.", s["laudo_biometria"])
        self.assertTrue(any("acima do percentil 95" in l for l in s["laudo_doppler"]["analise"]))
        self.assertIn("maior bolsão vertical de 2,6 cm (abaixo do percentil 5)", s["laudo_liquido"]["analise"])

    def test_mom_informado(self):
        s = p.calcular("30s0d", {"pvs_acm": "60"}, informados={"pvs_acm": "1,62"})
        self.assertIn("Pico de velocidade sistólica", s["laudo_doppler"]["conclusao"])


if __name__ == "__main__":
    unittest.main()
