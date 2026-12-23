// Finch.stat: o tentilhão Finch animado.
// Desenho igual ao da página (símbolo #ave-finch), separado em partes para ganhar vida:
//  - parado: respira, pisca, balança a cauda, inclina o corpo de vez em quando e acompanha o ponteiro com o olho;
//  - reações curtas: feliz (pulinho e asa batendo), pensa (inclina a cabeça), surpresa (olho arregalado), fala (bico mexendo), chega (entra pulando).
// Tudo é decorativo (aria-hidden). Com "reduzir movimento" do sistema ou animações desligadas no jogo,
// o CSS desliga as animações e o olho não segue o ponteiro: o Finch fica parado e bonito.
import { s } from './ui.js';

const TRACO = { stroke: '#263B38', 'stroke-width': '1.6', 'stroke-linejoin': 'round' };
const vivos = new Set();

function semMovimento() {
  return document.documentElement.classList.contains('sem-movimento') || matchMedia('(prefers-reduced-motion: reduce)').matches;
}

function desenho() {
  const pupila = s('g', { class: 'm-pupila' },
    s('circle', { cx: 151, cy: 132, r: 7.5, fill: '#263B38', stroke: '#F7F4EA', 'stroke-width': 1.4 }),
    s('circle', { cx: 153.6, cy: 129.4, r: 2.2, fill: '#fff', stroke: 'none' }));
  const olho = s('g', { class: 'm-olho' }, pupila);
  const bicoBaixo = s('path', { class: 'm-bico-baixo', d: 'M133 146L97 146L133 159Z', fill: '#865A2C' });
  const bico = s('g', { class: 'm-bico' },
    bicoBaixo,
    s('path', { d: 'M133 133L95 146L133 146Z', fill: '#9A6A37' }));
  const cabeca = s('g', { class: 'm-cabeca' },
    s('path', { d: 'M134 134C138 104 162 89 188 89C214 89 236 104 249 125C226 120 200 124 178 132C160 139 146 141 134 134Z', fill: '#557D9B' }),
    s('ellipse', { cx: 160, cy: 152, rx: 24, ry: 16, fill: '#DDAA78', stroke: 'none' }),
    s('path', { d: 'M150 112q8-6 16-7M168 102q9-4 18-4M192 98q10 0 18 3M210 106q8 3 14 8', fill: 'none', stroke: '#3D6381', 'stroke-width': 1.2, 'stroke-linecap': 'round' }),
    s('path', { d: 'M140 136C150 128 166 126 180 130', fill: 'none', stroke: '#F7F4EA', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-opacity': 0.7 }),
    s('ellipse', { class: 'm-bochecha', cx: 166, cy: 156, rx: 9, ry: 5, fill: '#E08C6A', stroke: 'none', opacity: 0 }),
    s('circle', { cx: 151, cy: 132, r: 10.5, fill: 'none', stroke: '#F7F4EA', 'stroke-width': 1.6, 'stroke-opacity': 0.85 }),
    bico, olho);
  const asa = s('g', { class: 'm-asa' },
    s('path', { d: 'M194 168C232 154 278 176 302 214C320 244 324 270 314 286C286 272 252 248 228 224C210 206 196 188 194 168Z', fill: '#2F4A42' }),
    s('path', { d: 'M212 186C240 182 268 198 284 222', fill: 'none', stroke: '#F7F4EA', 'stroke-width': 7, 'stroke-linecap': 'round' }),
    s('path', { d: 'M236 216C256 222 274 238 292 258', fill: 'none', stroke: '#F7F4EA', 'stroke-width': 4, 'stroke-linecap': 'round' }),
    s('path', { d: 'M262 236l40 36M250 246l46 34M276 226l32 32', fill: 'none', stroke: '#6C8279', 'stroke-width': 1.4, 'stroke-linecap': 'round' }),
    s('path', { d: 'M202 176q8 8 18 6q8 8 18 4q8 8 18 2M206 196q8 7 16 5q8 7 16 3', fill: 'none', stroke: '#6C8279', 'stroke-width': 1.2, 'stroke-linecap': 'round' }));
  const corpo = s('g', { class: 'm-corpo' },
    s('path', { d: 'M128 150C126 116 150 92 184 90C214 88 236 104 250 124C276 156 300 196 314 238C320 258 318 276 300 286C276 300 236 300 204 288C166 274 140 246 132 210C129 192 128 170 128 150Z', fill: '#8EA586' }),
    s('path', { d: 'M131 166C134 214 158 258 206 284C238 296 266 296 286 288C252 270 222 236 204 196C190 166 168 150 131 152Z', fill: '#CC915A' }),
    s('path', { d: 'M150 240C170 268 200 286 240 292C262 294 278 292 286 288C250 284 214 266 190 240C176 226 166 214 158 200Z', fill: '#A86F3E', 'fill-opacity': 0.45, stroke: 'none' }),
    s('path', { d: 'M142 170C150 166 162 166 172 172C166 182 156 188 146 186Z', fill: '#E7B98A', 'fill-opacity': 0.75, stroke: 'none' }),
    s('path', { d: 'M226 120q14 6 22 16M206 112q12 2 22 10', fill: 'none', stroke: '#6E8A66', 'stroke-width': 1.1, 'stroke-linecap': 'round' }),
    s('path', { d: 'M150 196q8 6 16 6M160 218q9 7 19 8M176 240q10 7 21 8M196 260q10 5 22 6M150 176q6 4 12 4M214 276q9 4 18 4', fill: 'none', stroke: '#8A5A2B', 'stroke-opacity': '.55', 'stroke-width': 1.3, 'stroke-linecap': 'round' }),
    asa, cabeca);
  const cauda = s('g', { class: 'm-cauda' },
    s('path', { d: 'M296 256L394 318L388 332L374 328L382 342L366 341L288 284Z', fill: '#34463F' }),
    s('path', { d: 'M300 268L384 326M296 276L372 334', fill: 'none', stroke: '#6C8279', 'stroke-width': 1.1, 'stroke-linecap': 'round' }));
  const pernas = s('path', { d: 'M214 286l-7 30M238 290l-2 28M197 318c3-4 10-4 14 0M207 316l4 6M226 320c3-4 10-4 14 0M236 318l4 6', fill: 'none', stroke: '#59412E', 'stroke-width': 4.8, 'stroke-linecap': 'round' });
  const sombra = s('ellipse', { class: 'm-sombra', cx: 222, cy: 334, rx: 70, ry: 7, fill: '#263B38', opacity: '.12', stroke: 'none' });
  const ave = s('g', { class: 'm-ave' }, s('g', { class: 'm-pulo' }, s('g', TRACO, cauda, pernas, corpo)));
  return { nos: [sombra, ave], pupila };
}

// Cria o Finch. tamanho: 'grande' (abertura), 'medio' (mapa, resultado) ou 'mini' (retorno, conversa).
export function finchAnimado({ tamanho = 'medio', classe = '', chegar = false } = {}) {
  const { nos, pupila } = desenho();
  const svg = s('svg', { viewBox: '84 80 320 270', class: `finch-vivo finch-${tamanho} ${classe}`, 'aria-hidden': 'true', focusable: 'false' }, ...nos);
  if (chegar) svg.classList.add('m-chega');
  const api = {
    el: svg,
    pupila,
    reagir(estado, ms = 1300) {
      if (!svg.isConnected) return;
      svg.classList.remove('m-feliz', 'm-pensa', 'm-surpresa', 'm-chega');
      void svg.getBoundingClientRect(); // reinicia a animação se a mesma reação vier duas vezes
      svg.classList.add(`m-${estado}`);
      clearTimeout(api._t);
      api._t = setTimeout(() => svg.classList.remove(`m-${estado}`), ms);
    },
    falar(ms = 1600) {
      svg.classList.add('m-fala');
      clearTimeout(api._f);
      api._f = setTimeout(() => svg.classList.remove('m-fala'), ms);
    },
  };
  vivos.add(api);
  return api;
}

// Retrato redondo do Finch que respira e pisca (nas conversas das missões)
export function retratoVivo(classe = '') {
  const a = finchAnimado({ tamanho: 'retrato' });
  a.el.setAttribute('viewBox', '84 70 190 190');
  const el = document.createElement('span');
  el.className = `retrato retrato-vivo ${classe}`;
  el.setAttribute('aria-hidden', 'true');
  el.append(a.el);
  requestAnimationFrame(() => a.falar(1400));
  return el;
}

// Reação de todos os Finch visíveis (por exemplo, ao acertar ou errar uma etapa)
export function reagirTodos(estado) {
  for (const a of [...vivos]) {
    if (!a.el.isConnected) { vivos.delete(a); continue; }
    a.reagir(estado);
  }
}

// O olho acompanha o ponteiro (só com movimento permitido); um único ouvinte para todos os Finch
let quadro = 0, px = 0, py = 0;
function olhar() {
  quadro = 0;
  if (semMovimento()) return;
  for (const a of [...vivos]) {
    if (!a.el.isConnected) { vivos.delete(a); continue; }
    const r = a.el.getBoundingClientRect();
    if (!r.width) continue;
    // centro do olho no desenho: (151,132) dentro do viewBox do Finch
    const vb = a.el.viewBox.baseVal;
    const esc = Math.min(r.width / vb.width, r.height / vb.height);
    const ox = r.left + (r.width - vb.width * esc) / 2 + (151 - vb.x) * esc, oy = r.top + (r.height - vb.height * esc) / 2 + (132 - vb.y) * esc;
    const dx = px - ox, dy = py - oy, d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 260) * 2.6;
    a.pupila.setAttribute('transform', `translate(${(dx / d * k).toFixed(2)} ${(dy / d * k).toFixed(2)})`);
  }
}
addEventListener('pointermove', e => { px = e.clientX; py = e.clientY; if (!quadro) quadro = requestAnimationFrame(olhar); }, { passive: true });
