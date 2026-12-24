// 2D artwork: the IFinity character rig, the mum, the dog, the bird and hand-held props.
// Units match the reference art: a character is ~1400 units tall, feet at (0,0), y goes down.
export const INK = '#0a0f22', OUT = 17, CREAM = '#fbf6e4';
const TAU = Math.PI * 2;
const mix = (a, b, k) => a + (b - a) * k;

export const TOPS = {
  blue: { sleeve: ['#19c4ff', '#00a3e6'], body: ['#12b0ee', '#0072ad'], pocket: '#0069a3', line: '#045585', rim: '#58b4de', streak: '#a8ecff', stripe: '#19b8ee' },
  gold: { sleeve: ['#e6b75c', '#b98232'], body: ['#d9a548', '#86541f'], pocket: '#8a5a22', line: '#6a4218', rim: '#d8bd8a', streak: '#ffe9b8', stripe: '#e6b75c' },
  purple: { sleeve: ['#a58ae8', '#7a58c4'], body: ['#9678dc', '#54379a'], pocket: '#553a98', line: '#3f2a78', rim: '#b3a2e0', streak: '#dccfff', stripe: '#a58ae8' },
  teal: { sleeve: ['#8fb8a8', '#5f8a80'], body: ['#7fa89a', '#3f5f62'], pocket: '#3f5c60', line: '#2d484c', rim: '#a8c8c0', streak: '#d8f0e6', stripe: '#8fb8a8' },
  green: { sleeve: ['#5fc27a', '#33904f'], body: ['#4fb06a', '#226039'], pocket: '#246038', line: '#184a2a', rim: '#9ad8ac', streak: '#c8f5d2', stripe: '#5fc27a' },
  red: { sleeve: ['#ff3a55', '#cf1838'], body: ['#ee2444', '#8c0f2c'], pocket: '#940f2e', line: '#6d0a22', rim: '#e87a8c', streak: '#ffa9b5', stripe: '#ff3a55' },
  doc: { sleeve: ['#ffffff', '#d3deea'], body: ['#fbfdff', '#b9c8da'], pocket: '#c6d3e2', line: '#8296ae', rim: '#a9d4dc', streak: '#ffffff', stripe: '#35c0c8' },
  girl: { sleeve: ['#ffd84a', '#eda92a'], body: ['#ffcd3a', '#d9822a'], pocket: '#d57c28', line: '#a85a1c', rim: '#f0d08a', streak: '#fff3b8', stripe: '#ff6fa0' },
  mum: { sleeve: ['#f0699b', '#cf3f7c'], body: ['#e4578d', '#7c3a86'], pocket: '#74357c', line: '#5b2868', rim: '#c98fb8', streak: '#ffc9dd', stripe: '#e4578d' },
};

// brow: [height, inner tilt], eye: [width, height], pupil size, upper lid 0-1, mouth
export const FACES = {
  happy: { brow: [0, 12], eye: [1, 1], pupil: 1, lid: 0, mouth: 'smile' },
  calm: { brow: [4, 6], eye: [1, 1], pupil: 1, lid: 0, mouth: 'flat' },
  worried: { brow: [-8, 34], eye: [1.06, 1.08], pupil: 0.92, lid: 0, mouth: 'small' },
  shock: { brow: [-44, 26], eye: [1.2, 1.24], pupil: 0.62, lid: 0, mouth: 'open' },
  curious: { brow: [-16, 6], eye: [1.05, 1.08], pupil: 1.05, lid: 0, mouth: 'oh' },
  weak: { brow: [24, 38], eye: [1, 0.98], pupil: 0.95, lid: 0.46, mouth: 'frown' },
  strain: { brow: [34, -22], eye: [1, 0.9], pupil: 0.9, lid: 0.3, mouth: 'teeth' },
  grin: { brow: [-22, 4], eye: [1.04, 1.06], pupil: 1.08, lid: 0, mouth: 'grin' },
  sad: { brow: [2, 40], eye: [1, 1], pupil: 1, lid: 0.16, mouth: 'frown' },
  cry: { brow: [6, 44], eye: [1.05, 1.02], pupil: 1.1, lid: 0.08, mouth: 'wail' },
  tired: { brow: [18, 22], eye: [1, 0.96], pupil: 0.86, lid: 0.42, mouth: 'flat' },
  wired: { brow: [-20, 10], eye: [1.16, 1.2], pupil: 0.5, lid: 0, mouth: 'flat' },
  dry: { brow: [6, 34], eye: [1, 1], pupil: 0.95, lid: 0.22, mouth: 'tongue' },
  sly: { brow: [30, -18], eye: [1, 0.92], pupil: 0.95, lid: 0.3, mouth: 'smirk' },
  sleep: { brow: [14, 10], eye: [1, 1], pupil: 1, lid: 1, mouth: 'oh', closed: true },
  ouch: { brow: [30, 30], eye: [1, 1], pupil: 1, lid: 0, mouth: 'wail', shut: true },
  sneeze: { brow: [30, -26], eye: [1, 1], pupil: 1, lid: 0, mouth: 'sneeze', shut: true },
};
export function blendFace(a, b, k) {
  const A = FACES[a], B = FACES[b];
  return { brow: [mix(A.brow[0], B.brow[0], k), mix(A.brow[1], B.brow[1], k)], eye: [mix(A.eye[0], B.eye[0], k), mix(A.eye[1], B.eye[1], k)],
    pupil: mix(A.pupil, B.pupil, k), lid: mix(A.lid, B.lid, k), mouth: k < 0.5 ? A.mouth : B.mouth, shut: k < 0.5 ? A.shut : B.shut };
}

const grad = (g, y0, y1, [a, b], x0 = 0, x1 = 0) => { const l = g.createLinearGradient(x0, y0, x1, y1); l.addColorStop(0, a); l.addColorStop(1, b); return l; };
const oval = (g, x, y, rx, ry, rot = 0) => { g.beginPath(); g.ellipse(x, y, Math.max(rx, 0.1), Math.max(ry, 0.1), rot, 0, TAU); };
const poly = (g, pts) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); };
function inked(g, fill, w = OUT) { g.lineWidth = w * 2; g.strokeStyle = INK; g.lineJoin = g.lineCap = 'round'; g.stroke(); g.fillStyle = fill; g.fill(); }
function streak(g, pts, w, color, alpha = 1) {
  g.save(); g.globalAlpha *= alpha; g.lineCap = g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = color; poly(g, pts); g.stroke(); g.restore();
}

