# Regras do /laude: achado sem match

Impresso sozinho pelo `busca.py` em toda busca com `--procura`. Vale junto com o SKILL.md.

FRASE REDIGIDA (último recurso)
- Antes de redigir: achado sem frase na base do método, mas com frase na base de outro método (ex.: só TC, exame de RM): adaptar a frase do outro método, trocando só a semiologia própria do método (densidade e atenuação na TC, sinal na RM, ecogenicidade e Doppler no US, aspecto na RX) e mantendo o resto. A frase adaptada e o par de conclusão adaptado entram no bloco de alerta ("frase adaptada de <método> (<trigger>)") e geram proposta de match novo.
- Só para achado sem frase na base daquele método nem de outro método, e sem descrição ditada.
- Descrição padrão da entidade naquele método, no molde das frases da base do mesmo arquivo: a semiologia habitual com que o achado é descrito no método (ecogenicidade e Doppler no US, densidade e realce na TC, sinal na RM, aspecto na RX), na ordem de descrição de lesão da seção TEXTO DITADO, com o dado dito preenchido. Achado sem semiologia a descrever fica curto ("Fratura do quinto arco costal esquerdo."). Achado como sujeito da frase que abre a descrição, nunca "observa-se", "nota-se", "identifica-se" e afins na abertura; do segundo período em diante valem como conectivos (seção PROSA do SKILL.md, que também rege a construção do parágrafo).
- Hedge habitual da entidade ("compatível com", "sugerindo") quando a descrição padrão o traz. Sem diferencial, conduta, grau ou negativa de complicação ("sem desvio") que o usuário não disse.
- Conclusão: par redigido no estilo dos pares `xc` da base (diagnóstico sintético, com lado e grau ditos), na ordem da Análise.
- Perguntar antes de montar (conta na rodada) quando: a entidade não tem aspecto habitual único no método (ex.: "nódulo hepático" sem ecogenicidade dita); o termo dito admite mais de uma entidade; falta dado que a frase exige (ex.: lado).
- Cada frase redigida entra no bloco de alerta (SAÍDA) como "descrição padrão gerada, sem match", e gera proposta de match novo via `/add-espanso` com a frase e o par (seção PROPOSTA DE PADRÃO).
