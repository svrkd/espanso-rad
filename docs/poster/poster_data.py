# -*- coding: utf-8 -*-
"""Conteúdo curado do pôster de parede — US (match/us.yml).

Cada linha do pôster declara o(s) trigger(s) real(is) que ela cobre, de forma
reconstruível sem heurística de string (split por "/", etc.) — é isso que
scripts/check_poster_coverage.py usa para conferir a cobertura contra
match/us.yml. Ver `linha_triggers()` abaixo para a regra de derivação.

Formato de cada bloco em BLOCOS:

    (titulo_bloco, [LINHA, ...])

Uma LINHA é uma das tuplas:

    ("escada", prefixo, orgao, [ITEM, ...])
        Cobre um trigger por ITEM: trigger = prefixo + sufixo.
        ITEM é (sufixo, rotulo) ou (sufixo, rotulo, [aliases]), onde
        `aliases` é a lista de triggers extras (grafias antigas/duplicadas)
        que expandem para o mesmo achado.

    ("triggers", [trigger, ...], orgao, rotulo)
        Lista explícita de triggers para achados irregulares: modelos
        completos com variante D/E, pares que não seguem prefixo+sufixo,
        ou aliases sem prefixo comum.

    ("nota", texto)
        Linha sem trigger nenhum — só aponta para o Alt+Space.

MODELOS e CURINGAS seguem o mesmo princípio: cada entrada declara a lista
explícita de triggers que cobre (nunca uma string tipo "usinguinald/e" para
ser quebrada depois — isso é exatamente o defeito que este arquivo corrigiu).
"""

