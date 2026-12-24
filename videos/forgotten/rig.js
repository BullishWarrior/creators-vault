// The character rig: a 3D skeleton (x = sideways, y = down, z = the way they face) turned to any
// angle, then inked in 2D. Units match art.js: ~1400 tall, feet at (0,0).
import { INK, OUT, CREAM, TOPS as T0, FACES, hand, mouth, inked, grad, oval, poly, streak, tube, droplet } from '../frozen-time/art.js';
export { FACES };
const TAU = Math.PI * 2, S = Math.sin, C = Math.cos, PI = Math.PI;
const mix = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const TOPS = { ...T0,
  shop: { ...T0.green, apron: '#f3ead2', apronLine: '#a99a78' },
  post: { sleeve: ['#ff6a4a', '#cf3a26'], body: ['#f0553a', '#a32a1e'], pocket: '#a5301f', line: '#7a1f16', rim: '#f0a08c', streak: '#ffd0c0', stripe: '#ffd84a' },
  scrub: { sleeve: ['#4fd0c8', '#2a9c9c'], body: ['#46c6c0', '#1f7f88'], pocket: '#22858c', line: '#145a62', rim: '#a5e4e0', streak: '#d8fffb', stripe: '#35c0c8' },
  date: { sleeve: ['#ffb03a', '#e57f1e'], body: ['#ffa52e', '#c9561c'], pocket: '#c4581c', line: '#8f3a10', rim: '#ffd6a0', streak: '#fff0cc', stripe: '#ffd84a' },
  police: { sleeve: ['#34508a', '#1f3363'], body: ['#2d4780', '#14244a'], pocket: '#1b2c56', line: '#0d1a38', rim: '#8fa8d8', streak: '#b8ccf4', stripe: '#ffd23a' },
  crew: { sleeve: ['#f4f7fa', '#c3cedb'], body: ['#2c5596', '#152c5c'], pocket: '#1c3a70', line: '#0e1f44', rim: '#9fc0ee', streak: '#c4d8f6', stripe: '#ff5a4a' },
  pilot: { sleeve: ['#f8fafc', '#c6d0dc'], body: ['#f4f7fa', '#b4c0ce'], pocket: '#d5dde6', line: '#7d8b9c', rim: '#ffffff', streak: '#ffffff', stripe: '#ffd23a' },
  gown: { sleeve: ['#cfe6f2', '#9fc0d6'], body: ['#d6ebf5', '#8fb2cc'], pocket: '#a8c6da', line: '#6f93ad', rim: '#eaf6fb', streak: '#ffffff', stripe: '#19b8ee' },
};
const HAIR = { bob: ['#3f5f9a', '#1c2c58', '#8fb0e8'], pig: ['#e08a3a', '#9a4c1a', '#ffc98a'], black: ['#4a4358', '#241f33', '#8d84a8'], blonde: ['#f0cc6a', '#b98a34', '#fff0b8'], grey: ['#c9ced8', '#7f8798', '#ffffff'], bun: ['#9a5226', '#5f2c14', '#d58a4d'], curls: ['#7a3a2a', '#3c1712', '#c9785a'] };

// ---- motion ---------------------------------------------------------------------------------
/* One full cycle = two steps. `ph` runs 0-1 per cycle, so ph = metres / strideMetres keeps feet planted.
   Poses follow the classic breakdown: contact, down, passing, up (walk) and contact, down, push-off, flight (run). */
export const WALK = 0.98, RUN = 2.35; // metres per cycle at scale 1
export function gait(ph, o = {}) {
  const run = o.run || 0, k = o.k ?? 1, U = 1 / 0.0015, duty = mix(0.6, 0.34, run), stride = mix(WALK, RUN, run) * U * k, reach = stride * duty / 2, lift = mix(74, 300, run) * k;
  const feet = [0, 1].map((i) => {
    const u = (((ph + (i ? 0.5 : 0)) % 1) + 1) % 1;
    if (u < duty) { const s = u / duty; return { z: mix(reach, -reach, s), y: 0, pitch: s < 0.16 ? mix(run ? -0.12 : -0.34 * k, 0, s / 0.16) : s > 0.58 ? ease((s - 0.58) / 0.42) * mix(0.62, 0.95, run) * k : 0 }; }
    const s = (u - duty) / (1 - duty), e = ease(s);
    return { z: mix(-reach, reach * 1.04, mix(s, e, 0.75)), y: lift * S(PI * Math.pow(s, run ? 0.72 : 0.85)) * (1 - 0.15 * s), pitch: s < 0.35 ? mix(mix(0.62, 0.95, run) * k, mix(0.5, 1.35, run) * k, s / 0.35) : mix(mix(0.5, 1.35, run) * k, run ? -0.12 : -0.34 * k, ease((s - 0.35) / 0.65)) };
  });
  const peak = run ? 0.43 : 0.31, wave = C(TAU * 2 * (ph - peak)), sw = C(TAU * (ph - 0.03)), lag = C(TAU * (ph - 0.1));
  const amp = mix(0.52, 1.02, run) * k, el = (f) => mix(0.22 + 0.3 * Math.max(0, f), 1.55 + 0.25 * f, run);
  return { feet, hip: [0, mix(13, 74, run) * k - wave * mix(16, 50, run) * k], lean: mix(0.05, 0.3, run) * k, twist: mix(0.16, 0.42, run) * sw * k, hipTwist: -mix(0.1, 0.2, run) * sw * k, roll: S(TAU * ph) * mix(0.022, 0.03, run) * k,
    nod: C(TAU * 2 * (ph - peak - 0.09)) * mix(0.02, 0.05, run) - mix(0, 0.1, run), sq: S(TAU * 2 * (ph - peak + 0.12)) * mix(0.006, 0.03, run) * k, sway: C(TAU * 2 * (ph - 0.25)) * mix(0.18, 0.5, run) - run * 0.8,
    arms: [{ swing: -lag * amp + (run ? 0.12 : 0), elbow: el(-lag), out: mix(0.1, 0.16, run) }, { swing: lag * amp + (run ? 0.12 : 0), elbow: el(lag), out: mix(0.1, 0.16, run) }] };
}
/* Jump: crouch, launch, tuck, reach for the ground, squash, settle. k 0-1. `rise` is the height in art units. */
export function jump(k, rise = 620, run = 0) {
  const a = ease(k / 0.2), air = clamp((k - 0.24) / 0.5), up = 4 * air * (1 - air) * (k > 0.24 && k < 0.74 ? 1 : 0), land = k > 0.74 ? Math.exp(-(k - 0.74) * 16) : 0, crouch = k < 0.24 ? a * (1 - ease((k - 0.19) / 0.05)) : land, tuck = ease(air / 0.4) * (1 - ease((air - 0.6) / 0.4)) * (up > 0 ? 1 : 0);
  const v = up > 0 ? 1 - 2 * air : 0;
  return { up: up * rise, hip: [0, crouch * 210], sq: v * v * 0.09 * (up > 0 ? 1 : 0) - crouch * 0.12, lean: crouch * 0.42 + run * 0.12 + v * 0.1, nod: -crouch * 0.12 + v * 0.1, sway: -v * 1.6,
    feet: [{ z: mix(0, 150, tuck) + crouch * 10 + run * v * -160, y: tuck * 250, pitch: up > 0 ? v * 0.75 : 0 }, { z: mix(0, 40, tuck) - run * v * -130, y: tuck * 330, pitch: up > 0 ? v * 0.95 : 0 }],
    arms: [0, 1].map((i) => ({ swing: up > 0 ? mix(2.5, 0.9, air) : mix(0, -1.0, crouch * (k < 0.24 ? 1 : 0.3)), elbow: up > 0 ? 0.35 : 0.25, out: 0.18 + tuck * 0.35 })) };
}
export const sit = (o = {}) => ({ hip: [0, o.drop ?? 232], feet: [{ z: 250 + (o.spread || 0), y: 0, pitch: 0 }, { z: 232, y: 0, pitch: 0 }], ...o });
export const stand = (t, n = 0) => { const b = S(t * 2.2 + n); return { hip: [S(t * 0.7 + n) * 7, 3 + b * 4], sq: b * 0.006, tilt: S(t * 0.8 + n) * 0.022, sway: S(t * 1.6 + n) * 0.08, feet: [{ z: 0, x: -6 }, { z: 0, x: 6 }], arms: [{ swing: 0.03 + b * 0.02, elbow: 0.16, out: 0.16 }, { swing: 0.03 - b * 0.02, elbow: 0.16, out: 0.16 }] }; };

