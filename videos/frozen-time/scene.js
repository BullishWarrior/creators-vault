// Opening of "Could You Survive If Time Froze Forever?"
// 2.5D: drawn characters (art.js) standing inside Blender-lit 3D sets (sets.py).
// Everything is a pure function of t (seconds), so frames render in any order.
import * as THREE from 'three';
import * as A from './art.js';

const W = 1920, H = 1080, U = 0.0015; // metres per art unit
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(2); // supersampled, scaled down by the page
renderer.setSize(W, H);
document.body.prepend(renderer.domElement);
const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
const fx = document.getElementById('fx').getContext('2d');

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const span = (t, a, b) => ease((t - a) / (b - a));
const back = (x) => { x = clamp(x); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2; }; // overshoot
const lerp = (a, b, k) => a + (b - a) * k;
const lerp2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const blinkAt = (t, ...times) => Math.max(0, ...times.map((b) => 1 - Math.abs(t - b - 0.07) / 0.07));

const STOP = 16.72; // the moment time stops

// --- sets --------------------------------------------------------------------
const sets = {};
async function loadSet(name, bg) {
  const bin = async (part) => new Float32Array(await (await fetch(`sets/${name}.${part}.bin`)).arrayBuffer());
  const s = new THREE.Scene(); s.background = new THREE.Color(bg);
  const build = (data, stride) => {
    const buf = new THREE.InterleavedBuffer(data, stride), g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.InterleavedBufferAttribute(buf, 3, 0));
    g.setAttribute('color', new THREE.InterleavedBufferAttribute(buf, 3, 3));
    if (stride > 6) g.setAttribute('uv', new THREE.InterleavedBufferAttribute(buf, 2, 6));
    return g;
  };
  const map = await new THREE.TextureLoader().loadAsync(`sets/${name}.jpg`);
  map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 4; map.channel = 0;
  // baked light is stored at half range
  s.add(new THREE.Mesh(build(await bin('lit'), 8), new THREE.MeshBasicMaterial({ vertexColors: true, lightMap: map, lightMapIntensity: Math.PI * 2, side: THREE.DoubleSide })));
  s.add(new THREE.Mesh(build(await bin('glow'), 6), new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide })));
  return (sets[name] = s);
}

// --- drawn sprites in 3D space --------------------------------------------------
const blobTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); r.addColorStop(0, 'rgba(4,8,24,.95)'); r.addColorStop(0.55, 'rgba(4,8,24,.62)'); r.addColorStop(1, 'rgba(4,8,24,0)');
  g.fillStyle = r; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c);
})();
let order = 10;
class Sprite {
  // box: [x0,y0,x1,y1] of the artwork to keep, in art units; ppu: pixels per art unit
  constructor(set, box, ppu, { scale = 1, shadow } = {}) {
    this.box = box; this.ppu = ppu; this.scale = scale; this.pos = V(0, 0, 0);
    const c = document.createElement('canvas'); c.width = Math.round((box[2] - box[0]) * ppu); c.height = Math.round((box[3] - box[1]) * ppu);
    this.g = c.getContext('2d');
    this.tex = new THREE.CanvasTexture(c); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4;
    const k = U * scale, geo = new THREE.PlaneGeometry((box[2] - box[0]) * k, (box[3] - box[1]) * k);
    geo.translate(((box[0] + box[2]) / 2) * k, (-(box[1] + box[3]) / 2) * k, 0);
    this.mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: this.tex, transparent: true, depthWrite: false }));
    this.mesh.renderOrder = order += 1;
    set.add(this.mesh);
    if (shadow) {
      this.blob = new THREE.Mesh(new THREE.PlaneGeometry(shadow[0], shadow[1]).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }));
      this.blob.renderOrder = 5; set.add(this.blob);
    }
    this.show(false);
  }
  show(v) { this.mesh.visible = v; if (this.blob) this.blob.visible = v; }
  draw(x, y, z, paint, { shadowAt, floor = 0.024, yaw } = {}) {
    this.show(true); this.pos.set(x, y, z); this.mesh.position.copy(this.pos);
    this.mesh.rotation.y = yaw ?? Math.atan2(camera.position.x - x, camera.position.z - z);
    if (this.blob) this.blob.position.set(...(shadowAt || [x, floor, z + 0.02]));
    const { g, ppu, box } = this;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, g.canvas.width, g.canvas.height);
    g.setTransform(ppu, 0, 0, ppu, -box[0] * ppu, -box[1] * ppu);
    g.save(); paint(g); g.restore(); this.tex.needsUpdate = true;
  }
  // art coordinate -> world, and world -> this sprite's art coordinate along the camera ray
  world([x, y]) { this.mesh.updateMatrixWorld(); return V(x * U * this.scale, -y * U * this.scale, 0).applyMatrix4(this.mesh.matrixWorld); }
  artAt(p, x, y, z) {
    const n = V(camera.position.x - x, 0, camera.position.z - z).normalize(), dir = p.clone().sub(camera.position);
    const k = V(x, y, z).sub(camera.position).dot(n) / dir.dot(n), hit = camera.position.clone().addScaledVector(dir, k).sub(V(x, y, z));
    return [hit.dot(V(n.z, 0, -n.x)) / (U * this.scale), -hit.y / (U * this.scale)];
  }
}

