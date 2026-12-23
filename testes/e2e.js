// Testes da página no Chromium.
// Uso: python3 -m http.server 8765 &  node testes/e2e.js http://localhost:8765/
const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.argv[2] || 'http://localhost:8765/';
const EMENTA = BASE + 'ementa/'; // a raiz abre o jogo; a página da ementa mora em /ementa/
const RAIZ = path.resolve(__dirname, '..');
let falhas = 0;
function ok(cond, msg) {
  if (cond) console.log('  ok  ' + msg);
  else { falhas++; console.log('  FALHOU  ' + msg); }
}

(async () => {
  const b = await chromium.launch();

  console.log('Arquivos e configuração');
  const html = fs.readFileSync(path.join(RAIZ, 'ementa', 'index.html'), 'utf8');
  const manifesto = JSON.parse(fs.readFileSync(path.join(RAIZ, 'manifest.webmanifest'), 'utf8'));
  ok(manifesto.icons.every(i => fs.existsSync(path.join(RAIZ, i.src))), 'todos os ícones do manifest existem');
  const locais = [...html.matchAll(/(?:href|src)="([^"#:?]+?)(?:#[^"]*)?"/g)].map(m => m[1]).filter(u => !u.startsWith('/'));
  ok(locais.every(u => fs.existsSync(path.join(RAIZ, 'ementa', u))), 'todos os arquivos referenciados pela página existem');
  ok(!/<script>(?!\s*$)/.test(html.replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/, '')), 'nenhum script inline (CSP)');
  ok(!/style="/.test(html), 'nenhum estilo inline (CSP)');
  const ld = JSON.parse(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/.exec(html)[1]);
  ok(ld['@type'] === 'Course' && ld.syllabusSections.length === 16 && ld.isAccessibleForFree, 'JSON-LD Course válido, com os 16 mundos e gratuito');
  ok(/<h1[^>]*>[\s\S]*Curso de estatística grátis/.test(html), 'o <h1> tem a busca principal (SEO)');
  ok(/<title>[^<]{20,62}<\/title>/.test(html), 'título com até ~60 caracteres');

  console.log('Desktop');
  const p = await b.newPage({ viewport: { width: 1366, height: 860 }, locale: 'pt-BR' });
  const erros = [];
  p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  p.on('pageerror', e => erros.push(e.message));
  await p.goto(EMENTA);
  await p.waitForTimeout(800);
  await p.keyboard.press('Tab');
  ok((await p.evaluate(() => document.activeElement.className)) === 'pular', 'o primeiro Tab leva ao link "Pular para o conteúdo"');
  ok((await p.locator('.mundo').count()) === 16, 'a ementa mostra os 16 mundos');
  ok((await p.locator('.ato').count()) === 4, 'os 4 atos aparecem');
  const jogaveis = JSON.parse(require('fs').readFileSync(require('path').join(__dirname, '..', 'conteudo', 'mundos.json'), 'utf8')).mundos.length;
  ok((await p.locator('.mundo[data-mvp]').count()) === jogaveis, 'os mundos jogáveis estão marcados');
  ok((await p.locator('.etapa').count()) === 6, 'o ciclo tem as 6 etapas');
  const semPar = await p.evaluate(() => [...document.querySelectorAll('[data-pt]')].filter(e => !e.hasAttribute('data-en')).length);
  ok(semPar === 0, 'todo texto em PT tem versão em EN');
  const filhos = await p.evaluate(() => [...document.querySelectorAll('[data-pt]')].filter(e => e.children.length).length);
  ok(filhos === 0, 'elementos traduzidos não têm filhos (a troca de idioma não apaga marcação)');
  ok(await p.evaluate(() => document.documentElement.lang) === 'pt-BR', 'abre em português num navegador em português');

  console.log('Bancada');
  ok((await p.locator('#grafico .int').count()) === 12, 'a bancada abre com 12 intervalos desenhados');
  await p.click('#b-zerar');
  ok((await p.textContent('#p-total')) === '0', 'Recomeçar zera o placar');
  await p.click('#b-vinte');
  ok((await p.textContent('#p-total')) === '20' && (await p.locator('#grafico .int').count()) === 20, 'Coletar 20 desenha 20 intervalos');
  const coerente = await p.evaluate(() => window.FSBancada.estado.lista.every(a => a.ok === (a.lo <= 50 && 50 <= a.hi) && Math.abs((a.hi - a.lo) / 2 - 1.96 * 10 / Math.sqrt(a.n)) < 1e-9));
  ok(coerente, 'cada intervalo é x̄ ± 1,96·10/√n e o ✓/✕ confere com o 50');
  await p.check('input[name="n"][value="100"]');
  ok((await p.textContent('#ep')) === '1,00', 'com n = 100 o erro padrão vira 1,00');
  await p.click('#b-uma');
  ok((await p.textContent('#ultima')).startsWith('Amostra 1 (n = 100)'), 'a última amostra é descrita em texto');
  ok((await p.locator('#tabela-corpo tr').count()) === 1, 'a tabela alternativa acompanha o gráfico');
  const cobertura = await p.evaluate(() => { const B = window.FSBancada; B.zerar(); B.coletar(4000, false); return B.estado.acertos / B.estado.total; });
  ok(cobertura > 0.93 && cobertura < 0.97, 'em 4000 amostras a cobertura fica perto de 95% (' + (100 * cobertura).toFixed(1) + '%)');

  await p.click('#b-idioma');
  ok(await p.evaluate(() => document.documentElement.lang) === 'en', 'o botão troca para inglês');
  ok((await p.textContent('#ementa-tit')) === 'Sixteen worlds in four acts', 'títulos mudam de idioma');
  ok((await p.getAttribute('#b-idioma', 'aria-label')) === 'PT: Mudar para português', 'o botão de idioma tem rótulo acessível');
  ok((await p.textContent('#ep')) === '1.00', 'números da bancada usam ponto decimal em inglês');
  await p.reload();
  ok(await p.evaluate(() => document.documentElement.lang) === 'en', 'a escolha de idioma é lembrada');
  await p.click('#b-idioma');

  await p.click('#b-movimento');
  ok((await p.getAttribute('#b-movimento', 'aria-pressed')) === 'true', 'o botão pausa as animações');
  ok(await p.evaluate(() => document.documentElement.classList.contains('parado')), 'a página entra no modo parado');
  await p.click('#b-movimento');

  ok(erros.length === 0, 'sem erros no console' + (erros.length ? ': ' + erros.join(' | ') : ''));

  console.log('Celular');
  const ctx = await b.newContext({ ...devices['Pixel 7'], locale: 'pt-BR' });
  const m = await ctx.newPage();
  await m.goto(EMENTA);
  await m.waitForTimeout(500);
  const transborda = await m.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  ok(transborda <= 0, 'sem rolagem horizontal no celular');
  await ctx.close();

  console.log('Movimento reduzido');
  const ctxR = await b.newContext({ reducedMotion: 'reduce', locale: 'pt-BR' });
  const r = await ctxR.newPage();
  await r.goto(EMENTA);
  await r.waitForTimeout(300);
  ok(await r.evaluate(() => document.documentElement.classList.contains('parado')), 'com "reduzir movimento" a página já abre parada');
  const ocultos = await r.evaluate(() => [...document.querySelectorAll('.revela')].filter(e => getComputedStyle(e).opacity !== '1').length);
  ok(ocultos === 0, 'com "reduzir movimento" todo conteúdo fica visível sem animação');
  const antes = await r.textContent('#p-total');
  await r.locator('#bancada').scrollIntoViewIfNeeded();
  await r.waitForTimeout(2000);
  ok((await r.textContent('#p-total')) === antes, 'com "reduzir movimento" a bancada não coleta sozinha');
  await ctxR.close();

  console.log('404');
  const e = await b.newPage();
  const resp = await e.goto(BASE + '404.html');
  ok(resp.ok() && (await e.textContent('h1')).includes('registro'), 'a página 404 abre');

  await b.close();
  console.log(falhas ? `\n${falhas} teste(s) falharam` : '\nTodos os testes passaram');
  process.exit(falhas ? 1 : 0);
})().catch(err => { console.error(err); process.exit(1); });