// ---- drawing --------------------------------------------------------------------------------
function ik3(a, c, l1, l2, pole) { // positions are [screenX, screenY, depth]
  const sub = (p, q) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]], len = (p) => Math.hypot(...p), dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
  let d = sub(c, a), D = len(d) || 1; const u = d.map((v) => v / D), r = Math.min(D, (l1 + l2) * 0.999), e = a.map((v, i) => v + u[i] * r);
  const h = (l1 * l1 - l2 * l2 + r * r) / (2 * r), o = Math.sqrt(Math.max(0, l1 * l1 - h * h)); let n = pole.map((v, i) => v - u[i] * dot(pole, u)); const N = len(n) || 1; n = n.map((v) => v / N);
  return [a, a.map((v, i) => v + u[i] * h + n[i] * o), e];
}
const off = (p, d) => { const n = (a, b) => { const x = b[0] - a[0], y = b[1] - a[1], l = Math.hypot(x, y) || 1; return [-y / l, x / l]; }, a = n(p[0], p[1]), c = n(p[1], p[2]), b = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2]; return [a, b, c].map((v, i) => [p[i][0] + v[0] * d, p[i][1] + v[1] * d]); };
const along = (p, q, k) => [mix(p[0], q[0], k), mix(p[1], q[1], k)];

function shoe(g, x, y, s, c, pitch, stripe) { // (x,y) = ankle; s,c = sin/cos of the turn
  const f = Math.abs(c), R = 74 * f + 146 * Math.max(0, s) + 58 * Math.max(0, -s), L = 74 * f + 58 * Math.max(0, s) + 146 * Math.max(0, -s), fr = c > 0 ? 1 : 0;
  g.save(); g.translate(x, y); g.rotate(pitch * s); g.translate(0, 78);
  g.beginPath(); g.moveTo(-54, -108); g.lineTo(54, -108); g.bezierCurveTo(60, -72, mix(74, R * 0.72, Math.max(0, s)), -70, R + 2, -34); g.quadraticCurveTo(R + 10, -3, R - 10, -2); g.lineTo(-L + 10, -2); g.quadraticCurveTo(-L - 10, -3, -L - 2, -34); g.bezierCurveTo(-mix(74, L * 0.72, Math.max(0, -s)), -70, -60, -72, -54, -108); g.closePath(); inked(g, '#16204a', 13);
  g.beginPath(); g.roundRect(-L + 4, -25, L + R - 8, 21, 9); g.fillStyle = '#f6f8fb'; g.fill();
  const m = s * 34; if (fr || Math.abs(s) > 0.4) streak(g, [[m - 30, -78], [m + 30, -74]], 9, stripe); if (Math.abs(s) > 0.5) streak(g, [[m * 1.9 - 20, -58], [m * 1.9 + 16, -50]], 7, stripe);
  g.restore();
}
// mouth driven by speech: open 0-1, wide 0-1 (oo ... ee), mood -1..1
function talkMouth(g, x, y, open, wide, mood, sx) {
  g.save(); g.translate(x, y); g.scale(sx, 1); const w = mix(24, 62, wide) * (1 + open * 0.08), h = 8 + open * mix(66, 54, wide), c = mood * 16;
  const lips = () => { g.beginPath(); g.moveTo(-w, -c * 0.6); g.bezierCurveTo(-w * 0.6, -h * 0.34 + c * 0.3, w * 0.6, -h * 0.34 + c * 0.3, w, -c * 0.6); g.bezierCurveTo(w * 0.94, h * 0.95 + c, -w * 0.94, h * 0.95 + c, -w, -c * 0.6); g.closePath(); }; lips();
  g.fillStyle = '#04060f'; g.fill(); g.save(); g.clip(); if (open > 0.22) { oval(g, 0, h * 0.86 + c, w * 0.66, h * 0.4); g.fillStyle = '#ef6b86'; g.fill(); } if (wide > 0.35) { g.fillStyle = CREAM; g.fillRect(-w, -h * 0.5, w * 2, h * 0.34 + 6); } g.restore();
  lips(); g.lineWidth = 9; g.lineJoin = 'round'; g.strokeStyle = CREAM; g.stroke(); g.restore();
}
const headYaw = (t) => { const a = Math.abs(t), s = Math.sign(t) || 1; return s * (a <= PI / 2 ? a * 0.62 : 0.31 * PI + ((a - PI / 2) / (PI / 2)) * 0.69 * PI); };

