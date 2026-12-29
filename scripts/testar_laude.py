#!/usr/bin/env python3
"""
Roda os casos-teste da skill /laude (testes/laude/casos.yml) e diz o que mudou.

Cada caso é um /laude de verdade, pelo Claude Code (`claude -p`), com a skill copiada para uma pasta
temporária: gasta a janela de uso da conta como um laudo seu. Por isso não roda na CI nem no release,
só à mão, antes de subir uma versão nova da skill.

Uso:
    python3 scripts/testar_laude.py                          # todos
    python3 scripts/testar_laude.py --so rx-torax us-abdome-voz
    python3 scripts/testar_laude.py --territorio us
    python3 scripts/testar_laude.py --skill ~/.claude/skills/synced/<...>/laude   # a cópia da conta
    python3 scripts/testar_laude.py --listar                 # não gasta nada
    python3 scripts/testar_laude.py --reavaliar <pasta>      # confere de novo respostas já salvas, sem gastar

Outro modelo no lugar do Claude (plano B), por qualquer serviço no formato da API da OpenAI:
    export LAUDE_API_KEY=...                                 # nunca na linha de comando
    python3 scripts/testar_laude.py --api https://<serviço>/v1 --modelo <nome> --so rx-torax
    python3 scripts/testar_laude.py --api http://localhost:1234/v1 --modelo <nome> --paralelo 1 --limite 900   # LM Studio
Local: abrir o modelo com contexto de pelo menos 64 mil tokens (só o SKILL.md passa de 40 mil). Se o
serviço não informa o custo, --preco ENTRADA SAIDA (US$ por milhão de tokens) o calcula, sem o desconto
de cache. Detalhes em scripts/laude_api.py.

Modelo e esforço padrão: os que o usuário usa no dia a dia (--modelo, --esforco para trocar).
Respostas completas e resumo.json ficam na pasta de --saida. Sai com 1 se algum caso falhar.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from difflib import unified_diff
from pathlib import Path

import yaml

from laude_api import ErroAPI, conferir_url, turno_api

REPO = Path(__file__).resolve().parent.parent
CASOS = REPO / "testes" / "laude" / "casos.yml"
CAMPOS = {"id", "territorio", "testa", "pedido", "laudo", "contem", "nao_contem", "conferir", "pergunta", "max_chamadas"}
BLOCO = re.compile(r"```[^\n]*\n(.*?)```", re.S)


def carregar():
    casos = yaml.safe_load(CASOS.read_text(encoding="utf-8"))
    ids = [c["id"] for c in casos]
    for c in casos:
        if set(c) - CAMPOS or ids.count(c["id"]) > 1 or not {"territorio", "testa", "pedido"} <= set(c):
            sys.exit(f"caso malformado ou repetido: {c['id']} {sorted(set(c) - CAMPOS)}")
        if not {"laudo", "contem", "pergunta"} & set(c):
            sys.exit(f"caso sem nada a conferir: {c['id']}")
        if isinstance(c["pedido"], str):
            c["pedido"] = [c["pedido"]]
    return casos


def turno(texto, pasta, args, sessao):
    cmd = ["claude", "-p", texto, "--model", args.modelo, "--effort", args.esforco,
           "--output-format", "stream-json", "--verbose", "--setting-sources", "project", "--strict-mcp-config",
           "--tools", "Bash,Read,Skill", "--allowedTools", "Bash(python3:*)", "Bash(cd:*)", "Read", "Skill"]
    if sessao:
        cmd += ["--resume", sessao]
    ini = time.time()
    p = subprocess.run(cmd, cwd=pasta, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=args.limite)
    r = {"resposta": "", "comandos": [], "custo": 0.0, "segundos": round(time.time() - ini, 1), "sessao": None, "erro": None}
    fim = None
    for linha in p.stdout.splitlines():
        try:
            ev = json.loads(linha)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            for b in ev["message"]["content"]:
                if b.get("type") == "tool_use" and b["name"] != "Skill":
                    r["comandos"].append(b["input"].get("command") or b["input"].get("file_path") or b["name"])
        elif ev.get("type") == "result":
            fim = ev
    if not fim or fim.get("is_error"):
        r["erro"] = ((fim or {}).get("result") or p.stderr or p.stdout[-500:] or "sem resultado").strip()[:500]
    if fim:
        r.update(resposta=fim.get("result") or "", custo=fim.get("total_cost_usd") or 0.0, sessao=fim.get("session_id"))
    return r


def rodar(caso, args):
    turnos, sessao, mensagens = [], None, []
    with tempfile.TemporaryDirectory(prefix="laude-") as pasta:
        shutil.copytree(args.skill, Path(pasta) / ".claude" / "skills" / "laude", ignore=shutil.ignore_patterns("__pycache__"))
        for i, pedido in enumerate(caso["pedido"]):
            texto = ("/laude " if i == 0 else "") + pedido
            try:
                if args.api:
                    t = turno_api(texto, Path(pasta) / ".claude" / "skills" / "laude", args, mensagens)
                else:
                    t = turno(texto, pasta, args, sessao)
            except subprocess.TimeoutExpired:
                t = {"resposta": "", "comandos": [], "custo": 0.0, "segundos": args.limite, "sessao": None,
                     "erro": f"passou de {args.limite} s"}
            turnos.append(t)
            sessao = t["sessao"]
            if t["erro"]:
                break
    return turnos


def linhas(txt):
    return [re.sub(r"\s+", " ", x).strip() for x in txt.splitlines() if x.strip()]


def avaliar(caso, turnos):
    """Lista de falhas do caso; vazia = passou."""
    if turnos[-1]["erro"]:
        return [f"ERRO DE EXECUÇÃO: {turnos[-1]['erro']}"]
    falhas = []
    if "pergunta" in caso:
        r = turnos[0]["resposta"]
        if BLOCO.search(r):
            falhas.append("montou o laudo sem perguntar")
        falhas += [f"não perguntou: {p}" for p in caso["pergunta"] if not re.search(p, r, re.I)]
    if "laudo" in caso or "contem" in caso:
        r = turnos[-1]["resposta"]
        blocos = BLOCO.findall(r)
        laudo, fora = "\n".join(blocos), BLOCO.sub("", r)
        if not blocos:
            return falhas + ["não entregou o laudo em bloco de código"]
        if len(blocos) > 1:
            falhas.append(f"{len(blocos)} blocos de laudo, esperado 1")
        if "laudo" in caso:
            dif = list(unified_diff(linhas(caso["laudo"]), linhas(laudo), "esperado", "gerado", lineterm="", n=0))
            if dif:
                falhas.append("laudo diferente do esperado:\n" + "\n".join(x for x in dif[2:] if not x.startswith("@@")))
        corrido, pos = " ".join(linhas(laudo)), 0
        for t in caso.get("contem", []):
            achou = corrido.lower().find(t.lower(), pos)
            if achou < 0:
                falhas.append(f"falta, ou está fora de ordem: {t}")
            else:
                pos = achou + len(t)
        falhas += [f"não podia estar no laudo: {t}" for t in caso.get("nao_contem", []) if t.lower() in corrido.lower()]
        falhas += [f"não está na lista CONFERIR: {p}" for p in caso.get("conferir", []) if not re.search(p, fora, re.I)]
    n = sum(len(t["comandos"]) for t in turnos)
    if n > caso.get("max_chamadas", n):
        falhas.append(f"{n} chamadas de ferramenta, teto {caso['max_chamadas']}: " +
                      " | ".join(c[:150] for t in turnos for c in t["comandos"]))
    return falhas


def dolares(turnos):
    """Soma do custo; "US$ ?" se algum turno veio sem custo informado."""
    custos = [t["custo"] for t in turnos]
    return "US$ ?" if None in custos else f"US$ {sum(custos):.2f}"


def main():
    ap = argparse.ArgumentParser(description="Casos-teste da skill /laude")
    ap.add_argument("--so", nargs="+", default=[])
    ap.add_argument("--territorio", nargs="+", default=[])
    ap.add_argument("--modelo", help="padrão claude-opus-5-5; obrigatório com --api")
    ap.add_argument("--esforco", help="padrão medium; com --api, só é enviado se informado")
    ap.add_argument("--api", metavar="URL", help="testa outro modelo por este endereço (formato OpenAI)")
    ap.add_argument("--chave-env", default="LAUDE_API_KEY", metavar="VARIAVEL", help="variável de ambiente com a chave da --api")
    ap.add_argument("--preco", type=float, nargs=2, metavar=("ENTRADA", "SAIDA"), help="US$ por milhão de tokens, com --api")
    ap.add_argument("--skill", type=Path, default=REPO / "skills" / "laude")
    ap.add_argument("--paralelo", type=int, default=4)
    ap.add_argument("--limite", type=int, default=300, help="segundos por mensagem")
    ap.add_argument("--saida", type=Path)
    ap.add_argument("--reavaliar", type=Path, metavar="PASTA")
    ap.add_argument("--listar", action="store_true")
    args = ap.parse_args()
    if args.api:
        if not args.modelo:
            ap.error("--api exige --modelo")
        args.chave = os.environ.get(args.chave_env, "")
        try:
            conferir_url(args.api, args.chave)
        except ErroAPI as e:
            ap.error(str(e))
    else:
        args.modelo = args.modelo or "claude-opus-5-5"
        args.esforco = args.esforco or "medium"

    casos = carregar()
    faltam = set(args.so) - {c["id"] for c in casos}
    if faltam:
        sys.exit(f"caso inexistente: {', '.join(sorted(faltam))}")
    casos = [c for c in casos if (not args.so or c["id"] in args.so) and (not args.territorio or c["territorio"] in args.territorio)]
    if args.listar:
        for c in casos:
            print(f"{c['id']:28} {c['territorio']:4} {c['testa']}")
        return

    if args.reavaliar:
        salvos = json.loads((args.reavaliar / "resumo.json").read_text(encoding="utf-8"))
        casos = [c for c in casos if c["id"] in salvos]
        resultados = [salvos[c["id"]] for c in casos]
    else:
        with ThreadPoolExecutor(args.paralelo) as ex:
            resultados = list(ex.map(lambda c: rodar(c, args), casos))
        saida = args.saida or Path(tempfile.mkdtemp(prefix="laude-resultado-"))
        saida.mkdir(parents=True, exist_ok=True)
        (saida / "resumo.json").write_text(
            json.dumps({c["id"]: t for c, t in zip(casos, resultados)}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"respostas em {saida}")
    if not casos:
        sys.exit("nenhum caso selecionado")

    ruins = 0
    for c, ts in zip(casos, resultados):
        falhas = avaliar(c, ts)
        ruins += bool(falhas)
        print(f"{'FALHOU' if falhas else 'ok':7}{c['id']:28} {sum(t['segundos'] for t in ts):6.1f} s  "
              f"{dolares(ts)}  {sum(len(t['comandos']) for t in ts)} chamada(s)")
        for f in falhas:
            print("    " + f.replace("\n", "\n    "))
    print(f"{len(casos) - ruins} de {len(casos)} casos passaram, {dolares([t for ts in resultados for t in ts])}")
    ent, sai = (sum(t.get(k, 0) for ts in resultados for t in ts) for k in ("tokens_entrada", "tokens_saida"))
    if ent:
        print(f"tokens: {ent} de entrada, {sai} de saída")
    sys.exit(bool(ruins))


if __name__ == "__main__":
    main()