// two-bone IK; bend = +1/-1 picks the elbow side
function ik(a, b, l1, l2, bend) {
  let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1;
  const r = Math.min(d, (l1 + l2) * 0.999);
  const c = [a[0] + (dx / d) * r, a[1] + (dy / d) * r];
  const h = (l1 * l1 - l2 * l2 + r * r) / (2 * r), o = Math.sqrt(Math.max(0, l1 * l1 - h * h)) * bend;
  return [a, [a[0] + (dx / d) * h - (dy / d) * o, a[1] + (dy / d) * h + (dx / d) * o], c];
}
function tube(g, pts, w, fill) {
  g.lineCap = 'round'; g.lineJoin = 'round';
  poly(g, pts); g.strokeStyle = INK; g.lineWidth = w + OUT * 2; g.stroke();
  poly(g, pts); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
  // rounded shading: narrower dark band on the far side of the limb
  if (pts.length === 3) { const d = pts[2][1] > pts[0][1] ? -1 : 1; g.save(); g.lineCap = 'round'; g.globalAlpha *= 0.24; g.strokeStyle = '#050a2a'; g.lineWidth = w * 0.3; poly(g, off(pts, d * w * 0.35)); g.stroke(); g.restore(); }
}
const off = (pts, d) => { // offset a 3 point polyline sideways
  const n = (p, q) => { const x = q[0] - p[0], y = q[1] - p[1], l = Math.hypot(x, y) || 1; return [-y / l, x / l]; };
  const a = n(pts[0], pts[1]), c = n(pts[1], pts[2]), b = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2];
  return [a, b, c].map((v, i) => [pts[i][0] + v[0] * d, pts[i][1] + v[1] * d]);
};
const along = (p, q, k) => [mix(p[0], q[0], k), mix(p[1], q[1], k)];

export function hand(g, x, y, rot, shape, flip = 1, spread = 1) {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(flip, 1);
  const skin = grad(g, -90, 70, ['#2f3857', '#1a2140']);
  if (shape === 'fist') {
    oval(g, 0, 16, 50, 58); inked(g, skin);
    g.lineWidth = 6; g.strokeStyle = '#0d1430';
    g.beginPath(); g.arc(-2, 14, 24, 0.4, 2.4); g.stroke(); g.beginPath(); g.moveTo(22, -6); g.quadraticCurveTo(30, 14, 18, 32); g.stroke();
  } else {
    // fingers point toward -y
    const f = shape === 'point' ? [[-30, -34, -34, -158], [-4, -34, -2, -52], [18, -30, 22, -44], [36, -18, 42, -30]]
      : [[-34, -26, -34 - 26 * spread, -112], [-12, -40, -12 - 8 * spread, -140], [14, -40, 14 + 10 * spread, -138], [36, -26, 36 + 26 * spread, -108]];
    const thumb = shape === 'point' ? [[-40, 16], [-30, -14]] : [[-38, 22], [-92, -26]];
    const all = [...f.map(([a, b, c, d]) => [[a, b], [c, d]]), thumb];
    g.lineCap = 'round';
    all.forEach((p) => { poly(g, p); g.strokeStyle = INK; g.lineWidth = 34 + OUT * 2; g.stroke(); });
    oval(g, 0, 6, 54, 58); inked(g, skin);
    all.forEach((p) => { poly(g, p); g.strokeStyle = skin; g.lineWidth = 34; g.stroke(); });
    oval(g, 0, 6, 53, 57); g.fillStyle = skin; g.fill();
    streak(g, shape === 'point' ? [[-30, -60], [-33, -134]] : [[-4, -52], [-9, -118]], 5, '#5d6b94', 0.8); if (shape !== 'point') streak(g, [[20, -52], [25, -112]], 5, '#5d6b94', 0.8);
    g.lineWidth = 6; g.strokeStyle = '#0d1430'; g.beginPath(); g.arc(-8, 10, 28, -0.4, 1.5); g.stroke();
  }
  g.restore();
}

export function mouth(g, kind, x, y, talk = 0) {
  g.save(); g.translate(x, y); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = CREAM; g.lineWidth = 11;
  const curve = (w, d) => { g.beginPath(); g.moveTo(-w, 0); g.quadraticCurveTo(0, d, w, 0); g.stroke(); };
  if (kind === 'smile') curve(58, 48);
  else if (kind === 'smirk') { g.rotate(-0.12); curve(50, 34); }
  else if (kind === 'grin') { g.beginPath(); g.moveTo(-66, -14); g.quadraticCurveTo(0, 6, 66, -14); g.quadraticCurveTo(58, 62, 0, 64); g.quadraticCurveTo(-58, 62, -66, -14); g.closePath(); g.fillStyle = '#04060f'; g.fill(); g.save(); g.clip(); oval(g, 0, 62, 44, 26); g.fillStyle = '#ef6b86'; g.fill(); g.fillStyle = CREAM; g.fillRect(-70, -20, 140, 28); g.restore(); g.beginPath(); g.moveTo(-66, -14); g.quadraticCurveTo(0, 6, 66, -14); g.quadraticCurveTo(58, 62, 0, 64); g.quadraticCurveTo(-58, 62, -66, -14); g.closePath(); g.lineWidth = 8; g.stroke(); }
  else if (kind === 'wail') { g.beginPath(); g.moveTo(-54, 44); g.quadraticCurveTo(-46, -26, 0, -26); g.quadraticCurveTo(46, -26, 54, 44); g.quadraticCurveTo(0, 26, -54, 44); g.closePath(); g.fillStyle = '#04060f'; g.fill(); g.save(); g.clip(); oval(g, 0, 40, 36, 22); g.fillStyle = '#ef6b86'; g.fill(); g.restore(); g.beginPath(); g.moveTo(-54, 44); g.quadraticCurveTo(-46, -26, 0, -26); g.quadraticCurveTo(46, -26, 54, 44); g.quadraticCurveTo(0, 26, -54, 44); g.closePath(); g.lineWidth = 8; g.stroke(); }
  else if (kind === 'tongue') { curve(44, 4); g.beginPath(); g.moveTo(2, 4); g.quadraticCurveTo(0, 62, 24, 64); g.quadraticCurveTo(46, 60, 40, 4); g.closePath(); g.fillStyle = '#ef6b86'; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke(); streak(g, [[21, 8], [22, 40]], 5, '#b9405c'); }
  else if (kind === 'flat') curve(36, 8);
  else if (kind === 'frown') { g.translate(0, 14); curve(46, -34); }
  else if (kind === 'small') { oval(g, 0, 4, 28, 13); g.fillStyle = '#ef6b86'; g.fill(); }
  else if (kind === 'oh') { oval(g, 0, 6, 20, 24); g.fillStyle = '#04060f'; g.fill(); g.lineWidth = 8; g.stroke(); }
  else if (kind === 'teeth') { g.beginPath(); g.roundRect(-52, -16, 104, 38, 18); g.fillStyle = CREAM; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; for (const i of [-26, 0, 26]) { g.beginPath(); g.moveTo(i, -14); g.lineTo(i, 20); g.stroke(); } g.beginPath(); g.moveTo(-50, 3); g.lineTo(50, 3); g.stroke(); }
  else { // open shout
    const w = kind === 'sneeze' ? 62 : 50, h = kind === 'sneeze' ? 56 : 66;
    oval(g, 0, 16, w, h); g.fillStyle = '#04060f'; g.fill(); g.save(); g.clip();
    oval(g, 0, 16 + h * 0.8, w * 0.8, h * 0.52); g.fillStyle = '#ef6b86'; g.fill();
    g.fillStyle = CREAM; g.fillRect(-w, 16 - h, w * 2, h * 0.36); g.restore();
    oval(g, 0, 16, w, h); g.lineWidth = 8; g.stroke();
  }
  g.restore();
}

