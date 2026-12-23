# espanso-rad

Configuração pessoal do [Espanso](https://espanso.org) para laudos radiológicos em português do Brasil: cerca de 9 mil atalhos que expandem em frases e máscaras de RX, TC, angio-TC, RM, US, mamografia e densitometria.

## Instalação

O jeito mais simples é baixar o pacote pronto da [última release](https://github.com/svrkd/espanso-rad/releases/latest):

| Pacote | Conteúdo |
|---|---|
| Windows portátil | Espanso Portable com `match/` e `config/` já dentro de `.espanso/`: extrair e rodar |
| Linux | `Espanso-X11.AppImage` com scripts `iniciar-espanso.sh` / `parar-espanso.sh` |
| macOS | `match/` e `config/` com instruções (o Espanso para macOS só tem instalador `.dmg`) |
| BeefText portátil | BeefText com todos os atalhos já carregados (`comboList.json`) |
| Base | só `match/`, `config/` e o pôster de US |

Instalação manual: com o Espanso instalado, copie `config/` e `match/` para a pasta de configuração (`espanso path` mostra onde) e reinicie o Espanso.

## Consulta

- Página de busca de todos os atalhos: `web/index.html` (publicada pelo GitHub Pages do repositório).
- Pôster de parede dos atalhos de US: `docs/poster-us.pdf`, também anexado a cada release.
- Lista completa dos atalhos de US: `docs/cheatsheet-us.md`.

## Contribuindo

Regras de redação e de nome de trigger em `CONVENTIONS.md`. Antes de abrir PR:

```
python3 scripts/check_matches.py
python3 scripts/gen_laude_index.py
```

O workflow `checks.yml` roda as mesmas checagens em todo PR.
