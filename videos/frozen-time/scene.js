// "Could You Survive If Time Froze Forever?": every shot of the video, in order.
import { THREE, A, W, H, U, V, renderer, camera, fx, clamp, ease, span, back, lerp, lerp2, blinkAt, blinks, sets, loadSet, view, begin, setTint, prop, person, lying, look, mesh, canvasTex, floorBlob, worldOf, artAt } from './engine.js';
import { SECTIONS, T, local, DURATION, STOP, RESTART, STOP2 } from './timeline.mjs';

const hd = (x, y, shape = 'open', bend, front = true, rot, held, extra) => ({ at: [x, y], shape, bend, front, rot, held, ...extra });
const REST = null;
// gestures: [left, right]
const G = {
  think: () => [REST, hd(74, -950, 'fist', -1)],
  shrug: (k = 1) => [hd(lerp(-218, -330, k), lerp(-604, -810, k), 'open', -1, true, -0.9), hd(lerp(218, 330, k), lerp(-604, -810, k), 'open', 1, true, 0.9)],
  up: () => [hd(-300, -1230, 'open', -1, true, -0.25), hd(300, -1230, 'open', 1, true, 0.25)],
  hipL: () => [hd(-196, -690, 'fist', 1, true), REST],
  stop: () => [hd(-250, -900, 'open', -1, true, -0.15), hd(250, -900, 'open', 1, true, 0.15)],
  ache: () => [hd(-90, -760, 'fist', 1, true), hd(90, -720, 'fist', -1, true)],
};
const walk = (t, k = 1, w = 9) => { const p = t * w, s = Math.sin(p), c = Math.cos(p); return { feet: [[-68 + s * 105 * k, -Math.max(0, c) * 52 * k, s * 0.12 * k], [68 - s * 105 * k, -Math.max(0, -c) * 52 * k, -s * 0.12 * k]], bob: -Math.abs(s) * 14 * k, tilt: Math.sin(p) * 0.03 * k, hands: [hd(-214 - s * 70 * k, -622 + Math.abs(s) * 14, 'fist', 1, false), hd(214 - s * 70 * k, -622 + Math.abs(s) * 14, 'fist', -1, false)] }; };
const idle = (t, n = 0) => ({ bob: Math.sin(t * 2.3 + n) * 4, sq: Math.sin(t * 2.3 + n) * 0.006, blink: blinks(t, n), tilt: Math.sin(t * 0.8 + n) * 0.025 });
const sitR = { drop: 470, feet: [[214, 0], [560, -26, -1.25]], kneeSide: [-1, -1] }; // on the floor, right leg stretched out
const drink = (k, fill = 1) => [REST, hd(lerp(230, 128, k), lerp(-800, -1010, k), 'fist', 1, true, 0.3, (g) => { g.translate(lerp(10, -26, k), -30); g.rotate(lerp(0.1, -1.15, k)); g.translate(0, -34); A.waterBottle(g, fill, 0.95); })];

const shots = [];
let last = 0;
const add = (end, set, run, o = {}) => { shots.push({ start: last, end, set, run, ...o }); last = end; };
// shot that ends at second `s` of section `id`; run(k, t, s) gets progress, video time, voice time
const S = (id) => (s, set, run, o) => add(T(id, s), set, (k, t) => run?.(k, t, local(id, t)), o);
const card = (id, s, label) => add(T(id, s), null, (k, t) => dayCard(label, k), { hud: false });

