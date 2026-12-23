# Regras do /laude: US Doppler (carótidas, venoso) e US obstétrico

Carregado pela chamada de abertura (`--regras`), conforme a tabela ROTEAMENTO DE REGRAS do SKILL.md. Vale junto com o SKILL.md e, onde trata do mesmo ponto, prevalece sobre ele. Nomes de seção em maiúsculas remetem ao SKILL.md ou a outro arquivo de regras.

US E DOPPLER (territórios)
- US Doppler de carótidas: máscara `uscv`. VDF da ACC não é pedida. Relações de velocidade não alteradas ficam escritas abaixo do limiar ("< 2,0 / < 2,0"), sem mudar o formato da máscara. Razão ACI/ACC não ditada, com VPS da ACI e da ACC ditadas: calcular (VPS ACI / VPS ACC da linha da máscara, duas casas decimais) e preencher, sem aviso (fórmula do `/carotidas`).
- US Doppler venoso: trombose ditada sem cronicidade ou grau de oclusão → frase da base como está, sem pergunta.
- US obstétrico: percentis de biometria, peso fetal, Doppler e líquido amniótico sempre por `python3 references/percentis.py`, com as regras do pacote `obstetrico` (`busca.py --freq-us obstetrico`): IG da datação, percentil do aparelho prevalece, texto da saída substitui as linhas da máscara. Peso fetal estimado não ditado → o script calcula por Hadlock 1985 a partir da biometria (exige CA e CF); IG não ditada → perguntar. Nunca calcular de memória.
