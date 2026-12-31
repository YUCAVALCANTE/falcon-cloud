// Falcon.cloud: tela focada das lições, missões e do diagnóstico (o mesmo jeito do Coral.py e do Silk.web):
// topo com "fechar", trilha e contador; barra de progresso; conteúdo no centro; botão principal fixo embaixo.
import { L } from './i18n.js';
import { nomeCurto } from './nomes.js';
import { h, limpar } from './ui.js';
import { imagemLugar } from './mapa.js';
import { falconAnimado } from './mascote.js';
import { gestoDeEspera } from './espera.js';
import { som } from './sons.js';

export function abrirFoco(raiz, { trilha, contador, fechar = '#/', mundo }) {
  document.body.classList.add('em-foco');
  const barra = h('div', { class: 'foco-barra-int' });
  const corpo = h('div', { class: 'foco-corpo' });
  const rodape = h('div', { class: 'foco-rodape-int' });
  rodape.addEventListener('click', e => { if (e.target.closest('.btn.primario')) som('pagina'); }); // se o botão já tocou acerto, erro ou fim, este fica quieto
  const cont = h('p', { class: 'foco-contador' }, contador || '');
  const ave = mundo ? falconAnimado({ tamanho: 'pouso' }) : null;
  const bandeira = h('span', { class: 'lugar-bandeira' });
  let ilha = null;
  const lugar = mundo ? h('figure', { class: 'foco-lugar', 'aria-hidden': 'true' },
    ilha = h('div', { class: 'lugar-ilha' }, h('img', { src: imagemLugar(mundo.numero), alt: '', width: 400, height: 390 }),
      h('span', { class: 'lugar-mastro' }, bandeira), ave.el),
    h('figcaption', {}, nomeCurto(mundo.nome))) : null;
  limpar(raiz).append(h('div', { class: 'foco' },
    h('header', { class: 'foco-topo' },
      h('a', { class: 'foco-fechar', href: fechar, 'aria-label': L('Fechar e voltar ao início', 'Close and go back home') }, h('span', { 'aria-hidden': 'true' }, '×')),
      h('a', { class: 'voltar-cf foco-cf', href: '/code-fauna/', 'aria-label': L('Voltar para a Code Fauna', 'Back to Code Fauna') }, h('span', { 'aria-hidden': 'true' }, '<'), h('span', { class: 'vt', 'aria-hidden': 'true' }, ' Code Fauna')),
      h('p', { class: 'foco-trilha' }, h('b', {}, 'Falcon.cloud'), h('span', { 'aria-hidden': 'true' }, ' / '), h('span', { class: 'visualmente-oculto' }, ' · '), trilha || ''),
      cont,
      h('div', { class: 'foco-barra', role: 'progressbar', 'aria-label': L('Andamento desta missão', 'Progress in this mission'), 'aria-valuemin': '0', 'aria-valuemax': '100', 'aria-valuenow': '0' }, barra)),
    h('div', { class: 'foco-conteudo' }, corpo,
      // o lugar do mapa onde a pessoa está, como desenho solto entre as páginas
      // a ilha do mundo, com o Falcon pousado (reage aos acertos e erros) e a bandeira que sobe a cada etapa
      lugar),
    // o arquipélago ao longe fecha a tela (ilustração, depois do conteúdo: não cobre nada)
    h('div', { class: 'foco-horizonte', 'aria-hidden': 'true' }),
    h('footer', { class: 'foco-rodape' }, rodape)));
  if (ilha) gestoDeEspera(ilha, () => true, () => { ave.reagir('feliz'); ave.falar(); });
  const caixaBarra = barra.parentElement;
  // retorno novo (acerto, erro, pista) nunca fica escondido atrás do topo ou do botão fixo
  new MutationObserver(ms => {
    const alvo = ms.map(m => m.target).find(t => t.classList?.contains('retorno-area') && t.childElementCount);
    if (alvo && ave) ave.reagir(alvo.querySelector('.retorno-ok') ? 'feliz' : alvo.querySelector('.retorno-nao') ? 'pensa' : 'fala');
    if (alvo) requestAnimationFrame(() => alvo.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }));
  }).observe(corpo, { childList: true, subtree: true });
  return {
    corpo, rodape,
    // frac: quanto desta missão já foi; com k e n, o contador diz também em que passo a pessoa está
    progresso(frac, k, n) {
      const p = Math.max(0, Math.min(1, frac));
      if (n) cont.textContent = `${contador || ''} · ${L(`passo ${Math.min(k, n)} de ${n}`, `step ${Math.min(k, n)} of ${n}`)}`;
      barra.style.width = `${(p * 100).toFixed(1)}%`;
      bandeira.style.bottom = `${(p * 78).toFixed(1)}%`;
      lugar?.classList.toggle('lugar-completo', p >= 1);
      caixaBarra.setAttribute('aria-valuenow', String(Math.round(p * 100)));
    },
    contador(txt) { cont.textContent = txt; },
  };
}

export function fecharFoco() { document.body.classList.remove('em-foco'); }
