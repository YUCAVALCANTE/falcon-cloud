"""Falcon.cloud · Projeto final “O posto de saúde flutuante” (GDD: rubrica Compreensão 20, Aplicação 30,
Transferência 30, Justificativa 20; aprovação com 80 e sem erro crítico, que não é compensado por nota).

Importado por ferramentas/gerar_missoes.py, que grava conteudo/projeto.json.
Cada pergunta vale pontos de um critério. Opções marcadas como "critico" são os erros que reprovam mesmo
com nota alta: deixar um ponto único de falha no dado essencial, jogar a responsabilidade dos dados para o
provedor e tratar réplica como backup.
"""
from textos import P, op

ID = "projeto-final"
MINIMO = 80

PRECOS = {"app": 120, "lb": 40, "banco": 260, "replica": 260, "pitr": 40, "backup": 24}
TOTAL = 2 * PRECOS["app"] + PRECOS["lb"] + PRECOS["banco"] + PRECOS["replica"] + PRECOS["pitr"] + PRECOS["backup"]
TETO = 1000
DISP = round(0.9999 ** 3 * 100, 2)

CRITERIOS = [
    {"id": "compreensao", "pontos": 20, "nome": P("Compreensão", "Understanding"), "desc": P("Modelo de serviço e responsabilidades identificados corretamente.", "Service model and responsibilities correctly identified.")},
    {"id": "aplicacao", "pontos": 30, "nome": P("Aplicação", "Application"), "desc": P("Topologia resistente à queda de uma zona e disponibilidade calculada.", "A topology that survives a zone failure, with availability calculated.")},
    {"id": "transferencia", "pontos": 30, "nome": P("Transferência", "Transfer"), "desc": P("Escala, fila e recuperação adaptadas a uma situação nova.", "Scaling, queues and recovery adapted to a new situation.")},
    {"id": "justificativa", "pontos": 20, "nome": P("Justificativa", "Justification"), "desc": P("Orçamento conferido e decisão registrada com evidências.", "Budget checked and decision recorded with evidence.")},
]


def critico(pt, en, fb_pt, fb_en):
    o = op(pt, en, False, fb_pt, fb_en)
    o["critico"] = True
    return o


def num(x, casas=0):
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


