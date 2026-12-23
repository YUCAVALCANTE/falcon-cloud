// Falcon.cloud · gera os PNGs a partir do SVG de origami (rode depois de ferramentas/gerar_arte.py):
// ícones (48, 180, 192, 512 e maskable) e a imagem de compartilhamento img/og.jpg (1200 × 630).
//   node ferramentas/gerar_imagens.mjs   (precisa do playwright)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const RAIZ = new URL('..', import.meta.url);
const svg = f => readFileSync(new URL(f, RAIZ), 'utf8');
const dataUrl = f => `data:image/svg+xml;base64,${Buffer.from(svg(f)).toString('base64')}`;

const b = await chromium.launch();
const p = await b.newPage();
async function foto(html, w, h, saida) {
  await p.setViewportSize({ width: w, height: h });
  await p.setContent(`<html><body style="margin:0">${html}</body></html>`);
  await p.waitForTimeout(300);
  await p.screenshot({ path: new URL(saida, RAIZ).pathname, ...(saida.endsWith('.jpg') ? { type: 'jpeg', quality: 86 } : {}) });
}
const icone = dataUrl('img/icone.svg');
for (const [n, f] of [[48, 'img/favicon-48.png'], [180, 'img/apple-touch-icon.png'], [192, 'img/icone-192.png'], [512, 'img/icone-512.png']])
  await foto(`<img src="${icone}" width="${n}" height="${n}" style="display:block">`, n, n, f);
// maskable: o desenho dentro da zona segura (80%)
await foto(`<div style="width:512px;height:512px;background:#a9c3d6;display:grid;place-items:center"><img src="${icone}" width="410" height="410"></div>`, 512, 512, 'img/icone-maskable-512.png');
// og: a cena do arquipélago com o falcão e o nome do jogo numa etiqueta de papel
const cena = dataUrl('img/cena.svg');
await foto(`<div style="position:relative;width:1200px;height:630px;overflow:hidden;background:#a9c3d6">
  <img src="${cena}" style="position:absolute;left:-60px;top:-40px;width:1320px">
  <div style="position:absolute;left:40px;bottom:40px;background:#efe6d4;padding:22px 56px 22px 28px;box-shadow:8px 10px 0 rgba(38,42,54,.2);clip-path:polygon(0 0,calc(100% - 30px) 0,100% 50%,calc(100% - 30px) 100%,0 100%);font-family:sans-serif;color:#262a36">
    <div style="font:800 54px/1 sans-serif;letter-spacing:-1px">Falcon<span style="color:#a24a1c">.cloud</span></div>
    <div style="font:600 24px/1.3 sans-serif;margin-top:8px">Computação em nuvem, jogando · grátis</div>
  </div></div>`, 1200, 630, 'img/og.jpg');
await b.close();
console.log('ícones e og.jpg gerados');