// --- the frozen street ----------------------------------------------------------
const CROWD = [ // x, z, colour, direction, walk phase, face, hair
  [-3.9, -7.4, 'purple', 1.5, 0.6, 'calm'], [-0.4, -8.0, 'gold', -1.5, 2.2, 'happy', 'black'], [1.3, -7.2, 'teal', 1.5, 3.9, 'calm'], [4.9, -8.2, 'purple', -1.4, 1.1, 'happy', 'blonde'],
  [-1.7, -4.2, 'teal', 0.5, 0.9, 'calm'], [-8.2, -7.6, 'green', 1.5, 2.4, 'happy'], [7.4, -7.6, 'gold', -1.5, 4.2, 'calm'], [10.2, -7.9, 'teal', 1.5, 0.4, 'happy', 'bob'],
];
function crowd(t, live = 0, skip = []) { // live = seconds since the world restarted
  CROWD.forEach(([x, z, top, dir, ph, face, hair], i) => {
    if (skip.includes(i)) return; const go = live > 0, m = walk(live + ph / 9, 0.95);
    person('c' + i, x + Math.sin(dir) * live * 1.15, z + Math.cos(dir) * live * 0.5, { ...m, top, hair, face, blink: go ? blinks(t, i) : 0 }, { dir, still: go ? undefined : 'c' });
  });
}
const gary = (t, o = {}) => person('gary', -5.35, -4.75, { top: 'gold', face: 'calm', look: [0.5, 0.1], feet: [[-60, 0], [64, 0]], hands: [REST, REST], ...o }, { dir: 0.3, still: 'g' + (o.note || '') });
const BUSX = 6.6;
const bus = (x = BUSX) => { sets.bus.visible = true; sets.bus.position.set(x, 0, -4.6); };
const busShadow = (x) => prop('busb', x, 0, -3.9, () => {}, { box: [-1, -1, 1, 1], shadow: [8, 3.4], shadowAt: [x, 0.012, -4.5], still: 'b' });
const GX = 2.86, GZ = -4.35; // the girl
const girl = (x, z, p, o = {}) => person('girl', x, z, { top: 'girl', hair: 'pig', face: 'shock', ...p }, { scale: 0.64, ...o });
const girlFrozen = (dir = 0.9) => girl(GX, GZ, { face: 'shock', look: [0.5, -0.3], feet: [[-110, 0, 0.1], [100, -34, -0.25]], hands: [hd(-300, -880, 'open', -1, true, -0.8), hd(300, -900, 'open', 1, true, 0.8)], tilt: 0.05 }, { dir, still: 'g' });
const doc = (x, z, p, o = {}) => person('doc', x, z, { top: 'doc', hair: 'bob', specs: true, face: 'calm', ...p }, o);
const DX = -8.6, DZ = -1.2; // where the doctor froze, mid-step
const docFrozen = (o = {}) => { doc(DX, DZ, { ...walk(0.17, 1), face: 'happy', look: [0.3, 0], hands: [hd(-250, -640, 'fist', 1, true, undefined, (g) => { g.translate(-4, 112); A.medBag(g); }), hd(236, -700, 'fist', -1, false)], ...o }, { dir: 0.7, still: 'd' }); };
const streetBase = (t, x = BUSX) => { bus(x); busShadow(x); };

