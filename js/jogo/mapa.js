// Finch.stat: o mapa da Reserva Avelã. O papel (relevo, riacho, mata e trilha) é a imagem pintada por
// ferramentas/mapa/gerar_mapa.py; aqui entram os 16 lugares, na posição de conteudo/mapa.json, e a ficha de cada um.
import { t, tx, L } from './i18n.js';
import { h, s } from './ui.js';
import { finchAnimado } from './mascote.js';

const IMG = new URL('../../img/', import.meta.url).href;
export const imagemLugar = numero => `${IMG}lugares/${numero}.webp`;
export const carregarMapa = async () => (await fetch(new URL('../../conteudo/mapa.json', import.meta.url))).json();

// ícones a tinta, no lugar dos emojis
const TRACOS = {
  cadeado: 'M5 11.500C7 11 17 11.200 19 11.500C19.500 14 19.300 18 18.800 20.500C14 21.200 9 21 5.300 20.500C4.700 18 4.600 14 5 11.500ZM8 11.300C7.500 2.500 16.500 2.300 16 11.300M12 15V17.500',
  sol: 'M12 7.500A4.500 4.500 0 1 1 11.900 7.500ZM12 2V4.500M12 19.500V22M2 12H4.500M19.500 12H22M5 5L6.700 6.800M17.300 17.200L19 19M19 5L17.200 6.800M6.800 17.300L5 19',
};
export const icone = nome => s('svg', { viewBox: '0 0 24 24', class: `icone-tinta icone-${nome}`, 'aria-hidden': 'true', focusable: 'false' }, s('path', { d: TRACOS[nome] }));

const posicionar = (el, layout, qual) => {
  for (const [sufixo, l] of [['l', layout.largo], ['e', layout.estreito]]) {
    const [x, y] = qual(l);
    el.style.setProperty(`--x${sufixo}`, `${(x / l.W * 100).toFixed(3)}%`);
    el.style.setProperty(`--y${sufixo}`, `${(y / l.H * 100).toFixed(3)}%`);
  }
  return el;
};

const folha = feita => s('svg', { viewBox: '0 0 24 24', class: `folhinha${feita ? ' feita' : ''}` }, s('path', { d: 'M4 20C3 9 10 3 21 3C21 14 15 21 4 20ZM4 20L15 9' }));

/** Ficha da clareira: abre por cima do mapa, com o desenho do lugar e as missões. */
function fichaLugar({ numero, nome, tema, missoes, lugar }) {
  const dlg = h('dialog', { class: 'ficha-lugar', 'aria-labelledby': `ficha-${numero}` },
    h('button', { class: 'botao-icone ficha-fechar', type: 'button', 'aria-label': t('fechar'), onclick: () => dlg.close() }, '✕'),
    h('img', { src: imagemLugar(numero), alt: '', width: 440, height: 330, loading: 'lazy' }),
    h('p', { class: 'ficha-lugar-n' }, `${t('mundo', { n: numero })} · ${lugar}`),
    h('h2', { id: `ficha-${numero}`, lang: 'en' }, nome),
    h('p', { class: 'ficha-tema' }, tema),
    missoes);
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); }); // clique fora da ficha
  return dlg;
}

/**
 * @param atos    [{ no, nome, sub, lugar, mundos: [{ numero, nome, tema, feitas, total, atual, futuro, missoes: Node }] }]
 * @param layout  conteudo/mapa.json
 */
export function mapaDaReserva(atos, layout) {
  let i = -1;
  return h('div', { class: 'mapa-folha' }, atos.map((a, k) => {
    const cab = h('div', { class: 'ato-cab' },
      h('h3', { class: 'ato-tit' }, `${a.no} · `, h('span', { lang: 'en' }, a.nome)),
      h('p', { class: 'ato-lugar' }, a.lugar, h('span', { class: 'ato-sub' }, a.sub)));
    return h('section', { class: `ato ato-${k}` }, posicionar(cab, layout, l => l.titulos[k]),
      h('ol', { class: 'mundos' }, a.mundos.map(m => {
        i += 1;
        const n = i;
        const completo = !m.futuro && m.feitas === m.total;
        const ficha = m.futuro ? null : fichaLugar({ ...m, lugar: a.lugar });
        const conta = m.futuro ? t('emBreve') : L(`${m.feitas} de ${m.total} missões`, `${m.feitas} of ${m.total} missions`);
        const li = h('li', { class: `mundo${completo ? ' mundo-completo' : ''}${m.atual ? ' mundo-atual' : ''}${m.futuro ? ' mundo-futuro' : ''}` },
          h('img', { class: 'lugar', src: imagemLugar(m.numero), alt: '', width: 440, height: 330, loading: 'lazy' }),
          completo ? h('span', { class: 'visto', 'aria-hidden': 'true' }, L('visto!', 'done!')) : null,
          h('h4', { class: 'mundo-nome' }, h('span', { class: 'mundo-n' }, m.numero), ' ', m.atual ? finchAnimado({ tamanho: 'mapa' }).el : null,
            m.futuro ? h('span', { lang: 'en' }, m.nome)
              : h('button', { type: 'button', class: 'abrir-lugar', 'aria-haspopup': 'dialog', onclick: () => ficha.showModal() }, h('span', { lang: 'en' }, m.nome), h('span', { class: 'visualmente-oculto' }, ` · ${conta}`))),
          h('p', { class: 'mundo-tema' }, m.tema),
          m.futuro ? h('p', { class: 'em-breve' }, icone('cadeado'), conta)
            : h('span', { class: 'folhinhas', 'aria-hidden': 'true' }, Array.from({ length: m.total }, (_, j) => folha(j < m.feitas))),
          ficha);
        return posicionar(li, layout, l => l.lugares[n]);
      })));
  }));
}