function head(g, p, top, a) { // a = how far the face is turned
  const f = typeof p.face === 'string' ? FACES[p.face] : p.face || FACES.calm, sa = S(a), ca = C(a), lx = p.look?.[0] || 0, ly = p.look?.[1] || 0, hc = HAIR[p.hair] || HAIR.bun, sway = p.sway || 0;
  const skin = () => { const r = g.createRadialGradient(-50, -90, 30, 0, 0, 250); r.addColorStop(0, '#20284a'); r.addColorStop(0.55, '#131a36'); r.addColorStop(1, '#080c1e'); return r; };
  const long = p.hair === 'bob' || p.hair === 'blonde';
  if (p.hood) { g.save(); g.translate(-sa * 44, 0); g.beginPath(); g.moveTo(-262, 150); g.bezierCurveTo(-310, -120, -190, -250, -sa * 60, -352); g.bezierCurveTo(190, -250, 310, -120, 262, 150); g.quadraticCurveTo(0, 330, -262, 150); g.closePath(); inked(g, grad(g, -340, 220, top.body)); streak(g, [[-222, -80], [-178, -180], [-90, -262]], 10, top.streak, 0.7); g.restore(); }
  else if (p.hair === 'pig') { for (const s of [-1, 1]) { const d = C(a) * s, x = d * 226 - sa * 40; if (Math.abs(ca) < 0.5 && -s * sa < 0) continue; g.save(); g.translate(x, -70); g.rotate((s * ca) * -0.35 - sway * 0.4); oval(g, d * 26, 66, 62, 118); inked(g, grad(g, -50, 180, hc)); oval(g, 0, -40, 34, 30); inked(g, '#ff6fa0', 11); g.restore(); } }
  else if (long) { g.save(); g.translate(-sa * 48, 0); g.beginPath(); g.moveTo(-250, 190); g.bezierCurveTo(-300, -60, -230, -292, 0, -290); g.bezierCurveTo(230, -292, 300, -60, 250 - Math.max(0, sa) * 70, 190); g.quadraticCurveTo(190 - sway * 50, 236, 150 - sway * 50, 190); g.lineTo(-150 - sway * 50, 190); g.quadraticCurveTo(-190 - sway * 50, 236, -250 + Math.max(0, -sa) * 70, 190); g.closePath(); inked(g, grad(g, -290, 200, hc)); streak(g, [[-250, 60], [-246, -60], [-206, -170]], 10, hc[2], 0.7); g.restore(); }
  else if (p.hair === 'bun') { const bx = -30 - sa * 150 - sway * 14; oval(g, bx, -290 + Math.abs(sa) * 26, 92, 84); inked(g, grad(g, -380, -220, hc)); streak(g, [[bx - 50, -308], [bx - 22, -338], [bx + 10, -344]], 9, hc[2]); }
  else if (p.hair === 'curls') for (let i = 0; i < 9; i++) { const q = PI * (0.98 + i * 0.13); oval(g, C(q) * 214 - sa * 40, S(q) * 218 - 6, 76, 72); inked(g, grad(g, -300, 0, hc)); }
  oval(g, 0, 0, 222, 232); inked(g, skin());
  g.save(); oval(g, 0, 0, 222, 232); g.clip();
  if (ca > -0.2) { g.globalAlpha = 0.5; g.fillStyle = '#6a7190'; poly(g, [[-140, -152], [-112, -166], [-62, -164], [-44, -150], [-74, -138], [-128, -138]]); g.fill(); g.globalAlpha = 1; }
  { const l = g.createRadialGradient(-70, -80, 120, 0, 0, 262); l.addColorStop(0, 'rgba(90,120,190,.20)'); l.addColorStop(0.5, 'rgba(40,60,120,.05)'); l.addColorStop(1, 'rgba(0,0,8,.5)'); g.fillStyle = l; g.fillRect(-240, -240, 480, 480); g.beginPath(); g.ellipse(0, 0, 212, 222, 0, -0.1, 1.25); g.lineWidth = 12; g.strokeStyle = 'rgba(96,130,200,.28)'; g.stroke(); }
  // features live on a sphere, so they wrap round the edge as the head turns
  const at = (az, x0) => ({ x: 218 * S(az + a), k: Math.max(0, C(az + a)) / C(az) });
  if (ca > -0.35) {
    const Y = ly * 30, feat = [];
    for (const s of [-1, 1]) {
      const e = at(s * 0.4 + lx * 0.1), k = e.k; if (k < 0.06) continue; const x = e.x, y = -14 + Y, rx = 63 * f.eye[0] * Math.min(1, 0.12 + k * 0.92), ry = 68 * f.eye[1] * (0.9 + 0.1 * Math.min(1, k));
      if (p.bags || (f.lid > 0.35 && !f.closed)) { g.beginPath(); g.ellipse(x, y + ry * 0.55, rx * 0.95, ry * 0.72, 0, 0.12, PI - 0.12); g.lineWidth = 15; g.lineCap = 'round'; g.strokeStyle = 'rgba(134,92,170,.55)'; g.stroke(); }
      if (f.shut || f.closed || p.blink > 0.6) { g.lineCap = g.lineJoin = 'round'; g.strokeStyle = CREAM; g.lineWidth = 12; const q = rx / 63; if (f.shut) poly(g, [[x + s * 42 * q, y - 34], [x - s * 40 * q, y], [x + s * 42 * q, y + 34]]); else { g.beginPath(); g.moveTo(x - 50 * q, y); g.quadraticCurveTo(x, y + (f.mouth === 'smile' || f.mouth === 'grin' ? -30 : 14), x + 50 * q, y); } g.stroke(); }
      else {
        const e2 = g.createRadialGradient(x - 8, y - 10, 10, x, y, ry); e2.addColorStop(0, '#fffdf2'); e2.addColorStop(0.8, '#f9f3dc'); e2.addColorStop(1, '#ddd3b6'); oval(g, x, y, rx, ry); g.fillStyle = e2; g.fill(); g.save(); g.clip();
        if (p.wipe) { g.lineWidth = 9; g.strokeStyle = '#2a9ae0'; g.beginPath(); for (let i = 0; i < 40; i++) { const r = i * 1.75 * (rx / 63), q = i * 0.42 + p.wipe * 14; g[i ? 'lineTo' : 'moveTo'](x + C(q) * r * (rx / ry), y + S(q) * r * 1.1); } g.stroke(); }
        else { const px = x + (lx * 24 + sa * 13) * (rx / 63) + (p.dart || 0) * 20, py = y + 4 + ly * 26; oval(g, px, py, 25 * f.pupil * Math.min(1, 0.3 + rx / 80), 37 * f.pupil); g.fillStyle = '#0b0e1c'; g.fill(); oval(g, px - 8 * f.pupil, py - 16 * f.pupil, 9 * f.pupil, 11 * f.pupil); g.fillStyle = '#fff'; g.fill(); }
        const lid = Math.max(f.lid, p.blink || 0); if (lid > 0) { g.fillStyle = '#1a2242'; g.fillRect(x - 90, y - ry - 6, 180, ry * 2 * lid + 6); g.fillStyle = INK; g.fillRect(x - 90, y - ry + ry * 2 * lid - 2, 180, 11); } g.restore();
      }
      const b = at(s * 0.44 + lx * 0.1), by = -112 + f.brow[0] + Y * 1.1 - (p.talk || 0) * 8, w = 50 * Math.min(1, b.k); feat.push(() => streak(g, [[b.x + s * w, by + f.brow[1] * 0.35], [b.x - s * w, by - f.brow[1] * 0.65]], 14, CREAM));
      if (p.specs) feat.push(() => { g.lineWidth = 13; g.strokeStyle = '#35c0c8'; g.beginPath(); g.roundRect(x - rx - 14, -88 + Y, rx * 2 + 28, 146, 48 * Math.min(1, rx / 60)); g.stroke(); });
      if (p.tears) feat.push(() => { for (let i = 0; i < 3; i++) { const u = (p.tears + i / 3) % 1; droplet(g, x + s * (28 + u * 30), 50 + u * 120, 15 + (i % 2) * 5); } });
    }
    feat.forEach((d) => d());
    const m = { x: 218 * S(a * 0.8 + lx * 0.12), k: Math.max(0, C(a * 0.8 + lx * 0.12)) }; if (m.k > 0.1 && !p.mask) { const my = 104 + Y; if (p.talk > 0.04) talkMouth(g, m.x * 0.98, my + 4, p.talk, p.wide ?? 0.6, { smile: 1, grin: 1, smirk: 0.6, frown: -0.8, wail: -1, small: -0.4 }[f.mouth] || 0, Math.min(1, m.k + 0.08)); else { g.save(); g.translate(m.x, my); g.scale(Math.min(1, m.k + 0.08), 1); mouth(g, f.mouth, 0, 0); g.restore(); } }
    if (p.tash && m.k > 0.1) { g.save(); g.translate(m.x, 74 + Y); g.scale(Math.min(1, m.k + 0.1), 1); g.beginPath(); g.moveTo(0, -12); g.bezierCurveTo(40, -40, 92, -22, 118, 22); g.bezierCurveTo(80, 14, 40, 34, 0, 12); g.bezierCurveTo(-40, 34, -80, 14, -118, 22); g.bezierCurveTo(-92, -22, -40, -40, 0, -12); g.closePath(); inked(g, p.tash === true ? '#dfe3ea' : p.tash, 8); g.restore(); }
    if (p.shades) { for (const s of [-1, 1]) { const e = at(s * 0.4); if (e.k > 0.06) { g.beginPath(); g.roundRect(e.x - 84 * Math.min(1, e.k + 0.1), -82 + Y, 168 * Math.min(1, e.k + 0.1), 128, 40); inked(g, grad(g, -80, 50, ['#39406a', '#0c1024']), 9); g.lineWidth = 7; g.strokeStyle = CREAM; g.stroke(); streak(g, [[e.x - 40, -50 + Y], [e.x - 10, -62 + Y]], 10, '#9fb2ea', 0.8); } } streak(g, [[218 * S(a) - 30, -44 + Y], [218 * S(a) + 30, -44 + Y]], 13, INK); }
    if (p.mask) { const mx = 218 * S(a); g.beginPath(); g.moveTo(-250, 20 + Y); g.quadraticCurveTo(mx * 0.6, 88 + Y, 250, 20 + Y); g.lineTo(230, 260); g.lineTo(-230, 260); g.closePath(); inked(g, grad(g, 40, 230, ['#8fe0dc', '#3f9fa8']), 9); for (const q of [120, 158]) streak(g, [[mx - 90, q + Y], [mx, q + 14 + Y], [mx + 90, q + Y]], 7, '#2b7f88', 0.8); }
  }
  // hair or hood wraps the back of the head as it turns away
  const back = p.hood ? top.body : p.hair ? hc : null;
  if (back) { const k = Math.max(0, Math.abs(sa) - 0.2) / 0.8, d = Math.sign(sa) || 1; if (ca < 0) { g.fillStyle = grad(g, -240, 240, back); g.fillRect(-240, -240, 480, p.hood || long ? 480 : 330); streak(g, [[-120, -170], [-60, -200], [10, -206]], 10, p.hood ? top.streak : hc[2], 0.7); } else if (k > 0) { g.beginPath(); g.moveTo(-d * 260, -260); g.lineTo(d * mix(-250, -30, k), -260); g.bezierCurveTo(d * mix(-250, -70, k), -120, d * mix(-250, -150, k), 0, d * mix(-250, -118, k), p.hood || long ? 260 : 130); g.lineTo(-d * 260, p.hood || long ? 260 : 170); g.closePath(); inked(g, grad(g, -240, 240, back), 8); } }
  if (p.hair && ca > 0) { const q = sa * 70; g.beginPath(); g.moveTo(-270, -60); g.quadraticCurveTo(-190 + q, -190, -20 + q, -168); g.quadraticCurveTo(150 + q, -160, 270, -60 + Math.max(0, sa) * 20); g.lineTo(270, -270); g.lineTo(-270, -270); g.closePath(); inked(g, grad(g, -240, -80, hc), 8); }
  g.restore();
  if (p.hair) { if (ca > 0) streak(g, [[-150, -160], [-90, -200], [-20, -212]], 9, hc[2]); oval(g, 0, 0, 222, 232); g.lineWidth = OUT; g.strokeStyle = INK; g.stroke(); }
  else if (!p.hood) { g.beginPath(); g.ellipse(0, 0, 204, 214, 0, PI * 0.86, PI * 1.66); g.lineWidth = 9; g.lineCap = 'round'; g.strokeStyle = top.rim; g.stroke(); }
  if (p.hat === 'party') { g.save(); g.translate(-sa * 30, -205); g.rotate(-0.12); poly(g, [[-92, 20], [0, -210], [92, 20]]); g.closePath(); inked(g, grad(g, -210, 20, p.hatCol || ['#ff8ac0', '#d83f86']), 11); streak(g, [[-54, -40], [30, -100]], 15, '#ffe45c'); streak(g, [[-76, 8], [58, -46]], 15, '#7df0ff'); oval(g, 0, -214, 32, 32); inked(g, '#ffe45c', 9); g.restore(); }
  else if (p.hat === 'crew') { g.save(); g.translate(-sa * 40, -196); g.rotate(-0.1); g.beginPath(); g.roundRect(-120, -92, 240, 104, 34); inked(g, grad(g, -90, 10, ['#3a68b4', '#1a3468']), 11); streak(g, [[-104, -16], [104, -16]], 14, '#ff5a4a'); g.restore(); }
  else if (p.hat) { const c = { post: ['#e8452e', '#9a2418'], scrub: ['#5fd6cf', '#2a8c94'], police: ['#34508a', '#14244a'], pilot: ['#ffffff', '#c6d0dc'], crew: ['#3a68b4', '#1a3468'], party: ['#ff6fa0', '#c93f7a'] }[p.hat], b = sa * 150; g.beginPath(); g.moveTo(-222, -92); g.bezierCurveTo(-236, -290, 236, -290, 222, -92); g.quadraticCurveTo(0, -150, -222, -92); g.closePath(); inked(g, grad(g, -280, -90, c)); streak(g, [[-160, -160], [-110, -210], [-40, -232]], 10, '#ffffff', 0.6); if (p.hat !== 'scrub' && ca > -0.2) { g.beginPath(); g.ellipse(b, -104, 150 * (0.5 + 0.5 * Math.abs(ca)) + Math.abs(sa) * 60, 34, 0, 0, TAU); inked(g, '#1a2348', 12); if (p.hat !== 'post') { oval(g, b * 1.1, -176, 30 * (0.3 + 0.7 * Math.abs(ca)), 34); inked(g, '#ffd23a', 9); } } }
  if (p.sweat) { const y = -40 + p.sweat * 90, d = sa > 0.2 ? -1 : 1; g.beginPath(); g.moveTo(-178 * d, y - 38); g.quadraticCurveTo(-146 * d, y + 8, -178 * d, y + 18); g.quadraticCurveTo(-210 * d, y + 8, -178 * d, y - 38); inked(g, '#7fdcff', 7); }
}
export function timer(g, x, y, s, k = 1, o = {}) { // the number over everybody's head
  const n = Math.max(0, Math.ceil(s - 1e-6)), low = s <= 10, hot = s <= 3.05, col = hot ? '#ff4a4a' : low ? '#ffc23a' : '#7df0ff', beat = hot ? 1 + 0.16 * Math.pow(1 - (s % 1 === 0 ? 0 : 1 - (s % 1)), 3) : 1;
  g.save(); g.translate(x, y); g.scale(k * beat, k * beat);
  g.shadowColor = col; g.shadowBlur = 40; g.beginPath(); g.roundRect(-150, -72, 300, 144, 72); g.fillStyle = 'rgba(8,14,34,.92)'; g.fill(); g.shadowBlur = 0; g.lineWidth = 15; g.strokeStyle = INK; g.stroke();
  // the rim drains as the minute runs out
  g.save(); g.beginPath(); g.roundRect(-150, -72, 300, 144, 72); g.lineWidth = 11; const per = 2 * (156 + Math.PI * 72); g.setLineDash([per * clamp(s / 60), per]); g.strokeStyle = col; g.lineCap = 'round'; g.stroke(); g.restore();
  g.font = '104px Comic'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(o.text || (n >= 60 ? '1:00' : `0:${String(n).padStart(2, '0')}`), 0, 8);
  if (o.tail === false) { g.restore(); return; }
  g.beginPath(); g.moveTo(-22, 84); g.lineTo(22, 84); g.lineTo(0, 112); g.closePath(); g.fillStyle = col; g.fill(); g.restore();
}
export function wipeFx(g, x, y, k) { // memory leaving: a flash, two rings, sparks and question marks
  if (k <= 0 || k >= 1) return; g.save(); g.translate(x, y); const e = 1 - Math.pow(1 - k, 3), al = 1 - ease((k - 0.45) / 0.55);
  g.globalAlpha = al; const r = g.createRadialGradient(0, 0, 20, 0, 0, 620); r.addColorStop(0, `rgba(230,250,255,${0.95 * (1 - ease(k / 0.35))})`); r.addColorStop(0.4, `rgba(125,240,255,${0.5 * al})`); r.addColorStop(1, 'rgba(125,240,255,0)'); g.fillStyle = r; g.fillRect(-640, -640, 1280, 1280);
  for (const q of [0, 0.14]) { const d = clamp(e - q); oval(g, 0, 0, 230 + d * 380, 230 + d * 380); g.lineWidth = 34 * (1 - d) + 2; g.strokeStyle = '#d8fbff'; g.stroke(); }
  for (let i = 0; i < 12; i++) { const a = i * TAU / 12 + 0.2, d = 250 + e * (200 + (i * 53) % 130); g.save(); g.translate(C(a) * d, S(a) * d - e * 40); if (i % 3) { oval(g, 0, 0, 13 * (1.2 - k), 13 * (1.2 - k)); g.fillStyle = i % 2 ? '#ffffff' : '#7df0ff'; g.fill(); } else { g.rotate(S(i) * 0.5); g.font = '120px Comic'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 22; g.lineJoin = 'round'; g.strokeStyle = INK; g.strokeText('?', 0, 0); g.fillStyle = '#ffe45c'; g.fillText('?', 0, 0); } g.restore(); }
  g.restore();
}
/* pose: { turn, hip:[x,down], up, lean, roll, twist, sq, tilt, nod, headTurn, sway, feet:[{x,z,y,pitch}], arms:[{swing,elbow,out}], hands:[{to:[x,y,z]|at:[x,y], shape, rot, front, held}],
   face, look, blink, talk, wide, timer, wipe, top, hair, hood, hat, mask, specs, note, tears, sweat } */
