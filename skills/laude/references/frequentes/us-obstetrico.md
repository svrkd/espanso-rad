US FREQUENTE: OBSTÉTRICO E MORFOLÓGICO
== MÁSCARAS ==
@M usob
@M usobd
@M usob1t
@M usmorf2t
== ACHADOS ==
@ tnaumentada ossonasal oligoamnio polidramnio placentabaixa placentaprevia
REGRAS:
- As legendas do fim da máscara (erro da datação e graus de Grannum) servem só para consulta e nunca entram no laudo. A "Obs.:" fica.
- Idade gestacional não ditada: perguntar antes de montar. Datação por ultrassonografia prévia e por biometria, as duas ditadas: duas frases na Conclusão, "Gestação tópica, única, correspondendo a _ semanas e _ dias, de acordo com a ultrassonografia prévia." e "Biometria fetal compatível com _ semanas e _ dias (erro de +/- _ dias)."°, com o erro da legenda.
- Grau de maturidade placentária (Grannum) sempre em romano, mesmo ditado em arábico ("grau 1" → "Grau I"; grau 0 fica 0).
- Morfológico: "Morfologia fetal:" com um segmento por linha. Medida ditada sem linha na máscara entra na biometria: prega nucal depois do diâmetro interorbitário interno ("Prega nucal medindo _ cm."°); espessura da placenta na frase da placenta (", com espessura de _ cm"°); genitália ditada depois de "Rins e bexiga…" ("Genitália externa de aspecto {masculino|feminino}."°).
- Morfológico sem linha de colo uterino e sem Doppler, salvo ditado. Colo por via transvaginal, só quando dito: Técnica, "Avaliação complementar do colo uterino com transdutor endocavitário multifrequencial, por via transvaginal."°; Análise, depois do líquido amniótico, "Colo uterino medindo _ cm (normal a partir de 2,5 cm), com orifício interno fechado."°; C: "Colo uterino de comprimento normal."°
- "Átrio", "corno ventricular" e "corno do ventrículo" ditados no morfológico são a mesma medida: a linha do átrio.
- Percentis (biometria, peso fetal, Doppler, líquido amniótico): sempre por `python3 references/percentis.py`, nunca de memória nem estimados. Uma chamada por exame com tudo o que foi ditado: `--ig 32s3d --dbp 8,1 --cc 29,5 --ca 27,8 --cf 6,2 --peso 1850 --ip-au 1,05 --ir-au 0,65 --ip-acm 1,9 --ir-acm 0,82 --ip-ut 0,9 --pvs-acm 45 --ila 12 --mbv 4,5` (só as ditadas; biometria e líquido em cm, peso em gramas, PVS em cm/s; ossos longos, cerebelo, cisterna, átrio, DIO, DEO e osso nasal em mm). A RCP sai sozinha de IP ACM e IP AU; ditada, `--rcp`.
- Quais percentis entram, conforme o pedido (vale para o exame todo):
  - Nada dito: todos, como acima.
  - "Sem percentis" (ou equivalente): não rodar o script. Linhas da máscara sem a parte do percentil ("Diâmetro biparietal medindo 8,1 cm."; "Peso fetal estimado (Hadlock): 1.850 gramas (variação de +/- 15%)."; " IR = 0,65. IP = 1,05."; "IPC / IPU = 1,6."), sem a linha "Feto crescendo no percentil _" na Conclusão. Doppler e líquido só como ditados; peso não ditado → `[COMPLETAR]`.
  - "Só os alterados": `--mostrar-percentis alterados`. O texto da saída já traz percentil só onde a medida está fora da faixa normal (biometria e peso abaixo do P10 ou acima do P90; IP da AU e das uterinas acima do P95; IP da ACM e RCP abaixo do P5; líquido fora de P5–P95 ou do corte).
  - "Só com <medidas>" (ex.: só peso e CA): `--mostrar-percentis peso,ca` (nomes: dbp, cc, ca, cf, peso, ip_au, ip_acm, rcp, ip_ut, ila, mbv).
  - Nos dois últimos, o percentil do peso aparece sempre (a saída já o traz), e a linha "Feto crescendo no percentil _" fica.
- IG do cálculo: a da datação (ultrassonografia prévia ou DUM ditada), nunca a da biometria do próprio exame. Sem ela, perguntar antes de montar. Resposta de que não há datação (exame só pela biometria fetal): `--sem-datacao` com a IG da biometria; o peso sai sem percentil e a linha "Feto crescendo no percentil _" sai da Conclusão.
- Percentil ditado ou lido no relatório do aparelho (texto ou foto) prevalece e não é recalculado: `--percentil cc=94`, `--percentil ip_au=>95` (no PVS da ACM, o MoM: `--percentil pvs_acm=1,3`). O script calcula só os que faltam. Foto: listar ao usuário as medidas e percentis lidos antes de montar.
- A saída traz texto pronto, que substitui as linhas da máscara sem retoque: "Análise (biometria)" → linhas da biometria; "Análise (Doppler)" → bloco "Doppler obstétrico:"; "Conclusão (Doppler)" → linha "Estudo Doppler-sonográfico…" da Conclusão (anemia em parágrafo próprio, como sai); "Análise (líquido amniótico)" → linha do líquido; "Conclusão (líquido amniótico)", quando houver, → linha própria na Conclusão, depois da linha do crescimento. "Feto crescendo no percentil _" recebe o percentil da linha do peso ("Feto crescendo no percentil 6 para a idade gestacional."; "abaixo do percentil 1" → "Feto crescendo abaixo do percentil 1 para a idade gestacional.").
- Peso fetal estimado ditado (do aparelho): `--peso`, e vale o ditado. Não ditado, com CA e CF ditadas: o script calcula pela fórmula de Hadlock 1985 com mais parâmetros disponíveis (DBP, CC, CA, CF) e escreve a linha do peso, sem perguntar. Sem CA ou CF: `[COMPLETAR]` no peso. IR não ditado: o script já escreve `[COMPLETAR]`.
- Medidas sem campo de percentil na máscara (ossos longos, cerebelo etc. do morfológico): a linha fica como na máscara; percentil fora de P5–P95 na saída (ALERTA) é avisado ao usuário, não escrito. Medida fora da faixa de IG da curva: a linha sai só com o valor; avisar. Linhas de "ALERTA", notas do script e os parênteses de saída vazia ("(nada a acrescentar…)") nunca entram no laudo; seção sem frase não gera linha.
