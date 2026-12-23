// Falcon.cloud: os simuladores das missões. Cada bancada devolve { el, pronta() }:
// - pronta(): a meta da bancada foi cumprida (bancadas só de leitura já nascem prontas);
// - ctx.aoMeta() é chamado quando a meta é cumprida pela primeira vez; ctx.aoErro(detalhe) registra tentativas.
// Tudo funciona com teclado e leitor de tela: os desenhos são decorativos e o estado sempre aparece em texto.
import { t, tx, L, getLang } from './i18n.js';
import { h, s, anunciar, limpar, rico, tabelaDados } from './ui.js';
import * as M from './logica.js';

export const COR = { papel: '#efe6d4', papelClaro: '#f8f2e4', ceu: '#a9c3d6', ardosia: '#4d6586', grafite: '#262a36', laranja: '#d9743c', laranjaTexto: '#a24a1c', mostarda: '#e2ad3f', linha: 'rgba(38,42,54,.25)' };
export const f = (x, c = 1) => M.fmt(x, c, getLang());
const cred = x => L(`${f(x, x < 100 ? 1 : 0)} créditos`, `${f(x, x < 100 ? 1 : 0)} credits`);
const minutos = m => {
  if (!isFinite(m)) return L('sem recuperação', 'no recovery');
  if (m < 1) return L(`${f(m * 60, 0)} segundos`, `${f(m * 60, 0)} seconds`);
  if (m < 120) return L(`${f(m, m < 10 ? 1 : 0)} min`, `${f(m, m < 10 ? 1 : 0)} min`);
  const hh = Math.floor(m / 60), mm = Math.round(m % 60);
  return mm ? `${hh} h ${mm}` : `${hh} h`;
};

// ---------- metas em texto ----------
const META = {
  custo: c => L(`Custo ≤ ${f(c.valor, c.valor < 100 ? 1 : 0)} créditos`, `Cost ≤ ${f(c.valor, c.valor < 100 ? 1 : 0)} credits`),
  perdidas: () => L('Nenhum pedido perdido', 'No lost requests'),
  espera: c => L(`Espera máxima ≤ ${f(c.valor, 0)} min`, `Maximum wait ≤ ${f(c.valor, 0)} min`),
  todas: () => L('Resiste à queda de qualquer ilha', 'Survives any island going down'),
  apps: c => L(`No máximo ${c.valor} instâncias`, `At most ${c.valor} instances`),
  disp: c => L(`Disponibilidade ≥ ${f(c.valor, 2)}%`, `Availability ≥ ${f(c.valor, 2)}%`),
  restante: () => L('Orçamento de erros não estourado', 'Error budget not overspent'),
  slo: c => L(`SLO de pelo menos ${f(c.valor, 2)}%`, `SLO of at least ${f(c.valor, 2)}%`),
  rpo: c => L(`Perda de dados (RPO) ≤ ${minutos(c.valor)}`, `Data loss (RPO) ≤ ${minutos(c.valor)}`),
  rto: c => L(`Tempo até voltar (RTO) ≤ ${minutos(c.valor)}`, `Time to recover (RTO) ≤ ${minutos(c.valor)}`),
  consistente: () => L('Leitura sempre consistente (W + R > N)', 'Reads always consistent (W + R > N)'),
  toleraEscrita: c => L(`Escrita aguenta ${c.valor} réplica(s) caída(s)`, `Writes survive ${c.valor} replica(s) down`),
  toleraLeitura: c => L(`Leitura aguenta ${c.valor} réplica(s) caída(s)`, `Reads survive ${c.valor} replica(s) down`),
  capacidade: () => L('Capacidade necessária garantida', 'Required capacity guaranteed'),
  risco: () => L('Sem risco de interrupção para o serviço', 'No interruption risk for the service'),
  certo: () => L('Cada identidade com exatamente o que precisa', 'Each identity with exactly what it needs'),
  achou: () => L('Trecho causador encontrado', 'Causing leg found'),
  viuCP: () => L('Consultou a ilha B no modo “parar e esperar” durante o corte', 'Checked island B in “stop and wait” mode during the cut'),
  viuAP: () => L('Consultou a ilha B no modo “seguir respondendo” durante o corte', 'Checked island B in “keep answering” mode during the cut'),
};
const condTexto = c => (META[c.stat] || (() => `${c.stat} ${c.op} ${c.valor}`))(c);
export function blocoMeta(conds, stats) {
  return h('ul', { class: 'metas', 'aria-label': L('Meta', 'Goal') }, conds.map(c => {
    const ok = M.cumpre(stats, c);
    return h('li', { class: ok ? 'ok' : '' }, h('span', { class: 'meta-marca', 'aria-hidden': 'true' }), condTexto(c),
      h('span', { class: 'visualmente-oculto' }, ok ? L(' (cumprida)', ' (met)') : L(' (ainda não)', ' (not yet)')));
  }));
}
export function painelStats(lista) {
  return h('dl', { class: 'stats' }, lista.filter(Boolean).map(([k, v, cls]) => h('div', { class: cls || null }, h('dt', {}, k), h('dd', {}, v))));
}
export const seloSim = () => h('p', { class: 'selo-sim' }, h('span', { 'aria-hidden': 'true' }, '◇ '), L('Simulação: preços e números fictícios, para comparar escolhas.', 'Simulation: fictional prices and figures, for comparing choices.'));

// Liga a meta a um estado: chamado a cada mudança; dispara aoMeta uma vez e anuncia.
function vigiaMeta(def, ctx, caixa) {
  let feita = false;
  return stats => {
    const conds = def.meta?.conds || [];
    limpar(caixa).append(blocoMeta(conds, stats));
    const ok = conds.length > 0 && M.cumpreTodas(stats, conds);
    if (ok && !feita) { feita = true; anunciar(L('Meta cumprida.', 'Goal met.')); ctx.aoMeta(); }
    return feita;
  };
}

// ---------- controles acessíveis ----------
let serial = 0;
const novoId = p => `${p}${++serial}`;
function passo({ rotulo, valor, min, max, aoMudar, sufixo = '', chave }) {
  let v = valor;
  const saida = h('output', { class: 'passo-valor', 'aria-live': 'polite' });
  const menos = h('button', { type: 'button', class: 'passo-btn', 'aria-label': L(`Menos: ${rotulo}`, `Less: ${rotulo}`) }, '−');
  const mais = h('button', { type: 'button', class: 'passo-btn', 'aria-label': L(`Mais: ${rotulo}`, `More: ${rotulo}`) }, '+');
  const pinta = () => { saida.textContent = `${v}${sufixo}`; menos.disabled = v <= min; mais.disabled = v >= max; };
  menos.onclick = () => { if (v > min) { v--; pinta(); aoMudar(v); } };
  mais.onclick = () => { if (v < max) { v++; pinta(); aoMudar(v); } };
  pinta();
  const el = h('div', { class: 'passo', role: 'group', 'aria-label': rotulo, 'data-ctl': chave }, h('span', { class: 'passo-rot' }, rotulo), h('span', { class: 'passo-ctl' }, menos, saida, mais));
  return { el, set: x => { v = x; pinta(); } };
}
function radios({ rotulo, opcoes, valor, aoMudar, classe = '', chave }) {
  const nome = novoId('r');
  return h('fieldset', { class: `radios ${classe}`, 'data-ctl': chave }, h('legend', {}, rotulo),
    h('div', { class: 'radios-op' }, opcoes.map(o => h('label', { class: 'radio-op' },
      h('input', { type: 'radio', name: nome, value: o.v, checked: o.v === valor ? true : null, disabled: o.travado ? true : null, onchange: e => aoMudar(e.target.value) }),
      h('span', {}, o.t)))));
}
function caixaMarcar({ rotulo, valor, aoMudar, travado, chave }) {
  return h('label', { class: 'marcar', 'data-ctl': chave }, h('input', { type: 'checkbox', checked: valor ? true : null, disabled: travado ? true : null, onchange: e => aoMudar(e.target.checked) }), h('span', {}, rotulo));
}

