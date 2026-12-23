// 2.5D stage: drawn characters (art.js) standing in Blender-lit 3D sets (sets.py).
// Everything is a pure function of time, so frames can render in any order.
import * as THREE from 'three';
import * as A from './art.js';
export { THREE, A };
export const W = 1920, H = 1080, U = 0.0015; // metres per art unit

export const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
const SS = 2; renderer.setPixelRatio(SS); // supersampled, scaled down by the page
renderer.setSize(W, H); renderer.setScissorTest(true);
document.body.prepend(renderer.domElement);
export const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
export const fx = document.getElementById('fx').getContext('2d');

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const span = (t, a, b) => ease((t - a) / (b - a));
export const back = (x) => { x = clamp(x); return 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2; }; // overshoot
export const lerp = (a, b, k) => a + (b - a) * k;
export const lerp2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const blinkAt = (t, ...times) => Math.max(0, ...times.map((b) => 1 - Math.abs(t - b - 0.07) / 0.07));
export const blinks = (t, seed = 0) => { const p = 2.7 + (seed % 5) * 0.31, u = (t + seed * 1.37) % p; return Math.max(0, 1 - Math.abs(u - 0.09) / 0.08); };

// --- sets --------------------------------------------------------------------
export const sets = {};
export async function loadSet(name, bg, into) {
  const bin = async (part) => new Float32Array(await (await fetch(`sets/${name}.${part}.bin`)).arrayBuffer());
  const s = into || new THREE.Scene(); if (!into) s.background = new THREE.Color(bg);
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
  s.add(new THREE.Mesh(build(await bin('lit'), 8), new THREE.MeshBasicMaterial({ vertexColors: true, lightMap: map, lightMapIntensity: Math.PI * (name === 'closet' ? 4.4 : 2), side: THREE.DoubleSide })));
  s.add(new THREE.Mesh(build(await bin('glow'), 6), new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide })));
  s.pool = new Map(); return (sets[name] = s);
}

// --- drawn sprites in 3D space --------------------------------------------------
const blobTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); r.addColorStop(0, 'rgba(4,8,24,.95)'); r.addColorStop(0.55, 'rgba(4,8,24,.62)'); r.addColorStop(1, 'rgba(4,8,24,0)');
  g.fillStyle = r; g.fillRect(0, 0, 256, 256); return new THREE.CanvasTexture(c);
})();
const quad = new THREE.PlaneGeometry(1, 1);
class Sprite {
  constructor(set) {
    const c = document.createElement('canvas'); c.width = c.height = 8; this.g = c.getContext('2d');
    this.tex = new THREE.CanvasTexture(c); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4; this.tex.generateMipmaps = false; this.tex.minFilter = THREE.LinearFilter;
    this.root = new THREE.Group(); this.mesh = new THREE.Mesh(quad, new THREE.MeshBasicMaterial({ map: this.tex, transparent: true, depthWrite: false }));
    this.root.add(this.mesh); set.add(this.root);
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }));
    this.blob.renderOrder = 5; set.add(this.blob); this.show(false);
  }
  show(v) { this.root.visible = v; this.blob.visible = v; }
}
let cur, shotId = 0, tint = 0xffffff;
export const view = { x: 0, y: 0, w: W, h: H };
export function begin(set, id) { cur = set; shotId = id; tint = 0xffffff; for (const s of set.pool.values()) s.show(false); set.pre?.(); }
export const setTint = (c) => { tint = c; };
export const angleTo = (x, z) => Math.atan2(camera.position.x - x, camera.position.z - z);
// world point -> art coordinates of something standing at x,y,z, along the camera ray
export function artAt(p, x, y, z, scale = 1, yaw = angleTo(x, z)) {
  const n = V(Math.sin(yaw), 0, Math.cos(yaw)), dir = p.clone().sub(camera.position);
  const k = V(x, y, z).sub(camera.position).dot(n) / dir.dot(n), hit = camera.position.clone().addScaledVector(dir, k).sub(V(x, y, z));
  return [hit.dot(V(n.z, 0, -n.x)) / (U * scale), -hit.y / (U * scale)];
}
export function worldOf([ax, ay], x, y, z, scale = 1, yaw = angleTo(x, z)) { return V(x + Math.cos(yaw) * ax * U * scale, y - ay * U * scale, z - Math.sin(yaw) * ax * U * scale); }

