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
                    r = m.avaliar("rim", (ano + 0.5) * ANO, sexo, v / 10, "obrycki2022")
                    self.assertAlmostEqual(r["percentil"], c, places=6, msg=(ano, sexo, c))

    def test_sem_extrapolacao(self):
        r = m.avaliar("rim", 5.5 * ANO, "M", 6.97, "obrycki2022")   # P2,5 = 6,98
        self.assertEqual((r["faixa"], r["direcao"], r["percentil"]), ("<P2,5", -1, None))
        r = m.avaliar("rim", 5.5 * ANO, "M", 9.29, "obrycki2022")   # P97,5 = 9,28
        self.assertEqual((r["faixa"], r["direcao"]), (">P97,5", 1))

    def test_ano_completo_e_faixa(self):
        a = m.avaliar("rim", 3 * ANO - 1, "F", 7.0, "obrycki2022")["grupo"]
        b = m.avaliar("rim", 3 * ANO, "F", 7.0, "obrycki2022")["grupo"]
        self.assertEqual((a, b), ("2–3 anos, sexo F", "3–4 anos, sexo F"))
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("rim", 19 * ANO, "F", 10, "obrycki2022")
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("rim", 5 * ANO, None, 8, "obrycki2022")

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



class TestObrycki2023(unittest.TestCase):
    def test_centis_impressos(self):
        """Os centis impressos nas Tabelas 1 e 3 caem a ≤ 0,5 pp do próprio centil
        pelo LMS (só arredondamento de 0,1 mm): confere L, M e S transcritos."""
        for ano, por_sexo in m.OBRYCKI2023_IDADE.items():
            for sexo, linha in por_sexo.items():
                for c, v in zip(m.CENTIS_OBRYCKI, linha[:7]):
                    r = m.avaliar("rim", (ano + 0.5) * ANO, sexo, v / 10)
                    self.assertLess(abs(r["percentil"] - c), 0.5, msg=(ano, sexo, c))
        for mes, linha in m.OBRYCKI2023_LACTENTE.items():
            for c, v in zip(m.CENTIS_OBRYCKI, linha[:7]):
                r = m.avaliar("rim", (mes + 0.5) * m.DIAS_MES, None, v / 10)
                self.assertLess(abs(r["percentil"] - c), 0.5, msg=(mes, c))

    def test_m_igual_mediana(self):
        for por_sexo in m.OBRYCKI2023_IDADE.values():
            for linha in por_sexo.values():
                self.assertEqual(linha[3], linha[8])
        for linha in m.OBRYCKI2023_LACTENTE.values():
            self.assertEqual(linha[3], linha[8])

    def test_faixas_e_sexo(self):
        self.assertEqual(m.avaliar("rim", 11.9 * m.DIAS_MES, None, 6.4)["grupo"], "11–12 meses, sexos juntos")
        self.assertEqual(m.avaliar("rim", ANO, "F", 6.4)["grupo"], "1–2 anos, sexo F")
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("rim", 2 * ANO, None, 7)
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("rim", 19 * ANO, "M", 11)


class TestHirtz(unittest.TestCase):
    def test_centis_nas_idades_da_tabela(self):
        for ano, por_sexo in m.HIRTZ2024_IDADE.items():
            if ano == 18:
                continue
            for sexo, vals in por_sexo.items():
                for c, v in zip(m.CENTIS_HIRTZ, vals):
                    r = m.avaliar("tireoide", ano * ANO, sexo, v)
                    if vals.count(v) == 1:
                        self.assertAlmostEqual(r["percentil"], c, places=6, msg=(ano, sexo, c))
                self.assertEqual(m.avaliar("tireoide", ano * ANO, sexo, vals[-1])["direcao"], 0)
                self.assertEqual(m.avaliar("tireoide", ano * ANO, sexo, vals[-1] + 0.01)["direcao"], 1)
                self.assertEqual(m.avaliar("tireoide", ano * ANO, sexo, vals[0] - 0.01)["direcao"], 0)

    def test_interpolacao_e_faixa(self):
        r = m.avaliar("tireoide", 8.5 * ANO, "M", (2.7 + 3.1) / 2)
        self.assertAlmostEqual(r["percentil"], 50, places=6)
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("tireoide", 5.99 * ANO, "M", 2)
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("tireoide", 18 * ANO, "M", 9)

    def test_monotonia_por_linha(self):
        for por_sexo in m.HIRTZ2024_IDADE.values():
            for vals in por_sexo.values():
                self.assertEqual(list(vals), sorted(vals))