export function figure(g, p) {
  const t = p.turn || 0, s = S(t), c = C(t), top = TOPS[p.top || 'blue'], [hx, hd] = p.hip || [0, 0], sway = p.sway || 0;
  g.save(); if (p.up) g.translate(0, -p.up);
  if (p.sq) { const piv = p.up ? -700 : 0; g.translate(0, piv); g.scale(1 - p.sq * 0.6, 1 + p.sq); g.translate(0, -piv); }
  const pr = (x, y, z) => [x * c + z * s, y, z * c - x * s], hipY = -600 + hd, th = (p.lean || 0) * s + (p.roll || 0), hipS = [hx, hipY], tw = (x, z, a) => [x * C(a) - z * S(a), z * C(a) + x * S(a)];
  const rot = ([x, y, d], a = th) => { const X = x, Y = y + 600; return [hipS[0] + X * C(a) - Y * S(a), hipS[1] + X * S(a) + Y * C(a), d]; }; // torso space -> screen
  // legs
  const legs = [0, 1].map((i) => {
    const q = i ? 1 : -1, f = p.feet?.[i] || {}, pit = f.pitch || 0, [lx, lz] = tw(q * 66, 0, p.hipTwist || 0), h = pr(lx, 0, lz), fx = q * 66 + (f.x || 0);
    const piv = pit > 0 ? 92 : -48, ax = -piv, az = ax * C(pit) + 78 * S(pit) + piv, ay = ax * S(pit) - 78 * C(pit); const a = pr(fx, 0, (f.z || 0) + az);
    const hipP = [h[0] + hx, hipY + 14 + h[0] * 0, h[2]], ank = [a[0], ay - (f.y || 0), a[2]], D = Math.hypot(ank[0] - hipP[0], ank[1] - hipP[1], ank[2] - hipP[2]), L = Math.max(256, D / 1.99);
    return { i, pts: ik3(hipP, ank, L, L, [s * 1 + q * c * 0.32, -0.12, c]), pit, d: (h[2] + a[2]) / 2 + (f.front ? 500 : 0) };
  }).sort((a, b) => a.d - b.d);
  for (const l of legs) { const far = l === legs[0] && Math.abs(s) > 0.5, a = l.pts.map((v) => [v[0], v[1]]); tube(g, a, 104, grad(g, -600, 0, far ? ['#22304f', '#12284f'] : ['#2c3a5c', '#17305c'])); const e = off(a, 14 * (s < 0 ? -1 : 1)); streak(g, [along(e[0], e[1], 0.22), e[1], along(e[1], e[2], 0.75)], 6, '#7f9cc4', far ? 0.35 : 0.75); const k = l.pts[2]; shoe(g, k[0], k[1], s, c, l.pit, top.stripe); }
  // arms
  const arms = [0, 1].map((i) => {
    const q = i ? 1 : -1, h = p.hands?.[i], A = p.arms?.[i] || { swing: 0.03, elbow: 0.16, out: 0.16 }, [sx, sz] = tw(q * mix(160, 128, Math.abs(s)), 0, p.twist || 0), sh = rot([...pr(sx, -978, sz)].map((v, j) => (j === 2 ? pr(sx, 0, sz)[2] : v))); let P;
    if (h) { const tg = h.at ? [h.at[0], h.at[1], h.front === false ? -60 : 200] : pr(...h.to); const D = Math.hypot(tg[0] - sh[0], tg[1] - sh[1], h.at ? 0 : tg[2] - sh[2]); if (h.at) tg[2] = sh[2] + 60; const len = Math.max(192, Math.min(D / 1.985, 330)); const b = h.bend; P = ik3(sh, tg, len, len, b !== undefined ? [b * 1, 0.25, 0.3] : pr(q * 0.9, 0.55, -0.75)); if (h.at) { P = P.map((v) => [...v]); } }
    else { const d1 = [q * S(A.out), C(A.swing), S(A.swing)], a2 = A.swing + A.elbow, d2 = [q * S(A.out * 0.4), C(a2), S(a2)], f = (o, d, l) => { const v = pr(d[0], 0, d[2]), k = l / Math.hypot(...d), ct = C(th * 0.6), st = S(th * 0.6); return [o[0] + (v[0] * ct - d[1] * st) * k, o[1] + (v[0] * st + d[1] * ct) * k, o[2] + v[2] * k]; }; const e = f(sh, d1, 192); P = [sh, e, f(e, d2, 188)]; }
    return { i, h: h || {}, P, d: (P[1][2] + P[2][2]) / 2 };
  });
  const low = (a) => a.h.front && a.P[2][1] > -1000; // upper arm under the chin, hand and prop over it
  const drawArm = (a, part = 3) => {
    const q = a.i ? 1 : -1, pts = a.P.map((v) => [v[0], v[1]]), far = a.d < -60 && Math.abs(s) > 0.5, h = a.h; if (part & 1) { tube(g, pts, 78, grad(g, -980, -600, far ? [top.sleeve[1], top.body[1]] : top.sleeve)); const l = off(pts, -q * 12); if (!far) streak(g, [along(l[0], l[1], 0.35), l[1], along(l[1], l[2], 0.62)], 8, top.streak, 0.9); } if (!(part & 2)) return;
    const e = pts[2], d = Math.atan2(e[1] - pts[1][1], e[0] - pts[1][0]); if (h.held && !h.heldFront) { g.save(); g.translate(e[0], e[1]); h.held(g); g.restore(); }
    hand(g, e[0] + C(d) * 34, e[1] + S(d) * 34, h.rot ?? (h.shape && h.shape !== 'fist' ? d + PI / 2 : d - PI / 2), h.shape || 'fist', h.flip || q, h.spread); if (h.held && h.heldFront) { g.save(); g.translate(e[0], e[1]); h.held(g); g.restore(); }
  };
  const layer = (a) => (a.h.front ? 2 : a.h.front === false ? 0 : a.d > 40 ? (a.P[2][1] < -960 ? 2 : 1) : 0);
  arms.filter((a) => layer(a) === 0).sort((a, b) => a.d - b.d).forEach((a) => drawArm(a));
  // torso
  const w = Math.hypot(184 * c, 134 * s) / 184; g.save(); g.translate(...hipS); g.rotate(th); g.translate(0, 600);
  if (!p.hood && top !== TOPS.doc && top !== TOPS.mum && top !== TOPS.gown && c < 0.75) { const bx = -s * 128 * (c < 0 ? Math.abs(s) : 1); g.beginPath(); g.ellipse(bx - sway * 16, -986 + sway * 8, mix(150, 82, Math.abs(s)), 62, -s * 0.5, 0, TAU); if (c >= -0.3) inked(g, grad(g, -1040, -930, top.body)); }
  g.save(); g.scale(w, 1);
  const skirt = p.top === 'mum' ? 26 : p.top === 'doc' || p.top === 'gown' ? 14 : 0;
  g.beginPath(); g.moveTo(-150, -1040); g.lineTo(150, -1040); g.quadraticCurveTo(192, -1016, 184, -930); g.quadraticCurveTo(172, -780, 172 + skirt, -632 + skirt * 2); g.quadraticCurveTo(170 + skirt, -584 + skirt * 2, 128, -582 + skirt * 2); g.lineTo(-128, -582 + skirt * 2); g.quadraticCurveTo(-170 - skirt, -584 + skirt * 2, -172 - skirt, -632 + skirt * 2); g.quadraticCurveTo(-172, -780, -184, -930); g.quadraticCurveTo(-192, -1016, -150, -1040); g.closePath(); inked(g, grad(g, -980, -600, top.body)); g.save(); g.clip();
  { const l = g.createLinearGradient(-180, 0, 180, 0), r = s < -0.2; l.addColorStop(r ? 1 : 0, 'rgba(255,255,255,.12)'); l.addColorStop(r ? 0.65 : 0.35, 'rgba(255,255,255,0)'); l.addColorStop(r ? 0.3 : 0.7, 'rgba(4,10,44,0)'); l.addColorStop(r ? 0 : 1, 'rgba(4,10,44,.34)'); g.fillStyle = l; g.fillRect(-220, -1050, 440, 560); const n = g.createRadialGradient(0, -1040, 60, 0, -1010, 230); n.addColorStop(0, 'rgba(3,8,34,.55)'); n.addColorStop(1, 'rgba(3,8,34,0)'); g.fillStyle = n; g.fillRect(-200, -1050, 400, 330); }
  if (c > 0.08) { // the front of the body slides round as it turns
    g.save(); g.translate(s * 150, 0); g.scale(Math.min(1, 0.25 + c * 0.8), 1);
    if (p.top === 'doc') { poly(g, [[-52, -1050], [52, -1050], [34, -540], [-34, -540]]); g.closePath(); g.fillStyle = '#35a8b0'; g.fill(); g.lineWidth = 9; g.strokeStyle = top.line; g.stroke(); for (const q of [-1, 1]) { poly(g, [[q * 34, -1010], [q * 96, -950], [q * 40, -870]]); g.closePath(); g.fillStyle = '#e4ecf4'; g.fill(); g.lineWidth = 7; g.stroke(); } g.beginPath(); g.moveTo(-66, -1000); g.quadraticCurveTo(-74, -860, 0, -838); g.quadraticCurveTo(74, -860, 66, -1000); g.lineWidth = 13; g.strokeStyle = '#1d2c44'; g.stroke(); oval(g, 0, -816, 25, 25); inked(g, '#c8d3de', 8); g.fillStyle = '#e63a4a'; g.fillRect(88, -866, 42, 14); g.fillRect(102, -880, 14, 42); }
    else if (p.top === 'mum' || p.top === 'gown') { g.fillStyle = p.top === 'mum' ? '#f6ead0' : '#5f9ec4'; for (const [x, y] of [[-90, -860], [0, -820], [96, -870], [-50, -730], [60, -720], [-118, -690], [120, -760], [-10, -640], [100, -630], [-100, -600]]) { oval(g, x, y, p.top === 'mum' ? 13 : 8, p.top === 'mum' ? 13 : 8); g.fill(); } if (p.top === 'mum') { g.beginPath(); g.moveTo(-70, -1040); g.lineTo(0, -950); g.lineTo(70, -1040); g.lineWidth = 16; g.lineJoin = 'round'; g.strokeStyle = '#ffd6e6'; g.stroke(); } }
    else if (top.apron) { g.beginPath(); g.moveTo(-84, -980); g.lineTo(84, -980); g.quadraticCurveTo(92, -860, 150, -820); g.lineTo(150, -560); g.lineTo(-150, -560); g.lineTo(-150, -820); g.quadraticCurveTo(-92, -860, -84, -980); g.closePath(); g.lineWidth = 14; g.strokeStyle = INK; g.stroke(); g.fillStyle = grad(g, -980, -580, [top.apron, '#d4c6a2']); g.fill(); g.beginPath(); g.roundRect(-76, -780, 152, 104, 14); g.lineWidth = 8; g.strokeStyle = top.apronLine; g.stroke(); g.beginPath(); g.moveTo(-30, -890); g.lineTo(40, -890); g.lineTo(40, -850); g.closePath(); inked(g, '#ffc93c', 8); }
    else if (p.top === 'scrub') { g.beginPath(); g.moveTo(-60, -1044); g.lineTo(0, -940); g.lineTo(60, -1044); g.lineWidth = 12; g.strokeStyle = top.line; g.stroke(); g.fillStyle = '#131a36'; g.fill(); }
    else if (p.top === 'crew') { g.beginPath(); g.moveTo(-70, -1050); g.lineTo(0, -900); g.lineTo(70, -1050); g.closePath(); g.fillStyle = '#f4f7fa'; g.fill(); g.lineWidth = 9; g.strokeStyle = top.line; g.stroke(); poly(g, [[-64, -1022], [64, -1022], [30, -968], [52, -880], [0, -912], [-52, -880], [-30, -968]]); g.closePath(); inked(g, '#ff5a4a', 9); streak(g, [[0, -880], [0, -600]], 8, top.line); for (const y of [-820, -740, -660]) { oval(g, 24, y, 11, 11); g.fillStyle = '#ffd23a'; g.fill(); } g.beginPath(); g.moveTo(66, -900); g.quadraticCurveTo(100, -930, 142, -906); g.quadraticCurveTo(104, -892, 66, -900); inked(g, '#ffd23a', 6); }
    else if (p.top === 'police') { for (const q of [-1, 1]) { poly(g, [[0, -1000], [q * 76, -1050], [q * 88, -980], [q * 34, -930]]); g.closePath(); inked(g, '#dfe9f6', 8); g.save(); g.translate(q * 134, -1016); g.rotate(q * 0.3); g.fillStyle = '#0d1a38'; g.fillRect(-44, -20, 88, 44); g.fillStyle = '#dfe9f6'; g.fillRect(-26, -10, 14, 22); g.fillRect(8, -10, 14, 22); g.restore(); } poly(g, [[-24, -990], [24, -990], [15, -940], [34, -740], [0, -700], [-34, -740], [-15, -940]]); g.closePath(); inked(g, '#0d1a38', 9); poly(g, [[70, -900], [104, -912], [138, -900], [132, -852], [104, -828], [76, -852]]); g.closePath(); inked(g, '#ffd23a', 8); g.beginPath(); g.roundRect(-140, -910, 52, 84, 10); inked(g, '#20262e', 8); streak(g, [[-128, -910], [-128, -958]], 9, '#20262e'); g.fillStyle = '#5cf08a'; g.fillRect(-126, -892, 22, 12); g.fillStyle = '#0d1a38'; g.fillRect(-150, -664, 300, 40); g.fillStyle = '#ffd23a'; g.fillRect(-26, -668, 52, 48); }
    else if (p.top === 'pilot') { for (const q of [-1, 1]) { poly(g, [[0, -1000], [q * 76, -1050], [q * 88, -980], [q * 34, -930]]); g.closePath(); inked(g, '#ffffff', 8); g.save(); g.translate(q * 134, -1016); g.rotate(q * 0.3); g.fillStyle = '#16204a'; g.fillRect(-44, -20, 88, 44); g.fillStyle = '#ffd23a'; g.fillRect(-32, -20, 10, 44); g.fillRect(-12, -20, 10, 44); g.fillRect(8, -20, 10, 44); g.fillRect(28, -20, 10, 44); g.restore(); } poly(g, [[-26, -990], [26, -990], [16, -940], [40, -680], [0, -636], [-40, -680], [-16, -940]]); g.closePath(); inked(g, '#16204a', 9); }
    else { poly(g, [[-104, -776], [104, -776], [126, -632], [-126, -632]]); g.closePath(); g.lineJoin = 'round'; g.lineWidth = 9; g.strokeStyle = top.line; g.stroke(); g.fillStyle = top.pocket; g.fill(); for (const q of [-1, 1]) streak(g, [[q * 52, -930], [q * 60 - sway * 26, -894], [q * 60 - sway * 60, -858 - Math.abs(sway) * 14]], 9, '#eefaff'); if (!p.top || p.top === 'blue') { g.lineWidth = 15; g.strokeStyle = CREAM; for (const q of [-1, 1]) { oval(g, q * 21, -826, 21, 25); g.stroke(); } } if (p.top === 'post') { g.save(); g.rotate(0); poly(g, [[-150, -1030], [-110, -1040], [150, -640], [120, -610]]); g.closePath(); g.fillStyle = '#7a4a26'; g.fill(); g.restore(); } }
    if (p.note) { g.save(); g.translate(0, -800); g.rotate(-0.05); const L = p.note.split('\n'), H = 40 + L.length * 62; g.fillStyle = '#ffe45c'; g.strokeStyle = INK; g.lineWidth = 11; g.beginPath(); g.rect(-158, -H / 2, 316, H); g.fill(); g.stroke(); g.fillStyle = INK; g.font = '56px Comic'; g.textAlign = 'center'; g.textBaseline = 'middle'; L.forEach((x, i) => g.fillText(x, 0, (i - (L.length - 1) / 2) * 62 + 4, 290)); g.restore(); }
    g.restore();
  } else if (c < -0.2 && top.apron) { streak(g, [[-160, -800], [160, -800]], 24, top.apron); streak(g, [[0, -800], [-40, -700]], 18, top.apron); streak(g, [[0, -800], [50, -710]], 18, top.apron); }
  streak(g, [[-200, -612 + skirt * 2], [200, -612 + skirt * 2]], 7, top.line, 0.8); streak(g, [[s < -0.2 ? 138 : -138, -930], [s < -0.2 ? 140 : -140, -860], [s < -0.2 ? 134 : -134, -760]], 7, top.streak, 0.65); g.restore(); g.restore();
  if (c < -0.3 && !p.hood && !['doc', 'mum', 'gown', 'scrub'].includes(p.top)) { g.beginPath(); g.moveTo(-140, -1030); g.quadraticCurveTo(-150, -880, 0, -850 + sway * 14); g.quadraticCurveTo(150, -880, 140, -1030); g.closePath(); inked(g, grad(g, -1040, -850, top.body), 12); streak(g, [[-96, -960], [0, -900], [96, -960]], 9, top.line); }
  g.restore();
  // neck and head
  const nk = rot([s * 12, -950, 0]), hs = rot([(p.lean || 0) * s * 30 + s * 16 + (p.headOff?.[0] || 0), -1160 + (p.headOff?.[1] || 0), 0]); streak(g, [nk, along(nk, hs, 0.5)], 104, INK);
  arms.filter((a) => layer(a) === 1 || low(a)).sort((a, b) => a.d - b.d).forEach((a) => drawArm(a, low(a) ? 1 : 3));
  const a = clamp(headYaw(t) + (p.headTurn || 0), -PI, PI); g.save(); g.translate(hs[0], hs[1]); g.rotate((p.tilt || 0) + th * 0.35 + (p.nod || 0) * (s || 0.3)); head(g, { ...p, sway }, top, a); if (p.wipe) wipeFx(g, 0, 0, p.wipe); g.restore();
  arms.filter((q) => layer(q) === 2 || low(q)).forEach((q) => drawArm(q, low(q) ? 2 : 3));
  g.restore();
  if (p.timer !== undefined && p.timer !== null) { // if the frame cuts it off, it slides down beside the head
    const tk = p.timerK ?? 1, ty = hs[1] - (p.up || 0) - (p.hair === 'bun' ? 480 : p.hood ? 470 : 380) + (p.sq || 0) * -300, F = p.frame, y = F ? Math.max(ty, F[1] + 96 * tk) : ty, k = ease((y - ty - 40) / 150), side = s > 0 ? -1 : 1; let x = hs[0] + side * k * 400;
    if (F) x = clamp(x, F[0] + 175 * tk, F[2] - 175 * tk); timer(g, x, y, p.timer, tk, { tail: k < 0.3 }); }
}
