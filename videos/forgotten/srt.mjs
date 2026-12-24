// node srt.mjs out.srt : captions from the voice timings
import fs from 'fs';
import { TRACK, DURATION } from './timeline.mjs';
const words = JSON.parse(fs.readFileSync(new URL('./audio/words.json', import.meta.url)));
const stamp = (t) => new Date(Math.round(t * 1000)).toISOString().slice(11, 23).replace('.', ','), out = [];
for (const c of [...TRACK].sort((a, b) => a.start - b.start)) {
  let tag = false; const ws = words[c.file].filter((w) => { if (w[0].includes('[')) tag = true; const skip = tag; if (w[0].includes(']')) tag = false; return !skip && w[0].trim() && (w[1] + Math.min(w[2], w[1] + 0.3)) / 2 >= c.from && (w[1] + Math.min(w[2], w[1] + 0.3)) / 2 < c.to; });
  let line = []; const at = (x) => c.start + x - c.from, flush = () => { if (line.length) out.push([at(line[0][1]), at(line.at(-1)[2]) + 0.15, line.map((w) => w[0]).join(' ')]); line = []; };
  for (const w of ws) { line.push(w); if (/[.?!:]["”]?$/.test(w[0]) || line.map((x) => x[0]).join(' ').length > 38) flush(); } flush();
}
fs.writeFileSync(process.argv[2], out.map(([a, b, t], i) => `${i + 1}\n${stamp(Math.max(0, a))} --> ${stamp(Math.min(Math.max(b, a + 0.3), out[i + 1]?.[0] ?? DURATION))}\n${t}\n`).join('\n'));
