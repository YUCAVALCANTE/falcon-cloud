// Confere cada bancada com meta das missões: o estado inicial NÃO cumpre a meta e existe ao menos
// uma configuração alcançável com os controles liberados que cumpre (busca exaustiva, com a mesma lógica do jogo).
//   node testes/bancadas.test.mjs
import { readFileSync, readdirSync } from 'node:fs';
import * as M from '../js/jogo/logica.js';

const DIR = new URL('../conteudo/missoes/', import.meta.url);
const prod = (...listas) => listas.reduce((acc, l) => acc.flatMap(a => l.map(b => [...a, b])), [[]]);
const subconj = arr => arr.reduce((acc, x) => acc.concat(acc.map(s => [...s, x])), [[]]);

const ESPACO = {
  arquipelago(def) {
    const z = def.zonas || ['A', 'B', 'C'], tr = new Set(def.travar || []), i = def.inicial;
    const appsOp = tr.has('apps') ? [i.apps] : prod(...z.map(() => [0, 1, 2, 3])).map(v => Object.fromEntries(z.map((k, j) => [k, v[j]])));
    const lbOp = tr.has('lb') ? [i.lb] : [...z, 'regional'];
    const bancoOp = tr.has('banco') ? [i.banco] : z;
    const repOp = tr.has('replicas') ? [i.replicas] : subconj(z);
    const foOp = tr.has('failover') ? [i.failover] : [false, true];
    const out = [];
    for (const apps of appsOp) for (const lb of lbOp) for (const banco of bancoOp) for (const replicas of repOp) for (const failover of foOp) {
      if (banco && replicas.includes(banco)) continue;
      out.push({ ...i, apps, lb, banco, replicas, failover });
    }
    return out;
  },
  escala(def) {
    const base = { carga: M.CURVAS[def.curva], cap: def.cap, preco: def.preco, precoFuncao: def.precoFuncao, atraso: def.atraso ?? 1, filaMax: def.filaMax, modo: 'fixo', n: 1, min: 1, max: 6, alvo: .7, fila: false, ...def.inicial };
    const out = [];
    for (const modo of def.modos || ['fixo']) {
      const filas = def.filaOpcao ? [false, true] : [base.fila];
      if (modo === 'fixo') for (let n = 1; n <= 12; n++) for (const fila of filas) out.push({ ...base, modo, n, fila });
      if (modo === 'funcao') out.push({ ...base, modo });
      if (modo === 'auto') for (let min = 1; min <= 8; min++) for (let max = min; max <= 14; max++) for (const alvo of [.5, .6, .7, .8, .9]) for (const fila of filas) out.push({ ...base, modo, min, max, alvo, fila });
    }
    return out;
  },
  quorum(def) {
    const i = { N: 3, W: 1, R: 1, ...def.inicial }, aj = new Set(def.ajustes || ['W', 'R']);
    const out = [];
    for (let W = 1; W <= i.N; W++) for (let R = 1; R <= i.N; R++) if ((aj.has('W') || W === i.W) && (aj.has('R') || R === i.R)) out.push({ ...i, W, R });
    return out;
  },
  disponibilidade(def) {
    return prod(...def.itens.map(it => Array.from({ length: it.max || 3 }, (_, k) => k + 1))).map(ns => def.itens.map((it, j) => ({ ...it, n: ns[j] })));
  },
  orcamento: def => def.slos,
  recuperacao(def) {
    const op = new Set(def.opcoes), i = { backup: 24, pitr: false, replica: 'nenhuma', testado: false, ...def.inicial };
    const out = [];
    for (const backup of op.has('backup') ? [0, 24, 12, 6, 1] : [i.backup]) for (const pitr of op.has('pitr') ? [false, true] : [i.pitr])
      for (const replica of op.has('replica') ? ['nenhuma', 'assincrona', 'sincrona'] : [i.replica]) for (const testado of op.has('testado') ? [false, true] : [i.testado])
        out.push({ backup, pitr, replica, testado, incidente: def.incidente, hora: def.hora, tamanhoGB: def.tamanhoGB });
    return out;
  },
  permissoes(def) { return [Object.fromEntries(Object.entries(def.precisa))]; }, // a resposta exata existe por construção
  custo(def) {
    const op = new Set(def.opcoes), i = { tamanho: 'm', n: 1, pagamento: 'demanda', agenda: false, ...def.inicial };
    const out = [];
    for (const tamanho of op.has('tamanho') ? ['p', 'm', 'g'] : [i.tamanho]) for (let n = 1; n <= 6; n++) if (op.has('n') || n === i.n)
      for (const agenda of op.has('agenda') ? [false, true] : [i.agenda]) for (const pagamento of op.has('pagamento') ? ['demanda', 'reservado', 'spot'] : [i.pagamento])
        out.push({ tamanho, n, pagamento, agenda });
    return out;
  },
};
const STATS = {
  arquipelago: c => M.resumoArquipelago(c),
  escala: p => { const r = M.simularEscala(p); return { perdidas: Math.round(r.perdidas * 100) / 100, custo: Math.round(r.custo * 100) / 100, espera: Math.round(r.espera) }; },
  quorum: q => M.quorum(q.N, q.W, q.R),
  disponibilidade: itens => { const r = M.disponibilidade(itens); return { disp: Math.floor(r.disp * 10000) / 10000, custo: r.custo }; },
  orcamento: (slo, def) => ({ restante: Math.round(M.orcamento(slo, def.incidentes).restante * 100) / 100, slo }),
  recuperacao: p => M.recuperar(p),
  permissoes: (dadas, def) => M.avaliarPermissoes(dadas, def.precisa),
  custo: (c, def) => { const t = def.trabalho || { horasDia: 24, diasSemana: 7 }; const r = M.custoMensal({ ...c, precisaVcpu: def.precisaVcpu, interrompivel: def.interrompivel, horasDia: c.agenda ? t.horasDia : 24, diasSemana: c.agenda ? t.diasSemana : 7 }); return { ...r, custo: Math.round(r.custo * 10) / 10 }; },
};
const INICIAL = {
  arquipelago: def => ({ replicas: [], ...def.inicial }),
  escala: def => ESPACO.escala({ ...def, modos: [def.inicial.modo] }).find(p => ['n', 'min', 'max', 'alvo'].every(k => def.inicial[k] == null || p[k] === def.inicial[k]) && p.fila === (def.inicial.fila || false)),
  quorum: def => ({ N: 3, W: 1, R: 1, ...def.inicial }),
  disponibilidade: def => def.itens,
  orcamento: def => def.inicial,
  recuperacao: def => ({ backup: 24, pitr: false, replica: 'nenhuma', testado: false, ...def.inicial, incidente: def.incidente, hora: def.hora, tamanhoGB: def.tamanhoGB }),
  permissoes: def => def.inicial,
  custo: def => ({ tamanho: 'm', n: 1, pagamento: 'demanda', agenda: false, ...def.inicial }),
};

