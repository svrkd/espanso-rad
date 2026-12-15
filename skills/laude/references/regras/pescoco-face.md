# Regras do /laude: pescoço, face e seios paranasais (TC e RM)

Carregado pela chamada de abertura (`--regras`), conforme a tabela ROTEAMENTO DE REGRAS do SKILL.md. Vale junto com o SKILL.md e, onde trata do mesmo ponto, prevalece sobre ele. Nomes de seção em maiúsculas remetem ao SKILL.md ou a outro arquivo de regras.

REDAÇÃO SOBRE A BASE (seios paranasais)
- Espessamento mucoso de seios paranasais: frase do `esmu` ("Espessamento mucoso de seios paranasais.", com os seios citados), nunca "revestimento mucoso". "Restante das cavidades paranasais normoaeradas." vem logo depois do achado que altera os seios.
- Cistos de retenção/pólipos de seios paranasais: forma curta, "Cistos de retenção/pólipos nos seios maxilares." (singular e localização conforme o informado), no lugar da frase descritiva longa (`cistpoli` e afins). Regra geral: havendo frase curta e frase descritiva longa para o mesmo achado, a curta, mais próxima do ditado.

TC/RM DE PESCOÇO COM LESÃO DE BOCA, FARINGE OU LARINGE (estadiamento)
- Quando: TC (ou RM) de pescoço/face com lesão de cavidade oral, orofaringe, nasofaringe, laringe ou hipofaringe (suspeita ou já diagnosticada), ou com linfonodos cervicais suspeitos. A referência `estadiamento-cabeca-pescoco.md` (Souza RP et al., "Estadiamento por imagem do câncer de boca, faringe e laringe") entra na chamada de abertura (`--regras pescoco-face estadiamento-cabeca-pescoco`), antes das perguntas. Ele dá nomenclatura, ordem das direções, estruturas típicas de cada subsítio, drenagem linfática, níveis linfonodais (Som et al.) e critérios de suspeição; não é fonte de achado: só entra extensão, linfonodo ou critério informado pelo usuário.
- Perguntas: as três da seção 1 da referência (subsítio do centro e lado; extensão nas seis direções, numa pergunta só, com as estruturas típicas do subsítio como opções; linfonodos: lado, nível do maior, medidas, necrose), dentro do limite de 3 por rodada. Nunca deduzir centro, lado, extensão ou nível.
- Máscara: `tcpes` (título, Técnica e frases normais). Formato fixo desta skill, que prevalece sobre a ordem do template neste caso. Análise, nesta ordem:
  1. Lesão: "Lesão infiltrativa, com centro presumido na/no <subsítio> <lado>, de limites descritos abaixo:" e as seis direções, uma por linha, sempre na ordem a) anteriormente, b) posteriormente, c) lateralmente, d) medialmente, e) superiormente, f) inferiormente, cada uma terminada em ";" e a última em "." (epiglote: só as quatro direções da referência). Redação das direções conforme a seção 1 da referência. Direção sem dado depois da pergunta: `[COMPLETAR: extensão <direção>]`.
  2. Linfonodos: "Aumento volumétrico e numérico dos linfonodos cervicais <lado>, o maior na cadeia <nível>, de aspecto necrótico, medindo _ x _ cm." ("de aspecto necrótico" só se informado; nível em romano + letra minúscula, "cadeia IIa"). Sem linfonodo suspeito: a frase normal do template ("Não se evidenciam linfonodomegalias.").
  3. Frases normais do template para as estruturas não acometidas, sob CONTRADIÇÃO ENTRE ACHADO E FRASE NORMAL: "Faringe apresentando coeficientes de atenuação preservados." (lesão em nasofaringe, orofaringe ou hipofaringe/seio piriforme: nota de completude com "Demais"), "Glândulas parótidas e submandibulares sem alterações.", "Glândula tireoide sem particularidades."; a frase "Epiglote, pregas ariepiglóticas, bandas ventriculares e cordas vocais…" sai quando a lesão é laríngea.
  4. Ossos: frase óssea do template ou achados ósseos informados ("Espondilose cervical.").
  5. Vasos: achados vasculares informados ("Ateromatose de vasos cervicais." e demais).
  "Não se observam realces anômalos." sai quando há lesão.
- Conclusão: "Lesão infiltrativa, com centro presumido na/no <subsítio> <lado>, acima descrita." seguida da frase do `aponeo` ("A possibilidade de neoplasia primária pode ser considerada dentre os diagnósticos diferenciais.") → "Aumento volumétrico e numérico dos linfonodos cervicais <lado>." (quando houver) → "Demais achados pormenorizados no corpo do laudo." Diagnóstico histológico já informado: perguntar (conta na rodada) se mantém o `aponeo` ou se troca por referência ao diagnóstico conhecido.
- Itens de relevância especial listados na seção 1 da referência (espaços pré-epiglótico e paraglótico, cartilagens, comissura anterior, subglote, espaços pré-vertebral/retrofaríngeo e mastigador, base do crânio, extensão perineural, erosão óssea, cruzamento da linha média) não são omitidos quando informados.
- Exemplo de saída (Análise e Conclusão):
  Lesão infiltrativa, com centro presumido na prega ariepiglótica direita, de limites descritos abaixo:
  a) anteriormente: a neoplasia acomete a banda ventricular;
  b) posteriormente: o tumor se estende para o seio piriforme;
  c) lateralmente: assim como a extensão posterior, a lesão invade seio piriforme;
  d) medialmente: o tumor projeta-se para a luz da laringe;
  e) superiormente: a lesão se estende para epiglote;
  f) inferiormente: o tumor estende-se à glote.
  Aumento volumétrico e numérico dos linfonodos cervicais direitos, o maior na cadeia IIa, de aspecto necrótico, medindo 3,2 x 2,6 cm.
  Faringe apresentando coeficientes de atenuação preservados.
  Glândulas parótidas e submandibulares sem alterações.
  Glândula tireoide sem particularidades.
  Espondilose cervical.
  Ateromatose de vasos cervicais.
  Conclusão:
  Lesão infiltrativa, com centro presumido na prega ariepiglótica direita, acima descrita. A possibilidade de neoplasia primária pode ser considerada dentre os diagnósticos diferenciais.
  Aumento volumétrico e numérico dos linfonodos cervicais direitos.
  Demais achados pormenorizados no corpo do laudo.
- Na linha de saída, as frases do formato fixo (lesão, direções, linfonodos) não contam como `Redigido:`.
