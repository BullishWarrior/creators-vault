// One clock for picture, voice and sound: [voice file, from, to, silence before it].
const CLIPS = [
  ['mum', 0.1, 1.5, 0.3], ['n0', 0.1, 10.3, 0.3], ['n0', 10.6, 16.1, 0.25], ['mum', 1.85, 5.3, 0.4], ['mum', 5.46, 7.5, 0.55], ['n0', 16.2, 27.71, 0.6],
  ['n1', 0, 1.75, 0.45], ['n1', 1.85, 9.5, 2.3], ['n1', 9.55, 14.1, 0.35], ['you', 0.1, 2.1, 0.4], ['friend', 0.2, 2.5, 0.8], ['friend', 2.95, 4.9, 1.6], ['n1', 14.4, 16.27, 0.35],
  ['n2', 0, 5.4, 0.9], ['n2', 5.5, 11.3, 0.3], ['n2', 11.4, 16.35, 2.1], ['owner', 0, 2.6, 0.1], ['owner', 2.9, 5.6, 0.75], ['n2', 16.4, 25.2, 0.35], ['owner', 5.68, 6.7, 0.5], ['owner', 6.88, 7.9, 0.3], ['owner', 8.06, 9.2, 0.25], ['n2', 25.5, 29.15, 0.35],
  ['n3', 0, 8.3, 0.5], ['n3', 9.3, 11.2, 1.2], ['n3', 11.4, 13.8, 0.9], ['owner', 9.26, 10.5, 0.3], ['owner', 10.7, 13.0 - 0.18, 1.1], ['n3', 14.0, 18.12, 0.35],
  ['n4', 0, 17.1, 0.6], ['n4', 17.3, 28.35, 0.9], ['n4', 28.36, 33.0, 0.1], ['n4', 33.75, 39.6, 3.0], ['mum', 7.7, 10.3, 0.5], ['n4', 40.0, 46.5, 0.9],
  ['n5', 0.1, 14.45, 1.0], ['doc', 0, 2.6, 2.1], ['doc', 2.8, 4.9, 0.8], ['n5', 15.2, 21.4, 0.4], ['doc', 5.0, 7.3, 0.6], ['n5', 21.95, 30.6, 0.4], ['n5', 30.75, 38.0, 0.4],
  ['n6', 0, 2.0, 1.0], ['mum', 10.55, 15.2, 0.6], ['mum', 15.6, 17.9, 0.9], ['n6', 2.45, 7.4, 0.5], ['n6', 7.8, 14.1, 1.0], ['red', 0.05, 1.6, 0.9], ['n6', 14.33, 18.59, 0.6], ['red', 1.78, 6.4, 0.45], ['red', 6.55, 11.1, 0.4],
  ['n7', 0, 5.0, 0.4], ['n7', 5.3, 15.1, 2.1], ['owner', 12.82, 13.71, 0.15], ['friend', 5.0, 6.34, 0.0], ['doc', 7.4, 9.87, 0.0], ['n7', 15.3, 17.8, 0.3], ['mum', 18.1, 20.6, 4.2], ['n7', 18.0, 25.2, 0.5], ['you', 2.65, 3.8, 0.9], ['you', 4.1, 5.14, 1.1], ['red', 11.45, 12.74, 0.8], ['n7', 25.28, 29.07, 0.9],
];
let at = 0;
export const TRACK = CLIPS.map(([file, from, to, gap]) => { const start = at + gap; at = start + to - from; return { file, from, to, start, end: at }; });
export const DURATION = at + 13; // long enough for YouTube's end screen
// second `s` of a voice file -> second of the video
export const T = (file, s) => { const c = TRACK.filter((q) => q.file === file); const q = c.find((q) => s >= q.from - 0.02 && s <= q.to + 0.02) || c.reduce((a, b) => (Math.min(Math.abs(b.from - s), Math.abs(b.to - s)) < Math.min(Math.abs(a.from - s), Math.abs(a.to - s)) ? b : a)); return q.start + s - q.from; };
// the moments people forget
export const WIPES = { mum: T('mum', 5.3) + 0.12, friend: T('friend', 2.5) + 0.95, owner: T('owner', 2.6) + 0.12, viewer: T('n3', 8.3) + 0.55, boss: T('owner', 10.5) + 0.45, doc: T('doc', 2.6) + 0.18, all: T('n7', 8.45), you: T('you', 3.8) + 0.45 };
export const PICKS = { one: T('n2', 11.3), two: T('n4', 33.0), three: T('n5', 14.45), four: T('n7', 5.0) };
export const CHASE = T('n7', 17.8);
