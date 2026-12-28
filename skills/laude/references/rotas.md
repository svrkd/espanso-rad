# Rotas da base de referência do /laude

Gerado por `scripts/gen_laude_index.py` a partir de `match/*.yml` (sem `legado.yml`). Não edite à mão.

Ache a linha pela modalidade e pela região, abra o índice em `indices/` (TSV: trigger, label, tipo, par, lacunas, alternativas, titulo) e rode `python3 busca.py <trigger> [...]` para ler o texto, com a conclusão do par logo abaixo. Tipos: template, achado, conclusão, fragmento (regras no topo do gerador). Os templates de cada arquivo ficam em `<arquivo>__templates`; nas linhas de seção, "templates" conta os templates daquele banner que estão lá. "`x__1` a `__3`" é um índice só, partido em até 9.000 caracteres por arquivo; os nomes não levam `.tsv`. Seções vizinhas da mesma região podem dividir um índice: dentro dele, cada uma abre com a linha `# SEÇÃO: <nome>`.

| modalidade | região | seção | índice | entradas | templates |
|---|---|---|---|---|---|
| TC | Vascular | ANGIOTOMOGRAFIA DE TÓRAX — ARTÉRIAS PULMONARES | `angio__angiotomografia-de-torax-arterias-pulmonares` | 28 | 1 |
| TC | Vascular | ANGIOTOMOGRAFIA DE TÓRAX — AORTA TORÁCICA | `angio__angiotomografia-de-torax-arterias-pulmonares` | 34 | 2 |
| TC | Vascular | ANGIOTOMOGRAFIA DE TÓRAX — RAIZ AÓRTICA E VALVA AÓRTICA | `angio__angiotomografia-de-torax-arterias-pulmonares` | 14 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE TÓRAX — ARCO AÓRTICO E VARIANTES | `angio__angiotomografia-de-torax-arterias-pulmonares` | 10 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE TÓRAX — VEIAS SISTÊMICAS | `angio__angiotomografia-de-torax-arterias-pulmonares` | 9 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE TÓRAX — VEIAS PULMONARES | `angio__angiotomografia-de-torax-veias-pulmonares` | 13 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE TÓRAX — ÁTRIO ESQUERDO | `angio__angiotomografia-de-torax-veias-pulmonares` | 6 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE TÓRAX — CIRCULAÇÃO SISTÊMICA PULMONAR | `angio__angiotomografia-de-torax-veias-pulmonares` | 4 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA ENCEFÁLICA — ASPECTO NORMAL | `angio__angiotomografia-de-torax-veias-pulmonares` | 4 | 1 |
| TC | Vascular | ANGIOTOMOGRAFIA ENCEFÁLICA — ANEURISMAS | `angio__angiotomografia-de-torax-veias-pulmonares` | 14 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA ENCEFÁLICA — OCLUSÃO E ESTENOSE ARTERIAL | `angio__angiotomografia-de-torax-veias-pulmonares` | 10 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA ENCEFÁLICA — VASCULOPATIAS | `angio__angiotomografia-de-torax-veias-pulmonares` | 8 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA ENCEFÁLICA — VARIANTES ANATÔMICAS | `angio__angiotomografia-de-torax-veias-pulmonares` | 9 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA ENCEFÁLICA — MALFORMAÇÕES E FÍSTULAS | `angio__angiotomografia-de-torax-veias-pulmonares` | 7 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA ENCEFÁLICA — VEIAS E SEIOS DURAIS | `angio__angiotomografia-de-torax-veias-pulmonares` | 9 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA ENCEFÁLICA — HEMORRAGIA | `angio__angiotomografia-de-torax-veias-pulmonares` | 4 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — ASPECTO NORMAL | `angio__angiotomografia-de-torax-veias-pulmonares` | 2 | 1 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — AORTA ABDOMINAL E ILÍACAS | `angio__angiotomografia-de-abdome-aorta-abdominal-e-iliacas` | 32 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — ENDOPRÓTESE E ENXERTO | `angio__angiotomografia-de-abdome-aorta-abdominal-e-iliacas` | 12 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — ARTÉRIAS VISCERAIS | `angio__angiotomografia-de-abdome-aorta-abdominal-e-iliacas` | 18 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — HEMORRAGIA | `angio__angiotomografia-de-abdome-aorta-abdominal-e-iliacas` | 4 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — ARTÉRIAS RENAIS | `angio__angiotomografia-de-abdome-aorta-abdominal-e-iliacas` | 4 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — VARIANTES ARTERIAIS | `angio__angiotomografia-de-abdome-aorta-abdominal-e-iliacas` | 5 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — VEIAS | `angio__angiotomografia-de-abdome-aorta-abdominal-e-iliacas` | 8 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — PELVE | `angio__angiotomografia-de-abdome-pelve` | 12 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE ABDOME — PAREDE ABDOMINAL | `angio__angiotomografia-de-abdome-pelve` | 4 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS INFERIORES — ASPECTO NORMAL | `angio__angiotomografia-de-abdome-pelve` | 2 | 1 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS INFERIORES — ESTENOSE E OCLUSÃO | `angio__angiotomografia-de-abdome-pelve` | 15 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS INFERIORES — ANEURISMAS | `angio__angiotomografia-de-abdome-pelve` | 8 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS INFERIORES — ENXERTO E STENT | `angio__angiotomografia-de-abdome-pelve` | 18 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS INFERIORES — DISSECÇÃO E TRAUMA | `angio__angiotomografia-de-abdome-pelve` | 10 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS INFERIORES — COMPRESSÃO E VASCULOPATIAS | `angio__angiotomografia-de-abdome-pelve` | 6 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS INFERIORES — VARIANTES ANATÔMICAS | `angio__angiotomografia-de-abdome-pelve` | 5 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS INFERIORES — VEIAS | `angio__angiotomografia-de-abdome-pelve` | 2 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS SUPERIORES — ASPECTO NORMAL | `angio__angiotomografia-de-abdome-pelve` | 2 | 1 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS SUPERIORES — DESFILADEIRO TORÁCICO | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 12 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS SUPERIORES — ESTENOSE E OCLUSÃO | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 8 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS SUPERIORES — ANEURISMAS | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 4 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS SUPERIORES — VASCULITE | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 2 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS SUPERIORES — ACESSO PARA HEMODIÁLISE | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 14 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA DE MEMBROS SUPERIORES — VARIANTES ANATÔMICAS | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 3 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — ASPECTO NORMAL | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 2 | 1 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — ESTENOSE E OCLUSÃO CAROTÍDEA | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 16 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — CARACTERÍSTICAS DA PLACA CAROTÍDEA | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 8 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — DISSECÇÃO, DISPLASIA E ANEURISMA | `angio__angiotomografia-de-membros-superiores-desfiladeiro-toracico` | 14 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — TRAUMA (ESCALA DE BIFFL) | `angio__angiotomografia-cervical-trauma-escala-de-biffl` | 10 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — PÓS-OPERATÓRIO, INFLAMAÇÃO E COMPRESSÃO | `angio__angiotomografia-cervical-trauma-escala-de-biffl` | 6 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — PARAGANGLIOMAS | `angio__angiotomografia-cervical-trauma-escala-de-biffl` | 4 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — VARIANTES ANATÔMICAS | `angio__angiotomografia-cervical-trauma-escala-de-biffl` | 3 | 0 |
| TC | Vascular | ANGIOTOMOGRAFIA CERVICAL — VEIAS JUGULARES | `angio__angiotomografia-cervical-trauma-escala-de-biffl` | 4 | 0 |
| TC | Templates completos | templates de angio.yml | `angio__templates` | 8 | 8 |
| DXA | Musculoesquelético (geral) | MEDIDAS POR SÍTIO | `do__medidas-por-sitio` | 10 | 0 |
| DXA | Musculoesquelético (geral) | CLASSIFICAÇÃO (CONCLUSÃO) | `do__medidas-por-sitio` | 6 | 0 |
| DXA | Musculoesquelético (geral) | EXCLUSÕES E SÍTIOS ALTERNATIVOS | `do__medidas-por-sitio` | 9 | 0 |
| DXA | Musculoesquelético (geral) | COMPARAÇÃO COM EXAME ANTERIOR | `do__medidas-por-sitio` | 7 | 0 |
| DXA | Templates completos | templates de do.yml | `do__templates` | 2 | 2 |
| geral | Gerais / Diversos | (sem seção) | `geral__sem-secao` | 19 | 0 |
| RM/TC MSK | Membros superiores | OMBRO | `malu__ombro__1` a `__2` | 148 | 21 |
| RM/TC MSK | Membros superiores | COTOVELO | `malu__cotovelo` | 71 | 5 |
| RM/TC MSK | Membros superiores | PUNHO / MÃO / DEDOS | `malu__punho-mao-dedos__1` a `__2` | 152 | 20 |
| RM/TC MSK | Membros inferiores | QUADRIL / BACIA / SÍNFISE PÚBICA | `malu__quadril-bacia-sinfise-pubica__1` a `__2` | 188 | 19 |
| RM/TC MSK | Membros inferiores | COXA / PERNA | `malu__coxa-perna` | 53 | 8 |
| RM/TC MSK | Membros inferiores | JOELHO | `malu__joelho__1` a `__3` | 228 | 29 |
| RM/TC MSK | Membros inferiores | TORNOZELO / PÉ | `malu__tornozelo-pe__1` a `__3` | 255 | 25 |
| RM/TC MSK | Coluna | COLUNA CERVICAL | `malu__coluna-cervical` | 102 | 7 |
| RM/TC MSK | Coluna | COLUNA TORÁCICA | `malu__coluna-toracica` | 34 | 0 |
| RM/TC MSK | Coluna | COLUNA LOMBOSSACRA | `malu__coluna-lombossacra__1` a `__3` | 242 | 17 |
| RM/TC MSK | Coluna | SACROILÍACAS / SACROCOCCÍGEA | `malu__sacroiliacas-sacrococcigea` | 32 | 0 |
| RM/TC MSK | Musculoesquelético (geral) | PLEXOS E DESFILADEIRO TORÁCICO | `malu__plexos-e-desfiladeiro-toracico` | 21 | 0 |
| RM/TC MSK | Musculoesquelético (geral) | TRONCO: ESCÁPULA, PEITORAL, PAREDE ABDOMINAL E ARCOS COSTAIS | `malu__plexos-e-desfiladeiro-toracico` | 19 | 19 |
| RM/TC MSK | Musculoesquelético (geral) | LESÕES ÓSSEAS, TUMORES E OSTEOMIELITE | `malu__plexos-e-desfiladeiro-toracico` | 29 | 0 |
| RM/TC MSK | Musculoesquelético (geral) | MEDIDAS E ÂNGULOS ORTOPÉDICOS | `malu__plexos-e-desfiladeiro-toracico` | 2 | 4 |
| US/TC/RM (não MSK) | Gerais / Diversos | NÃO-MSK | `malu__nao-msk` | 17 | 5 |
| RM/TC MSK | Gerais / Diversos | GERAIS / OBSERVAÇÕES | `malu__gerais-observacoes` | 22 | 0 |
| RM/TC MSK | Templates completos | templates de malu.yml | `malu__templates__1` a `__3` | 179 | 179 |
| MMG | Mama | DENSIDADE DA MAMA (BI-RADS v2025 a–d) | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 5 | 0 |
| MMG | Mama | MASSAS | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 10 | 0 |
| MMG | Mama | CALCIFICAÇÕES | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 15 | 0 |
| MMG | Mama | ASSIMETRIAS | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 6 | 0 |
| MMG | Mama | DISTORÇÃO ARQUITETURAL | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 2 | 0 |
| MMG | Mama | ACHADOS ASSOCIADOS (BI-RADS v2025: distorção arquitetural, calcificações e | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 4 | 0 |
| MMG | Mama | LINFONODOS (BI-RADS v2025: achado único, intramamário ou axilar) | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 3 | 0 |
| MMG | Mama | CASOS ESPECIAIS | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 21 | 0 |
| MMG | Mama | CATEGORIAS BI-RADS E CONDUTA | `mmg__densidade-da-mama-bi-rads-v2025-ad` | 11 | 0 |
| MMG | Templates completos | templates de mmg.yml | `mmg__templates` | 1 | 1 |
| RM | Técnica | TÉCNICA | `rm__tecnica` | 5 | 0 |
| RM | Crânio / Encéfalo / SNC | CRÂNIO / ENCÉFALO / SNC | `rm__cranio-encefalo-snc__1` a `__2` | 150 | 0 |
| RM | Face / Pescoço | FACE / ÓRBITAS / SEIOS DA FACE / PESCOÇO / ATM | `rm__face-orbitas-seios-da-face-pescoco-atm` | 13 | 0 |
| RM | Coluna | COLUNA | `rm__coluna__1` a `__2` | 158 | 0 |
| RM | Tórax | TÓRAX | `rm__torax` | 35 | 1 |
| RM | Abdome / Pelve | ABDOME / PELVE | `rm__abdome-pelve__1` a `__2` | 235 | 1 |
| RM | Membros superiores | MEMBROS SUPERIORES | `rm__membros-superiores` | 55 | 0 |
| RM | Membros inferiores | MEMBROS INFERIORES | `rm__membros-inferiores__1` a `__2` | 155 | 0 |
| RM | Musculoesquelético (geral) | MUSCULOESQUELÉTICO (GERAL) | `rm__musculoesqueletico-geral` | 11 | 0 |
| RM | Vascular | VASCULAR | `rm__vascular` | 15 | 0 |
| RM | Gerais / Diversos | GERAIS / DIVERSOS | `rm__gerais-diversos` | 16 | 0 |
| RM | Templates completos | templates de rm.yml | `rm__templates__1` a `__3` | 158 | 158 |
| RX | Técnica | TÉCNICA | `rx__tecnica` | 13 | 0 |
| RX | Crânio / Encéfalo / SNC | CRÂNIO / ENCÉFALO / SNC | `rx__cranio-encefalo-snc` | 15 | 1 |
| RX | Face / Pescoço | FACE / ÓRBITAS / SEIOS DA FACE / PESCOÇO / ATM | `rx__face-orbitas-seios-da-face-pescoco-atm` | 7 | 0 |
| RX | Coluna | COLUNA (CERVICAL, TORÁCICA, LOMBAR, SACROCOCCÍGEA) | `rx__coluna-cervical-toracica-lombar-sacrococcigea` | 49 | 2 |
| RX | Tórax | TÓRAX (PULMÃO, MEDIASTINO, CORAÇÃO, ARCOS COSTAIS) | `rx__torax-pulmao-mediastino-coracao-arcos-costais` | 112 | 0 |
| RX | Abdome / Pelve | ABDOME / PELVE | `rx__abdome-pelve` | 28 | 7 |
| RX | Membros superiores | MEMBROS SUPERIORES | `rx__membros-superiores` | 40 | 3 |
| RX | Membros inferiores | MEMBROS INFERIORES | `rx__membros-inferiores` | 100 | 0 |
| RX | Musculoesquelético (geral) | MUSCULOESQUELÉTICO (GERAL) | `rx__musculoesqueletico-geral` | 58 | 0 |
| RX | Templates completos | TEMPLATES COMPLETOS / CABEÇALHOS DE EXAME / ASSINATURAS | `rx__templates-completos-cabecalhos-de-exame-assinaturas` | 11 | 100 |
| RX | Gerais / Diversos | GERAIS / DIVERSOS | `rx__gerais-diversos` | 6 | 0 |
| RX | Templates completos | templates de rx.yml | `rx__templates__1` a `__2` | 113 | 113 |
| TC | Técnica | TÉCNICA | `tc__tecnica` | 20 | 0 |
| TC | Crânio / Encéfalo / SNC | CRÂNIO / ENCÉFALO / SNC | `tc__cranio-encefalo-snc__1` a `__4` | 416 | 0 |
| TC | Face / Pescoço | FACE / ÓRBITAS / SEIOS DA FACE / PESCOÇO / ATM | `tc__face-orbitas-seios-da-face-pescoco-atm__1` a `__5` | 471 | 0 |
| TC | Coluna | COLUNA (CERVICAL, TORÁCICA, LOMBAR, SACROCOCCÍGEA) | `tc__coluna-cervical-toracica-lombar-sacrococcigea__1` a `__3` | 299 | 0 |
| TC | Tórax | TÓRAX (PULMÃO, MEDIASTINO, CORAÇÃO, ARCOS COSTAIS) | `tc__torax-pulmao-mediastino-coracao-arcos-costais__1` a `__5` | 538 | 0 |
| TC | Abdome / Pelve | ABDOME / PELVE | `tc__abdome-pelve__1` a `__6` | 616 | 0 |
| TC | Membros superiores | MEMBROS SUPERIORES | `tc__membros-superiores` | 38 | 0 |
| TC | Membros inferiores | MEMBROS INFERIORES | `tc__membros-inferiores__1` a `__2` | 128 | 0 |
| TC | Musculoesquelético (geral) | MUSCULOESQUELÉTICO (GERAL) | `tc__musculoesqueletico-geral` | 91 | 0 |
| TC | Vascular | VASCULAR | `tc__vascular` | 107 | 11 |
| TC | Templates completos | TEMPLATES COMPLETOS / CABEÇALHOS DE EXAME / ASSINATURAS | `tc__templates-completos-cabecalhos-de-exame-assinaturas` | 19 | 166 |
| TC | Gerais / Diversos | GERAIS / DIVERSOS | `tc__gerais-diversos__1` a `__2` | 174 | 0 |
| TC | Templates completos | templates de tc.yml | `tc__templates__1` a `__3` | 177 | 177 |
| TC | Abdome / Pelve | NEOPLASIAS | `tc_abd__neoplasias` | 46 | 0 |
| TC | Abdome / Pelve | OSSO | `tc_abd__neoplasias` | 17 | 0 |
| TC | Abdome / Pelve | ESTÔMAGO / DUODENO | `tc_abd__estomago-duodeno` | 74 | 0 |
| TC | Abdome / Pelve | FÍGADO | `tc_abd__figado__1` a `__2` | 128 | 0 |
| TC | Abdome / Pelve | VESÍCULA BILIAR / VIAS BILIARES | `tc_abd__vesicula-biliar-vias-biliares` | 71 | 0 |
| TC | Abdome / Pelve | PÂNCREAS | `tc_abd__pancreas__1` a `__2` | 120 | 0 |
| TC | Abdome / Pelve | ADRENAIS | `tc_abd__adrenais` | 10 | 0 |
| TC | Abdome / Pelve | BAÇO | `tc_abd__adrenais` | 18 | 0 |
| TC | Abdome / Pelve | RIM | `tc_abd__rim__1` a `__3` | 192 | 0 |
| TC | Abdome / Pelve | BEXIGA / URETERES | `tc_abd__bexiga-ureteres` | 21 | 0 |
| TC | Abdome / Pelve | APÊNDICE CECAL | `tc_abd__bexiga-ureteres` | 48 | 0 |
| TC | Abdome / Pelve | VASCULAR | `tc_abd__vascular__1` a `__2` | 97 | 0 |
| TC | Abdome / Pelve | PELVE | `tc_abd__pelve` | 57 | 0 |
| TC | Abdome / Pelve | INTESTINO | `tc_abd__intestino__1` a `__2` | 190 | 0 |
| TC | Abdome / Pelve | PERITÔNIO / RETROPERITÔNIO / MESENTÉRIO | `tc_abd__peritonio-retroperitonio-mesenterio` | 35 | 0 |
| TC | Abdome / Pelve | OSSO / PARTES MOLES | `tc_abd__peritonio-retroperitonio-mesenterio` | 13 | 0 |
| TC | Abdome / Pelve | HÉRNIAS | `tc_abd__peritonio-retroperitonio-mesenterio` | 22 | 0 |
| TC | Abdome / Pelve | OUTROS | `tc_abd__peritonio-retroperitonio-mesenterio` | 28 | 0 |
| US | Abdome / Pelve | ABDOME TOTAL / SUPERIOR — FÍGADO, VIAS BILIARES, VESÍCULA BILIAR, BAÇO E APÊNDICE | `us__abdome-total-superior-figado-vias-biliares-vesicula-biliar-baco-e-apendice__1` a `__2` | 104 | 4 |
| US | Abdome / Pelve | RINS, VIAS URINÁRIAS, BEXIGA E PRÓSTATA | `us__rins-vias-urinarias-bexiga-e-prostata` | 79 | 6 |
| US | Abdome / Pelve | PÉLVICA GINECOLÓGICA E TRANSVAGINAL | `us__pelvica-ginecologica-e-transvaginal__1` a `__2` | 155 | 4 |
| US | Abdome / Pelve | OBSTÉTRICA | `us__obstetrica` | 64 | 6 |
| US | Abdome / Pelve | OBSTÉTRICA — SNC FETAL | `us__obstetrica-snc-fetal` | 44 | 0 |
| US | Abdome / Pelve | OBSTÉTRICA — FACE E PESCOÇO FETAL | `us__obstetrica-snc-fetal` | 4 | 0 |
| US | Abdome / Pelve | OBSTÉTRICA — TÓRAX FETAL | `us__obstetrica-snc-fetal` | 12 | 0 |
| US | Abdome / Pelve | OBSTÉTRICA — PRIMEIRO TRIMESTRE | `us__obstetrica-snc-fetal` | 30 | 0 |
| US | Mama | MAMAS E LINFONODOS AXILARES | `us__mamas-e-linfonodos-axilares` | 118 | 1 |
| US | Mama | ALIASES DESCRITIVOS DE MA13–MA86 | `us__aliases-descritivos-de-ma13ma86` | 78 | 0 |
| US | Musculoesquelético (geral) | MÚSCULO-ESQUELÉTICO — PARTES MOLES E MÚSCULOS (GERAL) | `us__musculo-esqueletico-partes-moles-e-musculos-geral` | 97 | 1 |
| US | Membros superiores | MÚSCULO-ESQUELÉTICO — OMBRO | `us__musculo-esqueletico-ombro__1` a `__2` | 150 | 2 |
| US | Membros superiores | MÚSCULO-ESQUELÉTICO — COTOVELO | `us__musculo-esqueletico-cotovelo` | 77 | 2 |
| US | Membros superiores | MÚSCULO-ESQUELÉTICO — PUNHO E MÃO | `us__musculo-esqueletico-punho-e-mao__1` a `__2` | 135 | 4 |
| US | Membros inferiores | MÚSCULO-ESQUELÉTICO — QUADRIL | `us__musculo-esqueletico-quadril` | 46 | 2 |
| US | Membros inferiores | MÚSCULO-ESQUELÉTICO — JOELHO | `us__musculo-esqueletico-quadril` | 70 | 2 |
| US | Membros inferiores | MÚSCULO-ESQUELÉTICO — TORNOZELO E PÉ | `us__musculo-esqueletico-tornozelo-e-pe__1` a `__2` | 154 | 4 |
| US | Abdome / Pelve | BOLSA ESCROTAL | `us__bolsa-escrotal` | 33 | 3 |
| US | Abdome / Pelve | PAREDE ABDOMINAL, PARTES MOLES E REGIÃO INGUINAL | `us__bolsa-escrotal` | 14 | 4 |
| US | Face / Pescoço | TIREOIDE E REGIÃO CERVICAL | `us__tireoide-e-regiao-cervical` | 43 | 4 |
| US | Tórax | TÓRAX | `us__torax` | 28 | 1 |
| US | Crânio / Encéfalo / SNC | CRÂNIO / TRANSFONTANELA (NEONATAL) | `us__cranio-transfontanela-neonatal` | 25 | 1 |
| US | Membros inferiores | QUADRIL INFANTIL (MÉTODO DE GRAF) | `us__quadril-infantil-metodo-de-graf` | 20 | 3 |
| US | Vascular | VASCULAR — DOPPLER VENOSO DE MEMBROS | `us__vascular-doppler-venoso-de-membros` | 6 | 6 |
| US | Vascular | VASCULAR — MAPEAMENTO VENOSO DE MEMBROS INFERIORES | `us__vascular-doppler-venoso-de-membros` | 46 | 0 |
| US | Vascular | VASCULAR — DOPPLER ARTERIAL DE MEMBROS SUPERIORES E INFERIORES | `us__vascular-doppler-arterial-de-membros-superiores-e-inferiores` | 42 | 1 |
| US | Vascular | VASCULAR — DOPPLER DE ARTÉRIAS CERVICAIS (CARÓTIDAS E VERTEBRAIS) | `us__vascular-doppler-de-arterias-cervicais-carotidas-e-vertebrais__1` a `__2` | 81 | 1 |
| US | Vascular | VASCULAR — DOPPLER DO ABDOME SUPERIOR (PORTAL, HEPÁTICO, ESPLÊNICO, MESENTÉRICO) | `us__vascular-doppler-do-abdome-superior-portal-hepatico-esplenico-mesenterico` | 47 | 0 |
| US | Vascular | VASCULAR — AORTA ABDOMINAL | `us__vascular-doppler-do-abdome-superior-portal-hepatico-esplenico-mesenterico` | 22 | 1 |
| US | Gerais / Diversos | FRASES AUXILIARES / CURINGAS (USO TRANSVERSAL) | `us__frases-auxiliares-curingas-uso-transversal` | 16 | 0 |
| US | Templates completos | templates de us.yml | `us__templates` | 63 | 63 |