PERGUNTAS = [
    # ---------------- Compreensão (20)
    {"id": "modelo", "criterio": "compreensao", "pontos": 10,
     "pergunta": P("O agendamento é um sistema escrito pela equipe do posto, que tem três pessoas e nenhuma cuida de servidores. Em que modelo ele deve rodar?", "The booking system was written by the clinic's team, which has three people and none of them looks after servers. Which model should it run on?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("PaaS: a equipe entrega o código e a plataforma cuida do sistema operacional e das atualizações", "PaaS: the team hands over the code and the platform looks after the operating system and updates", True, "Isso: código próprio, ambiente comum, equipe pequena.", "Right: own code, ordinary environment, small team."),
         op("IaaS: máquinas virtuais próprias, para a equipe ter controle de tudo e poder ajustar o servidor", "IaaS: their own virtual machines, so the team controls everything and can tune the server", False, "Três pessoas sem experiência em servidores teriam que manter sistema e atualizações.", "Three people with no server experience would have to maintain the system and updates."),
         op("SaaS: um sistema de agendamento pronto, sem código nenhum da equipe", "SaaS: a ready-made booking system, with no code from the team", False, "O sistema é da equipe; não existe um SaaS que seja ele.", "The system belongs to the team; there's no SaaS that is it.")]}},
    {"id": "responsabilidade", "criterio": "compreensao", "pontos": 10,
     "pergunta": P("Quem é responsável por decidir quem pode ver os dados dos pacientes?", "Who is responsible for deciding who can see patients' data?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         critico("O provedor da nuvem, que guarda os dados", "The cloud provider, which stores the data", "Responsabilidade compartilhada: dados e acessos são sempre do cliente, em qualquer modelo.", "Shared responsibility: data and access always belong to the customer, in any model."),
         op("A equipe do posto: dados e acessos são sempre do cliente", "The clinic's team: data and access always belong to the customer", True, "Isso: o provedor protege a infraestrutura; quem acessa os dados é decisão nossa.", "Right: the provider protects the infrastructure; who accesses the data is our decision."),
         op("Ninguém, se a rede for privada", "Nobody, if the network is private", False, "Rede privada não decide quem da equipe pode ver o quê.", "A private network doesn't decide who on the team may see what.")]}},
    # ---------------- Aplicação (30)
    {"id": "topologia", "criterio": "aplicacao", "pontos": 15,
     "pergunta": P("Qual topologia atende o SLO de 99,9% resistindo à queda de qualquer zona?", "Which topology meets the 99.9% SLO by surviving any zone failure?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("Duas instâncias em zonas diferentes, balanceador regional, banco com réplica em outra zona e failover", "Two instances in different zones, a regional load balancer, a database with a replica in another zone and failover", True, "Isso: nenhuma peça mora numa zona só.", "Right: no piece lives in a single zone."),
         critico("Duas instâncias em zonas diferentes e o banco numa zona só, com backup diário", "Two instances in different zones and the database in a single zone, with a daily backup", "O banco é um ponto único de falha: a zona dele cai e o agendamento para por horas.", "The database is a single point of failure: its zone goes down and booking stops for hours."),
         op("Quatro instâncias na mesma zona, para ter folga", "Four instances in the same zone, for headroom", False, "Folga não protege contra a zona cair: as quatro caem juntas.", "Headroom doesn't protect against the zone failing: all four fall together.")]}},
    {"id": "disponibilidade", "criterio": "aplicacao", "pontos": 15,
     "pergunta": P("Em série: balanceador regional (99,99%), par de instâncias (99,99%) e banco com réplica (99,99%). Qual é a disponibilidade total, em %, com duas casas?", "In series: regional load balancer (99.99%), pair of instances (99.99%) and database with replica (99.99%). What's the total availability, in %, to two decimal places?"),
     "resposta": {"tipo": "numero", "valor": DISP, "tol": 0.01, "casas": 2, "unidade": "%",
                  "erros": [{"valor": 99.99, "tol": 0.001, "fb": P("Em série as disponibilidades se multiplicam: o total fica abaixo de cada peça.", "In series availabilities multiply: the total ends up below each part.")}]},
     "fb": P(f"0,9999 × 0,9999 × 0,9999 ≈ {num(DISP, 2)}%, acima do SLO de 99,9%.", f"0.9999 × 0.9999 × 0.9999 ≈ {DISP:.2f}%, above the 99.9% SLO.")},
    # ---------------- Transferência (30)
    {"id": "pico", "criterio": "transferencia", "pontos": 15,
     "pergunta": P("Todo dia às 7h a agenda da semana abre e o movimento multiplica por dez. Cada marcação gera um lembrete por mensagem. O que fazer?", "Every day at 7 am the week's schedule opens and traffic multiplies by ten. Each appointment triggers a reminder message. What should be done?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op("Escalar por agenda antes das 7h, manter autoscaling com folga para o imprevisto e mandar os lembretes por uma fila", "Scale on a schedule before 7 am, keep autoscaling with headroom for the unexpected and send reminders through a queue", True, "Isso: pico previsível se agenda; o que pode esperar vai para a fila.", "Right: a predictable peak gets scheduled; what can wait goes in the queue."),
         op("Pôr a marcação inteira numa fila: a pessoa pede e recebe a confirmação quando a fila andar", "Put the whole booking in a queue: people ask and get confirmation when the queue moves", False, "O paciente precisa saber na hora se conseguiu o horário.", "The patient needs to know right away whether they got the slot."),
         op("Manter a capacidade do pico ligada o dia todo, para nunca faltar instância às 7h", "Keep peak capacity on all day, so there's never a missing instance at 7 am", False, "Atende, pagando ociosidade nas outras 23 horas.", "It works, paying for idleness the other 23 hours.")]}},
    {"id": "recuperacao", "criterio": "transferencia", "pontos": 15,
     "pergunta": P("Um erro no programa apagou as consultas de amanhã às 14h05. O RPO é de 5 minutos e o RTO de 4 horas. O que recupera os dados certos?", "A program bug deleted tomorrow's appointments at 2:05 pm. The RPO is 5 minutes and the RTO 4 hours. What recovers the right data?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         critico("Promover a réplica da outra zona, que tem os dados de poucos segundos atrás", "Promote the replica in the other zone, which has the data from a few seconds ago", "A réplica copiou a exclusão em segundos. Réplica protege contra perder a zona, não contra o erro.", "The replica copied the deletion within seconds. A replica protects against losing the zone, not against the mistake."),
         op("Recuperação a um ponto no tempo para 14h04, com a restauração já ensaiada dentro das 4 horas", "Point-in-time recovery to 2:04 pm, with the restore already rehearsed within the 4 hours", True, "Isso: volta para antes do erro, perde segundos, e o ensaio prova que cabe no RTO.", "Right: it goes back to before the mistake, loses seconds, and the rehearsal proves it fits the RTO."),
         op("Restaurar o backup completo da meia-noite e pedir aos postos que refaçam o dia", "Restore the full midnight backup and ask the clinics to redo the day", False, "Perderia as marcações de 0h às 14h05, muito além do RPO de 5 minutos.", "It would lose bookings from midnight to 2:05 pm, far beyond the 5-minute RPO.")]}},
    # ---------------- Justificativa (20)
    {"id": "orcamento", "criterio": "justificativa", "pontos": 10,
     "pergunta": P(f"Custos por mês: 2 instâncias a {PRECOS['app']}, balanceador regional {PRECOS['lb']}, banco {PRECOS['banco']}, réplica {PRECOS['replica']}, recuperação a um ponto no tempo {PRECOS['pitr']} e backups {PRECOS['backup']}. Quanto sobra do teto de {num(TETO)} créditos?",
                   f"Monthly costs: 2 instances at {PRECOS['app']}, regional load balancer {PRECOS['lb']}, database {PRECOS['banco']}, replica {PRECOS['replica']}, point-in-time recovery {PRECOS['pitr']} and backups {PRECOS['backup']}. How much is left of the {TETO:,} credit ceiling?"),
     "resposta": {"tipo": "numero", "valor": TETO - TOTAL, "tol": 0.5, "casas": 0,
                  "erros": [{"valor": TOTAL, "tol": 0.5, "fb": P(f"{num(TOTAL)} é o total. A pergunta é quanto sobra.", f"{TOTAL} is the total. The question is how much is left.")},
                            {"valor": TETO - TOTAL + PRECOS["app"], "tol": 0.5, "fb": P("Conte as duas instâncias.", "Count both instances.")}]},
     "fb": P(f"Total {num(TOTAL)}; sobram {num(TETO - TOTAL)} créditos de folga.", f"Total {TOTAL}; {TETO - TOTAL} credits of headroom are left.")},
    {"id": "registro", "criterio": "justificativa", "pontos": 10,
     "pergunta": P("Qual registro de decisão vai para o conselho?", "Which decision record goes to the council?"),
     "resposta": {"tipo": "escolha", "opcoes": [
         op(f"Contexto (SLO 99,9%, RPO 5 min, RTO 4 h, teto {num(TETO)}, dados em Cirrus); decisão (PaaS em duas zonas, réplica com failover, PITR, fila de lembretes); alternativas (uma zona; duas regiões ativas, fora do teto e da lei); consequências ({num(TOTAL)} por mês, {num(DISP, 2)}% calculados, ensaio de restauração mensal)",
            f"Context (99.9% SLO, 5 min RPO, 4 h RTO, {TETO:,} ceiling, data in Cirrus); decision (PaaS in two zones, replica with failover, PITR, reminder queue); alternatives (one zone; two active regions, over the ceiling and against the law); consequences ({TOTAL} a month, {DISP:.2f}% calculated, monthly restore rehearsal)", True,
            "Isso: as quatro partes, cada uma com requisito e número.", "Right: all four parts, each with a requirement and a number."),
         op("“Usamos a nuvem com as boas práticas de alta disponibilidade do provedor: várias zonas, réplicas, backups automáticos e autoscaling. O provedor garante 99,99% e cuida da segurança, então o posto fica protegido.”", "“We use the cloud with the provider's high-availability best practice: several zones, replicas, automatic backups and autoscaling. The provider guarantees 99.99% and handles security, so the clinic is protected.”", False, "Não cita requisito, número, alternativa nem consequência.", "It cites no requirement, number, alternative or consequence."),
         op("O diagrama completo com as duas zonas, a réplica, a fila e o balanceador, que já mostra tudo sem precisar de texto", "The full diagram with both zones, the replica, the queue and the load balancer, which shows everything without needing text", False, "O diagrama mostra o quê, não o porquê.", "The diagram shows what, not why.")]}},
]

