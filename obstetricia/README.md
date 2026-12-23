# Percentis obstétricos

Calculadora de percentis por idade gestacional, só biblioteca padrão do Python (3.9+). Não faz parte do Espanso nem da skill `/laude`.

```
python3 obstetricia/percentis.py --ig 38s0d --ip-au 0,77 --ip-acm 1,91 --cc 35,3 --ca 33 --cf 7,2
python3 obstetricia/percentis.py --ig 38+0 --cc 35,3 --curva cc=snijders1994 --json
python3 obstetricia/percentis.py --ig 39s0d --ila 6,5 --mbv 2,4   # percentis + frases de Análise/Conclusão
python3 obstetricia/percentis.py --listar-curvas
python3 -m unittest obstetricia/test_percentis.py
```

Unidades de entrada: biometria, índice de líquido amniótico e maior bolsão em cm, peso em g, morfologia em mm, PVS em cm/s; vírgula decimal aceita. IG fora da faixa da curva dá erro (sem extrapolação); valor implausível ou provável troca mm/cm dá aviso. Peso e RCP são calculados quando faltam e há CA+CF ou IP ACM+IP AU.

- `FONTES.md`: curva, artigo, equação ou tabela, unidade, faixa de IG e ressalvas de cada medida.
- `RELATORIO.md`: validação contra Fetalmed e Fetal Medicine Barcelona, com veredito por medida.
- `validacao/`: geradores de casos sintéticos, coletores (Playwright, ritmo baixo), comparador e CSVs.
