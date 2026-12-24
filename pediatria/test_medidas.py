"""Testes: cada curva reproduz a tabela ou equação publicada no próprio artigo.

Rodar: python3 -m unittest -v pediatria/test_medidas.py
"""
import csv
import json
import math
import os
import subprocess
import sys
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import medidas as m  # noqa: E402

ANO = m.DIAS_ANO


class TestEntrada(unittest.TestCase):
    def test_idade(self):
        self.assertAlmostEqual(m.ler_idade("8a4m"), 8 * ANO + 4 * m.DIAS_MES)
        self.assertAlmostEqual(m.ler_idade("8,5"), 8.5 * ANO)
        self.assertAlmostEqual(m.ler_idade("20d"), 20)
        self.assertAlmostEqual(m.ler_idade("1a2m10d"), ANO + 2 * m.DIAS_MES + 10)
        for ruim in ("", "8x", "a", "3s2d"):
            with self.assertRaises(m.ErroEntrada):
                m.ler_idade(ruim)

    def test_virgula_e_eixos(self):
        self.assertEqual(m.ler_numero("8,9"), 8.9)
        self.assertEqual(m.ler_eixos("3,8x2,4 x 2,0"), (3.8, 2.4, 2.0))
        with self.assertRaises(m.ErroEntrada):
            m.ler_eixos("3,8x2,4")

    def test_sexo(self):
        self.assertEqual(m.ler_sexo("masculino"), "M")
        with self.assertRaises(m.ErroEntrada):
            m.ler_sexo("x")


class TestObrycki(unittest.TestCase):
    def test_centis_publicados(self):
        """Cada valor da Tabela 2 devolve exatamente o seu centil."""
        for ano, por_sexo in m.OBRYCKI2022_IDADE.items():
            for sexo, vals in por_sexo.items():
                for c, v in zip(m.CENTIS_OBRYCKI, vals):
                    r = m.avaliar("rim", (ano + 0.5) * ANO, sexo, v / 10)
                    self.assertAlmostEqual(r["percentil"], c, places=6, msg=(ano, sexo, c))

    def test_sem_extrapolacao(self):
        r = m.avaliar("rim", 5.5 * ANO, "M", 6.97)   # P2,5 = 6,98
        self.assertEqual((r["faixa"], r["direcao"], r["percentil"]), ("<P2,5", -1, None))
        r = m.avaliar("rim", 5.5 * ANO, "M", 9.29)   # P97,5 = 9,28
        self.assertEqual((r["faixa"], r["direcao"]), (">P97,5", 1))

    def test_ano_completo_e_faixa(self):
        a = m.avaliar("rim", 3 * ANO - 1, "F", 7.0)["grupo"]
        b = m.avaliar("rim", 3 * ANO, "F", 7.0)["grupo"]
        self.assertEqual((a, b), ("2–3 anos, sexo F", "3–4 anos, sexo F"))
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("rim", 19 * ANO, "F", 10)
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("rim", 5 * ANO, None, 8)

    def test_monotonia(self):
        for por_sexo in m.OBRYCKI2022_IDADE.values():
            for vals in por_sexo.values():
                self.assertEqual(list(vals), sorted(vals))


class TestWaelti(unittest.TestCase):
    def test_grupos_e_bordas(self):
        for tab, medida in ((m.WAELTI2021_FIGADO, "figado"), (m.WAELTI2021_BACO, "baco")):
            ant = 0
            for grupo, sup, n, media, dp, p5, p95 in tab:
                meio = (ant + sup) / 2 * m.DIAS_MES
                self.assertEqual(m.avaliar(medida, meio, None, p5)["direcao"], 0)
                self.assertEqual(m.avaliar(medida, meio, None, p95)["direcao"], 0)
                self.assertEqual(m.avaliar(medida, meio, None, p5 - 0.01)["direcao"], -1)
                self.assertEqual(m.avaliar(medida, meio, None, p95 + 0.01)["direcao"], 1)
                # limite superior do grupo pertence ao próprio grupo ("> a até b")
                self.assertEqual(m.avaliar(medida, sup * m.DIAS_MES, None, p95)["limites"]["P95"], p95)
                ant = sup

    def test_fora_da_faixa(self):
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("baco", 18.5 * ANO, None, 10)