export function head(g, p, top) {
  const f = typeof p.face === 'string' ? FACES[p.face] : p.face || FACES.calm, turn = (p.yaw || 0) * 0.55, ly = p.look?.[1] || 0, lx = Math.max(-1.15, Math.min(1.15, (p.look?.[0] || 0) + turn));
  const hc = { bob: ['#3f5f9a', '#1c2c58', '#8fb0e8'], pig: ['#e08a3a', '#9a4c1a', '#ffc98a'], black: ['#4a4358', '#241f33', '#8d84a8'], blonde: ['#f0cc6a', '#b98a34', '#fff0b8'] }[p.hair] || ['#9a5226', '#5f2c14', '#d58a4d'];
  if (p.hood) { g.beginPath(); g.moveTo(-262, 150); g.bezierCurveTo(-310, -120, -190, -250, 0, -352); g.bezierCurveTo(190, -250, 310, -120, 262, 150); g.quadraticCurveTo(0, 330, -262, 150); g.closePath(); inked(g, grad(g, -340, 220, top.body)); streak(g, [[-222, -80], [-178, -180], [-90, -262]], 10, top.streak, 0.7); }
  else if (p.hair === 'pig') { for (const s of [-1, 1]) { g.save(); g.translate(s * 226, -70); g.rotate(s * -0.35); oval(g, s * 26, 66, 62, 118); inked(g, grad(g, -50, 180, hc)); oval(g, 0, -40, 34, 30); inked(g, '#ff6fa0', 11); g.restore(); } }
  else if (p.hair === 'bob') { g.beginPath(); g.moveTo(-250, 190); g.bezierCurveTo(-300, -60, -230, -292, 0, -290); g.bezierCurveTo(230, -292, 300, -60, 250, 190); g.quadraticCurveTo(190, 226, 150, 190); g.lineTo(-150, 190); g.quadraticCurveTo(-190, 226, -250, 190); g.closePath(); inked(g, grad(g, -290, 200, hc)); streak(g, [[-250, 60], [-246, -60], [-206, -170]], 10, hc[2], 0.7); }
  else if (p.hair && p.hair !== 'black') { // bun behind the head
    oval(g, -30, -300, 92, 84); inked(g, grad(g, -380, -220, hc)); streak(g, [[-80, -318], [-52, -348], [-20, -354]], 9, hc[2]);
  }
  oval(g, 0, 0, 222, 232); inked(g, (() => { const r = g.createRadialGradient(-50, -90, 30, 0, 0, 250); r.addColorStop(0, '#20284a'); r.addColorStop(0.55, '#131a36'); r.addColorStop(1, '#080c1e'); return r; })());
  g.save(); oval(g, 0, 0, 222, 232); g.clip();
  g.globalAlpha = 0.5; g.fillStyle = '#6a7190'; poly(g, [[-140, -152], [-112, -166], [-62, -164], [-44, -150], [-74, -138], [-128, -138]]); g.fill();
  g.globalAlpha = 1;
  { const l = g.createRadialGradient(-70 + lx * 30, -80, 120, 0, 0, 262); l.addColorStop(0, 'rgba(90,120,190,.20)'); l.addColorStop(0.5, 'rgba(40,60,120,.05)'); l.addColorStop(1, 'rgba(0,0,8,.5)'); g.fillStyle = l; g.fillRect(-240, -240, 480, 480);
    g.beginPath(); g.ellipse(0, 0, 212, 222, 0, -0.1, 1.25); g.lineWidth = 12; g.strokeStyle = 'rgba(96,130,200,.28)'; g.stroke(); } // bounce light
  g.restore();
  if (p.hair) {
    g.save(); oval(g, 0, 0, 224, 234); g.clip(); g.beginPath(); g.moveTo(-260, -60); g.quadraticCurveTo(-190, -190, -20, -168); g.quadraticCurveTo(150, -160, 250, -50); g.lineTo(250, -260); g.lineTo(-250, -260); g.closePath(); inked(g, grad(g, -240, -80, hc), 8); g.restore();
    streak(g, [[-150, -160], [-90, -200], [-20, -212]], 9, hc[2]);
    oval(g, 0, 0, 222, 232); g.lineWidth = OUT; g.strokeStyle = INK; g.stroke();
  } else if (!p.hood) { g.beginPath(); g.ellipse(0, 0, 204, 214, 0, Math.PI * 0.86, Math.PI * 1.66); g.lineWidth = 9; g.lineCap = 'round'; g.strokeStyle = top.rim; g.stroke(); }
  // features slide across the head to fake a turn
  const X = lx * 46, Y = ly * 34;
  for (const s of [-1, 1]) {
    const far = 1 - Math.max(0, s * lx) * 0.16, x = s * 85 * (1 - Math.abs(lx) * 0.06) + X, y = -14 + Y, rx = 63 * f.eye[0] * far, ry = 68 * f.eye[1];
    if (p.bags || f.lid > 0.35 && !f.closed) { g.beginPath(); g.ellipse(x, y + ry * 0.55, rx * 0.95, ry * 0.72, 0, 0.12, Math.PI - 0.12); g.lineWidth = 15; g.lineCap = 'round'; g.strokeStyle = 'rgba(134,92,170,.55)'; g.stroke(); }
    if (f.shut || f.closed || p.blink > 0.6) {
      g.lineCap = g.lineJoin = 'round'; g.strokeStyle = CREAM; g.lineWidth = 12;
      if (f.shut) poly(g, [[x + s * 42, y - 34], [x - s * 40, y], [x + s * 42, y + 34]]); else { g.beginPath(); g.moveTo(x - 50, y); g.quadraticCurveTo(x, y + 14, x + 50, y); }
      g.stroke();
    } else {
      const e = g.createRadialGradient(x - 8, y - 10, 10, x, y, ry); e.addColorStop(0, '#fffdf2'); e.addColorStop(0.8, '#f9f3dc'); e.addColorStop(1, '#ddd3b6');
      oval(g, x, y, rx, ry); g.fillStyle = e; g.fill(); g.save(); g.clip();
      const px = x + lx * 24 + (p.dart || 0) * 20, py = y + 4 + ly * 26;
      oval(g, px, py, 25 * f.pupil * far, 37 * f.pupil); g.fillStyle = '#0b0e1c'; g.fill();
      oval(g, px - 8 * f.pupil, py - 16 * f.pupil, 9 * f.pupil, 11 * f.pupil); g.fillStyle = '#fff'; g.fill();
      const lid = Math.max(f.lid, p.blink || 0);
      if (lid > 0) { g.fillStyle = '#1a2242'; g.fillRect(x - 90, y - ry - 6, 180, ry * 2 * lid + 6); g.fillStyle = INK; g.fillRect(x - 90, y - ry + ry * 2 * lid - 2, 180, 11); }
      g.restore();
    }
    const by = -112 + f.brow[0] + Y * 1.1, bx = s * 94 + X;
    streak(g, [[bx + s * 50, by + f.brow[1] * 0.35], [bx - s * 50, by - f.brow[1] * 0.65]], 14, CREAM);
  }
  mouth(g, f.mouth, X * 1.15, 104 + Y);
  if (p.specs) { g.lineWidth = 13; g.strokeStyle = '#35c0c8'; for (const s of [-1, 1]) { g.beginPath(); g.roundRect(s * 85 * (1 - Math.abs(lx) * 0.06) + X - 78, -88 + Y, 156, 146, 52); g.stroke(); } g.beginPath(); g.moveTo(X - 12, -30 + Y); g.quadraticCurveTo(X, -40 + Y, X + 12, -30 + Y); g.stroke(); }
  if (p.tears) for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const u = (p.tears + i / 3) % 1; droplet(g, s * (112 + u * 34) + X, 50 + u * 120, 15 + (i % 2) * 5); }
  if (p.sweat) { // drip on the temple
    const y = -40 + p.sweat * 90; g.beginPath(); g.moveTo(-178, y - 38); g.quadraticCurveTo(-146, y + 8, -178, y + 18); g.quadraticCurveTo(-210, y + 8, -178, y - 38); inked(g, '#7fdcff', 7);
  }
}

