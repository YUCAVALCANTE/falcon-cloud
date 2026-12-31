// Falcon.cloud: o mapa do Arquipélago Cirrus. Cada mundo é uma ilha de papel (img/ilhas/NN.svg, de
// ferramentas/gerar_arte.py) e os quatro atos são quatro grupos de ilhas ligados por pontes dobradas.
// A ilha abre uma ficha (diálogo) com o desenho e as missões. O layout é de grade (CSS), sem posições fixas:
// no computador, três ilhas por ato em zigue-zague; no celular, uma coluna que alterna os lados.
import { nomeDoMundo, nomeDoAto } from './nomes.js';
import { t, L } from './i18n.js';
import { h, s } from './ui.js';
import { falconAnimado } from './mascote.js';

const IMG = new URL('../../img/', import.meta.url).href;
export const imagemLugar = numero => `${IMG}ilhas/${numero}.svg`;

// ícones de traço, no lugar dos emojis
const TRACOS = {
  cadeado: 'M5 11.5C7 11 17 11.2 19 11.5C19.5 14 19.3 18 18.8 20.5C14 21.2 9 21 5.3 20.5C4.7 18 4.6 14 5 11.5ZM8 11.3C7.5 2.5 16.5 2.3 16 11.3M12 15V17.5',
  sol: 'M12 7.5A4.5 4.5 0 1 1 11.9 7.5ZM12 2V4.5M12 19.5V22M2 12H4.5M19.5 12H22M5 5L6.7 6.8M17.3 17.2L19 19M19 5L17.2 6.8M6.8 17.3L5 19',
};
export const icone = nome => s('svg', { viewBox: '0 0 24 24', class: `icone-tinta icone-${nome}`, 'aria-hidden': 'true', focusable: 'false' }, s('path', { d: TRACOS[nome] }));

// bandeirinha de papel por missão: dobrada ao meio; preenchida quando a missão está feita
const bandeira = feita => s('svg', { viewBox: '0 0 24 24', class: `bandeirinha${feita ? ' feita' : ''}` },
  s('path', { class: 'mastro', d: 'M5 22V3' }), s('path', { class: 'pano', d: 'M6 4L20 7.5L6 12Z' }), s('path', { class: 'dobra', d: 'M6 12L20 7.5L16 13Z' }));

/** Ficha da ilha: abre por cima do mapa, com o desenho e as missões. */
function fichaIlha({ numero, nome, tema, missoes, lugar }) {
  const dlg = h('dialog', { class: 'ficha-lugar', 'aria-labelledby': `ficha-${numero}` },
    h('button', { class: 'botao-icone ficha-fechar', type: 'button', 'aria-label': t('fechar'), onclick: () => dlg.close() }, '✕'),
    h('img', { src: imagemLugar(numero), alt: '', width: 400, height: 390, loading: 'lazy' }),
    h('p', { class: 'ficha-lugar-n' }, `${t('mundo', { n: numero })} · ${lugar}`),
    h('h2', { id: `ficha-${numero}` }, nomeDoMundo(nome)),
    h('p', { class: 'ficha-tema' }, tema),
    missoes);
  dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); }); // clique fora da ficha
  return dlg;
}

/**
 * @param atos [{ no, nome, sub, lugar, mundos: [{ numero, nome, tema, feitas, total, atual, missoes: Node }] }]
 */
export function mapaDoArquipelago(atos) {
  return h('div', { class: 'arquipelago' }, atos.map((a, k) => h('section', { class: `ato ato-${k}`, 'aria-labelledby': `ato-t-${k}` },
    h('div', { class: 'ato-cab' },
      h('h3', { class: 'ato-tit', id: `ato-t-${k}` }, `${a.no} · `, nomeDoAto(a.nome, a.sub).nome),
      h('p', { class: 'ato-lugar' }, a.lugar, h('span', { class: 'ato-sub' }, nomeDoAto(a.nome, a.sub).sub))),
    h('ol', { class: 'ilhas' }, a.mundos.map(m => {
      const completo = m.feitas === m.total;
      const ficha = fichaIlha({ ...m, lugar: a.lugar });
      const conta = L(`${m.feitas} de ${m.total} missões`, `${m.feitas} of ${m.total} missions`);
      return h('li', { class: `ilha${completo ? ' ilha-completa' : ''}${m.atual ? ' ilha-atual' : ''}` },
        h('div', { class: 'ilha-arte' },
          h('img', { class: 'ilha-img', src: imagemLugar(m.numero), alt: '', width: 400, height: 390, loading: 'lazy' }),
          m.atual ? h('span', { class: 'ilha-falcon' }, falconAnimado({ tamanho: 'mapa' }).el) : null),
        h('div', { class: 'ilha-placa' },
          h('h4', { class: 'mundo-nome' }, h('span', { class: 'mundo-n' }, m.numero), ' ',
            h('button', { type: 'button', class: 'abrir-lugar', 'aria-haspopup': 'dialog', onclick: () => ficha.showModal() },
              nomeDoMundo(m.nome), h('span', { class: 'visualmente-oculto' }, ` · ${conta}${completo ? L(', concluído', ', complete') : ''}`))),
          h('p', { class: 'mundo-tema' }, m.tema),
          h('span', { class: 'bandeirinhas', 'aria-hidden': 'true' }, Array.from({ length: m.total }, (_, j) => bandeira(j < m.feitas)))),
        ficha);
    })))));
}
