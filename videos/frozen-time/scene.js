// Opening of "Could You Survive If Time Froze Forever?"
// Everything is a pure function of t (seconds), so frames render in any order.
import * as THREE from 'three';

const W = 1920, H = 1080;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
document.body.prepend(renderer.domElement);
const camera = new THREE.PerspectiveCamera(38, W / H, 0.05, 200);

const clamp = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const lerp = (a, b, k) => a + (b - a) * k;
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// --- materials and primitives ---------------------------------------------
const ramp = new THREE.DataTexture(new Uint8Array([90, 170, 255]), 3, 1, THREE.RedFormat);
ramp.needsUpdate = true;
const toon = (color) => new THREE.MeshToonMaterial({ color, gradientMap: ramp });
const inkMat = new THREE.MeshBasicMaterial({ color: 0x05060a, side: THREE.BackSide });

function mesh(parent, geo, color, pos = [0, 0, 0], { ink = 0, scale, rot, mat } = {}) {
  const m = new THREE.Mesh(geo, mat || toon(color));
  m.position.set(...pos);
  if (scale) m.scale.set(...scale);
  if (rot) m.rotation.set(...rot);
  m.castShadow = m.receiveShadow = true;
  if (ink) { // cartoon outline: slightly bigger back-faced copy
    geo.computeBoundingSphere();
    const o = new THREE.Mesh(geo, inkMat);
    o.scale.setScalar(1 + ink / geo.boundingSphere.radius);
    m.add(o);
  }
  parent.add(m);
  return m;
}
const ball = (r) => new THREE.SphereGeometry(r, 40, 28);
const box = (x, y, z) => new THREE.BoxGeometry(x, y, z);
const cyl = (a, b, h) => new THREE.CylinderGeometry(a, b, h, 28);
const cap = (r, l) => new THREE.CapsuleGeometry(r, l, 8, 20);

// capsule stretched between two points
function limb(parent, from, to, r, color) {
  const d = to.clone().sub(from);
  const m = mesh(parent, cap(r, d.length()), color, [0, 0, 0], { ink: 0.014 });
  m.position.copy(from).addScaledVector(d, 0.5);
  m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
  return m;
}