// --- kitchen --------------------------------------------------------------------
const BX = -2.42, BY = 0.965 + 142 * U, BZ = 0.72;
const bits = [...Array(24)].map((_, i) => { const a = i * 2.4, r = Math.sqrt(i / 24); return [Math.cos(a) * r * 112, 6 + Math.sin(a) * r * 19, 13]; });
function pour(t, hx, hz, at, resume = 0) { // milk and bowl; `resume` = seconds after the restart
  const live = Math.min(t, STOP) + resume, hold = t > STOP && !resume, spout = artAt(worldOf([at[0] + 204, at[1] + 46], hx, 0, hz), BX, BY, BZ);
  const fall = clamp((live - 14.5) / 0.32), fill = clamp((live - 14.8) / 1.6);
  prop('bowl', BX, BY, BZ, (g) => {
    A.bowl(g, fill * 0.98, bits.map(([x, y, r], i) => [x, y + Math.sin(i + (hold ? STOP : t) * 6) * 1.8 * fill, r]));
    g.save(); g.beginPath(); g.rect(-300, -1100, 900, 1112); g.clip(); A.milkStream(g, spout, [16, 26], fall ** 1.6, live * 30); g.restore();
    if (fall >= 1) for (let i = 0; i < 9; i++) { // splash crown, caught in the air
      const ph = (live * 2.3 + i * 0.37) % 1, d = (i % 2 ? 1 : -1) * (36 + i * 9);
      g.beginPath(); g.ellipse(16 + d * (0.4 + ph), -Math.sin(ph * Math.PI) * (70 + (i * 31) % 50), 8 + (i % 3) * 3, 10 + (i % 3) * 3, 0, 0, 7);
      g.lineWidth = 11; g.strokeStyle = A.INK; g.stroke(); g.fillStyle = '#fff'; g.fill();
    }
  }, { box: [-300, -1000, 500, 170], shadow: [0.72, 0.4], shadowAt: [BX, 0.972, BZ] });
}
function kitchen(t) {
  const live = Math.min(t, STOP), hold = t > STOP, react = span(t, STOP + 0.16, STOP + 0.4), tip = span(live, 14.05, 14.45), hx = -3.18, hz = -0.12;
  const jump = Math.sin(clamp((t - STOP - 0.14) / 0.34) * Math.PI) * 30, at = [lerp(300, 338, tip), lerp(-840, -960, tip) + (hold ? 0 : Math.sin(t * 6) * 3)];
  person('hero', hx, hz, {
    face: A.blendFace('happy', 'shock', react), look: [lerp(0.4, 0.5, react), lerp(0.62, 0.3, react)], yaw: 0.45, blink: blinkAt(t, 14.35, 15.9), bob: hold ? -jump : Math.sin(t * 2.6) * 4, sq: hold ? Math.sin(clamp((t - STOP - 0.1) / 0.5) * Math.PI * 2) * 0.05 : 0,
    headOff: [lerp(12, -26, react), lerp(8, -10, react) - jump * 0.3], tilt: hold ? -0.07 * react : 0.05 + Math.sin(t * 2.6) * 0.014,
    hands: [{ at: lerp2([-214, -604], [-262, -780], react), shape: react > 0.5 ? 'open' : 'fist', bend: react > 0.5 ? -1 : 1, rot: react > 0.5 ? -0.5 : undefined },
      { at, bend: 1, front: true, rot: 0.5, held: (q) => { q.translate(58, -16); q.rotate(lerp(-0.75, 0, tip)); A.carton(q); } }] }, { floor: 0.03 });
  pour(t, hx, hz, at);
}
const cartonHung = (t, resume = 0) => { // the milk carton he let go of, still pouring nothing
  prop('carton', -3.18 + (338 + 58) * U, 0.024 + 976 * U, -0.1, (g) => A.carton(g), { box: [-220, -220, 220, 220], still: 'c' }); pour(STOP + 1, -3.18, -0.12, [338, -960], resume);
};
const mumFrozen = (o = {}) => { const mx = 2.55, mz = -0.7;
  person('mum', mx, mz, { top: 'mum', hair: true, face: 'sneeze', look: [0.5, 0.35], yaw: 0.75, tilt: 0.2, lean: 0.12, headOff: [56, 26], feet: [[-92, 0], [84, 0]], hands: [hd(-330, -760, 'open', -1, false, -1.0), hd(330, -860, 'open', 1, true, 0.9, null, { spread: 1.2 })], ...o }, { y: 0.04, still: 'm' });
  const m = worldOf([250, -1130], mx, 0.04, mz); prop('spray', m.x, m.y, m.z + 0.06, (g) => A.sneezeSpray(g, 1), { box: [-60, -330, 640, 380], still: 's' }); };

// --- storeroom ------------------------------------------------------------------
let rug, bodyShadow, mum;
const CX = 2.3, CZ = 0.72; // water crate on the rug
function rugAndCrate(pull = 0, o = {}) { rug.visible = true; rug.position.set(1.95 - pull, 0.0205, 0.95); prop('crate', CX - pull, 0.02, CZ, (g) => A.crate(g), { box: [-300, -440, 300, 40], shadow: [0.95, 0.4], still: 'k' }); }
const hungGlass = (fall = 0) => { const gx = 1.13, gy = 0.7; prop('glass', gx, gy, 1.02, (g) => A.glass(g, 0), { box: [-360, -190, 240, 430], shadow: [0.85, 0.4], shadowAt: [gx - 0.1, 0.0235, 1.02], still: 'g' }); };
function floorman(t, o = {}) { // reaching for the glass, then giving up
  const give = span(t, 6.75, 7.5), strain = Math.max(0, Math.sin((t - 2.2) * 2.1)) * (t < 6.6 ? 1 : 0), tremble = strain * Math.sin(t * 43) * 5, slump = span(t, 11.2, 11.9);
  const x = lerp(18 + tremble * 0.4, 112, give), y = lerp(-1520 - strain * 42 + tremble, -1400, give); bodyShadow.forEach((m) => { m.visible = true; });
  lying('hero', -1.95, 0, 1, 1, { face: t < 6.75 ? A.blendFace('weak', 'strain', strain) : 'weak', look: slump > 0 ? [lerp(0.85, 0.05, slump), lerp(0, 0.25, slump)] : [0.9, -0.05], blink: Math.max(blinkAt(t, 1.4, 5.9, 8.6, 12.55), span(t, 7.0, 7.3) * (1 - span(t, 7.8, 8.1)) * 0.8),
    tilt: -1.42 + give * 0.08 + slump * 0.06, headOff: [-168 + Math.sin(t * 1.7) * 4 + give * 40 + slump * 30, 26], sweat: 0.2 + (t % 3) * 0.12, feet: [[-60, 0, -0.1], [72, 18, 0.12]], splint: 0,
    hands: [{ at: [-30, -700], shape: 'fist', bend: 1 }, { at: [x, y], shape: 'open', spread: 0.55 + strain * 0.5, len: Math.hypot(x - 160, y + 978) / 382 * 1.012, bend: 1, front: true }], ...o });
}

