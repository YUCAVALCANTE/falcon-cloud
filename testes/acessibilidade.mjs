// Auditoria automática de acessibilidade do Finch.stat, no mesmo molde do Coral.py e do Silk.web:
// axe-core com as regras WCAG 2.0, 2.1 e 2.2 A/AA e as boas práticas, em todas as telas do jogo e nas páginas
// de texto, no computador, num celular emulado e numa tela de 320 px. Confere também rolagem horizontal (reflow),
// alvos menores que 24 px (links no meio do texto são exceção da WCAG 2.5.8), foco visível no teclado
// e o Finch parado com "reduzir movimento". Não substitui teste com leitor de tela nem com pessoas.
//
// Uso, com o repositório servido localmente (python3 -m http.server 8000):
//   npm i --no-save playwright axe-core
//   node testes/acessibilidade.mjs [http://localhost:8000/]
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { chromium, devices } = require('playwright');
const AXE = readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8');
const BASE = (process.argv[2] || 'http://localhost:8000/').replace(/\/?$/, '/');
const RAIZ = new URL('..', import.meta.url);
const ler = c => JSON.parse(readFileSync(new URL(c, RAIZ), 'utf8'));
const MUNDOS = ler('conteudo/mundos.json').mundos;
const IDS = MUNDOS.flatMap(m => m.missoes);
const DEF = Object.fromEntries(IDS.map(id => [id, ler(`conteudo/missoes/${id}.json`)]));

// Progresso de teste: missões 1 a 5 concluídas há 3 dias (o mapa mostra todos os estados e a revisão tem perguntas vencidas)
const dia = Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / 864e5);
const S = {
  v: 1, ajustes: { idioma: 'pt', textoMaior: false, contraste: false, animacoes: null, metricas: false },
  missoes: {}, licoes: {}, dias: [dia - 2, dia - 1, dia], meta: { porSemana: 3 }, revisao: {}, revisoes: [], antesVisto: true, diagnostico: false,
};
IDS.slice(0, 5).forEach(id => {
  const n = DEF[id].etapas.length;
  S.licoes[id] = true;
  S.missoes[id] = { etapas: Object.fromEntries([...Array(n)].map((_, i) => [i, { pista: 0, demo: false, em: Date.now() }])), transf: { pista: 0, demo: false, em: Date.now() },
    concluida: true, concluidaEm: Date.now() - 3 * 864e5, passo: 0, previsoes: { 0: { op: 0, conf: 3, certa: false } }, erros: [] };
});
S.licoes[IDS[5]] = true;

