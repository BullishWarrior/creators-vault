// Stage: puts the new rig into the Blender sets, with soft backgrounds, night light, split screens and screen effects.
import * as E from '../frozen-time/engine.js';
import { figure, timer, gait, WALK, RUN } from './rig.js';
export * from '../frozen-time/engine.js';
const { THREE, A, W, H, U, V, renderer, camera, fx, clamp, ease, span, back, lerp, sets, prop, artAt, angleTo, view } = E;
const PI = Math.PI, S = Math.sin, C = Math.cos;
export const wrap = (a) => ((a + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI;

// a character standing at x,z facing `dir` (0 = toward +z, + = toward +x)
export function char(key, x, z, p, o = {}) {
  const scale = o.scale || 1, y = o.y ?? 0, turn = o.turn ?? wrap((o.dir ?? 0) - angleTo(x, z)), pose = { ...p, turn };
  if (p.reach) { pose.hands = [...(p.hands || [])]; for (const [i, pt, ex] of p.reach) { const a = artAt(pt, x, y, z, scale); pose.hands[i] = { shape: 'fist', ...ex, at: a }; } }
  const fa = artAt(V(-1, 1, 0.5).unproject(camera), x, y, z, scale), fb = artAt(V(1, 1, 0.5).unproject(camera), x, y, z, scale); pose.frame = [Math.min(fa[0], fb[0]), Math.max(fa[1], fb[1]), Math.max(fa[0], fb[0])];
  const up = (p.up || 0), sh = 1 - clamp(up / 1600) * 0.5;
  prop(key, x, y, z, (g) => figure(g, pose), { box: o.box || [-1150, -2050 - up, 1150, 90], scale, shadow: o.shadow === null ? undefined : o.shadow ?? [0.98 * scale * sh, 0.44 * scale * sh], floor: (o.floor ?? y) + 0.024, order: o.order, still: o.still });
}
// distance-driven walking or running, so the feet do not slide: `m` metres travelled
export const stride = (m, run = 0, k = 1) => gait(m / (run ? RUN : WALK), { run, k });
// puffs of dust where the feet landed; m = metres so far, v = speed
export function dust(key, x0, dx, z, m, v, col = '#e9e2d2') {
  const step = RUN / 2; for (let j = 0; j < 4; j++) { const n = Math.floor(m / step) - j; if (n < 0) continue; const age = (m - n * step) / v; if (age > 0.6) continue;
    puff(key + j, x0 + dx * n * step, 0.02, z, age / 0.6, col, 1 + 0.25 * S(n * 7)); }
}
export function puff(key, x, y, z, k, col = '#e9e2d2', size = 1) {
  if (k <= 0 || k >= 1) return; prop(key, x, y, z, (g) => { g.globalAlpha = 1 - ease(k); for (let i = 0; i < 5; i++) { const a = -0.3 - i * 0.62, d = (60 + 210 * (1 - (1 - k) ** 2)) * size; A.oval(g, C(a) * d * (i % 2 ? 1 : 0.8), -46 + S(a) * d * 0.55 - k * 60, (62 - i * 5) * (0.5 + k * 0.7) * size, (56 - i * 5) * (0.5 + k * 0.7) * size); A.inked(g, col, 9); } }, { box: [-500, -420, 500, 120], order: 9 });
}

// ---- rendering a pane: optional background blur -------------------------------------------------
const rt = [0, 1, 2].map(() => new THREE.WebGLRenderTarget(960, 540, { type: THREE.HalfFloatType }));
const vs = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy*2.,0.,1.);}';
const blurM = new THREE.ShaderMaterial({ uniforms: { t: { value: null }, d: { value: new THREE.Vector2() } }, vertexShader: vs, depthTest: false, depthWrite: false,
  fragmentShader: 'uniform sampler2D t;uniform vec2 d;varying vec2 u;void main(){vec4 s=vec4(0.);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);vec4 c=texture2D(t,u+d*float(i));float b=k*(1.+2.*max(0.,max(c.r,c.g)-.8));s+=c*b;w+=b;}gl_FragColor=s/w;}' });