// --- 2D drawings ------------------------------------------------------------------
const font = (s) => `bold ${s}px "DejaVu Sans"`, comic = (s) => `${s}px Comic`;
function title(text, x, y, size, color = '#ffd84a', { rot = -0.03, k = 1, align = 'center', stroke = 0.22 } = {}) {
  if (k <= 0) return; fx.save(); fx.translate(x, y); fx.rotate(rot); fx.scale(k, k); fx.font = comic(size); fx.textAlign = align; fx.textBaseline = 'middle'; fx.lineJoin = 'round';
  fx.lineWidth = size * stroke; fx.strokeStyle = '#070b1c'; fx.fillStyle = '#070b1c'; fx.strokeText(text, size * 0.03, size * 0.09); fx.strokeText(text, 0, 0); fx.fillStyle = color; fx.fillText(text, 0, 0); fx.restore();
}
const pop = (t, at, out = 1e9) => back((t - at) / 0.28) * (1 - span(t, out, out + 0.18)) * (t >= at ? 1 : 0);
function backdrop(c1 = '#0e4664') { fx.fillStyle = '#061426'; fx.fillRect(0, 0, W, H); const g = fx.createRadialGradient(W / 2, H / 2, 60, W / 2, H / 2, 1000); g.addColorStop(0, c1); g.addColorStop(1, 'rgba(6,20,38,0)'); fx.fillStyle = g; fx.fillRect(0, 0, W, H); }
function pipes(k, t, s) { // cutaway: water stuck in the pipe, pump stuck behind it
  backdrop('#17506e'); fx.save(); fx.translate(W / 2 + lerp(120, -120, ease(k)), H / 2 + 40); fx.scale(1.12, 1.12);
  const wall = (pts, w, c) => { fx.lineCap = 'butt'; fx.lineJoin = 'round'; for (const [ww, cc] of [[w + 34, A.INK], [w, c]]) { A.poly(fx, pts); fx.lineWidth = ww; fx.strokeStyle = cc; fx.stroke(); } };
  const path = [[-420, 60], [150, 60], [150, -150], [520, -150], [520, 40]];
  wall(path, 190, '#8fa6ba'); wall(path, 118, '#0d2236'); wall(path, 104, '#2fb4ee');
  A.streak(fx, [[-400, 22], [118, 22]], 12, '#c8f4ff'); A.streak(fx, [[190, -188], [540, -188]], 12, '#c8f4ff');
  for (let i = 0; i < 11; i++) { const x = -380 + i * 48; fx.beginPath(); fx.arc(x, 78 + Math.sin(i * 2.3) * 20, 7 + (i % 3) * 3, 0, 7); fx.lineWidth = 5; fx.strokeStyle = '#e4fbff'; fx.stroke(); }
  for (const x of [-250, 20]) { fx.beginPath(); fx.roundRect(x - 26, -58, 52, 236, 12); A.inked(fx, '#6f879c', 13); }
  A.oval(fx, 520, 78, 92, 24); A.inked(fx, '#6f879c', 13); A.droplet(fx, 520, 128, 30);
  // pump
  const hot = span(s, 6.5, 6.9), jit = hot * Math.sin(t * 60) * 5 * (1 - span(s, 7.4, 7.7)); fx.translate(-620 + jit, 60);
  A.oval(fx, 0, 0, 230, 230); A.inked(fx, A.grad(fx, -230, 230, ['#ff8a4a', '#b8431c'])); A.oval(fx, 0, 0, 168, 168); A.inked(fx, '#122c44', 12);
  fx.save(); fx.rotate(0.4 + hot * 0.12 * Math.sin(t * 34) * (1 - span(s, 7.4, 7.7))); for (let i = 0; i < 5; i++) { fx.rotate(Math.PI * 0.4); fx.beginPath(); fx.moveTo(-14, 0); fx.quadraticCurveTo(-66, -92, 6, -146); fx.quadraticCurveTo(52, -96, 26, 0); fx.closePath(); A.inked(fx, '#cfdbe6', 10); } A.oval(fx, 0, 0, 40, 40); A.inked(fx, '#ffd84a', 11); fx.restore();
  fx.restore(); title('STUCK', 1180, 200, 130, '#8ff4ff', { k: pop(s, 5.2) }); title('ALSO STUCK', 470, 940, 110, '#ffd84a', { k: pop(s, 7.0) });
}
function fridgeWorld(k, t, s) { // the whole world is a fridge
  backdrop('#1a5c74'); const o = back((s - 33.9) / 0.5); fx.save(); fx.translate(W / 2, H / 2 + 30); const z = lerp(1, 1.08, k); fx.scale(z, z);
  fx.beginPath(); fx.roundRect(-330, -460, 660, 920, 50); A.inked(fx, A.grad(fx, -460, 460, ['#f6efdc', '#cfc3a4']), 20); fx.beginPath(); fx.roundRect(-270, -400, 540, 800, 26); A.inked(fx, A.grad(fx, -400, 400, ['#d9f7ff', '#7fc4dc']), 14);
  const gl = fx.createRadialGradient(0, -20, 40, 0, 0, 480); gl.addColorStop(0, 'rgba(255,255,255,.9)'); gl.addColorStop(1, 'rgba(255,255,255,0)'); fx.fillStyle = gl; fx.fillRect(-270, -400, 540, 800);
  for (const y of [-250, 250]) A.streak(fx, [[-262, y], [262, y]], 16, '#5fa8c0'); fx.save(); fx.translate(-150, -304); A.tin(fx, 0.62); fx.restore(); fx.save(); fx.translate(30, -306); A.apple(fx, 0.5); fx.restore(); fx.save(); fx.translate(170, 322); A.waterBottle(fx, 1, 0.42); fx.restore(); fx.save(); fx.translate(-120, 320); A.apple(fx, 0.52); fx.restore();
  A.oval(fx, 0, 0, 208, 208); A.inked(fx, A.grad(fx, -200, 200, ['#3fb8f2', '#0f5fae'])); fx.save(); A.oval(fx, 0, 0, 208, 208); fx.clip(); fx.fillStyle = '#58c46a'; for (const [x, y, a, b, r] of [[-96, -84, 96, 66, 0.5], [-52, 74, 52, 84, 0.2], [96, -50, 78, 104, -0.4], [128, 118, 56, 38, 0.3]]) { A.oval(fx, x, y, a, b, r); fx.fill(); } fx.fillStyle = 'rgba(4,10,44,.25)'; A.oval(fx, 60, 70, 260, 230, 0.6); fx.fill(); fx.restore();
  for (const x of [-62, 62]) { A.oval(fx, x, -20, 44, 50); fx.fillStyle = A.CREAM; fx.fill(); fx.lineWidth = 8; fx.strokeStyle = A.INK; fx.stroke(); A.oval(fx, x, -10, 17, 25); fx.fillStyle = A.INK; fx.fill(); } A.streak(fx, [[-26, 72], [-8, 62], [8, 74], [26, 62]], 10, A.INK); for (const [x, y] of [[-150, -160], [150, -165], [-176, 130]]) { fx.save(); fx.translate(x, y); A.burst(fx, 6, 4, 30, 6, '#ffffff'); fx.restore(); }
  // door swinging open
  fx.save(); fx.translate(-330, 0); fx.transform(lerp(1, -0.62, o), lerp(0, 0.1, o), 0, 1, 0, 0); fx.beginPath(); fx.roundRect(0, -460, 660, 920, 50); A.inked(fx, A.grad(fx, -460, 460, ['#efe5cb', '#b8ab8a']), 20); if (o > 0.5) { for (const y of [-240, 20, 280]) { fx.beginPath(); fx.roundRect(70, y, 520, 90, 16); A.inked(fx, '#9fd4e4', 11); } } else { fx.beginPath(); fx.roundRect(560, -120, 40, 260, 18); A.inked(fx, '#8b8f8e', 10); } fx.restore();
  fx.restore();
}
function dayCard(label, k) { // glowing clock spinning back to eight, as in the clock-machine room
  k = clamp(k); backdrop(); fx.save(); fx.translate(W / 2, H / 2); const z = lerp(1.08, 1, ease(k * 2)); fx.scale(z, z);
  fx.shadowColor = '#2fd6f5'; fx.shadowBlur = 40; fx.strokeStyle = '#58e2f7'; fx.lineWidth = 12; fx.beginPath(); fx.arc(0, 0, 390, 0, 7); fx.stroke(); fx.lineWidth = 3; fx.beginPath(); fx.arc(0, 0, 440, 0.4, 5.2); fx.stroke();
  fx.lineWidth = 9; fx.lineCap = 'round'; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; fx.strokeStyle = i % 3 ? '#58e2f7' : '#ffe39a'; fx.beginPath(); fx.moveTo(Math.sin(a) * 338, -Math.cos(a) * 338); fx.lineTo(Math.sin(a) * 364, -Math.cos(a) * 364); fx.stroke(); }
  const spin = label === 'DAY 1' ? (1 - ease(k * 1.5)) * -6 : Math.sin(k * 40) * 0.01 * (1 - k); fx.globalAlpha = 0.45; fx.strokeStyle = '#eafcff';
  for (const [a, l, w] of [[spin * Math.PI * 2, 300, 14], [spin * 0.52 + Math.PI * 4 / 3, 205, 20]]) { fx.lineWidth = w; fx.beginPath(); fx.moveTo(0, 0); fx.lineTo(Math.sin(a) * l, -Math.cos(a) * l); fx.stroke(); }
  fx.restore(); title(label, W / 2, H / 2 + 10, 230, '#ffd84a', { rot: -0.04, k: label === 'DAY 1' ? 1 : back(k * 3.2) });
}

