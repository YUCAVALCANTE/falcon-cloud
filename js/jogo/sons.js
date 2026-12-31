// Falcon.cloud: os sons do jogo, calculados na hora com Web Audio, sem nenhum arquivo. Papel dobrado e vento.
// Dois controles nos ajustes: os sons do jogo e a voz do bicho. Nada toca antes do primeiro toque da pessoa.
let ligado = true, voz = true, a = null, ultimo = 0;
export const somLigado = () => ligado;
export const vozLigada = () => voz;
export function ligarSons(sons, bicho) { ligado = !!sons; voz = !!bicho; }

const mesa = (a, saida) => {
  const tom = (f, t, d, v, tipo = 'sine', { ate = f, ataque = 0.006, meio = 0 } = {}) => {
    const o = a.createOscillator(), g = a.createGain(); o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (meio) o.frequency.exponentialRampToValueAtTime(meio, t + d * 0.4);
    o.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(g).connect(saida); o.start(t); o.stop(t + d + 0.03);
  };
  const sopro = (t, d, v, f, { ate = f, q = 1, ataque = 0.01, tipo = 'bandpass' } = {}) => {
    const n = Math.ceil(a.sampleRate * d), b = a.createBuffer(1, n, a.sampleRate), x = b.getChannelData(0); for (let i = 0; i < n; i++) x[i] = Math.random() * 2 - 1;
    const s = a.createBufferSource(), k = a.createBiquadFilter(), g = a.createGain(); s.buffer = b; k.type = tipo; k.Q.value = q; k.frequency.setValueAtTime(f, t); k.frequency.exponentialRampToValueAtTime(ate, t + d);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + ataque); g.gain.exponentialRampToValueAtTime(0.0001, t + d);
    s.connect(k).connect(g).connect(saida); s.start(t);
  };
  return { tom, sopro, a, saida };
};
const VOLUME = {certo: 0.42, erro: 0.99, pagina: 0.72, fim: 0.51, bicho: 1.38};
const SONS = {
  pagina: ({ sopro }, t) => { sopro(t, 0.09, 0.5, 3200, { ate: 1800 }); sopro(t + 0.11, 0.14, 0.35, 2100, { ate: 4200 }); return 0.3; },
  certo: ({ sopro, tom }, t) => { sopro(t, 0.05, 0.6, 3600); sopro(t + 0.05, 0.5, 0.3, 500, { ate: 1700, ataque: 0.15, q: 1.5 }); [587, 880, 1175].forEach((f, i) => { tom(f, t + 0.08 + i * 0.08, 0.8, 0.2, 'triangle'); tom(f * 2.76, t + 0.08 + i * 0.08, 0.18, 0.035); }); return 1.1; },
  erro: ({ sopro, tom }, t) => { sopro(t, 0.55, 0.42, 1500, { ate: 260, q: 1.6, ataque: 0.05 }); tom(294, t + 0.05, 0.4, 0.16, 'triangle', { ate: 220 }); return 0.6; },
  fim: ({ sopro, tom }, t) => { sopro(t, 1.5, 0.34, 350, { ate: 2200, q: 1.4, ataque: 0.7 }); [440, 587, 659, 880, 1175, 1319].forEach((f, i) => tom(f, t + i * 0.13, i > 4 ? 1.4 : 0.7, 0.17, 'triangle')); return 2.1; },
  // asas e o grito repetido do falcão-peregrino
  bicho: ({ sopro, tom, a, saida }, t) => {
    [0, 0.16, 0.32].forEach(d => sopro(t + d, 0.13, 0.5, 420, { ate: 240, q: 0.8, ataque: 0.04 }));
    const k = a.createBiquadFilter(), g = a.createGain(); k.type = 'bandpass'; k.frequency.value = 2700; k.Q.value = 2.2; g.gain.value = 1; k.connect(g).connect(saida);
    for (let i = 0; i < 6; i++) { const q = t + 0.6 + i * 0.145, m = mesa(a, k); m.tom(1650, q, 0.1, 0.34 - i * 0.025, 'sawtooth', { meio: 2250, ate: 1500, ataque: 0.012 }); m.sopro(q, 0.08, 0.3, 2900, { q: 1 }); }
    return 1.6;
  },
  
};
function tocar(nome) {
  if (document.hidden || (navigator.userActivation && !navigator.userActivation.hasBeenActive)) return;
  try {
    a ||= new (window.AudioContext || window.webkitAudioContext)();
    if (a.state === 'suspended') a.resume();
    const g = a.createGain(); g.gain.value = VOLUME[nome]; g.connect(a.destination);
    SONS[nome](mesa(a, g), a.currentTime + 0.02);
  } catch { /* sem áudio, sem problema */ }
}
/** certo, erro, pagina ou fim. Dois sons no mesmo instante viram um só. */
export function som(nome) {
  if (!ligado || performance.now() - ultimo < 250) return;
  ultimo = performance.now(); tocar(nome);
}
let falou = 0;
export function vozDoBicho() {
  if (!voz || performance.now() - falou < 900) return;
  falou = performance.now(); tocar('bicho');
}
