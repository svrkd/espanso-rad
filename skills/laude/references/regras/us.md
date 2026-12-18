# Regras do /laude: US (todos)

Impresso sozinho pelo `busca.py` conforme a `--rota`. Vale junto com o SKILL.md.

US E DOPPLER (gerais; carótidas, Doppler venoso e obstétrico em `regras/us-doppler-obst.md`)
- Exame de US sem Doppler pedido pode ter descrição de padrão ao Doppler num achado, quando o usuário a informar. Isso não muda título, técnica nem template: continuam os do exame sem Doppler (o título e a técnica refletem o pedido médico e o faturamento). Template, título e técnica com Doppler só quando o usuário disser que o estudo é com Doppler.
- Bexiga pouco repleta (`bx1`): a frase do `bx1` ("Bexiga com pequena repleção, o que prejudica a caracterização de suas paredes e conteúdo anecoico.") fica na Análise, no lugar da bexiga, e não vai para a Técnica. A conclusão padrão dela é a frase do `mijou` ("Bexiga pouco repleta, de avaliação prejudicada."), no lugar da cópia da frase da Análise.
- Esteatose no US, frases pelo grau ditado: `eh1`/`eh1c` (grau I), `eh2`/`eh2c` (grau II), `eh3`/`eh3c` (grau III), que trocam a linha do fígado e têm a sua própria conclusão. Sem grau: perguntar o grau.
- Ateromatose aórtica no US de abdome sem Doppler: `ab2` e `ab2c`, nunca `aorta3`.
- Outros números: velocidades (cm/s) sempre com uma casa decimal ("85" → "85,0 cm/s"); índices e relações (IR, IP, razões de velocidade) sempre com duas casas ("0,7" → "0,70"), exceto o texto de limiar fixo da máscara ("< 2,0 / < 2,0" do `uscv`), que fica como está; ângulos e graus (Graf, Cobb) como ditados, inteiros sem decimal; volume prostático ditado em gramas fica em gramas.

CONCLUSÃO NO US
- Ultrassonografia (qualquer território): a Conclusão é impressão diagnóstica sintética, não cópia da frase descritiva. Com par `xc`, o par, completado com o que a Análise acrescentou de relevante (grau, lado, achado associado): "Moderado derrame articular tibiotalar.", "Fasciíte plantar e pequeno esporão calcâneo plantar.". Sem par (texto ditado), frase curta com o diagnóstico ou a hipótese principal, sem a descrição ecográfica: "Sinais de bursite retrocalcaneana.", "Tenossinovite dos tendões tibial posterior e flexor longo dos dedos.", "Edema do tecido celular subcutâneo.", "Pequena quantidade de líquido adjacente ao ligamento colateral medial distal, podendo corresponder a bursite anserina.". O hedge da Análise ("podendo corresponder", "sugerindo") vira "Sinais de" ou fica como hipótese, sem acrescentar diagnóstico que a Análise não sustenta. Vale sobre a regra geral de cópia integral.
