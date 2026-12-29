"""Testes do laude_api.py com um serviço falso local. Não gasta nada: python3 -m unittest scripts/test_laude_api.py"""
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from laude_api import ErroAPI, conferir_url, rodar_comando, turno_api  # noqa: E402

SKILL = AQUI.parent / "skills" / "laude"


def msg(texto=None, comando=None, fim="stop", **uso):
    m = {"role": "assistant", "content": texto}
    if comando is not None:
        m["tool_calls"] = [{"id": "c1", "type": "function", "function": {"name": "rodar", "arguments": comando}}]
    return 200, {"choices": [{"message": m, "finish_reason": fim}], "usage": {"prompt_tokens": 1000, "completion_tokens": 100, **uso}}


class Falso(BaseHTTPRequestHandler):
    def do_POST(self):
        corpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.pedidos.append((self.path, self.headers.get("Authorization"), corpo))
        cod, d = self.server.fila.pop(0)
        self.send_response(cod)
        self.end_headers()
        self.wfile.write(json.dumps(d).encode())

    def log_message(self, *a):
        pass


class TestTurno(unittest.TestCase):
    def setUp(self):
        self.s = HTTPServer(("127.0.0.1", 0), Falso)
        self.s.pedidos = []
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.args = SimpleNamespace(api=f"http://127.0.0.1:{self.s.server_port}/v1", modelo="m", esforco=None,
                                    chave="segredo", preco=None, limite=20)

    def tearDown(self):
        self.s.shutdown()
        self.s.server_close()

    def turno(self, *fila, mensagens=None):
        self.s.fila = list(fila)
        return turno_api("/laude teste", SKILL, self.args, [] if mensagens is None else mensagens)

    def test_ferramenta_e_resposta(self):
        r = self.turno(msg(comando='{"comando": "python3 references/busca.py tccr"}', cost=0.01),
                       msg("<think>a</think>\n```\nLAUDO\n```", cost=0.02))
        self.assertIsNone(r["erro"])
        self.assertEqual(r["resposta"], "```\nLAUDO\n```")
        self.assertEqual(r["comandos"], ["python3 references/busca.py tccr"])
        self.assertAlmostEqual(r["custo"], 0.03)
        self.assertEqual((r["tokens_entrada"], r["tokens_saida"]), (2000, 200))
        caminho, aut, corpo = self.s.pedidos[1]
        self.assertEqual((caminho, aut), ("/v1/chat/completions", "Bearer segredo"))
        self.assertIn("CRÂNIO", corpo["messages"][-1]["content"].upper())
        self.assertNotIn("reasoning_effort", corpo)
        self.assertNotIn("segredo", json.dumps(r))

    def test_conversa_continua(self):
        m = []
        self.turno(msg("Qual o lado?"), mensagens=m)
        self.turno(msg("ok"), mensagens=m)
        self.assertEqual([x["role"] for x in self.s.pedidos[1][2]["messages"]], ["system", "user", "assistant", "user"])

    def test_custo(self):
        self.assertIsNone(self.turno(msg("ok"))["custo"])
        self.args.preco = [1.0, 10.0]
        self.assertAlmostEqual(self.turno(msg("ok"))["custo"], 0.002)

    def test_erros(self):
        self.assertIn("HTTP 401", self.turno((401, {"error": "chave"}))["erro"])
        self.assertIn("cortada", self.turno(msg("meio", fim="length"))["erro"])
        self.assertIn("vazia", self.turno(msg(""))["erro"])
        self.assertIn("idas ao modelo", self.turno(*[msg(comando="{") for _ in range(12)])["erro"])

    def test_tenta_de_novo(self):
        self.assertEqual(self.turno((429, {}), msg("ok"))["resposta"], "ok")


class TestComando(unittest.TestCase):
    def test_recusa(self):
        for c in ("ls", "python3 -c 'print(1)'", "python3 /tmp/x.py", "cat SKILL.md", "python3 references/busca.py a && ls",
                  "python3 references/busca.py --regras ../../CLAUDE", "python3 references/busca.py 'x"):
            self.assertTrue(rodar_comando(c, SKILL).startswith("ERRO"), c)

    def test_roda(self):
        self.assertIn("--ig", rodar_comando("python3 references/percentis.py --help", SKILL))
        self.assertIn("--idade", rodar_comando("python3 references/medidas_pediatricas.py --help", SKILL))

    def test_url(self):
        with self.assertRaises(ErroAPI):
            conferir_url("http://exemplo.com/v1", "k")
        with self.assertRaises(ErroAPI):
            conferir_url("file:///etc/passwd", "")
        self.assertEqual(conferir_url("https://exemplo.com/v1/", "k"), "https://exemplo.com/v1/chat/completions")


if __name__ == "__main__":
    unittest.main()