function look(from, to, k, at, at2 = at, fov = 40, t = 0) {
  camera.fov = fov;
  camera.position.copy(V(...from)).lerp(V(...to), k).add(V(Math.sin(t * 0.9) * 0.012, Math.sin(t * 1.3) * 0.008, 0)); // slight handheld drift
  camera.lookAt(V(...at).lerp(V(...at2), k)); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
}

let shots;
async function init() {
  const [home, street, store] = await Promise.all([loadSet('home', 0x2a1c18), loadSet('street', 0xa9c6dc), loadSet('store', 0x081423)]);

  // -- day 41, on the storeroom floor
  const lyingBox = [-260, -660, 1800, 130];
  const lyingWide = new Sprite(store, lyingBox, 1.5), lyingClose = new Sprite(store, [560, -660, 1800, 130], 2.6);
  const glassWide = new Sprite(store, [-360, -190, 240, 430], 1.6, { shadow: [0.85, 0.4] }), glassClose = new Sprite(store, [-360, -190, 240, 430], 3.2, { shadow: [0.85, 0.4] });
  const bodyShadow = [-1, 0, 1].map(() => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.4).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false })); m.renderOrder = 4; store.add(m); return m; });
  bodyShadow.forEach((m, i) => m.position.set(-1.55 + i * 0.85, 0.021 + i * 0.0005, 0.98));
  function lying(t, spr, gl) {
    const strain = Math.max(0, Math.sin((t - 2.2) * 2.1)) * (t < 6.6 ? 1 : 0), give = span(t, 6.75, 7.5); // reaching, then giving up
    const tremble = strain * Math.sin(t * 43) * 5, slump = span(t, 11.2, 11.9);
    const fx = lerp(18 + tremble * 0.4, 112, give), fy = lerp(-1520 - strain * 42 + tremble, -1400, give);
    const face = t < 6.75 ? A.blendFace('weak', 'strain', strain) : 'weak';
    spr.draw(-1.95, 0, 1, (g) => {
      g.translate(0, -186); g.rotate(Math.PI / 2);
      A.actor(g, { face, look: slump > 0 ? [lerp(0.85, 0.05, slump), lerp(0, 0.25, slump)] : [0.9, -0.05], blink: Math.max(blinkAt(t, 1.4, 5.9, 8.6, 12.55), span(t, 7.0, 7.3) * (1 - span(t, 7.8, 8.1)) * 0.8),
        tilt: -1.42 + give * 0.08 + slump * 0.06, headOff: [-168 + Math.sin(t * 1.7) * 4 + give * 40 + slump * 30, 26], sweat: 0.2 + (t % 3) * 0.12, feet: [[-60, 0, -0.1], [72, 18, 0.12]],
        hands: [{ at: [-30, -700], shape: 'fist', bend: 1 }, { at: [fx, fy], shape: 'open', spread: 0.55 + strain * 0.5, len: Math.hypot(fx - 160, fy + 978) / 382 * 1.012, bend: 1, front: true }] });
    }, { yaw: 0 });
    const gx = 1.13, gy = 0.64; // completely still: it is frozen
    gl.draw(gx, gy, 1.02, (g) => A.glass(g, 0), { shadowAt: [gx - 0.1, 0.023, 1.02] });
  }

  // -- kitchen
  const heroK = new Sprite(home, [-420, -1470, 700, 40], 1.5, { shadow: [0.9, 0.42] }), heroK2 = new Sprite(home, [-420, -1470, 700, -540], 2.6);
  const bowlS = new Sprite(home, [-260, -1000, 480, 170], 1.6, { shadow: [0.72, 0.4] }), bowlS2 = new Sprite(home, [-260, -1000, 480, 170], 3, { shadow: [0.72, 0.4] });
  const bits = [...Array(24)].map((_, i) => { const a = i * 2.4, r = Math.sqrt(i / 24); return [Math.cos(a) * r * 112, 6 + Math.sin(a) * r * 19, 13]; });
  function kitchen(t, hs, bs) {
    const live = Math.min(t, STOP), hold = t > STOP, react = span(t, STOP + 0.16, STOP + 0.4), pour = span(live, 14.05, 14.45), hx = -3.18, hz = -0.12;
    const jump = Math.sin(clamp((t - STOP - 0.14) / 0.34) * Math.PI) * 30;
    const at = [lerp(300, 338, pour), lerp(-840, -960, pour) + (hold ? 0 : Math.sin(t * 6) * 3)];
    hs.draw(hx, 0, hz, (g) => A.actor(g, {
      face: A.blendFace('happy', 'shock', react), look: [lerp(0.62, 0.78, react), lerp(0.62, 0.3, react)], yaw: 0.45, blink: blinkAt(t, 14.35, 15.9), bob: hold ? -jump : Math.sin(t * 2.6) * 4,
      headOff: [lerp(12, -26, react), lerp(8, -10, react) - jump * 0.3], tilt: hold ? -0.07 * react : 0.05 + Math.sin(t * 2.6) * 0.014,
      hands: [{ at: lerp2([-214, -604], [-262, -780], react), shape: react > 0.5 ? 'open' : 'fist', bend: react > 0.5 ? -1 : 1, rot: react > 0.5 ? -0.5 : undefined },
        { at, bend: 1, front: true, rot: 0.5, held: (q) => { q.translate(58, -16); q.rotate(lerp(-0.75, 0, pour)); A.carton(q); } }] }), { floor: 0.03 });
    const bx = -2.42, by = 0.965 + 142 * U, bz = 0.72;
    const spout = bs.artAt(hs.world([at[0] + 58 + 146, at[1] + 46]), bx, by, bz);
    const fall = clamp((live - 14.5) / 0.32), fill = clamp((live - 14.8) / 1.6);
    bs.draw(bx, by, bz, (g) => {
      A.bowl(g, fill * 0.98, bits.map(([x, y, r], i) => [x, y + (hold ? Math.sin(i + STOP * 6) : Math.sin(i + t * 6)) * 1.8 * fill, r]));
      g.save(); g.beginPath(); g.rect(-300, -1100, 900, 1112); g.clip(); A.milkStream(g, spout, [16, 26], fall ** 1.6, live * 30); g.restore();
      if (fall >= 1) for (let i = 0; i < 9; i++) { // splash crown, caught in the air
        const ph = (live * 2.3 + i * 0.37) % 1, d = (i % 2 ? 1 : -1) * (36 + i * 9);
        g.beginPath(); g.ellipse(16 + d * (0.4 + ph), -Math.sin(ph * Math.PI) * (70 + (i * 31) % 50), 8 + (i % 3) * 3, 10 + (i % 3) * 3, 0, 0, 7);
        g.lineWidth = 11; g.strokeStyle = A.INK; g.stroke(); g.fillStyle = '#fff'; g.fill();
      }
    }, { shadowAt: [bx, 0.972, bz] });
  }

  // -- mum
  const mumS = new Sprite(home, [-540, -1580, 560, 40], 1.6, { shadow: [0.95, 0.42] }), sprayS = new Sprite(home, [-60, -330, 640, 380], 1.6), heroM = new Sprite(home, [-580, -1450, 420, 40], 1.6, { shadow: [0.9, 0.42] });
  function sneeze(t) {
    const mx = 2.55, mz = -0.7; // she never moves
    mumS.draw(mx, 0.04, mz, (g) => A.actor(g, { top: 'mum', hair: true, face: 'sneeze', look: [0.95, 0.35], yaw: 0.75, tilt: 0.2, lean: 0.12, headOff: [56, 26], feet: [[-92, 0], [84, 0]],
      hands: [{ at: [-330, -760], shape: 'open', bend: -1, rot: -1.0 }, { at: [330, -860], shape: 'open', front: true, bend: 1, rot: 0.9, spread: 1.2 }] }), { floor: 0.045 });
    const m = mumS.world([250, -1130]); sprayS.draw(m.x, m.y, m.z + 0.06, (g) => A.sneezeSpray(g, 1));
    const walk = span(t, 17.9, 18.65), x = lerp(5.9, 4.62, walk), st = (1 - walk) * walk * 4, ph = t * 13; // walks in, then waves in her face
    const w = span(t, 18.65, 18.95), wave = Math.sin((t - 18.65) * 15) * w;
    heroM.draw(x, 0.04, -0.55, (g) => A.actor(g, { face: A.blendFace('curious', 'worried', span(t, 19.6, 19.9)), look: [lerp(-0.95, -0.8, w), 0], yaw: -0.6, bob: -Math.abs(Math.sin(ph)) * 16 * st, lean: -0.05 * w, tilt: -0.06 * w, blink: blinkAt(t, 18.6, 19.75),
      feet: [[-68 + Math.sin(ph) * 90 * st, -Math.max(0, Math.cos(ph)) * 46 * st], [68 - Math.sin(ph) * 90 * st, -Math.max(0, -Math.cos(ph)) * 46 * st]],
      hands: [{ at: lerp2([-220 + Math.sin(ph) * 40 * st, -612], [-352 + wave * 26, -1010], w), shape: w > 0.3 ? 'open' : 'fist', bend: w > 0.3 ? -1 : 1, front: true, rot: w > 0.3 ? -0.28 + wave * 0.36 : undefined }, null] }), { floor: 0.03 });
  }

  // -- dog
  const dogS = new Sprite(home, [-420, -400, 480, 330], 1.9, { scale: 1.3, shadow: [1.5, 0.55] }), heroD = new Sprite(home, [-420, -1450, 760, 40], 1.6, { shadow: [0.9, 0.42] });
  function floating(t) {
    const poke = span(t, 21.45, 21.75) * (1 - span(t, 22.0, 22.3)), nudge = back((t - 21.72) / 0.3); // moves only while touched
    const dx = 3.62 + nudge * 0.13, dy = 1.02 + nudge * 0.02;
    heroD.draw(2.02, 0.04, -0.75, (g) => A.actor(g, { face: A.blendFace(t < 21.3 ? 'worried' : 'curious', 'shock', span(t, 22.0, 22.2)), look: [0.95, 0.3], yaw: 0.6, bob: Math.sin(t * 2.4) * 4, lean: 0.03 + poke * 0.09, headOff: [poke * 16, 0], tilt: 0.05 * Math.sin((t - 20.4) * 2), blink: blinkAt(t, 20.9, 22.75),
      hands: [null, { at: lerp2([250, -760], [470, -800], span(t, 20.9, 21.3) * 0.55 + poke * 0.45), shape: 'point', bend: 1, front: true, len: 1.02 }] }), { floor: 0.045 });
    dogS.draw(dx, dy, -0.35, (g) => { g.rotate(-0.12 + nudge * 0.09); A.dog(g); }, { shadowAt: [dx, 0.05, -0.35] });
  }

  // -- bird over the street
  const birdS = new Sprite(street, [-350, -360, 340, 190], 2.4, { scale: 1.45 }), heroB = new Sprite(street, [-420, -1470, 640, 40], 1.6, { shadow: [0.95, 0.45] });
  const plume = [[-1.15, -0.05, 0.4, 0.8], [-1.0, -0.42, -0.5, 0.6], [-1.42, -0.3, 1.1, 0.5]].map(() => new Sprite(street, [-90, -70, 90, 70], 2.4));
  function sky(t) {
    const up = span(t, 23.5, 24.0), pt = span(t, 24.7, 25.1);
    heroB.draw(-0.75, 0, 2.0, (g) => A.actor(g, { face: A.blendFace('curious', 'shock', span(t, 24.3, 24.6)), look: [0.6, lerp(0, -1, up)], yaw: 0.35, tilt: 0.1 * up, headOff: [0, -8 * up], bob: Math.sin(t * 2.4) * 4, blink: blinkAt(t, 23.75, 25.6),
      hands: [null, { at: lerp2([218, -604], [396, -1150], pt), shape: pt > 0.4 ? 'point' : 'fist', bend: pt > 0.4 ? 1 : -1, front: true }] }), { floor: 0.012 });
    birdS.draw(0.75, 3.0, 2.1, (g) => { g.rotate(-0.08); A.bird(g); });
    [[-0.72, -0.12, 0.4, 0.9], [-0.55, -0.5, -0.5, 0.7], [-0.95, -0.42, 1.1, 0.6]].forEach(([x, y, r, k], i) => plume[i].draw(0.75 + x, 3.0 + y, 2.1, (g) => { g.rotate(r); A.feather(g, k); }));
  }

  shots = [
    { end: 2.55, set: store, run: (k, t) => { look([0.55, 1.15, 5.0], [0.35, 1.0, 4.35], ease(k), [-0.3, 0.62, 0], undefined, 40, t); lying(t, lyingWide, glassWide); } },
    { end: 6.55, set: store, run: (k, t) => { look([0.75, 0.72, 2.95], [0.72, 0.62, 2.5], ease(k), [0.42, 0.5, 1], [0.5, 0.48, 1], 40, t); lying(t, lyingClose, glassClose); } },
    { end: 13.12, set: store, run: (k, t) => { look([0.6, 0.85, 3.6], [-0.1, 2.35, 6.4], span(t, 6.7, 11.0), [0.1, 0.55, 0.8], [-0.1, 1.0, -1.2], 42, t); lying(t, lyingWide, glassWide); } },
    { end: 13.9, set: null },
    { end: STOP + 0.12, set: home, run: (k, t) => { look([-2.0, 1.95, 4.75], [-2.35, 1.8, 4.2], ease(k), [-2.75, 1.38, 0], undefined, 40, t); kitchen(t, heroK, bowlS); } },
    { end: 17.85, set: home, run: (k, t) => { look([-2.45, 1.62, 2.55], [-2.5, 1.6, 2.35], ease(k), [-2.72, 1.5, 0], undefined, 40, t); kitchen(t, heroK2, bowlS2); } },
    { end: 20.36, set: home, run: (k, t) => { look([4.0, 1.55, 3.7], [3.75, 1.5, 3.2], ease(k), [3.62, 1.22, -0.7], undefined, 42, t); sneeze(t); } },
    { end: 23.45, set: home, run: (k, t) => { look([2.7, 0.8, 3.7], [3.25, 0.95, 3.45], ease(k), [3.05, 1.08, -0.6], undefined, 42, t); floating(t); } },
    { end: 27.6, set: street, run: (k, t) => { look([-0.6, 1.35, 8.2], [0.55, 1.9, 6.1], span(t, 23.45, 26.3), [-0.1, 1.75, 0], [0.35, 2.65, 1], 42, t); sky(t); } },
  ];
}