/* pose: { face, look, blink, dart, sweat, hair, tilt, bob, lean, headOff:[x,y], hands:[L,R], feet:[L,R], logo }
   a hand is { at:[x,y], rot, shape, bend, front, held(g) } */
export function actor(g, p) {
  const top = TOPS[p.top || 'blue'], bob = p.bob || 0, drop = p.drop || 0, lean = p.lean || 0;
  if (p.sq) g.scale(1 - p.sq * 0.5, 1 + p.sq);
  const feet = p.feet || [[-68, 0], [68, 0]];
  for (const i of [0, 1]) {
    const s = i ? 1 : -1, ft = feet[i], reachY = Math.hypot(ft[0] - s * 66, ft[1] - 78 + 600 - bob - drop), half = reachY > 500 ? reachY / 2 + 0.02 : 261,
      leg = ik([s * 66, -600 + bob + drop], [ft[0], ft[1] - 78], half, half, p.kneeSide?.[i] ?? -s);
    tube(g, leg, 104, grad(g, -600, 0, ['#2c3a5c', '#17305c']));
    const l = off(leg, 14); streak(g, [along(l[0], l[1], 0.22), l[1], along(l[1], l[2], 0.8)], 6, '#7f9cc4', 0.75);
    if (p.splint === i) { const a = along(leg[1], leg[2], -0.12), b = along(leg[1], leg[2], 1.02), nx = -(b[1] - a[1]), ny = b[0] - a[0], n = Math.hypot(nx, ny) || 1;
      for (const k of [-46, 46]) tube(g, [[a[0] + nx / n * k, a[1] + ny / n * k], [b[0] + nx / n * k, b[1] + ny / n * k]], 26, '#c98a4c');
      for (const u of [0.15, 0.42, 0.7]) { const c = along(a, b, u); streak(g, [[c[0] + nx / n * 62, c[1] + ny / n * 62], [c[0] - nx / n * 62, c[1] - ny / n * 62]], 44, INK); streak(g, [[c[0] + nx / n * 60, c[1] + ny / n * 60], [c[0] - nx / n * 60, c[1] - ny / n * 60]], 28, '#f6f1e2'); } }
    g.save(); g.translate(ft[0], ft[1]); g.rotate(ft[2] || 0);
    g.beginPath(); g.moveTo(-58, -102); g.lineTo(54, -102); g.quadraticCurveTo(62, -58, 80 + (s > 0 ? 6 : -8), -34); g.quadraticCurveTo(86, -4, 66, -2); g.lineTo(-68, -2); g.quadraticCurveTo(-86, -4, -80, -34); g.quadraticCurveTo(-64, -58, -58, -102); inked(g, '#16204a', 13);
    g.beginPath(); g.roundRect(-72, -25, 146, 21, 9); g.fillStyle = '#f6f8fb'; g.fill();
    streak(g, [[-32, -76], [30, -76]], 9, top.stripe); g.restore();
  }
  g.save(); g.translate(0, -590 + bob + drop); g.rotate(lean); g.translate(0, 590);
  const arm = (i) => {
    const s = i ? 1 : -1, h = p.hands?.[i] || { at: [s * 218, -604] };
    const a = ik([s * 160, -978], h.at, 192 * (h.len || 1), 190 * (h.len || 1), h.bend ?? -s);
    tube(g, a, 78, grad(g, -980, -600, top.sleeve));
    const l = off(a, -s * 12); streak(g, [along(l[0], l[1], 0.35), l[1], along(l[1], l[2], 0.62)], 8, top.streak, 0.9);
    const e = a[2], d = Math.atan2(e[1] - a[1][1], e[0] - a[1][0]);
    if (h.held && !h.heldFront) { g.save(); g.translate(e[0], e[1]); h.held(g); g.restore(); }
    hand(g, e[0] + Math.cos(d) * 34, e[1] + Math.sin(d) * 34, h.rot ?? (h.shape && h.shape !== 'fist' ? d + Math.PI / 2 : d - Math.PI / 2), h.shape || 'fist', s, h.spread);
    if (h.held && h.heldFront) { g.save(); g.translate(e[0], e[1]); h.held(g); g.restore(); }
  };
  for (const i of [0, 1]) if (!p.hands?.[i]?.front) arm(i);
  // hoodie body; yaw (-1..1) turns the character
  const yaw = p.yaw || 0; g.save(); g.scale(1 - Math.abs(yaw) * 0.12, 1);
  g.beginPath(); g.moveTo(-150, -1040); g.lineTo(150, -1040); g.quadraticCurveTo(192, -1016, 184, -930); g.quadraticCurveTo(172, -780, 172, -632); g.quadraticCurveTo(170, -584, 128, -582); g.lineTo(-128, -582); g.quadraticCurveTo(-170, -584, -172, -632); g.quadraticCurveTo(-172, -780, -184, -930); g.quadraticCurveTo(-192, -1016, -150, -1040); g.closePath();
  inked(g, grad(g, -980, -600, top.body));
  g.save(); g.clip(); // shaded side turning away
  { const l = g.createLinearGradient(-180, 0, 180, 0); l.addColorStop(0, 'rgba(255,255,255,.10)'); l.addColorStop(0.35, 'rgba(255,255,255,0)'); l.addColorStop(0.7, 'rgba(4,10,44,0)'); l.addColorStop(1, 'rgba(4,10,44,.34)'); g.fillStyle = l; g.fillRect(-200, -1050, 400, 480);
    const n = g.createRadialGradient(0, -1040, 60, 0, -1010, 230); n.addColorStop(0, 'rgba(3,8,34,.55)'); n.addColorStop(1, 'rgba(3,8,34,0)'); g.fillStyle = n; g.fillRect(-200, -1050, 400, 330); } // head casts onto the chest
  if (yaw) { const k = -Math.sign(yaw) * 190, l = g.createLinearGradient(k, 0, k * 0.1, 0); l.addColorStop(0, `rgba(6,14,48,${0.5 * Math.abs(yaw)})`); l.addColorStop(1, 'rgba(6,14,48,0)'); g.fillStyle = l; g.fillRect(-200, -1050, 400, 480); }
  g.translate(yaw * 44, 0);
  if (p.top === 'doc') { // open coat over a teal shirt, stethoscope, badge
    poly(g, [[-52, -1050], [52, -1050], [34, -580], [-34, -580]]); g.closePath(); g.fillStyle = '#35a8b0'; g.fill(); g.lineWidth = 9; g.strokeStyle = top.line; g.stroke();
    for (const s of [-1, 1]) { poly(g, [[s * 34, -1010], [s * 96, -950], [s * 40, -870]]); g.closePath(); g.fillStyle = '#e4ecf4'; g.fill(); g.lineWidth = 7; g.stroke(); g.beginPath(); g.roundRect(s * 100 - 44, -720, 88, 84, 10); g.fillStyle = top.pocket; g.fill(); g.stroke(); }
    g.beginPath(); g.moveTo(-66, -1000); g.quadraticCurveTo(-74, -860, 0, -838); g.quadraticCurveTo(74, -860, 66, -1000); g.lineWidth = 13; g.strokeStyle = '#1d2c44'; g.stroke(); oval(g, 0, -816, 25, 25); inked(g, '#c8d3de', 8);
    g.fillStyle = '#e63a4a'; g.fillRect(88, -866, 42, 14); g.fillRect(102, -880, 14, 42);
  } else if (p.top !== 'mum') {
    poly(g, [[-104, -776], [104, -776], [126, -632], [-126, -632]]); g.closePath(); g.lineJoin = 'round'; g.lineWidth = 9; g.strokeStyle = top.line; g.stroke(); g.fillStyle = top.pocket; g.fill();
  } else { g.fillStyle = '#f6ead0'; g.globalAlpha = 0.95; for (const [x, y] of [[-90, -860], [0, -820], [96, -870], [-50, -730], [60, -720], [-118, -690], [120, -760]]) { oval(g, x, y, 13, 13); g.fill(); } g.globalAlpha = 1; }
  streak(g, [[-200, -612], [200, -612]], 7, top.line, 0.8);
  streak(g, [[-138, -930], [-140, -860], [-134, -760]], 7, top.streak, 0.65);
  if (p.top !== 'mum' && p.top !== 'doc') {
    streak(g, [[-52, -930], [-62, -858]], 9, '#eefaff'); streak(g, [[52, -930], [64, -866]], 9, '#eefaff');
    if (p.top && p.top !== 'blue') { g.restore(); g.save(); } else { g.lineWidth = 15; g.strokeStyle = CREAM; for (const s of [-1, 1]) { oval(g, s * 21, -846, 21, 25); g.stroke(); } }
  }
  if (p.note) { g.save(); g.translate(0, -790); g.rotate(-0.07); g.fillStyle = '#ffe45c'; g.strokeStyle = INK; g.lineWidth = 9; g.beginPath(); g.rect(-104, -66, 208, 132); g.fill(); g.stroke(); g.fillStyle = INK; g.font = '78px Comic'; g.textAlign = 'center'; g.fillText(p.note, 0, 32); g.restore(); }
  g.restore(); g.restore();
  const [hx, hy] = p.headOff || [0, 0];
  poly(g, [[-62 + hx * 0.4, -960 + hy * 0.4], [62 + hx * 0.4, -960 + hy * 0.4], [44, -914], [-44, -914]]); g.closePath(); g.fillStyle = INK; g.fill();
  g.save(); g.translate(hx, -1160 + hy + bob * 0.4); g.rotate((p.tilt || 0) - lean * 0.6); head(g, p, top); g.restore();
  for (const i of [0, 1]) if (p.hands?.[i]?.front) arm(i);
  g.restore();
}