BLOCOS = [
    ("ABDOME", [
        ("escada", "vb", "vesícula", [
            ("0", "colecistectomia"), ("1", "litíase"), ("2", "colecistite aguda"),
            ("3", "barro"), ("4", "pólipo"), ("5", "colesterolose"),
            ("6", "calculosa crônica"), ("7", "repleta de cálculos"),
            ("8", "porcelana"), ("9", "paredes espessas/ascite"), ("10", "hipodistendida"),
            ("11", "c/ hidropsia + vias biliares dilatadas", ["vbcole"]),
        ]),
        ("escada", "ch", "fígado difuso", [
            ("1", "incipiente"), ("2", "cirrose"), ("3", "fibrose periportal"), ("4", "congestivo"),
        ]),
        ("escada", "eh", "esteatose", [("1", "grau I"), ("2", "grau II"), ("3", "grau III")]),
        ("escada", "elasto", "elastografia (SRU 2020)", [
            ("1", "≤ 5 kPa normal"), ("2", "< 9 kPa afasta DHCAc"), ("3", "9–13 kPa sugestivo"),
            ("4", "> 13 kPa DHCAc"), ("5", "> 17 kPa hipertensão portal"),
        ]),
        ("triggers", ["elastotec"], "elastografia", "técnica"),
        ("triggers", ["elastoesteatose"], "elastografia", "ressalva esteatose (7–9 kPa)"),
        ("triggers", ["elastoinval"], "elastografia", "IQR/mediana > 30%"),
        ("escada", "fh", "fígado focal", [
            ("1", "cisto"), ("2", "cistos múltiplos"), ("3", "hemangioma?"),
            ("4", "nódulo indeterminado"), ("5", "secundários?"),
        ]),
        ("escada", "ca", "vias biliares", [
            ("1", "dilatação s/ causa"), ("2", "cálculo colédoco"), ("3", "massa periampular"),
            ("4", "aerobilia"), ("5", "Von Meyenburg"), ("6", "cisto de colédoco"),
        ]),
        ("escada", "ba", "baço", [
            ("1", "subcostal"), ("2", "esplenomegalia (IE)"), ("22", "esplenomegalia (diâmetro)"), ("3", "Gamna-Gandy"), ("4", "acessório"),
        ]),
        ("escada", "ap", "apêndice", [("1", "apendicite"), ("2", "processo inflamatório")]),
        ("escada", "ab", "aorta abdominal", [("1", "normal"), ("2", "calcificações parietais")]),
        ("escada", "dabd", "Doppler abdome superior", [("0", "normal")]),
        ("triggers", ["piloronl"], "piloro (pediatria)", "normal"),
        ("triggers", ["piloro1"], "piloro (pediatria)", "estenose hipertrófica"),
        ("escada", "invaginacao", "invaginação (pediatria)", [("1", "ileocólica"), ("2", "delgado transitória")]),
        ("triggers", ["invaginacaorisco"], "invaginação", "sinais de sofrimento de alça"),
        ("triggers", ["adenitemesenterica"], "linfonodos mesentéricos", "adenite mesentérica?"),
    ]),

    ("RINS · BEXIGA", [
        ("escada", "rv", "rins/vias urinárias", [
            ("1", "nefropatia crônica"), ("2", "nefropatia dim. preservadas"),
            ("3", "nefrolitíase", ["rv3p"]), ("4", "nefrolitíase"), ("5", "dilatação s/ causa"),
            ("6", "cálculo obstrutivo"), ("7", "cisto simples"), ("8", "cistos múltiplos"),
            ("9", "cisto complexo"), ("10", "AML?"), ("11", "policística"),
            ("12", "parapiélico"), ("13", "nefrocalcinose"), ("14", "nódulo indeterminado"),
            ("15", "dilatação acentuada"), ("16", "focos ecogênicos", ["usfocos"]),
        ]),
        ("escada", "bx", "bexiga", [
            ("1", "pouca repleção"), ("2", "de esforço"), ("3", "neobexiga"),
            ("4", "material imóvel"), ("5", "massa c/ fluxo"), ("6", "conteúdo hemático"),
            ("7", "ecos em suspensão"), ("8", "balão de sonda"), ("9", "focos gasosos"),
        ]),
        ("escada", "usjuv", "cálculo em JUV", [("1", "direita"), ("2", "esquerda")]),
        ("triggers", ["rvjuv"], "cálculo em JUV", "sem qualificar obstrução, D/E"),
        ("triggers", ["prostn"], "próstata", "impressão vesical"),
        ("triggers", ["enxertoir"], "enxerto renal", "IR elevado"),
        ("triggers", ["enxertoestenose"], "enxerto renal", "estenose arterial"),
        ("triggers", ["enxertotrombose"], "enxerto renal", "trombose venosa"),
        ("triggers", ["enxertofistula"], "enxerto renal", "fístula AV?"),
        ("triggers", ["enxertopseudo"], "enxerto renal", "pseudoaneurisma?"),
        ("triggers", ["enxertocolecao"], "enxerto renal", "coleção (linfocele/urinoma?)"),
        ("triggers", ["enxertohematoma"], "enxerto renal", "hematoma?"),
        ("triggers", ["enxertohidro"], "enxerto renal", "dilatação coletora"),
    ]),

    ("BOLSA ESCROTAL", [
        ("escada", "te", "testículo/bolsa escrotal", [
            ("1", "torção testicular (ausência de fluxo)"),
            ("2", "varicocele à _"),
            ("3", "orquiepididimite à _"),
            ("4", "hérnia inguinoescrotal encarcerada à _"),
            ("5", "microlitíase testicular à _"),
            ("6", "coleção c/ hematocele pós-traumática à _"),
            ("8", "hidrocele à _"), ("9", "cisto de epidídimo/espermatocele"),
            ("10", "nódulo sólido suspeito"), ("11", "cisto testicular simples"),
            ("12", "ectasia da rede testicular"), ("13", "cisto epidermoide"),
            ("14", "torção de apêndice"), ("15", "rotura testicular"),
            ("16", "epididimite"), ("17", "escrotolito"),
        ]),
        ("triggers", ["te7"], "testículo/bolsa escrotal", "testículo ectópico (não visualizado na bolsa)"),
    ]),

    ("PÉLVICA · TRANSVAGINAL", [
        ("escada", "ut", "útero", [
            ("0", "histerectomia total"), ("1", "endométrio espessado"), ("2", "pólipo?"),
            ("3", "adenomiose"), ("4", "ectasia venosa"), ("6", "histerectomia parcial"),
            ("9", "istmocele", ["istmocele1"]),
            ("10", "lâmina anecoica", ["uslamina"]),
            ("13", "cisto de Naboth", ["usnaboth"]),
        ]),
        ("triggers", ["ut7", "bicorno"], "útero", "alteração mülleriana (septado/bicorno)"),
        ("triggers", ["ut5", "ut8", "utbicorno"], "útero", "eco endometrial bipartido (mülleriana?)"),
        ("escada", "mm", "miométrio", [("1", "leiomioma"), ("2", "múltiplos"), ("3", "útero miomatoso")]),
        ("escada", "ov", "ovário", [
            ("1", "conteúdo espesso"), ("2", "cisto simples"), ("3", "micropolicísticos"),
            ("4", "teratoma?"), ("5", "septado"), ("6", "componente sólido"),
            ("7", "endometrioma"), ("8", "heterogêneo"),
            ("9", "SOP", ["sop"]),
            ("10", "teratoma", ["terat1"]),
        ]),
        ("escada", "an", "anexos", [("1", "cisto simples"), ("2", "massa/ectópica?"), ("3", "hidrossalpinge")]),
        ("escada", "diu", "DIU", [
            ("1", "fúndico"), ("2", "atravessa colo"), ("3", "não fúndico"), ("4", "segmento inferior"),
            ("5", "encravamento"), ("6", "rotacionado"), ("7", "perfuração"), ("8", "não caracterizado"),
        ]),
        ("triggers", ["utnc"], "útero não caracterizado", "não caracterizado no presente estudo (histerectomia prévia)"),
        ("triggers", ["ovdnao", "ovenao", "ovbnao"], "ovário", "não caracterizado (D/E/ambos)"),
    ]),

    ("OBSTÉTRICA", [
        ("escada", "ob", "gestacional", [
            ("1", "restos ovulares/coágulos", ["usrestos"]),
            ("2", "hematoma retrocoriônico", ["hretro"]),
        ]),
        ("triggers", ["pfebaixo"], "crescimento", "PFE/CA < p10 (PIG, RCF precoce/tardia nas conclusões)"),
        ("triggers", ["pfealto"], "crescimento", "PFE > p90 (GIG)"),
        ("escada", "umbilical", "artérias umbilicais", [("ip", "IP > p95"), ("zero", "diástole zero"), ("reversa", "diástole reversa")]),
        ("triggers", ["centralizacao"], "Doppler", "relação cérebro-umbilical < p5"),
        ("triggers", ["uterinasalteradas"], "Doppler", "IP médio das uterinas > p95"),
        ("triggers", ["ductovenoso"], "Doppler", "onda a ausente/reversa no DV"),
        ("triggers", ["anemiafetal"], "Doppler", "PVS da ACM ≥ 1,5 MoM"),
        ("triggers", ["oligoamnio"], "líquido amniótico", "oligoâmnio"),
        ("triggers", ["polidramnio"], "líquido amniótico", "polidrâmnio"),
        ("triggers", ["placentabaixa"], "placenta", "inserção baixa (< 2 cm do OCI)"),
        ("triggers", ["placentaprevia"], "placenta", "prévia (recobre o OCI)"),
        ("triggers", ["acretismo1"], "placenta", "espectro do acretismo"),
        ("triggers", ["vasaprevia"], "cordão", "vasa prévia"),
        ("triggers", ["insercaovelamentosa"], "cordão", "inserção velamentosa"),
        ("triggers", ["arteriaunica"], "cordão", "artéria umbilical única"),
        ("triggers", ["circularcordao"], "cordão", "circular cervical"),
        ("escada", "gemelar", "gemelar", [("dc", "dicoriônica"), ("mc", "monocoriônica diamniótica"), ("mm", "monoamniótica")]),
        ("triggers", ["transfusaogemelar"], "gemelar", "transfusão feto-fetal (Quintero)"),
        ("triggers", ["rcfseletiva"], "gemelar", "RCF seletiva"),
        ("triggers", ["tnaumentada"], "11–14 semanas", "TN ≥ 3,5 mm"),
        ("triggers", ["ossonasal"], "11–14 semanas", "osso nasal não caracterizado"),
        ("triggers", ["obitofetal"], "gestacional", "óbito fetal"),
        ("nota", "malformações fetais ob3–ob45 → Alt+Space"),
    ]),

    ("MAMAS · TIREOIDE", [
        ("triggers", ["ma1", "mms1"], "mama", "cistos subcentimétricos (ambas)"),
        ("escada", "ma", "mama", [
            ("11", "cistos subcentimétricos D"), ("12", "cistos subcentimétricos E"),
            ("3", "nódulo único"),
            ("5", "microcistos agrupados"), ("6", "microcistos agrupados (ambas)"),
        ]),
        ("triggers", ["ma3s", "ma4"], "mama", "múltiplos nódulos (≥2 sítios)"),
        ("escada", "axl", "linfonodo axilar normal", [
            ("b", "bilateral"), ("d", "direito"), ("e", "esquerdo"),
        ]),
        ("escada", "ti", "tireoide", [
            ("1", "Chammas II"), ("2", "Chammas III/IV"), ("3", "Graves?"),
            ("4", "Hashimoto?"), ("5", "linfonodo suspeito"),
            ("6", "tireoidite subaguda"),
        ]),
        ("escada", "linfocervical", "linfonodo cervical", [("1", "reacional"), ("2", "liquefação central")]),
        ("triggers", ["adenomapara"], "paratireoide", "adenoma?"),
        ("triggers", ["parotidite1"], "salivares", "parotidite aguda"),
        ("triggers", ["sialolitiase1"], "salivares", "sialolitíase? c/ dilatação ductal"),
        ("escada", "sjogren", "salivares (OMERACT)", [("1", "grau 1"), ("2", "grau 2"), ("3", "grau 3")]),
        ("escada", "parotida", "nódulo de parótida", [("1", "adenoma pleomórfico?"), ("2", "Warthin?")]),
        ("triggers", ["ranula1"], "assoalho da boca", "rânula?"),
        ("triggers", ["tireoglosso1"], "cervical", "cisto tireoglosso"),
        ("triggers", ["branquial1"], "cervical", "cisto branquial"),
    ]),

    ("MÚSCULO-ESQUELÉTICO", [
        ("escada", "mskd", "derrame", [
            ("1", "ausente"), ("2", "pequeno"), ("3", "mod/acentuado"), ("4", "c/ sinovite"),
        ]),
        ("escada", "msks", "sinovite", [("1", "s/ Doppler"), ("2", "c/ Doppler"), ("3", "c/ erosões")]),
        ("escada", "mskb", "bursa", [
            ("1", "normal"), ("2", "lâmina fisiológica"), ("3", "espessamento"),
            ("4", "bursite"), ("5", "c/ sinovite"),
        ]),
        ("escada", "mskt", "tendão", [
            ("1", "normal"), ("2", "tendinopatia"), ("3", "tenossinovite"), ("4", "teno+tendinopatia"),
            ("5", "rotura parcial"), ("6", "rotura completa"), ("7", "rotura crônica"), ("8", "pós-op"),
        ]),
        ("nota", "por segmento: co· jo· mo· om· pd· pu· qd· tz· lm· → Alt+Space"),
    ]),

    ("PARTES MOLES · TÓRAX", [
        ("escada", "pm", "parede/partes moles", [
            ("1", "hérnia"), ("2", "lipoma"), ("3", "coleção"), ("4", "cisto sebáceo"),
            ("5", "edema", ["usedema"]),
            ("6", "diástase do reto", ["diastase1"]),
        ]),
        ("escada", "tx", "tórax (US pulmonar/POCUS)", [
            ("1", "derrame simples"), ("2", "derrame septado + atelectasia"),
            ("3", "consolidação c/ broncograma dinâmico (pneumonia)"),
            ("4", "consolidação c/ broncograma estático (atelectasia/consolidação)"),
            ("5", "consolidação s/ broncograma"),
            ("6", "ausência de deslizamento + lung point (pneumotórax)"),
            ("8", "massa sólida c/ contato pleural"),
            ("9", "nodularidade pleural + derrame (neoplasia?)"),
            ("10", "linhas A (padrão normal)"),
            ("11", "linhas B focais (inespecífico)"),
            ("12", "síndrome intersticial, perfil B (edema cardiogênico)"),
            ("13", "síndrome intersticial, perfil B' (SDRA/pneumonia extensa)"),
            ("14", "padrão assimétrico, perfil A/B (pneumonia)"),
            ("15", "ausência de deslizamento s/ lung point (diferencial)"),
        ]),
    ]),

    ("CRÂNIO · TRANSFONTANELA", [
        ("escada", "tf", "achados neonatais", [
            ("1", "cavum do septo pelúcido"), ("2", "cavum vergae"),
            ("3", "cavum septo pelúcido + vergae"), ("4", "cisto de plexo coroide"),
            ("5", "assimetria ventricular discreta"),
            ("6", "leucomalácia periventricular inicial"), ("7", "leucomalácia periventricular cística"),
            ("8", "ventriculomegalia leve"), ("9", "ventriculomegalia moderada"),
            ("10", "ventriculomegalia acentuada/hidrocefalia"), ("11", "cisto subependimário"),
            ("12", "agenesia de corpo caloso"), ("13", "complexo de Dandy-Walker"),
            ("14", "malformação de Chiari tipo II"),
        ]),
        ("escada", "tfp", "HPIV (Papile)", [
            ("1", "grau I"), ("2", "grau II"), ("3", "grau III"), ("4", "grau IV"),
        ]),
    ]),

    ("VASCULAR", [
        ("escada", "tvp", "venoso", [("1", "TVP aguda"), ("2", "TVP crônica")]),
        ("triggers", ["ustvpc"], "venoso", "trombose venosa profunda (conclusão genérica)"),
        ("escada", "carot", "carótidas", [
            ("1", "EMI"), ("2", "placa"), ("3", "placa de maior risco embólico"), ("4", "<50%"),
            ("5", "50–59/60–69%"), ("6", "70–79/80–89%"), ("7", "oclusão ACI"),
            ("22", "suboclusão ACI"),
            ("8", "TIPIC (carotidínia)"), ("9", "paraganglioma?"), ("10", "intrastent"),
            ("11", "stent sem estenose"), ("12", ">90%"), ("13", "acotovelamento"),
            ("14", "bifurcação alta"), ("15", "calcificações limitando"),
            ("16", "placa detalhada"), ("17", "placa ACC"), ("18", "placa bifurcação"),
            ("19", "placa ACI"), ("20", "placa ACE"), ("21", "normal"),
            ("23", "pós-endarterectomia normal"), ("24", "reestenose pós-endarterectomia"),
            ("25", "placa ulcerada"), ("26", "trombo flutuante"), ("27", "dissecção"),
            ("28", "web carotídeo"), ("29", "arterite (Takayasu)"),
            ("30", "estenose proximal à ACC"), ("31", "displasia fibromuscular"),
        ]),
        ("escada", "vert", "vertebral", [
            ("1", "hipoplasia"), ("2", "roubo subclávia (fluxo retrógrado)"), ("3", "oclusão"),
            ("4", "normal"), ("5", "estenose na origem"), ("6", "oclusão c/ reabitação"),
            ("7", "não individualizada"), ("8", "tortuosidade"),
        ]),
        ("escada", "ds", "roubo subclávio", [
            ("1", "completo (tipo 3)"), ("2", "latente, pico > VDF"), ("3", "latente, pico = VDF"),
            ("4", "latente, pico < VDF"), ("5", "parcial (tipo 2)"),
        ]),
        ("escada", "art", "arterial de membros", [
            ("3", "ateromatose difusa s/ estenose"),
            ("4", "ateromatose difusa (todos os segmentos)"),
            ("1", "ateromatose incipiente"),
            ("2", "ateromatose incipiente (todos os segmentos)"),
            ("19", "calcificação parietal (Mönckeberg)"),
            ("8", "estenose ≥50% (razão >2,0)"),
            ("11", "oclusão segmentar c/ colaterais"),
            ("7", "monofásico distal (tardus parvus)"),
            ("6", "estenose <50% (razão <2,0)"),
            ("9", "estenose ≥80% (razão >4,0)"),
            ("13", "oclusão extensa crônica"),
            ("17", "pseudoaneurisma"),
            ("10", "stent/prótese pérvio"),
            ("14", "aneurisma arterial periférico"),
            ("15", "aneurisma parcialmente trombosado"),
            ("16", "aneurisma trombosado"),
            ("18", "fístula arteriovenosa"),
            ("12", "não caracterização de vaso"),
            ("20", "estenose ilíaca ≥80% c/ tardus parvus"),
            ("21", "desfiladeiro torácico (MMSS)"),
            ("5", "variação anatômica do trajeto"),
        ]),
    ]),
]

