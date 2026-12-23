# espanso-rad

Atalhos de texto para laudos radiológicos em português do Brasil, feitos para o `Espanso` (programa gratuito de expansão de texto, [espanso.org](https://espanso.org)). Cerca de 9 mil atalhos: ao digitar um gatilho curto, o programa o troca por uma frase ou um laudo-modelo completo de radiografia, tomografia, angiotomografia, ressonância magnética, ultrassonografia, mamografia ou densitometria óssea.

Exemplo: digitar `codc` escreve "Correlacionar com dados clínicos.".

## Instalação

Baixe o pacote da [última versão publicada](https://github.com/svrkd/espanso-rad/releases/latest):

| Pacote | Para quem | Conteúdo |
|---|---|---|
| `portable-win` | Windows, sem instalar nada | `Espanso` portátil com os atalhos já dentro de `.espanso/`: extrair e abrir |
| `portable-linux` | Linux | `Espanso-X11.AppImage` com os scripts `iniciar-espanso.sh` e `parar-espanso.sh` |
| `mac` | macOS | pastas `match/` e `config/` com instruções (para macOS o `Espanso` só existe como instalador `.dmg`) |
| `beeftext-portable` | Windows, com o `BeefText` no lugar do `Espanso` | `BeefText` portátil com todos os atalhos já carregados |
| pacote base | quem já tem o `Espanso` instalado | só `match/`, `config/` e o pôster de US |

Instalação manual: com o `Espanso` instalado, copie as pastas `config/` e `match/` para a pasta de configuração do programa (o comando `espanso path` mostra onde fica) e reinicie o programa.

## Como consultar os atalhos

| Onde | O quê |
|---|---|
| `web/index.html` | página de busca por gatilho ou por texto, com todos os arquivos |
| `docs/poster-us.pdf` | pôster de parede com os atalhos de US mais usados (também anexado a cada versão) |
| `docs/cheatsheet-us.md` | lista completa dos atalhos de US, por seção |

## Organização

Cada arquivo em `match/` reúne os atalhos de um método: `rx.yml`, `tc.yml`, `tc_abd.yml` (achados de TC de abdome), `angio.yml`, `rm.yml`, `us.yml`, `mmg.yml`, `do.yml` (densitometria), `geral.yml` (frases comuns a todos), `malu.yml` (máscaras musculoesqueléticas de outra radiologista) e `legado.yml` (grafias antigas de gatilhos renomeados). A divisão é só organizacional: o programa carrega todos os arquivos juntos, então um gatilho não pode se repetir entre eles.

## Contribuindo

As regras de redação e de nome de gatilho estão em `CONVENTIONS.md`. Antes de abrir um PR, rode:

```
python3 scripts/check_matches.py
python3 scripts/gen_laude_index.py
```

O workflow `checks.yml` repete essas checagens em todo PR.

## Licença

MIT, ver `LICENSE`.
