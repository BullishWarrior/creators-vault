// "Could You Survive If Everyone Forgot You Every 60 Seconds?" : loads everything, keeps the shot list, draws any second on demand.
import * as G from './stage.js';
import { T, DURATION } from './timeline.mjs';
const { W, H, THREE, renderer, fx, sets, loadSet, canvasTex } = G;
export const shots = []; let last = 0;
export const shot = (end, set, run, o = {}) => { shots.push({ start: last, end, set, run, ...o }); last = end; };
export const split = (end, a, b, over, o = {}) => { shots.push({ start: last, end, panes: [a, b], over, ...o }); last = end; };
export let lips = {};
// mouth shape of a voice file at time t
export const say = (file, t, clips) => { for (const c of clips) if (c.file === file && t >= c.start && t < c.end) { const i = (c.from + t - c.start) * 30, a = Math.floor(i), L = lips[file], f = (q) => (L[q][a] || 0) + ((L[q][a + 1] || 0) - (L[q][a] || 0)) * (i - a); return { talk: f('open'), wide: f('wide') }; } return { talk: 0 }; };

function sign(set, x, y, z, w, h, paint, ry = 0) { const s = 200, tex = canvasTex(w * s, h * s, (g) => { g.scale(s, s); paint(g, w, h); }); const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, transparent: true })); m.position.set(x, y, z); m.rotation.y = ry; m.renderOrder = 1; sets[set].add(m); }
const text = (s, size, col, o = {}) => (g, w, h) => { if (o.bg) { g.fillStyle = o.bg; g.fillRect(0, 0, w, h); } g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; s.split('\n').forEach((l, i, a) => { g.save(); g.translate(w / 2, h / 2 + (i - (a.length - 1) / 2) * size * 1.15 + size * 0.06); g.scale(size / 100, size / 100); g.font = '100px Comic'; g.fillText(l, 0, 0, (w * 0.94 * 100) / size); g.restore(); }); };
async function init() {
  const f = new FontFace('Comic', 'url(font/luckiest-guy-latin-400-normal.woff2)'); document.fonts.add(await f.load()); lips = await (await fetch('audio/lips.json')).json();
  await Promise.all([['town', '#a9d8f5'], ['market', '#dfe4da'], ['cafe', '#0d1a38'], ['theatre', '#cfe6e4'], ['house', '#f0d8a8'], ['room', '#c89c74'], ['police', '#dfe6ea'], ['cabin', '#cfe2f2']].map(([n, c]) => loadSet(n, c)));
  sign('town', -5.7, 2.985, -9.55, 5.6, 0.44, text('CORNER SHOP', 0.36, '#fff2c8')); sign('town', 4.8, 2.985, -9.55, 4.8, 0.44, text('CAFE  -  NEVER SHUTS', 0.32, '#fff2c8')); sign('town', -16.8, 2.985, -9.55, 4.8, 0.44, text('BOOKS', 0.36, '#ffe08a')); sign('town', 20.45, 2.985, -9.55, 4.6, 0.44, text('BARBER', 0.36, '#eaf6ff'));
  sign('market', -3.5, 3.1, -4.5, 5, 0.32, text('COLD DRINKS', 0.27, '#fff2c8')); sign('market', 3.9, 3.1, -4.5, 3.4, 0.32, text('PAY HERE', 0.27, '#fff2c8')); sign('market', 1.35, 2.3, -4.46, 0.7, 0.8, text('SMILE!\nYOU ARE\nON CCTV', 0.15, '#ffffff', { bg: '#d8322c' }));
  sign('market', 3.4, 0.56, -1.07, 1.5, 0.3, text('NO REFUNDS', 0.2, '#ffe9a8'));
  sign('cafe', 0.7, 2.65, -4.28, 1.6, 0.86, text('COFFEE  2.50\nTEA  2.00\nCAKE  3.00', 0.17, '#f4efe0')); sign('cafe', 2.65, 2.65, -4.28, 1.6, 0.86, text('OPEN\nALL NIGHT', 0.25, '#ffd27a')); sign('cafe', 4.6, 2.65, -4.28, 1.6, 0.86, text('NO WIFI.\nTALK TO\nSOMEBODY.', 0.17, '#f4efe0'));
  sign('theatre', -3.7, 2.95, -3.78, 0.95, 0.24, text('OPERATING', 0.16, '#ffffff'));
  sign('police', -5.1, 2.62, -3.9, 0.46, 0.26, text('1', 0.24, '#1b2f48')); sign('police', -3.35, 2.62, -3.9, 0.46, 0.26, text('2', 0.24, '#1b2f48')); sign('police', 2.36, 2.46, -3.86, 0.34, 0.4, text('WANTED\n?', 0.1, '#1b2f48')); sign('police', 2.85, 2.52, -3.86, 0.34, 0.4, text('CAKE\nFRIDAY', 0.1, '#1b2f48')); sign('police', 3.22, 2.44, -3.86, 0.34, 0.4, text('LOST\nCAT', 0.11, '#1b2f48'));
  sign('cabin', 13.75, 1.75, -1.46, 0.38, 0.38, text('WC', 0.22, '#ffffff')); sign('cabin', 11.8, 2.68, -1.5, 0.56, 0.18, text('EXIT', 0.15, '#ffffff')); sign('cabin', 0, 2.42, -9.23, 0.46, 0.15, text('EXIT', 0.13, '#ffffff'));
  await import('./story.js'); window.shots = shots; window.DURATION = DURATION;
}
const FULL = { x: 0, y: 0, w: W, h: H };
window.renderAt = (t) => {
  const i = Math.max(0, shots.findIndex((s) => t < s.end - 1e-6)), s = t >= last ? shots.at(-1) : shots[i], k = G.clamp((t - s.start) / (s.end - s.start));
  fx.setTransform(1, 0, 0, 1, 0, 0); fx.globalAlpha = 1; fx.clearRect(0, 0, W, H);
  if (s.panes) s.panes.forEach((p, j) => G.pane(p.r || { x: (j * W) / 2, y: 0, w: W / 2, h: H }, sets[p.set], i * 2 + j + 0.5, () => p.run(k, t), p)); else G.pane(FULL, sets[s.set], i * 2, () => s.run(k, t), s);
  G.vignette(s.vig ?? 0.42); s.over?.(k, t); renderer.getContext().finish();
};
init().then(() => { window.ready = true; });