let problemas = 0, modoAtual = '';
async function auditar(p, nome) {
  await p.waitForTimeout(350);
  await p.waitForFunction(() => !document.querySelector('.pagina-vira'), null, { timeout: 3000 }).catch(() => {}); // espera a página terminar de virar
  await p.addScriptTag({ content: AXE });
  const v = await p.evaluate(async () => (await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'] } }))
    .violations.map(x => `${x.impact} ${x.id}: ${x.nodes.slice(0, 3).map(n => n.target.join(' ')).join(', ')}`));
  const sobra = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  const pequenos = await p.evaluate(() => [...document.querySelectorAll('button,a,summary,input,select,[role="slider"],[role="radio"]')]
    .filter(e => { const r = e.getBoundingClientRect(); const st = getComputedStyle(e); return r.width > 0 && st.visibility !== 'hidden' && !e.closest('.visualmente-oculto') && (r.width < 24 || r.height < 24) && !e.closest('p, li, td, dd'); })
    .map(e => (e.textContent || e.getAttribute('aria-label') || e.tagName).trim().slice(0, 30)));
  const erros = [...v, ...(sobra > 0 ? [`rolagem horizontal de ${sobra}px`] : []), ...pequenos.map(x => `alvo menor que 24px: ${x}`)];
  problemas += erros.length;
  console.log(`${erros.length ? '✗' : '✓'} ${nome}`);
  // PRINTS=pasta guarda uma imagem de cada tela auditada (para comparar antes e depois de mudanças visuais)
  if (process.env.PRINTS) await p.screenshot({ path: `${process.env.PRINTS}/${modoAtual}-${nome.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^\w]+/g, '-').replace(/^-|-$/g, '').toLowerCase()}.png` });
  erros.forEach(e => console.log('    ' + e));
}

// Foco visível: cada elemento que o Tab alcança tem contorno ou sombra de foco
async function focoVisivel(p, nome, passos = 14) {
  const sem = [];
  for (let i = 0; i < passos; i++) {
    await p.keyboard.press('Tab');
    const r = await p.evaluate(() => {
      const e = document.activeElement;
      if (!e || e === document.body) return null;
      const st = getComputedStyle(e);
      const visivel = (st.outlineStyle !== 'none' && parseFloat(st.outlineWidth) >= 2) || (st.boxShadow && st.boxShadow !== 'none');
      return visivel ? null : (e.textContent || e.getAttribute('aria-label') || e.tagName).trim().slice(0, 30);
    });
    if (r) sem.push(r);
  }
  problemas += sem.length;
  console.log(`${sem.length ? '✗' : '✓'} teclado: foco visível em ${nome}`);
  sem.forEach(x => console.log(`    sem foco visível: ${x}`));
}

const certa = ops => ops.findIndex(o => o.ok);
const b = await chromium.launch();
for (const [modo, opts] of [
  ['computador', { viewport: { width: 1280, height: 900 }, locale: 'pt-BR', bypassCSP: true }],
  ['celular', { ...devices['iPhone 13'], locale: 'pt-BR', bypassCSP: true }],
  ['320 px', { viewport: { width: 320, height: 640 }, locale: 'pt-BR', bypassCSP: true }],
]) {
  console.log(`\n== ${modo}`); modoAtual = modo.replace(/\s+/g, '');
  const ctx = await b.newContext(opts);
  const p = await ctx.newPage();
  const vazio = modo !== '320 px';
  await p.goto(BASE); await p.waitForSelector('.painel-jornada'); await auditar(p, 'início, primeira visita');
  if (modo === 'computador') await focoVisivel(p, 'início');
  await p.evaluate(s => localStorage.setItem('finch-stat:v1', JSON.stringify(s)), S);
  await p.reload(); await p.waitForSelector('.mundo-completo'); await auditar(p, 'início com progresso (16 mundos)');
  await p.locator('.mundo-atual .abrir-lugar').click(); await p.waitForSelector('.ficha-lugar[open] .missao-link.atual'); await auditar(p, 'ficha do lugar no mapa');
  await p.keyboard.press('Escape');

  // lição em tela focada, passo a passo
  const id0 = IDS[6], d0 = DEF[id0];
  await p.evaluate(([s, id]) => { const t = JSON.parse(JSON.stringify(s)); delete t.licoes[id]; t.missoes[id] = undefined; localStorage.setItem('finch-stat:v1', JSON.stringify(t)); }, [S, IDS[5]]);
  await p.goto(`${BASE}?t=${Date.now()}#/licao/${IDS[5]}`); await p.waitForSelector('.licao-ideia'); await auditar(p, 'lição: ideia');
  if (modo === 'computador') await focoVisivel(p, 'lição', 4);
  await p.click('.foco-rodape .btn.primario'); await p.waitForSelector('.licao-termo'); await auditar(p, 'lição: palavra nova');
  for (let k = 0; k < DEF[IDS[5]].licao.termos.length; k++) await p.click('.foco-rodape .btn.primario');
  await p.waitForSelector('.licao-exemplo'); await auditar(p, 'lição: exemplo resolvido');
  await p.click('.foco-rodape .btn.primario'); await p.waitForSelector('.licao-confira');
  await p.locator('.licao-confira .opcao').nth(certa(DEF[IDS[5]].licao.confira.opcoes) === 0 ? 1 : 0).click(); await auditar(p, 'lição: conferência com erro');
  await p.locator('.licao-confira .opcao').nth(certa(DEF[IDS[5]].licao.confira.opcoes)).click(); await auditar(p, 'lição: conferência certa');

  // missão: previsão, bancada e retorno
  await p.evaluate(s => localStorage.setItem('finch-stat:v1', JSON.stringify(s)), S);
  await p.goto(`${BASE}?t=${Date.now()}#/missao/${IDS[5]}`); await p.waitForSelector('.etapa-rotulo'); await auditar(p, 'missão: etapa com previsão');
  if (await p.locator('.previsao').count()) {
    await p.locator('.previsao .opcao').first().click(); await p.locator('.previsao .certeza-2').click(); await p.locator('.previsao .btn.primario').click();
    await auditar(p, 'missão: bancada depois da previsão');
  }
  for (const [id, nome, mexer] of [['censo-ou-amostra', 'bancada de amostragem no mapa'], ['o-centro-que-engana', 'bancada de pontos arrastáveis'], ['adivinhe-a-correlacao', 'bancada de correlação'],
    ['duas-cameras', 'árvore de probabilidades', async () => p.locator('.arv-folha').first().click()],
    ['ovos-que-eclodem', 'bancada de modelos'],
    ['mil-manhas', 'simulação repetida', async () => { await p.locator('.lote-10').click(); await p.locator('.lote-1000').click(); }],
    ['a-media-que-se-acalma', 'laboratório de amostragem', async () => { await p.locator('.sortear-1').click(); await p.locator('.sortear-100').click(); }],
    ['a-rede-de-intervalos', 'rede de intervalos', async () => { await p.locator('.int-100').click(); }],
    ['o-bootstrap-dos-filhotes', 'bootstrap', async () => { await p.locator('.ream-1').click(); await p.locator('.ream-1000').click(); }],
    ['o-ruido-da-estrada', 'teste de permutação', async () => { await p.locator('.ream-1000').click(); }],
    ['o-valor-p-sem-mito', 'simulação de valores-p', async () => { await p.locator('.estudos-1000').click(); }],
    ['o-canto-e-o-frio', 'reta de regressão', async () => { await p.locator('.mostrar-mq').click(); }],
    ['a-decisao-do-conselho', 'sorteio das parcelas', async () => { await p.locator('.sorteio-simples').click(); await p.locator('.sorteio-blocos').click(); }],
    ['a-chance-de-eclodir', 'priori e posteriori', async () => { await p.locator('.juntar-dados').click(); await p.locator('.priori-otimista').click(); }],
    ['cinco-estudos', 'gráfico de floresta', async () => { await p.locator('.estudo-c').click(); }]]) {
    await p.evaluate(([s, id, ids]) => { const t = JSON.parse(JSON.stringify(s)); ids.slice(0, ids.indexOf(id)).forEach(x => { t.missoes[x] = t.missoes[x] || { etapas: {}, transf: null, concluida: false, passo: 0, previsoes: {}, erros: [], pulada: true }; }); t.licoes[id] = true; t.missoes[id] = { etapas: {}, transf: null, concluida: false, passo: 0, previsoes: { 0: { op: 0, conf: 2, certa: false } }, erros: [] }; localStorage.setItem('finch-stat:v1', JSON.stringify(t)); }, [S, id, IDS]);
    await p.goto(`${BASE}?t=${Date.now()}#/missao/${id}`); await p.reload(); await p.waitForSelector('.etapa-rotulo');
    if (mexer) await mexer();
    await auditar(p, `missão: ${nome}`);
  }
  // retorno de erro e acerto numa etapa de escolha
  const comEscolha = IDS.slice(0, 5).find(id => DEF[id].etapas.some(e => e.resposta?.tipo === 'escolha' && !e.bancada && !e.previsao));
  if (comEscolha) {
    const i = DEF[comEscolha].etapas.findIndex(e => e.resposta?.tipo === 'escolha' && !e.bancada && !e.previsao);
    await p.evaluate(([s, id, i]) => { const t = JSON.parse(JSON.stringify(s)); t.missoes[id].passo = i; t.missoes[id].concluida = false; localStorage.setItem('finch-stat:v1', JSON.stringify(t)); }, [S, comEscolha, i]);
    await p.goto(`${BASE}?t=${Date.now()}#/missao/${comEscolha}`); await p.reload(); await p.waitForSelector('.resposta .opcao');
    const ops = DEF[comEscolha].etapas[i].resposta.opcoes;
    await p.locator('.resposta .opcao').nth(certa(ops) === 0 ? 1 : 0).click(); await auditar(p, 'missão: retorno de erro com o Finch');
    await p.locator('.resposta .opcao').nth(certa(ops)).click(); await auditar(p, 'missão: acerto, regra do diário e botão fixo');
  }

  // diagnóstico
  await p.evaluate(() => localStorage.removeItem('finch-stat:v1'));
  await p.goto(`${BASE}?t=${Date.now()}#/diagnostico`); await p.waitForSelector('.pergunta-diag'); await auditar(p, 'diagnóstico: pergunta');
  for (let k = 0; k < IDS.length && !(await p.locator('.resultado-diag').count()); k++) {
    await p.locator('.foco .opcao').first().click(); await p.locator('.foco-rodape .btn').click();
    if (k === 0) await auditar(p, 'diagnóstico: retorno');
    await p.locator('.foco-rodape .btn').click();
  }
  await p.waitForSelector('.resultado-diag'); await auditar(p, 'diagnóstico: resultado');

  // diário, revisão, certificado, ajustes
  await p.evaluate(s => localStorage.setItem('finch-stat:v1', JSON.stringify(s)), S);
  await p.goto(`${BASE}?t=${Date.now()}#/diario`); await p.reload(); await p.waitForSelector('.calibracao'); await auditar(p, 'diário de campo');
  await p.goto(`${BASE}?t=${Date.now()}#/revisao`); await p.reload(); await p.waitForSelector('.rev-item, .revisao'); await auditar(p, 'revisão espaçada');
  await p.goto(`${BASE}?t=${Date.now()}#/certificado`); await p.reload(); await p.waitForSelector('.certificado, h1'); await auditar(p, 'certificado');
  await p.evaluate(([s, ids]) => { const c = JSON.parse(JSON.stringify(s)); for (const id of ids) c.missoes[id] = { ...(c.missoes[id] || { etapas: {}, previsoes: {}, erros: [] }), concluida: true, concluidaEm: Date.now() }; localStorage.setItem('finch-stat:v1', JSON.stringify(c)); }, [S, IDS]);
  await p.goto(`${BASE}?t=${Date.now()}#/projeto`); await p.reload(); await p.waitForSelector('.proj-pergunta, h1'); await auditar(p, 'projeto final');
  if (await p.locator('.proj-enviar').count()) {
    for (const g of await p.locator('.proj-pergunta [role=radiogroup]').all()) await g.locator('.opcao').first().click();
    await p.locator('.proj-pergunta input').fill('1');
    await p.locator('.proj-enviar').click(); await p.waitForSelector('.proj-nota'); await auditar(p, 'projeto final: nota e retornos');
  }
  if (!(await p.locator('body.em-foco').count())) {
    await p.goto(BASE); await p.waitForSelector('.painel-jornada');
    await p.locator('.topo .botao-icone').first().click(); await p.waitForSelector('dialog[open]'); await auditar(p, 'ajustes');
    await p.keyboard.press('Escape');
  }
  if (vazio) {
    await p.goto(`${BASE}?lang=en`); await p.waitForSelector('.painel-jornada'); await auditar(p, 'início em inglês');
  }

  // páginas de texto
  // A 404 usa caminhos absolutos (/finch-stat/...). Se o servidor local serve a raiz do repositório, redireciona para BASE.
  if (!new URL(BASE).pathname.startsWith('/finch-stat/')) {
    await p.route(u => u.pathname.startsWith('/finch-stat/'), rt => rt.continue({ url: BASE + new URL(rt.request().url()).pathname.slice('/finch-stat/'.length) }));
  }
  for (const pg of ['ementa/', 'aulas/tipos-de-variaveis/', 'aulas/correlacao-nao-e-causalidade/', '404.html']) { await p.goto(BASE + pg); await p.waitForTimeout(500); await auditar(p, pg); }
  await ctx.close();
}

// Movimento reduzido: o Finch e a trilha ficam parados
const rm = await (await b.newContext({ viewport: { width: 1280, height: 900 }, locale: 'pt-BR', reducedMotion: 'reduce' })).newPage();
await rm.goto(BASE); await rm.waitForSelector('.cena-reserva .m-corpo');
const anima = await rm.evaluate(() => [...document.querySelectorAll('.m-corpo, .m-olho, .voo, .folha-cai, .aqui, .missao-link.atual .no-icone, .pagina-vira')].filter(e => getComputedStyle(e).animationName !== 'none').length);
problemas += anima ? 1 : 0;
console.log(`\n${anima ? '✗' : '✓'} reduzir movimento: animações paradas (${anima} animando)`);

await b.close();
console.log(`\n${problemas} problema(s).`);
process.exit(problemas ? 1 : 0);