assert sum(c["pontos"] for c in CRITERIOS) == 100
for c in CRITERIOS:
    assert sum(q["pontos"] for q in PERGUNTAS if q["criterio"] == c["id"]) == c["pontos"], c["id"]

PROJETO = {
    "id": ID, "minimo": MINIMO,
    "titulo": P("O posto de saúde flutuante", "The floating health clinic"),
    "abertura": P("Você atravessou os 12 mundos. Agora o conselho de Cirrus quer levar o agendamento do posto de saúde flutuante para a nuvem, e quer uma arquitetura que possa ser auditada. Capitão Brás entrega os requisitos e avisa que vai fazer as três perguntas de sempre.",
                  "You've crossed all 12 worlds. Now Cirrus's council wants to move the floating health clinic's booking system to the cloud, and wants an architecture that can be audited. Captain Brás hands over the requirements and warns he'll ask his usual three questions."),
    "dossie": [
        P("**Serviço**: agendamento de consultas do posto de saúde flutuante, escrito pela equipe do posto (três pessoas).", "**Service**: appointment booking for the floating health clinic, written by the clinic's team (three people)."),
        P(f"**Requisitos**: SLO de **99,9%**; perder no máximo **5 minutos** de marcações (RPO); voltar em até **4 horas** (RTO); teto de **{num(TETO)} créditos por mês**; os dados dos pacientes **ficam em Cirrus** por lei.", f"**Requirements**: **99.9%** SLO; lose at most **5 minutes** of bookings (RPO); back within **4 hours** (RTO); a ceiling of **{TETO:,} credits a month**; patients' data **stays in Cirrus** by law."),
        P("**Movimento**: a agenda da semana abre todo dia às 7h e o tráfego multiplica por dez por cerca de uma hora. Cada marcação gera um lembrete por mensagem.", "**Traffic**: the week's schedule opens every day at 7 am and traffic multiplies by ten for about an hour. Each booking triggers a reminder message."),
        P("Preços e números são fictícios e servem para comparar escolhas.", "Prices and figures are fictional and serve to compare choices."),
    ],
    "criterios": CRITERIOS,
    "perguntas": PERGUNTAS,
    "criticos": P("Erros críticos reprovam mesmo com nota alta: deixar o banco como ponto único de falha, jogar para o provedor a responsabilidade pelos dados e tratar réplica como backup.",
                  "Critical errors fail the project even with a high score: leaving the database as a single point of failure, passing responsibility for the data to the provider and treating a replica as a backup."),
}