class TestLiu(unittest.TestCase):
    def z_resumo(self, idade, c, l, a):
        """Equação como impressa no resumo de Liu 2021, independente do código."""
        x = idade
        return ((math.log10(c * l * a * 0.71) - (-0.3524 - 0.01759 * x + 0.009417 * x ** 2 - 0.0001840 * x ** 3))
                / (0.1059 + 0.01434 * x - 0.0005324 * x ** 2))

    def test_equacao(self):
        for idade, eixos in ((0.5, (1.0, 0.7, 0.6)), (6, (1.4, 0.9, 0.7)), (12, (3.0, 2.0, 1.6)),
                             (17, (4.5, 2.8, 2.4))):
            prod = eixos[0] * eixos[1] * eixos[2]
            r = m.avaliar("testiculo", idade * ANO, "M", prod * 0.71, "liu2021")
            self.assertAlmostEqual(r["z"], self.z_resumo(idade, *eixos), places=9)

    def test_media_tabela1_plausivel(self):
        """Média log-normal derivada da equação fica perto da média da Tabela 1
        de 0 a 6 anos: checagem de transcrição. Depois dos 7 anos a equação se
        afasta da própria Tabela 1 (ver RELATORIO.md), por isso não entra aqui."""
        tab1 = {0: 0.435, 2: 0.535, 4: 0.635, 5: 0.64, 6: 0.715}
        for ano, media in tab1.items():
            x = ano + 0.5
            mu = sum(c * x ** i for i, c in enumerate(m.LIU2021_MEDIA))
            dp = sum(c * x ** i for i, c in enumerate(m.LIU2021_DP))
            esperada = 10 ** mu * math.exp((dp * math.log(10)) ** 2 / 2)
            self.assertLess(abs(esperada / media - 1), 0.25, msg=(ano, esperada, media))

    def test_pendente(self):
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("testiculo", 10 * ANO, "M", 1)   # padrão Joustra ainda pendente


class TestBexiga(unittest.TestCase):
    def test_iccs(self):
        b = m.avaliar_bexiga(6.2 * ANO, 180, 30)
        self.assertEqual((b["capacidade_esperada_ml"], b["direcao"]), (210, 0))
        self.assertEqual(m.avaliar_bexiga(6.2 * ANO, 180, 31)["direcao"], 1)      # > 30 ml
        self.assertEqual(m.avaliar_bexiga(6.2 * ANO, 100, 22)["direcao"], 1)      # 22% > 21%
        self.assertEqual(m.avaliar_bexiga(8 * ANO, 200, 20)["direcao"], 0)
        self.assertEqual(m.avaliar_bexiga(8 * ANO, 200, 21)["direcao"], 1)        # 7–12: > 20 ml
        self.assertEqual(m.avaliar_bexiga(12.9 * ANO, None, 10)["capacidade_esperada_ml"], 390)
        with self.assertRaises(m.ErroEntrada):
            m.avaliar_bexiga(3.9 * ANO, 100, 10)
        self.assertTrue(m.avaliar_bexiga(8 * ANO, 100, 5)["avisos"])             # 37% da esperada


class TestZimmermann(unittest.TestCase):
    def test_p50_p97(self):
        for ano, por_sexo in m.ZIMMERMANN2004_IDADE.items():
            for sexo, (p50, p97) in por_sexo.items():
                r = m.avaliar("tireoide", (ano + 0.5) * ANO, sexo, p50)
                self.assertAlmostEqual(r["percentil"], 50, places=6)
                r = m.avaliar("tireoide", (ano + 0.5) * ANO, sexo, p97)
                self.assertAlmostEqual(r["percentil"], 97, places=4)
                self.assertEqual(r["direcao"], 0)
                self.assertEqual(m.avaliar("tireoide", (ano + 0.5) * ANO, sexo, p97 * 1.001)["direcao"], 1)

    def test_dp_log_quase_constante(self):
        """O artigo diz que o DP na escala log não depende da idade: a razão
        P97/P50 das linhas transcritas deve ser estável (checagem de transcrição)."""
        for sexo in ("M", "F"):
            r = [p97 / p50 for p50, p97 in (v[sexo] for v in m.ZIMMERMANN2004_IDADE.values())]
            self.assertLess(max(r) - min(r), 0.03, msg=(sexo, r))

    def test_faixa_e_formula(self):
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("tireoide", 5.9 * ANO, "M", 2)
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("tireoide", 8 * ANO, None, 2)
        s = m.calcular("8a", "M", {"tireoide_ld": "1x1x3", "tireoide_le": "1x1x3"})
        self.assertAlmostEqual(s["resultados"][0]["valor"], round(2 * 3 * 0.479, 2))


