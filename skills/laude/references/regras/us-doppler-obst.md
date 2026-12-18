# Regras do /laude: US Doppler (carótidas, venoso) e US obstétrico

Carregado pela chamada de abertura (`--regras`), conforme a tabela ROTEAMENTO DE REGRAS do SKILL.md. Vale junto com o SKILL.md e, onde trata do mesmo ponto, prevalece sobre ele. Nomes de seção em maiúsculas remetem ao SKILL.md ou a outro arquivo de regras.

US E DOPPLER (territórios)
- US Doppler de carótidas: máscara `uscv`. VDF da ACC não é pedida. Relações de velocidade não alteradas ficam escritas abaixo do limiar ("< 2,0 / < 2,0"), sem mudar o formato da máscara. Razão ACI/ACC não ditada, com VPS da ACI e da ACC ditadas: calcular (VPS ACI / VPS ACC da linha da máscara, duas casas decimais) e preencher, sem aviso (fórmula do `/carotidas`).
- US Doppler venoso: trombose ditada sem cronicidade ou grau de oclusão → frase da base como está, sem pergunta.
- US obstétrico: biometria ditada sem IG ou peso fetal estimado → perguntar se o usuário quer calculado. Sim, sem fórmulas documentadas em `references/` (Hadlock, versão e tabela de IG definidas): `[COMPLETAR]` e avisar. Nunca calcular de memória.
- US obstétrico: grau de maturidade placentária (Grannum) sempre em algarismo romano (I, II, III; grau 0 fica 0), mesmo quando ditado em arábico.