const copyM = new THREE.ShaderMaterial({ uniforms: { t: { value: null } }, vertexShader: vs, depthTest: false, depthWrite: false, fragmentShader: 'uniform sampler2D t;varying vec2 u;void main(){gl_FragColor=texture2D(t,u);\n#include <colorspace_fragment>\n}' });
const fsq = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), blurM), fss = new THREE.Scene(), fsc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); fsq.frustumCulled = false; fss.add(fsq);
const NIGHT = new THREE.Color(0.3, 0.42, 0.8), DAY = new THREE.Color(1, 1, 1);
export function pane(r, set, id, run, o = {}) {
  Object.assign(view, r); const scr = [r.x, H - r.y - r.h, r.w, r.h]; renderer.setViewport(...scr); renderer.setScissor(...scr); E.begin(set, id);
  const st = set.children.filter((c) => c.isMesh && c.renderOrder !== 5), lit = st[0].material, glow = st[1].material; let dof = o.dof || 0;
  lit.color.copy(o.light ? new THREE.Color(...o.light) : o.night ? NIGHT : DAY); glow.color.setScalar(o.glow ?? 1); if (!set.day) set.day = set.background; set.background = o.night ? new THREE.Color('#0b1636') : set.day; E.setTint(o.tint || (o.night ? '#a9b8ee' : 0xffffff));
  const r2 = run(); if (r2?.dof !== undefined) dof = r2.dof; renderer.autoClear = true;
  if (dof > 0.05) {
    const vis = set.children.filter((c) => !st.includes(c) && c.visible); vis.forEach((c) => (c.visible = false)); renderer.setRenderTarget(rt[0]); renderer.setScissorTest(false); renderer.render(set, camera); renderer.setScissorTest(true); vis.forEach((c) => (c.visible = true));
    fsq.material = blurM; for (const [a, b, x, y] of [[0, 1, 0.45, 0], [1, 2, 0, 0.45], [2, 1, 1, 0], [1, 2, 0, 1]]) { blurM.uniforms.t.value = rt[a].texture; blurM.uniforms.d.value.set((x * dof) / 960, (y * dof) / 540); renderer.setRenderTarget(rt[b]); renderer.render(fss, fsc); }
    renderer.setRenderTarget(null); renderer.setViewport(...scr); renderer.setScissor(...scr); fsq.material = copyM; copyM.uniforms.t.value = rt[2].texture; renderer.render(fss, fsc);
    renderer.autoClear = false; renderer.clearDepth(); const bg = set.background; set.background = null; st.forEach((m) => (m.material.colorWrite = false)); renderer.render(set, camera); st.forEach((m) => (m.material.colorWrite = true)); set.background = bg; renderer.autoClear = true;
  } else renderer.render(set, camera);
}
export function shake(t, at, amp = 0.06, len = 0.45) { const e = t - at; if (e < 0 || e > len) return; const k = amp * (1 - e / len) ** 2; camera.position.x += S(e * 71) * k; camera.position.y += S(e * 93 + 1) * k; camera.rotation.z += S(e * 57) * k * 0.25; camera.updateMatrixWorld(); }