// --- overlay: grade, dust, freeze ring, scoreboard-style HUD, DAY 1 card ----------------
const font = (s) => `bold ${s}px "DejaVu Sans"`;
function panel(x, y, w, h) { fx.fillStyle = 'rgba(8,24,46,.92)'; fx.fillRect(x, y, w, h); fx.fillStyle = '#0f6e8e'; fx.fillRect(x, y + h - 6, w, 6); }
function overlay(t, set) {
  fx.clearRect(0, 0, W, H);
  if (!set) return card(t);
  let g = fx.createRadialGradient(W / 2, H * 0.48, H * 0.45, W / 2, H / 2, W * 0.62);
  g.addColorStop(0, 'rgba(3,8,26,0)'); g.addColorStop(1, 'rgba(3,8,26,.6)'); fx.fillStyle = g; fx.fillRect(0, 0, W, H);
  const still = t > STOP ? STOP : t; // dust hangs once time stops
  for (let i = 0; i < 26; i++) {
    const h = (n) => { const v = Math.sin(i * 91.7 + n * 47.3) * 9973; return v - Math.floor(v); };
    fx.globalAlpha = 0.12 + h(3) * 0.4; fx.fillStyle = '#eaf6ff'; fx.beginPath(); fx.arc((h(1) * W + still * (6 + h(4) * 16)) % W, (h(2) * H + Math.sin(still * 0.6 + i) * 18) % H, 1.3 + h(5) * 2, 0, 7); fx.fill();
  }
  fx.globalAlpha = 1;
  const r = t - STOP; // cyan ring rolling out from the milk, as when he freezes the game
  if (r >= 0 && r < 0.75) {
    fx.fillStyle = `rgba(120,235,255,${0.5 * (1 - r / 0.75) ** 2})`; fx.fillRect(0, 0, W, H);
    for (const [d, w, a] of [[0, 14, 0.95], [0.05, 5, 0.6], [0.11, 3, 0.4]]) { const k = Math.max(0, r - d); fx.globalAlpha = a * (1 - r / 0.75); fx.lineWidth = w; fx.strokeStyle = '#8ff4ff'; fx.shadowColor = '#35d8ff'; fx.shadowBlur = 30; fx.beginPath(); fx.arc(W * 0.6, H * 0.6, k * 2100, 0, 7); fx.stroke(); }
    fx.globalAlpha = 1; fx.shadowBlur = 0;
  }
  const d41 = t < 13.2, hp = d41 ? 5 : 100;
  panel(56, 48, 232, 116); fx.textAlign = 'center'; fx.fillStyle = '#7fe0ec'; fx.font = font(26); fx.fillText('DAY', 172, 82); fx.fillStyle = '#ffd84a'; fx.font = font(56); fx.fillText(d41 ? '41' : '1', 172, 142);
  panel(W - 416, 48, 360, 116); fx.fillStyle = '#7fe0ec'; fx.font = font(26); fx.fillText('HEALTH', W - 236, 82);
  fx.fillStyle = '#122c48'; fx.fillRect(W - 388, 102, 304, 34); fx.fillStyle = d41 ? (Math.sin(t * 7) > -0.2 ? '#ff4257' : '#8e2036') : '#3fd98a'; fx.fillRect(W - 388, 102, 304 * hp / 100, 34);
}
function card(t) { // glowing clock spinning back to eight, as in the clock-machine room
  const k = clamp((t - 13.12) / 0.78); fx.fillStyle = '#061426'; fx.fillRect(0, 0, W, H);
  let g = fx.createRadialGradient(W / 2, H / 2, 60, W / 2, H / 2, 760); g.addColorStop(0, '#0e4664'); g.addColorStop(1, 'rgba(6,20,38,0)'); fx.fillStyle = g; fx.fillRect(0, 0, W, H);
  fx.save(); fx.translate(W / 2, H / 2); const z = lerp(1.08, 1, ease(k * 2)); fx.scale(z, z);
  fx.shadowColor = '#2fd6f5'; fx.shadowBlur = 40; fx.strokeStyle = '#58e2f7'; fx.lineWidth = 12; fx.beginPath(); fx.arc(0, 0, 390, 0, 7); fx.stroke(); fx.lineWidth = 3; fx.beginPath(); fx.arc(0, 0, 440, 0.4, 5.2); fx.stroke();
  fx.lineWidth = 9; fx.lineCap = 'round'; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; fx.strokeStyle = i % 3 ? '#58e2f7' : '#ffe39a'; fx.beginPath(); fx.moveTo(Math.sin(a) * 338, -Math.cos(a) * 338); fx.lineTo(Math.sin(a) * 364, -Math.cos(a) * 364); fx.stroke(); }
  const spin = (1 - ease(k * 1.5)) * -6; fx.globalAlpha = 0.45; fx.strokeStyle = '#eafcff';
  for (const [a, l, w] of [[spin * Math.PI * 2, 300, 14], [spin * 0.52 + Math.PI * 4 / 3, 205, 20]]) { fx.lineWidth = w; fx.beginPath(); fx.moveTo(0, 0); fx.lineTo(Math.sin(a) * l, -Math.cos(a) * l); fx.stroke(); }
  fx.globalAlpha = 1; fx.shadowBlur = 0; fx.textAlign = 'center'; fx.textBaseline = 'middle'; fx.font = font(190); fx.lineJoin = 'round'; fx.lineWidth = 40; fx.strokeStyle = '#061426'; fx.strokeText('DAY 1', 0, 10); fx.fillStyle = '#ffd84a'; fx.fillText('DAY 1', 0, 10); fx.restore(); fx.textBaseline = 'alphabetic';
}

window.renderAt = (t) => {
  let i = shots.findIndex((s) => t < s.end); if (i < 0) i = shots.length - 1;
  const shot = shots[i], start = i ? shots[i - 1].end : 0;
  if (shot.set) {
    shot.set.children.forEach((c) => { if (c.renderOrder > 4) c.visible = false; });
    shot.run(clamp((t - start) / (shot.end - start)), t);
    renderer.render(shot.set, camera);
  }
  renderer.domElement.style.visibility = shot.set ? 'visible' : 'hidden';
  overlay(t, shot.set);
};
init().then(() => { window.ready = true; });
