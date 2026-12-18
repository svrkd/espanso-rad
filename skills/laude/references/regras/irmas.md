# Regras do /laude: US e mamografia, critérios das skills irmãs

Impresso sozinho pelo `busca.py` conforme a `--rota`. Vale junto com o SKILL.md.

SKILLS IRMÃS: FONTE DOS CRITÉRIOS, NÃO DO TEXTO
- US Doppler de carótidas/vertebrais → critérios de `/carotidas`; mamografia/US mamário (BI-RADS) → `/mamas`; Doppler arterial de MMII → `/arterial-mmii`; mapeamento venoso de MMII → `/mapa`.
- Consultar a skill irmã internamente mesmo que o usuário não a tenha chamado, só para aplicar limiar e categoria. O texto do laudo continua vindo da base desta skill.
- Conteúdo da skill irmã inacessível: declarar isso fora do laudo e não aplicar a classificação; nunca usar regra genérica disfarçada de critério específico.
- Limiar ou índice derivado (IR, razões, % de estenose) só com o critério da skill irmã ou o que estiver escrito na própria frase da base, e só para preencher um `_` existente. Sem critério documentado: não pesquisar na web nem usar memória; `[COMPLETAR]` e avisar.
