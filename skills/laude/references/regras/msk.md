# Regras do /laude: musculoesquelético (qualquer método)

Impresso sozinho pelo `busca.py` conforme a `--rota`. Vale junto com o SKILL.md.

- Laudo osteoarticular (qualquer método), ordem dos achados ósseos e articulares: alteração óssea estrutural (fratura, fragmentação, colapso, morfologia alterada, inclusive sequelar) primeiro; depois subluxação ou luxação; depois as artropatias, com as relacionadas em sequência (quadril → sínfise púbica → sacroilíacas; radiocárpica, intercárpica e ulnocárpica → carpometacárpica); depois entesopatias e espondilose. A Conclusão segue a mesma ordem.
- Linhas de `malu.yml` abertas por marcador de linha opcional (`XXX`, `XX`, `###`, `#`): entram só se o achado da linha foi informado, sem o marcador; não informado, a linha sai.
- Osso navicular acessório: tipo sempre em algarismo romano maiúsculo ("Osso navicular acessório tipo II."), mesmo quando a base (`navi1` a `navi3`) ou o ditado trazem algarismo arábico. Outras classificações por tipo seguem a notação da frase da base (roubo da subclávia, DeLano e afins ficam em arábico).
- Achados ósseos e articulares em laudo osteoarticular (TC e RM): "Demais estruturas ósseas…" entra só depois de todas as frases de achado ósseo e articular (artropatias, osteófitos, alterações fibrocísticas, entesopatia, lesões) e antes de tendões, bolsas e músculos. Em fratura na TC, vale [F-FRATURA].
- Fratura de extremidade em TC: formato [F-FRATURA] (`--mascara FRATURA`). Em RX: o molde de FRATURAS dos pacotes `--freq-rx`, sem linha de tendões e ligamentos.