// --- choices: both options on screen at once, then a 3-2-1 -------------------------
const choice = (id, end, sB, sPick, setA, runA, setB, runB, labA, labB) => add(T(id, end) + 2.8, [setA, setB], [runA, runB], { hud: false, choice: { id, sB, tPick: T(id, sPick), labA, labB } });
function choiceOverlay(c, t, start) {
  const s = local(c.id, t), openB = span(s, c.sB - 0.1, c.sB + 0.25), p = t - c.tPick, picking = p > 0 && p < 2.8;
  if (openB < 1) { fx.fillStyle = `rgba(4,8,24,${0.86 * (1 - openB)})`; fx.fillRect(W / 2, 0, W / 2, H); }
  const tone = [['#ff5a4a', '#8c1a2c'], ['#2f9ff0', '#12407c']];
  [[0, c.labA, start + 0.15], [1, c.labB, null]].forEach(([i, lab, t0]) => {
    const k = i ? back((s - c.sB) / 0.3) * (s > c.sB) : back((t - t0) / 0.3) * (t > t0), x = i * W / 2; if (k <= 0) return;
    fx.save(); fx.translate(x + W / 4, H - 92); fx.scale(k, k); const g = fx.createLinearGradient(0, -62, 0, 62); g.addColorStop(0, tone[i][0]); g.addColorStop(1, tone[i][1]);
    fx.beginPath(); fx.roundRect(-430, -62, 860, 124, 34); A.inked(fx, g, 9); fx.fillStyle = 'rgba(255,255,255,.16)'; fx.beginPath(); fx.roundRect(-416, -52, 832, 34, 17); fx.fill(); fx.restore();
    let size = 70; fx.font = comic(size); const wide = fx.measureText(lab).width; if (wide > 770) size *= 770 / wide; title(lab, x + W / 4, H - 86, size, '#ffffff', { rot: 0, k });
    const beat = picking ? 1 + 0.08 * Math.sin(p * Math.PI * 2 + (i ? Math.PI : 0)) : 1; title(i ? 'B' : 'A', x + (i ? W / 2 - 130 : 130), 140, 220, i ? '#7fd0ff' : '#ff9a8a', { rot: i ? 0.06 : -0.06, k: k * beat });
  });
  fx.fillStyle = A.INK; fx.fillRect(W / 2 - 12, 0, 24, H); fx.fillStyle = '#ffd84a'; fx.fillRect(W / 2 - 4, 0, 8, H);
  if (picking) { const n = 3 - Math.floor(p / 0.9333), u = (p % 0.9333) / 0.9333; fx.save(); fx.translate(W / 2, H * 0.46);
    A.oval(fx, 0, 0, 172, 172); A.inked(fx, '#0b1a34', 14); fx.beginPath(); fx.arc(0, 0, 148, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (1 - p / 2.8)); fx.lineWidth = 22; fx.strokeStyle = '#ffd84a'; fx.lineCap = 'round'; fx.stroke(); fx.restore();
    title(String(Math.max(1, n)), W / 2, H * 0.46 + 10, 230, '#ffffff', { rot: 0, k: lerp(1.35, 1, ease(u * 4)) }); }
}
const stamp = (t, at, text, good = true, y = 200) => { const e = t - at; if (e < 0 || e > 1.9) return; const k = (e < 0.16 ? lerp(2.2, 1, ease(e / 0.16)) : 1) * (1 - span(e, 1.65, 1.9)); title(text, W / 2, y, 200, good ? '#7df07a' : '#ff6a5a', { rot: -0.07, k }); };