// ---------- peças de papel (desenho decorativo) ----------
const tom = (hex, k) => { // k > 1 clareia, k < 1 escurece
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255];
  const m = c.map(v => Math.max(0, Math.min(255, Math.round(k >= 1 ? v + (255 - v) * (k - 1) : v * k))));
  return `#${m.map(v => v.toString(16).padStart(2, '0')).join('')}`;
};
// Ilha flutuante de papel: platô claro e três facetas embaixo (luz vem do alto à esquerda)
function ilhaPapel(x, y, w, { caida = false, rotulo = '' } = {}) {
  const g = s('g', { class: `ilha${caida ? ' caida' : ''}`, transform: caida ? `translate(${x + 10} ${y + 46}) rotate(9)` : `translate(${x} ${y})` });
  const a = w / 2, p = w * 0.62;
  g.append(
    s('path', { d: `M${-a} 0 L${-a * 0.25} ${p} L${-a * 0.05} 8 Z`, fill: tom(COR.mostarda, 1.18) }),
    s('path', { d: `M${-a * 0.05} 8 L${-a * 0.25} ${p} L${a * 0.42} ${p * 0.55} L${a} 0 Z`, fill: tom(COR.mostarda, 0.88) }),
    s('path', { d: `M${a * 0.42} ${p * 0.55} L${-a * 0.25} ${p} L${a * 0.1} ${p * 0.82} Z`, fill: tom(COR.mostarda, 0.66) }),
    s('path', { d: `M${-a} 0 L${-a * 0.6} -10 L${a * 0.7} -12 L${a} 0 L${-a * 0.05} 8 Z`, fill: caida ? tom(COR.papel, 0.86) : COR.papel }),
    s('path', { d: `M${-a * 0.6} -10 L${-a * 0.05} 8`, stroke: tom(COR.papel, 0.8), 'stroke-width': 1.2 }));
  if (caida) g.append(s('path', { d: `M${-a * 0.7} -4 l12 6 l-6 7 l14 4`, stroke: COR.grafite, 'stroke-width': 1.6, fill: 'none', 'stroke-dasharray': '3 3' }));
  if (rotulo) g.append(s('text', { x: 0, y: p + 22, 'text-anchor': 'middle', class: 'g-rot' }, rotulo));
  return g;
}
const torre = (x, y, cor = COR.papelClaro) => s('g', { transform: `translate(${x} ${y})` },
  s('path', { d: 'M-9 0 L-9 -34 L0 -46 L0 0 Z', fill: cor }), s('path', { d: 'M0 0 L0 -46 L9 -34 L9 0 Z', fill: tom(cor, 0.82) }),
  s('rect', { x: -5, y: -28, width: 4, height: 5, fill: COR.mostarda }), s('rect', { x: 2, y: -18, width: 4, height: 5, fill: COR.mostarda }));
const cupula = (x, y, cor = COR.laranja, vazia = false) => s('g', { transform: `translate(${x} ${y})` },
  s('path', { d: 'M-16 0 L-12 -12 L0 -18 L0 0 Z', fill: vazia ? 'none' : tom(cor, 1.15), stroke: vazia ? cor : 'none', 'stroke-width': 2, 'stroke-dasharray': vazia ? '3 2' : null }),
  s('path', { d: 'M0 0 L0 -18 L12 -12 L16 0 Z', fill: vazia ? 'none' : tom(cor, 0.85), stroke: vazia ? cor : 'none', 'stroke-width': 2, 'stroke-dasharray': vazia ? '3 2' : null }));
const farol = (x, y) => s('g', { transform: `translate(${x} ${y})` },
  s('path', { d: 'M-6 0 L-4 -30 L0 -30 L0 0 Z', fill: COR.papelClaro }), s('path', { d: 'M0 0 L0 -30 L4 -30 L6 0 Z', fill: tom(COR.papelClaro, 0.8) }),
  s('path', { d: 'M-6 -30 L0 -38 L6 -30 Z', fill: COR.mostarda }), s('rect', { x: -4, y: -20, width: 8, height: 4, fill: COR.laranja }));

// =====================================================================
// 1. Tabela (só leitura) e 2. Classificar
// =====================================================================
function tabela(def) {
  return { el: h('div', { class: 'bancada-tabela' }, tabelaDados(def)), pronta: () => true };
}
function classificar(def, ctx) {
  const id = novoId('cl');
  let feita = false;
  const linhas = def.itens.map((it, i) => {
    const nome = `${id}-${i}`;
    const fb = h('p', { class: 'cl-fb', 'aria-live': 'polite' });
    const fs = h('fieldset', { class: 'cl-item' },
      h('legend', {}, rico(it.texto, 'span')),
      h('div', { class: 'cl-opcoes' }, def.categorias.map(c => h('label', { class: 'cl-op' },
        h('input', { type: 'radio', name: nome, value: c.id }), h('span', {}, tx(c.texto))))),
      fb);
    return { it, fs, fb, nome };
  });
  const ret = h('div', { class: 'retorno-area', 'aria-live': 'polite' });
  const conferir = h('button', { class: 'btn alt', type: 'button', onclick: () => {
    let certas = 0, vazias = 0;
    linhas.forEach(({ it, fs, fb, nome }) => {
      const v = fs.querySelector(`input[name="${nome}"]:checked`)?.value;
      fs.classList.remove('certo', 'errado');
      fb.textContent = '';
      if (!v) { vazias++; return; }
      if (v === it.certa) { certas++; fs.classList.add('certo'); }
      else { fs.classList.add('errado'); fb.textContent = tx(it.fb) || L('Releia o caderno de palavras.', 'Reread the word notebook.'); }
    });
    const total = linhas.length;
    if (certas === total) {
      limpar(ret).append(h('p', { class: 'ok' }, L(`Todas as ${total} certas.`, `All ${total} correct.`)));
      if (!feita) { feita = true; ctx.aoMeta(); }
    } else {
      const msg = vazias ? L(`${certas} de ${total} certas; faltam ${vazias} sem resposta.`, `${certas} of ${total} correct; ${vazias} still unanswered.`)
        : L(`${certas} de ${total} certas. As marcadas têm uma explicação embaixo.`, `${certas} of ${total} correct. The marked ones have an explanation underneath.`);
      limpar(ret).append(h('p', {}, msg));
      ctx.aoErro?.(`classificar:${certas}/${total}`);
    }
  } }, t('conferir'));
  return { el: h('div', { class: 'bancada-classificar' }, def.legenda ? rico(def.legenda, 'p', { class: 'small' }) : null, ...linhas.map(l => l.fs), h('div', { class: 'acoes esq' }, conferir), ret), pronta: () => feita };
}