// --- props --------------------------------------------------------------------
const WATER = ['#7fe3ff', '#1c9fe0'];
export function droplet(g, x, y, r, rot = 0) {
  g.save(); g.translate(x, y); g.rotate(rot); oval(g, 0, 0, r, r * 1.22); inked(g, grad(g, -r, r, WATER), Math.max(3, r * 0.22)); oval(g, -r * 0.3, -r * 0.42, r * 0.24, r * 0.3); g.fillStyle = '#fff'; g.fill(); g.restore();
}
export function carton(g) { // held at its middle, spout to the right
  g.save(); g.rotate(1.98); g.translate(0, -14);
  g.beginPath(); g.moveTo(-62, 120); g.lineTo(62, 120); g.lineTo(62, -84); g.lineTo(34, -146); g.lineTo(-34, -146); g.lineTo(-62, -84); g.closePath(); inked(g, grad(g, 0, 0, ['#ffffff', '#cfdcec'], -62, 62));
  g.fillStyle = '#1b6fd0'; g.fillRect(-62, -28, 124, 92); g.fillStyle = '#f6fbff'; oval(g, 0, 18, 32, 32); g.fill(); streak(g, [[-12, 18], [12, 18]], 9, '#1b6fd0'); streak(g, [[0, 6], [0, 30]], 9, '#1b6fd0');
  streak(g, [[-60, -84], [60, -84]], 6, '#93a8c4'); streak(g, [[-46, 100], [-46, -70]], 7, '#ffffff', 0.9); g.restore();
}
export function milkStream(g, from, to, k, wob) { // k 0-1 how far the stream has fallen
  if (k <= 0) return;
  const n = 26, L = [], R = [];
  for (let i = 0; i <= n * k; i++) {
    const u = i / n, x = mix(from[0], to[0], 1 - (1 - u) ** 2.2), y = mix(from[1], to[1], u ** 1.45), w = mix(27, 17, u) + Math.sin(u * 13 - wob) * 3;
    L.push([x - w, y]); R.unshift([x + w, y + 4]);
  }
  poly(g, [...L, ...R]); g.closePath(); inked(g, grad(g, 0, 0, ['#ffffff', '#d3dfee'], from[0], to[0] + 30), 12);
  streak(g, L.slice(3, Math.max(4, L.length - 2)).map(([x, y]) => [x + 13, y]), 6, '#ffffff');
}
export function bowl(g, milk, bits) {
  oval(g, 0, 0, 158, 40); inked(g, '#8d1f2a', 14);
  if (milk > 0) { oval(g, 0, 8, 134 * milk, 26 * milk); g.fillStyle = '#eef3fa'; g.fill(); }
  bits.forEach(([x, y, r]) => { g.beginPath(); g.arc(x, y, r, 0, TAU); g.lineWidth = 11; g.strokeStyle = '#7d4514'; g.stroke(); g.lineWidth = 7; g.strokeStyle = '#efa93d'; g.stroke(); });
  g.beginPath(); g.moveTo(-158, 0); g.bezierCurveTo(-150, 112, -84, 140, -62, 142); g.lineTo(62, 142); g.bezierCurveTo(84, 140, 150, 112, 158, 0); g.bezierCurveTo(120, 50, -120, 50, -158, 0); inked(g, grad(g, 0, 140, ['#f2564e', '#a9242e']), 14);
  streak(g, [[-124, 56], [-104, 92], [-80, 114]], 9, '#ffb3a4'); streak(g, [[-20, 84], [92, 72]], 11, '#ffe2b8', 0.9);
}
// tipped glass with water hanging out of it; origin at the glass middle
export function glass(g, shimmer = 0) {
  g.save();
  // the frozen pour
  g.beginPath(); g.moveTo(-86, -52); g.bezierCurveTo(-190, -96, -268, -40, -276, 66); g.bezierCurveTo(-280, 118, -262, 150, -250, 170); g.bezierCurveTo(-226, 150, -222, 112, -224, 74); g.bezierCurveTo(-220, 18, -172, 4, -96, 18); g.closePath(); inked(g, grad(g, -80, 170, WATER), 11);
  streak(g, [[-118, -44], [-180, -40], [-232, 0], [-250, 60]], 9, '#e9fcff', 0.95); streak(g, [[-250, 92], [-248, 122]], 8, '#e9fcff', 0.8);
  g.rotate(-1.15);
  const wall = () => { g.beginPath(); g.moveTo(-92, -128); g.lineTo(-70, 118); g.quadraticCurveTo(0, 142, 70, 118); g.lineTo(92, -128); };
  wall(); g.closePath(); g.fillStyle = 'rgba(190,236,250,.28)'; g.fill();
  g.save(); wall(); g.closePath(); g.clip(); // water stays level with the world, not the glass
  g.rotate(1.15); g.beginPath(); g.moveTo(-150, -60); g.quadraticCurveTo(-60, -34 + shimmer * 3, 180, -40); g.lineTo(220, 220); g.lineTo(-220, 220); g.closePath(); g.fillStyle = grad(g, -50, 120, WATER); g.fill();
  streak(g, [[-150, -58], [-60, -38], [180, -40]], 8, '#d9f8ff'); g.restore();
  wall(); g.lineWidth = 14; g.lineJoin = g.lineCap = 'round'; g.strokeStyle = INK; g.stroke();
  oval(g, 0, -128, 92, 25); g.lineWidth = 14; g.stroke(); g.lineWidth = 5; g.strokeStyle = '#e6fbff'; g.stroke();
  streak(g, [[-62, -88], [-48, 78]], 10, '#ffffff', 0.85); streak(g, [[60, -80], [56, -20]], 7, '#ffffff', 0.6);
  g.restore();
  [[-252, 214, 25], [-292, 262, 16], [-226, 284, 12], [-262, 330, 19], [-316, 196, 9], [-206, 226, 8], [-284, 388, 8]].forEach(([x, y, r]) => droplet(g, x, y, r));
}
export function sneezeSpray(g, k) { // k 0-1 burst size, origin at the mouth, heading right
  for (let i = 0; i < 85; i++) {
    const h = (n) => { const v = Math.sin(i * 127.1 + n * 311.7) * 43758.5453; return v - Math.floor(v); };
    const u = 0.12 + Math.sqrt(h(1)) * 0.88, a = (h(2) + h(3) - 0.95) * 0.62, d = u * 560 * k;
    droplet(g, Math.cos(a) * d, Math.sin(a) * d + 18, (6 + h(4) ** 2 * 17) * (1.05 - u * 0.25), a + Math.PI / 2);
  }
}