class TestJoustra(unittest.TestCase):
    def sds(self, idade, vol):
        """Fórmula da Tabela S1, independente do código, na idade exata da grade."""
        linha = min(m.JOUSTRA2015_US, key=lambda r: abs(r[0] - idade))
        _, L, M, S = linha
        y = math.log10(vol + 0.5) + 3
        return ((y / M) ** L - 1) / (L * S)

    def test_formula(self):
        for idade, vol in ((1.0, 0.4), (6.0, 0.6), (11.6, 1.4), (14.0, 6.0), (17.0, 12.0), (19.0, 20.0)):
            r = m.avaliar("testiculo", idade * ANO, "M", vol)
            self.assertAlmostEqual(r["z"], self.sds(idade, vol), places=6, msg=idade)

    def test_texto_do_artigo(self):
        """Artigo: aos 11,6 anos o volume médio por ultrassom é 1,4 mL."""
        _, L, M, S = min(m.JOUSTRA2015_US, key=lambda r: abs(r[0] - 11.6))
        self.assertAlmostEqual(10 ** (M - 3) - 0.5, 1.4, delta=0.05)

    def test_grade(self):
        idades = [r[0] for r in m.JOUSTRA2015_US]
        self.assertEqual((idades[0], idades[-1], len(idades)), (0.6, 19.0, 185))
        for a, b in zip(idades, idades[1:]):
            self.assertAlmostEqual(b - a, 0.1, places=9)

    def test_volume_e_faixa(self):
        s = m.calcular("14a", "M", {"testiculo_d": "2x1x1"})
        r = s["resultados"][0]
        self.assertEqual((r["curva"], r["valor"], r["volume_curva"]), ("joustra2015", 1.04, round(2 * math.pi / 6, 2)))
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("testiculo", 0.5 * ANO, "M", 0.3)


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
                r = m.avaliar("tireoide", (ano + 0.5) * ANO, sexo, p50, "zimmermann2004")
                self.assertAlmostEqual(r["percentil"], 50, places=6)
                r = m.avaliar("tireoide", (ano + 0.5) * ANO, sexo, p97, "zimmermann2004")
                self.assertAlmostEqual(r["percentil"], 97, places=4)
                self.assertEqual(r["direcao"], 0)
                self.assertEqual(m.avaliar("tireoide", (ano + 0.5) * ANO, sexo, p97 * 1.001, "zimmermann2004")["direcao"], 1)

    def test_dp_log_quase_constante(self):
        """O artigo diz que o DP na escala log não depende da idade: a razão
        P97/P50 das linhas transcritas deve ser estável (checagem de transcrição)."""
        for sexo in ("M", "F"):
            r = [p97 / p50 for p50, p97 in (v[sexo] for v in m.ZIMMERMANN2004_IDADE.values())]
            self.assertLess(max(r) - min(r), 0.03, msg=(sexo, r))

    def test_faixa_e_formula(self):
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("tireoide", 5.9 * ANO, "M", 2, "zimmermann2004")
        with self.assertRaises(m.ErroEntrada):
            m.avaliar("tireoide", 8 * ANO, None, 2, "zimmermann2004")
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
        s = m.calcular("8a", "M", {"rim_d": "8,92"})
        self.assertEqual(s["laudo"]["analise"], ["Rim direito medindo 8,9 cm no eixo bipolar, no percentil 50 para a idade."])
        s = m.calcular("8a", None, {"figado": "12"})
        self.assertEqual(s["laudo"]["analise"][0],
                         "Lobo hepático direito medindo 12,0 cm no eixo craniocaudal, dentro da faixa normal para a idade.")

    def test_unidade_trocada(self):
        s = m.calcular("6a", "M", {"rim_d": "78"})
        self.assertIn("mm", s["erros"][0]["erro"])

    def test_cli_json(self):
        out = subprocess.run([sys.executable, os.path.join(AQUI, "medidas.py"), "--idade", "8a",
                              "--sexo", "M", "--rim-d", "8,92", "--json"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(json.loads(out.stdout)["resultados"][0]["ordem"], "P50")


class TestMediasEDivergencia(unittest.TestCase):
    def test_media_renal(self):
        s = m.calcular("8a", "M", {"rim_d": "7,6", "rim_e": "7,8"})
        med = next(r for r in s["resultados"] if r["medida"] == "rim_media")
        self.assertAlmostEqual(med["valor"], 7.7)
        self.assertEqual(med["curva"], "obrycki2023")
        self.assertIn("Comprimento renal médio de 7,7 cm, no percentil 4 para a idade.", s["laudo"]["analise"])
        self.assertIn("abaixo do percentil 2,5", s["laudo"]["analise"][0])   # P2,47 não vira "2,5"
        self.assertEqual(s["laudo"]["conclusao"], ["Rim direito de dimensões reduzidas para a idade."])
        s = m.calcular("8a", "M", {"rim_d": "7,7", "rim_e": "7,4"})
        self.assertIn("Comprimento renal médio reduzido para a idade.", s["laudo"]["conclusao"])

    def test_media_testicular(self):
        s = m.calcular("8a", "M", {"testiculo_d": "1,2x0,7x0,6", "testiculo_e": "1,3x0,8x0,6"})
        med = next(r for r in s["resultados"] if r["medida"] == "testiculo_media")
        self.assertAlmostEqual(med["volume_curva"], round((1.2 * .7 * .6 + 1.3 * .8 * .6) * math.pi / 12, 2))
        self.assertIn("Volume testicular médio de 0,29 cm³", s["laudo"]["analise"][-1])
        self.assertEqual(s["laudo"]["conclusao"], ["Testículos de volume reduzido para a idade."])
        self.assertFalse(any(r["medida"].endswith("_media")
                             for r in m.calcular("8a", "M", {"rim_d": "8"})["resultados"]))

    def test_tireoide_divergente(self):
        s = m.calcular("9a", "F", {"tireoide_ld": "4x1,3x1", "tireoide_le": "4x1,3x1"})
        self.assertEqual(s["laudo"]["analise"], [
            "Volume tireoidiano total de 4,98 cm³, acima do percentil 97 para a idade pela referência "
            "da OMS (2004), porém no percentil 94 pela referência do KiGGS (2024), mais recente."])
        self.assertEqual(s["laudo"]["conclusao"], [
            "Volume tireoidiano aumentado para a idade pela referência da OMS, porém normal pela "
            "referência mais recente (KiGGS)."])

    def test_tireoide_concordante_e_sem_oms(self):
        s = m.calcular("9a", "F", {"tireoide_ld": "4x1,5x1,1", "tireoide_le": "4x1,5x1,1"})
        self.assertEqual(s["laudo"]["conclusao"], ["Volume tireoidiano aumentado para a idade."])
        s = m.calcular("14a", "M", {"tireoide_ld": "4x1,3x1", "tireoide_le": "4x1,3x1"})
        self.assertIsNone(s["resultados"][0]["oms"])                    # OMS só até 12 anos
        s = m.calcular("9a", "F", {"tireoide_ld": "4x1,3x1", "tireoide_le": "4x1,3x1"},
                       {"tireoide": "hirtz2024"})
        self.assertNotIn("oms", s["resultados"][0])                     # curva escolhida: só ela
        s = m.calcular("15a", "F", {"tireoide_ld": "3x1x1", "tireoide_le": "3x1x1"})
        self.assertIn("abaixo do percentil 3", s["laudo"]["analise"][0])


class TestCasosValidacao(unittest.TestCase):
    def test_csv(self):
        """Casos de validação/casos.csv: esperado derivado da tabela do artigo."""
        caminho = os.path.join(AQUI, "validacao", "casos.csv")
        with open(caminho, encoding="utf-8") as f:
            casos = list(csv.DictReader(f))
        self.assertGreater(len(casos), 100)
        for c in casos:
            r = m.avaliar(c["medida"], float(c["idade_dias"]), c["sexo"] or None, float(c["valor"]),
                          c["curva"])
            if c["lado_esperado"] != "":
                self.assertEqual(r["direcao"], int(c["lado_esperado"]), msg=c)
            if c["percentil_esperado"]:
                self.assertLessEqual(abs(r["percentil"] - float(c["percentil_esperado"])), 1.0, msg=c)


if __name__ == "__main__":
    unittest.main()