// --- on-screen furniture ---------------------------------------------------------------
const HEALTH = [[0, 5], [13.5, 100], [T('s2', 2.2), 96], [T('s2', 30.2), 100], [T('s3', 0), 90], [T('s3', 38), 94], [T('s4', 0), 62], [T('s4', 34), 88], [T('s5', 0), 84], [T('s6', 0), 74], [T('s6', 5.0), 40], [T('s6', 36), 45], [T('s7', 0), 35], [T('s8', 0), 14], [T('s8', 5.7), 5], [T('s8', 26.6), 24]];
const DAYS = [[0, 41], [13.5, 1], [T('s3', 0), 4], [T('s4', 0), 9], [T('s5', 0), 15], [T('s6', 0), 23], [T('s7', 0), 34], [T('s8', 0), 41]];
const at = (list, t) => list.findLast((v) => t >= v[0]);
function panel(x, y, w, h) { fx.fillStyle = 'rgba(8,24,46,.92)'; fx.fillRect(x, y, w, h); fx.fillStyle = '#0f6e8e'; fx.fillRect(x, y + h - 6, w, 6); }
function hud(t) {
  const i = HEALTH.findLastIndex((v) => t >= v[0]), prev = i ? HEALTH[i - 1][1] : HEALTH[0][1], hp = lerp(i > 1 ? prev : HEALTH[i][1], HEALTH[i][1], span(t, HEALTH[i][0], HEALTH[i][0] + 0.7)), hit = HEALTH[i][1] < prev && t - HEALTH[i][0] < 0.6 && i > 1;
  const sx = hit ? Math.sin(t * 70) * 5 : 0;
  panel(56, 48, 232, 116); fx.textAlign = 'center'; fx.fillStyle = '#7fe0ec'; fx.font = font(26); fx.fillText('DAY', 172, 82); fx.fillStyle = '#ffd84a'; fx.font = font(56); fx.fillText(at(DAYS, t)[1], 172, 142);
  panel(W - 416 + sx, 48, 360, 116); fx.fillStyle = '#7fe0ec'; fx.font = font(26); fx.fillText('HEALTH', W - 236 + sx, 82);
  fx.fillStyle = '#122c48'; fx.fillRect(W - 388 + sx, 102, 304, 34); fx.fillStyle = hp < 20 ? (Math.sin(t * 7) > -0.2 ? '#ff4257' : '#8e2036') : hp < 50 ? '#ffae3a' : '#3fd98a'; fx.fillRect(W - 388 + sx, 102, 304 * hp / 100, 34);
}
function ring(r, x, y, dur = 0.75, col = ['120,235,255', '#8ff4ff', '#35d8ff'], flash = 0.5) {
  if (r < 0 || r >= dur) return; fx.fillStyle = `rgba(${col[0]},${flash * (1 - r / dur) ** 2})`; fx.fillRect(0, 0, W, H);
  for (const [d, w, a] of [[0, 14, 0.95], [0.05, 5, 0.6], [0.11, 3, 0.4]]) { const k = Math.max(0, r - d); fx.globalAlpha = a * (1 - r / dur); fx.lineWidth = w; fx.strokeStyle = col[1]; fx.shadowColor = col[2]; fx.shadowBlur = 30; fx.beginPath(); fx.arc(x, y, (k * 1575) / dur, 0, 7); fx.stroke(); }
  fx.globalAlpha = 1; fx.shadowBlur = 0;
}
const moving = (t) => t < STOP ? t : t < RESTART ? STOP : t < STOP2 ? STOP + t - RESTART : STOP + STOP2 - RESTART; // the world's own clock
const WARM = ['255,236,170', '#fff0b0', '#ffc94a'];
function overlay(t, shot) {
  if (shot.set) {
    const g = fx.createRadialGradient(W / 2, H * 0.48, H * 0.45, W / 2, H / 2, W * 0.62); g.addColorStop(0, 'rgba(3,8,26,0)'); g.addColorStop(1, `rgba(3,8,26,${shot.dark ?? 0.55})`); fx.fillStyle = g; fx.fillRect(0, 0, W, H);
    const still = moving(t); // dust hangs while time is stopped
    if (!shot.choice) for (let i = 0; i < 26; i++) {
      const h = (n) => { const v = Math.sin(i * 91.7 + n * 47.3) * 9973; return v - Math.floor(v); };
      fx.globalAlpha = 0.12 + h(3) * 0.4; fx.fillStyle = '#eaf6ff'; fx.beginPath(); fx.arc((h(1) * W + still * (6 + h(4) * 16)) % W, (h(2) * H + Math.sin(still * 0.6 + i) * 18) % H, 1.3 + h(5) * 2, 0, 7); fx.fill();
    }
    fx.globalAlpha = 1;
  }
  if (shot.choice) return choiceOverlay(shot.choice, t, shot.start);
  if (shot.over) shot.over(clamp((t - shot.start) / (shot.end - shot.start)), t);
  ring(t - STOP, W * 0.6, H * 0.6); ring(t - RESTART, W * 0.58, H * 0.8, 1.0, WARM, 0.95); ring(t - STOP2, W * 0.5, H * 0.3, 0.8, ['255,90,110', '#ff8a9a', '#ff2a4a'], 0.6);
  if (shot.hud !== false && t < T('s9', 16.4)) hud(t);
}

