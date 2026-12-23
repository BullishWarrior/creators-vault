// Writes the sound bed: room tone, a ticking kitchen clock, milk pouring, and everything cutting out when time stops.
const fs = require('fs');
module.exports = (file, dur, STOP) => {
  const SR = 48000, n = Math.round(dur * SR), out = new Float32Array(n);
  const noise = () => Math.random() * 2 - 1, env = (t, a, b, f) => Math.max(0, Math.min(1, (t - a) / f, (b - t) / f));
  let lp = 0, lp2 = 0;
  const ticks = [13.2, 13.36, 13.52, 13.68]; for (let t = 13.95; t < STOP - 0.1; t += 0.5) ticks.push(t);
  const steps = [18.0, 18.24, 18.48];
  for (let i = 0; i < n; i++) {
    const t = i / SR; let v = 0; lp += (noise() - lp) * 0.012; lp2 += (noise() - lp2) * 0.22;
    const pad = (fs_, a) => fs_.reduce((s, f, j) => s + Math.sin(2 * Math.PI * f * t + Math.sin(t * 0.7 + j)) / fs_.length, 0) * a;
    v += pad([55, 82.4, 110, 130.8], 0.085) * env(t, 0, 13.1, 0.8);                                   // uneasy drone
    v += (pad([261.6, 329.6, 392, 493.9], 0.03) + lp * 0.35) * env(t, 13.85, STOP + 0.004, 0.004 + (t < 15 ? 0.3 : 0)); // warm morning
    v += lp2 * 0.16 * env(t, 14.55, STOP + 0.004, 0.004 + (t < 15 ? 0.12 : 0)) * (0.8 + 0.2 * Math.sin(t * 60)); // milk
    v += (pad([65.4, 98, 155.6], 0.06)) * env(t, STOP + 0.7, dur, 0.9);                              // hush after
    for (const k of ticks) { const d = t - k; if (d >= 0 && d < 0.05) v += Math.sin(2 * Math.PI * (k < 13.9 ? 1900 : 2600) * d) * Math.exp(-d * 110) * 0.22; }
    for (const k of steps) { const d = t - k; if (d >= 0 && d < 0.09) v += (Math.sin(2 * Math.PI * 95 * d) + lp * 3) * Math.exp(-d * 45) * 0.28; }
    let d = t - STOP; if (d >= 0 && d < 1.6) v += Math.sin(2 * Math.PI * (78 * d - 14 * d * d)) * Math.exp(-d * 3.2) * 0.62 + Math.sin(2 * Math.PI * 1318 * d) * Math.exp(-d * 5) * 0.05;
    if (d > -0.35 && d < 0) v += lp2 * 0.5 * ((d + 0.35) / 0.35) ** 3;                                // whoosh into the stop
    d = t - 21.72; if (d >= 0 && d < 0.2) v += Math.sin(2 * Math.PI * (420 * d + 900 * d * d)) * Math.exp(-d * 22) * 0.22; // boop
    for (const [k, len] of [[2.5, 0.25], [6.6, 0.9], [23.45, 0.4]]) { d = t - k; if (d >= 0 && d < len) v += lp * 1.1 * Math.sin(Math.PI * d / len); }
    out[i] = Math.tanh(v);
  }
  const b = Buffer.alloc(44 + n * 2); b.write('RIFF', 0); b.writeUInt32LE(36 + n * 2, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(1, 22); b.writeUInt32LE(SR, 24); b.writeUInt32LE(SR * 2, 28); b.writeUInt16LE(2, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, out[i])) * 32767), 44 + i * 2);
  fs.writeFileSync(file, b);
};
