// node srt.mjs out.srt : captions from the voice timings
import fs from 'fs';
import { T, DURATION } from './timeline.mjs';
const words = JSON.parse(fs.readFileSync(new URL('./audio/words.json', import.meta.url)));
const s0 = process.env.S0 ? JSON.parse(fs.readFileSync(process.env.S0)) : null; if (s0) words.s0 = s0;
const stamp = (t) => new Date(Math.round(t * 1000)).toISOString().slice(11, 23).replace('.', ',');
const out = [];
for (const id of Object.keys(words).sort()) { let line = []; const flush = () => { if (line.length) out.push([T(id, line[0][1]), T(id, line.at(-1)[1]) + Math.max(0.2, line.at(-1)[2] - line.at(-1)[1]), line.map((w) => w[0]).join(' ')]); line = []; };
  for (const w of words[id]) { line.push(w); if (/[.?!:]$/.test(w[0]) || line.map((x) => x[0]).join(' ').length > 38) flush(); } flush(); }
fs.writeFileSync(process.argv[2], out.map(([a, b, t], i) => `${i + 1}\n${stamp(a)} --> ${stamp(Math.min(b + 0.15, out[i + 1]?.[0] ?? DURATION))}\n${t}\n`).join('\n'));
