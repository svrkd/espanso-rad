# Regras do /laude: US (todos)

Impresso sozinho pelo `busca.py` conforme a `--rota`. Vale junto com o SKILL.md.

US E DOPPLER (gerais; carótidas, Doppler venoso e obstétrico em `regras/us-doppler-obst.md`)
- Exame de US sem Doppler pedido pode ter descrição de padrão ao Doppler num achado, quando o usuário a informar. Isso não muda título, técnica nem template: continuam os do exame sem Doppler (o título e a técnica refletem o pedido médico e o faturamento). Template, título e técnica com Doppler só quando o usuário disser que o estudo é com Doppler.
- Bexiga com repleção reduzida, em qualquer US (abdome, rins, próstata, pélvico), com o trigger (`bx1`) ou só com o grau dito ("pouco", "parcialmente", "moderadamente repleta", "repleção parcial"): automático, sem o usuário pedir a conclusão e sem bloco de alerta. O grau dito entra nas duas frases:
  - pouco repleta, pequena repleção ou `bx1`: "Bexiga com pequena repleção, o que prejudica a caracterização de suas paredes e conteúdo anecoico." C: "Bexiga pouco repleta, de avaliação limitada."
  - parcialmente repleta, repleção parcial: "Bexiga com repleção parcial, o que prejudica a caracterização de suas paredes e conteúdo anecoico." C: "Bexiga parcialmente repleta, de avaliação limitada."
  - moderadamente repleta, repleção moderada: "Bexiga com repleção moderada, o que prejudica a caracterização de suas paredes e conteúdo anecoico." C: "Bexiga moderadamente repleta, de avaliação limitada."
  A frase da Análise fica no lugar da linha da bexiga, nunca na Técnica. Em US nunca entram o texto do `mijou` ("prejudicada") nem o `tcxixi`, que são de TC: "mijou" dito num US é esta conclusão.
- Esteatose no US, frases pelo grau ditado: `eh1`/`eh1c` (grau I), `eh2`/`eh2c` (grau II), `eh3`/`eh3c` (grau III), que trocam a linha do fígado e têm a sua própria conclusão. Sem grau: perguntar o grau.
- Ateromatose aórtica no US de abdome sem Doppler: `ab2` e `ab2c`, nunca `aorta3`.
- Outros números: velocidades (cm/s) sempre com uma casa decimal ("85" → "85,0 cm/s"); índices e relações (IR, IP, razões de velocidade) sempre com duas casas ("0,7" → "0,70"), exceto o texto de limiar fixo da máscara ("< 2,0 / < 2,0" do `uscv`), que fica como está; ângulos e graus (Graf, Cobb) como ditados, inteiros sem decimal; volume prostático ditado em gramas fica em gramas.

CONCLUSÃO NO US
- Ultrassonografia (qualquer território): a Conclusão é impressão diagnóstica sintética, não cópia da frase descritiva. Com par `xc`, o par, completado com o que a Análise acrescentou de relevante (grau, lado, achado associado): "Moderado derrame articular tibiotalar.", "Fasciíte plantar e pequeno esporão calcâneo plantar.". Sem par (texto ditado), frase curta com o diagnóstico ou a hipótese principal, sem a descrição ecográfica: "Sinais de bursite retrocalcaneana.", "Tenossinovite dos tendões tibial posterior e flexor longo dos dedos.", "Edema do tecido celular subcutâneo.", "Pequena quantidade de líquido adjacente ao ligamento colateral medial distal, podendo corresponder a bursite anserina.". O hedge da Análise ("podendo corresponder", "sugerindo") vira "Sinais de" ou fica como hipótese, sem acrescentar diagnóstico que a Análise não sustenta. Vale sobre a regra geral de cópia integral.
