// Falcon.cloud: insígnias. Celebram competências que o próprio jogo consegue observar (concluir um ato,
// prever bem com certeza, resolver casos novos sem ajuda, revisar). Não liberam nada (GDD: XP não substitui domínio).
import { L } from './i18n.js';
import { h } from './ui.js';

// Uma insígnia por ato: os três mundos do ato concluídos
const doAto = (k, cor, icone, nome, desc) => ({
  id: `ato-${k + 1}`, cor, icone, nome, desc,
  medir: (C, st) => {
    const nums = C.atos?.[k]?.mundos || [];
    const ids = C.mundos.filter(m => nums.includes(m.numero)).flatMap(m => m.missoes);
    return { feitos: ids.filter(id => st.missoes[id]?.concluida).length, total: ids.length };
  },
});
const previsoes = st => Object.values(st.missoes).flatMap(r => Object.values(r.previsoes || {})).filter(p => p && typeof p === 'object');

export const CONQUISTAS = [
  doAto(0, '#4d6586', 'M4 20h16M6 20V9l6-5 6 5v11M10 20v-5h4v5',
    { pt: 'Ilhas do porto', en: 'Harbour islands' },
    { pt: 'Concluiu o Ato I: quem cuida de quê, onde o código roda e onde os dados moram.', en: 'Completed Act I: who looks after what, where code runs and where data lives.' }),
  doAto(1, '#a24a1c', 'M3 14c3-4 6-4 9 0s6 4 9 0M5 10V6M19 10V6M12 9V4',
    { pt: 'Pontes firmes', en: 'Steady bridges' },
    { pt: 'Concluiu o Ato II: zonas, escala, filas, partições e quórum.', en: 'Completed Act II: zones, scaling, queues, partitions and quorum.' }),
  doAto(2, '#262a36', 'M10 21l1-12h2l1 12M8 9h8l-1-4H9zM12 5V3M16 7l4-2M16 9l4 1',
    { pt: 'Farol aceso', en: 'Lighthouse lit' },
    { pt: 'Concluiu o Ato III: disponibilidade, orçamento de erros, recuperação e incidentes.', en: 'Completed Act III: availability, error budgets, recovery and incidents.' }),
  doAto(3, '#6b531a', 'M4 20h16M5 20V10M9 20V10M15 20V10M19 20V10M3 10l9-6 9 6z',
    { pt: 'Voz no conselho', en: 'A voice on the council' },
    { pt: 'Concluiu o Ato IV: custo, segurança e a defesa de uma arquitetura.', en: 'Completed Act IV: cost, security and defending an architecture.' }),
  {
    id: 'calibrado', cor: '#5E7FA0', icone: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z',
    nome: { pt: 'Olho calibrado', en: 'Calibrated eye' },
    desc: { pt: 'Acertou 8 previsões antes de ver o resultado.', en: 'Got 8 predictions right before seeing the result.' },
    medir: (C, st) => ({ feitos: Math.min(previsoes(st).filter(p => p.certa).length, 8), total: 8 }),
  },
  {
    id: 'surpresa', cor: '#8A6A9E', icone: 'M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M18 6l-2.5 2.5M8.5 15.5L6 18',
    nome: { pt: 'Mudou de ideia', en: 'Changed your mind' },
    desc: { pt: 'Teve certeza, viu que não era bem assim e seguiu até o fim da missão. Duas vezes.', en: 'Was sure, saw it was not quite so, and carried on to the end of the mission. Twice.' },
    medir: (C, st) => ({ feitos: Math.min(Object.values(st.missoes).filter(r => r.concluida && Object.values(r.previsoes || {}).some(p => p?.conf === 3 && !p.certa)).length, 2), total: 2 }),
  },
  {
    id: 'autonomia', cor: '#85562A', icone: 'M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6-4.5-4.2 6.1-.7z',
    nome: { pt: 'Por conta própria', en: 'On your own' },
    desc: { pt: 'Resolveu 3 casos novos sem abrir nenhuma pista.', en: 'Solved 3 new cases without opening any hint.' },
    medir: (C, st) => ({ feitos: Math.min(Object.values(st.missoes).filter(r => r.transf && !r.transf.pista).length, 3), total: 3 }),
  },
  {
    id: 'memoria', cor: '#4F8069', icone: 'M4 12a8 8 0 1 0 2.3-5.7M4 4v4h4M12 8v4l3 2',
    nome: { pt: 'Memória de voo', en: 'Flight memory' },
    desc: { pt: 'Fez a revisão em 3 dias diferentes.', en: 'Did the review on 3 different days.' },
    medir: (C, st) => ({ feitos: Math.min((st.revisoes || []).length, 3), total: 3 }),
  },
];

