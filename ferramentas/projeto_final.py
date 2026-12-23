"""Finch.stat · Projeto final “O estado da Reserva Avelã” (GDD: rubrica de 100 pontos, aprovação com 80 e sem erro crítico).

Importado por ferramentas/gerar_missoes.py, que grava conteudo/projeto.json.
Cada pergunta vale pontos de um critério da rubrica. Opções marcadas como "critico" são os erros que o GDD
reprova mesmo com nota alta: afirmar causa sem desenho que a sustente e ler o valor-p como P(H0).
"""
import math

from textos import P, op

ID = "projeto-final"
MINIMO = 80

# Dados do dossiê (fictícios, coerentes com o Mundo 14: 24 parcelas, sorteio em blocos por habitat)
MEDIA_T, MEDIA_C, N_T, N_C = 14.2, 12.0, 11, 11
DIF, EP = round(MEDIA_T - MEDIA_C, 1), 0.8
T_20 = 2.086  # t de Student com 20 graus de liberdade (11 + 11 − 2), 95%
LO, HI = DIF - T_20 * EP, DIF + T_20 * EP


def v(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


CRITERIOS = [
    {"id": "desenho", "pontos": 20, "nome": P("Pergunta e desenho", "Question and design"), "desc": P("População, variável, estimando e método de coleta definidos.", "Population, variable, estimand and collection method defined.")},
    {"id": "exploracao", "pontos": 20, "nome": P("Exploração e qualidade", "Exploration and quality"), "desc": P("Resumos adequados, dados faltantes e vieses discutidos.", "Suitable summaries, missing data and biases discussed.")},
    {"id": "inferencia", "pontos": 25, "nome": P("Inferência e método", "Inference and method"), "desc": P("Método compatível, hipóteses verificadas, incerteza quantificada.", "Compatible method, assumptions checked, uncertainty quantified.")},
    {"id": "interpretacao", "pontos": 25, "nome": P("Interpretação", "Interpretation"), "desc": P("Efeito, relevância, limites e causalidade tratados corretamente.", "Effect, relevance, limits and causation handled correctly.")},
    {"id": "comunicacao", "pontos": 10, "nome": P("Comunicação", "Communication"), "desc": P("Conclusão clara, reproduzível e proporcional à evidência.", "A clear, reproducible conclusion proportional to the evidence.")},
]


def critico(pt, en, fb_pt, fb_en):
    o = op(pt, en, False, fb_pt, fb_en)
    o["critico"] = True
    return o


PERGUNTAS = [
    # ---------------- Pergunta e desenho (20)
    {"id": "unidade", "criterio": "desenho", "pontos": 10,
     "pergunta": P("No experimento do manejo, qual é a unidade experimental e qual o n de cada grupo antes das perdas?", "In the management experiment, what is the experimental unit and what is each group's n before the losses?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("A parcela; 12 com manejo e 12 controle", "The plot; 12 with management and 12 control", True, "Isso: o sorteio foi por parcela.", "Right: the draw was by plot."),
         op("A contagem; 36 com manejo e 36 controle", "The count; 36 with management and 36 control", False, "As 3 contagens da mesma parcela são medições repetidas: contar 36 é pseudorreplicação.", "The 3 counts in the same plot are repeated measurements: counting 36 is pseudoreplication."),
         op("A ave; centenas em cada grupo", "The bird; hundreds in each group", False, "As aves não foram sorteadas; quem recebeu o manejo foi a parcela.", "The birds weren't randomized; the plot got the treatment.")]}},
    {"id": "estimando", "criterio": "desenho", "pontos": 10,
     "pergunta": P("Qual é o estimando, isto é, o número que o estudo quer conhecer?", "What is the estimand, that is, the number the study wants to know?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("A diferença média de espécies por parcela (manejo − controle) nas parcelas da reserva", "The mean difference in species per plot (management − control) in the reserve's plots", True, "Isso: população (parcelas da reserva), variável (espécies) e comparação (manejo − controle).", "Right: population (the reserve's plots), variable (species) and comparison (management − control)."),
         op("Se o valor-p fica abaixo de 0,05", "Whether the p-value is below 0.05", False, "O valor-p é uma ferramenta, não o que se quer conhecer.", "The p-value is a tool, not what we want to know."),
         op("O número total de aves da reserva", "The reserve's total number of birds", False, "O estudo compara grupos de parcelas; não é um censo de aves.", "The study compares groups of plots; it isn't a bird census.")]}},
    # ---------------- Exploração e qualidade (20)
    {"id": "grafico", "criterio": "exploracao", "pontos": 10,
     "pergunta": P("Antes de qualquer teste, que resumo mostra melhor os dados das 22 parcelas?", "Before any test, which summary best shows the data from the 22 plots?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("Os pontos de cada parcela (ou boxplots) por grupo, separados por habitat", "Each plot's points (or boxplots) by group, split by habitat", True, "Isso: mostra centro, dispersão, valores atípicos e o bloco.", "Right: it shows centre, spread, outliers and the block."),
         op("Só as duas médias num gráfico de barras", "Just the two means in a bar chart", False, "Duas barras escondem a dispersão e os valores atípicos.", "Two bars hide the spread and the outliers."),
         op("Um gráfico de pizza com o total de espécies", "A pie chart with the total number of species", False, "Pizza mostra partes de um todo, não a comparação entre grupos.", "A pie shows parts of a whole, not the comparison between groups.")]}},
    {"id": "faltantes", "criterio": "exploracao", "pontos": 10,
     "pergunta": P("Duas parcelas do campo (uma de cada grupo) perderam as contagens porque a estrada alagou no dia marcado. O que fazer?", "Two field plots (one from each group) lost their counts because the road flooded on the scheduled day. What should you do?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("Relatar a perda; como foi por um motivo sem relação com o manejo nem com as aves, analisar as 22 custa precisão, não traz viés", "Report the loss; since it happened for a reason unrelated to the management or the birds, analysing the 22 costs precision, not bias", True, "Isso: falta ao acaso, relatada com transparência.", "Right: missing at random, reported transparently."),
         op("Não mencionar: são só duas", "Don't mention it: it's only two", False, "Toda perda de dados entra no relatório, mesmo pequena.", "Every data loss goes in the report, however small."),
         op("Repetir as contagens das parcelas que deram mais aves para completar", "Repeat counts on the plots with the most birds to fill the gap", False, "Isso inventaria dados e escolheria justamente as parcelas boas: viés.", "That would invent data and pick precisely the good plots: bias.")]}},
    # ---------------- Inferência e método (25)
    {"id": "metodo", "criterio": "inferencia", "pontos": 10,
     "pergunta": P("Qual análise combina com o desenho?", "Which analysis matches the design?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("Comparar a média por parcela entre os grupos, com intervalo de confiança (t), levando em conta o habitat", "Compare the per-plot mean between groups, with a confidence interval (t), taking habitat into account", True, "Isso: unidade certa (parcela), incerteza quantificada e bloco respeitado.", "Right: the right unit (plot), quantified uncertainty and the block respected."),
         op("Um teste com as 66 contagens como se fossem independentes", "A test with the 66 counts as if they were independent", False, "Pseudorreplicação: as contagens da mesma parcela não são independentes.", "Pseudoreplication: counts in the same plot aren't independent."),
         op("Qui-quadrado com o número de espécies", "Chi-square with the number of species", False, "O desfecho é uma média numérica por parcela, não uma tabela de contagens por categoria.", "The outcome is a numeric mean per plot, not a table of counts by category.")]}},
    {"id": "intervalo", "criterio": "inferencia", "pontos": 15,
     "pergunta": P(f"Diferença observada: {v(DIF, 1)} espécies; erro padrão da diferença: {v(EP, 1)}; multiplicador t com 20 graus de liberdade: {v(T_20, 3)}. Qual é o **limite de baixo** do intervalo de 95%?",
                   f"Observed difference: {DIF:.1f} species; standard error of the difference: {EP:.1f}; t multiplier with 20 degrees of freedom: {T_20:.3f}. What is the **lower limit** of the 95% interval?"),
     "resposta": {"tipo": "numero", "valor": round(LO, 2), "tol": 0.02, "casas": 2,
                  "erros": [{"valor": round(DIF - 1.96 * EP, 2), "fb": P("Você usou 1,96. Com 22 parcelas, use o t dado (2,086).", "You used 1.96. With 22 plots, use the given t (2.086).")},
                            {"valor": round(DIF - EP, 2), "fb": P("Faltou multiplicar o erro padrão pelo t.", "You forgot to multiply the standard error by t.")}]},
     "fb": P(f"{v(DIF, 1)} − {v(T_20, 3)} × {v(EP, 1)} ≈ {v(LO)}. O intervalo vai de {v(LO)} a {v(HI)} espécies.", f"{DIF:.1f} − {T_20:.3f} × {EP:.1f} ≈ {LO:.2f}. The interval runs from {LO:.2f} to {HI:.2f} species.")},
    # ---------------- Interpretação (25)
    {"id": "valorp", "criterio": "interpretacao", "pontos": 10,
     "pergunta": P("O teste deu p = 0,012. Qual leitura está correta?", "The test gave p = 0.012. Which reading is correct?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         critico("Há 1,2% de chance de o manejo não ter efeito", "There's a 1.2% chance the management has no effect", "O valor-p não é a probabilidade de H0. Ele supõe H0 verdadeira e mede quão raros seriam dados assim.", "The p-value isn't the probability of H0. It assumes H0 is true and measures how rare such data would be."),
         op("Se o manejo não tivesse efeito, uma diferença deste tamanho ou maior apareceria em cerca de 1,2% dos experimentos", "If the management had no effect, a difference this size or larger would show up in about 1.2% of experiments", True, "Isso: é a leitura correta do valor-p.", "Right: that's the correct reading of the p-value."),
         critico("Há 98,8% de chance de o manejo funcionar", "There's a 98.8% chance the management works", "1 − p não é a probabilidade de a hipótese ser verdadeira.", "1 − p isn't the probability that the hypothesis is true.")]}},
    {"id": "causa", "criterio": "interpretacao", "pontos": 15,
     "pergunta": P("Fora do experimento, nas 40 áreas da reserva, as que já tinham capim baixo têm mais espécies de aves. Um conselheiro quer citar isso como “prova extra de que o capim baixo causa mais aves”. Como você responde?",
                   "Outside the experiment, in the reserve's 40 areas, those that already had short grass have more bird species. A councillor wants to cite this as “extra proof that short grass causes more birds”. How do you answer?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         critico("Concordo: as duas coisas juntas provam a causa", "I agree: both things together prove the cause", "Os dados das 40 áreas são observacionais. Quem tem capim baixo pode diferir em solo, água, trilhas… A conclusão causal vem só do experimento sorteado.", "The 40-area data are observational. Areas with short grass may differ in soil, water, trails… The causal conclusion comes only from the randomized experiment."),
         op("É uma associação observacional, sujeita a confundimento; combina com o experimento, mas não é prova de causa. A causa vem do experimento sorteado", "It's an observational association, open to confounding; it fits with the experiment but isn't proof of cause. The cause comes from the randomized experiment", True, "Isso: cada evidência com o peso que o desenho permite.", "Right: each piece of evidence with the weight its design allows."),
         op("Isso mostra que o experimento estava errado", "This shows the experiment was wrong", False, "Os dois resultados apontam para o mesmo lado; nada aqui contradiz o experimento.", "Both results point the same way; nothing here contradicts the experiment.")]}},
    # ---------------- Comunicação (10)
    {"id": "conclusao", "criterio": "comunicacao", "pontos": 10,
     "pergunta": P("O mínimo relevante definido antes era 1 espécie a mais por parcela. Qual conclusão vai para o conselho?", "The minimum relevant effect set in advance was 1 more species per plot. Which conclusion goes to the council?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("“O manejo funciona (p = 0,012). Adotar em toda a reserva.”", "“The management works (p = 0.012). Adopt it across the reserve.”", False, "Esconde o tamanho do efeito, o intervalo, a relevância, as perdas e os limites.", "It hides the effect size, the interval, the relevance, the losses and the limits."),
         op(f"“Experimento sorteado em 24 parcelas (2 perdidas por enchente): +{v(DIF, 1)} espécies por parcela com o manejo (IC 95%: {v(LO)} a {v(HI)}). O efeito provavelmente existe, mas pode ficar abaixo do mínimo relevante de 1. Recomendamos adotar em parte das áreas e monitorar por mais uma temporada.”",
            f"“Randomized experiment on 24 plots (2 lost to flooding): +{DIF:.1f} species per plot with the management (95% CI: {LO:.2f} to {HI:.2f}). The effect probably exists, but may fall below the minimum relevant value of 1. We recommend adopting it in part of the areas and monitoring for one more season.”", True,
            "Isso: método, efeito com incerteza, relevância, limitações e próximo passo, numa decisão proporcional à evidência.", "Right: method, effect with uncertainty, relevance, limitations and next step, in a decision proportional to the evidence."),
         op("“Os resultados são inconclusivos e nada pode ser dito.”", "“The results are inconclusive and nothing can be said.”", False, "Dá para dizer bastante: há sinal de efeito e sabemos sua incerteza.", "Quite a lot can be said: there's a sign of an effect and we know its uncertainty.")]}},
]