window.shots = shots; window.DURATION = DURATION;
window.renderAt = (t) => {
  let i = shots.findIndex((s) => t < s.end - 1e-4); if (i < 0) i = shots.length - 1;
  const shot = shots[i], k = clamp((t - shot.start) / (shot.end - shot.start)); fx.setTransform(1, 0, 0, 1, 0, 0); fx.clearRect(0, 0, W, H);
  const panes = Array.isArray(shot.set) ? shot.set.map((s, j) => [s, shot.run[j], j * W / 2, W / 2]) : shot.set ? [[shot.set, shot.run, 0, W]] : [];
  for (const [name, run, x, w] of panes) {
    Object.assign(view, { x, w, h: H }); renderer.setViewport(x, 0, w, H); renderer.setScissor(x, 0, w, H);
    const set = sets[name]; begin(set, i + '-' + x); run(k, t, shot.choice ? local(shot.choice.id, t) : undefined); renderer.render(set, camera);
  }
  renderer.domElement.style.visibility = panes.length ? 'visible' : 'hidden';
  if (!shot.set) shot.run?.(k, t); overlay(t, shot);
};
export { hd, REST, G, walk, idle, sitR, drink, S, card, choice, crowd, gary, bus, streetBase, girl, girlFrozen, GX, GZ, doc, docFrozen, DX, DZ, kitchen, cartonHung, mumFrozen, rugAndCrate, hungGlass, floorman, pipes, fridgeWorld, title, pop, stamp, add, backdrop, moving, comic, CX, CZ, CROWD };

