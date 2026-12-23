// Falcon.cloud: regras puras (sem tela), testadas no Node em testes/logica.test.mjs.
// Simuladores do Arquipélago Cirrus: zonas que caem, carga ao longo do dia, quórum, disponibilidade composta,
// orçamento de erros, backup e restauração, custos e permissões. Preços e números são fictícios e parametrizados.

// ---------- sorteio reproduzível (mulberry32) ----------
export function rng(semente = 1) {
  let a = semente >>> 0;
  return () => {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------- números ----------
export function fmt(x, casas = 1, lang = 'pt') {
  if (x == null || Number.isNaN(x)) return '—';
  if (!isFinite(x)) return '∞';
  const s = (Math.round(x * 10 ** casas) / 10 ** casas).toFixed(casas).replace(/\.0+$|(\.\d*?)0+$/, '$1');
  const [int, dec] = s.split('.');
  const mil = lang === 'en' ? ',' : '.';
  const int2 = int.replace(/\B(?=(\d{3})+(?!\d))/g, mil);
  return dec ? `${int2}${lang === 'en' ? '.' : ','}${dec}` : int2;
}
export function lerNumero(txt) {
  let s = String(txt ?? '').trim().replace(/\s/g, '').replace(/%$/, '');
  if (/^\d{1,3}(\.\d{3})+(,\d+)?$/.test(s)) s = s.replace(/\./g, ''); // 1.200,5 (PT)
  else if (/^\d{1,3}(,\d{3})+(\.\d+)?$/.test(s)) s = s.replace(/,/g, ''); // 1,200.5 (EN)
  s = s.replace(',', '.');
  if (!/^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)) return null;
  return Number(s);
}
export function conferirNumero(txt, resp) {
  const x = lerNumero(txt);
  if (x == null) return { ok: false, motivo: 'invalido' };
  const alvo = resp.valor;
  const tol = resp.tol ?? 0.05;
  if (Math.abs(x - alvo) <= tol + 1e-9) return { ok: true, x, alvo };
  const erro = (resp.erros || []).find(e => Math.abs(x - e.valor) <= (e.tol ?? tol) + 1e-9);
  return { ok: false, motivo: erro ? 'conhecido' : 'longe', erro, x, alvo };
}

// ---------- metas das bancadas ----------
// { stat, op: '>=' | '<=' | '=' , valor }
export function cumpre(stats, cond) {
  const x = stats[cond.stat];
  if (x == null || Number.isNaN(x)) return false;
  if (cond.op === '>=') return x >= cond.valor - 1e-9;
  if (cond.op === '<=') return x <= cond.valor + 1e-9;
  if (cond.op === '=') return Math.abs(x - cond.valor) <= (cond.tol ?? 1e-9);
  return false;
}
export const cumpreTodas = (stats, conds = []) => conds.every(c => cumpre(stats, c));

// =====================================================================
// 1. Arquipélago: peças espalhadas por zonas; uma zona cai; o serviço continua?
// config: { apps: {A:2,B:0,C:0}, lb: 'A' | 'regional' | null, banco: 'A', replicas: ['B'], failover: bool, minApps: 1 }
// =====================================================================
export const PRECO_ARQ = { app: 120, lbZonal: 25, lbRegional: 40, banco: 260, replica: 260 };
export function custoArquipelago(c, preco = PRECO_ARQ) {
  const apps = Object.values(c.apps || {}).reduce((s, n) => s + n, 0);
  let total = apps * preco.app;
  if (c.lb === 'regional') total += preco.lbRegional; else if (c.lb) total += preco.lbZonal;
  if (c.banco) total += preco.banco;
  total += (c.replicas || []).length * preco.replica;
  return total;
}
// O que acontece quando a zona z cai (z = null: nada caiu)
export function simularQueda(c, z) {
  const zonas = Object.keys(c.apps || {});
  const appsVivos = zonas.filter(k => k !== z).reduce((s, k) => s + (c.apps[k] || 0), 0);
  const lbVivo = c.lb === 'regional' || (c.lb && c.lb !== z) || (!c.lb && appsVivos > 0 && c.semLb);
  const bancoPrimario = !!c.banco && c.banco !== z;
  const replicaViva = (c.replicas || []).some(r => r !== z);
  const bancoVivo = !c.banco && !c.precisaBanco ? true : bancoPrimario || (c.failover && replicaViva);
  const minimo = c.minApps ?? 1;
  const motivos = [];
  if (appsVivos < minimo) motivos.push(appsVivos === 0 ? 'apps' : 'capacidade');
  if (!lbVivo) motivos.push('lb');
  if (!bancoVivo) motivos.push(!c.banco ? 'semBanco' : replicaViva ? 'semFailover' : 'banco');
  const rto = !motivos.length ? (bancoPrimario || !c.banco ? 0 : 60) : null; // segundos de troca (failover)
  return { de_pe: motivos.length === 0, motivos, appsVivos, rto };
}
export function resumoArquipelago(c) {
  const zonas = Object.keys(c.apps || {});
  const quedas = Object.fromEntries(zonas.map(z => [z, simularQueda(c, z)]));
  const tolera = zonas.filter(z => quedas[z].de_pe).length;
  const normal = simularQueda(c, null);
  return { custo: custoArquipelago(c), tolera, zonas: zonas.length, de_pe: normal.de_pe ? 1 : 0, todas: tolera === zonas.length && normal.de_pe ? 1 : 0,
    apps: zonas.reduce((s, z) => s + (c.apps[z] || 0), 0), quedas };
}

// =====================================================================
// 2. Escala: carga de 24 horas contra capacidade (fixa, automática ou função) com fila opcional
// def: { carga: [req/s ×24], cap: req/s por instância, preco: por instância-hora, precoFuncao: por milhão de req,
//        modo: 'fixo' | 'auto' | 'funcao', n, min, max, alvo (0-1), atraso (h), fila: bool, filaMax (req) }
// =====================================================================
export function simularEscala(p) {
  const carga = p.carga, cap = p.cap || 100, H = carga.length;
  const atraso = p.atraso ?? 1;
  let fila = 0, perdidas = 0, total = 0, instHoras = 0, ocioso = 0, capTotal = 0, esperaMax = 0;
  const capacidade = [], instancias = [];
  let n = p.modo === 'fixo' ? p.n : Math.max(p.min ?? 1, 1);
  const historico = [];
  for (let h = 0; h < H; h++) {
    const chegam = carga[h] * 3600;
    total += chegam;
    if (p.modo === 'funcao') {
      capacidade.push(carga[h]); instancias.push(0);
      continue;
    }
    if (p.modo === 'auto') {
      const base = atraso === 0 ? carga[h] : historico.length >= atraso ? historico[historico.length - atraso] : carga[0];
      const desejado = Math.ceil(base / (cap * (p.alvo ?? 0.7)));
      n = Math.min(p.max ?? 10, Math.max(p.min ?? 1, desejado));
    }
    historico.push(carga[h]);
    const capHora = n * cap * 3600;
    capacidade.push(n * cap); instancias.push(n);
    instHoras += n;
    capTotal += capHora;
    let atender = chegam + fila;
    if (atender <= capHora) { ocioso += capHora - atender; fila = 0; }
    else {
      const sobra = atender - capHora;
      if (p.fila) {
        const cabe = Math.min(sobra, p.filaMax ?? Infinity);
        fila = cabe; perdidas += sobra - cabe;
      } else { fila = 0; perdidas += sobra; }
    }
    if (fila > 0) esperaMax = Math.max(esperaMax, fila / Math.max(1, capHora) * 60); // minutos para esvaziar
  }
  if (p.fila) perdidas += 0; // o que sobra na fila no fim do dia ainda será atendido
  const custo = p.modo === 'funcao'
    ? total / 1e6 * (p.precoFuncao ?? 2)
    : instHoras * (p.preco ?? 1);
  return {
    perdidas: total ? perdidas / total * 100 : 0, // %
    ociosidade: capTotal ? ocioso / capTotal * 100 : 0, // %
    custo, espera: esperaMax, instHoras, capacidade, instancias, picoInst: Math.max(0, ...instancias),
    filaFinal: fila,
  };
}
// Curvas de carga prontas (req/s por hora), para as missões
export const CURVAS = {
  // escritório: sobe às 9h, almoço, cai à noite
  escritorio: [20, 15, 12, 10, 10, 15, 40, 120, 260, 320, 340, 330, 250, 300, 340, 330, 300, 220, 120, 70, 50, 40, 30, 25],
  // a feira de Cirrus: pico curto e forte às 20h
  feira: [30, 25, 20, 20, 20, 25, 40, 80, 120, 140, 150, 150, 160, 150, 150, 160, 180, 240, 420, 680, 900, 520, 200, 80],
  // estável o dia todo
  estavel: Array(24).fill(200),
  // lote noturno de relatórios
  lote: [600, 600, 600, 600, 20, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10],
  // eventual: quase nada, com rajadas
  rajadas: [0, 0, 0, 0, 0, 0, 2, 0, 0, 30, 0, 0, 1, 0, 0, 0, 25, 0, 0, 0, 3, 0, 0, 0],
};

// =====================================================================
// 3. Quórum: N réplicas, escrita confirma em W, leitura consulta R
// =====================================================================
export function quorum(N, W, R) {
  return { N, W, R, consistente: W + R > N ? 1 : 0, toleraEscrita: N - W, toleraLeitura: N - R, custo: N * 260 };
}
// Partição entre duas ilhas: modo 'cp' recusa responder do lado isolado; 'ap' responde com o valor que tem.
export function particao(modo, cortado, ultimoA, valorB) {
  if (!cortado) return { respondeB: true, valor: ultimoA, atual: true };
  if (modo === 'cp') return { respondeB: false, valor: null, atual: null };
  return { respondeB: true, valor: valorB, atual: valorB === ultimoA };
}

// =====================================================================
// 4. Disponibilidade composta: componentes em série; cada um pode ter cópias em paralelo
// itens: [{ a: 0.99, n: 1, preco }] → total = Π (1 − (1 − a)^n)
// =====================================================================
export const MIN_MES = 30 * 24 * 60; // 43.200 minutos num mês de 30 dias
export function disponibilidade(itens) {
  const total = itens.reduce((p, it) => p * (1 - (1 - it.a) ** Math.max(1, it.n)), 1);
  const custo = itens.reduce((s, it) => s + (it.preco || 0) * Math.max(1, it.n), 0);
  return { disp: total * 100, foraMin: (1 - total) * MIN_MES, custo };
}
// Orçamento de erros de um SLO numa janela (minutos)
export function orcamento(sloPct, incidentes = [], janela = MIN_MES) {
  const budget = (1 - sloPct / 100) * janela;
  const gasto = incidentes.reduce((s, m) => s + m, 0);
  return { orcamento: budget, gasto, restante: budget - gasto, usado: budget ? gasto / budget * 100 : Infinity };
}

// =====================================================================
// 5. Recuperação: backup periódico, réplica e restauração; um incidente às hh
// p: { backup: horas entre cópias (0 = sem), pitr: bool (log contínuo, aplicado sobre um backup), replica: 'nenhuma'|'assincrona'|'sincrona',
//      incidente: 'zona' | 'corrupcao', hora: horas desde o último backup, testado: bool, tamanhoGB }
// =====================================================================
export const PRECO_REC = { backupPorCopiaDia: 6, pitr: 40, assincrona: 260, sincrona: 340 };
export function recuperar(p) {
  const r = { rpo: Infinity, rto: Infinity, custo: 0, risco: 0, metodo: 'nenhum' };
  if (p.backup) r.custo += PRECO_REC.backupPorCopiaDia * (24 / p.backup);
  if (p.pitr) r.custo += PRECO_REC.pitr;
  if (p.replica === 'assincrona') r.custo += PRECO_REC.assincrona;
  if (p.replica === 'sincrona') r.custo += PRECO_REC.sincrona;
  const restauraMin = 30 + (p.tamanhoGB ?? 200) * 0.6; // copiar os dados de volta leva tempo
  // perda da zona: a réplica salva (se existir); senão, backup
  if (p.incidente === 'zona' && p.replica !== 'nenhuma') {
    r.rpo = p.replica === 'sincrona' ? 0 : 1; r.rto = 5; r.metodo = 'replica';
  } else if (p.pitr && p.backup) {
    r.rpo = 0.1; r.rto = restauraMin + 15; r.metodo = 'pitr';
  } else if (p.backup) {
    // corrupção: a réplica copia o erro; só o backup anterior ao incidente serve
    r.rpo = Math.min(p.hora ?? p.backup, p.backup) * 60; r.rto = restauraMin; r.metodo = 'backup';
  }
  // restauração nunca testada: o tempo dobra e pode falhar
  if (r.metodo !== 'replica' && r.metodo !== 'nenhum' && !p.testado) { r.rto *= 2; r.risco = 1; }
  return r;
}

// =====================================================================
// 6. Custos (FinOps): tamanho × quantidade × forma de pagamento; horas ligadas por mês
// =====================================================================
export const TAMANHOS = { p: { vcpu: 2, preco: 0.05 }, m: { vcpu: 4, preco: 0.10 }, g: { vcpu: 8, preco: 0.20 } };
export const PAGAMENTO = { demanda: 1, reservado: 0.6, spot: 0.3 };
export function custoMensal({ tamanho = 'm', n = 1, pagamento = 'demanda', horasDia = 24, diasSemana = 7, precisaVcpu = 0, interrompivel = true }) {
  const t = TAMANHOS[tamanho];
  const horasMes = pagamento === 'reservado' ? 730 : horasDia * diasSemana * 52 / 12; // reservado paga o mês inteiro
  const custo = t.preco * PAGAMENTO[pagamento] * n * horasMes;
  const vcpu = t.vcpu * n;
  return { custo, vcpu, sobra: vcpu - precisaVcpu, capacidade: vcpu >= precisaVcpu ? 1 : 0,
    risco: pagamento === 'spot' && !interrompivel ? 1 : 0, utilizacao: vcpu ? Math.min(100, precisaVcpu / vcpu * 100) : 0 };
}

// =====================================================================
// 7. Permissões: identidades × ações; o que cada uma precisa
// =====================================================================
export function avaliarPermissoes(dadas, precisa) {
  let excesso = 0, faltando = 0;
  for (const [quem, acoes] of Object.entries(precisa)) {
    const tem = new Set(dadas[quem] || []);
    for (const a of acoes) if (!tem.has(a)) faltando++;
    for (const a of tem) if (!acoes.includes(a)) excesso++;
  }
  for (const quem of Object.keys(dadas)) if (!(quem in precisa)) excesso += (dadas[quem] || []).length;
  return { excesso, faltando, certo: excesso === 0 && faltando === 0 ? 1 : 0 };
}

// ---------- calibração das previsões ----------
export function calibracao(previsoes) {
  const niveis = [1, 2, 3].map(conf => {
    const l = previsoes.filter(p => p.conf === conf);
    return { conf, total: l.length, certas: l.filter(p => p.certa).length };
  });
  const surpresas = previsoes.filter(p => p.conf === 3 && !p.certa).length;
  return { niveis, surpresas, total: previsoes.length };
}

// ---------- nível e XP ----------
// 1 Reconhecer: concluiu, mas abriu algum exemplo resolvido; 2 Aplicar: sem exemplo; 3 Transferir: e resolveu a transferência sem exemplo.
export function nivel(reg, totalEtapas) {
  if (!reg || !reg.concluida) return 0;
  const etapas = Object.values(reg.etapas || {});
  if (etapas.length < totalEtapas) return 0;
  if (etapas.some(e => e.demo)) return 1;
  return reg.transf && !reg.transf.demo ? 3 : 2;
}
export function xp(reg) {
  if (!reg) return 0;
  return Object.keys(reg.etapas || {}).length * 10 + (reg.transf ? 20 : 0);
}
