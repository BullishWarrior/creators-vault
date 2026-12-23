// The whole soundtrack: voice on the clock, music and effects made here, voice always on top.
import { execFileSync } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { SECTIONS, T, DURATION, STOP, RESTART, STOP2, PICKS } from './timeline.mjs';

const SR = 48000, N = Math.ceil(DURATION * SR), dir = path.dirname(fileURLToPath(import.meta.url));
const load = (f) => { const b = execFileSync('ffmpeg', ['-v', 'error', '-i', path.join(dir, 'audio', f + '.mp3'), '-f', 'f32le', '-ac', '1', '-ar', String(SR), '-'], { maxBuffer: 1 << 28 }); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
const bus = () => [new Float32Array(N), new Float32Array(N)];
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647) * 2 - 1;
const hz = (m) => 440 * 2 ** ((m - 69) / 12);

export default async function mix(file) {
  const music = bus(), fx = bus(), voice = new Float32Array(N);
  // play f(seconds) into a bus; `stop` chokes the tail
  const play = (b, at, len, f, gain = 1, pan = 0, stop = Infinity) => {
    const a = Math.max(0, Math.round(at * SR)), e = Math.min(N, Math.round((at + len) * SR), stop * SR), l = gain * Math.sqrt((1 - pan) / 2) * 1.414, r = gain * Math.sqrt((1 + pan) / 2) * 1.414;
    for (let i = a; i < e; i++) { const v = f((i - a) / SR); b[0][i] += v * l; b[1][i] += v * r; }
  };
  const S = Math.sin, P = Math.PI * 2, X = Math.exp;
  const soft = (d, len) => Math.min(1, d / 0.006, Math.max(0, (len - d) / 0.03));
  // instruments
  const pluck = (at, m, g = 0.1, pan = 0, stop) => { const w = P * hz(m); play(music, at, 0.7, (d) => (S(w * d) + 0.45 * S(2 * w * d) * X(-d * 9) + 0.22 * S(3 * w * d) * X(-d * 16)) * X(-d * 7) * soft(d, 0.7), g, pan, stop); };
  const bell = (at, m, g = 0.07, pan = 0, stop) => { const w = P * hz(m); play(music, at, 2.2, (d) => (S(w * d) + 0.3 * S(w * 4.01 * d) * X(-d * 7)) * X(-d * 2.4) * soft(d, 2.2), g, pan, stop); };
  const keys = (at, m, len, g = 0.08, pan = 0, stop) => { const w = P * hz(m); play(music, at, len, (d) => (S(w * d) + 0.35 * S(2 * w * d) * X(-d * 3) + 0.12 * S(3 * w * d) * X(-d * 5)) * X(-d * 1.3) * soft(d, len), g, pan, stop); };
  const bass = (at, m, len, g = 0.16, stop) => { const w = P * hz(m); play(music, at, len, (d) => Math.tanh(1.8 * (S(w * d) + 0.3 * S(2 * w * d))) * X(-d * 2.2) * soft(d, len), g, 0, stop); };
  const pad = (at, len, ms, g = 0.05, stop) => ms.forEach((m, i) => { const w = P * hz(m); play(music, at, len, (d) => (S(w * d + 0.6 * S(d * 0.7 + i)) + 0.5 * S(w * 1.004 * d) + 0.2 * S(2 * w * d)) * Math.min(1, d / 1.2, (len - d) / 1.2), g, (i % 2 ? 1 : -1) * 0.4, stop); });
  const kick = (at, g = 0.3, stop) => play(music, at, 0.3, (d) => S(P * (48 * d + 5 * (1 - X(-d * 28)))) * X(-d * 13), g, 0, stop);
  const hat = (at, g = 0.035, pan = 0.2, stop) => { let p = 0; play(music, at, 0.06, (d) => { const n = rnd(), h = n - p; p = n; return h * X(-d * 70); }, g, pan, stop); };
  const snap = (at, g = 0.09, stop) => { let p = 0; play(music, at, 0.18, (d) => { const n = rnd(), h = n - p * 0.6; p = n; return h * X(-d * 28); }, g, -0.15, stop); };
  // effects
  const whoosh = (at, len = 0.45, g = 0.3) => { let a = 0, b = 0; play(fx, at, len, (d) => { const k = S(Math.PI * d / len), c = 0.03 + 0.25 * k; a += (rnd() - a) * c; b += (a - b) * c; return b * k * k * 3; }, g); };
  const tick = (at, g = 0.2, f = 2200) => play(fx, at, 0.06, (d) => (S(P * f * d) + 0.5 * S(P * f * 1.51 * d)) * X(-d * 95), g);
  const pop = (at, g = 0.2, f = 420) => play(fx, at, 0.16, (d) => S(P * (f * d + 1400 * d * d)) * X(-d * 24), g);
  const thump = (at, g = 0.6, f = 60) => { let a = 0; play(fx, at, 0.6, (d) => { a += (rnd() - a) * 0.08; return (S(P * (f * d + 4 * (1 - X(-d * 25)))) + a * 2 * X(-d * 20)) * X(-d * 7); }, g); };
  const ding = (at, ok = true) => (ok ? [76, 81, 88] : [58, 55]).forEach((m, i) => { const w = P * hz(m); play(fx, at + i * (ok ? 0.07 : 0.16), ok ? 0.8 : 0.35, (d) => (S(w * d) + (ok ? 0.25 : 0.7) * S(w * 2 * d) + (ok ? 0 : 0.4) * S(w * 3 * d)) * X(-d * (ok ? 6 : 9)), ok ? 0.13 : 0.16); });
  const steps = (a, b, gap, g = 0.16) => { for (let t = a; t < b; t += gap) { let l = 0; play(fx, t, 0.1, (d) => { l += (rnd() - l) * 0.12; return (S(P * 95 * d) * 0.7 + l * 2.2) * X(-d * 42); }, g * (1 + 0.2 * rnd())); } };
  const riser = (at, len, g = 0.12) => { let a = 0; play(fx, at, len, (d) => { const k = d / len; a += (rnd() - a) * (0.02 + k * 0.3); return (S(P * (110 * d + 170 * d * d / len)) * 0.4 + a) * k * k; }, g); };
  const sample = (buf, at, from, to, g, fade = 0.05, pan = 0) => play(fx, at, to - from, (d) => (buf[Math.floor((from + d) * SR)] || 0) * Math.min(1, d / 0.01, (to - from - d) / fade), g, pan);
  const milk = load('milk'), crash = load('crash'), city = load('city'), freeze = load('freeze'), clap = load('clap');

  // voice
  for (const s of SECTIONS) { const v = load(s.id); let hold = 0, h = 0; for (let i = 0; i < v.length; i++) { while (h < s.hold.length && i >= s.hold[h][0] * SR) hold += s.hold[h++][1] * SR; const j = Math.round(s.start * SR + i + hold); if (j < N) voice[j] += v[i]; } }

  // --- music: one groove per chapter -------------------------------------------------
  const groove = (a, b, { bpm, chords, g = 1, drums = 1, tune = pluck, stop }) => {
    const q = 60 / bpm, arp = [0, 2, 1, 2, 3, 2, 1, 2];
    for (let i = 0; a + i * q / 2 < b; i++) {
      const t = a + i * q / 2, c = chords[Math.floor(i / 8) % chords.length], u = i % 8, up = [c[0], c[1], c[2], c[0] + 12];
      if (b - t < 0.1) break;
      if (u !== 3 && !(Math.floor(i / 32) % 2 && u === 6)) tune(t, up[arp[u]] + 12, 0.085 * g * (u % 4 ? 0.8 : 1), u % 2 ? 0.35 : -0.35, stop);
      if (u === 0 || u === 3 || u === 6) bass(t, c[0] - 12, q * 0.9, 0.15 * g, stop);
      if (drums) { if (u === 0 || u === 5) kick(t, 0.24 * g * drums, stop); if (u === 4) snap(t, 0.07 * g * drums, stop); hat(t, (u % 2 ? 0.022 : 0.04) * g * drums, 0.25, stop); }
    }
  };
  const Am = [57, 60, 64], F = [53, 57, 60], C = [60, 64, 67], G = [55, 59, 62], Dm = [50, 53, 57], E = [52, 56, 59], Em = [52, 55, 59], Bb = [58, 62, 65];
  const pick = (id) => PICKS[['s2', 's3', 's4', 's5', 's6', 's7', 's8'].indexOf(id)];
  pad(0, 13.3, [33, 45, 52, 56], 0.05); for (let t = 0.4; t < 12.8; t += 1.15) { kick(t, 0.26); kick(t + 0.24, 0.16); }  // heartbeat
  groove(13.9, STOP, { bpm: 118, chords: [C, F], g: 1.15, drums: 0.6, stop: STOP });
  pad(STOP + 0.9, 26.9 - STOP - 0.9, [45, 52, 59, 64], 0.03);
  for (let t = 18.1, i = 0; t < 26.4; t += 0.62, i++) pluck(t, [69, 72, 68, 76][i % 4], 0.05, i % 2 ? 0.4 : -0.4);
  groove(T('s1', 0), T('s1', 17.95), { bpm: 104, chords: [Am, F, Dm, E], drums: 0.7 });
  const chapter = (id, from, choiceAt, o) => { // groove, tension for the choice, then the groove again
    const end = T(id, SECTIONS.find((s) => s.id === id).len);
    groove(T(id, from), T(id, choiceAt), o); tension(T(id, choiceAt), pick(id)); groove(pick(id) + 2.85, end, o.after || o);
  };
  const tension = (a, p) => { pad(a, p + 2.8 - a, [38, 45, 50, 53], 0.035); for (let t = a, i = 0; t < p - 0.05; t += 0.3, i++) bass(t, i % 8 < 4 ? 38 : 41, 0.26, 0.085); };
  chapter('s2', 0, 8.45, { bpm: 108, chords: [Am, G, F, E] });
  chapter('s3', 0.9, 18.1, { bpm: 112, chords: [C, Am, F, G], drums: 0.9 });
  chapter('s4', 0.8, 12.2, { bpm: 84, chords: [Dm, Bb, Am, Dm], drums: 0.5, g: 0.95, tune: bell });
  // the girl: music box, no drums; everything stops when she freezes
  groove(T('s5', 1.4), T('s5', 7.4), { bpm: 112, chords: [C, F, C, G], drums: 0.7 }); pad(T('s5', 7.4), 7.2, [45, 52, 57, 60], 0.045); tension(T('s5', 14.5), pick('s5'));
  groove(T('s5', 24.5), T('s5', 35.9), { bpm: 92, chords: [F, C, Am, G], drums: 0, tune: bell, g: 1.1, stop: T('s5', 35.9) }); pad(T('s5', 24.5), 11.2, [53, 60, 64, 69], 0.03, T('s5', 35.9));
  pad(T('s5', 37.6), 6.7, [45, 52, 56, 59], 0.045);
  groove(T('s6', 1.7), T('s6', 4.45), { bpm: 126, chords: [Am, E], drums: 0.9, stop: T('s6', 4.45) }); pad(T('s6', 5.5), 6.8, [40, 47, 52, 55], 0.045); tension(T('s6', 12.3), pick('s6'));
  groove(pick('s6') + 2.85, T('s6', 28.9), { bpm: 92, chords: [Em, Am], drums: 0.4 });
  const slow = (a, b, chords, g = 1) => { for (let t = a, i = 0; t < b - 0.4; t += 2.4, i++) { const c = chords[i % chords.length]; keys(t, c[0] - 12, 2.4, 0.13 * g); c.forEach((m, j) => keys(t + 0.3 * j, m, 2.2, 0.07 * g, j * 0.3 - 0.3)); keys(t + 1.2, c[2] + 12, 1.6, 0.06 * g, 0.3); keys(t + 1.8, c[1] + 12, 1.4, 0.05 * g, 0.2); } };
  slow(T('s6', 29.0), T('s6', 46), [F, C, G, Am]);
  groove(T('s7', 1.5), T('s7', 8.2), { bpm: 88, chords: [C, F, Am, G], drums: 0.4, tune: bell }); pad(T('s7', 8.2), 5, [45, 52, 57], 0.045); tension(T('s7', 13.1), pick('s7')); slow(pick('s7') + 2.85, T('s7', 24.27) + 0.9, [Am, F, Dm], 1.15);
  pad(T('s8', 0.3), 14.6, [33, 45, 52, 56], 0.05); for (let t = T('s8', 4.9); t < T('s8', 14.7); t += 1.15) { kick(t, 0.24); kick(t + 0.24, 0.15); } tension(T('s8', 14.9), pick('s8'));
  groove(pick('s8') + 2.85, T('s8', 30.9), { bpm: 116, chords: [Am, F, C, G], drums: 0.8 });
  { const a = T('s8', 31.0), b = RESTART; pad(a, b - a, [45, 52, 57, 64], 0.05); for (let t = a, i = 0; t < b - 0.7; i++) { bass(t, 45 + Math.floor(i / 6), 0.25, 0.1); pluck(t, 57 + [0, 3, 7, 12][i % 4] + Math.floor(i / 8), 0.06, i % 2 ? 0.3 : -0.3); t += 0.34 - Math.min(0.16, i * 0.007); } }
  groove(RESTART + 0.9, T('s9', 8.7), { bpm: 128, chords: [C, G, Am, F], g: 1.25, drums: 1.1 });
  pad(T('s9', 8.7), STOP2 - T('s9', 8.7), [38, 45, 50, 56], 0.055, STOP2); for (let t = T('s9', 8.8), i = 0; t < STOP2; t += 0.3, i++) bass(t, 38 + (i > 8 ? 1 : 0), 0.26, 0.1, STOP2);
  const C0 = T('s9', 16.34); pad(STOP2 + 0.8, C0 + 5.6 - STOP2 - 0.8, [33, 40, 46], 0.05);
  groove(C0 + 5.65, DURATION - 1.2, { bpm: 118, chords: [Am, F, C, G], g: 1.15 }); keys(DURATION - 1.15, 57, 1.1, 0.14); keys(DURATION - 1.15, 45, 1.1, 0.2);

  // --- effects on the picture --------------------------------------------------------
  whoosh(2.4); whoosh(6.4); whoosh(10.9, 0.5); thump(13.14, 0.55); tick(13.3); tick(13.55);
  sample(milk, 14.45, 1.0, 1.0 + STOP - 14.45, 3.2, 0.005); for (let t = 13.95; t < STOP - 0.1; t += 0.5) tick(t, 0.07, 2600);
  riser(STOP - 0.45, 0.45, 0.3); sample(freeze, STOP, 0.4, 2.9, 0.75, 0.6); thump(STOP, 0.65, 52);
  steps(17.95, 18.65, 0.24); pop(21.72, 0.25); whoosh(23.2); pop(24.75, 0.14, 700);
  const s1 = (s) => T('s1', s); pop(s1(9.25), 0.16); whoosh(s1(9.5), 0.8, 0.14); whoosh(s1(10.4), 0.8, 0.14); pop(s1(11.4), 0.2); ding(s1(12.35)); thump(s1(16.9), 0.35);
  for (const id of ['s3', 's4', 's5', 's6', 's7', 's8']) { const a = T(id, 0) - 0.4; whoosh(a - 0.1, 0.5, 0.35); thump(T(id, 0.05), 0.5); [0.3, 0.55, 0.8].forEach((d) => tick(T(id, d), 0.12)); }
  const sB = { s2: 13.0, s3: 21.4, s4: 15.65, s5: 17.55, s6: 16.5, s7: 15.85, s8: 17.45 }, sA = { s2: 8.3, s3: 16.2, s4: 11.9, s5: 14.35, s6: 12.05, s7: 12.95, s8: 14.72 };
  for (const [id, b] of Object.entries(sB)) { whoosh(T(id, sA[id]) - 0.15, 0.4, 0.3); pop(T(id, sA[id] + 0.2), 0.22, 360); whoosh(T(id, b) - 0.15, 0.4, 0.3); pop(T(id, b), 0.22, 480);
    const p = pick(id); for (let i = 0; i < 3; i++) { const q = p + i * 0.9333; play(fx, q, 0.35, (d) => (S(P * (i === 2 ? 880 : 660) * d) + 0.3 * S(P * (i === 2 ? 1760 : 1320) * d)) * X(-d * 10), 0.24); for (let j = 1; j < 4; j++) tick(q + j * 0.2333, 0.09); } riser(p + 1.6, 1.2, 0.22); }
  const win = (id, s, ok) => { const t = T(id, s); thump(t + 0.14, 0.5); ding(t + 0.16, ok); };
  win('s2', 18.75, false); win('s2', 20.75, false); win('s2', 26.45); win('s3', 36.45); win('s4', 27.0); win('s5', 38.2); win('s6', 28.0, false); win('s6', 29.05); win('s8', 21.3);
  const at = (id, s, f, ...a) => f(T(id, s), ...a);
  [2.2, 2.55, 2.9].forEach((s) => at('s2', s, thump, 0.22, 140)); at('s2', 6.1, pop, 0.2, 300); at('s2', 23.3, pop, 0.2, 600); at('s2', 30.45, ding); [0, 0.35, 0.7, 1.05, 1.4].forEach((d) => at('s2', 28.1 + d, pop, 0.12, 180));
  [4.9, 5.4, 5.9, 6.4].forEach((s) => at('s3', s, whoosh, 0.22, 0.3)); at('s3', 13.88, pop, 0.3, 900); at('s3', 29.95, thump, 0.5); for (let i = 0; i < 22; i++) at('s3', 30.8 + i * 0.083, tick, 0.07, 1500 + i * 60); at('s3', 32.6, ding); at('s3', 39.3, pop, 0.25, 260); [44, 44.9, 45.8, 46.7].forEach((s) => at('s3', s, tick, 0.14, 520));
  [3.7, 4.3, 4.9].forEach((s) => at('s4', s, thump, 0.12, 180)); steps(T('s4', 27.5), T('s4', 29), 0.3); for (let s = 32.8; s < 35; s += 1.1) { let l = 0; play(fx, T('s4', s), 0.9, (d) => { l += (rnd() - l) * 0.05; return l * S(Math.PI * d / 0.9) * (1 + S(P * 26 * d)) * 1.6; }, 0.35); }
  at('s5', 5.95, pop, 0.25); at('s5', 8.7, thump, 0.4); at('s5', 12.7, thump, 0.5); ding(T('s5', 24.5)); steps(T('s5', 29.9), T('s5', 33.5), 0.39, 0.13); sample(freeze, T('s5', 35.9), 0.4, 2.2, 0.45, 0.5); at('s5', 34.5, pop, 0.12, 300);
  for (let s = 1.5; s < 4; s += 0.42) at('s6', s, thump, 0.13, 150); at('s6', 4.42, whoosh, 0.6, 0.5); at('s6', 5.02, thump, 0.9); at('s6', 5.42, tick, 0.4, 900); at('s6', 5.46, tick, 0.4, 700); whoosh(T('s6', 26.0), 0.4, 0.3); at('s6', 26.45, thump, 0.5); at('s6', 35.5, pop, 0.12);
  steps(T('s7', 1.4), T('s7', 4.3), 0.52, 0.13); sample(freeze, T('s7', 21.35), 0.4, 2.2, 0.45, 0.5); steps(T('s7', 22), T('s7', 24.6), 0.52, 0.13);
  steps(T('s8', 1.4), T('s8', 3.4), 0.52, 0.14); at('s8', 5.15, whoosh, 0.5, 0.4); at('s8', 5.65, thump, 0.85); [23.2, 24.2, 25.3].forEach((s) => at('s8', s, whoosh, 0.7, 0.5)); at('s8', 26.05, ding); at('s8', 31.95, thump, 0.45); at('s8', 33.85, thump, 0.55); riser(RESTART - 1.1, 1.0, 0.4);
  thump(RESTART, 1.0, 45); ding(RESTART + 0.05); whoosh(RESTART, 0.9, 0.6); sample(crash, RESTART + 0.8, 0.5, 3.8, 0.55, 1.0);
  { const len = STOP2 - RESTART - 0.3; sample(city, RESTART + 0.3, 1, 1 + len, 2.6, 0.004); } whoosh(RESTART + 2.0, 1.2, 0.5); pop(RESTART + 1.75, 0.2, 220);
  at('s9', 9.35, pop, 0.25, 260); riser(STOP2 - 0.5, 0.5, 0.35); sample(freeze, STOP2, 0.4, 2.9, 0.85, 0.6); thump(STOP2, 0.8, 48);
  // the slow clap: first loud clap in the recording, once per beat on screen
  let peak = 0; for (let i = 0; i < clap.length; i++) if (Math.abs(clap[i]) > Math.abs(clap[peak])) peak = i; const cp = peak / SR;
  [0.95, 1.95, 2.95, 3.95].forEach((d, i) => sample(clap, C0 + d - 0.02, Math.max(0, cp - 0.02), cp + 0.55, 0.55 + i * 0.09, 0.3, 0.1));
  at('s9', 17.4, pop, 0.25); at('s9', 18.75, tick, 0.4, 1300); at('s9', 19.6, pop, 0.2); at('s9', 20.4, thump, 0.4);

  // --- mix: music dips under the voice -----------------------------------------------
  const pcm = Buffer.alloc(N * 8); let env = 0; const up = 1 - X(-1 / (0.03 * SR)), down = 1 - X(-1 / (0.45 * SR));
  for (let i = 0; i < N; i++) { const l = Math.min(1, Math.abs(voice[Math.min(N - 1, i + 1200)]) * 7); env += (l - env) * (l > env ? up : down); const d = 1 - 0.68 * env, f = 1 - 0.3 * env, fade = Math.min(1, (N - i) / (0.5 * SR)); for (let c = 0; c < 2; c++) pcm.writeFloatLE(Math.tanh((voice[i] * 1.15 + music[c][i] * d * 1.05 + fx[c][i] * f * 0.9) * 0.85) * fade, i * 8 + c * 4); }
  const raw = file + '.f32', src = ['-f', 'f32le', '-ar', String(SR), '-ac', '2', '-i', raw]; fs.writeFileSync(raw, pcm);
  const target = 'loudnorm=I=-14.5:TP=-1.5:LRA=11', { spawnSync } = await import('child_process');
  const m = JSON.parse(spawnSync('ffmpeg', ['-hide_banner', ...src, '-af', target + ':print_format=json', '-f', 'null', '-']).stderr.toString().match(/\{[^{}]*\}\s*$/)[0]);
  execFileSync('ffmpeg', ['-v', 'error', '-y', ...src, '-af', `${target}:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true`, '-ar', String(SR), file]);
  fs.unlinkSync(raw);
  if (process.env.STEMS) for (const [n, b] of [['music', music], ['fx', fx]]) { let e = 0; for (let s = 0; s < DURATION; s += 10) { let q = 0; const a = s * SR, z = Math.min(N, a + 10 * SR); for (let i = a; i < z; i++) q += b[0][i] ** 2; e += 1; console.log(n, s, (10 * Math.log10(q / (z - a) + 1e-9)).toFixed(1)); } }
}
if (process.argv[1] === fileURLToPath(import.meta.url)) await mix(process.argv[2]);
