// Finch.stat: textos fixos da interface em PT e EN. tx() lê os textos {pt, en} do conteúdo.
let lang = 'pt';
export const getLang = () => lang;
export function setLang(l) { lang = l === 'en' ? 'en' : 'pt'; document.documentElement.lang = lang === 'en' ? 'en' : 'pt-BR'; }
export const tx = o => o == null ? '' : typeof o === 'string' ? o : (o[lang] ?? o.pt ?? '');
export const L = (pt, en) => lang === 'en' ? en : pt;

const T = {
  pt: {
    titulo: 'Curso de estatística grátis, jogando, do zero · Finch.stat', voltarMapa: 'Voltar ao início', ajustes: 'Ajustes', fechar: 'Fechar',
    antesTitulo: 'Antes de começar',
    antesLead: 'A Reserva Avelã precisa decidir como proteger suas aves, mas os registros estão bagunçados e cada equipe conta uma história diferente. Você chega como pesquisadora ou pesquisador aprendiz para descobrir em quais evidências dá para confiar. Não precisa saber matemática avançada nem programar.',
    antesComo: 'Como funciona uma missão', antes1: 'Finch, Bruma, Tília ou Atlas trazem uma pergunta da reserva.', antes2: 'Antes de ver qualquer resultado, você faz uma previsão e diz o quanto tem certeza.', antes3: 'Depois mexe na bancada: coleta amostras no mapa, arrasta pontos, separa grupos.', antes4: 'Compara o que aconteceu com o que você previu. A surpresa é onde o raciocínio se ajusta.', antes5: 'A regra da missão vai para o seu diário de campo, com as palavras certas.',
    antesDicas: 'Bom saber', antesD1: 'Errar não custa nada: cada resposta vem explicada e você tenta de novo.', antesD2: 'As pistas vêm em degraus: primeiro uma pergunta, depois onde olhar e, por fim, um exemplo resolvido.', antesD3: 'Toda simulação é rotulada como simulação. Os números da reserva são inventados para ensinar, não são dados reais.', antesD4: 'Tudo funciona com teclado: Tab para andar, Enter para escolher, setas para mover pontos.',
    comecarZero: 'Começar a investigação', jaJoguei: 'Ver o mapa', rever: 'Rever a abertura',
    continuarDeOnde: 'Continuar de onde parou', etapaDe: 'etapa {a} de {b}', mundo: 'Mundo {n}', emBreve: 'Em breve',
    nova: 'Nova', emAndamento: 'Em andamento', concluida: 'Concluída', nivel1: 'Reconhecer', nivel2: 'Aplicar', nivel3: 'Transferir',
    xp: '{n} XP',
    licaoTitulo: 'Antes de começar', licaoIdeia: 'A ideia', termosTitulo: 'Palavras desta missão', noDiaADia: 'No dia a dia', naReserva: 'Na reserva',
    exemploResolvido: 'Exemplo resolvido', confira: 'Confira se ficou claro', comecarMissao: 'Começar a missão', pularLicao: 'Já sei isso, pular a lição',
    caderno: 'Caderno', cadernoTx: 'As palavras desta missão, para consultar quando quiser.',
    previsaoTitulo: 'Antes de ver: sua previsão', certeza: 'Quanta certeza você tem?', certeza1: 'É um chute', certeza2: 'Acho que sim', certeza3: 'Tenho certeza',
    registrarPrevisao: 'Registrar a previsão', previsaoPede: 'Escolha uma resposta e diga quanta certeza tem. Errar a previsão não tira ponto nenhum.',
    previsaoGuardada: 'Previsão registrada. Agora a bancada está liberada.',
    previsaoCerta: 'Sua previsão estava certa.', previsaoErrada: 'Sua previsão não bateu.', previsaoSurpresa: 'Você tinha certeza e não bateu. Ótimo: essa é a surpresa que mais ensina. Guarde o porquê.',
    bancada: 'Bancada', simulacao: 'Simulação', conferir: 'Conferir', responder: 'Responder', suaResposta: 'Sua resposta',
    pista: 'Preciso de uma pista ({a} de {b})', pistaN: 'Pista {n}', exemploComentado: 'Exemplo resolvido',
    seguir: 'Seguir', ok: 'Certo!', quase: 'Quase', nao: 'Ainda não', metaFeita: 'Meta da bancada cumprida.',
    numeroInvalido: 'Escreva um número, como 12 ou 12,5.', regraTitulo: 'Para o diário de campo',
    transfTitulo: 'Agora num caso novo', transfTx: 'Uma pergunta parecida, em outro lugar. É aqui que dá para ver se a ideia ficou: tente sem abrir o exemplo resolvido.',
    resultadoTitulo: 'Missão concluída', nivelTitulo: 'Nível: {n}', nivelExp1: 'Você concluiu usando algum exemplo resolvido. Tente de novo mais tarde, sem ele, para subir de nível.', nivelExp2: 'Você resolveu as etapas por conta própria. Resolva o caso novo sem exemplo para chegar a Transferir.', nivelExp3: 'Você resolveu tudo e ainda aplicou a ideia num caso novo.',
    previsoesAcertos: 'Previsões certas: {a} de {b}', proximaMissao: 'Próxima missão', jogarDeNovo: 'Jogar de novo', retomando: 'Você parou aqui da última vez. Continuando de onde saiu.',
    textoMaior: 'Texto maior', contraste: 'Mais contraste', animacoes: 'Animações', apagarProgresso: 'Apagar meu progresso neste aparelho', apagarQ: 'Tem certeza? Clique de novo para apagar.', apagado: 'Progresso apagado.',
    quemFinch: 'Finch, mentor', quemBruma: 'Bruma, guardiã dos registros', quemTilia: 'Tília, naturalista de campo', quemAtlas: 'Atlas, do conselho',
    etapa: 'Etapa {a} de {b}', transferencia: 'Caso novo', diario: 'Diário de campo',
    rodape: 'Finch.stat faz parte da Code Fauna. Gratuito e open source.', erroCarregar: 'Não deu para abrir o jogo. Tente atualizar a página.',
  },
  en: {
    titulo: 'Free statistics course, as a game, from scratch · Finch.stat', voltarMapa: 'Back home', ajustes: 'Settings', fechar: 'Close',
    antesTitulo: 'Before you start',
    antesLead: 'Hazel Reserve needs to decide how to protect its birds, but the records are a mess and every team tells a different story. You arrive as an apprentice researcher to find out which evidence can be trusted. No advanced maths or coding needed.',
    antesComo: 'How a mission works', antes1: 'Finch, Bruma, Tília or Atlas bring a question from the reserve.', antes2: 'Before seeing any result, you make a prediction and say how sure you are.', antes3: 'Then you work at the bench: collect samples on the map, drag points, split groups.', antes4: 'You compare what happened with what you predicted. Surprise is where reasoning gets adjusted.', antes5: 'The mission\'s rule goes into your field journal, in the right words.',
    antesDicas: 'Good to know', antesD1: 'Mistakes cost nothing: every answer is explained and you try again.', antesD2: 'Hints come in steps: first a question, then where to look, and finally a worked example.', antesD3: 'Every simulation is labelled as a simulation. The reserve\'s numbers are made up for teaching; they are not real data.', antesD4: 'Everything works with a keyboard: Tab to move, Enter to choose, arrow keys to move points.',
    comecarZero: 'Start the investigation', jaJoguei: 'See the map', rever: 'Replay the intro',
    continuarDeOnde: 'Continue where you left off', etapaDe: 'step {a} of {b}', mundo: 'World {n}', emBreve: 'Coming soon',
    nova: 'New', emAndamento: 'In progress', concluida: 'Completed', nivel1: 'Recognise', nivel2: 'Apply', nivel3: 'Transfer',
    xp: '{n} XP',
    licaoTitulo: 'Before you start', licaoIdeia: 'The idea', termosTitulo: 'Words in this mission', noDiaADia: 'In everyday life', naReserva: 'At the reserve',
    exemploResolvido: 'Worked example', confira: 'Check you got it', comecarMissao: 'Start the mission', pularLicao: 'I know this, skip the lesson',
    caderno: 'Notebook', cadernoTx: 'The words in this mission, to look up whenever you like.',
    previsaoTitulo: 'Before you look: your prediction', certeza: 'How sure are you?', certeza1: 'It\'s a guess', certeza2: 'I think so', certeza3: 'I\'m sure',
    registrarPrevisao: 'Record the prediction', previsaoPede: 'Pick an answer and say how sure you are. A wrong prediction costs nothing.',
    previsaoGuardada: 'Prediction recorded. The bench is now open.',
    previsaoCerta: 'Your prediction was right.', previsaoErrada: 'Your prediction didn\'t match.', previsaoSurpresa: 'You were sure and it didn\'t match. Great: this is the kind of surprise that teaches most. Hold on to the why.',
    bancada: 'Bench', simulacao: 'Simulation', conferir: 'Check', responder: 'Answer', suaResposta: 'Your answer',
    pista: 'I need a hint ({a} of {b})', pistaN: 'Hint {n}', exemploComentado: 'Worked example',
    seguir: 'Continue', ok: 'Right!', quase: 'Almost', nao: 'Not yet', metaFeita: 'Bench goal reached.',
    numeroInvalido: 'Type a number, such as 12 or 12.5.', regraTitulo: 'For the field journal',
    transfTitulo: 'Now in a new case', transfTx: 'A similar question, somewhere else. This is where you can tell whether the idea stuck: try without opening the worked example.',
    resultadoTitulo: 'Mission complete', nivelTitulo: 'Level: {n}', nivelExp1: 'You finished using a worked example. Try again later without it to level up.', nivelExp2: 'You solved the steps on your own. Solve the new case without the example to reach Transfer.', nivelExp3: 'You solved everything and applied the idea to a new case.',
    previsoesAcertos: 'Correct predictions: {a} of {b}', proximaMissao: 'Next mission', jogarDeNovo: 'Play again', retomando: 'You stopped here last time. Picking up where you left off.',
    textoMaior: 'Larger text', contraste: 'More contrast', animacoes: 'Animations', apagarProgresso: 'Delete my progress on this device', apagarQ: 'Are you sure? Click again to delete.', apagado: 'Progress deleted.',
    quemFinch: 'Finch, mentor', quemBruma: 'Bruma, keeper of the records', quemTilia: 'Tília, field naturalist', quemAtlas: 'Atlas, from the council',
    etapa: 'Step {a} of {b}', transferencia: 'New case', diario: 'Field journal',
    rodape: 'Finch.stat is part of Code Fauna. Free and open source.', erroCarregar: 'Could not open the game. Try reloading the page.',
  },
};

export function t(chave, vars) {
  let s = T[lang][chave] ?? T.pt[chave] ?? chave;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, v);
  return s;
}
