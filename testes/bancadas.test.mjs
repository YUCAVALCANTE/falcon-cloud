// Confere cada bancada com meta das missões: o estado inicial NÃO cumpre a meta e existe ao menos
// uma configuração alcançável com os controles liberados que cumpre (busca exaustiva, com a mesma lógica do jogo).
//   node testes/bancadas.test.mjs
import { readFileSync, readdirSync } from 'node:fs';
import * as M from '../js/jogo/logica.js';
import { ESPACO, STATS, INICIAL } from './solucoes.mjs';

const DIR = new URL('../conteudo/missoes/', import.meta.url);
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
// O PITR aplica o registro de mudanças sobre um backup: sem backup, não recupera nada
const caso = { replica: 'sincrona', testado: true, incidente: 'corrupcao', hora: 15, tamanhoGB: 200 };
conferidas++;
if (M.recuperar({ ...caso, backup: 0, pitr: true }).rpo !== Infinity || M.recuperar({ ...caso, backup: 24, pitr: true }).rpo > 1) { falhas++; console.log('✗ PITR precisa de um backup de partida'); }
console.log(falhas ? `${falhas} problema(s) em ${conferidas} bancadas` : `${conferidas} bancadas com meta alcançável e estado inicial que não a cumpre`);
process.exit(falhas ? 1 : 0);