// Draws `paint` on a camera-facing card. The canvas only covers what the camera sees, at screen resolution.
export function prop(key, x, y, z, paint, o = {}) {
  const { box = [-400, -400, 400, 400], scale = 1, yaw = angleTo(x, z), shadow, shadowAt, floor = 0.024, order = 10, still } = o;
  let s = cur.pool.get(key); if (!s) cur.pool.set(key, (s = new Sprite(cur)));
  // visible part
  const c = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([a, b]) => artAt(V(a, b, 0.5).unproject(camera), x, y, z, scale, yaw));
  const snap = 40, b = [Math.max(box[0], Math.floor(Math.min(...c.map((p) => p[0])) / snap) * snap), Math.max(box[1], Math.floor(Math.min(...c.map((p) => p[1])) / snap) * snap),
    Math.min(box[2], Math.ceil(Math.max(...c.map((p) => p[0])) / snap) * snap), Math.min(box[3], Math.ceil(Math.max(...c.map((p) => p[1])) / snap) * snap)];
  const dist = V(x, y, z).sub(camera.position).dot(camera.getWorldDirection(V(0, 0, 0)));
  if (dist < 0.1 || b[2] <= b[0] || b[3] <= b[1]) return;
  s.show(true); s.blob.visible = !!shadow; s.mesh.renderOrder = order; s.mesh.material.color.set(tint);
  if (shadow) { s.blob.scale.set(shadow[0], 1, shadow[1]); s.blob.position.set(...(shadowAt || [x, floor, z + 0.02])); }
  s.root.position.set(x, y, z); s.root.rotation.y = yaw;
  const w = b[2] - b[0], h = b[3] - b[1], k = U * scale;
  s.mesh.scale.set(w * k, h * k, 1); s.mesh.position.set((b[0] + w / 2) * k, -(b[1] + h / 2) * k, 0);
  let ppu = (view.h * SS * k) / (2 * Math.tan((camera.fov * Math.PI) / 360) * dist); ppu = Math.max(0.2, Math.ceil(Math.min(ppu * 1.04, 3800 / w, 2300 / h) * 8) / 8);
  const cw = Math.ceil(w * ppu) + 4, ch = Math.ceil(h * ppu) + 4, cv = s.g.canvas;
  const hash = still && [shotId, b, ppu, still].join('|'); if (hash && s.hash === hash) return; s.hash = hash;
  if (cv.width < cw || cv.height < ch || cv.width * cv.height > cw * ch * 2.2) { cv.width = Math.ceil(cw / 64) * 64; cv.height = Math.ceil(ch / 64) * 64; s.tex.dispose(); }
  s.tex.repeat.set((w * ppu) / cv.width, (h * ppu) / cv.height); s.tex.offset.set(2 / cv.width, 1 - (h * ppu + 2) / cv.height);
  const g = s.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height);
  g.setTransform(ppu, 0, 0, ppu, 2 - b[0] * ppu, 2 - b[1] * ppu); g.save(); paint(g); g.restore(); s.tex.needsUpdate = true;
}
/* A standing character. dir = the way the body faces (0 toward +z, + toward +x); as the camera moves round,
   the body and features turn with it, which is what gives the flat card its depth. */
export function person(key, x, z, p, o = {}) {
  const scale = o.scale || 1, y = o.y ?? (cur.ground?.(x, z) || 0), cam = angleTo(x, z), yaw = o.dir === undefined ? p.yaw || 0 : clamp(Math.sin(o.dir - cam) * 1.05, -1, 1);
  const pose = { ...p, yaw: o.still ? Math.round(yaw * 40) / 40 : yaw };
  if (p.reach) { pose.hands = [...(p.hands || [])]; for (const [i, pt, extra] of p.reach) { const at = artAt(pt, x, y, z, scale), k = extra?.k ?? 1, r = i ? 1 : -1, d = Math.hypot(at[0] - r * 160, at[1] + 978);
    pose.hands[i] = { shape: 'fist', bend: r, front: true, ...extra, at: lerp2([r * 218, -604], at, k), len: Math.max(1, d / 378) }; } }
  prop(key, x, y, z, (g) => A.actor(g, pose), { box: o.box || [-1050, -1720, 1050, 60], scale, shadow: o.shadow ?? [0.95 * scale, 0.42 * scale], floor: o.floor ?? y + 0.024, shadowAt: o.shadowAt, order: o.order, still: o.still && `${o.still}${pose.yaw}` });
}
// character lying down, head to the right (side 1) or left (-1); origin at the feet
export function lying(key, x, y, z, side, p, o = {}) {
  prop(key, x, y, z, (g) => { g.translate(0, -186); g.rotate((side * Math.PI) / 2); A.actor(g, p); o.after?.(g); }, { box: side > 0 ? [-300, -720, 2150, 150] : [-2150, -720, 300, 150], yaw: o.yaw ?? 0, still: o.still, order: o.order });
}
export function look(from, to, k, at, at2 = at, fov = 40, t = 0) {
  camera.fov = fov; camera.aspect = view.w / view.h;
  camera.position.copy(V(...from)).lerp(V(...to), k).add(V(Math.sin(t * 0.9) * 0.012, Math.sin(t * 1.3) * 0.008, 0)); // slight handheld drift
  camera.lookAt(V(...at).lerp(V(...at2), k)); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
}
export function mesh(set, w, d, tex, y) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false })); m.position.y = y; m.renderOrder = 3; set.add(m); return m; }
export function canvasTex(w, h, paint) { const c = document.createElement('canvas'); c.width = w; c.height = h; paint(c.getContext('2d')); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export const floorBlob = (set, w, d) => mesh(set, w, d, blobTex, 0.0225);