export function dog(g) { // caught mid-leap, facing right; origin at the body centre
  const fur = ['#eaa04f', '#a45a24'], dark = ['#8a4620', '#54270f'];
  const leg = (pts, back) => { tube(g, pts, 58, grad(g, 0, 170, back ? ['#b86a2c', '#7d3f18'] : fur)); const e = pts[2]; oval(g, e[0], e[1], 37, 30, 0.2); inked(g, '#ffe8c4', 13); };
  // tail
  tube(g, [[-218, -20], [-290, -92], [-276, -186]], 40, grad(g, -190, 0, fur)); oval(g, -274, -196, 24, 28); g.fillStyle = '#ffe8c4'; g.fill();
  leg([[-150, 60], [-252, 100], [-338, 152]], true); leg([[130, 60], [232, 84], [318, 40]], true);
  g.beginPath(); g.moveTo(-232, -10); g.bezierCurveTo(-226, -112, -60, -118, 60, -122); g.bezierCurveTo(190, -124, 226, -40, 206, 30); g.bezierCurveTo(186, 108, 20, 96, -110, 100); g.bezierCurveTo(-210, 102, -236, 60, -232, -10); inked(g, grad(g, -120, 100, fur));
  g.save(); g.clip(); oval(g, 40, 104, 190, 50); g.fillStyle = '#ffdfae'; g.fill(); oval(g, -96, -84, 78, 52, -0.2); g.fillStyle = '#8a4620'; g.fill(); g.restore();
  streak(g, [[-20, -96], [60, -100], [120, -90]], 9, '#ffd59b', 0.9);
  leg([[-170, 50], [-226, 146], [-296, 226]]); leg([[150, 50], [222, 126], [318, 142]]);
  // head
  g.save(); g.translate(236, -134); g.rotate(-0.08);
  for (const s of [-1, 1]) { g.save(); g.translate(s * 96 - 6, -86); g.rotate(s * 0.75 - 0.25); oval(g, 0, -62, 44, 98); inked(g, grad(g, -150, 20, dark), 15); streak(g, [[-16, -120], [-20, -70]], 8, '#b87342'); g.restore(); }
  oval(g, 0, 0, 142, 132); inked(g, grad(g, -130, 130, fur));
  g.save(); oval(g, 0, 0, 142, 132); g.clip(); g.beginPath(); g.ellipse(12, -90, 34, 120, 0.05, 0, TAU); g.fillStyle = '#ffe8c4'; g.fill(); g.restore();
  g.beginPath(); g.ellipse(0, 0, 122, 112, 0, Math.PI * 1.02, Math.PI * 1.36); g.lineWidth = 9; g.lineCap = 'round'; g.strokeStyle = '#ffd59b'; g.stroke();
  g.beginPath(); g.moveTo(28, 78); g.quadraticCurveTo(20, 158, 60, 164); g.quadraticCurveTo(98, 156, 84, 78); inked(g, '#ef6b86', 11); streak(g, [[56, 96], [59, 136]], 6, '#b9405c');
  oval(g, 44, 46, 82, 58); inked(g, '#ffe8c4', 11);
  oval(g, 62, 14, 32, 23); g.fillStyle = INK; g.fill(); oval(g, 52, 7, 9, 6); g.fillStyle = '#7d86a8'; g.fill();
  g.lineWidth = 9; g.strokeStyle = INK; g.beginPath(); g.moveTo(60, 38); g.lineTo(58, 58); g.moveTo(0, 62); g.quadraticCurveTo(36, 90, 58, 58); g.quadraticCurveTo(86, 86, 108, 54); g.stroke();
  for (const [x, w] of [[-34, 38], [66, 34]]) { oval(g, x, -42, w, 43); g.fillStyle = CREAM; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); oval(g, x + 9, -36, 17, 24); g.fillStyle = '#0b0e1c'; g.fill(); oval(g, x + 4, -46, 6, 8); g.fillStyle = '#fff'; g.fill(); }
  g.restore();
  g.save(); g.translate(140, -28); g.rotate(0.35); g.beginPath(); g.roundRect(-14, -52, 30, 122, 14); inked(g, '#19a7e8', 11); oval(g, 6, 84, 21, 21); inked(g, '#f3c33c', 9); g.restore();
}

