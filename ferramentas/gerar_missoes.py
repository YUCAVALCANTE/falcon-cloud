#!/usr/bin/env python3
"""Finch.stat · conteúdo das missões (Ato I, mundos 01 a 04, neste arquivo; os outros atos em ferramentas/missoes_ato*.py).

Fonte única do conteúdo do jogo: este arquivo gera conteudo/mundos.json e conteudo/missoes/<id>.json.
    python3 ferramentas/gerar_missoes.py            # grava os arquivos
    python3 ferramentas/gerar_missoes.py --conferir # só confere se os arquivos estão em dia (usado no CI)

Formato de uma etapa (lido por js/jogo/motor.js):
    pergunta   texto da personagem (pode ter **destaque**)
    dados      tabela de fichas mostrada junto (opcional)
    previsao   { pergunta, opcoes, certa, explica }: escolher e dizer a certeza ANTES de ver a bancada
    bancada    { tipo, ... } uma das bancadas de js/jogo/bancadas.js
    resposta   { tipo: 'meta' } (vale a meta da bancada) | { tipo: 'escolha', opcoes } | { tipo: 'numero', valor | stat+valores, tol, erros }
    esperarMeta  com bancada de meta e resposta de escolha: a pergunta só aparece depois da meta
    pistas     degraus; o último é sempre um exemplo resolvido
    concluir   texto depois do acerto;  regra: frase para o diário de campo
Os números dos dados são inventados para ensinar (a interface rotula toda simulação).
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / "conteudo"


sys.path.insert(0, str(RAIZ / "ferramentas"))
from textos import P, op, termo  # noqa: E402


# ===================================================================================================
# MUNDO 01 · FIELD NOTES
# ===================================================================================================
FICHA = {
    "legenda": P("Ficha de campo da Bruma · aves capturadas e soltas no bosque, outubro", "Bruma's field sheet · birds caught and released in the woodland, October"),
    "colunas": [P("anilha", "ring"), P("espécie", "species"), P("massa (g)", "mass (g)"), P("asa (mm)", "wing (mm)"), P("plumagem", "plumage"), P("ovos no ninho", "eggs in nest")],
    "linhas": [
        ["A-1041", P("tentilhão", "finch"), 22, 78.5, P("boa", "good"), 4],
        ["A-1042", P("tentilhão", "finch"), 19, 76.0, P("regular", "fair"), 3],
        ["A-1043", P("chapim", "tit"), None, 61.5, P("boa", "good"), 6],
        ["A-1044", P("tentilhão", "finch"), 21, 79.0, P("ruim", "poor"), 4],
        ["A-1045", P("chapim", "tit"), 20, 62.0, P("regular", "fair"), 5],
        ["A-1046", P("tentilhão", "finch"), 18, 75.5, P("boa", "good"), 2],
        ["A-1047", P("tentilhão", "finch"), None, 77.0, P("regular", "fair"), 3],
        ["A-1048", P("chapim", "tit"), 20, 63.5, P("boa", "good"), 5],
    ],
}
MASSAS = [22, 19, 21, 20, 18, 20]  # as seis massas registradas (duas aves ficaram sem pesar)

CAT_VAR = [
    {"id": "qd", "texto": P("Quantitativa discreta", "Quantitative discrete")},
    {"id": "qc", "texto": P("Quantitativa contínua", "Quantitative continuous")},
    {"id": "qn", "texto": P("Qualitativa nominal", "Qualitative nominal")},
    {"id": "qo", "texto": P("Qualitativa ordinal", "Qualitative ordinal")},
]

fichas = {
    "id": "fichas-da-bruma", "mundo": "01", "quem": "bruma",
    "titulo": P("As fichas da Bruma", "Bruma's field sheets"),
    "seo": {"slug": "tipos-de-variaveis", "titulo": P("Tipos de variáveis em estatística: aula grátis com exercícios", "Types of variables in statistics: free lesson with exercises"),
            "descricao": P("Aprenda a diferença entre variável quantitativa (discreta e contínua) e qualitativa (nominal e ordinal), o que é unidade de observação e por que dado ausente não é zero, praticando com fichas de campo.",
                           "Learn the difference between quantitative (discrete and continuous) and qualitative (nominal and ordinal) variables, what a unit of observation is and why missing data is not zero, practising with field sheets.")},
    "abertura": P("O conselho da Reserva Avelã pediu um resumo das aves do bosque. Bruma, a guardiã dos registros, abre a gaveta: dezenas de fichas, cada uma com um jeito de anotar. Antes de qualquer conta, é preciso entender o que está escrito ali.",
                  "Hazel Reserve's council has asked for a summary of the woodland birds. Bruma, keeper of the records, opens the drawer: dozens of sheets, each noted down a different way. Before any calculation, we need to understand what is written there."),
    "licao": {
        "ideia": [P("Antes de qualquer conta, a estatística pergunta: **de quem** é cada linha e **o que** foi medido em cada coluna?",
                    "Before any calculation, statistics asks: **who** is each row about, and **what** was measured in each column?"),
                  P("Cada linha da ficha é uma **unidade de observação**: aqui, uma ave capturada e solta. Cada coluna é uma **variável**, algo que muda de uma unidade para outra. Algumas variáveis são quantidades, com as quais faz sentido fazer contas (**quantitativas**). Outras são categorias, rótulos (**qualitativas**). E quando uma medida não foi feita, a célula fica vazia: é um **dado ausente**, e ausente não é zero.",
                    "Each row of the sheet is a **unit of observation**: here, one bird caught and released. Each column is a **variable**, something that changes from one unit to another. Some variables are amounts you can sensibly calculate with (**quantitative**). Others are categories, labels (**qualitative**). And when a measurement wasn't taken, the cell is empty: it is **missing data**, and missing is not zero.")],
        "termos": [
            termo("Unidade de observação", "Unit of observation", "Quem ou o que fornece cada linha de dados.", "Who or what each row of data is about.",
                  "Numa lista de chamada, cada aluno.", "In a class register, each student.", "Cada ave anilhada na ficha da Bruma.", "Each ringed bird on Bruma's sheet."),
            termo("Variável", "Variable", "Uma característica que muda de uma unidade para outra.", "A characteristic that changes from one unit to another.",
                  "Altura, cor dos olhos, cidade onde nasceu.", "Height, eye colour, city of birth.", "Massa, espécie, plumagem.", "Mass, species, plumage."),
            termo("Quantitativa", "Quantitative", "Variável que é uma quantidade. **Discreta** quando se conta (0, 1, 2…); **contínua** quando se mede e pode ter casas decimais.",
                  "A variable that is an amount. **Discrete** when you count it (0, 1, 2…); **continuous** when you measure it and it can have decimals.",
                  "Irmãos (discreta), altura em cm (contínua).", "Siblings (discrete), height in cm (continuous).", "Ovos no ninho (discreta), asa em mm (contínua).", "Eggs in nest (discrete), wing in mm (continuous)."),
            termo("Qualitativa", "Qualitative", "Variável que é uma categoria. **Ordinal** quando as categorias têm uma ordem natural; **nominal** quando não têm.",
                  "A variable that is a category. **Ordinal** when the categories have a natural order; **nominal** when they don't.",
                  "Tamanho da camiseta P, M, G (ordinal); time do coração (nominal).", "T-shirt size S, M, L (ordinal); favourite team (nominal).", "Plumagem ruim, regular, boa (ordinal); espécie (nominal).", "Plumage poor, fair, good (ordinal); species (nominal)."),
            termo("Dado ausente", "Missing data", "Uma medida que não foi feita ou se perdeu. Fica vazia e **não vale zero**.", "A measurement that wasn't taken or got lost. It stays empty and **is not zero**.",
                  "Quem pulou uma pergunta da prova não tirou zero naquela pergunta por ter errado: simplesmente não respondeu.", "Someone who skipped a survey question didn't answer zero: they just didn't answer.",
                  "A balança quebrou e duas aves ficaram sem pesar.", "The scale broke and two birds weren't weighed."),
        ],
        "exemplo": {
            "contexto": P("Uma linha da ficha: **A-1041 · tentilhão · 22 g · asa 78,5 mm · plumagem boa · 4 ovos**. Vamos classificar cada coluna.",
                          "One row of the sheet: **A-1041 · finch · 22 g · wing 78.5 mm · good plumage · 4 eggs**. Let's classify each column."),
            "passos": [P("A linha inteira fala de **uma ave**: essa é a unidade de observação.", "The whole row is about **one bird**: that's the unit of observation."),
                       P("**Espécie** é um rótulo sem ordem (tentilhão não é “mais” que chapim): qualitativa nominal.", "**Species** is a label with no order (finch isn't “more” than tit): qualitative nominal."),
                       P("**Plumagem** é categoria, mas tem ordem (ruim < regular < boa): qualitativa ordinal.", "**Plumage** is a category but has an order (poor < fair < good): qualitative ordinal."),
                       P("**Massa** e **asa** são medidas com régua ou balança e podem ter decimais: quantitativas contínuas. **Ovos** se contam: quantitativa discreta.", "**Mass** and **wing** are measured with a ruler or scale and can have decimals: quantitative continuous. **Eggs** are counted: quantitative discrete."),
                       P("A **anilha** A-1041 só identifica a ave. Mesmo que fosse um número, seria um rótulo: qualitativa nominal.", "The **ring** A-1041 only identifies the bird. Even if it were a number, it would be a label: qualitative nominal.")],
            "conclusao": P("Teste rápido para números: faz sentido tirar a média? Média de ovos, sim. Média de número de anilha, não. Então anilha é rótulo.",
                           "Quick test for numbers: does an average make sense? Average eggs, yes. Average ring number, no. So the ring is a label."),
        },
        "confira": {
            "pergunta": P("A ficha de visitantes tem a coluna **CEP**, cheia de números. Ela é quantitativa?", "The visitor sheet has a **postcode** column, full of numbers. Is it quantitative?"),
            "opcoes": [op("Sim, porque tem números", "Yes, because it has numbers", False, "Ter números não basta: a média de dois CEPs não quer dizer nada. O CEP é um rótulo de lugar.", "Having digits isn't enough: the average of two postcodes means nothing. A postcode labels a place."),
                       op("Não: os números são rótulos, então é qualitativa nominal", "No: the digits are labels, so it is qualitative nominal", True, "Isso. Números usados como nome são categorias.", "Right. Numbers used as names are categories."),
                       op("É quantitativa contínua", "It is quantitative continuous", False, "Contínua seria uma medida com decimais, como massa. CEP não mede nada.", "Continuous would be a measurement with decimals, like mass. A postcode measures nothing.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("Esta é a ficha de outubro. Antes de resumir qualquer coisa, me diga: **o que é cada linha** desta tabela?", "This is October's sheet. Before summarising anything, tell me: **what is each row** of this table?")],
            "dados": FICHA,
            "resposta": {"tipo": "escolha", "opcoes": [
                op("Um habitat da reserva", "A habitat in the reserve", False, "Todas as linhas são do bosque. O habitat é o mesmo; o que muda de linha para linha é outra coisa.", "All rows are from the woodland. The habitat is the same; something else changes from row to row."),
                op("Uma ave capturada e solta", "One bird caught and released", True, "Cada linha tem uma anilha diferente: uma ave por linha. Essa é a unidade de observação.", "Each row has a different ring: one bird per row. That's the unit of observation."),
                op("Uma espécie", "A species", False, "Há várias linhas de tentilhão. Se cada linha fosse uma espécie, tentilhão apareceria uma vez só.", "There are several finch rows. If each row were a species, finch would appear only once."),
                op("Um dia de campo", "A day in the field", False, "A ficha não tem coluna de data. Olhe a primeira coluna: o que ela identifica?", "The sheet has no date column. Look at the first column: what does it identify?")]},
            "pistas": [P("Procure a coluna que nunca se repete.", "Look for the column that never repeats."),
                       P("A anilha é um anel com código preso na pata da ave.", "A ring is a coded band fitted to the bird's leg."),
                       P("Exemplo resolvido: a anilha A-1041 aparece uma vez só, com a massa e a asa daquela ave. Então cada linha é **uma ave**.", "Worked example: ring A-1041 appears only once, with that bird's mass and wing. So each row is **one bird**.")],
            "regra": P("Primeira pergunta diante de uma tabela: o que é cada linha? Essa é a unidade de observação.", "First question about any table: what is each row? That's the unit of observation."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("Agora classifique as colunas. Cada tipo de variável pede gráficos e resumos diferentes, então errar aqui estraga tudo depois.", "Now classify the columns. Each type of variable calls for different charts and summaries, so a mistake here spoils everything later.")],
            "dados": FICHA,
            "bancada": {"tipo": "classificar", "titulo": P("Classificar as variáveis", "Classify the variables"), "categorias": CAT_VAR, "itens": [
                {"texto": P("**espécie** (tentilhão, chapim)", "**species** (finch, tit)"), "certa": "qn", "fb": P("Espécie é um nome, sem ordem entre as categorias.", "Species is a name, with no order between categories.")},
                {"texto": P("**massa (g)**", "**mass (g)**"), "certa": "qc", "fb": P("Massa é medida numa balança e pode ter casas decimais.", "Mass is measured on a scale and can have decimals.")},
                {"texto": P("**ovos no ninho**", "**eggs in nest**"), "certa": "qd", "fb": P("Ovos se contam: 2, 3, 4… não existe 3,7 ovos.", "Eggs are counted: 2, 3, 4… there's no such thing as 3.7 eggs.")},
                {"texto": P("**plumagem** (ruim, regular, boa)", "**plumage** (poor, fair, good)"), "certa": "qo", "fb": P("São categorias, mas com ordem natural: ruim < regular < boa.", "They are categories, but with a natural order: poor < fair < good.")},
                {"texto": P("**asa (mm)**", "**wing (mm)**"), "certa": "qc", "fb": P("Comprimento medido com régua, com decimais (78,5 mm).", "A length measured with a ruler, with decimals (78.5 mm).")},
                {"texto": P("**anilha** (A-1041…)", "**ring** (A-1041…)"), "certa": "qn", "fb": P("A anilha só identifica a ave, como um nome.", "The ring only identifies the bird, like a name.")},
            ]},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Para cada coluna, pergunte: isto se conta, se mede ou é um rótulo?", "For each column, ask: is it counted, measured or a label?"),
                       P("Se é rótulo, pergunte se as categorias têm uma ordem natural.", "If it's a label, ask whether the categories have a natural order."),
                       P("Exemplo resolvido: espécie e anilha → nominal; plumagem → ordinal; ovos → discreta; massa e asa → contínua.", "Worked example: species and ring → nominal; plumage → ordinal; eggs → discrete; mass and wing → continuous.")],
            "regra": P("Conta-se → quantitativa discreta. Mede-se → quantitativa contínua. Rótulo com ordem → ordinal; sem ordem → nominal.", "Counted → quantitative discrete. Measured → quantitative continuous. Label with order → ordinal; without → nominal."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("A balança quebrou e duas aves ficaram **sem massa** (as células com —). O estagiário quer preencher com 0 e tirar a média das oito.", "The scale broke and two birds have **no mass** (the cells with —). The intern wants to fill them with 0 and average all eight.")],
            "dados": FICHA,
            "previsao": {"pergunta": P("Se os vazios virarem 0, a média da massa vai ficar…", "If the blanks become 0, the average mass will be…"),
                         "opcoes": [P("maior que a verdadeira", "higher than the real one"), P("menor que a verdadeira", "lower than the real one"), P("igual à verdadeira", "the same as the real one")], "certa": 1,
                         "explica": P("Dois zeros entram na soma sem pesar nada e ainda aumentam a quantidade que divide. A média desaba, como se existissem aves sem massa.", "Two zeros add nothing to the sum but still increase the count you divide by. The average drops, as if there were weightless birds.")},
            "resposta": {"tipo": "numero", "stat": "media", "valores": MASSAS, "tol": 0.05, "unidade": P("g", "g"), "casas": 2,
                         "pergunta": P("Calcule a **média da massa só com as aves que foram pesadas**.", "Work out the **average mass using only the birds that were weighed**."),
                         "erros": [{"valor": 15, "fb": P("15 é a média com os dois vazios contados como zero (120 ÷ 8). Ausente não é zero: divida só pelas aves pesadas.", "15 is the average with the two blanks counted as zero (120 ÷ 8). Missing isn't zero: divide only by the birds weighed.")}]},
            "pistas": [P("Quantas aves têm massa anotada?", "How many birds have a recorded mass?"),
                       P("Some as seis massas e divida por 6, não por 8.", "Add the six masses and divide by 6, not by 8."),
                       P("Exemplo resolvido: 22 + 19 + 21 + 20 + 18 + 20 = 120; 120 ÷ 6 = **20 g**.", "Worked example: 22 + 19 + 21 + 20 + 18 + 20 = 120; 120 ÷ 6 = **20 g**.")],
            "concluir": P("E na hora de relatar: “média de 20 g, com base em 6 das 8 aves; 2 sem medida”. Dizer quantos dados faltam também é informação.", "And when reporting: “average 20 g, based on 6 of the 8 birds; 2 not measured”. Saying how much is missing is information too."),
            "regra": P("Dado ausente não é zero. Calcule com o que foi medido e diga quantos faltaram.", "Missing data is not zero. Calculate with what was measured and say how many were missing."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Na portaria, a equipe aplicou um questionário aos visitantes. Classifique as colunas, com cuidado com os números que parecem quantidades.", "At the gate, the team ran a visitor questionnaire. Classify the columns, watching out for numbers that look like amounts.")],
        "bancada": {"tipo": "classificar", "titulo": P("Questionário da portaria", "Gate questionnaire"), "categorias": CAT_VAR, "itens": [
            {"texto": P("**tempo de visita** (em minutos, medido no relógio da portaria)", "**visit time** (in minutes, timed at the gate)"), "certa": "qc", "fb": P("Tempo é medida contínua: pode ser 47,5 minutos.", "Time is a continuous measurement: it can be 47.5 minutes.")},
            {"texto": P("**pessoas no grupo**", "**people in the group**"), "certa": "qd", "fb": P("Pessoas se contam: 1, 2, 3…", "People are counted: 1, 2, 3…")},
            {"texto": P("**satisfação** (1 a 5 estrelas)", "**satisfaction** (1 to 5 stars)"), "certa": "qo", "fb": P("As estrelas são números, mas funcionam como categorias em ordem: 4 estrelas não é “o dobro” de 2.", "Stars are numbers, but they work as ordered categories: 4 stars isn't “twice” 2.")},
            {"texto": P("**cidade de origem**", "**home city**"), "certa": "qn", "fb": P("Nome de cidade é rótulo sem ordem.", "A city name is a label with no order.")},
            {"texto": P("**CEP**", "**postcode**"), "certa": "qn", "fb": P("CEP é número usado como nome de lugar.", "A postcode is a number used to name a place.")},
        ]},
        "resposta": {"tipo": "meta"},
        "pistas": [P("Desconfie das colunas com números: dá para somar e tirar média com sentido?", "Be suspicious of number columns: can you meaningfully add and average them?"),
                   P("Estrelas têm ordem, mas a distância entre 1 e 2 estrelas não é uma medida.", "Stars have an order, but the gap between 1 and 2 stars isn't a measurement."),
                   P("Exemplo resolvido: tempo → contínua; pessoas → discreta; estrelas → ordinal; cidade e CEP → nominal.", "Worked example: time → continuous; people → discrete; stars → ordinal; city and postcode → nominal.")],
        "regra": P("Número não garante variável quantitativa: estrelas e CEP são categorias.", "Digits don't guarantee a quantitative variable: stars and postcodes are categories."),
    },
    "revisao": [{"quem": "bruma", "pergunta": P("Numa pesquisa, 12 pessoas deixaram a renda em branco. Como calcular a renda média?", "In a survey, 12 people left income blank. How should the average income be worked out?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Pôr 0 nas 12 e dividir por todos", "Put 0 for the 12 and divide by everyone", False, "Assim a média cai como se 12 pessoas não ganhassem nada.", "That drops the average as if 12 people earned nothing."),
                     op("Calcular com quem respondeu e informar que 12 não responderam", "Use those who answered and report that 12 didn't", True, "Isso. E vale pensar se quem não respondeu é diferente de quem respondeu.", "Right. And it's worth asking whether non-responders differ from responders."),
                     op("Inventar um valor médio para as 12", "Make up an average value for the 12", False, "Inventar dados sem dizer distorce o resultado e esconde a falta.", "Making up data without saying so distorts the result and hides the gap.")]}}],
    "diario": P("Antes de calcular: o que é cada linha (unidade) e o que cada coluna mede (variável). Conta-se → discreta; mede-se → contínua; rótulo → nominal ou ordinal. Número usado como rótulo não vira média. Ausente não é zero.",
                "Before calculating: what each row is (unit) and what each column measures (variable). Counted → discrete; measured → continuous; label → nominal or ordinal. A number used as a label doesn't get averaged. Missing is not zero."),
}

# --------------------------------------------------------------------------------------------------
TEMPOS = [  # simulação: minutos de visita de 30 pessoas em três dias diferentes, da mesma população
    [59, 66, 37, 36, 53, 72, 54, 32, 38, 48, 61, 48, 43, 45, 51, 38, 48, 52, 71, 48, 62, 34, 60, 51, 41, 48, 61, 44, 63, 69],
    [71, 71, 31, 53, 39, 61, 49, 52, 55, 40, 50, 39, 77, 42, 49, 24, 28, 37, 59, 59, 52, 40, 74, 34, 37, 55, 35, 52, 62, 48],
    [54, 49, 39, 10, 32, 48, 26, 41, 51, 67, 30, 41, 52, 56, 29, 74, 37, 64, 46, 54, 72, 58, 50, 35, 39, 29, 76, 27, 13, 71],
]

pergunta = {
    "id": "a-pergunta-certa", "mundo": "01", "quem": "atlas",
    "titulo": P("A pergunta certa", "The right question"),
    "seo": {"slug": "populacao-e-amostra", "titulo": P("População e amostra, parâmetro e estatística: aula grátis", "Population and sample, parameter and statistic: free lesson"),
            "descricao": P("Entenda o que é uma pergunta estatística, a diferença entre população e amostra, parâmetro e estatística, e por que cada amostra dá um resultado um pouco diferente.",
                           "Understand what a statistical question is, the difference between population and sample, parameter and statistic, and why each sample gives a slightly different result.")},
    "abertura": P("Atlas, do conselho, chega com uma lista de perguntas para a equipe. Algumas se respondem olhando uma ficha; outras pedem uma investigação inteira. O primeiro trabalho é separar umas das outras e dizer, para cada uma, sobre quem queremos concluir.",
                  "Atlas, from the council, arrives with a list of questions for the team. Some can be answered by looking at one sheet; others need a whole investigation. The first job is to tell them apart and say, for each, who we want to draw conclusions about."),
    "licao": {
        "ideia": [P("Uma **pergunta estatística** espera respostas que **variam** e precisa de dados para ser respondida. “Quanto pesa a ave A-1041?” tem uma resposta só. “Quanto pesam os tentilhões da reserva?” espera variação: uns pesam mais, outros menos.",
                    "A **statistical question** expects answers that **vary** and needs data to be answered. “How much does bird A-1041 weigh?” has a single answer. “How much do the reserve's finches weigh?” expects variation: some weigh more, some less."),
                  P("Antes de coletar, declare a **população**: todos sobre quem você quer concluir. Quase nunca dá para observar todos, então observamos uma **amostra**. O número que descreve a população (desconhecido) é um **parâmetro**; o número calculado na amostra é uma **estatística**, e ele muda de amostra para amostra.",
                    "Before collecting, state the **population**: everyone you want to draw conclusions about. You can almost never observe them all, so you observe a **sample**. The number describing the population (unknown) is a **parameter**; the number calculated from the sample is a **statistic**, and it changes from sample to sample.")],
        "termos": [
            termo("Pergunta estatística", "Statistical question", "Pergunta que espera respostas variadas e só se responde com dados.", "A question that expects varied answers and can only be answered with data.",
                  "“Quanto tempo os alunos dormem?” (varia de aluno para aluno).", "“How long do students sleep?” (varies from student to student).", "“Quantos ovos têm os ninhos do bosque?”", "“How many eggs do woodland nests have?”"),
            termo("População", "Population", "Todo o grupo sobre o qual queremos concluir.", "The whole group we want to draw conclusions about.",
                  "Todos os eleitores do país.", "All the country's voters.", "Todos os tentilhões da reserva neste ano.", "All the reserve's finches this year."),
            termo("Amostra", "Sample", "A parte da população que realmente observamos.", "The part of the population we actually observe.",
                  "As 1.000 pessoas entrevistadas numa pesquisa.", "The 1,000 people interviewed in a poll.", "As 30 aves que caíram na rede.", "The 30 birds caught in the net."),
            termo("Censo", "Census", "Observar a população inteira.", "Observing the whole population.",
                  "O recenseamento que visita todas as casas.", "The national census visiting every home.", "Contar as aves de todas as parcelas.", "Counting the birds in every plot."),
            termo("Parâmetro e estatística", "Parameter and statistic", "**Parâmetro** é um número da população (fixo, quase sempre desconhecido). **Estatística** é o número calculado na amostra (varia de amostra para amostra).",
                  "A **parameter** is a number about the population (fixed, usually unknown). A **statistic** is the number calculated from the sample (varies from sample to sample).",
                  "A altura média de todos os brasileiros (parâmetro) e a de 500 medidos (estatística).", "The average height of everyone in the country (parameter) and of 500 measured (statistic).",
                  "A massa média de todos os tentilhões e a das 30 aves da rede.", "The average mass of all finches and of the 30 netted birds."),
        ],
        "exemplo": {
            "contexto": P("Atlas pergunta: **“As aves do lago estão mais leves este ano?”** Vamos montar a investigação.", "Atlas asks: **“Are the lake birds lighter this year?”** Let's set up the investigation."),
            "passos": [P("É estatística? Sim: as massas variam de ave para ave, e precisamos de dados.", "Is it statistical? Yes: masses vary from bird to bird, and we need data."),
                       P("População: **todas as aves do lago neste ano**. Unidade: uma ave. Variável: massa (g).", "Population: **all lake birds this year**. Unit: one bird. Variable: mass (g)."),
                       P("Amostra: as 30 aves capturadas na rede em uma semana.", "Sample: the 30 birds caught in the net in one week."),
                       P("Parâmetro: a massa média de **todas** as aves do lago (não sabemos). Estatística: a massa média das **30** (calculamos).", "Parameter: the average mass of **all** lake birds (unknown). Statistic: the average mass of the **30** (we calculate it).")],
            "conclusao": P("A estatística é a nossa janela para o parâmetro. Uma janela boa depende de como a amostra foi escolhida (é o assunto do Mundo 02).", "The statistic is our window onto the parameter. A good window depends on how the sample was chosen (that's World 02's topic)."),
        },
        "confira": {
            "pergunta": P("Qual destas é uma pergunta estatística?", "Which of these is a statistical question?"),
            "opcoes": [op("Que altura tem a torre de observação?", "How tall is the observation tower?", False, "A torre tem uma altura só. Não há variação.", "The tower has a single height. No variation."),
                       op("Quantos minutos os visitantes costumam ficar na reserva?", "How many minutes do visitors usually stay at the reserve?", True, "Isso: cada visitante fica um tempo diferente, e a resposta vem de dados.", "Right: each visitor stays a different time, and the answer comes from data."),
                       op("Em que ano a reserva foi criada?", "What year was the reserve created?", False, "É um fato com uma resposta só.", "It's a fact with a single answer.")],
        },
    },
    "etapas": [
        {
            "quem": "atlas",
            "pergunta": [P("Separe a minha lista: quais são **perguntas estatísticas** (esperam variação e pedem dados) e quais se respondem com um único fato?", "Sort my list: which are **statistical questions** (expect variation and need data) and which are answered by a single fact?")],
            "bancada": {"tipo": "classificar", "titulo": P("A lista do Atlas", "Atlas's list"),
                        "categorias": [{"id": "e", "texto": P("Estatística", "Statistical")}, {"id": "n", "texto": P("Não estatística", "Not statistical")}],
                        "itens": [
                            {"texto": P("Qual a massa da ave A-1047 hoje?", "What is bird A-1047's mass today?"), "certa": "n", "fb": P("Uma ave, um dia: é uma medida só.", "One bird, one day: it's a single measurement.")},
                            {"texto": P("Quanto variam as massas dos tentilhões no inverno?", "How much do finch masses vary in winter?"), "certa": "e", "fb": P("A própria pergunta fala de variação entre aves.", "The question itself is about variation between birds.")},
                            {"texto": P("Quantas parcelas tem o mapa da reserva?", "How many plots are on the reserve map?"), "certa": "n", "fb": P("O mapa tem um número fixo de parcelas: basta contar uma vez.", "The map has a fixed number of plots: you just count once.")},
                            {"texto": P("Os ninhos do bosque costumam ter mais ovos que os do campo?", "Do woodland nests usually have more eggs than meadow nests?"), "certa": "e", "fb": P("Cada ninho tem uma quantidade; comparar grupos exige dados de muitos ninhos.", "Each nest has its own number; comparing groups needs data from many nests.")},
                            {"texto": P("Em que horário as aves mais cantam?", "At what time of day do birds sing most?"), "certa": "e", "fb": P("O canto varia entre aves e dias; só dá para responder observando muitas manhãs e tardes.", "Singing varies between birds and days; you can only answer by observing many mornings and afternoons.")},
                            {"texto": P("Que dia a reserva abriu ao público?", "What day did the reserve open to the public?"), "certa": "n", "fb": P("É um fato histórico com uma resposta.", "It's a historical fact with one answer.")},
                        ]},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Pergunte: se eu perguntar para muitas aves (ou muitos dias), as respostas mudam?", "Ask: if I asked many birds (or many days), would the answers differ?"),
                       P("Uma ave em um dia, ou um fato do mapa, não varia.", "One bird on one day, or a fact about the map, doesn't vary."),
                       P("Exemplo resolvido: estatísticas → variação das massas, ovos por ninho, horário do canto. Não estatísticas → massa da A-1047, número de parcelas, dia da abertura.", "Worked example: statistical → variation in masses, eggs per nest, singing time. Not statistical → A-1047's mass, number of plots, opening day.")],
            "regra": P("Pergunta estatística espera variação e se responde com dados de muitas unidades.", "A statistical question expects variation and is answered with data from many units."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("O conselho quer saber **quanto tempo os visitantes passam na reserva em 2026**. Tília entrevistou 30 pessoas na saída, numa terça de março, e a média deu 51 minutos.",
                           "The council wants to know **how long visitors spend at the reserve in 2026**. Tília interviewed 30 people at the exit on a Tuesday in March, and the average was 51 minutes.")],
            "resposta": {"tipo": "escolha", "pergunta": P("Qual é a **população** desta pergunta?", "What is the **population** for this question?"), "opcoes": [
                op("As 30 pessoas entrevistadas", "The 30 people interviewed", False, "Essas são a amostra: quem foi observado. A pergunta é sobre mais gente.", "They're the sample: who was observed. The question is about more people."),
                op("Todos os visitantes da reserva em 2026", "All the reserve's visitors in 2026", True, "Isso. É sobre eles que o conselho quer concluir; as 30 são a amostra.", "Right. That's who the council wants to conclude about; the 30 are the sample."),
                op("Os visitantes de terça-feira", "Tuesday visitors", False, "Tília só foi numa terça, mas a pergunta é sobre o ano todo. (E isso já levanta uma dúvida: terça representa o fim de semana?)", "Tília only went on a Tuesday, but the question is about the whole year. (Which already raises a doubt: does Tuesday represent weekends?)"),
                op("Os moradores da cidade", "The town's residents", False, "Nem todo morador visita a reserva, e há visitantes de fora.", "Not every resident visits, and some visitors come from elsewhere.")]},
            "pistas": [P("Leia de novo a pergunta do conselho: sobre quem ela fala?", "Reread the council's question: who is it about?"),
                       P("A população é o grupo inteiro; a amostra é quem foi observado.", "The population is the whole group; the sample is who was observed."),
                       P("Exemplo resolvido: população = todos os visitantes de 2026; amostra = as 30 pessoas; estatística = 51 minutos.", "Worked example: population = all 2026 visitors; sample = the 30 people; statistic = 51 minutes.")],
            "regra": P("População é sobre quem se quer concluir; amostra é quem foi observado.", "The population is who you want to conclude about; the sample is who was observed."),
        },
        {
            "quem": "tilia",
            "pergunta": [P("Voltei mais dois dias e entrevistei outras 30 pessoas em cada um. Mesma reserva, mesmo questionário.", "I went back on two more days and interviewed another 30 people each time. Same reserve, same questionnaire.")],
            "previsao": {"pergunta": P("A média de minutos nos outros dois dias vai dar 51 de novo?", "Will the average minutes on the other two days be 51 again?"),
                         "opcoes": [P("Sim, exatamente 51", "Yes, exactly 51"), P("Perto de 51, mas provavelmente diferente", "Close to 51, but probably different"), P("Muito longe de 51", "Far from 51")], "certa": 1,
                         "explica": P("Cada dia pega pessoas diferentes. As médias ficam parecidas, mas não iguais: isso é a **variação amostral**.", "Each day picks different people. The averages are similar but not equal: that's **sampling variation**.")},
            "bancada": {"tipo": "comparar", "titulo": P("Três amostras da mesma população", "Three samples from the same population"), "eixo": P("minutos na reserva", "minutes at the reserve"), "min": 0, "max": 80,
                        "campos": ["media", "mediana", "dp"],
                        "grupos": [{"rotulo": P("Dia 1", "Day 1"), "valores": TEMPOS[0]}, {"rotulo": P("Dia 2", "Day 2"), "valores": TEMPOS[1]}, {"rotulo": P("Dia 3", "Day 3"), "valores": TEMPOS[2]}]},
            "resposta": {"tipo": "escolha", "pergunta": P("Por que as três médias diferem, se a população é a mesma?", "Why do the three averages differ if the population is the same?"), "opcoes": [
                op("A Tília errou as contas em algum dia", "Tília made a calculation mistake on one day", False, "As contas estão certas (veja a tabela). A diferença vem de outro lugar.", "The calculations are right (see the table). The difference comes from elsewhere."),
                op("Cada amostra pega pessoas diferentes, então a estatística varia", "Each sample picks different people, so the statistic varies", True, "Exatamente. O parâmetro (média de todos os visitantes) é um só; a estatística muda de amostra para amostra.", "Exactly. The parameter (average of all visitors) is one number; the statistic changes from sample to sample."),
                op("A população mudou de um dia para o outro", "The population changed from one day to the next", False, "A pergunta é sobre os visitantes de 2026; a população não muda entre terça e quinta.", "The question is about 2026 visitors; the population doesn't change between Tuesday and Thursday.")]},
            "pistas": [P("As três listas têm as mesmas pessoas?", "Do the three lists contain the same people?"),
                       P("Pense no que é fixo (o parâmetro) e no que depende de quem caiu na amostra (a estatística).", "Think about what's fixed (the parameter) and what depends on who ended up in the sample (the statistic)."),
                       P("Exemplo resolvido: dia 1 deu 51,1; dia 2, 49,2; dia 3, 45,7. Pessoas diferentes → médias diferentes. É variação amostral, não erro.", "Worked example: day 1 gave 51.1; day 2, 49.2; day 3, 45.7. Different people → different averages. It's sampling variation, not a mistake.")],
            "regra": P("A estatística varia de amostra para amostra; o parâmetro fica parado, mas é desconhecido.", "The statistic varies from sample to sample; the parameter stays put but is unknown."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Num caso fora da reserva: a diretora de uma escola quer saber **quanto os alunos da escola gastam por semana na cantina**. Ela perguntou a 25 alunos do 9º ano.",
                       "A case outside the reserve: a school head wants to know **how much the school's students spend per week at the canteen**. She asked 25 Year 9 students.")],
        "resposta": {"tipo": "escolha", "pergunta": P("Qual frase descreve bem a situação?", "Which sentence describes the situation well?"), "opcoes": [
            op("A população são os 25 alunos, e a média deles responde à pergunta", "The population is the 25 students, and their average answers the question", False, "Os 25 são a amostra. A pergunta é sobre a escola inteira.", "The 25 are the sample. The question is about the whole school."),
            op("A população são todos os alunos da escola; a amostra só do 9º ano pode não representá-los", "The population is all the school's students; a sample from Year 9 only may not represent them", True, "Isso. Alunos mais velhos podem gastar mais (ou menos). Como escolher a amostra é o próximo mundo.", "Right. Older students may spend more (or less). How to choose the sample is the next world."),
            op("Não é uma pergunta estatística", "It isn't a statistical question", False, "É sim: cada aluno gasta um valor diferente, e a resposta vem de dados.", "It is: each student spends a different amount, and the answer comes from data.")]},
        "pistas": [P("Sobre quem a diretora quer concluir?", "Who does the head want to conclude about?"),
                   P("Os alunos do 9º ano são parecidos com os do 6º?", "Are Year 9 students like Year 6 students?"),
                   P("Exemplo resolvido: população = todos os alunos; amostra = 25 do 9º ano; risco = a amostra não representar as outras turmas.", "Worked example: population = all students; sample = 25 from Year 9; risk = the sample not representing other years.")],
        "regra": P("Declare a população antes de coletar, e pergunte se a amostra se parece com ela.", "State the population before collecting, and ask whether the sample resembles it."),
    },
    "revisao": [{"quem": "finch", "pergunta": P("Uma pesquisa com 1.200 eleitores dá 38% para a candidata A. Esse 38% é…", "A poll of 1,200 voters gives candidate A 38%. That 38% is…"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("um parâmetro", "a parameter", False, "Parâmetro seria a porcentagem entre todos os eleitores, que não conhecemos.", "The parameter would be the percentage among all voters, which we don't know."),
                     op("uma estatística", "a statistic", True, "Isso: calculado na amostra de 1.200. Outra amostra daria um número um pouco diferente.", "Right: calculated from the sample of 1,200. Another sample would give a slightly different number.")]}}],
    "diario": P("Pergunta estatística espera variação. Declare a população (sobre quem concluir) e a unidade. A amostra é quem foi observado. Parâmetro é da população e fica parado; estatística é da amostra e varia de uma amostra para outra.",
                "A statistical question expects variation. State the population (who to conclude about) and the unit. The sample is who was observed. A parameter belongs to the population and stays put; a statistic belongs to the sample and varies from one sample to another."),
}

# ===================================================================================================
# MUNDO 02 · SURVEY
# ===================================================================================================
censo = {
    "id": "censo-ou-amostra", "mundo": "02", "quem": "tilia",
    "titulo": P("Pela trilha ou por sorteio?", "By the trail or by lottery?"),
    "seo": {"slug": "amostragem-e-vies", "titulo": P("Amostra aleatória, amostra por conveniência e viés: aula grátis interativa", "Random sample, convenience sample and bias: free interactive lesson"),
            "descricao": P("Colete amostras num mapa simulado e veja por que a amostra por conveniência erra sempre para o mesmo lado (viés de seleção) e a aleatória simples não. Aula de estatística grátis.",
                           "Collect samples on a simulated map and see why a convenience sample always misses in the same direction (selection bias) while a simple random sample doesn't. Free statistics lesson.")},
    "abertura": P("O conselho quer saber **quantas aves vivem, em média, em cada parcela** da reserva. Contar as 100 parcelas leva semanas. Tília propõe contar só algumas, mas como escolher?",
                  "The council wants to know **how many birds live, on average, in each plot** of the reserve. Counting all 100 plots takes weeks. Tília suggests counting just some, but how should they be chosen?"),
    "licao": {
        "ideia": [P("Contar tudo (**censo**) é caro. Uma **amostra** bem planejada responde quase igual, gastando bem menos. Mas o **jeito de escolher** importa mais que a quantidade.",
                    "Counting everything (a **census**) is expensive. A well-planned **sample** answers almost as well for much less. But **how you choose** matters more than how many."),
                  P("Se escolhemos o que é mais fácil de alcançar (**amostra por conveniência**), as escolhas podem puxar o resultado **sempre para o mesmo lado**: isso é **viés de seleção**. Num **sorteio** (**amostra aleatória simples**), cada parcela tem a mesma chance. O resultado erra um pouco, mas para cima ou para baixo, sem preferência.",
                    "If we choose what's easiest to reach (a **convenience sample**), the choices can pull the result **always the same way**: that's **selection bias**. In a **lottery** (a **simple random sample**), every plot has the same chance. The result misses a little, but up or down, with no preference.")],
        "termos": [
            termo("Amostra aleatória simples", "Simple random sample", "Sorteio em que todo membro da população tem a mesma chance de entrar.", "A draw in which every member of the population has the same chance of being picked.",
                  "Sortear nomes de um saco com todos os nomes.", "Drawing names from a bag holding every name.", "Sortear 10 das 100 parcelas.", "Drawing 10 of the 100 plots at random."),
            termo("Amostra por conveniência", "Convenience sample", "Escolher quem está mais fácil de alcançar.", "Choosing whoever is easiest to reach.",
                  "Entrevistar só quem passa na porta da sua casa.", "Interviewing only people passing your front door.", "Contar só as parcelas na beira da trilha.", "Counting only the plots by the trail."),
            termo("Viés de seleção", "Selection bias", "Erro que puxa sempre para o mesmo lado porque o jeito de escolher favorece um tipo de unidade.", "An error that always pulls the same way because the selection method favours one kind of unit.",
                  "Pesquisa de academia feita só com quem treina todo dia.", "A gym survey done only with people who train daily.", "A trilha espanta as aves, então as parcelas da beira têm menos aves.", "The trail scares birds away, so plots beside it have fewer birds."),
            termo("Estimativa", "Estimate", "O valor calculado na amostra para tentar acertar o parâmetro.", "The value calculated from the sample to try to hit the parameter.",
                  "Provar uma colherada para estimar o sal da panela inteira.", "Tasting one spoonful to estimate the salt in the whole pot.", "A média de aves nas parcelas contadas.", "The average number of birds in the plots counted."),
        ],
        "exemplo": {
            "contexto": P("Num prédio de 200 apartamentos, queremos a média de livros por casa. Duas ideias: perguntar a quem está na biblioteca do prédio, ou sortear 20 apartamentos pela lista do porteiro.",
                          "In a building with 200 flats, we want the average number of books per home. Two ideas: ask whoever is in the building's library, or draw 20 flats from the porter's list."),
            "passos": [P("Quem está na biblioteca provavelmente gosta de ler: a média vai sair **alta demais**. Isso não melhora com mais gente da biblioteca.", "People in the library probably like reading: the average will come out **too high**. More library people won't fix that."),
                       P("O sorteio dá a mesma chance a quem lê muito e a quem não lê. Às vezes sai um pouco acima, às vezes um pouco abaixo.", "The draw gives the same chance to heavy readers and non-readers. Sometimes it comes out a bit high, sometimes a bit low.")],
            "conclusao": P("Sorteio não garante a amostra perfeita. Garante que os erros não têm lado preferido.", "A draw doesn't guarantee a perfect sample. It guarantees the errors have no favourite side."),
        },
        "confira": {
            "pergunta": P("Por que a amostra por conveniência é perigosa?", "Why is a convenience sample risky?"),
            "opcoes": [op("Porque é sempre pequena", "Because it's always small", False, "Ela pode ser enorme e continuar torta. O problema é o jeito de escolher.", "It can be huge and still be skewed. The problem is how it's chosen."),
                       op("Porque o jeito de escolher pode puxar o resultado sempre para o mesmo lado", "Because the way of choosing can pull the result the same way every time", True, "Isso: viés de seleção.", "Right: selection bias."),
                       op("Porque dá muito trabalho", "Because it's a lot of work", False, "Pelo contrário: ela é escolhida justamente por ser fácil.", "On the contrary: it's chosen precisely because it's easy.")],
        },
    },
    "etapas": [
        {
            "quem": "tilia",
            "pergunta": [P("Estou com pressa. Vou contar as aves das **10 parcelas mais perto da trilha**: é onde chego andando. No mapa, a trilha corre pela linha de baixo e sobe pela coluna da esquerda.",
                           "I'm in a hurry. I'll count the birds in the **10 plots closest to the trail**: that's where I can walk to. On the map, the trail runs along the bottom row and up the left column.")],
            "previsao": {"pergunta": P("A média de aves nessas 10 parcelas vai ficar…", "The average number of birds in those 10 plots will be…"),
                         "opcoes": [P("bem abaixo da média real da reserva", "well below the reserve's true average"), P("perto da média real", "close to the true average"), P("bem acima da média real", "well above the true average")], "certa": 0,
                         "explica": P("Perto da trilha as pessoas espantam as aves, e a trilha passa pelo lago, o habitat com menos aves. As parcelas fáceis são justamente as mais vazias.", "Near the trail people scare the birds away, and the trail runs past the lake, the habitat with the fewest birds. The easy plots are precisely the emptiest.")},
            "bancada": {"tipo": "amostragem", "titulo": P("Mapa da Reserva Avelã", "Hazel Reserve map"), "semente": 7, "n": 10, "metodos": ["conveniencia"],
                        "instrucao": P("Use o plano “As 10 mais perto da trilha”, conte as aves e depois faça o censo para comparar com a média real.", "Use the plan “The 10 closest to the trail”, count the birds, then run the census to compare with the true average."),
                        "meta": {"tipo": "revelar", "metodos": ["conveniencia"]}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Clique no botão do plano da trilha e depois em “Contar as aves”.", "Click the trail plan button and then “Count the birds”."),
                       P("Por fim, “Fazer o censo” mostra todas as contagens e a média real.", "Finally, “Run the census” shows every count and the true average."),
                       P("Exemplo resolvido: a amostra da trilha dá 2,5 aves por parcela; o censo mostra 9. A estimativa ficou muito abaixo.", "Worked example: the trail sample gives 2.5 birds per plot; the census shows 9. The estimate came out far too low.")],
            "concluir": P("A amostra da trilha errou feio, e para baixo. Não foi azar: as parcelas fáceis têm menos aves por causa da trilha.", "The trail sample missed badly, and low. It wasn't bad luck: the easy plots have fewer birds because of the trail."),
            "regra": P("O que é fácil de alcançar raramente representa o todo.", "What's easy to reach rarely represents the whole."),
        },
        {
            "quem": "tilia",
            "pergunta": [P("Agora vamos **sortear** 10 parcelas. Dá mais trabalho para andar, mas cada parcela tem a mesma chance.", "Now let's **draw** 10 plots at random. It's more walking, but every plot has the same chance.")],
            "bancada": {"tipo": "amostragem", "titulo": P("Mapa da Reserva Avelã", "Hazel Reserve map"), "semente": 7, "n": 10, "metodos": ["aleatoria", "conveniencia"],
                        "instrucao": P("Sorteie 10 parcelas e conte as aves. Se quiser, sorteie de novo e veja a estimativa mudar. Use o censo para comparar.", "Draw 10 plots and count the birds. If you like, draw again and watch the estimate change. Use the census to compare."),
                        "meta": {"tipo": "revelar", "metodos": ["aleatoria"]}},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que aconteceu com a amostra sorteada?", "What happened with the drawn sample?"), "opcoes": [
                op("Acertou a média real exatamente, como todo sorteio", "It hit the true average exactly, like every draw", False, "Quase nunca acerta em cheio. Sorteie de novo e veja: cada amostra dá um valor.", "It almost never hits exactly. Draw again and see: each sample gives a value."),
                op("Ficou perto da média real, errando um pouco para um lado ou para o outro", "It landed near the true average, missing a little one way or the other", True, "Isso. O sorteio também erra, mas sem lado preferido, e bem menos que a trilha.", "Right. The draw misses too, but with no favourite side, and much less than the trail."),
                op("Errou tanto quanto a da trilha", "It missed as much as the trail one", False, "Compare os dois erros no painel: o da trilha foi bem maior.", "Compare the two errors in the panel: the trail one was much larger.")]},
            "pistas": [P("Depois de contar e fazer o censo, olhe a linha “Erro da última amostra”.", "After counting and running the census, look at the “Error of last sample” line."),
                       P("Sorteie mais vezes: o erro muda de tamanho e de sinal?", "Draw a few more times: does the error change size and sign?"),
                       P("Exemplo resolvido: três sorteios podem dar, por exemplo, 8,1, 10,2 e 8,8, contra a média real de 9. Erram um pouco, para os dois lados.", "Worked example: three draws might give, say, 8.1, 10.2 and 8.8, against a true average of 9. They miss a little, both ways.")],
            "regra": P("O sorteio erra um pouco, mas sem lado preferido.", "A random draw misses a little, but with no favourite side."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Uma amostra só pode ter sorte ou azar. O jeito honesto de comparar planos é **repetir cada plano muitas vezes** e olhar todas as estimativas juntas. A simulação faz isso por nós.",
                           "A single sample can be lucky or unlucky. The honest way to compare plans is to **repeat each plan many times** and look at all the estimates together. The simulation does that for us.")],
            "previsao": {"pergunta": P("Se repetirmos o plano da trilha 200 vezes, como ficam as 200 médias?", "If we repeat the trail plan 200 times, what will the 200 averages look like?"),
                         "opcoes": [P("Espalhadas em volta da média real", "Spread around the true average"), P("Todas iguais, e longe da média real", "All the same, and far from the true average"), P("Todas iguais à média real", "All equal to the true average")], "certa": 1,
                         "explica": P("O plano da trilha escolhe sempre as mesmas 10 parcelas, então dá sempre o mesmo número, e errado. Bem “preciso”, nada exato.", "The trail plan always picks the same 10 plots, so it always gives the same number, and a wrong one. Very “precise”, not at all accurate.")},
            "bancada": {"tipo": "amostragem", "titulo": P("Repetir cada plano 200 vezes", "Repeat each plan 200 times"), "semente": 7, "n": 10, "metodos": ["aleatoria", "conveniencia"], "manual": False, "censo": False,
                        "repetir": ["conveniencia", "aleatoria"], "vezes": 200,
                        "instrucao": P("Repita os dois planos e compare onde cai cada nuvem de estimativas em relação à linha tracejada (a média real, que só a simulação sabe).", "Repeat both plans and compare where each cloud of estimates lands relative to the dashed line (the true average, which only the simulation knows)."),
                        "meta": {"tipo": "repetir", "planos": ["conveniencia:10", "aleatoria:10"]}},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que a repetição mostra?", "What does the repetition show?"), "opcoes": [
                op("O sorteio fica centrado na média real, com variação; a trilha dá sempre o mesmo valor, errado", "The draw is centred on the true average, with spread; the trail always gives the same wrong value", True, "Exatamente: o sorteio tem variação mas não tem viés; a trilha não tem variação mas tem muito viés.", "Exactly: the draw has spread but no bias; the trail has no spread but lots of bias."),
                op("Os dois planos acertam em média", "Both plans are right on average", False, "Olhe a coluna “Erro médio”: o da trilha fica muito negativo.", "Look at the “Average error” column: the trail's is strongly negative."),
                op("A trilha é melhor porque não varia", "The trail is better because it doesn't vary", False, "Não variar não adianta se o valor está errado. É como um relógio parado: sempre igual, quase sempre errado.", "Not varying doesn't help if the value is wrong. It's like a stopped clock: always the same, almost always wrong.")]},
            "pistas": [P("Clique nos dois botões de repetir e olhe a tabela embaixo do gráfico.", "Click both repeat buttons and look at the table below the chart."),
                       P("“Erro médio” mostra o viés; “desvio padrão” mostra o quanto espalha.", "“Average error” shows the bias; “standard deviation” shows how much it spreads."),
                       P("Exemplo resolvido: aleatória → média das estimativas ≈ 9, desvio ≈ 1,6; trilha → sempre 2,5, desvio 0. Viés de −6,5.", "Worked example: random → mean of estimates ≈ 9, deviation ≈ 1.6; trail → always 2.5, deviation 0. Bias of −6.5.")],
            "regra": P("Viés é errar sempre para o mesmo lado; variação é espalhar. Um plano pode ter pouca variação e muito viés.", "Bias is always missing the same way; variation is spreading out. A plan can have little variation and lots of bias."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Uma rádio da cidade perguntou: “A cidade precisa de mais ciclovias?”. **2.000 ouvintes ligaram** e 85% disseram que não. O locutor anunciou: “a cidade não quer ciclovias”.",
                       "A town radio station asked: “Does the town need more cycle lanes?”. **2,000 listeners phoned in** and 85% said no. The presenter announced: “the town doesn't want cycle lanes”.")],
        "resposta": {"tipo": "escolha", "pergunta": P("Qual a melhor crítica?", "What's the best criticism?"), "opcoes": [
            op("2.000 é pouca gente para uma cidade", "2,000 is too few people for a town", False, "2.000 sorteados seria bastante. O problema é quem escolheu participar.", "2,000 drawn at random would be plenty. The problem is who chose to take part."),
            op("Quem liga para a rádio escolheu participar e pode não representar a cidade", "People who phone the radio chose to take part and may not represent the town", True, "Isso: é uma amostra por conveniência (autosselecionada). Ouvintes daquela rádio, com tempo e vontade de ligar, podem pensar diferente do resto.", "Right: it's a convenience (self-selected) sample. Listeners of that station, with time and the urge to phone, may think differently from everyone else."),
            op("85% é tanta gente que o resultado só pode estar certo", "85% is so many people the result must be right", False, "Uma porcentagem grande numa amostra torta continua torta.", "A large percentage in a skewed sample is still skewed.")]},
        "pistas": [P("Quem decidiu quem entrava na amostra?", "Who decided who got into the sample?"),
                   P("Compare com a Tília escolhendo as parcelas da trilha.", "Compare with Tília choosing the trail plots."),
                   P("Exemplo resolvido: as pessoas se escolheram (só ouvintes da rádio, com tempo para ligar). É conveniência; o resultado pode ter viés para qualquer lado.", "Worked example: people selected themselves (only that station's listeners, with time to phone). It's convenience; the result can be biased either way.")],
        "regra": P("Amostra que se escolhe sozinha é conveniência: o tamanho não corrige.", "A self-selected sample is a convenience sample: size doesn't fix it."),
    },
    "revisao": [{"quem": "tilia", "pergunta": P("Para estimar a altura média dos alunos da escola, qual plano evita viés de seleção?", "To estimate the school's average student height, which plan avoids selection bias?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Medir o time de basquete, que está sempre no ginásio", "Measure the basketball team, who are always in the gym", False, "Jogadores de basquete tendem a ser mais altos: viés para cima.", "Basketball players tend to be taller: upward bias."),
                     op("Sortear 40 alunos da lista de matrícula", "Draw 40 students from the enrolment list", True, "Isso: todo aluno tem a mesma chance.", "Right: every student has the same chance."),
                     op("Medir os primeiros 40 que chegarem", "Measure the first 40 to arrive", False, "Quem chega cedo pode ter algo em comum (mora perto, vem de carro…). É conveniência.", "Early arrivers may share something (live nearby, come by car…). It's convenience.")]}}],
    "diario": P("O jeito de escolher importa mais que a quantidade. Conveniência tende a ter viés (erra sempre para o mesmo lado). Sorteio erra um pouco, para os dois lados. Para comparar planos, repita cada um muitas vezes: viés é para onde a nuvem puxa; variação é o quanto ela espalha.",
                "How you choose matters more than how many. Convenience tends to be biased (always misses the same way). A random draw misses a little, both ways. To compare plans, repeat each many times: bias is where the cloud pulls; variation is how much it spreads."),
}

mil = {
    "id": "mil-respostas", "mundo": "02", "quem": "atlas",
    "titulo": P("Mil respostas tortas", "A thousand skewed answers"),
    "seo": {"slug": "tamanho-da-amostra-e-amostra-estratificada", "titulo": P("Tamanho da amostra, amostra estratificada e viés de não resposta: aula grátis", "Sample size, stratified sampling and non-response bias: free lesson"),
            "descricao": P("Veja numa simulação por que amostra maior reduz a variação mas não corrige o viés, como a amostra estratificada deixa a estimativa mais estável e o que é viés de não resposta.",
                           "See in a simulation why a bigger sample reduces variation but doesn't fix bias, how stratified sampling makes the estimate more stable, and what non-response bias is.")},
    "abertura": P("Atlas tem uma ideia: “Se a amostra da trilha errou, é só contar **mais** parcelas da trilha!”. Tília não tem tanta certeza. Vamos testar com a simulação antes de gastar semanas em campo.",
                  "Atlas has an idea: “If the trail sample was wrong, just count **more** trail plots!”. Tília isn't so sure. Let's test it in the simulation before spending weeks in the field."),
    "licao": {
        "ideia": [P("Amostra maior diminui a **variação** das estimativas, mas **não corrige o viés**. Mil respostas tortas continuam tortas.",
                    "A bigger sample reduces the **variation** of the estimates, but **doesn't fix bias**. A thousand skewed answers are still skewed."),
                  P("Quando a população tem grupos bem diferentes (bosque, campo, lago), sortear **dentro de cada grupo**, na proporção certa, garante que nenhum fique de fora: é a **amostra estratificada**, e a estimativa fica mais estável. E cuidado com quem não responde: se quem não responde é diferente de quem responde, aparece o **viés de não resposta**.",
                    "When the population has very different groups (woodland, meadow, lake), drawing **within each group**, in the right proportion, makes sure none is left out: that's a **stratified sample**, and the estimate becomes more stable. And watch out for people who don't respond: if non-responders differ from responders, you get **non-response bias**.")],
        "termos": [
            termo("Tamanho da amostra (n)", "Sample size (n)", "Quantas unidades a amostra tem.", "How many units the sample has.",
                  "Uma pesquisa com 1.000 entrevistados tem n = 1.000.", "A poll of 1,000 people has n = 1,000.", "Contar 25 parcelas: n = 25.", "Counting 25 plots: n = 25."),
            termo("Variação amostral", "Sampling variation", "O quanto as estimativas mudam de uma amostra para outra do mesmo plano.", "How much estimates change from one sample to another of the same plan.",
                  "Provar a sopa em colheradas diferentes dá impressões um pouco diferentes.", "Tasting soup from different spoonfuls gives slightly different impressions.", "Cada sorteio de 10 parcelas dá uma média.", "Each draw of 10 plots gives an average."),
            termo("Amostra estratificada", "Stratified sample", "Dividir a população em grupos parecidos por dentro (**estratos**) e sortear em cada um, na proporção do tamanho.", "Splitting the population into internally similar groups (**strata**) and drawing from each, in proportion to size.",
                  "Pesquisa escolar que sorteia alunos de cada série.", "A school survey drawing students from every year group.", "Sortear 4 parcelas do bosque, 3 do campo e 3 do lago.", "Drawing 4 woodland, 3 meadow and 3 lake plots."),
            termo("Viés de não resposta", "Non-response bias", "Quando quem não responde é diferente de quem responde, e a amostra que sobra fica torta.", "When non-responders differ from responders and the sample that's left is skewed.",
                  "Pesquisa sobre excesso de trabalho: quem está sobrecarregado não tem tempo de responder.", "A survey on overwork: overworked people have no time to answer.", "Parcelas alagadas que a equipe não consegue visitar.", "Flooded plots the team can't reach."),
        ],
        "exemplo": {
            "contexto": P("Um restaurante quer saber a nota média dos clientes. Deixa um QR code na mesa: 900 respostas, média 4,8 de 5.", "A restaurant wants its customers' average rating. It leaves a QR code on the table: 900 responses, average 4.8 out of 5."),
            "passos": [P("900 é bastante, então a variação é pequena: outra semana daria perto de 4,8.", "900 is a lot, so variation is small: another week would give about 4.8."),
                       P("Mas quem responde? Quem gostou muito tende a responder mais. Quem saiu irritado foi embora sem escanear.", "But who responds? Delighted customers tend to answer more. Annoyed ones left without scanning."),
                       P("Então o 4,8 é estável **e** viesado para cima. Mais respostas do mesmo jeito só deixam o erro mais “firme”.", "So 4.8 is stable **and** biased upward. More responses the same way just make the error more “solid”.")],
            "conclusao": P("Tamanho cuida da variação. Quem cuida do viés é o jeito de escolher (e de conseguir respostas).", "Size takes care of variation. What takes care of bias is how you choose (and how you get responses)."),
        },
        "confira": {
            "pergunta": P("Uma pesquisa online teve 50 mil respostas. Isso garante que ela representa o país?", "An online survey got 50,000 responses. Does that guarantee it represents the country?"),
            "opcoes": [op("Sim, 50 mil é muita gente", "Yes, 50,000 is a lot of people", False, "Muitas respostas reduzem a variação, mas quem respondeu se escolheu sozinho.", "Many responses reduce variation, but the respondents selected themselves."),
                       op("Não: depende de como as pessoas chegaram à amostra", "No: it depends on how people got into the sample", True, "Isso. Tamanho não corrige viés.", "Right. Size doesn't fix bias.")],
        },
    },
    "etapas": [
        {
            "quem": "tilia",
            "pergunta": [P("Primeiro, só sorteios. Vamos comparar amostras de **5 parcelas** com amostras de **25 parcelas**, 200 vezes cada.", "First, random draws only. Let's compare samples of **5 plots** with samples of **25 plots**, 200 times each.")],
            "previsao": {"pergunta": P("Ao passar de n = 5 para n = 25, o que acontece com as 200 médias?", "Going from n = 5 to n = 25, what happens to the 200 averages?"),
                         "opcoes": [P("Ficam mais espalhadas", "They spread out more"), P("Ficam menos espalhadas, em volta do mesmo centro", "They spread out less, around the same centre"), P("O centro muda de lugar", "The centre moves")], "certa": 1,
                         "explica": P("Com mais parcelas, sorte e azar se compensam mais dentro de cada amostra. O centro continua na média real (o sorteio não tem viés); o que encolhe é a variação.", "With more plots, luck and bad luck cancel out more within each sample. The centre stays on the true average (the draw has no bias); what shrinks is the variation.")},
            "bancada": {"tipo": "amostragem", "titulo": P("Tamanho da amostra", "Sample size"), "semente": 7, "ns": [5, 25], "metodos": ["aleatoria"], "manual": False, "censo": False, "repetir": ["aleatoria"], "vezes": 200,
                        "instrucao": P("Com n = 5, repita o sorteio 200 vezes. Depois troque para n = 25 e repita de novo.", "With n = 5, repeat the draw 200 times. Then switch to n = 25 and repeat again."),
                        "meta": {"tipo": "repetir", "planos": ["aleatoria:5", "aleatoria:25"]}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Use os botões “n = 5” e “n = 25” acima dos planos.", "Use the “n = 5” and “n = 25” buttons above the plans."),
                       P("Compare a coluna “desvio padrão” das duas linhas.", "Compare the “standard deviation” column of the two rows."),
                       P("Exemplo resolvido: n = 5 → desvio ≈ 2,4; n = 25 → desvio ≈ 1. Mesmo centro (≈ 9), muito menos espalhamento.", "Worked example: n = 5 → deviation ≈ 2.4; n = 25 → deviation ≈ 1. Same centre (≈ 9), much less spread.")],
            "concluir": P("A variação encolheu, mas não na mesma proporção: cinco vezes mais parcelas deixaram o espalhamento com menos da metade. Para cortar pela metade, é preciso mais ou menos o quádruplo de dados.", "The variation shrank, but not in the same proportion: five times more plots cut the spread to less than half. To halve it, you need roughly four times the data."),
            "regra": P("Amostra maior → estimativas menos espalhadas. Para cortar o espalhamento pela metade, cerca de 4 vezes mais dados.", "Bigger sample → less spread-out estimates. To halve the spread, about 4 times the data."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Então está resolvido! Em vez de 10 parcelas da trilha, contamos **40 parcelas da trilha**.", "Then it's settled! Instead of 10 trail plots, we count **40 trail plots**.")],
            "previsao": {"pergunta": P("Com 40 parcelas da trilha, a estimativa chega na média real?", "With 40 trail plots, does the estimate reach the true average?"),
                         "opcoes": [P("Sim, com 40 o viés some", "Yes, with 40 the bias disappears"), P("Melhora um pouco, mas continua bem abaixo", "It improves a bit but stays well below"), P("Piora", "It gets worse")], "certa": 1,
                         "explica": P("As 40 parcelas mais perto da trilha ainda são as mais espantadas e ainda pegam muito lago. O plano continua torto; só fica um pouco menos torto porque entram parcelas um pouco mais longe.", "The 40 plots closest to the trail are still the most disturbed and still include lots of lake. The plan is still skewed; just a bit less so because some slightly farther plots get in.")},
            "bancada": {"tipo": "amostragem", "titulo": P("Mais do mesmo plano", "More of the same plan"), "semente": 7, "ns": [10, 40], "metodos": ["conveniencia"], "manual": False, "censo": False, "repetir": ["conveniencia", "aleatoria"], "vezes": 200,
                        "instrucao": P("Repita o plano da trilha com n = 10 e com n = 40. Se quiser, compare com o sorteio de 10.", "Repeat the trail plan with n = 10 and with n = 40. If you like, compare with a random draw of 10."),
                        "meta": {"tipo": "repetir", "planos": ["conveniencia:10", "conveniencia:40"]}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Troque o tamanho com os botões “n = 10” e “n = 40” e repita o plano da trilha nos dois.", "Switch the size with the “n = 10” and “n = 40” buttons and repeat the trail plan for both."),
                       P("Olhe a coluna “Erro médio (viés)”.", "Look at the “Average error (bias)” column."),
                       P("Exemplo resolvido: trilha n = 10 → 2,5; n = 40 → cerca de 4,6. Média real 9. Ainda muito abaixo, mesmo quadruplicando o esforço.", "Worked example: trail n = 10 → 2.5; n = 40 → about 4.6. True average 9. Still well below, even after quadrupling the effort.")],
            "regra": P("Mais do mesmo plano torto não conserta o viés. Só um jeito melhor de escolher conserta.", "More of the same skewed plan doesn't fix bias. Only a better way of choosing does."),
        },
        {
            "quem": "tilia",
            "pergunta": [P("Os três habitats são muito diferentes: o bosque tem bem mais aves que o lago. E se, em vez de sortear 10 parcelas quaisquer, sortearmos **dentro de cada habitat, na proporção do tamanho** (4 do bosque, 3 do campo, 3 do lago)?",
                           "The three habitats are very different: the woodland has many more birds than the lake. What if, instead of drawing any 10 plots, we draw **within each habitat, in proportion to its size** (4 woodland, 3 meadow, 3 lake)?")],
            "bancada": {"tipo": "amostragem", "titulo": P("Sorteio simples × estratificado", "Simple × stratified draw"), "semente": 7, "n": 10, "metodos": ["aleatoria", "estratificada"], "manual": False, "censo": False, "repetir": ["aleatoria", "estratificada"], "vezes": 200,
                        "instrucao": P("Repita os dois planos 200 vezes, com o mesmo n = 10, e compare as duas nuvens.", "Repeat both plans 200 times, with the same n = 10, and compare the two clouds."),
                        "meta": {"tipo": "repetir", "planos": ["aleatoria:10", "estratificada:10"]}},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("O que a estratificação mudou?", "What did stratification change?"), "opcoes": [
                op("Continuou centrada na média real e passou a espalhar menos", "It stayed centred on the true average and spread out less", True, "Isso. Nenhuma amostra fica sem bosque ou só com lago por azar; a estimativa fica mais estável com o mesmo esforço.", "Right. No sample ends up with no woodland, or only lake, by bad luck; the estimate is more stable for the same effort."),
                op("Criou um viés, porque não é um sorteio de verdade", "It created bias because it isn't a real draw", False, "Ela é sorteio, só que dentro de cada habitat, na proporção certa. Veja o erro médio: perto de zero.", "It is a draw, just within each habitat, in the right proportion. Look at the average error: close to zero."),
                op("Não mudou nada", "It changed nothing", False, "Compare os desvios padrão das duas linhas.", "Compare the standard deviations of the two rows.")]},
            "pistas": [P("Repita os dois planos e compare as colunas da tabela.", "Repeat both plans and compare the table columns."),
                       P("Erro médio: os dois perto de zero? Desvio padrão: qual é menor?", "Average error: are both near zero? Standard deviation: which is smaller?"),
                       P("Exemplo resolvido: simples → desvio ≈ 1,6; estratificada → desvio ≈ 1. As duas sem viés; a estratificada espalha menos.", "Worked example: simple → deviation ≈ 1.6; stratified → deviation ≈ 1. Both unbiased; the stratified one spreads less.")],
            "regra": P("Se a população tem grupos bem diferentes, sortear dentro de cada grupo, na proporção, dá estimativas mais estáveis.", "If the population has very different groups, drawing within each group, in proportion, gives more stable estimates."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Uma escola manda por e-mail um questionário sobre bullying a todas as famílias. **30% respondem**, e quase todas as respostas vêm de famílias de alunos que nunca tiveram problema. O relatório diz: “bullying é raro na escola”.",
                       "A school emails a bullying questionnaire to every family. **30% respond**, and almost all responses come from families of students who never had a problem. The report says: “bullying is rare at the school”.")],
        "resposta": {"tipo": "escolha", "pergunta": P("Qual o principal risco desse relatório?", "What's the main risk in this report?"), "opcoes": [
            op("Viés de não resposta: quem viveu o problema pode ser justamente quem não respondeu", "Non-response bias: those who experienced the problem may be exactly who didn't answer", True, "Isso. A amostra foi para todos, mas quem respondeu é diferente de quem não respondeu.", "Right. The survey went to everyone, but responders differ from non-responders."),
            op("Amostra pequena demais", "Sample too small", False, "Uma escola inteira com 30% de resposta não é pouco. O problema é quem ficou de fora.", "A whole school at 30% response isn't small. The problem is who was left out."),
            op("Não há problema: foi enviado para todos", "No problem: it was sent to everyone", False, "Enviar para todos não basta se só um tipo de família responde.", "Sending it to everyone isn't enough if only one kind of family responds.")]},
        "pistas": [P("A amostra foi escolhida por sorteio, conveniência… ou por quem quis responder?", "Was the sample chosen by lottery, convenience… or by who wanted to respond?"),
                   P("Quem está passando por um problema tem vontade de responder um e-mail sobre ele?", "Does someone going through a problem feel like answering an email about it?"),
                   P("Exemplo resolvido: 70% não responderam, e não sabemos como eles são. Se forem justamente as famílias afetadas, o “raro” é viés de não resposta.", "Worked example: 70% didn't respond, and we don't know what they're like. If they're precisely the affected families, “rare” is non-response bias.")],
        "regra": P("Se quem não responde é diferente de quem responde, o resultado fica torto, mesmo enviando para todos.", "If non-responders differ from responders, the result is skewed, even if you sent it to everyone."),
    },
    "revisao": [{"quem": "tilia", "pergunta": P("Para estimar o tempo de tela dos alunos de uma escola com turmas da manhã e da noite (bem diferentes entre si), qual plano dá estimativas mais estáveis com o mesmo número de alunos?", "To estimate screen time at a school with morning and evening classes (very different from each other), which plan gives more stable estimates for the same number of students?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("Sortear alunos da escola toda", "Draw students from the whole school", False, "Funciona sem viés, mas por azar pode vir quase só um turno. A estratificação evita isso.", "It's unbiased, but by bad luck it could pick almost only one shift. Stratifying prevents that."),
                     op("Sortear dentro de cada turno, na proporção do tamanho", "Draw within each shift, in proportion to its size", True, "Isso: amostra estratificada.", "Right: a stratified sample."),
                     op("Entrevistar o turno da manhã inteiro", "Interview the whole morning shift", False, "Deixa o turno da noite de fora: viés.", "Leaves the evening shift out: bias.")]}}],
    "diario": P("Tamanho reduz a variação (para cortar pela metade, cerca de 4 vezes mais dados), mas não corrige viés: mais do mesmo plano torto continua torto. Grupos bem diferentes? Estratifique. E pergunte sempre quem ficou sem responder.",
                "Size reduces variation (to halve it, about 4 times the data) but doesn't fix bias: more of the same skewed plan is still skewed. Very different groups? Stratify. And always ask who didn't respond."),
}

# ===================================================================================================
# MUNDO 03 · SHAPE
# ===================================================================================================
centro = {
    "id": "o-centro-que-engana", "mundo": "03", "quem": "finch",
    "titulo": P("O centro que engana", "The misleading centre"),
    "seo": {"slug": "media-mediana-e-moda", "titulo": P("Média, mediana e moda: diferença e quando usar cada uma (aula grátis)", "Mean, median and mode: the difference and when to use each (free lesson)"),
            "descricao": P("Arraste pontos e veja ao vivo como um valor atípico puxa a média e quase não mexe na mediana. Aprenda a calcular média, mediana e moda e quando usar cada medida de centro.",
                           "Drag points and watch live how an outlier pulls the mean and barely moves the median. Learn to calculate mean, median and mode and when to use each measure of centre.")},
    "abertura": P("Um relatório antigo diz que os ninhos do campo têm “em média 5 ovos”. Bruma desconfia: ela lembra de quase todos os ninhos com 3 ou 4. Finch sugere olhar não só para um número, mas para a **forma** dos dados.",
                  "An old report says meadow nests have “on average 5 eggs”. Bruma is suspicious: she remembers almost every nest having 3 or 4. Finch suggests looking not just at one number but at the **shape** of the data."),
    "licao": {
        "ideia": [P("A **média** é o ponto de equilíbrio: some tudo e divida pela quantidade. A **mediana** é o valor do meio da lista **ordenada**: metade fica abaixo, metade acima. A **moda** é o valor mais frequente.",
                    "The **mean** is the balance point: add everything and divide by how many. The **median** is the middle value of the **sorted** list: half below, half above. The **mode** is the most frequent value."),
                  P("Com dados simétricos, média e mediana ficam juntas. Quando há valores muito grandes de um lado (**assimetria**, ou um **valor atípico**), a média é puxada para lá e a mediana quase não se mexe.",
                    "With symmetric data, mean and median sit together. When there are very large values on one side (**skew**, or an **outlier**), the mean gets pulled that way and the median barely moves.")],
        "termos": [
            termo("Média", "Mean", "Soma de todos os valores dividida pela quantidade. É o ponto de equilíbrio do gráfico.", "The sum of all values divided by how many. It's the balance point of the chart.",
                  "Nota final = soma das provas ÷ número de provas.", "Final grade = sum of tests ÷ number of tests.", "Ovos: 2, 3, 3, 4, 8 → 20 ÷ 5 = 4.", "Eggs: 2, 3, 3, 4, 8 → 20 ÷ 5 = 4."),
            termo("Mediana", "Median", "O valor do meio depois de **ordenar**. Com quantidade par, a média dos dois do meio.", "The middle value after **sorting**. With an even count, the average of the two middle ones.",
                  "Numa fila por altura, a altura de quem está no meio.", "In a line sorted by height, the height of whoever is in the middle.", "2, 3, **3**, 4, 8 → mediana 3.", "2, 3, **3**, 4, 8 → median 3."),
            termo("Moda", "Mode", "O valor que mais aparece. Pode haver mais de uma, ou nenhuma.", "The value that appears most. There can be more than one, or none.",
                  "O tamanho de sapato mais vendido.", "The best-selling shoe size.", "2, **3**, **3**, 4, 8 → moda 3.", "2, **3**, **3**, 4, 8 → mode 3."),
            termo("Valor atípico", "Outlier", "Um valor muito distante dos demais. Pode ser erro de anotação ou um caso raro de verdade: investigue antes de apagar.", "A value far from the rest. It may be a recording error or a genuinely rare case: investigate before deleting.",
                  "Um bilionário numa sala de professores.", "A billionaire in a staff room.", "Um ninho coletivo com 15 ovos.", "A communal nest with 15 eggs."),
            termo("Assimetria", "Skew", "Quando os dados se estendem mais para um lado. A média vai junto com a cauda longa.", "When data stretch out more to one side. The mean follows the long tail.",
                  "Salários: muitos ganham pouco, poucos ganham muito.", "Salaries: many earn little, a few earn a lot.", "Muitos ninhos com 3 ou 4 ovos e alguns poucos com muitos.", "Many nests with 3 or 4 eggs and a few with many."),
        ],
        "exemplo": {
            "contexto": P("Ovos em 5 ninhos: **2, 3, 3, 4, 8**. Mexa nos pontos à vontade e veja média e mediana se mexerem.", "Eggs in 5 nests: **2, 3, 3, 4, 8**. Move the points around and watch the mean and median move."),
            "passos": [P("Média: 2 + 3 + 3 + 4 + 8 = 20; 20 ÷ 5 = **4**.", "Mean: 2 + 3 + 3 + 4 + 8 = 20; 20 ÷ 5 = **4**."),
                       P("Mediana: a lista já está em ordem; o do meio (3º de 5) é **3**.", "Median: the list is already sorted; the middle one (3rd of 5) is **3**."),
                       P("Moda: o 3 aparece duas vezes, então a moda é **3**.", "Mode: 3 appears twice, so the mode is **3**."),
                       P("O ninho com 8 puxa a média para cima: ela fica maior que a de quase todos os ninhos.", "The nest with 8 pulls the mean up: it ends up higher than almost every nest.")],
            "bancada": {"tipo": "distribuicao", "valores": [2, 3, 3, 4, 8], "min": 0, "max": 12, "eixo": P("ovos no ninho", "eggs in nest"), "mostrar": ["media", "mediana", "moda"]},
            "conclusao": P("Média e mediana respondem perguntas diferentes. A média reparte o total igualmente; a mediana diz o valor típico do meio.", "Mean and median answer different questions. The mean shares the total out equally; the median gives the typical middle value."),
        },
        "confira": {
            "pergunta": P("Numa empresa, 9 pessoas ganham R$ 3 mil e o dono ganha R$ 100 mil. Que medida descreve melhor o salário típico?", "At a company, 9 people earn 3,000 and the owner earns 100,000. Which measure best describes the typical salary?"),
            "opcoes": [op("A média (R$ 12,7 mil)", "The mean (12,700)", False, "Ninguém além do dono ganha perto disso: a média foi puxada pelo salário atípico.", "No one but the owner earns anything like that: the mean was pulled by the outlier."),
                       op("A mediana (R$ 3 mil)", "The median (3,000)", True, "Isso: a mediana resiste ao valor extremo.", "Right: the median resists the extreme value.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("Estes são os 10 ninhos do campo. Média e mediana estão juntas, em 4 ovos. Mas eu soube de um **ninho coletivo raro, com 15 ovos**, que ficou de fora da ficha.", "These are the 10 meadow nests. Mean and median sit together at 4 eggs. But I've heard of a **rare communal nest with 15 eggs** that was left off the sheet.")],
            "previsao": {"pergunta": P("Se um dos ninhos virar o de 15 ovos, qual medida se mexe mais?", "If one of the nests becomes the 15-egg one, which measure moves more?"),
                         "opcoes": [P("A média", "The mean"), P("A mediana", "The median"), P("As duas se mexem igual", "Both move equally")], "certa": 0,
                         "explica": P("A média usa o valor de cada ponto, então 15 entra inteiro na soma. A mediana só olha a posição do meio, e o meio continua sendo um ninho de 4.", "The mean uses every point's value, so 15 goes into the sum in full. The median only looks at the middle position, and the middle is still a 4-egg nest.")},
            "bancada": {"tipo": "distribuicao", "titulo": P("Ninhos do campo", "Meadow nests"), "valores": [2, 3, 3, 4, 4, 4, 4, 5, 5, 6], "min": 0, "max": 16, "eixo": P("ovos no ninho", "eggs in nest"),
                        "mostrar": ["media", "mediana"], "instrucao": P("Arraste um dos ninhos até 15 e observe quem se mexe.", "Drag one of the nests to 15 and see what moves."),
                        "meta": {"condicoes": [{"stat": "media-mediana", "op": ">=", "valor": 1}]}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Pegue qualquer ponto e leve até a direita, perto de 15.", "Take any point and move it right, near 15."),
                       P("Pelo teclado: Tab até um ponto, depois End leva ao máximo ou as setas andam de 1 em 1.", "With the keyboard: Tab to a point, then End jumps to the maximum or the arrows step by 1."),
                       P("Exemplo resolvido: trocando um 4 por 15, a soma vai de 40 para 51 e a média de 4 para 5,1. A mediana continua 4.", "Worked example: swapping a 4 for 15, the sum goes from 40 to 51 and the mean from 4 to 5.1. The median stays 4.")],
            "concluir": P("Agora você sabe de onde pode ter vindo o “em média 5 ovos” do relatório antigo: um ou dois ninhos raros puxando a média.", "Now you know where the old report's “on average 5 eggs” may have come from: one or two rare nests pulling the mean."),
            "regra": P("Um valor extremo puxa a média; a mediana resiste.", "An extreme value pulls the mean; the median resists."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Um desafio para sentir a diferença nas mãos: **monte um conjunto de ninhos em que a mediana seja 4 e a média seja pelo menos 6**.", "A challenge to feel the difference: **build a set of nests where the median is 4 and the mean is at least 6**.")],
            "bancada": {"tipo": "distribuicao", "titulo": P("Desafio: mediana 4, média 6 ou mais", "Challenge: median 4, mean 6 or more"), "valores": [2, 3, 3, 4, 4, 4, 4, 5, 5, 6], "min": 0, "max": 16, "eixo": P("ovos no ninho", "eggs in nest"),
                        "mostrar": ["media", "mediana"],
                        "meta": {"condicoes": [{"stat": "mediana", "op": "≈", "valor": 4, "tol": 0}, {"stat": "media", "op": ">=", "valor": 6}]}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("A mediana depende só dos pontos do meio. Quais pontos você pode mexer sem mudar o meio?", "The median depends only on the middle points. Which points can you move without changing the middle?"),
                       P("Os maiores valores podem ir para a direita à vontade: o meio continua 4.", "The largest values can move right as far as you like: the middle stays 4."),
                       P("Exemplo resolvido: leve os ninhos de 5, 5 e 6 para 14, 14 e 16. Soma = 2+3+3+4+4+4+4+14+14+16 = 68; média 6,8; mediana 4.", "Worked example: move the 5, 5 and 6 nests to 14, 14 and 16. Sum = 2+3+3+4+4+4+4+14+14+16 = 68; mean 6.8; median 4.")],
            "regra": P("Dá para mudar muito a média sem mexer na mediana. Por isso, olhe sempre as duas (e o gráfico).", "You can change the mean a lot without moving the median. So always look at both (and the chart)."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("Pesei 7 tentilhões novos (em gramas): **18, 21, 19, 35, 20, 22, 19**. O de 35 g eu anotei duas vezes para ter certeza: é uma ave enorme mesmo.",
                           "I weighed 7 new finches (in grams): **18, 21, 19, 35, 20, 22, 19**. I wrote down the 35 g one twice to be sure: it really is a huge bird.")],
            "resposta": {"tipo": "numero", "stat": "mediana", "valores": [18, 21, 19, 35, 20, 22, 19], "tol": 0.01, "unidade": P("g", "g"), "casas": 1,
                         "pergunta": P("Qual é a **mediana** das massas?", "What is the **median** mass?"),
                         "erros": [{"valor": 22, "fb": P("22 é a média (154 ÷ 7). A mediana é o valor do meio da lista ordenada.", "22 is the mean (154 ÷ 7). The median is the middle value of the sorted list.")},
                                   {"valor": 35, "fb": P("35 está no meio da lista como foi anotada, mas antes é preciso **ordenar** os valores.", "35 is in the middle of the list as written, but you must **sort** the values first.")},
                                   {"valor": 19, "fb": P("19 é a moda (aparece duas vezes). A mediana é o do meio depois de ordenar.", "19 is the mode (it appears twice). The median is the middle one after sorting.")}]},
            "pistas": [P("Primeiro coloque os 7 valores em ordem crescente.", "First put the 7 values in increasing order."),
                       P("Com 7 valores, o do meio é o 4º.", "With 7 values, the middle one is the 4th."),
                       P("Exemplo resolvido: 18, 19, 19, **20**, 21, 22, 35 → mediana 20 g. (A média, 22 g, foi puxada pelo de 35.)", "Worked example: 18, 19, 19, **20**, 21, 22, 35 → median 20 g. (The mean, 22 g, was pulled up by the 35.)")],
            "concluir": P("O valor de 35 g não é erro: Bruma conferiu. Então ele fica nos dados, e a mediana descreve melhor a ave típica.", "The 35 g value isn't a mistake: Bruma checked. So it stays in the data, and the median describes the typical bird better."),
            "regra": P("Mediana: ordene primeiro, depois pegue o do meio. Valor atípico se investiga; não se apaga só porque atrapalha.", "Median: sort first, then take the middle one. Outliers get investigated, not deleted just because they're inconvenient."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Num posto de saúde, os tempos de espera de 7 pacientes foram (em minutos): **5, 7, 6, 8, 6, 45, 7**. Um cartaz na entrada diz: “espera média de 12 minutos”.",
                       "At a health clinic, 7 patients' waiting times were (in minutes): **5, 7, 6, 8, 6, 45, 7**. A sign at the entrance says: “average wait 12 minutes”.")],
        "resposta": {"tipo": "numero", "stat": "mediana", "valores": [5, 7, 6, 8, 6, 45, 7], "tol": 0.01, "unidade": P("minutos", "minutes"), "casas": 1,
                     "pergunta": P("Que valor descreve melhor a espera **típica** de um paciente? Escreva a medida que você escolheria.", "What value best describes a patient's **typical** wait? Write the measure you'd choose."),
                     "erros": [{"valor": 12, "fb": P("12 é a média, puxada pelo paciente que esperou 45 minutos. Quase ninguém esperou perto de 12.", "12 is the mean, pulled up by the patient who waited 45 minutes. Almost nobody waited anything like 12.")},
                               {"valor": 8, "fb": P("8 é o 4º valor da lista como foi anotada. Ordene antes.", "8 is the 4th value of the list as written. Sort it first.")}]},
        "pistas": [P("Há um valor muito diferente dos outros. Que medida resiste a ele?", "There's one value very different from the others. Which measure resists it?"),
                   P("Ordene os 7 tempos e pegue o do meio.", "Sort the 7 times and take the middle one."),
                   P("Exemplo resolvido: 5, 6, 6, **7**, 7, 8, 45 → mediana 7 minutos. O cartaz usa a média (12), que nenhum paciente típico vive.", "Worked example: 5, 6, 6, **7**, 7, 8, 45 → median 7 minutes. The sign uses the mean (12), which no typical patient experiences.")],
        "regra": P("Com um valor atípico, a mediana descreve o caso típico; a média pode enganar.", "With an outlier, the median describes the typical case; the mean can mislead."),
    },
    "revisao": [{"quem": "finch", "pergunta": P("Notas de 5 alunos: 6, 7, 7, 8, 2. Qual é a média?", "Five students' marks: 6, 7, 7, 8, 2. What is the mean?"),
                 "resposta": {"tipo": "numero", "stat": "media", "valores": [6, 7, 7, 8, 2], "tol": 0.01, "erros": [{"valor": 7, "fb": P("7 é a mediana e a moda. A média é a soma ÷ 5.", "7 is the median and the mode. The mean is the sum ÷ 5.")}]}}],
    "diario": P("Média = soma ÷ quantidade (ponto de equilíbrio). Mediana = o do meio, depois de ordenar. Moda = o mais frequente. Valor atípico e assimetria puxam a média; a mediana resiste. Relate as duas e mostre o gráfico.",
                "Mean = sum ÷ count (balance point). Median = the middle one, after sorting. Mode = the most frequent. Outliers and skew pull the mean; the median resists. Report both and show the chart."),
}

VERAO = [18, 19, 19, 20, 20, 20, 21, 21, 22]
INVERNO = [14, 16, 17, 19, 20, 21, 23, 24, 26]
ASAS = [70, 72, 73, 74, 75, 75, 76, 77, 78, 79, 92]
NORTE = [6, 9, 12, 15, 18, 20, 22, 25, 28, 31, 34, 40]
SUL = [17, 18, 19, 20, 20, 21, 21, 22, 22, 23, 24, 25]

estacoes = {
    "id": "duas-estacoes", "mundo": "03", "quem": "bruma",
    "titulo": P("Duas estações, a mesma média", "Two seasons, the same mean"),
    "seo": {"slug": "desvio-padrao-quartis-e-boxplot", "titulo": P("Desvio padrão, quartis, IQR e boxplot: aula grátis interativa", "Standard deviation, quartiles, IQR and boxplot: free interactive lesson"),
            "descricao": P("Aprenda medidas de dispersão (amplitude, quartis, IQR, desvio padrão), desenhe um boxplot à mão, encontre valores atípicos pela regra de 1,5 IQR e compare duas distribuições.",
                           "Learn measures of spread (range, quartiles, IQR, standard deviation), draw a boxplot by hand, find outliers with the 1.5 IQR rule and compare two distributions.")},
    "abertura": P("Para decidir onde instalar comedouros, o conselho comparou as massas dos tentilhões no verão e no inverno. “Média de 20 g nas duas estações: nada muda”, concluiu alguém. Bruma pede para ver os dados antes de assinar embaixo.",
                  "To decide where to put feeders, the council compared finch masses in summer and winter. “A 20 g average in both seasons: nothing changes”, someone concluded. Bruma asks to see the data before signing off."),
    "licao": {
        "ideia": [P("Duas listas podem ter a mesma média e ser muito diferentes. A **dispersão** diz o quanto os valores se afastam do centro.", "Two lists can have the same mean and be very different. **Spread** says how far values stray from the centre."),
                  P("**Amplitude** = maior − menor. Os **quartis** cortam a lista ordenada em quatro partes: **Q1** (um quarto abaixo), mediana e **Q3** (três quartos abaixo). O **IQR** = Q3 − Q1 mede a largura da metade do meio. O **desvio padrão** é, mais ou menos, a distância típica até a média. O **boxplot** desenha tudo isso: caixa de Q1 a Q3, linha na mediana e bigodes até os valores não atípicos.",
                    "**Range** = largest − smallest. **Quartiles** cut the sorted list into four parts: **Q1** (a quarter below), the median and **Q3** (three quarters below). The **IQR** = Q3 − Q1 measures the width of the middle half. The **standard deviation** is, roughly, the typical distance from the mean. A **boxplot** draws all of this: a box from Q1 to Q3, a line at the median and whiskers out to the non-outlying values.")],
        "termos": [
            termo("Dispersão", "Spread", "O quanto os valores se espalham em volta do centro.", "How much values scatter around the centre.",
                  "Dois ônibus com o mesmo horário médio: um sempre pontual, outro às vezes 30 minutos atrasado.", "Two buses with the same average time: one always punctual, the other sometimes 30 minutes late.", "Massas parecidas no verão, variadas no inverno.", "Similar masses in summer, varied in winter."),
            termo("Amplitude", "Range", "Maior valor − menor valor. Sente muito um único extremo.", "Largest value − smallest value. Very sensitive to a single extreme.",
                  "Temperatura máxima − mínima do dia.", "The day's maximum − minimum temperature.", "Verão: 22 − 18 = 4 g.", "Summer: 22 − 18 = 4 g."),
            termo("Quartis (Q1 e Q3)", "Quartiles (Q1 and Q3)", "Com a lista ordenada: Q1 é a mediana da metade de baixo; Q3, a da metade de cima. Se a quantidade for ímpar, a mediana fica fora das duas metades.",
                  "With the list sorted: Q1 is the median of the lower half; Q3, of the upper half. If the count is odd, the median stays out of both halves.",
                  "Q1 da altura da turma: um quarto dos alunos é mais baixo que isso.", "Class height Q1: a quarter of the students are shorter than that.", "Asas: Q1 = 73 mm, Q3 = 78 mm.", "Wings: Q1 = 73 mm, Q3 = 78 mm."),
            termo("IQR (amplitude interquartil)", "IQR (interquartile range)", "Q3 − Q1: a largura da metade do meio dos dados. Resiste a valores atípicos.", "Q3 − Q1: the width of the middle half of the data. Resistant to outliers.",
                  "A faixa de preço onde está a metade “normal” dos imóveis.", "The price band holding the “ordinary” middle half of homes.", "78 − 73 = 5 mm.", "78 − 73 = 5 mm."),
            termo("Desvio padrão", "Standard deviation", "Mais ou menos a distância típica dos valores até a média. Usa todos os valores, então sente os extremos.", "Roughly the typical distance of values from the mean. Uses every value, so it feels the extremes.",
                  "Quanto o tempo de entrega costuma fugir do prometido.", "How far delivery time usually strays from the promise.", "Verão ≈ 1,2 g; inverno ≈ 3,9 g.", "Summer ≈ 1.2 g; winter ≈ 3.9 g."),
            termo("Boxplot e cercas", "Boxplot and fences", "Caixa de Q1 a Q3 com a mediana dentro. Pontos além de Q1 − 1,5·IQR ou Q3 + 1,5·IQR são marcados como **atípicos**.", "A box from Q1 to Q3 with the median inside. Points beyond Q1 − 1.5·IQR or Q3 + 1.5·IQR are marked as **outliers**.",
                  "Gráfico comum em relatórios de salários por cargo.", "A common chart in pay-by-role reports.", "Asa de 92 mm passa da cerca de 85,5 mm.", "A 92 mm wing is past the 85.5 mm fence."),
        ],
        "exemplo": {
            "contexto": P("Oito massas, já em ordem: **15, 17, 18, 20, 21, 22, 24, 30**.", "Eight masses, already sorted: **15, 17, 18, 20, 21, 22, 24, 30**."),
            "passos": [P("Quantidade par (8): a mediana é a média dos dois do meio, (20 + 21) ÷ 2 = **20,5**.", "Even count (8): the median is the average of the two middle ones, (20 + 21) ÷ 2 = **20.5**."),
                       P("Metade de baixo: 15, 17, 18, 20 → Q1 = (17 + 18) ÷ 2 = **17,5**. Metade de cima: 21, 22, 24, 30 → Q3 = (22 + 24) ÷ 2 = **23**.", "Lower half: 15, 17, 18, 20 → Q1 = (17 + 18) ÷ 2 = **17.5**. Upper half: 21, 22, 24, 30 → Q3 = (22 + 24) ÷ 2 = **23**."),
                       P("IQR = 23 − 17,5 = **5,5**. Cerca de cima: 23 + 1,5 × 5,5 = 31,25. O 30 fica dentro: não é atípico.", "IQR = 23 − 17.5 = **5.5**. Upper fence: 23 + 1.5 × 5.5 = 31.25. The 30 is inside: not an outlier."),
                       P("Amplitude = 30 − 15 = 15.", "Range = 30 − 15 = 15.")],
            "bancada": {"tipo": "distribuicao", "valores": [15, 17, 18, 20, 21, 22, 24, 30], "min": 10, "max": 40, "eixo": P("massa (g)", "mass (g)"), "mostrar": ["mediana", "boxplot", "amplitude"]},
            "conclusao": P("Arraste o 30 para além de 32 e veja ele virar um ponto atípico no boxplot, enquanto a caixa nem se mexe.", "Drag the 30 past 32 and watch it become an outlier on the boxplot while the box doesn't budge."),
        },
        "confira": {
            "pergunta": P("Qual medida de dispersão muda mais se um único valor ficar enorme?", "Which measure of spread changes most if a single value becomes huge?"),
            "opcoes": [op("A amplitude", "The range", True, "Isso: ela usa justamente o maior valor.", "Right: it uses precisely the largest value."),
                       op("O IQR", "The IQR", False, "O IQR só olha a metade do meio; um extremo não entra nela.", "The IQR only looks at the middle half; an extreme doesn't get into it.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("Aqui estão as massas de 9 tentilhões no verão e de 9 no inverno. As duas médias dão 20 g.", "Here are the masses of 9 finches in summer and 9 in winter. Both means are 20 g.")],
            "previsao": {"pergunta": P("Se as médias são iguais, as duas estações têm massas parecidas?", "If the means are equal, do the two seasons have similar masses?"),
                         "opcoes": [P("Sim: mesma média, mesma distribuição", "Yes: same mean, same distribution"), P("Não necessariamente: podem se espalhar de jeitos diferentes", "Not necessarily: they can spread out differently")], "certa": 1,
                         "explica": P("A média é só o centro. No inverno, umas aves engordam e outras emagrecem muito, e a média esconde isso.", "The mean is only the centre. In winter some birds fatten up and others lose a lot of weight, and the mean hides that.")},
            "bancada": {"tipo": "comparar", "titulo": P("Verão × inverno", "Summer × winter"), "eixo": P("massa (g)", "mass (g)"), "min": 10, "max": 30, "campos": ["media", "mediana", "amplitude", "iqr", "dp"],
                        "grupos": [{"rotulo": P("Verão", "Summer"), "valores": VERAO}, {"rotulo": P("Inverno", "Winter"), "valores": INVERNO}]},
            "resposta": {"tipo": "escolha", "pergunta": P("Em que estação as massas variam mais?", "In which season do masses vary more?"), "opcoes": [
                op("Verão", "Summer", False, "No verão as massas vão de 18 a 22 g: bem juntas.", "In summer masses go from 18 to 22 g: tightly packed."),
                op("Inverno", "Winter", True, "Isso: amplitude, IQR e desvio padrão do inverno são muito maiores. A média igual escondia isso.", "Right: winter's range, IQR and standard deviation are much larger. The equal mean hid that."),
                op("Variam igual, porque a média é igual", "They vary equally, because the mean is equal", False, "Média igual não diz nada sobre o espalhamento. Olhe a tabela.", "An equal mean says nothing about spread. Look at the table.")]},
            "pistas": [P("Olhe o gráfico: qual nuvem de pontos é mais larga?", "Look at the chart: which cloud of points is wider?"),
                       P("Na tabela, compare amplitude, IQR e desvio padrão.", "In the table, compare range, IQR and standard deviation."),
                       P("Exemplo resolvido: verão → amplitude 4, desvio ≈ 1,2; inverno → amplitude 12, desvio ≈ 3,9. O inverno varia bem mais.", "Worked example: summer → range 4, deviation ≈ 1.2; winter → range 12, deviation ≈ 3.9. Winter varies much more.")],
            "regra": P("A média não descreve a distribuição inteira: relate sempre um centro e uma dispersão.", "The mean doesn't describe the whole distribution: always report a centre and a spread."),
        },
        {
            "quem": "bruma",
            "pergunta": [P("Agora você desenha o boxplot. Medi a asa de 11 aves do lago. Calcule **Q1, mediana e Q3** e a caixa aparece com os seus valores.", "Now you draw the boxplot. I measured the wings of 11 lake birds. Work out **Q1, the median and Q3** and the box appears with your values.")],
            "bancada": {"tipo": "boxplot", "titulo": P("Boxplot à mão · asa (mm) das aves do lago", "Boxplot by hand · wing (mm) of lake birds"), "valores": ASAS, "min": 65, "max": 95, "eixo": P("asa (mm)", "wing (mm)")},
            "resposta": {"tipo": "meta"},
            "pistas": [P("São 11 valores (ímpar): a mediana é o 6º. Ela fica de fora das duas metades.", "There are 11 values (odd): the median is the 6th. It stays out of both halves."),
                       P("Metade de baixo: os 5 primeiros. Metade de cima: os 5 últimos. Q1 e Q3 são as medianas de cada metade.", "Lower half: the first 5. Upper half: the last 5. Q1 and Q3 are the medians of each half."),
                       P("Exemplo resolvido: mediana = 75 (6º). Baixo: 70, 72, **73**, 74, 75 → Q1 = 73. Cima: 76, 77, **78**, 79, 92 → Q3 = 78.", "Worked example: median = 75 (6th). Lower: 70, 72, **73**, 74, 75 → Q1 = 73. Upper: 76, 77, **78**, 79, 92 → Q3 = 78.")],
            "concluir": P("A asa de 92 mm passou da cerca de cima (78 + 1,5 × 5 = 85,5) e virou um ponto atípico. Pode ser outra espécie, ou um erro de medida: Bruma vai conferir a ficha.", "The 92 mm wing went past the upper fence (78 + 1.5 × 5 = 85.5) and became an outlier. It could be another species, or a measuring error: Bruma will check the sheet."),
            "regra": P("Quartis: ordene, ache a mediana, e depois a mediana de cada metade. Atípico é o que passa de 1,5 IQR além da caixa.", "Quartiles: sort, find the median, then the median of each half. An outlier is anything more than 1.5 IQR beyond the box."),
        },
        {
            "quem": "finch",
            "pergunta": [P("O IQR e o desvio padrão medem espalhamento, mas reagem de jeitos bem diferentes a um valor extremo. Vamos ver nas massas do verão.", "The IQR and the standard deviation both measure spread, but they react very differently to an extreme value. Let's see with the summer masses.")],
            "previsao": {"pergunta": P("Se você empurrar **só o maior valor** para bem longe, o que cresce mais?", "If you push **only the largest value** far away, what grows more?"),
                         "opcoes": [P("O IQR", "The IQR"), P("O desvio padrão", "The standard deviation"), P("Nenhum dos dois muda", "Neither changes")], "certa": 1,
                         "explica": P("O desvio padrão usa a distância de cada ponto até a média, e o ponto distante pesa muito. O IQR só olha a metade do meio, onde o ponto não está.", "The standard deviation uses every point's distance from the mean, and the distant point weighs a lot. The IQR only looks at the middle half, where that point isn't.")},
            "bancada": {"tipo": "distribuicao", "titulo": P("Verão: IQR × desvio padrão", "Summer: IQR × standard deviation"), "valores": VERAO, "min": 10, "max": 40, "eixo": P("massa (g)", "mass (g)"),
                        "mostrar": ["media", "mediana", "boxplot", "dp"], "instrucao": P("Leve o maior valor para a direita até o desvio padrão passar de 4, sem mudar a mediana. Repare no IQR.", "Move the largest value right until the standard deviation passes 4, without changing the median. Watch the IQR."),
                        "meta": {"condicoes": [{"stat": "dp", "op": ">=", "valor": 4}, {"stat": "mediana", "op": "≈", "valor": 20, "tol": 0}]}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Pegue o ponto mais à direita (22) e leve para perto de 35.", "Take the rightmost point (22) and move it to around 35."),
                       P("Olhe o painel: o desvio padrão sobe a cada passo; o IQR fica parado.", "Watch the panel: the standard deviation rises with every step; the IQR stays put."),
                       P("Exemplo resolvido: com o 22 em 35, o desvio padrão vai de ≈ 1,2 para ≈ 5,1, e o IQR continua 2 (Q1 = 19, Q3 = 21).", "Worked example: with the 22 at 35, the standard deviation goes from ≈ 1.2 to ≈ 5.1, and the IQR stays 2 (Q1 = 19, Q3 = 21).")],
            "regra": P("Desvio padrão e amplitude sentem os extremos; IQR e mediana resistem. Com atípicos ou assimetria, prefira mediana e IQR.", "Standard deviation and range feel the extremes; IQR and median resist. With outliers or skew, prefer median and IQR."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Missão de domínio do mundo: duas estações de observação contaram aves em 12 manhãs. O conselho quer instalar o comedouro onde a contagem é **mais previsível de um dia para o outro**.",
                       "This world's mastery mission: two observation stations counted birds on 12 mornings. The council wants to install the feeder where the count is **most predictable from one day to the next**.")],
        "bancada": {"tipo": "comparar", "titulo": P("Estação Norte × Estação Sul", "North station × South station"), "eixo": P("aves por manhã", "birds per morning"), "min": 0, "max": 45, "campos": ["media", "mediana", "iqr", "dp"],
                    "grupos": [{"rotulo": P("Norte", "North"), "valores": NORTE}, {"rotulo": P("Sul", "South"), "valores": SUL}]},
        "resposta": {"tipo": "escolha", "pergunta": P("Onde instalar, e com que justificativa?", "Where should it go, and why?"), "opcoes": [
            op("Norte, porque a maior contagem (40) é lá", "North, because the highest count (40) is there", False, "Um dia excepcional não torna a contagem previsível; é o contrário.", "One exceptional day doesn't make the count predictable; quite the opposite."),
            op("Sul: centro parecido, mas IQR e desvio padrão bem menores", "South: similar centre, but much smaller IQR and standard deviation", True, "Isso. As medianas são iguais (21), e o Sul varia muito menos: é mais previsível. Uma limitação: são só 12 manhãs.", "Right. The medians are equal (21), and the South varies much less: it's more predictable. One limitation: it's only 12 mornings."),
            op("Tanto faz: as medianas são iguais", "It doesn't matter: the medians are equal", False, "Centro igual, dispersão bem diferente. A pergunta é justamente sobre a dispersão.", "Same centre, very different spread. The question is precisely about spread.")]},
        "pistas": [P("“Previsível de um dia para o outro” fala de centro ou de dispersão?", "Does “predictable from one day to the next” refer to centre or spread?"),
                   P("Compare IQR e desvio padrão das duas estações.", "Compare the IQR and standard deviation of the two stations."),
                   P("Exemplo resolvido: medianas iguais (21). Norte: IQR 16, desvio ≈ 10,4. Sul: IQR 3, desvio ≈ 2,4. O Sul é bem mais previsível.", "Worked example: equal medians (21). North: IQR 16, deviation ≈ 10.4. South: IQR 3, deviation ≈ 2.4. The South is much more predictable.")],
        "regra": P("Para comparar grupos, compare centro e dispersão, e diga uma limitação dos dados.", "To compare groups, compare centre and spread, and state one limitation of the data."),
    },
    "revisao": [{"quem": "bruma", "pergunta": P("Lista ordenada: 2, 4, 5, 7, 9, 10, 12. Qual é o Q1 (pelo método das metades)?", "Sorted list: 2, 4, 5, 7, 9, 10, 12. What is Q1 (halves method)?"),
                 "resposta": {"tipo": "numero", "stat": "q1", "valores": [2, 4, 5, 7, 9, 10, 12], "tol": 0.01,
                              "erros": [{"valor": 7, "fb": P("7 é a mediana. Q1 é a mediana da metade de baixo (2, 4, 5).", "7 is the median. Q1 is the median of the lower half (2, 4, 5).")},
                                        {"valor": 4.5, "fb": P("Com quantidade ímpar, a mediana (7) fica fora das metades: a metade de baixo é 2, 4, 5.", "With an odd count, the median (7) stays out of the halves: the lower half is 2, 4, 5.")}]}}],
    "diario": P("Média igual não quer dizer distribuição igual: relate centro e dispersão. Quartis pelas metades; IQR = Q3 − Q1; atípico além de 1,5 IQR da caixa. Desvio padrão e amplitude sentem os extremos; IQR e mediana resistem.",
                "Equal means don't mean equal distributions: report centre and spread. Quartiles by halves; IQR = Q3 − Q1; outlier beyond 1.5 IQR from the box. Standard deviation and range feel the extremes; IQR and median resist."),
}

# ===================================================================================================
# MUNDO 04 · RELATIONS
# ===================================================================================================
LINHA = [[8, 9], [13, 22], [18, 29], [23, 26], [28, 27], [33, 37], [38, 45], [43, 52], [48, 45], [53, 49], [58, 64], [63, 67], [68, 77], [73, 79], [82, 84]]
CURVA = [[2.0, 0], [3.3, 0], [4.6, 4], [5.9, 2], [7.2, 16], [8.5, 15], [9.8, 30], [11.1, 32], [12.4, 39], [13.7, 36], [15.0, 40], [16.3, 39], [17.6, 38], [18.9, 40],
         [20.2, 34], [21.5, 34], [22.8, 34], [24.1, 28], [25.4, 21], [26.7, 23], [28.0, 10], [29.3, 0], [30.6, 0], [31.9, 0]]

correl = {
    "id": "adivinhe-a-correlacao", "mundo": "04", "quem": "tilia",
    "titulo": P("Adivinhe a correlação", "Guess the correlation"),
    "seo": {"slug": "correlacao-e-grafico-de-dispersao", "titulo": P("Correlação de Pearson e gráfico de dispersão: aula grátis com jogo", "Pearson correlation and scatter plots: free lesson with a game"),
            "descricao": P("Treine o olho adivinhando o r de nuvens de pontos, veja um único ponto mudar a correlação, compare Pearson com Spearman e entenda por que r perto de zero não quer dizer “sem relação”.",
                           "Train your eye by guessing the r of point clouds, watch a single point change the correlation, compare Pearson with Spearman and see why r near zero doesn't mean “no relationship”.")},
    "abertura": P("Tília mediu asa e massa de dezenas de aves e quer saber se as duas medidas andam juntas. Antes de calcular qualquer coisa, Finch propõe um treino: **olhar uma nuvem de pontos e estimar o quanto ela se alinha**.",
                  "Tília measured wing and mass on dozens of birds and wants to know if the two go together. Before calculating anything, Finch suggests some practice: **look at a cloud of points and estimate how aligned it is**."),
    "licao": {
        "ideia": [P("Num **gráfico de dispersão**, cada ponto é uma unidade com duas medidas (x e y). Se os pontos sobem para a direita, a associação é **positiva**; se descem, **negativa**.",
                    "In a **scatter plot**, each point is a unit with two measurements (x and y). If points rise to the right, the association is **positive**; if they fall, **negative**."),
                  P("A **correlação r de Pearson** vai de −1 a +1 e mede o quanto os pontos se alinham numa **reta**: perto de ±1, bem alinhados; perto de 0, sem tendência reta. Dois cuidados: **um único ponto distante pode mudar r muito**, e **r perto de 0 não quer dizer “sem relação”**, porque a relação pode ser curva.",
                    "**Pearson's correlation r** goes from −1 to +1 and measures how closely points line up along a **straight line**: near ±1, tightly aligned; near 0, no straight-line trend. Two cautions: **a single distant point can change r a lot**, and **r near 0 doesn't mean “no relationship”**, because the relationship may be curved.")],
        "termos": [
            termo("Gráfico de dispersão", "Scatter plot", "Cada ponto mostra duas medidas da mesma unidade: uma no eixo x, outra no y.", "Each point shows two measurements of the same unit: one on the x axis, one on the y.",
                  "Altura × peso de cada pessoa da turma.", "Height × weight of each person in the class.", "Asa × massa de cada ave.", "Wing × mass of each bird."),
            termo("Associação positiva e negativa", "Positive and negative association", "Positiva: quando uma cresce, a outra tende a crescer. Negativa: quando uma cresce, a outra tende a cair.", "Positive: as one grows, the other tends to grow. Negative: as one grows, the other tends to fall.",
                  "Horas de estudo × nota (positiva); idade do carro × preço (negativa).", "Study hours × grade (positive); car age × price (negative).", "Asa × massa (positiva).", "Wing × mass (positive)."),
            termo("Correlação r de Pearson", "Pearson's correlation r", "Número de −1 a +1 que mede o alinhamento dos pontos numa reta. O sinal dá a direção; o tamanho, a força.", "A number from −1 to +1 measuring how closely points line up along a straight line. The sign gives direction; the size, strength.",
                  "r = 0,9 entre altura de pais e filhos seria um alinhamento forte.", "r = 0.9 between parents' and children's heights would be strong alignment.", "r ≈ 0,98 entre asa e massa nesta amostra.", "r ≈ 0.98 between wing and mass in this sample."),
            termo("Correlação de Spearman (ρ)", "Spearman's correlation (ρ)", "Mesma ideia, mas usando a **ordem** dos valores (postos) em vez dos valores. Resiste melhor a pontos extremos e capta relações que só sobem ou só descem, mesmo curvas.",
                  "Same idea, but using the **ranks** of the values instead of the values. It resists extreme points better and captures relationships that only rise or only fall, even curved ones.",
                  "Comparar a ordem de chegada numa corrida com a ordem de treino.", "Comparing finishing order in a race with training order.", "Ordenar aves por asa e por massa e comparar as ordens.", "Rank birds by wing and by mass and compare the rankings."),
            termo("Relação não linear", "Non-linear relationship", "Relação que segue uma curva, não uma reta. O r pode dar perto de zero mesmo com relação forte.", "A relationship that follows a curve, not a line. r can be near zero even with a strong relationship.",
                  "Rendimento × ansiedade: pouca e muita atrapalham, média ajuda.", "Performance × anxiety: too little and too much hurt, a moderate amount helps.", "Canto × temperatura: pouco no frio, muito em dias amenos, pouco no calor.", "Singing × temperature: little in the cold, a lot on mild days, little in the heat."),
        ],
        "exemplo": {
            "contexto": P("Uma nuvem com asa (x) e massa (y) de 15 aves. Mova o ponto laranja e veja r mudar.", "A cloud with wing (x) and mass (y) of 15 birds. Move the orange point and watch r change."),
            "passos": [P("Os pontos sobem da esquerda para a direita: associação **positiva**.", "Points rise from left to right: **positive** association."),
                       P("Eles ficam bem perto de uma reta: correlação **forte**, r perto de +1.", "They stay very close to a line: **strong** correlation, r near +1."),
                       P("Se a nuvem fosse uma bola sem direção, r ficaria perto de 0. Se descesse, r seria negativo.", "If the cloud were a ball with no direction, r would be near 0. If it fell, r would be negative.")],
            "bancada": {"tipo": "arrastar", "pontos": LINHA, "movel": 14, "xr": [0, 100], "yr": [0, 100], "eixoX": P("asa (escala do caderno)", "wing (notebook scale)"), "eixoY": P("massa (escala do caderno)", "mass (notebook scale)"), "mostrar": ["r", "tendencia"], "passo": 1},
            "conclusao": P("r resume o alinhamento num número, mas o gráfico vem sempre antes: é nele que se vê curva, grupos e pontos estranhos.", "r sums up alignment in one number, but the chart always comes first: that's where you see curves, groups and odd points."),
        },
        "confira": {
            "pergunta": P("r = −0,9 significa…", "r = −0.9 means…"),
            "opcoes": [op("Associação fraca", "A weak association", False, "O tamanho (0,9) é grande: a associação é forte. O sinal só diz a direção.", "The size (0.9) is large: the association is strong. The sign only gives direction."),
                       op("Associação forte e negativa: quando x cresce, y tende a cair", "A strong negative association: as x grows, y tends to fall", True, "Isso.", "Right."),
                       op("Que não há relação", "That there's no relationship", False, "Sem relação linear seria r perto de 0.", "No linear relationship would be r near 0.")],
        },
    },
    "etapas": [
        {
            "quem": "finch",
            "pergunta": [P("Treino de olho: para cada nuvem, deslize o seu palpite de r e confira. **Acerte 3 nuvens com erro de até 0,2.** Errar faz parte: o retorno diz se você superestimou ou subestimou.",
                           "Eye training: for each cloud, slide your guess for r and check. **Get 3 clouds within 0.2.** Missing is part of it: the feedback tells you whether you over- or underestimated.")],
            "bancada": {"tipo": "correlacao", "titulo": P("Adivinhe o r", "Guess the r"), "tol": 0.2, "meta": {"acertos": 3},
                        "eixoX": P("medida x", "measure x"), "eixoY": P("medida y", "measure y"),
                        "rodadas": [{"alvo": 0.85, "n": 40, "semente": 11}, {"alvo": -0.6, "n": 40, "semente": 12}, {"alvo": 0.1, "n": 40, "semente": 13}, {"alvo": -0.9, "n": 40, "semente": 14},
                                    {"alvo": 0.45, "n": 40, "semente": 15}, {"alvo": 0.95, "n": 40, "semente": 16}, {"alvo": -0.3, "n": 40, "semente": 17}, {"alvo": 0.7, "n": 40, "semente": 18}]},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Primeiro o sinal: os pontos sobem ou descem para a direita?", "Sign first: do the points rise or fall to the right?"),
                       P("Depois a força: imagine uma reta no meio da nuvem. Os pontos ficam colados nela (perto de 1) ou espalhados (perto de 0)?", "Then strength: imagine a line through the middle of the cloud. Do the points hug it (near 1) or scatter (near 0)?"),
                       P("Exemplo resolvido: nuvem estreita subindo → 0,8 a 0,95; bola sem direção → perto de 0; faixa larga descendo → −0,4 a −0,6.", "Worked example: narrow rising cloud → 0.8 to 0.95; directionless ball → near 0; wide falling band → −0.4 to −0.6.")],
            "regra": P("Sinal de r = direção; tamanho de r = o quanto os pontos se alinham numa reta.", "Sign of r = direction; size of r = how closely points line up on a line."),
        },
        {
            "quem": "tilia",
            "pergunta": [P("Estas são 15 aves com asa e massa bem alinhadas (r ≈ 0,98). A última ave, em laranja, tem uma ficha suspeita: pode ter sido anotada errada.", "These are 15 birds with wing and mass closely aligned (r ≈ 0.98). The last bird, in orange, has a suspicious record: it may have been written down wrong.")],
            "previsao": {"pergunta": P("Um único ponto entre 15 consegue derrubar o r para menos de 0,5?", "Can a single point out of 15 drag r below 0.5?"),
                         "opcoes": [P("Não: é só um ponto entre 15", "No: it's just one point out of 15"), P("Sim: um ponto distante pode mudar muito o r", "Yes: a distant point can change r a lot")], "certa": 1,
                         "explica": P("O r de Pearson usa as distâncias até as médias, e um ponto bem longe tem distâncias enormes. Ele sozinho pode puxar a reta e mudar o r.", "Pearson's r uses distances from the means, and a far-off point has huge distances. On its own it can tilt the line and change r.")},
            "bancada": {"tipo": "arrastar", "titulo": P("Um ponto contra quatorze", "One point against fourteen"), "pontos": LINHA, "movel": 14, "xr": [0, 100], "yr": [0, 100], "passo": 1,
                        "eixoX": P("asa (escala do caderno)", "wing (notebook scale)"), "eixoY": P("massa (escala do caderno)", "mass (notebook scale)"), "mostrar": ["r", "rho", "tendencia"],
                        "instrucao": P("Leve o ponto laranja para longe da nuvem até o r de Pearson ficar abaixo de 0,5. Compare com o ρ de Spearman.", "Move the orange point away from the cloud until Pearson's r drops below 0.5. Compare with Spearman's ρ."),
                        "meta": {"condicoes": [{"stat": "r", "op": "<=", "valor": 0.5}]}},
            "resposta": {"tipo": "meta"},
            "pistas": [P("Onde um ponto atrapalharia mais a reta: perto do centro ou num canto?", "Where would a point disrupt the line most: near the centre or in a corner?"),
                       P("Tente o canto de baixo à direita (asa grande, massa pequena).", "Try the bottom-right corner (big wing, small mass)."),
                       P("Exemplo resolvido: com o ponto em (98; 2), r cai de 0,98 para cerca de 0,41, enquanto ρ cai menos (cerca de 0,6).", "Worked example: with the point at (98; 2), r drops from 0.98 to about 0.41, while ρ drops less (about 0.6).")],
            "concluir": P("Um erro de anotação basta para esconder uma relação forte (ou inventar uma). Antes de relatar r, olhe o gráfico e confira os pontos estranhos.", "One recording error is enough to hide a strong relationship (or invent one). Before reporting r, look at the chart and check the odd points."),
            "regra": P("Um único ponto pode mudar muito o r de Pearson. O ρ de Spearman, que usa a ordem, resiste mais.", "A single point can change Pearson's r a lot. Spearman's ρ, which uses ranks, resists more."),
        },
        {
            "quem": "finch",
            "pergunta": [P("Bruma anotou quanto as aves cantam conforme a temperatura da manhã. Elas cantam **pouco no frio, muito em dias amenos e pouco no calor forte**.", "Bruma noted how much birds sing depending on the morning temperature. They sing **little in the cold, a lot on mild days and little in strong heat**.")],
            "previsao": {"pergunta": P("Qual deve ser o r de Pearson entre temperatura e canto?", "What should Pearson's r between temperature and singing be?"),
                         "opcoes": [P("Perto de +0,9", "Near +0.9"), P("Perto de 0", "Near 0"), P("Perto de −0,9", "Near −0.9")], "certa": 1,
                         "explica": P("A relação sobe e depois desce. Uma reta não descreve isso: a metade que sobe e a que desce se anulam, e o r fica perto de zero.", "The relationship rises and then falls. A straight line can't describe it: the rising half and the falling half cancel out, and r ends up near zero.")},
            "bancada": {"tipo": "pontos", "titulo": P("Canto × temperatura", "Singing × temperature"), "pontos": CURVA, "xr": [0, 34], "yr": [0, 45], "tendencia": True,
                        "eixoX": P("temperatura da manhã (°C)", "morning temperature (°C)"), "eixoY": P("minutos de canto", "minutes of singing"),
                        "descricao": P("24 manhãs. Os pontos formam um arco: começam baixos no frio, sobem até cerca de 40 minutos entre 12 e 19 °C e voltam a zero acima de 29 °C. r ≈ 0,04.",
                                       "24 mornings. The points form an arch: low in the cold, rising to about 40 minutes between 12 and 19 °C, back to zero above 29 °C. r ≈ 0.04.")},
            "resposta": {"tipo": "escolha", "pergunta": P("O r deu quase zero. Isso quer dizer que temperatura e canto não têm relação?", "r came out almost zero. Does that mean temperature and singing are unrelated?"), "opcoes": [
                op("Sim: r perto de zero é ausência de relação", "Yes: r near zero means no relationship", False, "Olhe o gráfico: a relação é fortíssima, só que em arco.", "Look at the chart: the relationship is very strong, just arch-shaped."),
                op("Não: a relação é curva, e r só mede a parte em linha reta", "No: the relationship is curved, and r only measures the straight-line part", True, "Exatamente. Sem correlação linear não quer dizer sem relação.", "Exactly. No linear correlation doesn't mean no relationship.")]},
            "pistas": [P("Compare a reta tracejada com o desenho dos pontos.", "Compare the dashed line with the shape of the points."),
                       P("O r mede o alinhamento numa reta. Os pontos formam uma reta?", "r measures alignment on a line. Do the points form a line?"),
                       P("Exemplo resolvido: os pontos formam um arco perfeito; a reta que melhor os atravessa é quase horizontal, então r ≈ 0. Relação existe, mas não é linear.", "Worked example: the points form a clear arch; the line that best crosses them is almost horizontal, so r ≈ 0. A relationship exists, but it isn't linear.")],
            "regra": P("Sem correlação linear não quer dizer sem relação: olhe o gráfico antes do número.", "No linear correlation doesn't mean no relationship: look at the chart before the number."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Numa turma, horas de estudo × nota de 20 alunos tem r = 0,75. Um aluno novo entra nos dados com **0 horas de estudo e nota 10** (ele já sabia o conteúdo). Com ele, r cai para 0,35.",
                       "In a class, study hours × grade for 20 students has r = 0.75. A new student enters the data with **0 study hours and a grade of 10** (they already knew the material). With them, r drops to 0.35.")],
        "resposta": {"tipo": "escolha", "pergunta": P("Como relatar?", "How should it be reported?"), "opcoes": [
            op("Estudar ajuda pouco, já que r caiu para 0,35", "Studying barely helps, since r dropped to 0.35", False, "Um único ponto mudou o r. Concluir algo geral a partir disso é exatamente a armadilha.", "A single point changed r. Drawing a general conclusion from that is exactly the trap."),
            op("Mostrar o gráfico, explicar o ponto atípico e informar r com e sem ele (ou o ρ de Spearman)", "Show the chart, explain the outlier and report r with and without it (or Spearman's ρ)", True, "Isso. Transparência: o leitor vê a relação e o caso especial.", "Right. Transparency: the reader sees the relationship and the special case."),
            op("Apagar o aluno sem avisar, porque ele atrapalha", "Delete the student without saying, because they get in the way", False, "Ele é um dado verdadeiro. Apagar sem dizer esconde informação.", "They're real data. Deleting without saying hides information.")]},
        "pistas": [P("O aluno novo é erro de anotação ou um caso real?", "Is the new student a recording error or a real case?"),
                   P("Lembre do ponto laranja: um só pode mudar muito o r.", "Remember the orange point: one alone can change r a lot."),
                   P("Exemplo resolvido: o caso é real, então fica. Relate: “r = 0,75 sem o aluno que já sabia o conteúdo; 0,35 com ele”, junto com o gráfico.", "Worked example: the case is real, so it stays. Report: “r = 0.75 without the student who already knew the material; 0.35 with them”, alongside the chart.")],
        "regra": P("Ponto atípico real fica nos dados: mostre o gráfico e relate o resultado com e sem ele.", "A genuine outlier stays in the data: show the chart and report the result with and without it."),
    },
    "revisao": [{"quem": "tilia", "pergunta": P("Uma nuvem desce da esquerda para a direita, com os pontos bem colados numa reta. Qual valor de r combina?", "A cloud falls from left to right, with points hugging a line. Which r fits?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("r ≈ −0,95", "r ≈ −0.95", True, "Isso: negativo (desce) e forte (colado na reta).", "Right: negative (falling) and strong (hugging the line)."),
                     op("r ≈ 0,95", "r ≈ 0.95", False, "A força está certa, mas desce: o sinal é negativo.", "The strength is right, but it falls: the sign is negative."),
                     op("r ≈ −0,2", "r ≈ −0.2", False, "−0,2 seria uma nuvem bem espalhada.", "−0.2 would be a very scattered cloud.")]}}],
    "diario": P("Gráfico primeiro, número depois. r vai de −1 a +1: o sinal dá a direção, o tamanho dá o alinhamento numa reta. Um ponto pode mudar muito o r (o ρ de Spearman resiste mais). r perto de 0 não é ausência de relação: pode ser curva.",
                "Chart first, number second. r goes from −1 to +1: the sign gives direction, the size gives straight-line alignment. One point can change r a lot (Spearman's ρ resists more). r near 0 isn't absence of a relationship: it may be curved."),
}

SEMANAS = [[12, 18, 0], [22, 11, 0], [16, 18, 0], [20, 19, 0], [23, 10, 0], [24, 9, 0], [31, 16, 0], [13, 17, 0], [12, 12, 0], [27, 16, 0], [22, 17, 0], [20, 15, 0], [25, 11, 0], [12, 19, 0],
           [47, 41, 1], [71, 34, 1], [38, 38, 1], [42, 30, 1], [75, 28, 1], [57, 40, 1], [39, 41, 1], [55, 35, 1], [76, 39, 1], [62, 39, 1], [65, 34, 1], [74, 35, 1], [46, 42, 1], [61, 29, 1]]

chuva = {
    "id": "chuva-e-avistamentos", "mundo": "04", "quem": "atlas",
    "titulo": P("Chuva e avistamentos", "Rain and sightings"),
    "seo": {"slug": "correlacao-nao-e-causalidade", "titulo": P("Correlação não é causalidade: tabela de contingência e variável de confusão (aula grátis)", "Correlation is not causation: contingency tables and confounding variables (free lesson)"),
            "descricao": P("Leia tabelas de contingência com frequências condicionais, descubra uma variável de confusão separando os dados por grupo e aprenda o que seria preciso para afirmar causa.",
                           "Read contingency tables with conditional frequencies, uncover a confounding variable by splitting data into groups and learn what it would take to claim causation.")},
    "abertura": P("Missão de domínio do Mundo 04. Atlas tem uma manchete pronta para o boletim do conselho: **“A chuva atrai os tentilhões”**. Antes de publicar, ele pede que você investigue os registros. Sem afirmar mais do que os dados permitem.",
                  "World 04's mastery mission. Atlas has a headline ready for the council newsletter: **“Rain attracts finches”**. Before publishing, he asks you to investigate the records. Without claiming more than the data allow."),
    "licao": {
        "ideia": [P("Para duas variáveis qualitativas, usamos uma **tabela de contingência**: as contagens de cada combinação. Para comparar grupos de tamanhos diferentes, olhe a **frequência condicional**: a porcentagem **dentro de cada linha**.",
                    "For two qualitative variables, we use a **contingency table**: the counts for each combination. To compare groups of different sizes, look at the **conditional frequency**: the percentage **within each row**."),
                  P("E lembre: **associação não é causa**. Uma **variável de confusão** mexe nas duas ao mesmo tempo e cria uma associação que não é efeito de uma sobre a outra. Separar os dados pela variável suspeita é um jeito de desconfiar com método.",
                    "And remember: **association is not causation**. A **confounding variable** moves both at once and creates an association that isn't one causing the other. Splitting the data by the suspect variable is a methodical way to be suspicious.")],
        "termos": [
            termo("Tabela de contingência", "Contingency table", "Tabela que cruza duas variáveis qualitativas e mostra quantas unidades caem em cada combinação.", "A table crossing two qualitative variables and showing how many units fall in each combination.",
                  "Fumante (sim/não) × teve tosse (sim/não).", "Smoker (yes/no) × had a cough (yes/no).", "Manhã com chuva (sim/não) × avistou tentilhão (sim/não).", "Rainy morning (yes/no) × saw a finch (yes/no)."),
            termo("Frequência condicional", "Conditional frequency", "A porcentagem dentro de um grupo: “das manhãs com chuva, quantas % tiveram avistamento?”.", "The percentage within a group: “of the rainy mornings, what % had a sighting?”.",
                  "De 200 mulheres, 30% preferem chá; de 50 homens, 40%.", "Of 200 women, 30% prefer tea; of 50 men, 40%.", "18 de 30 manhãs chuvosas = 60%.", "18 of 30 rainy mornings = 60%."),
            termo("Associação", "Association", "Quando conhecer uma variável ajuda a prever a outra. Pode ou não haver causa por trás.", "When knowing one variable helps predict the other. There may or may not be a cause behind it.",
                  "Venda de guarda-chuvas e de capas de chuva sobem juntas.", "Umbrella and raincoat sales rise together.", "Semanas mais chuvosas tiveram mais avistamentos.", "Rainier weeks had more sightings."),
            termo("Variável de confusão", "Confounding variable", "Uma terceira variável que influencia as duas que estamos olhando e cria (ou esconde) uma associação.", "A third variable that influences the two we're looking at and creates (or hides) an association.",
                  "Sorvete × afogamentos: o verão aumenta os dois.", "Ice cream × drownings: summer increases both.", "A estação do ano: na primavera chove mais e as aves estão em reprodução.", "The season: in spring it rains more and birds are breeding."),
            termo("Causalidade", "Causation", "Quando mudar uma variável muda a outra. Para afirmar, é preciso comparar situações parecidas em tudo menos na causa (de preferência num experimento).", "When changing one variable changes the other. To claim it, you need to compare situations alike in everything but the cause (preferably in an experiment).",
                  "Testar um remédio sorteando quem recebe remédio ou placebo.", "Testing a drug by randomly assigning drug or placebo.", "Comparar semanas da mesma estação, com e sem chuva.", "Comparing weeks in the same season, with and without rain."),
        ],
        "exemplo": {
            "contexto": P("Nas cidades de praia, as semanas com mais **venda de sorvete** também têm mais **afogamentos**. Sorvete causa afogamento?", "In beach towns, weeks with more **ice cream sales** also have more **drownings**. Does ice cream cause drowning?"),
            "passos": [P("A associação é real: os dois sobem juntos.", "The association is real: both rise together."),
                       P("Mas há uma terceira variável: o **calor**. Calor → mais sorvete; calor → mais gente no mar → mais afogamentos.", "But there's a third variable: **heat**. Heat → more ice cream; heat → more people in the sea → more drownings."),
                       P("Comparando só semanas com a mesma temperatura, a associação some. O calor era a variável de confusão.", "Comparing only weeks with the same temperature, the association disappears. Heat was the confounding variable.")],
            "conclusao": P("Diante de “X está associado a Y”, pergunte: o que poderia mexer nos dois ao mesmo tempo?", "Faced with “X is associated with Y”, ask: what could be moving both at once?"),
        },
        "confira": {
            "pergunta": P("Cidades com mais bombeiros têm mais incêndios. Então os bombeiros causam incêndios?", "Towns with more firefighters have more fires. So do firefighters cause fires?"),
            "opcoes": [op("Sim, a associação prova", "Yes, the association proves it", False, "Associação sozinha não prova causa.", "Association alone doesn't prove causation."),
                       op("Não: o tamanho da cidade aumenta as duas coisas", "No: the size of the town increases both", True, "Isso: cidade maior → mais prédios para pegar fogo e mais bombeiros. Variável de confusão.", "Right: bigger town → more buildings to catch fire and more firefighters. A confounding variable.")],
        },
    },
    "etapas": [
        {
            "quem": "bruma",
            "pergunta": [P("Separei 130 manhãs de registros: 30 com chuva e 100 sem chuva. Em cada uma, anotamos se alguém avistou um tentilhão.", "I pulled 130 mornings of records: 30 rainy and 100 dry. For each, we noted whether anyone saw a finch.")],
            "previsao": {"pergunta": P("Houve 35 manhãs secas com avistamento e só 18 chuvosas. Dá para concluir que se avista mais sem chuva?", "There were 35 dry mornings with a sighting and only 18 rainy ones. Can we conclude sightings are more common without rain?"),
                         "opcoes": [P("Sim: 35 é mais que 18", "Yes: 35 is more than 18"), P("Não: os grupos têm tamanhos diferentes, é preciso olhar as porcentagens", "No: the groups are different sizes, we need to look at percentages")], "certa": 1,
                         "explica": P("Houve muito mais manhãs secas (100) que chuvosas (30). Contagens de grupos de tamanhos diferentes não se comparam direto.", "There were many more dry mornings (100) than rainy ones (30). Counts from groups of different sizes can't be compared directly.")},
            "bancada": {"tipo": "contingencia", "titulo": P("Manhãs × avistamentos", "Mornings × sightings"), "legenda": P("Manhãs de registro", "Recorded mornings"),
                        "linhas": [P("Com chuva", "Rainy"), P("Sem chuva", "Dry")], "colunas": [P("Avistou", "Sighting"), P("Não avistou", "No sighting")],
                        "contagens": [[18, 12], [35, 65]], "meta": {"tipo": "percentual"},
                        "instrucao": P("Troque as contagens pelas porcentagens dentro de cada linha.", "Switch the counts to percentages within each row.")},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("Olhando as porcentagens, em que manhãs a **proporção** de avistamentos foi maior?", "Looking at the percentages, which mornings had the larger **proportion** of sightings?"), "opcoes": [
                op("Nas manhãs com chuva (60%)", "Rainy mornings (60%)", True, "Isso: 18 de 30 = 60%, contra 35 de 100 = 35%. Há associação entre chuva e avistamento. Mas associação não é causa…", "Right: 18 of 30 = 60%, against 35 of 100 = 35%. There's an association between rain and sightings. But association isn't causation…"),
                op("Nas manhãs sem chuva (35%)", "Dry mornings (35%)", False, "35% é menor que 60%. A contagem maior (35) enganou porque o grupo era maior.", "35% is less than 60%. The bigger count (35) misled because the group was bigger."),
                op("Iguais", "Equal", False, "Compare 60% e 35%.", "Compare 60% and 35%.")]},
            "pistas": [P("Clique em “Mostrar % de cada linha”.", "Click “Show % within each row”."),
                       P("Compare a porcentagem de “Avistou” nas duas linhas.", "Compare the “Sighting” percentage in the two rows."),
                       P("Exemplo resolvido: com chuva, 18 ÷ 30 = 60%; sem chuva, 35 ÷ 100 = 35%. Proporção maior com chuva.", "Worked example: rainy, 18 ÷ 30 = 60%; dry, 35 ÷ 100 = 35%. Larger proportion when rainy.")],
            "regra": P("Grupos de tamanhos diferentes se comparam pela porcentagem dentro de cada grupo, não pela contagem.", "Groups of different sizes are compared by the percentage within each group, not by the count."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Viu? Também nas 28 semanas do ano: **quanto mais chuva, mais avistamentos** (r ≈ 0,76). Posso publicar “a chuva atrai os tentilhões”?", "See? Across the year's 28 weeks too: **the more rain, the more sightings** (r ≈ 0.76). Can I publish “rain attracts finches”?"),
                         P("Tília lembra que a primavera é chuvosa **e** é a época de reprodução, quando as aves ficam mais ativas e cantam mais.", "Tília points out that spring is rainy **and** it's breeding season, when birds are more active and sing more.")],
            "previsao": {"pergunta": P("Se separarmos as semanas por estação (inverno e primavera), a relação chuva × avistamentos vai…", "If we split the weeks by season (winter and spring), the rain × sightings relationship will…"),
                         "opcoes": [P("continuar forte dentro de cada estação", "stay strong within each season"), P("ficar fraca, ou até se inverter, dentro de cada estação", "become weak, or even reverse, within each season"), P("ficar ainda mais forte", "become even stronger")], "certa": 1,
                         "explica": P("Se a estação explica tanto a chuva quanto as aves, dentro de uma mesma estação a chuva quase não ajuda a prever avistamentos.", "If the season explains both rain and birds, within a single season rain barely helps predict sightings.")},
            "bancada": {"tipo": "grupos", "titulo": P("Semanas do ano", "Weeks of the year"), "pontos": SEMANAS, "grupos": [P("inverno", "winter"), P("primavera", "spring")],
                        "xr": [0, 85], "yr": [0, 45], "eixoX": P("chuva na semana (mm)", "rain in the week (mm)"), "eixoY": P("avistamentos na semana", "sightings in the week"),
                        "botao": P("Separar por estação", "Split by season"), "instrucao": P("Separe as semanas por estação e compare o r de cada grupo com o r de todos juntos.", "Split the weeks by season and compare each group's r with the r for all together.")},
            "esperarMeta": True,
            "resposta": {"tipo": "escolha", "pergunta": P("Qual a explicação mais provável para a associação?", "What's the most likely explanation for the association?"), "opcoes": [
                op("A chuva atrai os tentilhões", "Rain attracts finches", False, "Dentro de cada estação, mais chuva não traz mais aves (o r fica até negativo).", "Within each season, more rain doesn't bring more birds (r even turns negative)."),
                op("A estação mexe nas duas: a primavera tem mais chuva e é a época de reprodução", "The season moves both: spring has more rain and is breeding season", True, "Isso: a estação é a variável de confusão. Juntando as estações, aparece uma associação que não é efeito da chuva.", "Right: the season is the confounding variable. Pooling the seasons produces an association that isn't an effect of rain."),
                op("Os tentilhões trazem a chuva", "Finches bring the rain", False, "Inverter a seta não resolve: a terceira variável explica melhor.", "Reversing the arrow doesn't help: the third variable explains it better.")]},
            "pistas": [P("Clique em “Separar por estação” e olhe as cores e as retas de cada grupo.", "Click “Split by season” and look at the colours and each group's line."),
                       P("Compare o r de todos juntos com o r só do inverno e só da primavera.", "Compare the r for all together with the r for winter only and spring only."),
                       P("Exemplo resolvido: juntos, r ≈ 0,76; só inverno, r ≈ −0,37; só primavera, r ≈ −0,38. A associação vinha da diferença entre as estações.", "Worked example: together, r ≈ 0.76; winter only, r ≈ −0.37; spring only, r ≈ −0.38. The association came from the difference between seasons.")],
            "regra": P("Antes de falar em causa, procure a variável de confusão: separe os dados por ela e veja se a associação se mantém.", "Before talking about cause, look for the confounder: split the data by it and see whether the association holds."),
        },
        {
            "quem": "atlas",
            "pergunta": [P("Tudo bem, não publico a manchete. Mas e se eu quisesse mesmo saber se a chuva **causa** mais avistamentos?", "All right, I won't publish the headline. But what if I really wanted to know whether rain **causes** more sightings?")],
            "resposta": {"tipo": "escolha", "pergunta": P("O que seria preciso?", "What would it take?"), "opcoes": [
                op("Uma correlação ainda maior", "An even bigger correlation", False, "Correlação maior continua sendo associação. A estação pode estar por trás de qualquer valor de r.", "A bigger correlation is still association. The season could be behind any value of r."),
                op("Comparar semanas parecidas em tudo menos na chuva (mesma estação, mesmo horário, mesmos locais), e mesmo assim falar com cautela", "Compare weeks alike in everything but rain (same season, same time, same places), and still speak cautiously", True, "Isso. Como não dá para sortear a chuva, o melhor é comparar situações parecidas e dizer as limitações.", "Right. Since you can't randomise rain, the best is to compare similar situations and state the limitations."),
                op("Juntar mais anos de dados do mesmo jeito", "Pool more years of data the same way", False, "Mais dados do mesmo jeito repetem a mesma confusão entre estação e chuva.", "More data the same way repeats the same tangle of season and rain.")]},
            "pistas": [P("O problema foi a estação misturada com a chuva. Como separar uma da outra?", "The problem was season mixed up with rain. How do you separate them?"),
                       P("Num experimento de verdade, sortearíamos quem recebe a “causa”. Dá para sortear a chuva?", "In a real experiment, we'd randomly assign who gets the “cause”. Can you randomise rain?"),
                       P("Exemplo resolvido: comparar só semanas de primavera, nos mesmos locais e horários, com e sem chuva. Se ainda houver diferença, a evidência fica mais forte (mas outras variáveis podem existir).", "Worked example: compare only spring weeks, in the same places and times, with and without rain. If a difference remains, the evidence gets stronger (but other variables may exist).")],
            "regra": P("Para falar em causa: comparar situações parecidas em tudo menos na causa (de preferência sorteando). Sem isso, diga “associado a”.", "To talk about cause: compare situations alike in all but the cause (preferably randomised). Without that, say “associated with”."),
        },
    ],
    "transferencia": {
        "quem": "atlas",
        "pergunta": [P("Num hospital, os pacientes que tomaram o remédio X tiveram **mais complicações** que os que não tomaram. Um médico lembra que o remédio X costuma ser dado aos casos **mais graves**.",
                       "At a hospital, patients who took drug X had **more complications** than those who didn't. A doctor points out that drug X is usually given to the **most serious** cases.")],
        "dados": {"legenda": P("Pacientes (dados ilustrativos)", "Patients (illustrative data)"),
                  "colunas": [P("grupo", "group"), P("pacientes", "patients"), P("com complicação", "with complication"), P("% com complicação", "% with complication")],
                  "linhas": [[P("tomou X", "took X"), 80, 24, "30%"], [P("não tomou", "didn't take"), 120, 18, "15%"]]},
        "resposta": {"tipo": "escolha", "pergunta": P("Qual a conclusão mais responsável?", "What's the most responsible conclusion?"), "opcoes": [
            op("O remédio X causa complicações: 30% contra 15%", "Drug X causes complications: 30% against 15%", False, "A diferença existe, mas os grupos não são comparáveis: quem toma X já estava mais grave.", "The difference exists, but the groups aren't comparable: those taking X were already more serious."),
            op("A gravidade pode ser a variável de confusão; é preciso comparar pacientes de gravidade parecida (ou fazer um estudo com sorteio)", "Severity may be the confounder; you need to compare patients of similar severity (or run a randomised study)", True, "Isso. Gravidade → mais remédio X e gravidade → mais complicações.", "Right. Severity → more drug X and severity → more complications."),
            op("O remédio X protege, porque os graves sobreviveram", "Drug X protects, because the serious cases survived", False, "Os dados não dizem isso. Sem comparar gravidades parecidas, não dá para afirmar efeito em nenhuma direção.", "The data don't say that. Without comparing similar severities, you can't claim an effect either way.")]},
        "pistas": [P("Os dois grupos eram parecidos antes de tomar (ou não) o remédio?", "Were the two groups alike before taking (or not taking) the drug?"),
                   P("Que terceira variável mexeria no remédio e nas complicações ao mesmo tempo?", "Which third variable would move both the drug and complications at once?"),
                   P("Exemplo resolvido: graves recebem mais X e têm mais complicações. Comparando só pacientes de gravidade parecida, a diferença pode sumir. Conclusão: associação, não causa (ainda).", "Worked example: serious cases get more X and have more complications. Comparing only patients of similar severity, the difference may vanish. Conclusion: association, not causation (yet).")],
        "regra": P("Grupos que não eram comparáveis antes não provam efeito depois. Procure a variável de confusão.", "Groups that weren't comparable before don't prove an effect afterwards. Look for the confounder."),
    },
    "revisao": [{"quem": "atlas", "pergunta": P("De 40 alunos que tomam café da manhã, 30 passaram (75%). De 10 que não tomam, 6 passaram (60%). Qual a comparação correta?", "Of 40 students who eat breakfast, 30 passed (75%). Of 10 who don't, 6 passed (60%). What's the right comparison?"),
                 "resposta": {"tipo": "escolha", "opcoes": [
                     op("30 contra 6: café da manhã quintuplica a aprovação", "30 against 6: breakfast quintuples passing", False, "Os grupos têm tamanhos diferentes; compare porcentagens. E mesmo assim seria associação.", "The groups are different sizes; compare percentages. And even then it'd be association."),
                     op("75% contra 60%: há associação, mas não dá para dizer que o café causa a aprovação", "75% against 60%: there's an association, but you can't say breakfast causes passing", True, "Isso: frequência condicional, e cuidado com causa (rotina da família pode mexer nas duas).", "Right: conditional frequency, and caution about cause (family routine could move both).")]}}],
    "diario": P("Grupos de tamanhos diferentes: compare porcentagens dentro de cada grupo. Associação não é causa: procure a variável de confusão e separe os dados por ela. Para falar em causa, compare situações parecidas em tudo menos na causa (de preferência sorteando); sem isso, diga “associado a”.",
                "Groups of different sizes: compare percentages within each group. Association isn't causation: look for the confounder and split the data by it. To talk about cause, compare situations alike in all but the cause (preferably randomised); without that, say “associated with”."),
}

MUNDOS = [
    {"numero": "01", "nome": "Field Notes", "tema": P("Perguntas, variáveis e dados ausentes", "Questions, variables and missing data"),
     "resumo": P("Organizar os registros da reserva: o que é cada linha, o que cada coluna mede e sobre quem queremos concluir.", "Organise the reserve's records: what each row is, what each column measures and who we want to conclude about."),
     "missoes": ["fichas-da-bruma", "a-pergunta-certa"]},
    {"numero": "02", "nome": "Survey", "tema": P("Amostragem e viés", "Sampling and bias"),
     "resumo": P("Planejar um levantamento que represente os habitats, sem confundir quantidade com representatividade.", "Plan a survey that represents the habitats, without confusing quantity with representativeness."),
     "missoes": ["censo-ou-amostra", "mil-respostas"]},
    {"numero": "03", "nome": "Shape", "tema": P("Centro, dispersão e boxplots", "Centre, spread and boxplots"),
     "resumo": P("Comparar distribuições justificando a medida de centro e a de dispersão.", "Compare distributions, justifying the measure of centre and of spread."),
     "missoes": ["o-centro-que-engana", "duas-estacoes"]},
    {"numero": "04", "nome": "Relations", "tema": P("Associação, correlação e confundimento", "Association, correlation and confounding"),
     "resumo": P("Investigar a associação entre chuva e avistamentos sem afirmar causalidade.", "Investigate the association between rain and sightings without claiming causation."),
     "missoes": ["adivinhe-a-correlacao", "chuva-e-avistamentos"]},
]
MISSOES = [fichas, pergunta, censo, mil, centro, estacoes, correl, chuva]

from missoes_ato2 import MUNDOS_ATO2, MISSOES_ATO2  # noqa: E402

from missoes_ato3 import MUNDOS_ATO3, MISSOES_ATO3  # noqa: E402
from missoes_ato4 import MUNDOS_ATO4, MISSOES_ATO4  # noqa: E402
from projeto_final import PROJETO  # noqa: E402

MUNDOS += MUNDOS_ATO2 + MUNDOS_ATO3 + MUNDOS_ATO4
MISSOES += MISSOES_ATO2 + MISSOES_ATO3 + MISSOES_ATO4


# Os 16 mundos do GDD, para o mapa do jogo mostrar a jornada inteira (05 a 16 aparecem travados, "em breve").
# Vêm da mesma fonte da ementa (ferramentas/conteudo.py).
sys.path.insert(0, str(RAIZ / "ferramentas"))
from conteudo import ATOS as _ATOS  # noqa: E402

ATOS = [{"no": P(*a["no"]), "nome": a["nome"], "sub": P(*a["sub"]),
         "mundos": [m[0] for m in a["mundos"]]} for a in _ATOS]
FUTUROS = [{"numero": m[0], "nome": m[1], "tema": P(*m[2])}
           for a in _ATOS for m in a["mundos"] if m[0] not in {x["numero"] for x in MUNDOS}]


def arquivos():
    out = {DEST / "mundos.json": {"versao": 1, "mundos": MUNDOS, "atos": ATOS, "futuros": FUTUROS}}
    for m in MISSOES:
        out[DEST / "missoes" / f"{m['id']}.json"] = m
    out[DEST / "projeto.json"] = PROJETO
    return {p: json.dumps(d, ensure_ascii=False, indent=1) + "\n" for p, d in out.items()}


def main():
    conferir = "--conferir" in sys.argv
    ruins = []
    for p, txt in arquivos().items():
        if conferir:
            if not p.exists() or p.read_text(encoding="utf-8") != txt:
                ruins.append(str(p.relative_to(RAIZ)))
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(txt, encoding="utf-8")
    esquema = (RAIZ / "supabase" / "esquema.sql").read_text(encoding="utf-8")
    # o projeto final aprovado entra em dados.missoes como mais um item concluído: mínimo = missões + 1
    if f"'missoes', 'concluida', {len(MISSOES) + 1})" not in esquema:
        ruins.append(f"supabase/esquema.sql (o mínimo do certificado deve ser {len(MISSOES) + 1}: as missões e o projeto final)")
    if conferir:
        if ruins:
            print("Conteúdo desatualizado (rode python3 ferramentas/gerar_missoes.py):", *ruins, sep="\n  ")
            sys.exit(1)
        print("conteúdo do jogo em dia")
    else:
        print(f"{len(MISSOES)} missões gravadas em conteudo/")


if __name__ == "__main__":
    main()
