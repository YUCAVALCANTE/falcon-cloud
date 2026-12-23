// Falcon.cloud: o falcão-peregrino Falcon, em origami, animado.
// As peças de papel (corpo, asa e cabeça) são os símbolos #f-corpo, #f-asa e #f-cabeca da página,
// gerados por ferramentas/gerar_arte.py. Aqui elas ganham vida:
//  - parado: respira, pisca, vira a cabeça de vez em quando e acompanha o ponteiro com o olho;
//  - reações curtas: feliz (pulinho e asa abrindo), pensa (cabeça inclinada), fala (cabeça balança), chega (pousa).
// Tudo é decorativo (aria-hidden). Com "reduzir movimento" do sistema ou animações desligadas no jogo,
// o CSS desliga as animações e o olho não segue o ponteiro: o Falcon fica parado.
import { s } from './ui.js';

const OLHO = { x: -50, y: -262 };
const vivos = new Set();

function semMovimento() {
  return document.documentElement.classList.contains('sem-movimento') || matchMedia('(prefers-reduced-motion: reduce)').matches;
}

function desenho() {
  const pupila = s('g', { class: 'm-pupila' },
    s('circle', { cx: OLHO.x, cy: OLHO.y, r: 6.5, fill: '#262a36' }),
    s('circle', { cx: OLHO.x - 2.2, cy: OLHO.y - 2.5, r: 2, fill: '#fff' }));
  const olho = s('g', { class: 'm-olho' },
    s('circle', { cx: OLHO.x, cy: OLHO.y, r: 11, fill: '#e2ad3f' }), pupila,
    // pálpebra: a pele do capuz desce sobre o olho na piscada
    s('ellipse', { class: 'm-palpebra', cx: OLHO.x, cy: OLHO.y, rx: 12, ry: 12, fill: '#2f3442' }));
  const cabeca = s('g', { class: 'm-cabeca' }, s('use', { href: '#f-cabeca' }), olho);
  const asa = s('g', { class: 'm-asa' }, s('use', { href: '#f-asa' }));
  const corpo = s('g', { class: 'm-corpo' }, s('use', { href: '#f-corpo' }), asa, cabeca);
  const sombra = s('ellipse', { class: 'm-sombra', cx: -26, cy: 6, rx: 46, ry: 5, fill: '#262a36', opacity: '.16' });
  const ave = s('g', { class: 'm-ave' }, s('g', { class: 'm-pulo' }, corpo));
  return { nos: [sombra, ave], pupila };
}

// Cria o Falcon. tamanho: 'cena' (pousado na torre do início), 'medio' (resultado), 'mini' (retorno) ou 'mapa'.
export function falconAnimado({ tamanho = 'medio', classe = '', chegar = false } = {}) {
  const { nos, pupila } = desenho();
  const svg = s('svg', { viewBox: '-115 -305 215 360', class: `falcon-vivo falcon-${tamanho} ${classe}`, 'aria-hidden': 'true', focusable: 'false' }, ...nos);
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

// Retrato do Falcon (folha céu com o canto dobrado) que respira e pisca, nas conversas das missões
export function retratoVivo(classe = '') {
  const a = falconAnimado({ tamanho: 'retrato' });
  a.el.setAttribute('viewBox', '-112 -300 150 150');
  const el = document.createElement('span');
  el.className = `retrato retrato-vivo ${classe}`;
  el.setAttribute('aria-hidden', 'true');
  el.append(a.el);
  requestAnimationFrame(() => a.falar(1400));
  return el;
}

// Reação de todos os Falcon visíveis (por exemplo, ao acertar ou errar uma etapa)
export function reagirTodos(estado) {
  for (const a of [...vivos]) {
    if (!a.el.isConnected) { vivos.delete(a); continue; }
    a.reagir(estado);
  }
}

// O olho acompanha o ponteiro (só com movimento permitido); um único ouvinte para todos os Falcon
let quadro = 0, px = 0, py = 0;
function olhar() {
  quadro = 0;
  if (semMovimento()) return;
  for (const a of [...vivos]) {
    if (!a.el.isConnected) { vivos.delete(a); continue; }
    const r = a.el.getBoundingClientRect();
    if (!r.width) continue;
    const vb = a.el.viewBox.baseVal;
    const esc = Math.min(r.width / vb.width, r.height / vb.height);
    const ox = r.left + (r.width - vb.width * esc) / 2 + (OLHO.x - vb.x) * esc, oy = r.top + (r.height - vb.height * esc) / 2 + (OLHO.y - vb.y) * esc;
    const dx = px - ox, dy = py - oy, d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 260) * 3;
    a.pupila.setAttribute('transform', `translate(${(dx / d * k).toFixed(2)} ${(dy / d * k).toFixed(2)})`);
  }
}
addEventListener('pointermove', e => { px = e.clientX; py = e.clientY; if (!quadro) quadro = requestAnimationFrame(olhar); }, { passive: true });