// =====================================================================
// 3. Arquipélago: peças espalhadas por ilhas (zonas); derrube uma ilha e veja o que sobra
// =====================================================================
const NOME_MOTIVO = {
  apps: () => L('nenhuma instância de pé', 'no instance up'),
  capacidade: () => L('instâncias de menos para a carga', 'too few instances for the load'),
  lb: () => L('o balanceador caiu junto', 'the load balancer went down with it'),
  banco: () => L('o banco caiu e não há réplica', 'the database went down and there is no replica'),
  semFailover: () => L('o banco caiu e a réplica não assume sozinha (sem failover)', 'the database went down and the replica does not take over (no failover)'),
  semBanco: () => L('falta um banco de dados', 'a database is missing'),
};
function arquipelago(def, ctx) {
  const zonas = def.zonas || ['A', 'B', 'C'];
  const c = structuredClone(def.inicial);
  c.replicas = c.replicas || [];
  const trava = new Set(def.travar || []);
  let derrubada = null;
  const desenho = h('div', { class: 'grafico-moldura arq-desenho' });
  const estado = h('div', { class: 'arq-estado', 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const precos = M.PRECO_ARQ;

  const ctlApps = zonas.map(z => passo({ chave: `apps-${z}`, rotulo: L(`Instâncias na ilha ${z}`, `Instances on island ${z}`), valor: c.apps[z] || 0, min: 0, max: 3, aoMudar: v => { c.apps[z] = v; atualizar(); } }));
  const quedaBtns = zonas.map(z => h('button', { type: 'button', class: 'btn alt queda', 'aria-pressed': 'false', onclick: () => { derrubada = derrubada === z ? null : z; atualizar(); } }, L(`Derrubar a ilha ${z}`, `Knock down island ${z}`)));

  const controles = h('div', { class: 'arq-controles' },
    trava.has('apps') ? null : h('div', { class: 'arq-grupo' }, ...ctlApps.map(x => x.el)),
    trava.has('lb') ? null : radios({ chave: 'lb', rotulo: L('Balanceador', 'Load balancer'), valor: c.lb || '', aoMudar: v => { c.lb = v || null; atualizar(); },
      opcoes: [...zonas.map(z => ({ v: z, t: L(`só na ilha ${z}`, `island ${z} only`) })), { v: 'regional', t: L('regional (em todas)', 'regional (in all)') }] }),
    trava.has('banco') ? null : radios({ chave: 'banco', rotulo: L('Banco principal', 'Primary database'), valor: c.banco || '', aoMudar: v => { c.banco = v; c.replicas = c.replicas.filter(r => r !== v); atualizar(true); },
      opcoes: zonas.map(z => ({ v: z, t: L(`ilha ${z}`, `island ${z}`) })) }),
    trava.has('replicas') ? null : h('fieldset', { class: 'radios' }, h('legend', {}, L('Réplicas do banco', 'Database replicas')),
      h('div', { class: 'radios-op rep-op' }, zonas.map(z => caixaMarcar({ chave: `rep-${z}`, rotulo: L(`ilha ${z}`, `island ${z}`), valor: c.replicas.includes(z), aoMudar: v => { c.replicas = v ? [...new Set([...c.replicas, z])] : c.replicas.filter(r => r !== z); atualizar(); } })))),
    trava.has('failover') ? null : caixaMarcar({ chave: 'failover', rotulo: L('Failover automático (a réplica assume)', 'Automatic failover (the replica takes over)'), valor: c.failover, aoMudar: v => { c.failover = v; atualizar(); } }));
  const quedas = h('div', { class: 'arq-quedas', role: 'group', 'aria-label': L('Testar a queda de uma ilha', 'Test an island going down') }, quedaBtns);

  function desenhar(r) {
    const W = 640, H = 284, svg = s('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true', class: 'arq-svg' });
    const xs = zonas.map((_, i) => 110 + i * 210);
    // passarelas entre as ilhas
    svg.append(s('path', { d: `M${xs[0] + 60} 128 Q ${(xs[0] + xs[1]) / 2} 146 ${xs[1] - 60} 128 M${xs[1] + 60} 128 Q ${(xs[1] + xs[2]) / 2} 146 ${xs[2] - 60} 128`, stroke: COR.grafite, 'stroke-width': 1.4, fill: 'none', 'stroke-dasharray': '5 4', opacity: .55 }));
    if (c.lb === 'regional') svg.append(s('path', { d: `M${xs[0]} 40 L${xs[2]} 40`, stroke: COR.mostarda, 'stroke-width': 4, 'stroke-linecap': 'round' }), farol(W / 2, 40));
    zonas.forEach((z, i) => {
      const caiu = derrubada === z, x = xs[i];
      const g = ilhaPapel(x, 130, 150, { caida: caiu, rotulo: L(`ilha ${z}`, `island ${z}`) });
      const n = c.apps[z] || 0;
      for (let k = 0; k < n; k++) g.append(torre(-40 + k * 24, -8));
      if (c.banco === z) g.append(cupula(42, -6));
      if (c.replicas.includes(z)) g.append(cupula(42, -6, COR.laranja, true));
      if (c.lb === z) g.append(farol(-58, -6));
      svg.append(g);
    });
    // estado geral
    const ok = derrubada ? r.quedas[derrubada].de_pe : r.de_pe;
    svg.append(s('text', { x: W / 2, y: H - 8, 'text-anchor': 'middle', class: `g-estado ${ok ? 'ok' : 'nao'}` },
      derrubada ? (ok ? L(`Ilha ${derrubada} caiu: o serviço continua`, `Island ${derrubada} fell: the service carries on`) : L(`Ilha ${derrubada} caiu: o serviço parou`, `Island ${derrubada} fell: the service stopped`))
        : (ok ? L('Tudo de pé', 'Everything up') : L('O serviço não funciona nem com tudo de pé', 'The service doesn\'t work even with everything up'))));
    limpar(desenho).append(svg);
  }

  function atualizar(redesenharControles = false) {
    if (redesenharControles && !trava.has('replicas')) {
      controles.querySelectorAll('.rep-op input').forEach((inp, i) => { inp.checked = c.replicas.includes(zonas[i]); inp.disabled = zonas[i] === c.banco; });
    }
    const r = M.resumoArquipelago(c);
    quedaBtns.forEach((b, i) => b.setAttribute('aria-pressed', String(derrubada === zonas[i])));
    desenhar(r);
    const linhas = zonas.map(z => {
      const q = r.quedas[z];
      return h('li', { class: q.de_pe ? 'ok' : 'nao' }, h('strong', {}, L(`Se a ilha ${z} cair: `, `If island ${z} falls: `)),
        q.de_pe ? (q.rto ? L(`continua, depois de cerca de ${q.rto} segundos de troca do banco.`, `carries on, after about ${q.rto} seconds of database switchover.`) : L('continua.', 'carries on.'))
          : L(`para (${q.motivos.map(m => NOME_MOTIVO[m]()).join('; ')}).`, `stops (${q.motivos.map(m => NOME_MOTIVO[m]()).join('; ')}).`));
    });
    limpar(estado).append(painelStats([[L('Custo por mês', 'Cost per month'), cred(r.custo), 'destaque'], [L('Ilhas que podem cair', 'Islands that can fall'), `${r.tolera} / ${r.zonas}`], [L('Instâncias', 'Instances'), String(r.apps)]]),
      h('ul', { class: 'arq-quedas-lista' }, linhas));
    meta({ ...r });
  }
  const precosEl = def.mostrarPrecos ? h('p', { class: 'small precos' }, L(`Preços por mês: instância ${precos.app}, balanceador numa ilha ${precos.lbZonal}, balanceador regional ${precos.lbRegional}, banco ${precos.banco}, réplica ${precos.replica}.`,
    `Prices per month: instance ${precos.app}, single-island load balancer ${precos.lbZonal}, regional load balancer ${precos.lbRegional}, database ${precos.banco}, replica ${precos.replica}.`)) : null;
  const el = h('div', { class: 'bancada-arq' }, seloSim(), desenho, quedas, controles, precosEl, estado, metaCx);
  atualizar(true);
  return { el, pronta: () => M.cumpreTodas(M.resumoArquipelago(c), def.meta?.conds || []) };
}

// =====================================================================
// 4. Escala: 24 horas de carga contra a capacidade (fixa, automática ou função), com fila opcional
// =====================================================================
const NOME_MODO = { fixo: () => L('Máquinas fixas', 'Fixed machines'), auto: () => L('Autoscaling', 'Autoscaling'), funcao: () => L('Função (serverless)', 'Function (serverless)') };
function escala(def, ctx) {
  const carga = def.carga || M.CURVAS[def.curva];
  const p = { carga, cap: def.cap, preco: def.preco, precoFuncao: def.precoFuncao, atraso: def.atraso ?? 1, filaMax: def.filaMax, modo: 'fixo', n: 1, min: 1, max: 6, alvo: 0.7, fila: false, ...def.inicial };
  const desenho = h('div', { class: 'grafico-moldura' });
  const estado = h('div', { class: 'esc-estado', 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const ctlN = passo({ chave: 'n', rotulo: L('Instâncias', 'Instances'), valor: p.n, min: 1, max: 12, aoMudar: v => { p.n = v; atualizar(); } });
  const ctlMin = passo({ chave: 'min', rotulo: L('Mínimo', 'Minimum'), valor: p.min, min: 1, max: 8, aoMudar: v => { p.min = v; if (p.max < v) { p.max = v; ctlMax.set(v); } atualizar(); } });
  const ctlMax = passo({ chave: 'max', rotulo: L('Máximo', 'Maximum'), valor: p.max, min: 1, max: 14, aoMudar: v => { p.max = v; if (p.min > v) { p.min = v; ctlMin.set(v); } atualizar(); } });
  const ctlAlvo = passo({ chave: 'alvo', rotulo: L('Alvo de uso', 'Target use'), valor: Math.round(p.alvo * 100), min: 50, max: 90, sufixo: '%', aoMudar: v => { p.alvo = v / 100; atualizar(); } });
  // o passo do alvo anda de 10 em 10
  ctlAlvo.el.querySelectorAll('.passo-btn').forEach((b, i) => { b.onclick = () => { const v = Math.max(50, Math.min(90, Math.round(p.alvo * 100) + (i ? 10 : -10))); p.alvo = v / 100; ctlAlvo.set(v); atualizar(); }; });
  ctlAlvo.set(Math.round(p.alvo * 100));
  const grupoFixo = h('div', { class: 'esc-grupo' }, ctlN.el);
  const grupoAuto = h('div', { class: 'esc-grupo' }, ctlMin.el, ctlMax.el, ctlAlvo.el);
  const modos = def.modos || ['fixo'];
  const ctlModo = modos.length > 1 ? radios({ chave: 'modo', rotulo: L('Como roda', 'How it runs'), valor: p.modo, opcoes: modos.map(m => ({ v: m, t: NOME_MODO[m]() })), aoMudar: v => { p.modo = v; atualizar(); } }) : null;
  const ctlFila = def.filaOpcao ? caixaMarcar({ chave: 'fila', rotulo: L(`Usar a fila (cabe ${f(def.filaMax / 1e6, 0)} milhões de pedidos)`, `Use the queue (holds ${f(def.filaMax / 1e6, 0)} million requests)`), valor: p.fila, aoMudar: v => { p.fila = v; atualizar(); } }) : null;
  const tabelaHoras = h('details', { class: 'esc-tabela' }, h('summary', {}, L('Ver hora a hora em tabela', 'See hour by hour as a table')), h('div'));

  function desenhar(r) {
    // no celular o gráfico é desenhado mais estreito, para o texto não encolher demais
    const estreito = matchMedia('(max-width: 560px)').matches;
    const W = estreito ? 360 : 640, H = estreito ? 300 : 270, x0 = 46, x1 = W - 14, y0 = H - 40, y1 = estreito ? 44 : 20;
    const maxY = Math.max(...carga, ...r.capacidade) * 1.12 || 1;
    const X = i => x0 + (x1 - x0) * i / 24, Y = v => y0 - (y0 - y1) * v / maxY;
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' });
    // grade e eixo
    const passoY = [50, 100, 200, 250, 500].find(k => maxY / k <= 6) || 1000;
    for (let v = 0; v <= maxY; v += passoY) {
      svg.append(s('line', { x1: x0, x2: x1, y1: Y(v), y2: Y(v), stroke: COR.linha }), s('text', { x: x0 - 6, y: Y(v) + 4, 'text-anchor': 'end', class: 'g-num' }, f(v, 0)));
    }
    for (let i = 0; i <= 24; i += 6) svg.append(s('text', { x: X(i), y: y0 + 18, 'text-anchor': 'middle', class: 'g-num' }, `${i}h`));
    svg.append(s('text', { x: (x0 + x1) / 2, y: H - 4, 'text-anchor': 'middle', class: 'g-rot' }, L('hora do dia · pedidos por segundo', 'hour of day · requests per second')));
    // carga (área de papel ardósia) e perdas (laranja)
    let d = `M${X(0)} ${y0}`;
    carga.forEach((v, i) => { d += ` L${X(i)} ${Y(v)} L${X(i + 1)} ${Y(v)}`; });
    svg.append(s('path', { d: `${d} L${X(24)} ${y0} Z`, fill: tom(COR.ardosia, 1.55), stroke: COR.ardosia, 'stroke-width': 1.5 }));
    if (p.modo !== 'funcao') {
      carga.forEach((v, i) => { const capH = r.capacidade[i]; if (v > capH) svg.append(s('rect', { x: X(i), y: Y(v), width: X(i + 1) - X(i), height: Y(capH) - Y(v), fill: p.fila ? COR.mostarda : COR.laranja, opacity: .85 })); });
      let dc = '';
      r.capacidade.forEach((v, i) => { dc += `${i ? ' L' : 'M'}${X(i)} ${Y(v)} L${X(i + 1)} ${Y(v)}`; });
      svg.append(s('path', { d: dc, stroke: COR.grafite, 'stroke-width': 2.5, fill: 'none' }));
    }
    // legenda com forma além da cor
    const lg = s('g', { transform: `translate(${estreito ? 8 : x0 + 8} ${estreito ? 6 : y1 + 2})`, class: 'g-leg' });
    lg.append(s('rect', { width: 14, height: 10, fill: tom(COR.ardosia, 1.55), stroke: COR.ardosia }), s('text', { x: 20, y: 9 }, L('carga', 'load')));
    if (p.modo !== 'funcao') lg.append(s('line', { x1: 76, x2: 92, y1: 5, y2: 5, stroke: COR.grafite, 'stroke-width': 2.5 }), s('text', { x: 98, y: 9 }, L('capacidade', 'capacity')),
      s('rect', { x: estreito ? 0 : 186, y: estreito ? 18 : 0, width: 14, height: 10, fill: p.fila ? COR.mostarda : COR.laranja }), s('text', { x: estreito ? 20 : 206, y: estreito ? 27 : 9 }, p.fila ? L('vai para a fila', 'goes to the queue') : L('perdido', 'lost')));
    svg.append(lg);
    limpar(desenho).append(svg);
  }
  function atualizar() {
    grupoFixo.hidden = p.modo !== 'fixo';
    grupoAuto.hidden = p.modo !== 'auto';
    const r = M.simularEscala(p);
    desenhar(r);
    const stats = { perdidas: Math.round(r.perdidas * 100) / 100, custo: Math.round(r.custo * 100) / 100, ociosidade: r.ociosidade, espera: Math.round(r.espera), picoInst: r.picoInst };
    limpar(estado).append(painelStats([
      [L('Pedidos perdidos', 'Lost requests'), `${f(stats.perdidas, stats.perdidas && stats.perdidas < 1 ? 2 : 1)}%`, stats.perdidas > 0 ? 'alerta' : 'destaque'],
      [L('Custo do dia', 'Cost of the day'), cred(stats.custo), 'destaque'],
      p.modo === 'funcao' ? null : [L('Capacidade ociosa', 'Idle capacity'), `${f(r.ociosidade, 0)}%`],
      p.fila ? [L('Espera máxima na fila', 'Maximum queue wait'), `${f(stats.espera, 0)} min`] : null,
      p.modo === 'auto' ? [L('Pico de instâncias', 'Peak instances'), String(r.picoInst)] : null]));
    const linhas = carga.map((v, i) => [`${i}h`, v, p.modo === 'funcao' ? '—' : r.capacidade[i], p.modo === 'funcao' ? '—' : r.instancias[i]]);
    limpar(tabelaHoras.lastChild).append(tabelaDados({ legenda: L('Carga e capacidade por hora', 'Load and capacity by hour'), colunas: [L('hora', 'hour'), L('carga (pedidos/s)', 'load (req/s)'), L('capacidade', 'capacity'), L('instâncias', 'instances')], linhas }));
    meta(stats);
  }
  const el = h('div', { class: 'bancada-escala' }, seloSim(), desenho, h('div', { class: 'esc-controles' }, ctlModo, grupoFixo, grupoAuto, ctlFila), estado, metaCx, tabelaHoras);
  atualizar();
  return { el, pronta: () => { const r = M.simularEscala(p); return M.cumpreTodas({ perdidas: Math.round(r.perdidas * 100) / 100, custo: Math.round(r.custo * 100) / 100, espera: Math.round(r.espera) }, def.meta?.conds || []); } };
}

// =====================================================================
// 5. Partição: o cabo entre A e B; vender em A e perguntar em B, nos dois modos
// =====================================================================
function particao(def, ctx) {
  let cortado = false, modo = 'cp', lugaresA = def.inicial ?? 1, lugaresB = lugaresA, vendeu = false;
  const viu = { viuCP: 0, viuAP: 0 };
  const desenho = h('div', { class: 'grafico-moldura' });
  const diario = h('ol', { class: 'part-log', 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const registrar = (txt, cls = '') => { diario.append(h('li', { class: cls }, txt)); while (diario.children.length > 6) diario.firstChild.remove(); };
  const btnCabo = h('button', { type: 'button', class: 'btn alt', 'data-acao': 'cabo', 'aria-pressed': 'false', onclick: () => {
    cortado = !cortado;
    if (!cortado) { lugaresB = lugaresA; registrar(L('Cabo reparado: as ilhas trocam as novidades e voltam a concordar.', 'Cable repaired: the islands exchange news and agree again.')); }
    else registrar(L('Cabo cortado: A e B continuam de pé, mas não se falam.', 'Cable cut: A and B stay up, but can\'t talk.'), 'nao');
    atualizar();
  } });
  const btnVender = h('button', { type: 'button', class: 'btn alt', 'data-acao': 'vender', onclick: () => {
    if (lugaresA <= 0) { registrar(L('Ilha A: não há mais lugares para vender.', 'Island A: no more seats to sell.')); return; }
    lugaresA--; vendeu = true;
    if (!cortado) lugaresB = lugaresA;
    registrar(L(`Ilha A vendeu o último lugar. ${cortado ? 'A ilha B não ficou sabendo.' : 'A ilha B recebeu a venda na hora.'}`, `Island A sold the last seat. ${cortado ? 'Island B didn\'t hear about it.' : 'Island B got the sale instantly.'}`));
    atualizar();
  } }, L('Vender o último lugar na ilha A', 'Sell the last seat on island A'));
  const btnConsultar = h('button', { type: 'button', class: 'btn', 'data-acao': 'consultar', onclick: () => {
    const r = M.particao(modo, cortado, lugaresA, lugaresB);
    if (!r.respondeB) registrar(L('Ilha B: “Não consigo confirmar com a ilha A agora. Tente de novo em alguns minutos.”', 'Island B: “I can\'t confirm with island A right now. Try again in a few minutes.”'), 'aviso');
    else registrar(L(`Ilha B: “Há ${r.valor} lugar(es) no barco das 9h.”${r.atual ? '' : ' (Dado velho: o lugar já foi vendido em A.)'}`, `Island B: “There are ${r.valor} seat(s) on the 9 am boat.”${r.atual ? '' : ' (Stale data: the seat was already sold on A.)'}`), r.atual ? 'ok' : 'nao');
    if (cortado && vendeu) viu[modo === 'cp' ? 'viuCP' : 'viuAP'] = 1;
    atualizar();
  } }, L('Perguntar na ilha B: ainda há lugar?', 'Ask island B: are there seats left?'));
  const ctlModo = radios({ chave: 'modo', rotulo: L('Durante um corte, a ilha B…', 'During a cut, island B…'), valor: modo, aoMudar: v => { modo = v; atualizar(); },
    opcoes: [{ v: 'cp', t: L('para e espera (consistência)', 'stops and waits (consistency)') }, { v: 'ap', t: L('segue respondendo (disponibilidade)', 'keeps answering (availability)') }] });
  function atualizar() {
    btnCabo.textContent = cortado ? L('Reparar o cabo', 'Repair the cable') : L('Cortar o cabo', 'Cut the cable');
    btnCabo.setAttribute('aria-pressed', String(cortado));
    const W = 640, H = 200, svg = s('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' });
    svg.append(ilhaPapel(150, 110, 170, { rotulo: L(`ilha A · ${lugaresA} lugar(es)`, `island A · ${lugaresA} seat(s)`) }), ilhaPapel(490, 110, 170, { rotulo: L(`ilha B · ${lugaresB} lugar(es)`, `island B · ${lugaresB} seat(s)`) }));
    svg.append(cupula(150, 102), cupula(490, 102), torre(110, 104), torre(530, 104));
    if (cortado) svg.append(s('path', { d: 'M240 96 Q 290 120 312 104', stroke: COR.grafite, 'stroke-width': 3, fill: 'none' }), s('path', { d: 'M328 112 Q 350 96 400 96', stroke: COR.grafite, 'stroke-width': 3, fill: 'none' }),
      s('path', { d: 'M312 98 l8 4 l-6 4 l8 4', stroke: COR.laranja, 'stroke-width': 2.4, fill: 'none' }));
    else svg.append(s('path', { d: 'M240 96 Q 320 128 400 96', stroke: COR.grafite, 'stroke-width': 3, fill: 'none' }));
    limpar(desenho).append(svg);
    meta(viu);
  }
  const el = h('div', { class: 'bancada-particao' }, seloSim(), desenho, h('div', { class: 'part-controles' }, btnCabo, btnVender, ctlModo, btnConsultar), h('h3', { class: 'small' }, L('O que aconteceu', 'What happened')), diario, metaCx);
  atualizar();
  return { el, pronta: () => M.cumpreTodas(viu, def.meta?.conds || []) };
}

// =====================================================================
// 6. Quórum: N réplicas; quantas confirmam a escrita (W) e quantas respondem a leitura (R)
// =====================================================================
function quorum(def, ctx) {
  const q = { N: 3, W: 1, R: 1, ...def.inicial };
  const ajusta = new Set(def.ajustes || ['W', 'R']);
  const desenho = h('div', { class: 'grafico-moldura' });
  const estado = h('div', { 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const ctl = ['N', 'W', 'R'].filter(k => ajusta.has(k)).map(k => passo({ chave: k, rotulo: { N: L('Réplicas (N)', 'Replicas (N)'), W: L('Confirmam a escrita (W)', 'Confirm the write (W)'), R: L('Respondem a leitura (R)', 'Answer the read (R)') }[k], valor: q[k], min: 1, max: k === 'N' ? 7 : q.N, aoMudar: v => { q[k] = v; atualizar(); } }));
  function atualizar() {
    const r = M.quorum(q.N, q.W, q.R);
    const W = 640, H = 210, svg = s('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' });
    const passoX = Math.min(130, (W - 80) / q.N);
    const x0 = W / 2 - passoX * (q.N - 1) / 2;
    for (let i = 0; i < q.N; i++) {
      const x = x0 + i * passoX, escreve = i < q.W, le = i >= q.N - q.R;
      if (escreve) svg.append(s('rect', { x: x - 34, y: 30, width: 68, height: 12, fill: COR.laranja, rx: 2 }));
      if (le) svg.append(s('rect', { x: x - 34, y: 160, width: 68, height: 12, fill: COR.ardosia, rx: 2 }));
      svg.append(cupula(x, 120, escreve ? COR.laranja : COR.papel), s('text', { x, y: 145, 'text-anchor': 'middle', class: 'g-num' }, L(`réplica ${i + 1}`, `replica ${i + 1}`)));
      if (escreve && le) svg.append(s('path', { d: `M${x - 6} 88 l5 6 l10 -12`, stroke: COR.grafite, 'stroke-width': 3, fill: 'none' }));
    }
    svg.append(s('text', { x: 18, y: 40, class: 'g-rot' }, 'W'), s('text', { x: 18, y: 170, class: 'g-rot' }, 'R'));
    limpar(desenho).append(svg);
    limpar(estado).append(painelStats([
      ['W + R', `${q.W} + ${q.R} = ${q.W + q.R} ${q.W + q.R > q.N ? '>' : '≤'} ${q.N}`, r.consistente ? 'destaque' : 'alerta'],
      [L('Leitura', 'Reads'), r.consistente ? L('sempre vê a escrita mais recente', 'always see the latest write') : L('pode ver dado velho', 'may see stale data')],
      [L('Escrita aguenta', 'Writes survive'), L(`${r.toleraEscrita} réplica(s) caída(s)`, `${r.toleraEscrita} replica(s) down`)],
      [L('Leitura aguenta', 'Reads survive'), L(`${r.toleraLeitura} réplica(s) caída(s)`, `${r.toleraLeitura} replica(s) down`)]]),
      h('p', { class: 'small' }, r.consistente ? L(`Os grupos se cruzam em pelo menos ${q.W + q.R - q.N} réplica(s) (marcadas com ✓ no desenho).`, `The groups overlap on at least ${q.W + q.R - q.N} replica(s) (ticked in the drawing).`) : L('Os grupos podem não se cruzar: a leitura pode cair só em réplicas que ainda não receberam a escrita.', 'The groups may not overlap: the read may land only on replicas that haven\'t received the write yet.')));
    meta(r);
  }
  const el = h('div', { class: 'bancada-quorum' }, seloSim(), desenho, h('div', { class: 'esc-grupo' }, ctl.map(c => c.el)), estado, metaCx);
  atualizar();
  return { el, pronta: () => M.cumpreTodas(M.quorum(q.N, q.W, q.R), def.meta?.conds || []) };
}

// =====================================================================
// 7. Disponibilidade: peças em série, cada uma com cópias em paralelo
// =====================================================================
function disponibilidade(def, ctx) {
  const itens = def.itens.map(it => ({ ...it }));
  const estado = h('div', { 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const cadeia = h('ol', { class: 'disp-cadeia' });
  const linhas = itens.map((it, i) => {
    const camada = h('span', { class: 'disp-camada' });
    const ctl = passo({ chave: `copias-${i}`, rotulo: L(`Cópias: ${tx(it.nome)}`, `Copies: ${tx(it.nome)}`), valor: it.n, min: 1, max: it.max || 3, aoMudar: v => { it.n = v; atualizar(); } });
    const li = h('li', { class: 'disp-elo' }, h('p', { class: 'disp-nome' }, tx(it.nome)), h('p', { class: 'small' }, L(`cada cópia: ${f(it.a * 100, 2)}% · ${it.preco} por mês`, `each copy: ${f(it.a * 100, 2)}% · ${it.preco} a month`)), ctl.el, camada);
    cadeia.append(li);
    return { it, camada, li };
  });
  function atualizar() {
    linhas.forEach(({ it, camada, li }) => {
      const a = (1 - (1 - it.a) ** it.n) * 100;
      camada.textContent = L(`camada: ${f(a, 4)}%`, `layer: ${f(a, 4)}%`);
      li.style.setProperty('--copias', it.n);
    });
    const r = M.disponibilidade(itens);
    const stats = { disp: Math.floor(r.disp * 10000) / 10000, foraMin: r.foraMin, custo: r.custo };
    limpar(estado).append(painelStats([[L('Disponibilidade total', 'Total availability'), `${f(stats.disp, 3)}%`, 'destaque'], [L('Fora do ar por mês', 'Down per month'), minutos(r.foraMin)], [L('Custo por mês', 'Cost per month'), cred(r.custo)]]));
    meta(stats);
  }
  const el = h('div', { class: 'bancada-disp' }, seloSim(), h('p', { class: 'small' }, L('O pedido passa pelas peças em ordem (série); cópias de uma mesma peça se substituem (paralelo).', 'The request passes through the parts in order (series); copies of the same part stand in for each other (parallel).')), cadeia, estado, metaCx);
  atualizar();
  return { el, pronta: () => { const r = M.disponibilidade(itens); return M.cumpreTodas({ disp: Math.floor(r.disp * 10000) / 10000, custo: r.custo }, def.meta?.conds || []); } };
}

// =====================================================================
// 8. Orçamento de erros: escolher o SLO e ver o que sobra depois dos incidentes do mês
// =====================================================================
function orcamento(def, ctx) {
  let slo = def.inicial ?? def.slos[0];
  const desenho = h('div', { class: 'grafico-moldura' });
  const estado = h('div', { 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const ctl = radios({ chave: 'slo', rotulo: L('SLO do mês', 'Monthly SLO'), valor: String(slo), opcoes: def.slos.map(v => ({ v: String(v), t: `${f(v, v % 1 ? (String(v).split('.')[1].length) : 0)}%` })), aoMudar: v => { slo = Number(v); atualizar(); } });
  function atualizar() {
    const r = M.orcamento(slo, def.incidentes);
    const W = 640, H = 120, x0 = 20, x1 = W - 20;
    const maxV = Math.max(r.orcamento, r.gasto) * 1.1 || 1;
    const X = v => x0 + (x1 - x0) * v / maxV;
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' });
    svg.append(s('rect', { x: x0, y: 22, width: X(r.orcamento) - x0, height: 28, fill: tom(COR.ardosia, 1.5), stroke: COR.ardosia }), s('text', { x: x0, y: 16, class: 'g-num' }, L(`orçamento: ${f(r.orcamento, 1)} min`, `budget: ${f(r.orcamento, 1)} min`)));
    let acc = 0;
    def.incidentes.forEach((m, i) => { svg.append(s('rect', { x: X(acc), y: 66, width: X(acc + m) - X(acc), height: 28, fill: i % 2 ? COR.mostarda : COR.laranja, stroke: COR.grafite, 'stroke-width': .8 })); acc += m; });
    svg.append(s('text', { x: x0, y: 112, class: 'g-num' }, L(`gasto: ${f(r.gasto, 0)} min (${def.incidentes.join(' + ')})`, `spent: ${f(r.gasto, 0)} min (${def.incidentes.join(' + ')})`)));
    svg.append(s('line', { x1: X(r.orcamento), x2: X(r.orcamento), y1: 14, y2: 100, stroke: COR.grafite, 'stroke-width': 2, 'stroke-dasharray': '4 3' }));
    limpar(desenho).append(svg);
    limpar(estado).append(painelStats([[L('Orçamento', 'Budget'), L(`${f(r.orcamento, 1)} min`, `${f(r.orcamento, 1)} min`)], [L('Gasto', 'Spent'), `${f(r.gasto, 0)} min`],
      [L('Sobra', 'Left'), r.restante >= 0 ? `${f(r.restante, 1)} min` : L(`estourou ${f(-r.restante, 1)} min`, `over by ${f(-r.restante, 1)} min`), r.restante >= 0 ? 'destaque' : 'alerta']]));
    meta({ restante: Math.round(r.restante * 100) / 100, slo });
  }
  const el = h('div', { class: 'bancada-orcamento' }, seloSim(), ctl, desenho, estado, metaCx);
  atualizar();
  return { el, pronta: () => M.cumpreTodas({ restante: Math.round(M.orcamento(slo, def.incidentes).restante * 100) / 100, slo }, def.meta?.conds || []) };
}

// =====================================================================
// 9. Recuperação: backup, PITR, réplica e teste de restauração diante de um incidente
// =====================================================================
const NOME_METODO = { replica: () => L('a réplica assume', 'the replica takes over'), pitr: () => L('recuperação a um ponto no tempo', 'point-in-time recovery'), backup: () => L('restaurar o último backup', 'restore the last backup'), nenhum: () => L('nada a restaurar', 'nothing to restore') };
function recuperacao(def, ctx) {
  const p = { backup: 24, pitr: false, replica: 'nenhuma', testado: false, ...def.inicial, incidente: def.incidente, hora: def.hora, tamanhoGB: def.tamanhoGB };
  const op = new Set(def.opcoes || ['backup']);
  const desenho = h('div', { class: 'grafico-moldura' });
  const estado = h('div', { 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const controles = h('div', { class: 'rec-controles' },
    op.has('backup') ? radios({ chave: 'backup', rotulo: L('Backup', 'Backup'), valor: String(p.backup), aoMudar: v => { p.backup = Number(v); atualizar(); },
      opcoes: [{ v: '0', t: L('nenhum', 'none') }, { v: '24', t: L('diário', 'daily') }, { v: '12', t: L('a cada 12 h', 'every 12 h') }, { v: '6', t: L('a cada 6 h', 'every 6 h') }, { v: '1', t: L('de hora em hora', 'hourly') }] }) : null,
    op.has('pitr') ? caixaMarcar({ chave: 'pitr', rotulo: L('Recuperação a um ponto no tempo (PITR)', 'Point-in-time recovery (PITR)'), valor: p.pitr, aoMudar: v => { p.pitr = v; atualizar(); } }) : null,
    op.has('replica') ? radios({ chave: 'replica', rotulo: L('Réplica em outra zona', 'Replica in another zone'), valor: p.replica, aoMudar: v => { p.replica = v; atualizar(); },
      opcoes: [{ v: 'nenhuma', t: L('nenhuma', 'none') }, { v: 'assincrona', t: L('assíncrona', 'asynchronous') }, { v: 'sincrona', t: L('síncrona', 'synchronous') }] }) : null,
    op.has('testado') ? caixaMarcar({ chave: 'testado', rotulo: L('Restauração ensaiada todo mês', 'Restore rehearsed every month'), valor: p.testado, aoMudar: v => { p.testado = v; atualizar(); } }) : null);
  const incidente = p.incidente === 'zona' ? L(`A zona do banco caiu ${p.hora} h depois da meia-noite.`, `The database's zone fell ${p.hora} h after midnight.`) : L(`Um erro corrompeu os dados às ${p.hora} h; a réplica copia o erro.`, `A mistake corrupted the data at ${p.hora}:00; the replica copies the mistake.`);
  function atualizar() {
    const r = M.recuperar(p);
    const W = 640, H = 150, x0 = 30, x1 = W - 30, hs = 24 + 6; // da meia-noite até 6 h depois do incidente
    const X = horas => x0 + (x1 - x0) * Math.max(0, Math.min(hs, horas)) / hs;
    const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, 'aria-hidden': 'true' });
    svg.append(s('line', { x1: x0, x2: x1, y1: 80, y2: 80, stroke: COR.grafite, 'stroke-width': 1.5 }));
    for (let hh = 0; hh <= hs; hh += 6) svg.append(s('text', { x: X(hh), y: 100, 'text-anchor': 'middle', class: 'g-num' }, `${hh % 24}h`));
    if (p.backup) for (let hh = 0; hh <= p.hora; hh += p.backup) svg.append(s('rect', { x: X(hh) - 3, y: 66, width: 6, height: 14, fill: COR.ardosia }));
    const rpoH = isFinite(r.rpo) ? r.rpo / 60 : p.hora, rtoH = isFinite(r.rto) ? r.rto / 60 : hs - p.hora;
    svg.append(s('rect', { x: X(p.hora - rpoH), y: 52, width: Math.max(2, X(p.hora) - X(p.hora - rpoH)), height: 10, fill: COR.laranja }),
      s('text', { x: X(p.hora) - 4, y: 46, 'text-anchor': 'end', class: 'g-num' }, L(`perde ${minutos(r.rpo)}`, `loses ${minutos(r.rpo)}`)));
    svg.append(s('rect', { x: X(p.hora), y: 112, width: Math.max(2, X(p.hora + rtoH) - X(p.hora)), height: 10, fill: COR.mostarda, stroke: COR.grafite, 'stroke-width': .6 }),
      s('text', { x: X(p.hora) + 4, y: 140, class: 'g-num' }, L(`fora do ar ${minutos(r.rto)}`, `down ${minutos(r.rto)}`)));
    svg.append(s('path', { d: `M${X(p.hora)} 30 L${X(p.hora)} 124`, stroke: COR.grafite, 'stroke-width': 2.5 }), s('path', { d: `M${X(p.hora) - 7} 26 l7 -12 l7 12 z`, fill: COR.laranja }));
    limpar(desenho).append(svg);
    limpar(estado).append(painelStats([
      [L('Perda de dados (RPO)', 'Data loss (RPO)'), minutos(r.rpo), 'destaque'], [L('Tempo até voltar (RTO)', 'Time to recover (RTO)'), minutos(r.rto), 'destaque'],
      [L('Como volta', 'How it recovers'), NOME_METODO[r.metodo]()], [L('Custo por mês', 'Cost per month'), cred(r.custo)]]),
      r.risco ? h('p', { class: 'aviso' }, L('Restauração nunca ensaiada: o tempo dobra e ela pode falhar.', 'Restore never rehearsed: the time doubles and it may fail.')) : null,
      p.pitr && !p.backup ? h('p', { class: 'aviso' }, L('O PITR aplica o registro de mudanças sobre um backup. Sem backup, falta o ponto de partida.', 'PITR applies the change log on top of a backup. With no backup, there is nowhere to start from.')) : null);
    meta({ rpo: r.rpo, rto: r.rto, custo: r.custo });
  }
  const el = h('div', { class: 'bancada-rec' }, seloSim(), h('p', { class: 'small' }, incidente, ' ', L(`Banco de ${p.tamanhoGB} GB.`, `${p.tamanhoGB} GB database.`)), desenho, controles, estado, metaCx);
  atualizar();
  return { el, pronta: () => { const r = M.recuperar(p); return M.cumpreTodas({ rpo: r.rpo, rto: r.rto, custo: r.custo }, def.meta?.conds || []); } };
}

// =====================================================================
// 10. Trace: a cascata de spans de um pedido; tocar no trecho que causa o problema
// =====================================================================
function trace(def, ctx) {
  const alvos = [].concat(def.alvo);
  let achou = 0;
  const detalhe = h('div', { class: 'trace-detalhe', 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const total = def.total || Math.max(...def.spans.map(x => x.ini + x.dur));
  const pais = {};
  def.spans.forEach((sp, i) => { pais[sp.id] = def.spans.slice(0, i).reverse().find(o => o.ini <= sp.ini && o.ini + o.dur >= sp.ini + sp.dur)?.id; });
  const nivel = id => (pais[id] ? 1 + nivel(pais[id]) : 0);
  const lista = h('ol', { class: 'trace-lista' }, def.spans.map(sp => {
    // posições pelo CSSOM (a CSP da página não aceita atributo style)
    const barra = h('span', { class: 'trace-barra' });
    barra.style.left = `${sp.ini / total * 100}%`;
    barra.style.width = `${Math.max(0.6, sp.dur / total * 100)}%`;
    const b = h('button', { type: 'button', 'data-span': sp.id, class: `trace-span${sp.erro ? ' erro' : ''}`, onclick: () => escolher(sp, b) },
      h('span', { class: 'trace-nome' }, sp.erro ? h('span', { class: 'trace-x', 'aria-hidden': 'true' }, '✕ ') : null, tx(sp.nome)),
      h('span', { class: 'trace-trilho', 'aria-hidden': 'true' }, barra),
      h('span', { class: 'trace-dur' }, `${f(sp.dur, 0)} ms`, sp.erro ? h('span', { class: 'visualmente-oculto' }, L(', com erro', ', with error')) : null));
    b.style.setProperty('--nivel', nivel(sp.id));
    return h('li', {}, b);
  }));
  function escolher(sp, b) {
    lista.querySelectorAll('.trace-span').forEach(x => x.classList.remove('escolhido'));
    b.classList.add('escolhido');
    const ok = alvos.includes(sp.id);
    const attrs = sp.attrs ? h('dl', { class: 'trace-attrs' }, Object.entries(sp.attrs).map(([k, v]) => h('div', {}, h('dt', {}, k), h('dd', {}, v)))) : null;
    limpar(detalhe).append(h('p', { class: 'trace-sel' }, h('strong', {}, tx(sp.nome)), ` · ${sp.servico} · ${L('começa em', 'starts at')} ${f(sp.ini, 0)} ms · ${f(sp.dur, 0)} ms`), attrs, h('p', { class: ok ? 'ok' : 'dica' }, tx(sp.fb)));
    if (ok) achou = 1; else ctx.aoErro?.(`trace:${sp.id}`);
    meta({ achou });
  }
  const el = h('div', { class: 'bancada-trace' }, seloSim(), h('p', { class: 'small' }, L(`Pedido inteiro: ${f(total, 0)} ms. Cada linha é um trecho (span); os recuados são filhos do trecho acima.`, `Whole request: ${f(total, 0)} ms. Each row is a leg (span); indented ones are children of the leg above.`)), lista, detalhe, metaCx);
  meta({ achou });
  return { el, pronta: () => achou === 1 };
}

// =====================================================================
// 11. Permissões: identidades × ações; deixar cada uma com exatamente o que precisa
// =====================================================================
function permissoes(def, ctx) {
  const dadas = Object.fromEntries(def.identidades.map(i => [i.id, new Set(def.inicial[i.id] || [])]));
  const estado = h('div', { 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const tabelaEl = h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': tx(def.titulo) || L('Permissões', 'Permissions') },
    h('table', { class: 'tab-dados tab-perm' },
      h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, L('identidade', 'identity')), def.acoes.map(a => h('th', { scope: 'col' }, tx(a.texto))))),
      h('tbody', {}, def.identidades.map(idt => h('tr', {}, h('th', { scope: 'row' }, tx(idt.texto)),
        def.acoes.map(a => h('td', {}, h('input', { type: 'checkbox', 'data-perm': `${idt.id}:${a.id}`, checked: dadas[idt.id].has(a.id) ? true : null, 'aria-label': `${tx(idt.texto)}: ${tx(a.texto)}`,
          onchange: e => { e.target.checked ? dadas[idt.id].add(a.id) : dadas[idt.id].delete(a.id); atualizar(); } }))))))));
  const conv = () => Object.fromEntries(Object.entries(dadas).map(([k, v]) => [k, [...v]]));
  function atualizar() {
    const r = M.avaliarPermissoes(conv(), def.precisa);
    limpar(estado).append(painelStats([[L('Permissões sobrando', 'Spare permissions'), String(r.excesso), r.excesso ? 'alerta' : 'destaque'], [L('Permissões faltando', 'Missing permissions'), String(r.faltando), r.faltando ? 'alerta' : 'destaque']]),
      r.faltando ? h('p', { class: 'aviso' }, L('Alguém ficou sem uma permissão de que precisa para trabalhar.', 'Someone is missing a permission they need to work.')) : null);
    meta(r);
  }
  const el = h('div', { class: 'bancada-perm' }, tabelaEl, estado, metaCx);
  atualizar();
  return { el, pronta: () => M.avaliarPermissoes(conv(), def.precisa).certo === 1 };
}

// =====================================================================
// 12. Custo do mês: tamanho, quantidade, horário e forma de pagar
// =====================================================================
const NOME_PAG = { demanda: () => L('sob demanda', 'on demand'), reservado: () => L('reservado (1 ano, −40%)', 'reserved (1 year, −40%)'), spot: () => L('spot (−70%, pode ser interrompido)', 'spot (−70%, can be interrupted)') };
function custo(def, ctx) {
  const c = { tamanho: 'm', n: 1, pagamento: 'demanda', agenda: false, ...def.inicial };
  const op = new Set(def.opcoes || ['tamanho', 'n', 'agenda', 'pagamento']);
  const estado = h('div', { 'aria-live': 'polite' });
  const metaCx = h('div', { class: 'meta-caixa' });
  const meta = vigiaMeta(def, ctx, metaCx);
  const trab = def.trabalho || { horasDia: 24, diasSemana: 7 };
  const params = () => ({ tamanho: c.tamanho, n: c.n, pagamento: c.pagamento, precisaVcpu: def.precisaVcpu, interrompivel: def.interrompivel,
    horasDia: c.agenda ? trab.horasDia : 24, diasSemana: c.agenda ? trab.diasSemana : 7 });
  const controles = h('div', { class: 'custo-controles' },
    op.has('tamanho') ? radios({ chave: 'tamanho', rotulo: L('Tamanho da máquina', 'Machine size'), valor: c.tamanho, aoMudar: v => { c.tamanho = v; atualizar(); },
      opcoes: Object.entries(M.TAMANHOS).map(([k, v]) => ({ v: k, t: L(`${{ p: 'pequena', m: 'média', g: 'grande' }[k]}: ${v.vcpu} vCPUs, ${f(v.preco, 2)}/h`, `${{ p: 'small', m: 'medium', g: 'large' }[k]}: ${v.vcpu} vCPUs, ${f(v.preco, 2)}/h`) })) }) : null,
    op.has('n') ? passo({ chave: 'n', rotulo: L('Quantidade', 'Quantity'), valor: c.n, min: 1, max: 6, aoMudar: v => { c.n = v; atualizar(); } }).el : null,
    op.has('agenda') ? caixaMarcar({ chave: 'agenda', rotulo: L(`Ligar só no horário do trabalho (${trab.horasDia} h × ${trab.diasSemana} dias)`, `Switch on only during the job (${trab.horasDia} h × ${trab.diasSemana} days)`), valor: c.agenda, aoMudar: v => { c.agenda = v; atualizar(); } }) : null,
    op.has('pagamento') ? radios({ chave: 'pagamento', rotulo: L('Forma de pagar', 'How to pay'), valor: c.pagamento, aoMudar: v => { c.pagamento = v; atualizar(); },
      opcoes: Object.keys(M.PAGAMENTO).map(k => ({ v: k, t: NOME_PAG[k]() })) }) : null);
  function atualizar() {
    const r = M.custoMensal(params());
    const stats = { ...r, custo: Math.round(r.custo * 10) / 10 };
    limpar(estado).append(painelStats([
      [L('Custo por mês', 'Cost per month'), cred(stats.custo), 'destaque'],
      [L('vCPUs', 'vCPUs'), L(`${r.vcpu} de ${def.precisaVcpu} necessárias`, `${r.vcpu} of ${def.precisaVcpu} needed`), r.capacidade ? null : 'alerta'],
      [L('Uso da capacidade', 'Capacity use'), `${f(r.utilizacao, 0)}%`]]),
      !r.capacidade ? h('p', { class: 'aviso' }, L('Faltam vCPUs: o trabalho não cabe nessa configuração.', 'Not enough vCPUs: the job doesn\'t fit this setup.')) : null,
      r.risco ? h('p', { class: 'aviso' }, L('Spot pode ser interrompido a qualquer momento, e este serviço não pode parar.', 'Spot can be interrupted at any moment, and this service can\'t stop.')) : null,
      c.pagamento === 'reservado' && c.agenda ? h('p', { class: 'aviso' }, L('Reservado cobra o mês inteiro, mesmo desligado.', 'Reserved charges for the whole month, even when off.')) : null);
    meta(stats);
  }
  const el = h('div', { class: 'bancada-custo' }, seloSim(), controles, estado, metaCx);
  atualizar();
  return { el, pronta: () => { const r = M.custoMensal(params()); return M.cumpreTodas({ ...r, custo: Math.round(r.custo * 10) / 10 }, def.meta?.conds || []); } };
}

const TIPOS = { tabela, classificar, arquipelago, escala, particao, quorum, disponibilidade, orcamento, recuperacao, trace, permissoes, custo };
export const tiposBancada = Object.keys(TIPOS);

export function criarBancada(def, ctx = {}) {
  const fn = TIPOS[def.tipo];
  if (!fn) throw new Error(`bancada desconhecida: ${def.tipo}`);
  const b = fn(def, { aoMeta: () => {}, ...ctx });
  b.el.classList.add('bancada-corpo');
  return b;
}