assert sum(c["pontos"] for c in CRITERIOS) == 100
for c in CRITERIOS:
    assert sum(q["pontos"] for q in PERGUNTAS if q["criterio"] == c["id"]) == c["pontos"], c["id"]

PROJETO = {
    "id": ID, "minimo": MINIMO,
    "titulo": P("O estado da Reserva Avelã", "The state of Hazel Reserve"),
    "abertura": P("Você percorreu os 16 mundos. Agora o conselho quer uma recomendação que possa ser auditada: o novo manejo do capim aumenta a variedade de aves? Atlas entrega o dossiê do experimento e a rubrica com que o seu relatório será avaliado.",
                  "You've walked through all 16 worlds. Now the council wants a recommendation that can be audited: does the new grass management increase bird variety? Atlas hands over the experiment's dossier and the rubric your report will be marked against."),
    "dossie": [
        P("**Pergunta**: o novo manejo do capim aumenta o número de espécies de aves por parcela?", "**Question**: does the new grass management increase the number of bird species per plot?"),
        P("**Desenho**: 24 parcelas, 12 no bosque e 12 no campo. Em cada habitat, 6 sorteadas para o manejo e 6 para o controle (sorteio em blocos). Mínimo relevante combinado antes: **1 espécie** a mais por parcela.", "**Design**: 24 plots, 12 in the woods and 12 in the field. In each habitat, 6 randomly assigned to management and 6 to control (blocked randomization). Minimum relevant effect agreed in advance: **1 more species** per plot."),
        P("**Coleta**: 3 contagens de aves por parcela na temporada; o desfecho é a média de espécies por parcela. Duas parcelas do campo (uma de cada grupo) perderam as contagens porque a estrada alagou.", "**Collection**: 3 bird counts per plot over the season; the outcome is the mean number of species per plot. Two field plots (one from each group) lost their counts because the road flooded."),
        P(f"**Resultados**: manejo {v(MEDIA_T, 1)} espécies em média (n = {N_T}); controle {v(MEDIA_C, 1)} (n = {N_C}); diferença {v(DIF, 1)}, erro padrão {v(EP, 1)}, p = 0,012.", f"**Results**: management {MEDIA_T:.1f} species on average (n = {N_T}); control {MEDIA_C:.1f} (n = {N_C}); difference {DIF:.1f}, standard error {EP:.1f}, p = 0.012."),
    ],
    "criterios": CRITERIOS,
    "perguntas": PERGUNTAS,
    "criticos": P("Erros críticos reprovam mesmo com nota alta: afirmar causa sem um desenho que a sustente e ler o valor-p como a probabilidade de a hipótese nula ser verdadeira.",
                  "Critical errors fail the report even with a high score: claiming cause without a design to support it, and reading the p-value as the probability that the null hypothesis is true."),
}