// ---- things drawn on the glass --------------------------------------------------------------------
const INK = A.INK, comic = (s) => `${s}px Comic`;
export function title(text, x, y, size, color = '#fff', { rot = -0.03, k = 1, align = 'center', g = fx, out = 0.2 } = {}) {
  if (k <= 0) return; g.save(); g.translate(x, y); g.rotate(rot); g.scale(k, k); g.font = comic(size); g.textAlign = align; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = size * out; g.strokeStyle = INK; g.strokeText(text, 0, size * 0.07); g.strokeText(text, 0, 0); g.fillStyle = color; g.fillText(text, 0, 0); g.restore();
}
export const pop = (t, at, out = 1e9) => (t < at ? 0 : back((t - at) / 0.26) * (1 - span(t, out, out + 0.16)));
export function stamp(t, at, len, text, x, y, size, color, o = {}) { const e = t - at; if (e < 0 || e > len) return; title(text, x, y, size, color, { rot: -0.06, ...o, k: (e < 0.13 ? lerp(2.3, 1, ease(e / 0.13)) : 1 + e * 0.02) * (1 - span(e, len - 0.12, len)) }); }
export function lines(t, k = 1, dir = -1, col = '255,255,255') { // speed lines
  fx.save(); fx.lineCap = 'round'; for (let i = 0; i < 26; i++) { const h = (n) => { const v = S(i * 91.7 + n * 47.3) * 9871.3; return v - Math.floor(v); }, y = h(1) * H, L = 220 + h(2) * 520, x = (((h(3) * 3000 + dir * t * (3200 + h(4) * 2600)) % 3000) + 3000) % 3000 - 600; if (y > 250 && y < 860 && i % 3) continue; fx.globalAlpha = k * (0.25 + 0.4 * h(5)); fx.strokeStyle = `rgb(${col})`; fx.lineWidth = 3 + h(6) * 7; fx.beginPath(); fx.moveTo(x, y); fx.lineTo(x + L, y); fx.stroke(); } fx.restore();
}
export function burstLines(t, k = 1, x = W / 2, y = H / 2, col = '#ffffff', r0 = 520) { // comic focus lines
  if (k <= 0) return; fx.save(); fx.translate(x, y); fx.fillStyle = col; fx.globalAlpha = k; const q = Math.floor(t * 15); for (let i = 0; i < 54; i++) { const h = S(i * 12.9 + q * 3.1) * 0.5 + 0.5, a = (i / 54) * 2 * PI + h * 0.05, r = r0 + h * 240, w = 0.008 + 0.012 * h; fx.beginPath(); fx.moveTo(C(a) * r, S(a) * r); fx.lineTo(C(a - w) * 1500, S(a - w) * 1500); fx.lineTo(C(a + w) * 1500, S(a + w) * 1500); fx.fill(); } fx.restore();
}
export const flash = (k, col = '255,255,255') => { if (k > 0) { fx.fillStyle = `rgba(${col},${k})`; fx.fillRect(0, 0, W, H); } };
export function vignette(k = 0.5, col = '4,8,26') { const r = fx.createRadialGradient(W / 2, H / 2, 480, W / 2, H / 2, 1180); r.addColorStop(0, `rgba(${col},0)`); r.addColorStop(1, `rgba(${col},${k})`); fx.fillStyle = r; fx.fillRect(0, 0, W, H); }
export function bubble(x, y, w, h, text, size, k = 1, tail = 0, fill = '#ffffff', col = INK) { if (k <= 0) return; fx.save(); fx.translate(x, y); fx.scale(k, k); fx.beginPath(); fx.roundRect(-w / 2, -h / 2, w, h, 44); if (tail) { fx.moveTo(tail * 40 - 34, h / 2 - 4); fx.lineTo(tail * 110, h / 2 + 62); fx.lineTo(tail * 40 + 34, h / 2 - 4); } fx.lineWidth = 22; fx.lineJoin = 'round'; fx.strokeStyle = INK; fx.stroke(); fx.fillStyle = fill; fx.fill(); fx.font = comic(size); fx.textAlign = 'center'; fx.textBaseline = 'middle'; fx.fillStyle = col; text.split('\n').forEach((l, i, a) => fx.fillText(l, 0, (i - (a.length - 1) / 2) * size * 1.12 + 5)); fx.restore(); }
export function confetti(t, at, n = 120, y0 = -40) { const e = t - at; if (e < 0 || e > 3.6) return; const c = ['#ff5a4a', '#ffd23a', '#35d8ff', '#7df07a', '#c08aff', '#ff8ac0']; for (let i = 0; i < n; i++) { const h = (q) => { const v = S(i * 77.7 + q * 31.1) * 5371.7; return v - Math.floor(v); }, x = h(1) * W + S(e * 3 + i) * 40, y = y0 - h(2) * 500 + e * (360 + h(3) * 340); if (y > H + 30) continue; fx.save(); fx.translate(x, y); fx.rotate(e * (4 + h(4) * 8) + i); fx.scale(1, S(e * 9 + i)); fx.fillStyle = c[i % 6]; fx.fillRect(-13, -8, 26, 16); fx.restore(); } }
export function cctv(t, label, r = { x: 0, y: 0, w: W, h: H }) { fx.save(); fx.beginPath(); fx.rect(r.x, r.y, r.w, r.h); fx.clip(); fx.fillStyle = 'rgba(30,255,170,.10)'; fx.fillRect(r.x, r.y, r.w, r.h); fx.fillStyle = 'rgba(0,14,12,.24)'; for (let y = r.y; y < r.y + r.h; y += 6) fx.fillRect(r.x, y, r.w, 2.5); fx.fillStyle = 'rgba(200,255,230,.10)'; fx.fillRect(r.x, r.y + ((t * 210) % r.h), r.w, 46); for (let i = 0; i < 60; i++) { const v = S(i * 13.7 + Math.floor(t * 24) * 7.7) * 4711, w = S(i * 3.7 + Math.floor(t * 24) * 5.1) * 9311; fx.fillStyle = 'rgba(255,255,255,.18)'; fx.fillRect(r.x + (v - Math.floor(v)) * r.w, r.y + (w - Math.floor(w)) * r.h, 5, 3); }
  fx.font = 'bold 34px "DejaVu Sans Mono"'; fx.textBaseline = 'middle'; fx.textAlign = 'left'; fx.fillStyle = '#eafff6'; fx.fillText(label, r.x + 90, r.y + 54); if (t % 1 < 0.6) { fx.fillStyle = '#ff3a3a'; fx.beginPath(); fx.arc(r.x + 58, r.y + 52, 15, 0, 7); fx.fill(); } fx.strokeStyle = 'rgba(234,255,246,.8)'; fx.lineWidth = 5; for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { const x = r.x + 26 + a * (r.w - 52), y = r.y + 26 + b * (r.h - 52); fx.beginPath(); fx.moveTo(x + (a ? -60 : 60), y); fx.lineTo(x, y); fx.lineTo(x, y + (b ? -60 : 60)); fx.stroke(); } fx.restore(); }
export { timer };