class TestRosenberg(unittest.TestCase):
    def test_limites(self):
        for grupo, ini, fim, p10, med, p90, lim in m.ROSENBERG1991_BACO:
            dias = (ini + fim) / 2 * m.DIAS_MES
            self.assertEqual(m.avaliar("baco", dias, None, lim, "rosenberg1991")["direcao"], 0)
            self.assertEqual(m.avaliar("baco", dias, None, lim + 0.01, "rosenberg1991")["direcao"], 1)
        self.assertEqual(m.avaliar("baco", 16 * ANO, "M", 12.5, "rosenberg1991")["direcao"], 0)
        self.assertEqual(m.avaliar("baco", 16 * ANO, "F", 12.5, "rosenberg1991")["direcao"], 1)
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("baco", 16 * ANO, None, 12, "rosenberg1991")


class TestReferencias(unittest.TestCase):
    def test_parede(self):
        self.assertEqual(m.avaliar_parede(3.0, "cheia")["direcao"], 0)
        self.assertEqual(m.avaliar_parede(3.1, "cheia")["direcao"], 1)
        self.assertEqual(m.avaliar_parede(5.0, "vazia")["direcao"], 0)
        self.assertEqual(m.avaliar_parede(5.1, None)["direcao"], 1)
        self.assertIsNone(m.avaliar_parede(4.0, None)["direcao"])

    def test_pelve(self):
        r = m.referencia_pelvica(9.5 * ANO, (3.5, 1.5, 1.2), (2, 1, 1), (2, 1, 1))
        self.assertEqual(r["utero"]["referencia"]["media"], 3.43)
        self.assertEqual(r["ovarios"]["referencia"]["curva"], "herter2002")
        r = m.referencia_pelvica(14 * m.DIAS_MES, None, (2, 1, 1), None)
        self.assertEqual(r["ovarios"]["referencia"]["grupo"], "13–24 meses")
        self.assertIsNone(m.referencia_pelvica(14 * ANO, (6, 3, 3))["utero"]["referencia"])
        s = m.calcular("9a", "F", {"utero": "3,5x1,5x1,2"})
        self.assertEqual(s["laudo"]["conclusao"], [])   # só referência: nunca vira conclusão


class TestLaudo(unittest.TestCase):
    def test_nota_so_quando_rim_ou_figado_alterado(self):
        s = m.calcular("8a", "M", {"rim_d": "8,8", "baco": "12"})
        self.assertIsNone(s["laudo"]["nota"])
        self.assertEqual(s["laudo"]["conclusao"], ["Esplenomegalia."])
        s = m.calcular("8a", "M", {"rim_d": "11", "rim_e": "11", "figado": "16"})
        self.assertIn("renal e hepático", s["laudo"]["nota"])
        self.assertEqual(s["laudo"]["conclusao"][0], "Rins de dimensões aumentadas para a idade.")

    def test_frases(self):
        s = m.calcular("8a", "M", {"rim_d": "8,79"})
        self.assertEqual(s["laudo"]["analise"], ["Rim direito medindo 8,8 cm no eixo bipolar, no percentil 50 para a idade."])
        s = m.calcular("8a", None, {"figado": "12"})
        self.assertEqual(s["laudo"]["analise"][0],
                         "Lobo hepático direito medindo 12,0 cm no eixo craniocaudal, dentro da faixa normal para a idade.")

    def test_unidade_trocada(self):
        s = m.calcular("6a", "M", {"rim_d": "78"})
        self.assertIn("mm", s["erros"][0]["erro"])

    def test_cli_json(self):
        out = subprocess.run([sys.executable, os.path.join(AQUI, "medidas.py"), "--idade", "8a",
                              "--sexo", "M", "--rim-d", "8,79", "--json"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(json.loads(out.stdout)["resultados"][0]["ordem"], "P50")


class TestCasosValidacao(unittest.TestCase):
    def test_csv(self):
        """Casos de validação/casos.csv: esperado derivado da tabela do artigo."""
        caminho = os.path.join(AQUI, "validacao", "casos.csv")
        with open(caminho, encoding="utf-8") as f:
            casos = list(csv.DictReader(f))
        self.assertGreater(len(casos), 100)
        for c in casos:
            r = m.avaliar(c["medida"], float(c["idade_dias"]), c["sexo"] or None, float(c["valor"]),
                          "liu2021" if c["medida"] == "testiculo" else None)
            self.assertEqual(r["direcao"], int(c["lado_esperado"]), msg=c)
            if c["percentil_esperado"]:
                self.assertLessEqual(abs(r["percentil"] - float(c["percentil_esperado"])), 1.0, msg=c)


if __name__ == "__main__":
    unittest.main()
