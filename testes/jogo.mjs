// Falcon.cloud · ponta a ponta do jogo: um navegador joga todas as missões até o fim, com as respostas
// tiradas do próprio conteúdo (e das contas da logica.js), e confere diário, certificado, revisão,
// métricas sem envio em localhost, ausência de erros no console e acessibilidade (axe, se instalado).
// Uso: node testes/jogo.mjs http://localhost:8765/   (servidor na raiz do repositório)
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import * as M from '../js/jogo/logica.js';
import { solucao } from './solucoes.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
let AXE = null;
try { AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8'); } catch { /* axe opcional localmente */ }

const BASE = (process.argv[2] || 'http://localhost:8765/').replace(/\/?$/, '/');
const RAIZ = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const ler = f => JSON.parse(fs.readFileSync(path.join(RAIZ, f), 'utf8'));
const MUNDOS = ler('conteudo/mundos.json').mundos;
const IDS = MUNDOS.flatMap(m => m.missoes);
const DEF = Object.fromEntries(IDS.map(id => [id, ler(`conteudo/missoes/${id}.json`)]));

let falhas = 0, oks = 0;
const ok = (cond, msg) => { if (cond) { oks++; } else { falhas++; console.log('  FALHOU:', msg); } };

// Aplica na interface a solução da meta (achada com a mesma lógica do jogo, em testes/solucoes.mjs)
async function ajustarPasso(corpo, chave, alvo) {
  const ctl = corpo.locator(`[data-ctl="${chave}"]`);
  if (!(await ctl.count())) return;
  for (let k = 0; k < 40; k++) {
    const v = parseInt(await ctl.locator('output').innerText(), 10);
    if (v === alvo) return;
    await ctl.locator('.passo-btn').nth(v < alvo ? 1 : 0).click();
  }
  throw new Error(`não consegui pôr ${chave} em ${alvo}`);
}
async function marcarRadio(corpo, chave, valor) {
  const r = corpo.locator(`[data-ctl="${chave}"] input[value="${valor}"]`);
  if (await r.count()) await r.check();
}
async function marcarCaixa(corpo, chave, valor) {
  const c = corpo.locator(`[data-ctl="${chave}"] input`);
  if (await c.count() && !(await c.isDisabled())) await c.setChecked(!!valor);
}

async function cumprirBancada(p, b) {
  const corpo = p.locator('.bancada-bloco').last();
  if (b.tipo === 'tabela') return;
  if (b.tipo === 'classificar') {
    const itens = corpo.locator('.cl-item');
    for (let i = 0; i < b.itens.length; i++) await itens.nth(i).locator(`input[value="${b.itens[i].certa}"]`).check();
    await corpo.locator('.bancada-classificar > .acoes button').click();
    return;
  }
  if (b.tipo === 'trace') { for (const a of [].concat(b.alvo)) await corpo.locator(`[data-span="${a}"]`).click(); return; }
  if (b.tipo === 'particao') {
    await corpo.locator('[data-acao="cabo"]').click();
    await corpo.locator('[data-acao="vender"]').click();
    await marcarRadio(corpo, 'modo', 'cp');
    await corpo.locator('[data-acao="consultar"]').click();
    await marcarRadio(corpo, 'modo', 'ap');
    await corpo.locator('[data-acao="consultar"]').click();
    return;
  }
  if (!b.meta?.conds) return;
  const x = solucao(b);
  ok(!!x, `existe solução para a bancada ${b.tipo}`);
  if (b.tipo === 'arquipelago') {
    const zonas = b.zonas || ['A', 'B', 'C'];
    await marcarRadio(corpo, 'banco', x.banco);
    for (const z of zonas) await marcarCaixa(corpo, `rep-${z}`, x.replicas.includes(z));
    await marcarCaixa(corpo, 'failover', x.failover);
    await marcarRadio(corpo, 'lb', x.lb);
    for (const z of zonas) await ajustarPasso(corpo, `apps-${z}`, x.apps[z] || 0);
  } else if (b.tipo === 'escala') {
    await marcarRadio(corpo, 'modo', x.modo);
    await marcarCaixa(corpo, 'fila', x.fila);
    if (x.modo === 'fixo') await ajustarPasso(corpo, 'n', x.n);
    if (x.modo === 'auto') { await ajustarPasso(corpo, 'max', x.max); await ajustarPasso(corpo, 'min', x.min); await ajustarPasso(corpo, 'alvo', Math.round(x.alvo * 100)); }
  } else if (b.tipo === 'quorum') {
    for (const k of ['N', 'W', 'R']) await ajustarPasso(corpo, k, x[k]);
  } else if (b.tipo === 'disponibilidade') {
    for (let i = 0; i < x.length; i++) await ajustarPasso(corpo, `copias-${i}`, x[i].n);
  } else if (b.tipo === 'orcamento') {
    await marcarRadio(corpo, 'slo', String(x));
  } else if (b.tipo === 'recuperacao') {
    await marcarRadio(corpo, 'backup', String(x.backup));
    await marcarCaixa(corpo, 'pitr', x.pitr);
    await marcarRadio(corpo, 'replica', x.replica);
    await marcarCaixa(corpo, 'testado', x.testado);
  } else if (b.tipo === 'permissoes') {
    for (const idt of b.identidades) for (const a of b.acoes)
      await corpo.locator(`[data-perm="${idt.id}:${a.id}"]`).setChecked((x[idt.id] || []).includes(a.id));
  } else if (b.tipo === 'custo') {
    await marcarRadio(corpo, 'tamanho', x.tamanho);
    await ajustarPasso(corpo, 'n', x.n);
    await marcarCaixa(corpo, 'agenda', x.agenda);
    await marcarRadio(corpo, 'pagamento', x.pagamento);
  }
}

async function responder(p, r) {
  if (!r || r.tipo === 'meta') return;
  const bloco = p.locator('.resposta');
  if (r.tipo === 'escolha') {
    const certa = r.opcoes.findIndex(o => o.ok);
    // primeiro uma errada (se houver), para exercitar o retorno de erro
    const errada = r.opcoes.findIndex(o => !o.ok);
    if (errada >= 0) await bloco.locator('.opcao').nth(errada).click();
    await bloco.locator('.opcao').nth(certa).click();
  } else if (r.tipo === 'numero') {
    const alvo = r.valor;
    await bloco.locator('input').fill('abc');
    await bloco.locator('button').click();
    ok(await p.locator('.retorno-aviso').count() > 0, 'número inválido avisa');
    await bloco.locator('input').fill(M.fmt(alvo, Math.max(2, r.casas ?? 2)));
    await bloco.locator('input').press('Enter');
  }
}

// Lição em tela focada: ideia, uma palavra por tela, exemplo e a pergunta de conferência (só segue com acerto)
async function passarLicao(p, def, id) {
  const n = def.licao.termos.length;
  ok(await p.locator('.foco-barra').count() === 1 && await p.locator('.foco-rodape .btn.primario').isVisible(), `${id}: lição em tela focada com botão fixo`);
  await p.locator('.foco-rodape .btn.primario').click();
  // a primeira pergunta chega logo depois da ideia: dois cliques desde o início
  await p.waitForSelector('.licao-confira');
  const certa = def.licao.confira.opcoes.findIndex(o => o.ok);
  if (!(await p.evaluate(() => JSON.parse(localStorage.getItem('falcon-cloud:v1') || '{}').licoes))?.[id])
    ok(await p.locator('.foco-rodape .btn.primario').isDisabled(), `${id}: só segue depois de acertar a primeira pergunta`);
  await p.locator('.licao-confira .opcao').nth(certa).click();
  await p.locator('.foco-rodape .btn.primario').click();
  for (let k = 0; k < n; k++) {
    await p.waitForSelector('.licao-termo');
    ok((await p.locator('.licao-termo .termo').count()) === 1, `${id}: uma palavra por tela (${k + 1}/${n})`);
    await p.locator('.foco-rodape .btn.primario').click();
  }
  await p.waitForSelector('.licao-exemplo');
  await p.locator('.foco-rodape .btn.primario').click();
}

async function jogarMissao(p, id) {
  const def = DEF[id];
  await p.goto(`${BASE}#/licao/${id}`);
  await p.waitForSelector('.licao h1');
  await passarLicao(p, def, id);
  await p.waitForSelector('.missao h1');
  const etapas = [...def.etapas, def.transferencia];
  for (let i = 0; i < etapas.length; i++) {
    const et = etapas[i];
    await p.waitForSelector('.etapa-rotulo');
    ok(!(await p.locator('.foco-rodape .btn.primario').isVisible()), `${id}.${i}: “Seguir” só aparece depois de resolver`);
    if (et.previsao) {
      ok(await p.locator('.bancada-bloco').isHidden(), `${id}.${i}: bancada escondida antes da previsão`);
      await p.locator('.previsao .opcao').nth(et.previsao.certa === 0 ? 1 : 0).click(); // previsão errada de propósito
      await p.locator('.previsao .certeza-3').click();
      await p.locator('.previsao .btn.primario').click();
    }
    if (et.bancada) await cumprirBancada(p, et.bancada);
    await responder(p, et.resposta);
    const seguir = p.locator('.foco-rodape .btn.primario');
    await seguir.waitFor({ state: 'visible', timeout: 5000 }).catch(() => {});
    ok(await seguir.isVisible(), `${id}: etapa ${i + 1} resolvida`);
    if (!(await seguir.isVisible())) { console.log(await p.locator('.bancada-area').innerText()); return false; }
    if (et.previsao) ok(await p.locator('.prev-retorno').count() === 1, `${id}.${i}: retorno da previsão aparece`);
    if (et.regra) ok(await p.locator('.regra').count() >= 1, `${id}.${i}: regra para o diário`);
    if (et.resposta) ok(await p.locator('.bancada-area .retorno-ok.retorno-com-ave .falcon-vivo').count() >= 1, `${id}.${i}: Falcon reage ao acerto`);
    await seguir.click();
  }
  await p.waitForSelector('.resultado h2');
  ok(/Você|You/.test(await p.locator('.resultado h2').innerText()), `${id}: tela de resultado`);
  ok(await p.locator('.resultado .falcon-vivo').count() === 1, `${id}: Falcon comemora no resultado`);
  if (process.env.PRINTS && id === IDS[3]) { await p.waitForTimeout(1600); await p.screenshot({ path: `${process.env.PRINTS}/resultado-${p.viewportSize().width}.jpg`, type: 'jpeg', quality: 80 }); }
  return true;
}

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ locale: 'pt-BR', viewport: { width: 1280, height: 900 } });
  const p = await ctx.newPage();
  const erros = [], envios = [];
  p.on('pageerror', e => erros.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/404|Failed to load resource/.test(m.text())) erros.push(m.text()); });
  p.on('request', r => { if (/supabase\.co/.test(r.url())) envios.push(r.url()); });

  await p.goto(BASE);
  await p.waitForSelector('.painel-jornada');
  // início no estilo dos primeiros jogos: cena viva, jornada, placar e os 12 mundos
  ok(await p.locator('.cena-cirrus .falcon-vivo').count() === 1, 'início com o Falcon vivo na cena');
  ok(/Começar a jornada/.test(await p.locator('.btn-jornada').innerText()), 'botão "Começar a jornada"');
  ok((await p.locator('.btn-jornada').getAttribute('href')) === `#/licao/${IDS[0]}`, 'a jornada começa pela primeira lição');
  ok(/Nível 1/.test(await p.locator('.nivel-linha').innerText()) && /XP/.test(await p.locator('.placar').innerText()) && /dias? seguidos?/.test(await p.locator('.placar').innerText()), 'placar com nível, XP e sequência');
  ok(await p.locator('.jornada-mapa .ilha').count() === 12 && MUNDOS.length === 12, 'mapa com as 12 ilhas');
  ok(await p.locator('.jornada-mapa .ato').count() === 4, 'mapa em 4 atos');
  ok(await p.locator('.missao-link.travada').count() === IDS.length - 1, 'missões em ordem: só a primeira liberada');
  await p.locator('.ilha-atual .abrir-lugar').click();
  ok(await p.locator('.ficha-lugar[open] a.missao-link.atual').isVisible(), 'tocar num lugar do mapa abre a ficha com as missões');
  await p.keyboard.press('Escape');
  ok(await p.locator('.ficha-lugar[open]').count() === 0, 'Esc fecha a ficha');
  await p.goto(`${BASE}#/missao/${IDS[5]}`);
  await p.waitForSelector('.painel-jornada');
  ok(true, 'missão travada volta ao início');
  ok(await p.locator('html').getAttribute('lang') === 'pt-BR', 'idioma inicial PT');
  for (const id of IDS) { console.log('·', id); if (!(await jogarMissao(p, id))) break; }

  // estado depois de jogar tudo
  const st = await p.evaluate(() => JSON.parse(localStorage.getItem('falcon-cloud:v1')));
  ok(IDS.every(id => st.missoes[id]?.concluida), 'todas as missões concluídas no progresso');
  ok(Object.values(st.missoes).some(r => Object.values(r.previsoes).some(x => x.conf === 3 && !x.certa)), 'previsões com certeza guardadas');

  await p.goto(BASE);
  await p.waitForSelector('.painel-jornada');
  ok((await p.locator('.btn-jornada').getAttribute('href')) === '#/projeto', 'missões concluídas levam ao projeto final');
  ok(await p.locator('.projeto-cartao').count() === 1, 'cartão do projeto final no início');

  // projeto final: rubrica de 100 pontos, 80 para aprovar, erro crítico reprova
  const PROJ = ler('conteudo/projeto.json');
  const responderProjeto = async (pp, escolher) => {
    for (const q of PROJ.perguntas) {
      const bloco = pp.locator(`.proj-pergunta[data-q="${q.id}"]`);
      if (q.resposta.tipo === 'escolha') await bloco.locator(`.proj-op-${escolher(q)}`).click();
      else await bloco.locator('input').fill(String(q.resposta.valor).replace('.', ','));
    }
    await pp.locator('.proj-enviar').click();
    await pp.waitForSelector('.proj-nota');
  };
  await p.goto(`${BASE}#/certificado`);
  await p.waitForSelector('h1');
  ok(/projeto final/i.test(await p.locator('.pagina-cert').innerText()), 'certificado espera o projeto final');
  await p.goto(`${BASE}#/projeto`);
  await p.waitForSelector('.proj-pergunta');
  ok(await p.locator('.proj-pergunta').count() === PROJ.perguntas.length && await p.locator('.proj-criterio').count() === PROJ.criterios.length, 'projeto com as perguntas nos critérios da rubrica');
  // tudo certo, menos um erro crítico: nota alta, mas reprova
  const qCrit = PROJ.perguntas.find(q => q.resposta.tipo === 'escolha' && q.resposta.opcoes.some(o => o.critico));
  await responderProjeto(p, q => q === qCrit ? q.resposta.opcoes.findIndex(o => o.critico) : q.resposta.opcoes.findIndex(o => o.ok));
  ok(new RegExp(`Ainda não: ${100 - qCrit.pontos} de 100`).test(await p.locator('.proj-nota h2').innerText()) && /erro crítico/i.test(await p.locator('.proj-nota').innerText()), 'erro crítico reprova mesmo com nota alta');
  ok(await p.locator(`.proj-pergunta[data-q="${qCrit.id}"] .retorno`).count() === 1, 'retorno na pergunta com erro crítico');
  await responderProjeto(p, q => q.resposta.opcoes.findIndex(o => o.ok));
  ok(/Aprovado: 100 de 100/.test(await p.locator('.proj-nota h2').innerText()), 'revisar e reenviar aprova');
  await p.goto(BASE);
  await p.waitForSelector('.painel-jornada');
  ok((await p.locator('.btn-jornada').getAttribute('href')) === '#/certificado', 'jornada concluída leva ao certificado');
  ok(await p.locator('.missao-link.concluida').count() === IDS.length, 'mapa mostra as missões concluídas');
  ok(!/Nível 1\b/.test(await p.locator('.nivel-linha').innerText()), 'nível sobe com o XP');
  ok(await p.locator('.conq.ganha').count() >= 5, 'insígnias dos atos e de surpresa ganhas');

  await p.goto(`${BASE}#/diario`);
  await p.waitForSelector('.diario-regra');
  ok(await p.locator('.diario-regra').count() === IDS.length, 'diário com uma regra por missão');
  ok(await p.locator('.calibracao table tbody tr').count() === 3, 'calibração por grau de certeza');

  await p.goto(`${BASE}#/certificado`);
  await p.waitForSelector('.certificado');
  ok(new RegExp(`${IDS.length} missões`).test(await p.locator('.certificado').innerText()), `certificado cita as ${IDS.length} missões`);
  ok(/projeto final/.test(await p.locator('.certificado').innerText()), 'certificado cita o projeto final');

  // revisão: um dia depois, as perguntas vencem
  await p.evaluate(() => { const s = JSON.parse(localStorage.getItem('falcon-cloud:v1')); for (const r of Object.values(s.missoes)) r.concluidaEm -= 2 * 86400000; localStorage.setItem('falcon-cloud:v1', JSON.stringify(s)); });
  await p.goto(`${BASE}#/revisao`);
  await p.reload();
  await p.waitForSelector('.rev-item');
  ok(/Revisão do dia|Daily review/.test(await p.locator('h1').innerText()), 'revisão espaçada abre com perguntas vencidas');

  // inglês
  await p.goto(`${BASE}?lang=en#/`);
  await p.waitForSelector('.arquipelago');
  ok(/12 worlds/.test(await p.locator('.jornada-mapa h2').first().innerText()), 'tela em inglês');

  // celular sem rolagem lateral, numa missão com mapa
  const cel = await b.newContext({ viewport: { width: 375, height: 800 }, locale: 'pt-BR', reducedMotion: 'reduce' });
  const pc = await cel.newPage();
  // diagnóstico "Já sei um pouco": acertando tudo, as missões ficam liberadas
  await pc.goto(`${BASE}#/diagnostico`);
  for (const id of IDS) {
    await pc.waitForSelector('.pergunta-diag');
    const rv = (DEF[id].revisao || []).find(r => r.resposta?.tipo === 'escolha');
    const ops = rv ? rv.resposta.opcoes : DEF[id].licao.confira.opcoes;
    await pc.locator('.foco .opcao').nth(ops.findIndex(o => o.ok)).click();
    await pc.locator('.foco-rodape .btn').click();
    await pc.locator('.foco-rodape .btn').click();
  }
  await pc.waitForSelector('.resultado-diag');
  ok(new RegExp(`${IDS.length} de ${IDS.length}`).test(await pc.locator('.resultado-diag h1').innerText()), 'diagnóstico reconhece o que a pessoa já sabe');
  // adaptativo: errando o Ato I inteiro, o diagnóstico para no fim dele
  const pd = await cel.newPage();
  await pd.goto(`${BASE}#/diagnostico`);
  const ato1 = MUNDOS.filter(m => Number(m.numero) <= 3).flatMap(m => m.missoes);
  for (const id of ato1) {
    await pd.waitForSelector('.pergunta-diag');
    const rv = (DEF[id].revisao || []).find(r => r.resposta?.tipo === 'escolha');
    const ops = rv ? rv.resposta.opcoes : DEF[id].licao.confira.opcoes;
    await pd.locator('.foco .opcao').nth(ops.findIndex(o => !o.ok)).click();
    await pd.locator('.foco-rodape .btn').click();
    await pd.locator('.foco-rodape .btn').click();
  }
  await pd.waitForSelector('.resultado-diag');
  ok(new RegExp(`0 de ${ato1.length}`).test(await pd.locator('.resultado-diag h1').innerText()) && /Paramos no Ato I/.test(await pd.locator('.resultado-diag').innerText()), 'diagnóstico para no ato em que a pessoa erra');
  await pd.close();
  await pc.goto(`${BASE}#/licao/a-ilha-indisponivel`);
  await pc.waitForSelector('.licao');
  await passarLicao(pc, DEF['a-ilha-indisponivel'], 'a-ilha-indisponivel');
  await pc.waitForSelector('.etapa-rotulo');
  ok(await pc.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'celular sem rolagem lateral');
  await pc.goto(BASE);
  await pc.waitForSelector('.cena-cirrus .m-corpo');
  ok(await pc.evaluate(() => getComputedStyle(document.querySelector('.m-ave')).animationName) === 'none', 'com reduzir movimento o Falcon fica parado');
  ok(await pc.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'início no celular sem rolagem lateral');

  // acessibilidade (axe), se disponível
  if (AXE) {
    const actx = await b.newContext({ locale: 'pt-BR', bypassCSP: true, reducedMotion: 'reduce' });
    const salvo = await p.evaluate(() => localStorage.getItem('falcon-cloud:v1'));
    await actx.addInitScript(v => { if (!localStorage.getItem('falcon-cloud:v1')) localStorage.setItem('falcon-cloud:v1', v); }, salvo);
    const pa = await actx.newPage();
    for (const url of ['', '#/diario', '#/licao/a-ilha-indisponivel', ...IDS.map(id => `#/missao/${id}`), '#/diagnostico', '#/projeto', '#/certificado', '#/revisao']) {
      await pa.goto(BASE + url); await pa.waitForTimeout(500);
      await pa.addScriptTag({ content: AXE });
      const r = await pa.evaluate(() => window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } }));
      const graves = r.violations.filter(v => ['serious', 'critical'].includes(v.impact));
      graves.forEach(v => console.log('  axe', url, v.id, v.nodes.slice(0, 3).map(n => n.target.join(' ')).join(' | ')));
      ok(!graves.length, `acessibilidade sem violações graves em ${url}`);
    }
  } else console.log('  (axe-core não instalado: pulando acessibilidade)');

  ok(!envios.length, `nada enviado ao Supabase em localhost (${envios.length})`);
  ok(!erros.length, `sem erros no console: ${erros.slice(0, 3).join(' | ')}`);
  await b.close();
  console.log(`${oks} verificações ok, ${falhas} falharam`);
  process.exit(falhas ? 1 : 0);
})();
