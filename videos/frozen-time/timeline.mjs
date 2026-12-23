// One clock for picture, voice and sound. Each section is a voice file; `hold` adds silent pauses inside it.
export const SECTIONS = [
  { id: 's0', len: 26.64, gap: 0 },
  { id: 's1', len: 17.95, gap: 0.75 },
  { id: 's2', len: 35.71, gap: 0.5, hold: [[17.95, 2.8]] },
  { id: 's3', len: 47.5, gap: 0.6, hold: [[25.2, 2.8]] },
  { id: 's4', len: 34.93, gap: 0.6, hold: [[19.36, 2.8]] },
  { id: 's5', len: 44.36, gap: 0.9, hold: [[22.4, 2.8]] },
  { id: 's6', len: 46.03, gap: 0.7, hold: [[20.3, 2.8]] },
  { id: 's7', len: 24.27, gap: 1.0, hold: [[19.45, 2.8]] },
  { id: 's8', len: 36.75, gap: 0.9, hold: [[21.2, 2.8]] },
  { id: 's9', len: 21.08, gap: 3.4, hold: [[14.28, 0.9], [16.34, 5.6]] },
];
let at = 0;
for (const s of SECTIONS) { s.hold ||= []; s.start = at + s.gap; at = s.start + s.len + s.hold.reduce((a, h) => a + h[1], 0); }
export const DURATION = at + 4.2;
const by = Object.fromEntries(SECTIONS.map((s) => [s.id, s]));
// seconds in the voice file -> seconds in the video
export const T = (id, s) => by[id].start + s + by[id].hold.reduce((a, [p, l]) => a + (s > p ? l : 0), 0);
// and back; stands still during a pause
export function local(id, t) {
  let s = t - by[id].start;
  for (const [p, l] of by[id].hold) if (s > p) s = Math.max(p, s - l);
  return s;
}
export const STOP = 16.72; // time stops
export const RESTART = by.s9.start - 1.0; // palm hits the ground
export const STOP2 = T('s9', 13.4); // someone else stops it
export const PICKS = SECTIONS.filter((s) => s.hold.length && s.id !== 's9').map((s) => s.start + s.hold[0][0]);
