// 2D artwork: the IFinity character rig, the mum, the dog, the bird and hand-held props.
// Units match the reference art: a character is ~1400 units tall, feet at (0,0), y goes down.
export const INK = '#0a0f22', OUT = 17, CREAM = '#fbf6e4';
const TAU = Math.PI * 2;
const mix = (a, b, k) => a + (b - a) * k;

export const TOPS = {
  blue: { sleeve: ['#19c4ff', '#00a3e6'], body: ['#12b0ee', '#0072ad'], pocket: '#0069a3', line: '#045585', rim: '#58b4de', streak: '#a8ecff', stripe: '#19b8ee' },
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

function mouth(g, kind, x, y, talk = 0) {
  g.save(); g.translate(x, y); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = CREAM; g.lineWidth = 11;
  const curve = (w, d) => { g.beginPath(); g.moveTo(-w, 0); g.quadraticCurveTo(0, d, w, 0); g.stroke(); };
  if (kind === 'smile') curve(58, 48);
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
  const f = typeof p.face === 'string' ? FACES[p.face] : p.face, [lx, ly] = p.look || [0, 0];
  if (p.hair) { // bun behind the head
    oval(g, -30, -300, 92, 84); inked(g, grad(g, -380, -220, ['#9a5226', '#5f2c14'])); streak(g, [[-80, -318], [-52, -348], [-20, -354]], 9, '#d58a4d');
  }
  oval(g, 0, 0, 222, 232); inked(g, (() => { const r = g.createRadialGradient(-50, -90, 30, 0, 0, 250); r.addColorStop(0, '#20284a'); r.addColorStop(0.55, '#131a36'); r.addColorStop(1, '#080c1e'); return r; })());
  g.save(); oval(g, 0, 0, 222, 232); g.clip();
  g.globalAlpha = 0.5; g.fillStyle = '#6a7190'; poly(g, [[-140, -152], [-112, -166], [-62, -164], [-44, -150], [-74, -138], [-128, -138]]); g.fill();
  g.globalAlpha = 1;
  { const l = g.createRadialGradient(-70 + lx * 30, -80, 120, 0, 0, 262); l.addColorStop(0, 'rgba(90,120,190,.20)'); l.addColorStop(0.5, 'rgba(40,60,120,.05)'); l.addColorStop(1, 'rgba(0,0,8,.5)'); g.fillStyle = l; g.fillRect(-240, -240, 480, 480);
    g.beginPath(); g.ellipse(0, 0, 212, 222, 0, -0.1, 1.25); g.lineWidth = 12; g.strokeStyle = 'rgba(96,130,200,.28)'; g.stroke(); } // bounce light
  g.restore();
  if (p.hair) {
    g.save(); oval(g, 0, 0, 224, 234); g.clip(); g.beginPath(); g.moveTo(-260, -60); g.quadraticCurveTo(-190, -190, -20, -168); g.quadraticCurveTo(150, -160, 250, -50); g.lineTo(250, -260); g.lineTo(-250, -260); g.closePath(); inked(g, grad(g, -240, -80, ['#9a5226', '#6d3418']), 8); g.restore();
    streak(g, [[-150, -160], [-90, -200], [-20, -212]], 9, '#d58a4d');
    oval(g, 0, 0, 222, 232); g.lineWidth = OUT; g.strokeStyle = INK; g.stroke();
  } else { g.beginPath(); g.ellipse(0, 0, 204, 214, 0, Math.PI * 0.86, Math.PI * 1.66); g.lineWidth = 9; g.lineCap = 'round'; g.strokeStyle = top.rim; g.stroke(); }
  // features slide across the head to fake a turn
  const X = lx * 46, Y = ly * 34;
  for (const s of [-1, 1]) {
    const far = 1 - Math.max(0, s * lx) * 0.16, x = s * 85 * (1 - Math.abs(lx) * 0.06) + X, y = -14 + Y, rx = 63 * f.eye[0] * far, ry = 68 * f.eye[1];
    if (f.shut || p.blink > 0.6) {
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
  if (p.sweat) { // drip on the temple
    const y = -40 + p.sweat * 90; g.beginPath(); g.moveTo(-178, y - 38); g.quadraticCurveTo(-146, y + 8, -178, y + 18); g.quadraticCurveTo(-210, y + 8, -178, y - 38); inked(g, '#7fdcff', 7);
  }
}

/* pose: { face, look, blink, dart, sweat, hair, tilt, bob, lean, headOff:[x,y], hands:[L,R], feet:[L,R], logo }
   a hand is { at:[x,y], rot, shape, bend, front, held(g) } */
export function actor(g, p) {
  const top = TOPS[p.top || 'blue'], bob = p.bob || 0, lean = p.lean || 0;
  const feet = p.feet || [[-68, 0], [68, 0]];
  for (const i of [0, 1]) {
    const s = i ? 1 : -1, ft = feet[i], reachY = Math.hypot(ft[0] - s * 66, ft[1] - 78 + 600 - bob), half = reachY > 500 ? reachY / 2 + 0.02 : 261,
      leg = ik([s * 66, -600 + bob], [ft[0], ft[1] - 78], half, half, p.kneeSide?.[i] ?? -s);
    tube(g, leg, 104, grad(g, -600, 0, ['#2c3a5c', '#17305c']));
    const l = off(leg, 14); streak(g, [along(l[0], l[1], 0.22), l[1], along(l[1], l[2], 0.8)], 6, '#7f9cc4', 0.75);
    g.save(); g.translate(ft[0], ft[1]); g.rotate(ft[2] || 0);
    g.beginPath(); g.moveTo(-58, -102); g.lineTo(54, -102); g.quadraticCurveTo(62, -58, 80 + (s > 0 ? 6 : -8), -34); g.quadraticCurveTo(86, -4, 66, -2); g.lineTo(-68, -2); g.quadraticCurveTo(-86, -4, -80, -34); g.quadraticCurveTo(-64, -58, -58, -102); inked(g, '#16204a', 13);
    g.beginPath(); g.roundRect(-72, -25, 146, 21, 9); g.fillStyle = '#f6f8fb'; g.fill();
    streak(g, [[-32, -76], [30, -76]], 9, top.stripe); g.restore();
  }
  g.save(); g.translate(0, -590 + bob); g.rotate(lean); g.translate(0, 590);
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
  if (p.top !== 'mum') {
    poly(g, [[-104, -776], [104, -776], [126, -632], [-126, -632]]); g.closePath(); g.lineJoin = 'round'; g.lineWidth = 9; g.strokeStyle = top.line; g.stroke(); g.fillStyle = top.pocket; g.fill();
  } else { g.fillStyle = '#f6ead0'; g.globalAlpha = 0.95; for (const [x, y] of [[-90, -860], [0, -820], [96, -870], [-50, -730], [60, -720], [-118, -690], [120, -760]]) { oval(g, x, y, 13, 13); g.fill(); } g.globalAlpha = 1; }
  streak(g, [[-200, -612], [200, -612]], 7, top.line, 0.8);
  streak(g, [[-138, -930], [-140, -860], [-134, -760]], 7, top.streak, 0.65);
  if (p.top !== 'mum') {
    streak(g, [[-52, -930], [-62, -858]], 9, '#eefaff'); streak(g, [[52, -930], [64, -866]], 9, '#eefaff');
    g.lineWidth = 15; g.strokeStyle = CREAM; for (const s of [-1, 1]) { oval(g, s * 21, -846, 21, 25); g.stroke(); }
  }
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
