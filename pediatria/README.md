# Medidas pediátricas

Calculadora de referência de dimensões de órgãos por idade e sexo, só biblioteca padrão do Python (3.9+). Não faz parte do Espanso nem da skill `/laude`. Entrada só por idade e sexo: altura e peso não entram.

```
python3 pediatria/medidas.py --idade 8a4m --sexo M --rim-d 8,9 --rim-e 9,1 --figado 12,1 --baco 9
python3 pediatria/medidas.py --idade 13a --sexo M --testiculo-d 3,1x2,0x1,6 --testiculo-e 3x1,9x1,6
python3 pediatria/medidas.py --idade 6a --bexiga-pre 180 --bexiga-pos 35 --json
python3 pediatria/medidas.py --idade 9a --sexo F --tireoide-ld 1,2x1,3x3,8 --tireoide-le 1,1x1,2x3,6
python3 pediatria/medidas.py --idade 9a --sexo F --utero 3,5x1,5x1,2 --ovario-d 2,2x1,4x1,1 --ovario-e 2x1,3x1
python3 pediatria/medidas.py --idade 7a --parede-vesical 4 --replecao vazia
python3 pediatria/medidas.py --listar-curvas
python3 -m unittest pediatria/test_medidas.py
```

Unidades: rim, fígado, baço e eixos (testículo, tireoide, útero, ovário) em cm; volumes vesicais em ml; parede vesical em mm; vírgula decimal aceita. Idade fora da faixa da curva dá erro (sem extrapolação); valor implausível ou provável troca mm/cm dá erro com sugestão. A saída traz valor, percentil ou faixa, curva, alerta de alteração e as frases de Análise e Conclusão; com rim ou fígado alterado, acrescenta a nota sobre a referência sem ajuste para a estatura. Com os dois rins ou os dois testículos, avalia também a média (a medida com que Obrycki 2023 e Joustra 2015 montaram as curvas). Na tireoide, sem `--curva`, mostra também a OMS quando a idade cabe nela (6 a 12 anos); se o volume passa do P97 da OMS mas não do KiGGS, a Análise e a Conclusão dizem as duas coisas.

- `FONTES.md`: curva, artigo, tabela ou equação, unidade, faixa de idade e ressalvas.
- `RELATORIO.md`: validação por medida e veredito.
- `validacao/`: gerador de casos sintéticos, comparador, conferência da transcrição contra o XML dos artigos abertos e `casos.csv`.
