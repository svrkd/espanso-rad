RX FREQUENTE: PEDIÁTRICO (junto com o pacote da região; as máscaras são as de lá)
Hipótese da frase ("sugerindo…") fica; achado associado, só se ditado. Idade não ditada: não perguntar, salvo na idade óssea.
== TÓRAX ==
@ rxtimo rxbronquiolite rxpneumoredonda rxaprisionamento rxcorpoestranho
== NEONATAL ==
@ rxmembranahialina rxtaquipneia rxmeconio rxdisplasiabp
Dispositivos (abrem a Análise):
@ rxtubo rxtuboseletivo rxcvu rxcvuhepatico rxcau
`rxcau`: a legenda entre parênteses nunca entra no laudo; `_` = a vértebra ditada. Cateter fora da faixa da legenda, ou `rxcvuhepatico`: lista CONFERIR.
Abdome:
@ nec
`nec`: ", associada a pneumoperitônio" e "frequentemente com distribuição assimétrica" só se ditados.
== CAVUM ==
@M rxcavum1
@M rxcavum3
Sem achado: `rxcavum1`; "adenoides normais" ditado: `rxcavum3`.
@ adenoide
Aumento de partes moles na projeção das tonsilas palatinas.
`fuji` (`busca.py fuji`) só com o índice A/N ditado; a porcentagem calculada com `python3 -c`, pela fórmula da frase.
== IDADE ÓSSEA ==
@M idadeossea
A Conclusão fica: a frase da máscara só quando o usuário disser que é compatível com a cronológica. Idade óssea diferente ditada: "Idade óssea estimada em _, segundo o método de Greulich-Pyle, para idade cronológica de _."° ("avançada" ou "atrasada" só se ditado). Nada dito sobre o resultado: perguntar antes de montar.
== FISE E MEMBROS ==
Salter-Harris ditado, qualquer osso: a frase da fratura (FRATURAS do pacote do membro) terminada em " (Salter-Harris tipo {I|II|III|IV|V})", em romano. Tipo não ditado: não classificar.
@ sh1 sh2 osgood
`sh1` e `sh2`: osso, lado e "cominutiva" conforme o ditado.
Sífilis congênita, série dos membros: `sifilisnormal` ou `rxsifilis` (`busca.py <trigger>`), um laudo por segmento; "Sugere-se controle." e a limitação técnica só se ditadas.
EFEITO:
- `rxtimo`: nenhuma frase normal sai.
- `rxbronquiolite`, `rxtaquipneia`: "Hilos e trama vascular pulmonar normais." e "Parênquima pulmonar com densidade preservada." saem. `rxmembranahialina`, `rxmeconio`, `rxdisplasiabp`: sai a do parênquima.
- `rxpneumoredonda`, `rxaprisionamento`: a do parênquima ⇒ "Restante do parênquima pulmonar com densidade preservada."
- `rxtaquipneia`: líquido nas cissuras não tira a frase dos seios costofrênicos.
- `nec`: "Distribuição gasosa de aspecto habitual." sai.
- `adenoide` e tonsilas: "Partes moles sem alterações significativas." ⇒ "Demais partes moles sem alterações significativas."
