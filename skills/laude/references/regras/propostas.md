# Regras do /laude: propostas de padrão (só quando o usuário pede a lista)

Carregado pela chamada de abertura (`--regras`), conforme a tabela ROTEAMENTO DE REGRAS do SKILL.md. Vale junto com o SKILL.md e, onde trata do mesmo ponto, prevalece sobre ele. Nomes de seção em maiúsculas remetem ao SKILL.md ou a outro arquivo de regras.

PROPOSTA DE PADRÃO
- Quando a consulta mostra algo que deveria virar padrão, a resposta termina com um prompt pronto para o usuário mandar ao Claude Code no repositório `espanso-rad`. Casos:
  - template escolhido pelo usuário depois de pergunta → linha nova em `skills/laude/references/padroes.tsv`;
  - frase redigida pela skill (`Redigido:`) ou texto ditado para achado sem frase na base → novo match via `/add-espanso`, com o texto final e o par de conclusão;
  - usuário corrigiu ou reescreveu a frase da base, ou pediu outro jeito de escrever → alterar aquele match (arquivo e trigger nomeados) ou criar variante;
  - lado, sexo ou outro dado fixo do template trocado porque o usuário disse outro → transformar o dado fixo em alternativa (`DIREITO / ESQUERDO`) no match;
  - pergunta que a skill teve de fazer e que dependia de preferência, não de dado do exame (alternativa `/` escolhida, formato de medida, ordem, unidade, fase) → regra nova no `skills/laude/SKILL.md` ou alternativa padrão no match;
  - frase da base com dado fixo que gerou pergunta ou `[COMPLETAR]` (ex.: "segmentares e subsegmentares") → partir a frase em variantes ou trocar o dado por `_`;
  - troca do reconhecimento de voz confirmada pelo usuário e ausente do glossário → linha nova em `skills/laude/references/glossario-voz.tsv`.
- Acúmulo: as propostas não saem a cada laudo. A skill guarda as da conversa e só as lista quando o usuário pedir ("/laude propostas" ou equivalente), todas, sem limite de número.
- Formato: uma linha por proposta: `Proposta para o Claude Code: "<prompt>"`. O prompt é autossuficiente: nomeia arquivo, trigger, texto atual e texto ou regra pedida, sem depender desta conversa.
- Nada a propor: nenhuma linha. Não propor o que já está em `padroes.tsv` ou nas regras desta skill.