function textTexture(text, color = '#fff', size = 200) {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d');
  g.fillStyle = color; g.font = `bold ${size}px sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(text, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// --- characters ------------------------------------------------------------
// Faces are flat art painted on the head, as in the Pause Time video.
const faceCache = {}, heads = [];
function faceTexture(mood) {
  if (faceCache[mood]) return faceCache[mood];
  const c = document.createElement('canvas');
  c.width = c.height = 512;
  const g = c.getContext('2d');
  g.lineCap = g.lineJoin = 'round';
  const oval = (x, y, rx, ry, fill) => { g.fillStyle = fill; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill(); };
  const line = (pts, w, color = '#f4efe2') => {
    g.strokeStyle = color; g.lineWidth = w; g.beginPath(); g.moveTo(...pts[0]);
    pts.slice(1).forEach((p) => g.lineTo(...p)); g.stroke();
  };
  for (const s of [-1, 1]) {
    const x = 256 + s * 100, y = 262;
    if (mood === 'blink') line([[x - 52, y], [x + 52, y]], 16);
    else if (mood === 'sneeze') line([[x + s * 48, y - 32], [x - s * 40, y], [x + s * 48, y + 32]], 18);
    else {
      const big = mood === 'shock' ? 1.12 : 1;
      g.save();
      if (mood === 'tired') { g.beginPath(); g.rect(x - 90, y - 6, 180, 120); g.clip(); } // heavy lids
      oval(x, y, 68 * big, 78 * big, '#f6f1df');
      const pr = mood === 'shock' ? 24 : 33;
      oval(x - s * 12, y + 8, pr, pr * 1.12, '#10121c');
      oval(x - s * 12 + 10, y - 6, 10, 10, '#ffffff');
      g.restore();
      if (mood === 'tired') line([[x - 68, y - 6], [x + 68, y - 6]], 12);
    }
    // eyebrows: inner end raised when worried, lowered when straining
    const inner = { calm: 0, blink: 0, tired: -34, shock: -22, sneeze: 26 }[mood];
    const top = mood === 'shock' ? 128 : 148;
    line([[x + s * 46, top + 6], [x - s * 38, top + 6 + inner]], 17);
  }
  if (mood === 'shock' || mood === 'sneeze') { oval(256, 392, 34, mood === 'shock' ? 40 : 30, '#05060a'); oval(256, 408, 22, 15, '#d9566a'); }
  else if (mood === 'tired') line([[228, 396], [256, 386], [284, 396]], 12, '#d9566a');
  else { g.strokeStyle = '#f4efe2'; g.lineWidth = 12; g.beginPath(); g.arc(256, 352, 48, 0.3 * Math.PI, 0.7 * Math.PI); g.stroke(); }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return (faceCache[mood] = t);
}

const skin = new THREE.MeshPhongMaterial({ color: 0x151828, shininess: 30, specular: 0x222a44 });
function head(parent, { mood = 'calm', hair } = {}) {
  const h = new THREE.Group();
  parent.add(h);
  mesh(h, ball(0.43), 0, [0, 0, 0], { ink: 0.026, mat: skin });
  // thin rim light across the top of the head
  mesh(h, new THREE.TorusGeometry(0.385, 0.007, 6, 48, 1.5), 0, [0, 0, 0.2], { rot: [0, 0, 1.25], mat: new THREE.MeshBasicMaterial({ color: 0x5f88a8 }) }).castShadow = false;
  const span = 2.0;
  const face = new THREE.Mesh(new THREE.SphereGeometry(0.433, 48, 48, Math.PI / 2 - span / 2, span, Math.PI / 2 - span / 2, span),
    new THREE.MeshBasicMaterial({ map: faceTexture(mood), transparent: true, toneMapped: false }));
  h.add(face);
  h.userData = { face, mood };
  heads.push(h);
  if (hair) {
    mesh(h, new THREE.SphereGeometry(0.45, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.3), hair, [0, 0.01, -0.03], { rot: [-0.35, 0, 0] });
    mesh(h, ball(0.17), hair, [0, 0.47, -0.15], { ink: 0.02 });
  }
  return h;
}

// flat, boxy hoodie with a darker hem
function hoodie(parent, color, pos, rot = [0, 0, 0]) {
  const sh = new THREE.Shape();
  sh.moveTo(-0.29, -0.37); sh.lineTo(0.29, -0.37);
  sh.quadraticCurveTo(0.34, -0.36, 0.33, -0.28); sh.lineTo(0.27, 0.27);
  sh.quadraticCurveTo(0.24, 0.38, 0.1, 0.39); sh.lineTo(-0.1, 0.39);
  sh.quadraticCurveTo(-0.24, 0.38, -0.27, 0.27); sh.lineTo(-0.33, -0.28);
  sh.quadraticCurveTo(-0.34, -0.36, -0.29, -0.37);
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.26, bevelEnabled: true, bevelSize: 0.035, bevelThickness: 0.05, bevelSegments: 3, curveSegments: 10 });
  geo.center();
  const p = geo.attributes.position, shade = [];
  for (let i = 0; i < p.count; i++) { const k = lerp(0.55, 1.08, clamp((p.getY(i) + 0.4) / 0.6)); shade.push(k, k, k); }
  geo.setAttribute('color', new THREE.Float32BufferAttribute(shade, 3));
  const mat = toon(color); mat.vertexColors = true;
  const m = mesh(parent, geo, 0, pos, { mat, rot });
  const o = new THREE.Mesh(geo, inkMat);
  o.scale.set(1.09, 1.07, 1.14); m.add(o);
  return m;
}

function person({ top = 0x19a7e8, legs = 0x1d2a48, mood, hair, logo = true, armL, armR } = {}) {
  const g = new THREE.Group();
  for (const s of [-1, 1]) {
    limb(g, V(s * 0.13, 0.8, 0), V(s * 0.14, 0.12, 0), 0.078, legs);
    mesh(g, ball(0.11), 0x1a2036, [s * 0.15, 0.085, 0.05], { scale: [1.05, 0.65, 1.45], ink: 0.014 });
    mesh(g, cyl(0.11, 0.11, 0.035), 0xeef2fa, [s * 0.15, 0.025, 0.05], { scale: [1.08, 1, 1.5] });
  }
  hoodie(g, top, [0, 1.07, 0]);
  if (logo) {
    for (const s of [-1, 1]) mesh(g, cyl(0.009, 0.009, 0.2), 0xffffff, [s * 0.075, 1.28, 0.215]);
    mesh(g, new THREE.PlaneGeometry(0.25, 0.25), 0, [0, 1.11, 0.215], { mat: new THREE.MeshBasicMaterial({ map: textTexture('∞'), transparent: true }) });
    mesh(g, box(0.34, 0.17, 0.02), new THREE.Color(top).multiplyScalar(0.62).getHex(), [0, 0.85, 0.2]); // pocket
  }
  [armL || [[-0.4, 1.02, 0.03], [-0.42, 0.74, 0.07]], armR || [[0.4, 1.02, 0.03], [0.42, 0.74, 0.07]]].forEach(([elbow, hand], i) => {
    const shoulder = V(i ? 0.25 : -0.25, 1.34, 0);
    limb(g, shoulder, V(...elbow), 0.082, top);
    limb(g, V(...elbow), V(...hand), 0.076, top);
    mesh(g, ball(0.105), 0x151828, hand, { ink: 0.016 });
  });
  const h = head(g, { mood, hair });
  h.position.set(0, 1.79, 0);
  g.userData.head = h;
  return g;
}

function dog() {
  const g = new THREE.Group(), fur = 0xc98a45, dark = 0x7a4a22;
  mesh(g, cap(0.26, 0.45), fur, [0, 0, 0], { rot: [0, 0, Math.PI / 2], ink: 0.018 });
  const h = new THREE.Group(); h.position.set(0.52, 0.27, 0); h.rotation.y = 0.9; g.add(h);
  mesh(h, ball(0.27), fur, [0, 0, 0], { ink: 0.018 });
  mesh(h, ball(0.13), 0xf2d2a2, [0, -0.07, 0.22], { scale: [1, 0.8, 1.2], ink: 0.01 });
  mesh(h, ball(0.05), 0x111111, [0, -0.03, 0.37]);
  mesh(h, ball(0.06), 0xe86a7a, [0.02, -0.18, 0.27], { scale: [0.8, 1.5, 0.4] });
  for (const s of [-1, 1]) {
    mesh(h, ball(0.075), 0xf6f1df, [s * 0.1, 0.07, 0.24], { scale: [1, 1.15, 0.3], rot: [0, s * 0.35, 0] });
    mesh(h, ball(0.04), 0x111111, [s * 0.102, 0.065, 0.263], { scale: [1, 1.1, 0.3] });
    mesh(h, cap(0.075, 0.24), dark, [s * 0.31, 0.2, -0.03], { rot: [0, 0, -s * 1.1], ink: 0.012 });
  }
  // legs flung out mid-jump
  [[0.3, 0.19, 0.95], [0.3, -0.19, 0.75], [-0.3, 0.19, -0.8], [-0.3, -0.19, -1.05]].forEach(([x, z, a]) =>
    limb(g, V(x, -0.1, z), V(x + Math.sin(a) * 0.38, -0.1 - Math.cos(a) * 0.38, z), 0.08, fur));
  limb(g, V(-0.45, 0.08, 0), V(-0.75, 0.42, 0), 0.055, dark);
  return g;
}

// --- props -----------------------------------------------------------------
const waterMat = new THREE.MeshPhongMaterial({ color: 0x59d2ff, transparent: true, opacity: 0.82, shininess: 160, specular: 0xffffff, emissive: 0x0c3f66 });
const glassMat = new THREE.MeshPhongMaterial({ color: 0xcfefff, transparent: true, opacity: 0.28, shininess: 200, specular: 0xffffff, side: THREE.DoubleSide, depthWrite: false });
const drop = (parent, p, r) => mesh(parent, ball(r), 0, p, { mat: waterMat, scale: [1, 1.25, 1] });

function tippedGlass() {
  const g = new THREE.Group(), cup = new THREE.Group();
  mesh(cup, new THREE.CylinderGeometry(0.14, 0.11, 0.34, 32, 1, true), 0, [0, 0, 0], { mat: glassMat });
  mesh(cup, new THREE.TorusGeometry(0.14, 0.008, 8, 40), 0xeaffff, [0, 0.17, 0], { rot: [Math.PI / 2, 0, 0] });
  mesh(cup, cyl(0.11, 0.11, 0.025), 0xbfe8ff, [0, -0.17, 0]);
  mesh(cup, cyl(0.115, 0.1, 0.19), 0, [0, -0.06, 0], { mat: waterMat });
  cup.rotation.z = 1.15;
  g.add(cup);
  // water hanging mid-pour
  const path = new THREE.CatmullRomCurve3([V(-0.12, 0.05, 0), V(-0.27, 0.06, 0), V(-0.36, -0.03, 0), V(-0.4, -0.17, 0)]);
  mesh(g, new THREE.TubeGeometry(path, 30, 0.03, 12), 0, [0, 0, 0], { mat: waterMat });
  [[-0.41, -0.24, 0.042], [-0.43, -0.34, 0.03], [-0.39, -0.41, 0.018], [-0.47, -0.29, 0.015], [-0.34, -0.3, 0.013]]
    .forEach(([x, y, r]) => drop(g, [x, y, 0], r));
  return g;
}
const bottle = (p, x, y, z) => {
  mesh(p, cyl(0.09, 0.09, 0.34), 0, [x, y + 0.17, z], { mat: waterMat });
  mesh(p, cyl(0.04, 0.075, 0.08), 0, [x, y + 0.38, z], { mat: glassMat });
  mesh(p, cyl(0.045, 0.045, 0.05), 0x1668d8, [x, y + 0.44, z]);
};
const can = (p, x, y, z, c) => {
  mesh(p, cyl(0.11, 0.11, 0.25), c, [x, y + 0.125, z], { ink: 0.01 });
  mesh(p, cyl(0.113, 0.113, 0.09), 0xf4ead2, [x, y + 0.125, z]);
};
const apple = (p, x, y, z) => {
  mesh(p, ball(0.11), 0xe0323c, [x, y + 0.1, z], { ink: 0.01 });
  mesh(p, cyl(0.01, 0.01, 0.07), 0x5a3a1a, [x, y + 0.23, z]);
};

function baseScene(bg, { hemi = 1.4, sun = 1.8, sunPos = [3, 6, 4] } = {}) {
  const s = new THREE.Scene();
  s.background = new THREE.Color(bg);
  s.add(new THREE.HemisphereLight(0xdfeaff, 0x40342c, hemi));
  const d = new THREE.DirectionalLight(0xfff0d8, sun);
  d.position.set(...sunPos);
  d.castShadow = true;
  d.shadow.mapSize.set(2048, 2048);
  Object.assign(d.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7 });
  d.shadow.normalBias = 0.03;
  s.add(d);
  return s;
}
const floor = (s, color, size = 40) => mesh(s, box(size, 0.2, size), color, [0, -0.1, 0]);

// --- set 1: day 41 ----------------------------------------------------------
const dark = baseScene(0x0a0d18, { hemi: 1.35, sun: 1.15 });
floor(dark, 0x2b2f44);
mesh(dark, box(14, 6, 0.2), 0x1d2338, [0, 3, -3.2]);
mesh(dark, box(2.2, 1.7, 0.05), 0, [-1.8, 2.5, -3.05], { mat: new THREE.MeshBasicMaterial({ color: 0xffd9a0 }) });
mesh(dark, box(0.08, 1.7, 0.08), 0x141a2c, [-1.8, 2.5, -3]);
mesh(dark, box(2.2, 0.08, 0.08), 0x141a2c, [-1.8, 2.5, -3]);
const beam = new THREE.SpotLight(0xffd29a, 45, 14, 0.5, 0.6, 1.4);
beam.position.set(-1.8, 4, -2.2); beam.target.position.set(0.4, 0, 0.4); dark.add(beam, beam.target);

// lying on his stomach, head up, one arm stretched toward the glass
const lying = new THREE.Group(); dark.add(lying);
hoodie(lying, 0x19a7e8, [-0.76, 0.25, 0], [-Math.PI / 2, 0, -Math.PI / 2]);
for (const s of [-1, 1]) {
  limb(lying, V(-1.2, 0.2, s * 0.14), V(-2.0, 0.13, s * 0.24), 0.095, 0x1d2a48);
  mesh(lying, ball(0.12), 0xe8ecf4, [-2.1, 0.13, s * 0.25], { scale: [0.8, 1.3, 1], ink: 0.012 });
}
const h41 = head(lying, { mood: 'tired' });
h41.position.set(-0.12, 0.52, 0.05); h41.rotation.set(-0.05, 0.75, -0.12);
limb(lying, V(-0.35, 0.3, 0.24), V(0.18, 0.14, 0.45), 0.085, 0x19a7e8);
limb(lying, V(0.18, 0.14, 0.45), V(0.68, 0.34, 0.3), 0.072, 0x19a7e8);
const reach = new THREE.Group(); reach.position.set(0.76, 0.38, 0.28); lying.add(reach);
mesh(reach, ball(0.095), 0x11131b, [0, 0, 0], { ink: 0.012 });
for (const [y, z] of [[0.07, -0.05], [0.045, 0.02], [0.01, 0.07]]) limb(reach, V(0.03, y * 0.5, z * 0.5), V(0.17, y, z), 0.024, 0x11131b);
limb(lying, V(-0.45, 0.28, -0.24), V(-0.05, 0.1, -0.55), 0.08, 0x19a7e8);
const glass41 = tippedGlass(); glass41.position.set(1.42, 0.62, 0.28); dark.add(glass41);

// everything he needs, all around him
const stock = new THREE.Group(); dark.add(stock);
for (const sx of [-2.6, 2.9]) {
  for (const y of [0.55, 1.35, 2.15]) {
    mesh(stock, box(1.7, 0.08, 0.6), 0x8a5a36, [sx, y, -2.5], { ink: 0.012 });
    for (let i = 0; i < 6; i++) {
      const x = sx - 0.68 + i * 0.27;
      if (y > 2) bottle(stock, x, y + 0.04, -2.5);
      else if (y > 1) can(stock, x, y + 0.04, -2.5, [0xd8463c, 0x3f9d57, 0xe0a225][i % 3]);
      else i % 2 ? apple(stock, x, y + 0.04, -2.5) : bottle(stock, x, y + 0.04, -2.5);
    }
  }
  for (const s of [-1, 1]) mesh(stock, box(0.09, 2.5, 0.6), 0x6b4429, [sx + s * 0.88, 1.25, -2.5]);
}
[[0.3, -1.3], [0.7, -1.55], [1.15, -1.2], [2.3, -0.4]].forEach(([x, z]) => bottle(stock, x, 0, z));
[[-0.9, -1.4, 0xd8463c], [-0.6, -1.15, 0x3f9d57], [2.0, -1.3, 0xe0a225], [-2.3, -0.3, 0xd8463c]].forEach(([x, z, c]) => can(stock, x, 0, z, c));
[[1.7, -0.9], [1.9, -0.65], [-1.6, -1.0]].forEach(([x, z]) => apple(stock, x, 0, z));

// --- set 2: kitchen ---------------------------------------------------------
function room(wall) {
  const s = baseScene(wall, { hemi: 1.6, sun: 1.7, sunPos: [-3, 5, 4] });
  floor(s, 0xc99a68);
  for (let i = -12; i <= 12; i++) mesh(s, box(0.015, 0.004, 30), 0xa97c4e, [i * 0.7, 0.002, 0]);
  mesh(s, box(16, 7, 0.2), wall, [0, 3.5, -2.6]);
  mesh(s, box(2.1, 1.6, 0.05), 0, [1.9, 2.5, -2.48], { mat: new THREE.MeshBasicMaterial({ color: 0xaee3ff }) });
  for (const [w, h, x, y] of [[2.25, 0.1, 1.9, 3.34], [2.25, 0.1, 1.9, 1.66], [0.1, 1.7, 0.83, 2.5], [0.1, 1.7, 2.97, 2.5], [0.07, 1.6, 1.9, 2.5]])
    mesh(s, box(w, h, 0.08), 0xf6f1e6, [x, y, -2.44]);
  // wall clock stuck at 8:00
  mesh(s, cyl(0.36, 0.36, 0.08), 0xfdfaf0, [-1.9, 2.75, -2.45], { rot: [Math.PI / 2, 0, 0], ink: 0.03 });
  limb(s, V(-1.9, 2.75, -2.39), V(-1.9, 3.02, -2.39), 0.016, 0x1d2233);
  limb(s, V(-1.9, 2.75, -2.39), V(-2.07, 2.65, -2.39), 0.022, 0x1d2233);
  return s;
}
const kitchen = room(0xf0b65a);
const table = new THREE.Group(); kitchen.add(table);
mesh(table, box(2.6, 0.1, 1.1), 0x9a5f36, [0.15, 0.92, 0.55], { ink: 0.015 });
for (const [x, z] of [[-1.0, 0.1], [1.3, 0.1], [-1.0, 1.0], [1.3, 1.0]]) mesh(table, box(0.1, 0.9, 0.1), 0x7c4a28, [x, 0.45, z]);
const hero = person({ armR: [[0.55, 1.28, 0.25], [0.55, 1.66, 0.55]] });
hero.position.set(-0.55, 0, -0.1); kitchen.add(hero);
// milk carton tipped in his hand
const carton = new THREE.Group(); carton.position.set(0.1, 1.67, 0.47); carton.rotation.z = -1.9; kitchen.add(carton);
mesh(carton, box(0.22, 0.4, 0.22), 0xf7f9ff, [0, 0, 0], { ink: 0.014 });
mesh(carton, box(0.225, 0.14, 0.225), 0x2f7de0, [0, -0.03, 0]);
mesh(carton, new THREE.ConeGeometry(0.16, 0.12, 4), 0xf7f9ff, [0, 0.26, 0], { rot: [0, Math.PI / 4, 0] });
mesh(kitchen, new THREE.CylinderGeometry(0.27, 0.16, 0.18, 32, 1, true), 0, [0.55, 1.06, 0.5], { mat: new THREE.MeshToonMaterial({ color: 0xe8505b, gradientMap: ramp, side: THREE.DoubleSide }) });
for (let i = 0; i < 26; i++) mesh(kitchen, ball(0.026), 0xe9a93c, [0.55 + Math.cos(i * 2.4) * 0.17 * (i / 26), 1.1 + (i % 3) * 0.012, 0.5 + Math.sin(i * 2.4) * 0.17 * (i / 26)]);
apple(kitchen, -0.85, 0.97, 0.75); bottle(kitchen, 1.2, 0.97, 0.4);
const milk = new THREE.Group(); kitchen.add(milk);
const milkMat = new THREE.MeshPhongMaterial({ color: 0xffffff, emissive: 0x777777, shininess: 90 });
const pourPath = new THREE.CatmullRomCurve3([V(0.3, 1.6, 0.47), V(0.46, 1.54, 0.48), V(0.53, 1.36, 0.49), V(0.55, 1.1, 0.5)]);
const stream = mesh(milk, new THREE.TubeGeometry(pourPath, 60, 0.038, 14), 0, [0, 0, 0], { mat: milkMat });
const splash = [[0.42, 1.22, 0.58, 0.03], [0.68, 1.24, 0.44, 0.028], [0.72, 1.14, 0.6, 0.02], [0.4, 1.15, 0.4, 0.018], [0.62, 1.34, 0.55, 0.016]]
  .map(([x, y, z, r]) => mesh(milk, ball(r), 0, [x, y, z], { mat: milkMat }));

// --- set 3: mum mid-sneeze --------------------------------------------------
const living = room(0x8fc7b4);
const mum = person({ top: 0xd9508a, legs: 0x3b3160, mood: 'sneeze', hair: 0x6a3416, logo: false,
  armL: [[-0.55, 1.05, 0.2], [-0.36, 1.3, 0.42]], armR: [[0.6, 1.25, -0.1], [0.82, 1.55, 0.05]] });
mum.position.set(-0.2, 0, 0); mum.rotation.y = 0.45;
mum.userData.head.rotation.x = 0.28; living.add(mum);
const spray = new THREE.Group(); living.add(spray);
for (let i = 0; i < 90; i++) { // frozen cone of droplets
  const d = 0.12 + ((i * 37) % 90) / 90 * 1.25, a = i * 2.39963, r = d * 0.34 * Math.sqrt(((i * 17) % 23) / 23);
  drop(spray, [0.08 + d * 0.72 + Math.cos(a) * r * 0.4, 1.66 - d * 0.22 + Math.sin(a) * r, 0.42 + d * 0.45], 0.012 + ((i * 7) % 5) * 0.004);
}
mesh(living, box(2.2, 0.55, 0.85), 0xc4563f, [-1.9, 0.33, -1.7], { ink: 0.015 });
mesh(living, box(2.2, 0.75, 0.25), 0xc4563f, [-1.9, 0.9, -2.05], { ink: 0.015 });

// --- set 4: floating dog ----------------------------------------------------
const hall = room(0xa9a3e6);
const pup = dog(); pup.position.set(0, 1.05, 0.3); pup.rotation.set(0, -0.25, 0.18); hall.add(pup);
mesh(hall, cyl(1.0, 1.0, 0.015), 0x7a5a9a, [0, 0.01, 0.2]);
mesh(hall, cyl(0.26, 0.19, 0.13), 0x2f7de0, [1.3, 0.07, 0.7], { ink: 0.012 });
mesh(hall, ball(0.13), 0xd4f04a, [-1.2, 0.55, 0.6], { ink: 0.01 });

// --- set 5: bird stuck in the sky -------------------------------------------
const out = baseScene(0x74c4ff, { hemi: 1.8, sun: 1.6, sunPos: [4, 8, 5] });
floor(out, 0x7fbf5f, 120);
[[-9, 3.2, -16, 0xd9695a], [-5.6, 4.6, -18, 0x5f7fc0], [5.8, 3.8, -17, 0xe0a050], [9.4, 5.2, -19, 0x9a6fb8]].forEach(([x, h, z, c]) => {
  mesh(out, box(3, h, 2), c, [x, h / 2, z], { ink: 0.04 });
  for (let i = -1; i <= 1; i++) for (let y = 0.8; y < h - 0.5; y += 0.95) mesh(out, box(0.45, 0.5, 0.05), 0xfff1b8, [x + i * 0.85, y, z + 1.02]);
});
for (const [x, y, z, k] of [[-5, 6.4, -13, 1], [6.5, 7.6, -15, 1.3], [1, 8.5, -20, 1]])
  for (const [dx, dy, r] of [[0, 0, 0.8], [0.8, -0.15, 0.55], [-0.8, -0.2, 0.5]]) mesh(out, ball(r * k), 0, [x + dx * k, y + dy * k, z], { mat: new THREE.MeshBasicMaterial({ color: 0xffffff }) });
const bird = new THREE.Group(); bird.position.set(0, 4, -2); bird.rotation.set(0.1, -0.5, 0.12); out.add(bird);
mesh(bird, ball(0.42), 0xe8463c, [0, 0, 0], { scale: [1.35, 1, 1], ink: 0.025 });
mesh(bird, ball(0.3), 0xe8463c, [0.55, 0.25, 0], { ink: 0.025 });
mesh(bird, new THREE.ConeGeometry(0.12, 0.3, 20), 0xffb520, [0.92, 0.2, 0], { rot: [0, 0, -Math.PI / 2], ink: 0.012 });
for (const s of [-1, 1]) {
  mesh(bird, ball(0.11), 0xf6f1df, [0.66, 0.34, s * 0.268], { scale: [1, 1.15, 0.25] });
  mesh(bird, ball(0.055), 0x111111, [0.69, 0.34, s * 0.29], { scale: [1, 1.1, 0.2] });
  mesh(bird, ball(0.5), 0xb8302c, [-0.12, 0.48, s * 0.5], { scale: [0.62, 0.12, 1.25], rot: [-s * 0.75, 0, 0], ink: 0.012 });
}
for (const s of [-1, 0, 1]) limb(bird, V(-0.5, 0, 0), V(-1.0, 0.05 + s * 0.14, s * 0.12), 0.055, 0xb8302c);
const feather = [[-1.5, 0.5, 0.2], [-1.9, -0.1, -0.1], [-1.25, -0.5, 0.35]];
feather.forEach(([x, y, z], i) => mesh(bird, ball(0.14), 0xe8463c, [x, y, z], { scale: [1.3, 0.25, 0.5], rot: [0, 0, i], ink: 0.008 }));

// --- shots ------------------------------------------------------------------
function look(from, to, k, at, at2 = at, fov = 38) {
  camera.fov = fov;
  camera.position.copy(V(...from)).lerp(V(...to), k);
  camera.lookAt(V(...at).lerp(V(...at2), k));
  camera.updateProjectionMatrix();
}

const SHOTS = [
  { end: 2.55, scene: dark, frame: (k) => { stock.visible = false; look([1.2, 1.25, 4.6], [1.0, 1.0, 3.8], k, [0.1, 0.45, 0]); } },
  { end: 6.5, scene: dark, frame: (k) => { stock.visible = false; reach.position.x = 0.76 + 0.05 * Math.sin(k * 11) * (1 - k * 0.5); look([1.25, 0.72, 2.35], [1.12, 0.6, 1.5], ease(k), [1.05, 0.46, 0.28]); } },
  { end: 13.15, scene: dark, frame: (k) => { stock.visible = true; look([1.0, 1.1, 2.9], [-0.9, 3.0, 7.4], ease(k * 1.15), [0.6, 0.5, 0], [0.2, 0.9, -1], 40); } },
  { end: 13.9, scene: null },
  { end: 17.85, scene: kitchen, frame: (k, t) => {
    const pour = clamp((t - 14.6) / 1.1), stop = 16.72;
    const idx = stream.geometry.index.count;
    stream.geometry.setDrawRange(0, Math.floor(idx * pour / 84) * 84);
    stream.visible = pour > 0;
    splash.forEach((s, i) => { // bounce until time stops, then hang
      const phase = (Math.min(t, stop) * 2.2 + i * 0.27) % 1;
      s.visible = pour >= 1; s.position.y = 1.12 + Math.sin(phase * Math.PI) * 0.22;
    });
    hero.userData.head.userData.mood = t < stop + 0.3 ? 'calm' : 'shock';
    hero.userData.head.rotation.set(0, t < stop ? 0.5 : 0.1, 0);
    hero.userData.head.position.y = 1.79 + (t < stop ? Math.sin(t * 5) * 0.012 : 0);
    if (t < stop) look([0.5, 1.9, 4.3], [0.4, 1.8, 3.9], ease(k * 1.3), [0, 1.45, 0.2]);
    else look([0.75, 1.55, 2.5], [0.68, 1.48, 2.2], ease((t - stop) / 1.1), [0.3, 1.48, 0.4]);
  } },
  { end: 20.36, scene: living, frame: (k) => look([2.6, 1.8, 3.5], [0.9, 1.75, 4.1], ease(k), [0.35, 1.5, 0.2]) },
  { end: 23.4, scene: hall, frame: (k) => look([-1.7, 0.7, 4.0], [1.5, 1.2, 3.7], ease(k), [0, 0.85, 0.2]) },
  { end: 27.6, scene: out, frame: (k) => look([1.5, 1.6, 9.5], [0.7, 3.6, 2.6], ease(k * 1.1), [0, 3.3, -2], [0, 4.05, -2], 42) },
];

// --- HUD and captions ---------------------------------------------------------
const el = (id) => document.getElementById(id);
// [start, end, caption], timed from the voiceover's word timestamps
const CAPTIONS = [
  [0.1, 2.55, 'This is you on <b>day forty-one.</b>'], [2.7, 4.4, "There's <b>water</b> right there."],
  [4.5, 6.5, 'Ten centimetres from your hand.'], [6.6, 8.1, "And you <b>can't reach it.</b>"],
  [8.2, 11.2, "You're surrounded by everything<br>you need to live."], [11.25, 13.0, 'So how did you end up <b>like this?</b>'],
  [13.9, 15.15, "It's <b>eight</b> in the morning."], [15.15, 17.8, "You're pouring milk,<br>and the milk <b>stops.</b>"],
  [17.85, 20.36, 'Your mum is frozen <b>mid-sneeze.</b>'], [20.4, 23.4, 'The dog is hanging<br>half a metre off the floor.'],
  [23.5, 27.2, 'Outside, a bird is stuck in the sky<br><b>like a sticker.</b>'],
];

window.renderAt = (t) => {
  let i = SHOTS.findIndex((s) => t < s.end);
  if (i < 0) i = SHOTS.length - 1;
  const shot = SHOTS[i], start = i ? SHOTS[i - 1].end : 0;
  const k = clamp((t - start) / (shot.end - start));
  if (shot.scene) {
    shot.frame(k, t);
    for (const h of heads) {
      const { face, mood } = h.userData;
      const blink = mood === 'calm' && (t + 0.6) % 2.9 < 0.1;
      face.material.map = faceTexture(blink ? 'blink' : mood);
    }
    renderer.render(shot.scene, camera);
  }
  renderer.domElement.style.opacity = shot.scene ? 1 : 0;
  const frozen = shot.scene === kitchen ? t >= 16.72 : i > 4;
  renderer.domElement.style.filter = frozen ? 'saturate(0.82) brightness(1.02)' : 'none';
  el('card').style.display = shot.scene ? 'none' : 'flex';
  el('card').firstElementChild.style.transform = `scale(${lerp(1.3, 1, ease((t - 13.15) / 0.18))})`;
  const day41 = i < 3;
  el('hud').style.display = shot.scene ? 'block' : 'none';
  el('day').textContent = day41 ? 'DAY 41' : 'DAY 1';
  const hp = day41 ? 5 : 100;
  el('fill').style.width = hp + '%';
  el('fill').style.background = day41 ? '#ff3b4e' : '#4be37a';
  el('pct').textContent = hp + '%';
  el('hp').style.opacity = day41 ? 0.65 + 0.35 * Math.abs(Math.cos(t * 4)) : 1;
  // white flash at the instant time stops
  el('flash').style.opacity = t >= 16.72 && t < 17.1 ? 0.75 * (1 - (t - 16.72) / 0.38) : 0;
  const c = CAPTIONS.find(([a, b]) => t >= a && t < b);
  el('cap').innerHTML = c ? c[2] : '';
  el('cap').style.transform = c ? `scale(${lerp(0.86, 1, ease((t - c[0]) / 0.14))})` : 'none';
};
window.ready = true;