let falhas = 0, conferidas = 0;
for (const arq of readdirSync(DIR).filter(x => x.endsWith('.json'))) {
  const m = JSON.parse(readFileSync(new URL(arq, DIR)));
  [...m.etapas, m.transferencia].forEach((et, k) => {
    const def = et.bancada;
    if (!def?.meta?.conds || !ESPACO[def.tipo]) return;
    conferidas++;
    const conds = def.meta.conds, st = x => STATS[def.tipo](x, def);
    const ini = INICIAL[def.tipo](def);
    if (M.cumpreTodas(st(ini), conds)) { falhas++; console.log(`✗ ${m.id} etapa ${k + 1}: o estado inicial já cumpre a meta`); }
    const ok = ESPACO[def.tipo](def).filter(x => M.cumpreTodas(st(x), conds));
    if (!ok.length) { falhas++; console.log(`✗ ${m.id} etapa ${k + 1} (${def.tipo}): nenhuma configuração alcança a meta`); }
  });
}
// particao e trace: metas de ação (ver os dois modos, tocar no alvo); confere que o alvo existe
for (const arq of readdirSync(DIR).filter(x => x.endsWith('.json'))) {
  const m = JSON.parse(readFileSync(new URL(arq, DIR)));
  for (const et of [...m.etapas, m.transferencia]) if (et.bancada?.tipo === 'trace') {
    conferidas++;
    const ids = et.bancada.spans.map(s => s.id);
    if (![].concat(et.bancada.alvo).every(a => ids.includes(a))) { falhas++; console.log(`✗ ${m.id}: alvo do trace não existe`); }
  }
}
console.log(falhas ? `${falhas} problema(s) em ${conferidas} bancadas` : `${conferidas} bancadas com meta alcançável e estado inicial que não a cumpre`);
process.exit(falhas ? 1 : 0);