export function bird(g) { // wings up, facing right
  const body = ['#ff7a54', '#c4283a'], wing = ['#e8483f', '#8e1b3a'];
  const w = (sx, rot, fill) => { g.save(); g.rotate(rot); g.scale(sx, 1); g.beginPath(); g.moveTo(-40, 10); g.bezierCurveTo(-96, -90, -120, -196, -92, -304); g.quadraticCurveTo(-58, -262, -44, -254); g.quadraticCurveTo(-32, -300, 4, -322); g.quadraticCurveTo(12, -262, 26, -244); g.quadraticCurveTo(48, -270, 76, -274); g.bezierCurveTo(84, -170, 78, -60, 48, 14); g.closePath(); inked(g, fill); streak(g, [[-52, -230], [-44, -120], [-20, -40]], 8, '#ffb59a', 0.8); streak(g, [[14, -220], [22, -120], [18, -50]], 8, '#ffb59a', 0.6); g.restore(); };
  w(0.8, 0.52, grad(g, -300, 0, ['#b8323c', '#701532']));
  poly(g, [[-120, 20], [-292, -18], [-262, 24], [-306, 50], [-256, 74], [-272, 116], [-110, 80]]); g.closePath(); inked(g, grad(g, -20, 110, wing));
  g.beginPath(); g.moveTo(-152, 36); g.bezierCurveTo(-140, -60, -10, -100, 70, -120); g.bezierCurveTo(200, -150, 236, -20, 196, 60); g.bezierCurveTo(150, 146, -120, 150, -152, 36); inked(g, grad(g, -120, 130, body));
  g.save(); g.clip(); oval(g, 60, 108, 150, 72); g.fillStyle = '#ffd9a8'; g.fill(); g.restore();
  streak(g, [[10, -80], [70, -102], [124, -100]], 9, '#ffc4ab');
  g.beginPath(); g.moveTo(208, -52); g.lineTo(298, -16); g.lineTo(204, 10); g.closePath(); inked(g, grad(g, -50, 10, ['#ffcf4a', '#e8902a']), 13); streak(g, [[212, -20], [272, -16]], 6, '#8a4a10');
  oval(g, 140, -48, 40, 44); g.fillStyle = CREAM; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); oval(g, 151, -44, 17, 25); g.fillStyle = '#0b0e1c'; g.fill(); oval(g, 145, -55, 6, 8); g.fillStyle = '#fff'; g.fill();
  streak(g, [[106, -116], [160, -112]], 12, INK);
  w(1, -0.18, grad(g, -300, 0, wing));
}
export function feather(g, k = 1) { g.scale(k, k); g.beginPath(); g.moveTo(-60, 0); g.quadraticCurveTo(0, -40, 66, -8); g.quadraticCurveTo(10, 34, -60, 0); inked(g, grad(g, -30, 20, ['#ff7a54', '#b3243a']), 9); streak(g, [[-50, 0], [44, -6]], 5, '#ffc4ab'); }