export function calcularConquistas(C, st) {
  return CONQUISTAS.map(c => {
    const { feitos, total } = c.medir(C, st);
    return { ...c, feitos, total, ganha: total > 0 && feitos >= total };
  });
}
export const idsGanhas = (C, st) => new Set(calcularConquistas(C, st).filter(c => c.ganha).map(c => c.id));
export const novasDesde = (C, st, antes) => calcularConquistas(C, st).filter(c => c.ganha && !antes.has(c.id));

export function seloSVG(c, ganha = true) {
  const NS = 'http://www.w3.org/2000/svg';
  const s = document.createElementNS(NS, 'svg');
  s.setAttribute('viewBox', '0 0 48 48'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('class', 'selo-svg');
  const el = (pai, tag, attrs) => { const e = document.createElementNS(NS, tag); Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, v)); pai.append(e); return e; };
  const claro = '#F7F4EA';
  // selo de origami: hexágono dobrado em 6 facetas, cada uma com uma luz (papel colorido quando ganho, papel cru quando não)
  const V = [[24, 2], [43, 13], [43, 35], [24, 46], [5, 35], [5, 13]];
  el(s, 'path', { d: 'M24 2l19 11v22L24 46 5 35V13z', fill: ganha ? c.cor : '#d9cfbb' });
  [.22, .08, -.12, -.26, -.1, .14].forEach((luz, i) => {
    const [a, b] = [V[i], V[(i + 1) % 6]];
    el(s, 'path', { d: `M24 24L${a[0]} ${a[1]}L${b[0]} ${b[1]}Z`, fill: luz > 0 ? '#fff' : '#000', opacity: Math.abs(luz) * (ganha ? 1 : .7) });
  });
  el(s, 'path', { d: 'M24 2l19 11v22L24 46 5 35V13z', fill: 'none', stroke: 'rgba(38,42,54,.35)', 'stroke-width': .8 });
  const g = el(s, 'g', { transform: 'translate(12 12)', fill: 'none', stroke: ganha ? claro : '#5d5a52', 'stroke-width': 2.2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
  el(g, 'path', { d: c.icone });
  return s;
}

const rotuloProgresso = c => c.ganha ? L('Conquistada', 'Earned') : L(`${c.feitos} de ${c.total}`, `${c.feitos} of ${c.total}`);

// Seção do mapa com todas as conquistas e quanto falta para cada uma
export function secaoConquistas(C, st) {
  const lista = calcularConquistas(C, st);
  const n = lista.filter(c => c.ganha).length;
  return h('section', { class: 'conquistas', 'aria-labelledby': 'conq-t' },
    h('div', { class: 'conq-cab' }, h('h2', { id: 'conq-t' }, L('Conquistas', 'Achievements')),
      h('p', { class: 'small' }, L(`${n} de ${lista.length}. Marcam o caminho; não liberam nada.`, `${n} of ${lista.length}. They mark the path; they don't unlock anything.`))),
    h('ul', { class: 'conq-lista' }, lista.map(c => h('li', { class: `conq ${c.ganha ? 'ganha' : ''}` },
      seloSVG(c, c.ganha),
      h('div', {}, h('b', {}, L(c.nome.pt, c.nome.en)), h('p', {}, L(c.desc.pt, c.desc.en)),
        h('p', { class: 'conq-prog' }, rotuloProgresso(c),
          c.ganha ? null : h('progress', { class: 'barra', max: c.total, value: c.feitos, 'aria-hidden': 'true' })))))));
}

// Cartão que aparece quando uma conquista nova chega (fim de missão ou de revisão)
export function avisoNovas(novas) {
  if (!novas.length) return null;
  return h('div', { class: 'conq-nova', role: 'status' },
    ...novas.map(c => h('div', { class: 'conq-nova-item' }, seloSVG(c, true),
      h('div', {}, h('p', { class: 'kicker' }, L('Nova conquista', 'New achievement')), h('b', {}, L(c.nome.pt, c.nome.en)), h('p', {}, L(c.desc.pt, c.desc.en))))));
}
