"""
Conversa da skill /laude com um modelo que não é o Claude, para o testar_laude.py (--api).

Fala o formato `chat/completions` da OpenAI, aceito pela maioria dos serviços de modelo aberto e
pelos programas locais (LM Studio, Ollama, llama.cpp). Só stdlib.

O SKILL.md vai inteiro como mensagem de sistema. O modelo recebe uma ferramenta só, que roda os três
programas de references/ (busca.py, percentis.py, medidas_pediatricas.py), sem shell. Qualquer outro
comando é recusado e devolvido ao modelo como erro.
"""
import json
import re
import shlex
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

PROGRAMAS = {"busca.py", "percentis.py", "medidas_pediatricas.py"}
LOCAIS = {"localhost", "127.0.0.1", "::1"}
MAX_RODADAS = 12  # idas ao modelo por mensagem; acima disso ele está em laço
PENSAMENTO = re.compile(r"<think>.*?</think>", re.S)
AMBIENTE = ("Você executa a skill abaixo. A única ferramenta é `rodar`, que recebe um comando "
            "`python3 references/<programa>.py ...` (busca.py, percentis.py ou medidas_pediatricas.py), "
            "um por chamada, sem encadear. Não há outro arquivo nem outra ferramenta.\n\n")
FERRAMENTA = {"type": "function", "function": {
    "name": "rodar",
    "description": "Roda um programa da skill e devolve a saída. Ex.: python3 references/busca.py --rota US abdome --procura \"esteatose\"",
    "parameters": {"type": "object", "properties": {"comando": {"type": "string"}}, "required": ["comando"]}}}


class ErroAPI(Exception):
    pass


def conferir_url(url, chave):
    """Devolve o endereço do chat/completions; recusa mandar a chave sem criptografia pela rede."""
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ErroAPI(f"endereço inválido: {url}")
    if chave and u.scheme == "http" and u.hostname not in LOCAIS:
        raise ErroAPI("chave de API só vai por https (http só para programa local)")
    url = url.rstrip("/")
    return url if url.endswith("/chat/completions") else url + "/chat/completions"


def rodar_comando(comando, skill, limite=60):
    try:
        partes = shlex.split(comando)
    except ValueError as e:
        return f"ERRO: comando malformado ({e})"
    if partes and partes[-1] == "2>&1":
        partes.pop()
    if len(partes) < 2 or partes[0] not in ("python3", "python") or Path(partes[1]).name not in PROGRAMAS:
        return "ERRO: só rodam python3 references/busca.py, references/percentis.py e references/medidas_pediatricas.py"
    if any(p in ("&&", "||", ";", "|", ">", "<") for p in partes):
        return "ERRO: um comando por chamada, sem encadear nem redirecionar"
    if any(p.startswith(("/", "~")) or ".." in p for p in partes[2:]):
        return "ERRO: argumento fora da pasta da skill"
    programa = Path(skill) / "references" / Path(partes[1]).name
    try:
        p = subprocess.run([sys.executable, str(programa), *partes[2:]], cwd=skill, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=limite)
    except subprocess.TimeoutExpired:
        return f"ERRO: passou de {limite} s"
    return (p.stdout + p.stderr) or "(sem saída)"


def pedir(url, corpo, chave, fim):
    cab = {"Content-Type": "application/json"}
    if chave:
        cab["Authorization"] = f"Bearer {chave}"
    dados = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
    espera = 2
    while True:
        resta = fim - time.time()
        if resta <= 0:
            raise TimeoutError
        try:
            with urllib.request.urlopen(urllib.request.Request(url, dados, cab), timeout=resta) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and time.time() + espera < fim:
                time.sleep(espera)
                espera *= 2
                continue
            raise ErroAPI(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:400]}") from None
        except urllib.error.URLError as e:
            if isinstance(e.reason, TimeoutError):
                raise TimeoutError from None
            raise ErroAPI(f"sem conexão com {url}: {e.reason}") from None
        except ValueError:
            raise ErroAPI("o serviço não devolveu JSON") from None


def turno_api(texto, skill, args, mensagens):
    """Uma mensagem do usuário até a resposta final. `mensagens` guarda a conversa e é alterada aqui."""
    r = {"resposta": "", "comandos": [], "custo": None, "segundos": 0.0, "sessao": None, "erro": None,
         "tokens_entrada": 0, "tokens_saida": 0}
    ini = time.time()
    custo = 0.0
    tem_custo = True
    if not mensagens:
        mensagens.append({"role": "system", "content": AMBIENTE + (Path(skill) / "SKILL.md").read_text(encoding="utf-8")})
    mensagens.append({"role": "user", "content": texto})
    try:
        url = conferir_url(args.api, args.chave)
        for _ in range(MAX_RODADAS):
            corpo = {"model": args.modelo, "messages": mensagens, "tools": [FERRAMENTA]}
            if args.esforco:
                corpo["reasoning_effort"] = args.esforco
            d = pedir(url, corpo, args.chave, ini + args.limite)
            if not d.get("choices"):
                raise ErroAPI(f"resposta sem conteúdo: {json.dumps(d.get('error') or d, ensure_ascii=False)[:400]}")
            uso = d.get("usage") or {}
            ent, sai = uso.get("prompt_tokens") or 0, uso.get("completion_tokens") or 0
            r["tokens_entrada"] += ent
            r["tokens_saida"] += sai
            if args.preco:
                custo += (ent * args.preco[0] + sai * args.preco[1]) / 1e6
            elif uso.get("cost") is not None:
                custo += uso["cost"]
            else:
                tem_custo = False
            escolha = d["choices"][0]
            m = escolha["message"]
            chamadas = m.get("tool_calls") or []
            # O campo de raciocínio de cada serviço não volta na conversa: nem todos o aceitam de volta.
            nova = {"role": "assistant", "content": m.get("content") or ""}
            if chamadas:
                nova["tool_calls"] = chamadas
            mensagens.append(nova)
            if not chamadas:
                if escolha.get("finish_reason") == "length":
                    raise ErroAPI("resposta cortada pelo limite de tokens do serviço ou do contexto")
                r["resposta"] = PENSAMENTO.sub("", nova["content"]).strip()
                if not r["resposta"]:
                    raise ErroAPI("resposta vazia")
                break
            for c in chamadas:
                try:
                    comando = json.loads(c["function"]["arguments"])["comando"]
                    if not isinstance(comando, str):
                        raise TypeError
                except (KeyError, TypeError, ValueError):
                    comando, saida = f"(chamada malformada) {c.get('function')}", "ERRO: mande {\"comando\": \"python3 references/...\"}"
                else:
                    saida = rodar_comando(comando, skill)
                r["comandos"].append(comando)
                mensagens.append({"role": "tool", "tool_call_id": c.get("id", ""), "content": saida})
        else:
            raise ErroAPI(f"{MAX_RODADAS} idas ao modelo sem resposta final")
    except TimeoutError:
        r["erro"] = f"passou de {args.limite} s"
    except ErroAPI as e:
        r["erro"] = str(e)
    r["segundos"] = round(time.time() - ini, 1)
    r["custo"] = custo if tem_custo else None
    return r