// --- props for the full story -----------------------------------------------------
export function waterBottle(g, fill = 1, k = 1) { // origin at the middle, cap up
  g.save(); g.scale(k, k);
  g.beginPath(); g.moveTo(-50, 128); g.lineTo(-50, -52); g.quadraticCurveTo(-48, -96, -22, -112); g.lineTo(-22, -134); g.lineTo(22, -134); g.lineTo(22, -112); g.quadraticCurveTo(48, -96, 50, -52); g.lineTo(50, 128); g.quadraticCurveTo(0, 144, -50, 128); g.closePath(); inked(g, '#cfeffa', 12);
  g.save(); g.clip(); g.fillStyle = grad(g, -90, 130, WATER); g.fillRect(-60, 140 - 235 * fill, 120, 240); g.fillStyle = '#f2fbff'; g.fillRect(-60, -28, 120, 82); g.fillStyle = '#1b86c8'; g.fillRect(-60, -28, 120, 10); g.fillRect(-60, 44, 120, 10); g.restore();
  droplet(g, 0, 14, 16); g.beginPath(); g.roundRect(-29, -164, 58, 34, 8); inked(g, '#ff7a3a', 9); streak(g, [[-34, -50], [-34, 108]], 9, '#ffffff', 0.85); g.restore();
}
export function tin(g, k = 1) {
  g.save(); g.scale(k, k); g.beginPath(); g.moveTo(-66, -72); g.lineTo(-66, 72); g.quadraticCurveTo(0, 104, 66, 72); g.lineTo(66, -72); g.closePath(); inked(g, grad(g, 0, 0, ['#e9edf2', '#93a2b4'], -66, 66), 12);
  g.beginPath(); g.moveTo(-66, -46); g.quadraticCurveTo(0, -16, 66, -46); g.lineTo(66, 48); g.quadraticCurveTo(0, 80, -66, 48); g.closePath(); g.fillStyle = '#e2483a'; g.fill(); oval(g, 0, 12, 34, 30); g.fillStyle = '#ffe9b8'; g.fill(); oval(g, 0, 14, 18, 16); g.fillStyle = '#d9822a'; g.fill();
  oval(g, 0, -72, 66, 20); inked(g, '#c8d3de', 10); oval(g, 0, -72, 48, 13); g.lineWidth = 5; g.strokeStyle = '#7f8ea2'; g.stroke(); streak(g, [[-48, -40], [-48, 46]], 8, '#ffffff', 0.7); g.restore();
}
export function apple(g, k = 1, hue = 0) {
  g.save(); g.scale(k, k); streak(g, [[0, -60], [10, -108]], 26, INK); streak(g, [[0, -60], [10, -108]], 11, '#7a4a24');
  g.beginPath(); g.moveTo(0, -62); g.bezierCurveTo(60, -100, 112, -50, 98, 16); g.bezierCurveTo(86, 78, 36, 100, 0, 84); g.bezierCurveTo(-36, 100, -86, 78, -98, 16); g.bezierCurveTo(-112, -50, -60, -100, 0, -62); g.closePath(); inked(g, grad(g, -80, 90, ['#ff5547', '#b3182e']), 13);
  g.beginPath(); g.moveTo(12, -84); g.quadraticCurveTo(46, -134, 94, -112); g.quadraticCurveTo(66, -72, 12, -84); inked(g, '#6cc04a', 9); streak(g, [[-68, -20], [-58, -44], [-40, -56]], 13, '#ffc4ba'); g.restore();
}
export function flame(g, k = 1, w = 0) { // base at the origin
  g.save(); g.scale(k, k);
  const lick = (s, c, o) => { g.beginPath(); g.moveTo(-62 * s, 0); g.bezierCurveTo(-96 * s, -90 * s, -20 * s, -110 * s, -26 * s + w * 10, -214 * s); g.bezierCurveTo(40 * s, -160 * s, 22 * s, -120 * s, 46 * s, -112 * s); g.bezierCurveTo(60 * s, -130 * s, 58 * s, -150 * s, 54 * s + w * 8, -164 * s); g.bezierCurveTo(112 * s, -90 * s, 92 * s, -20 * s, 58 * s, 0); g.closePath(); if (o) inked(g, c, o); else { g.fillStyle = c; g.fill(); } };
  lick(1, grad(g, -200, 0, ['#ff8a2a', '#ff4d1f']), 12); lick(0.68, '#ffc23a'); lick(0.38, '#fff3b8'); g.restore();
}
export function crate(g, n = 6) { // base centre at the origin
  for (let i = 0; i < n; i++) { g.save(); g.translate(-190 + (i % 6) * 76, -216 - (i % 2) * 14); waterBottle(g, 1, 0.98); g.restore(); }
  for (let j = 0; j < 3; j++) { g.beginPath(); g.roundRect(-252, -182 + j * 62, 504, 52, 8); inked(g, grad(g, -180, 0, ['#d9964c', '#9a5c28']), 12); streak(g, [[-226, -166 + j * 62], [60, -166 + j * 62]], 6, '#f3c88a', 0.8); }
  for (const x of [-222, 222]) { g.beginPath(); g.roundRect(x - 27, -192, 54, 196, 8); inked(g, '#b87434', 11); for (const y of [-156, -94, -32]) { oval(g, x, y, 7, 7); g.fillStyle = '#5b3414'; g.fill(); } }
}
export function blanket(g, sag = 0) { // pinned over the window, origin at the middle
  g.beginPath(); g.moveTo(-800, -620); g.quadraticCurveTo(-400, -560, 0, -616); g.quadraticCurveTo(420, -556, 800, -624); g.quadraticCurveTo(770, 0, 812, 590 + sag); for (let i = 0; i < 8; i++) g.quadraticCurveTo(812 - i * 203 - 100, 650 + (i % 2) * 24, 812 - (i + 1) * 203, 594); g.quadraticCurveTo(-770, 0, -800, -620); g.closePath(); inked(g, grad(g, -600, 640, ['#7a5bd0', '#43297f']), 15);
  g.save(); g.clip(); for (let i = -3; i < 4; i++) streak(g, [[i * 230, -640], [i * 230 + 24, 0], [i * 230 - 10, 680]], 62, '#ffffff', 0.09); for (let j = -2; j < 3; j++) streak(g, [[-840, j * 230], [0, j * 230 + 40], [840, j * 230]], 26, '#ffd84a', 0.75);
  for (let i = -3; i < 4; i++) streak(g, [[i * 230 + 110, -600], [i * 230 + 130, 0], [i * 230 + 100, 640]], 26, '#1c1040', 0.28); g.restore();
  for (const x of [-770, 0, 770]) { oval(g, x, -606, 24, 24); inked(g, '#ff5a4a', 9); }
}
export function sun(g) { const r = g.createRadialGradient(0, 0, 60, 0, 0, 420); r.addColorStop(0, 'rgba(255,236,150,.95)'); r.addColorStop(0.35, 'rgba(255,214,90,.55)'); r.addColorStop(1, 'rgba(255,214,90,0)'); g.fillStyle = r; g.fillRect(-430, -430, 860, 860);
  for (let i = 0; i < 12; i++) { g.save(); g.rotate(i * TAU / 12); poly(g, [[-26, -196], [0, -270], [26, -196]]); g.closePath(); inked(g, '#ffb52e', 9); g.restore(); } oval(g, 0, 0, 162, 162); inked(g, grad(g, -160, 160, ['#fff0a0', '#ffc02e']), 13); streak(g, [[-104, -50], [-70, -92], [-24, -114]], 14, '#fffbe0'); }
export function burst(g, n, r0, r1, w, color) { for (let i = 0; i < n; i++) { const a = i * TAU / n; streak(g, [[Math.cos(a) * r0, Math.sin(a) * r0], [Math.cos(a) * r1, Math.sin(a) * r1]], w + 14, INK); streak(g, [[Math.cos(a) * r0, Math.sin(a) * r0], [Math.cos(a) * r1, Math.sin(a) * r1]], w, color); } }
export function puddle(g, k) { g.save(); g.scale(k, k * 0.3); g.beginPath(); for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU, r = 300 + Math.sin(a * 3 + 1) * 40 + Math.sin(a * 5) * 22; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); inked(g, grad(g, -300, 300, WATER), 14); g.restore(); streak(g, [[-150 * k, -30 * k], [-40 * k, -48 * k]], 9, '#e9fcff'); }
export function medBag(g) { g.beginPath(); g.moveTo(-40, -84); g.quadraticCurveTo(0, -140, 40, -84); g.lineWidth = 40; g.strokeStyle = INK; g.stroke(); g.lineWidth = 14; g.strokeStyle = '#8c1a2c'; g.stroke(); g.beginPath(); g.roundRect(-104, -88, 208, 146, 24); inked(g, grad(g, -90, 60, ['#ff4a5c', '#b3182e']), 12); g.fillStyle = '#fff'; g.fillRect(-14, -58, 28, 88); g.fillRect(-44, -28, 88, 28); }
export function rugArt(g, w, h) { // flat rug seen from above
  g.fillStyle = '#f3e3b8'; g.fillRect(0, 0, w, h); g.fillStyle = INK; g.fillRect(w * 0.035, 0, w * 0.93, h); g.fillStyle = '#c8324a'; g.fillRect(w * 0.043, h * 0.02, w * 0.914, h * 0.96);
  g.fillStyle = '#ffd05a'; g.fillRect(w * 0.08, h * 0.1, w * 0.84, h * 0.8); g.fillStyle = '#8c1a3c'; g.fillRect(w * 0.1, h * 0.14, w * 0.8, h * 0.72);
  for (let i = 0; i < 5; i++) { const x = w * (0.2 + i * 0.15); g.save(); g.translate(x, h / 2); g.rotate(Math.PI / 4); const q = h * 0.24; g.fillStyle = '#ffd05a'; g.fillRect(-q / 2 - 9, -q / 2 - 9, q + 18, q + 18); g.fillStyle = ['#1f7f8f', '#e2643a'][i % 2]; g.fillRect(-q / 2, -q / 2, q, q); g.restore(); }
  g.strokeStyle = '#b89a5c'; g.lineWidth = 5; for (let i = 0; i < 40; i++) for (const x of [0, w * 0.965]) { g.beginPath(); g.moveTo(x, h * i / 40); g.lineTo(x + w * 0.035, h * i / 40); g.stroke(); }
}
export { inked, grad, oval, poly, streak, tube, WATER };