# Modelos de exame completo ("us..." → laudo inteiro). Cada entrada é
# (triggers, descricao) com a lista EXPLÍCITA de triggers cobertos — pares
# D/E não são mais uma string tipo "usinguinald/e" para quebrar por "/".
MODELOS = [
    (("usabdtotal", "usabdtotal2"), "abdome total"), (("usabdsup", "usabdsup2"), "abdome superior"),
    (("usrv", "usrv2", "usrvres"), "rins e vias urinárias"), (("usenxertorenal",), "enxerto renal c/ Doppler"), (("usprostata",), "próstata"),
    (("uspelvica", "uspelvica2"), "pélvica"), (("ustv", "ustv2"), "transvaginal"),
    (("usbolsa",), "bolsa escrotal"), (("usbolsad", "usbolsad2"), "bolsa escrotal c/ Doppler"),
    (("usob", "usob2"), "obstétrica"), (("usobd", "usobd2"), "obstétrica c/ Doppler"), (("usob1t",), "obstétrica 1ºT"), (("usmorf2t",), "morfológica 2ºT"),
    (("usmamas",), "mamas"), (("ustireoide", "ustireoiden"), "tireoide"), (("ustireoided",), "tireoide c/ Doppler"),
    (("uscervical",), "cervical"), (("ustorax",), "tórax"), (("usestsup",), "partes moles"),
    (("usparede",), "parede abdominal"),
    (("usinguinald", "usinguinale"), "inguinal D/E"),
    (("usvenosod", "usvenosoe"), "duplex venoso MID/MIE"),
    (("ustvpmid", "ustvpmie"), "venoso MI completo"),
    (("ustvpmsd", "ustvpmse"), "venoso MS completo"),
    (("uscv",), "carótidas e vertebrais c/ Doppler"),
    (("usartmmii",), "arterial MI D/E"),
    (("ustransfontanela",), "transfontanela"), (("usquadrilinfantil",), "quadril infantil (Graf)"),
    (("usrvrn",), "urinário neonatal"),
    (("uscotovelod", "uscotoveloe"), "cotovelo D/E — normal"),
    (("usjoelhod", "usjoelhoe"), "joelho D/E — normal"),
    (("usmaod", "usmaoe"), "mão D/E — normal"),
    (("usombrod", "usombroe"), "ombro D/E — normal"),
    (("uspunhod", "uspunhoe"), "punho D/E — normal"),
    (("usquadrild", "usquadrile"), "quadril D/E — normal"),
    (("ustornozelod", "ustornozeloe"), "tornozelo D/E — normal"),
    (("usped", "uspee"), "pé D/E — normal"),
    (("usmsk",), "coxa/perna/braço/antebraço — normal"),
]