async function init() {
  const f = new FontFace('Comic', 'url(node_modules/@fontsource/luckiest-guy/files/luckiest-guy-latin-400-normal.woff2)'); document.fonts.add(await f.load());
  await Promise.all([loadSet('home', 0x2a1c18), loadSet('street', 0xa9c6dc), loadSet('store', 0x081423), loadSet('shop', 0x3a4a50), loadSet('room', 0x2a1c18), loadSet('closet', 0x05070f)]);
  const b = new THREE.Group(); await loadSet('bus', 0, b); sets.street.add(b); sets.street.ground = (x, z) => (z < -6.45 ? 0.12 : x < -3.7 && x > -7.5 && z < -4.45 ? 0.18 : 0); sets.street.pre = () => { b.visible = false; };
  rug = mesh(sets.store, 2.3, 1.15, canvasTex(1400, 700, (g) => A.rugArt(g, 1400, 700)), 0.0205);
  bodyShadow = [-1, 0, 1].map((_, i) => { const m = floorBlob(sets.store, 1.6, 0.4); m.renderOrder = 4; m.position.x = -1.55 + i * 0.85; m.position.z = 0.98; m.position.y += i * 0.0003; return m; });
  sets.store.pre = () => { rug.visible = false; bodyShadow.forEach((m) => { m.visible = false; }); };
  await import('./story.js');
  if (Math.abs(last - DURATION) > 0.01) throw new Error(`shots end at ${last}, video at ${DURATION}`);
}
init().then(() => { window.ready = true; });
