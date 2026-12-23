// Finch.stat · ponta a ponta do jogo: um navegador joga todas as missões até o fim, com as respostas
// tiradas do próprio conteúdo (e das contas da logica.js), e confere diário, certificado, revisão,
// métricas sem envio em localhost, ausência de erros no console e acessibilidade (axe, se instalado).
// Uso: node testes/jogo.mjs http://localhost:8765/   (servidor na raiz do repositório)
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import * as M from '../js/jogo/logica.js';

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

// Como cumprir a meta das bancadas que pedem mexer em pontos (teclas por ponto)
const MOVER = {
  'o-centro-que-engana:0': [[9, 'End']],
  'o-centro-que-engana:1': [[7, 'End'], [8, 'End'], [9, 'End']],
  'duas-estacoes:2': [[8, 'End']],
};

async function cumprirBancada(p, b, chave) {
  const corpo = p.locator('.bancada-bloco .bancada-corpo').last();
  if (b.tipo === 'classificar') {
    const itens = corpo.locator('.cl-item');
    for (let i = 0; i < b.itens.length; i++) await itens.nth(i).locator(`input[value="${b.itens[i].certa}"]`).check();
    await corpo.locator('.acoes button').click();
  } else if (b.tipo === 'amostragem') {
    const meta = b.meta;
    if (meta.tipo === 'revelar') {
      for (const m of meta.metodos) {
        await corpo.locator(`.metodos .metodo-${m}`).click();
        await corpo.locator('.contar').click();
      }
      await corpo.locator('.censo').click();
    } else if (meta.tipo === 'repetir') {
      for (const plano of meta.planos) {
        const [m, n] = plano.split(':');
        if (b.ns) await corpo.locator('.seletor-n .chip', { hasText: `n = ${n}` }).click();
        await corpo.locator(`.repetir .metodo-${m}`).click();
      }
    }
  } else if (b.tipo === 'distribuicao') {
    for (const [i, tecla] of MOVER[chave] || []) {
      const pt = corpo.locator('.ponto').nth(i);
      await pt.focus();
      await p.keyboard.press(tecla);
    }
  } else if (b.tipo === 'boxplot') {
    const q = M.quartis(b.valores);
    const ins = corpo.locator('.campos-box input');
    await ins.nth(0).fill(String(q.q1).replace('.', ','));
    await ins.nth(1).fill(String(q.q2).replace('.', ','));
    await ins.nth(2).fill(String(q.q3).replace('.', ','));
    await corpo.locator('.acoes button').click();
  } else if (b.tipo === 'correlacao') {
    for (let k = 0; k < b.meta.acertos; k++) {
      const rd = b.rodadas[k];
      const r = M.nuvem(rd.alvo, rd.n || 40, rd.semente).r;
      const v = Math.round(r * 20) / 20;
      await corpo.locator('input[type=range]').evaluate((el, val) => { el.value = String(val); el.dispatchEvent(new Event('input')); }, v);
      await corpo.locator('.acoes .btn.primario').click();
      if (k < b.meta.acertos - 1) await corpo.locator('.acoes .btn.primario').click();
    }
  } else if (b.tipo === 'arrastar') {
    const pt = corpo.locator('.ponto.movel');
    await pt.focus();
    for (let i = 0; i < 4; i++) await p.keyboard.press('Shift+ArrowRight');
    for (let i = 0; i < 17; i++) await p.keyboard.press('Shift+ArrowDown');
  } else if (b.tipo === 'grupos' || b.tipo === 'contingencia') {
    await corpo.locator('.acoes button').first().click();
  } else if (b.tipo === 'arvore' && b.meta) {
    for (const f of b.meta.folhas) await corpo.locator(`.arv-folha[data-folha="${f}"]`).click();
  } else if (b.tipo === 'simulacao' && b.meta) {
    // lotes de 1000 até cumprir as duas metas (repetições e casos depois de sequência)
    for (let k = 0; k < 12 && !(await corpo.locator('.metas li:not(.ok)').count() === 0); k++) await corpo.locator('.lote-1000').click();
  } else if (b.tipo === 'modelo' && b.solucao) {
    const sol = b.solucao;
    if (sol.modelo) await corpo.locator(`.modelo-${sol.modelo}`).click();
    for (const [k, v] of Object.entries(sol)) {
      if (k === 'modelo') continue;
      await corpo.locator(`input.param-${k}`).evaluate((el, val) => { el.value = String(val); el.dispatchEvent(new Event('input')); }, v);
    }
  } else if (b.tipo === 'intervalos' && b.meta) {
    for (const c of b.meta) {
      if (b.ns.length > 1) await corpo.locator(`.n-${c.n}`).click();
      if ((b.niveis || []).length > 1) await corpo.locator(`.nivel-${c.nivel}`).click();
      if (b.metodos) await corpo.locator(`.metodo-${c.metodo}`).click();
      for (let k = 0; k < Math.ceil(c.qtd / 100); k++) await corpo.locator('.int-100').click();
    }
  } else if (b.tipo === 'reamostrar') {
    await corpo.locator('.ream-1000').click();
  } else if (b.tipo === 'poder') {
    for (const [k, v] of Object.entries(b.solucao || {})) await corpo.locator(`input.param-${k}`).evaluate((el, val) => { el.value = String(val); el.dispatchEvent(new Event('input')); }, v);
    await corpo.locator('.estudos-1000').click();
  } else if (b.tipo === 'reta') {
    for (const [k, v] of Object.entries(b.solucao)) await corpo.locator(`input.param-${k}`).evaluate((el, val) => { el.value = String(val); el.dispatchEvent(new Event('input')); }, v);
    await corpo.locator('.mostrar-mq').click();
  } else if (b.tipo === 'alocar' && b.meta) {
    for (let k = 0; k < b.meta.simples; k++) await corpo.locator('.sorteio-simples').click();
    for (let k = 0; k < b.meta.blocos; k++) await corpo.locator('.sorteio-blocos').click();
  } else if (b.tipo === 'bayes' && b.meta) {
    for (let k = 0; k < b.lotes.length; k++) await corpo.locator('.juntar-dados').click();
    for (const id of b.meta.prioris) await corpo.locator(`.priori-${id}`).click();
  } else if (b.tipo === 'estudos' && b.meta) {
    for (const id of b.meta.fora) await corpo.locator(`.estudo-${id}`).click();
  } else if (b.tipo === 'amostral') {
    if (b.meta) for (const n of b.meta.ns) {
      await corpo.locator('.seletor-n .chip').filter({ hasText: new RegExp(`^n = ${n}$`) }).click();
      for (let k = 0; k < Math.ceil(b.meta.amostras / 100); k++) await corpo.locator('.sortear-100').click();
    } else await corpo.locator('.sortear-1').click();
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
    const alvo = M.valorEsperado(r);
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
  for (let k = 0; k < n; k++) {
    await p.waitForSelector('.licao-termo');
    ok((await p.locator('.licao-termo .termo').count()) === 1, `${id}: uma palavra por tela (${k + 1}/${n})`);
    await p.locator('.foco-rodape .btn.primario').click();
  }
  await p.waitForSelector('.licao-exemplo');
  await p.locator('.foco-rodape .btn.primario').click();
  await p.waitForSelector('.licao-confira');
  const certa = def.licao.confira.opcoes.findIndex(o => o.ok);
  if (!(await p.evaluate(() => JSON.parse(localStorage.getItem('finch-stat:v1') || '{}').licoes))?.[id])
    ok(await p.locator('.foco-rodape .btn.primario').isDisabled(), `${id}: só começa a missão depois de acertar a conferência`);
  await p.locator('.licao-confira .opcao').nth(certa).click();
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
    if (et.bancada) await cumprirBancada(p, et.bancada, `${id}:${i}`);
    await responder(p, et.resposta);
    const seguir = p.locator('.foco-rodape .btn.primario');
    await seguir.waitFor({ state: 'visible', timeout: 5000 }).catch(() => {});
    ok(await seguir.isVisible(), `${id}: etapa ${i + 1} resolvida`);
    if (!(await seguir.isVisible())) { console.log(await p.locator('.bancada-area').innerText()); return false; }
    if (et.previsao) ok(await p.locator('.prev-retorno').count() === 1, `${id}.${i}: retorno da previsão aparece`);
    if (et.regra) ok(await p.locator('.regra').count() >= 1, `${id}.${i}: regra para o diário`);
    if (et.resposta) ok(await p.locator('.bancada-area .retorno-ok.retorno-com-ave .finch-vivo').count() >= 1, `${id}.${i}: Finch reage ao acerto`);
    await seguir.click();
  }
  await p.waitForSelector('.resultado h2');
  ok(/Nível|Level/.test(await p.locator('.resultado h2').innerText()), `${id}: tela de resultado`);
  ok(await p.locator('.resultado .finch-vivo').count() === 1, `${id}: Finch comemora no resultado`);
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
  // início no estilo dos primeiros jogos: cena viva, jornada, placar e os 16 mundos
  ok(await p.locator('.cena-reserva .finch-vivo').count() === 1, 'início com o Finch vivo na cena');
  ok(/Começar a jornada/.test(await p.locator('.btn-jornada').innerText()), 'botão "Começar a jornada"');
  ok((await p.locator('.btn-jornada').getAttribute('href')) === '#/licao/fichas-da-bruma', 'a jornada começa pela primeira lição');
  ok(/Nível 1/.test(await p.locator('.nivel-linha').innerText()) && /XP/.test(await p.locator('.placar').innerText()) && /dias? seguidos?/.test(await p.locator('.placar').innerText()), 'placar com nível, XP e sequência');
  ok(await p.locator('.jornada-mapa .mundo').count() === 16, 'mapa com os 16 mundos');
  ok(await p.locator('.jornada-mapa .mundo-futuro').count() === 16 - MUNDOS.length, 'mundos ainda não jogáveis aparecem travados');
  ok(await p.locator('.missao-link.travada').count() === IDS.length - 1, 'missões em ordem: só a primeira liberada');
  await p.locator('.mundo-atual .abrir-lugar').click();
  ok(await p.locator('.ficha-lugar[open] a.missao-link.atual').isVisible(), 'tocar num lugar do mapa abre a ficha com as missões');
  await p.keyboard.press('Escape');
  ok(await p.locator('.ficha-lugar[open]').count() === 0, 'Esc fecha a ficha');
  await p.goto(`${BASE}#/missao/mil-respostas`);
  await p.waitForSelector('.painel-jornada');
  ok(true, 'missão travada volta ao início');
  ok(await p.locator('html').getAttribute('lang') === 'pt-BR', 'idioma inicial PT');
  for (const id of IDS) { console.log('·', id); if (!(await jogarMissao(p, id))) break; }

  // estado depois de jogar tudo
  const st = await p.evaluate(() => JSON.parse(localStorage.getItem('finch-stat:v1')));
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
  ok(await p.locator('.proj-pergunta').count() === PROJ.perguntas.length && await p.locator('.proj-criterio').count() === 5, 'projeto com as perguntas nos 5 critérios da rubrica');
  // tudo certo, menos o valor-p lido como P(H0): nota 90, mas reprova pelo erro crítico
  await responderProjeto(p, q => q.id === 'valorp' ? q.resposta.opcoes.findIndex(o => o.critico) : q.resposta.opcoes.findIndex(o => o.ok));
  ok(/Ainda não: 90 de 100/.test(await p.locator('.proj-nota h2').innerText()) && /erro crítico/i.test(await p.locator('.proj-nota').innerText()), 'erro crítico reprova mesmo com 90 pontos');
  ok(await p.locator('.proj-pergunta[data-q="valorp"] .retorno').count() === 1, 'retorno na pergunta com erro crítico');
  await responderProjeto(p, q => q.resposta.opcoes.findIndex(o => o.ok));
  ok(/Aprovado: 100 de 100/.test(await p.locator('.proj-nota h2').innerText()), 'revisar e reenviar aprova');
  await p.goto(BASE);
  await p.waitForSelector('.painel-jornada');
  ok((await p.locator('.btn-jornada').getAttribute('href')) === '#/certificado', 'jornada concluída leva ao certificado');
  ok(await p.locator('.missao-link.concluida').count() === IDS.length, 'mapa mostra as missões concluídas');
  ok(!/Nível 1\b/.test(await p.locator('.nivel-linha').innerText()), 'nível sobe com o XP');
  ok(await p.locator('.conq.ganha').count() >= 5, 'insígnias de mundo e de surpresa ganhas');

  await p.goto(`${BASE}#/diario`);
  await p.waitForSelector('.diario-regra');
  ok(await p.locator('.diario-regra').count() === IDS.length, 'diário com uma regra por missão');
  ok(await p.locator('.calibracao table tbody tr').count() === 3, 'calibração por grau de certeza');

  await p.goto(`${BASE}#/certificado`);
  await p.waitForSelector('.certificado');
  ok(new RegExp(`${IDS.length} missões`).test(await p.locator('.certificado').innerText()), `certificado cita as ${IDS.length} missões`);
  ok(/projeto final/.test(await p.locator('.certificado').innerText()), 'certificado cita o projeto final');

  // revisão: um dia depois, as perguntas vencem
  await p.evaluate(() => { const s = JSON.parse(localStorage.getItem('finch-stat:v1')); for (const r of Object.values(s.missoes)) r.concluidaEm -= 2 * 86400000; localStorage.setItem('finch-stat:v1', JSON.stringify(s)); });
  await p.goto(`${BASE}#/revisao`);
  await p.reload();
  await p.waitForSelector('.rev-item');
  ok(/Revisão do dia|Daily review/.test(await p.locator('h1').innerText()), 'revisão espaçada abre com perguntas vencidas');

  // inglês
  await p.goto(`${BASE}?lang=en#/`);
  await p.waitForSelector('.mapa-folha');
  ok(/16 worlds/.test(await p.locator('.jornada-mapa h2').first().innerText()), 'tela em inglês');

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
  const ato1 = MUNDOS.filter(m => Number(m.numero) <= 4).flatMap(m => m.missoes);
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
  await pc.goto(`${BASE}#/licao/censo-ou-amostra`);
  await pc.waitForSelector('.licao');
  await passarLicao(pc, DEF['censo-ou-amostra'], 'censo-ou-amostra');
  await pc.waitForSelector('.etapa-rotulo');
  ok(await pc.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'celular sem rolagem lateral');
  await pc.goto(BASE);
  await pc.waitForSelector('.cena-reserva .m-corpo');
  ok(await pc.evaluate(() => getComputedStyle(document.querySelector('.m-corpo')).animationName) === 'none', 'com reduzir movimento o Finch fica parado');
  ok(await pc.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'início no celular sem rolagem lateral');

  // acessibilidade (axe), se disponível
  if (AXE) {
    const actx = await b.newContext({ locale: 'pt-BR', bypassCSP: true, reducedMotion: 'reduce' });
    const salvo = await p.evaluate(() => localStorage.getItem('finch-stat:v1'));
    await actx.addInitScript(v => { if (!localStorage.getItem('finch-stat:v1')) localStorage.setItem('finch-stat:v1', v); }, salvo);
    const pa = await actx.newPage();
    for (const url of ['', '#/diario', '#/licao/o-centro-que-engana', '#/missao/censo-ou-amostra', '#/diagnostico', '#/projeto', '#/certificado']) {
      await pa.goto(BASE + url); await pa.waitForTimeout(500);
      await pa.addScriptTag({ content: AXE });
      const r = await pa.evaluate(() => window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] } }));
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