CURINGAS = [
    (("migue1",), "…nas janelas acústicas disponíveis"),
    (("migue2",), "…nas porções caracterizadas"),
    (("gordoo",), "limitação por panículo"),
    (("papv",), "pâncreas/aorta parcialmente visualizados"),
    (("limitgas",), "limitação por gás"),
    (("pv", "pvs"), "…parcialmente visualizado(s) por gás"),
    (("aapv",), "aorta parcialmente visualizada"),
    (("pcnv", "pnv"), "pâncreas não visualizado (gás)"),
    (("anv", "aortanv", "aanv"), "aorta não visualizada (gás)"),
    (("panv", "aortanv1"), "pâncreas e aorta não visualizados (gás)"),
    (("ovn3",), "ovários não visualizados (gás)"),
    (("usnc",), "nódulo mama D/E c/ achados acima"),
    (("usncs",), "nódulos mama D/E c/ achados acima"),
    (("tvppaulo",), "bloco normal duplex venoso MI (femorais/poplítea/tibiais/fibular/safenas)"),
]

# Triggers de match/us.yml que deliberadamente NÃO entram no pôster, com o
# motivo editorial documentado. scripts/check_poster_coverage.py usa esta
# lista para decidir o que é "fora por decisão" versus "esquecido".
#
# Atenção à regra de conclusão (…c$): ela exclui tudo que termina em "c",
# exceto os três triggers abaixo que terminam em "c" por coincidência e não
# são variante de conclusão de nada (não existe "usn", "utn" nem "ustvp"
# como trigger-base): usnc, utnc, ustvpc. Esses três são cobertos
# explicitamente em BLOCOS/CURINGAS acima, não por esta lista.
EXCLUSOES = [
    (r'^ma(?:[a-z].*|(?:1[3-9]|[2-8][0-9])c?)$', 'mamas BI-RADS 2025 — série extensa, consulta por Alt+Space'),
    (r'^colocurto$', 'obstétrica — colo curto (SMFM), achado específico do rastreamento de prematuridade'),
    (r'^(co|jo|mo|om|pd|pu|qd|tz|lm)', 'MSK por segmento — volume alto, cobertura via Alt+Space'),
    (r'^(?!usnc$|utnc$|ustvpc$).*c$', 'variante de conclusão (regra de gramática "…c")'),
    (r'^ob([3-9]|[1-4]\d)c?$', 'malformação fetal — não é agenda de rotina'),
    (r'^(carot|vert|ds|aorta|dabd)\d*c?$', 'Doppler vascular em slot dedicado (carótidas/vertebral/aorta/abdome superior)'),
    (r'^graf', 'quadril infantil, método Graf'),
    (r'^uslirads[1-3]$', 'fígado — rastreamento LI-RADS US, só para população de risco'),
    (r'^rvutd$', 'dilatação do trato urinário pediátrica (UTD) — achado específico'),
    (r'^usaortaabd$', 'aorta abdominal — exame dedicado, fora da agenda de rotina'),
    (r'^orads[2-5]$', 'ginecologia — categoria O-RADS US, frase acessória à conclusão do achado anexial'),
    (r'^orads[a-z]+$|^orads[01][deb]?$', 'ginecologia — série O-RADS US v2022 por descritor do léxico, consulta por Alt+Space'),
    (r'^ut14$', 'endométrio na pós-menopausa — achado específico, consulta por Alt+Space'),
    (r'^(esteatose[1-3]|interfacevb|tensupra|fhptsap|fshspstsap|foca|focas|focoss|chems)$', 'frases avulsas de US vindas do rm.yml e do rx.yml (importação do Texter); eh1-eh3, fh, vb, rv e om cobrem esses achados no pôster'),
    (r'^usbr[3-5]$', 'mamas — frase final de classificação BI-RADS US com conduta, usada junto às conclusões ma*c'),
    (r'^(tipaaf|ticontrole)$', 'tireoide — frases de conduta ACR TI-RADS, usadas junto às conclusões tr*c'),
]


def linha_triggers(linha):
    """Retorna o conjunto de triggers cobertos por uma LINHA de BLOCOS."""
    tipo = linha[0]
    if tipo == "nota":
        return set()
    if tipo == "triggers":
        _, triggers, _orgao, _rotulo = linha
        return set(triggers)
    if tipo == "escada":
        _, prefixo, _orgao, itens = linha
        triggers = set()
        for item in itens:
            sufixo = item[0]
            triggers.add(prefixo + sufixo)
            if len(item) > 2:
                triggers.update(item[2])
        return triggers
    raise ValueError(f"tipo de linha desconhecido: {tipo!r}")


def todos_os_triggers():
    """Todos os triggers cobertos pelo pôster (BLOCOS + MODELOS + CURINGAS)."""
    triggers = set()
    for _titulo, linhas in BLOCOS:
        for linha in linhas:
            triggers |= linha_triggers(linha)
    for triggers_grupo, _desc in MODELOS:
        triggers.update(triggers_grupo)
    for triggers_grupo, _desc in CURINGAS:
        triggers.update(triggers_grupo)
    return triggers
