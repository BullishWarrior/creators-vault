// Jewel Director • Day 1 "The room that remembers" — 70 s, 1080×1920, 30 fps.
import React from 'react';
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame} from 'remotion';
import TL from './timeline.json';
import {C, Cam, clamp, lerp, ease, eOut, ramp} from './ink';
import {Face, FACE0, Pose, POSE0, SeatedFront, SeatedProfile, StandingFront, LooseMask, Vis} from './Dennis';
import {Room, Ceiling, Lounge, Doorway, DoorLeaf, DoorFrame, ChairFront, ChairSide, TileMouth} from './Sets';
import {Clock, Nerve, DayBadge, Caption, YourHand, TheftProps, EmptyBag, Notebook, Diagram, Newspaper, Paper, EndCards, Px} from './Inserts';

export const JD1_LEN = 70;
type W = {s: string; w: string; a: number; b: number; k?: number};
const WORDS = TL.words as W[];
const ENV = TL.env as {dennis: number[]; room: number[]};
const ECHO = TL.echoes as {name: string; mouth: number; a: number; b: number}[];
const STAMP = (TL.events as {stamp: number}).stamp;
const nw = (txt: string, n = 0) => WORDS.filter((w) => w.s === 'narr' && w.w.replace(/[^A-Za-z']/g, '').toLowerCase() === txt)[n];

// ---------- performance ----------
const dLine = (t: number) => WORDS.find((w) => w.s === 'dennis' && t >= w.a - 0.03 && t <= w.b);
const VIS = (ch: string): Vis => 'mbp'.includes(ch) ? 'M' : 'fv'.includes(ch) ? 'F' : 'eiy'.includes(ch) ? 'E' : 'ouw'.includes(ch) ? 'O' : 'a'.includes(ch) ? 'A' : 'E';
const speak = (f: number, t: number) => {
  const L = dLine(t); if (!L) return {open: 0, vis: 'rest' as Vis, k: -1};
  const env = ENV.dennis[f] ?? 0; const boost = L.k === 4 || L.k === 5 ? 2.4 : L.k === 1 ? 1.2 : 1.7;
  const letters = L.w.toLowerCase().replace(/[^a-z]/g, ''); const u = clamp((t - L.a) / (L.b - L.a - 0.05));
  const ch = letters[Math.min(letters.length - 1, Math.floor(u * letters.length))] ?? 'e';
  const open = clamp(env * boost); return {open, vis: open < 0.12 ? 'M' as Vis : L.k === 1 ? 'A' as Vis : VIS(ch), k: L.k ?? -1};
};
const BLINKS = [1.3, 4.7, 9.9, 13.2, 16.9, 21.4, 23.6, 27.2, 31.3, 35.0, 37.3, 41.6, 44.2, 49.0, 53.1, 57.6, 59.3, 61.4, 63.9];
const blink = (t: number) => Math.max(0, ...BLINKS.map((b) => { const u = (t - b) / 0.2; return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0; }));
const HEELS = Array.from({length: 15}, (_, i) => 39.52 + i * 0.55).filter((x) => x < 47.6);
const heel = (t: number) => Math.max(0, ...HEELS.map((h) => { const u = (t - h + 0.12) / 0.25; return u > 0 && u < 1 ? Math.sin(u * Math.PI) * 2.6 : 0; }));

const APPEAR = [15.32, 20.62, 22.55, 22.95, 23.45, 24.15, 31.7, 33.66, 51.3, 55.3];
const mouthsAt = (f: number, t: number) => Array.from({length: 10}, (_, m) => {
  let ap = ease((t - APPEAR[m]) / 0.22);
  if (m < 8 && t > 40.9 + m * 0.3) ap = lerp(ap, 0.28, ease((t - 40.9 - m * 0.3) / 0.2));             // mouths close in sequence at hour six
  const won = ECHO.find((e) => e.name === 'won' && e.mouth === m);
  if (won && t > won.a - 0.15) ap = Math.max(ap, ease((t - won.a + 0.15) / 0.12));                    // all nine come back for "I've won"
  if (t > 56.75) ap = Math.min(ap, 0.28);                                                                // end all repeats
  const e = ECHO.find((x) => x.mouth === m && t >= x.a && t <= x.b);
  const talk = e ? clamp((ENV.room[f] ?? 0) * 1.7) * (0.55 + 0.45 * Math.abs(Math.sin((t - e.a) * 17))) : 0;
  return {appear: ap, talk, glow: e ? 1 : 0};
});
const nerveAt = (t: number) => {
  const st = (t0: number, a: number, b: number) => t < t0 ? a : lerp(a, b, eOut((t - t0) / 0.35)) + Math.sin(clamp((t - t0) / 0.5) * Math.PI * 3) * 0.3 * (1 - clamp((t - t0) / 0.5));
  if (t < 22.4) return 9; if (t < 39.3) return st(22.4, 9, 6); if (t < 56.75) return st(39.3, 6, 3); return st(56.75, 3, 1);
};
const clockAt = (t: number) => {
  if (t < 22.27) return {frac: 1 / 60 + Math.max(0, t - 11.7) * 0.0006, label: 'MINUTE 1'};
  if (t < 39.02) return {frac: 20 / 60 + (t - 22.27) * 0.0006, label: 'MINUTE 20'};
  return {frac: (lerp(20 / 60, 2.5, ease((t - 39.05) / 0.8))) % 1 || 0.5, label: 'HOUR 6'};
};

// ---------- captions ----------
const GOLD = ['jewellery', 'caught', 'mask', 'smiling', 'lie', 'funny', 'wall', 'six', 'mouth', 'others', 'page', 'nothing', 'works', "hasn't", "ceiling's", 'jewels', 'under', 'pick', 'mirror', 'lift', 'won'];
type Cap = {text: string; a: number; b: number; italic?: boolean};
const CAPS: Cap[] = (() => {
  const out: Cap[] = []; let cur: W[] = [];
  const flush = () => { if (cur.length) out.push({text: cur.map((w) => w.w).join(' '), a: cur[0].a, b: cur[cur.length - 1].b}); cur = []; };
  for (const w of WORDS) {
    if (w.s !== 'narr') { flush(); out.push({text: w.s === 'dennis' ? `“${w.w}”` : w.w, a: w.a, b: w.b, italic: w.s === 'room'}); continue; }
    if (cur.length && (w.a - cur[cur.length - 1].b > 0.35 || cur.length >= 3)) flush();
    cur.push(w); if (/[.,?!]$/.test(w.w)) flush();
  }
  flush(); out.sort((x, y) => x.a - y.a);
  for (let i = 0; i < out.length; i++) { const nx = out[i + 1]?.a ?? 70; out[i].b = Math.min(nx, Math.max(out[i].b + 0.25, out[i].a + 8 / 30)); }
  return out;
})();

// ---------- shots ----------
type Ctx = {f: number; t: number};
const face = (c: Ctx, o: Partial<Face> = {}): Face => {
  const sp = speak(c.f, c.t); const b = blink(c.t);
  return {...FACE0, open: sp.open, vis: sp.vis, lidL: Math.max(b, o.lidL ?? 0), lidR: Math.max(b, o.lidR ?? 0), ...Object.fromEntries(Object.entries(o).filter(([k]) => k !== 'lidL' && k !== 'lidR'))} as Face;
};
const breathe = (t: number) => Math.sin(t * 1.6);
const Sil: React.FC<{children: React.ReactNode}> = ({children}) => <g filter="url(#sil)">{children}</g>;

const RoomWide: React.FC<{c: Ctx; f: Face; p: Pose; k?: number; cx?: number; cy?: number; sy?: number; cool?: number; door?: number}> = ({c, f, p, k = 8.427, cx = 0, cy = -178, sy = 165, cool = 0, door = 0}) => (
  <Cam k={k} cx={cx} cy={cy} sy={sy}>
    <Room mouths={mouthsAt(c.f, c.t)} grille={ramp(c.t, 10.3, 11.0)} cool={cool} door={door} />
    <ChairFront />
    <SeatedFront f={f} p={p} />
  </Cam>
);

const Shot: React.FC<{c: Ctx}> = ({c}) => {
  const {t, f} = c;
  const coolAt = ramp(t, 39.1, 40.0);
  const folded = t > 40.3 && t < 56.7;
  const pose: Pose = {...POSE0, breathe: breathe(t), arms: folded ? 'folded' : 'lap', heel: heel(t)};

  // teaser flash: exhausted eyes, clock, a wall of grins
  if (t < 0.2) return (
    <g>
      <Cam k={24} cx={0} cy={-129} sy={720}>
        <Room mouths={Array.from({length: 10}, () => ({appear: 1, talk: 0.4}))} grille={1} cool={0.6} door={0} />
        <SeatedFront f={{...FACE0, strain: 1, sweat: 1, lidL: 0.45, lidR: 0.45, smile: 0, frown: 1, tooth: false}} p={POSE0} />
      </Cam>
      <Px><Clock frac={0.5} label="HOUR 6" /></Px>
    </g>
  );
  // break-in: door swings, tall masked silhouette crosses the threshold
  if (t < 2.0) {
    const u = ease((t - 0.55) / 1.45); const sc = lerp(0.82, 1.0, u);
    return (
      <Cam k={8.427} cx={0} cy={-178} sy={165}>
        <Lounge night table={false} />
        <Doorway open={1} />
        <g transform={`translate(${lerp(14, -6, u)} ${lerp(-6, 0, u)}) scale(${sc})`} opacity={t > 0.45 ? 1 : 0}>
          <Sil><StandingFront f={{...FACE0, mask: 1}} p={{...POSE0, arms: 'hang', swing: Math.sin(t * 7)}} step={t * 1.15} /></Sil>
        </g>
        <DoorFrame />
        <DoorLeaf open={eOut((t - 0.2) / 0.55)} />
        <rect x={-300} y={-400} width={600} height={500} fill="#0D1426" opacity={0.25} />
      </Cam>
    );
  }
  // theft close: tips the tray into the bag
  if (t < 4.0) {
    const lt = t - 2.0;
    return (
      <g>
        <Cam k={10.4} cx={0} cy={-166} sy={520 - lt * 6}>
          <Lounge night />
          <StandingFront f={{...FACE0, mask: 1, gx: 0.2, gy: 0.6}} p={{...POSE0, arms: 'theft'}} />
        </Cam>
        <Px><TheftProps t={lt} /></Px>
      </g>
    );
  }
  // empty bag, upside down, in your hand
  if (t < 5.95) return <Px><EmptyBag t={t - 4.0} /></Px>;
  // lounge: still masked; you pull it off; he's smiling
  if (t < 8.67) {
    const pull = ease((t - 6.1) / 0.9), lift = Math.sin(Math.PI * clamp((t - 6.1) / 0.95));
    const hair = t < 7.0 ? 0.7 * pull : 0.7 * Math.exp(-(t - 7.0) * 5) * Math.cos((t - 7.0) * 21);
    const push = ease((t - 7.6) / 1.07);
    const k = lerp(12, 22, push), cy = lerp(-129, -132.5, push), sy = lerp(640, 760, push), cx = lerp(-12, 0, push);
    const fc = face(c, {mask: 1 - pull, maskLift: lift, hair, smile: t > 7.05 ? lerp(0.35, 0.68, ease((t - 7.1) / 0.4)) : 0.35, browL: ramp(t, 7.9, 8.2) * 0.55, gx: t > 7.05 ? 0.1 : 0, gy: -0.2, tilt: t > 7.0 ? -2 * ease((t - 7.0) / 0.4) : 0});
    // the hand: grips the crown, lifts, carries the knit left, lets it drop on the table
    const crownY = -141.6;
    let hx = 1, hy = crownY - 1 - pull * 26, maskX = 0, maskY = 0, fold = 0, showLoose = false, handOut = 0;
    if (t > 7.0) { const v = ease((t - 7.0) / 0.32); hx = lerp(1, -47, v); hy = lerp(crownY - 27, -102, v); showLoose = true; maskX = hx - 1; maskY = hy + 3; }
    if (t > 7.32) { const d = clamp((t - 7.32) / 0.2); maskX = -48; maskY = lerp(-99, -79, d * d); fold = eOut(d); handOut = ease((t - 7.36) / 0.4); }
    if (t > 7.52) { const b = t - 7.52; maskY = -79 - Math.abs(Math.sin(b * 16)) * 2.2 * Math.exp(-b * 8); fold = 1; }
    return (
      <Cam k={k} cx={cx} cy={cy} sy={sy}>
        <Lounge />
        <ChairFront wood />
        <SeatedFront f={fc} p={{...POSE0, breathe: breathe(t)}} />
        {showLoose && <g transform={`translate(${maskX} ${maskY})`}><LooseMask fold={fold} /></g>}
        {t > 5.95 && handOut < 1 && <g transform={`translate(${lerp(hx, hx + 40, handOut)} ${lerp(hy, hy - 80, handOut)}) scale(0.095)`}><YourHand x={0} y={0} rot={-28} grip={t > 6.05 && t < 7.34 ? 1 : 0.4} /></g>}
      </Cam>
    );
  }
  // the tall tiled room; DAY 1
  if (t < 11.7) {
    const u = (t - 8.67) / 3.03;
    return (
      <g>
        <Cam k={lerp(5.4, 6.6, ease(u))} cx={0} cy={lerp(0, -10, u)} sy={1700}>
          <Room mouths={mouthsAt(f, t)} grille={ramp(t, 10.3, 11.0)} cool={0} door={1 - eOut((t - 8.75) / 0.55)} />
          <ChairFront />
          <SeatedFront f={face(c, {smile: 0.55, gx: Math.sin(t * 1.3) * 0.8, turn: Math.sin(t * 1.3) * 0.2})} p={pose} />
        </Cam>
        {t > 9.6 && <Px><DayBadge t={t - 9.6} /></Px>}
      </g>
    );
  }
  const hud = (
    <Px>
      <Clock {...clockAt(t)} />
      <Nerve v={nerveAt(t)} />
    </Px>
  );
  // minute one: front medium, "What jewels?", the wall repeats it
  if (t < 16.6) {
    const look = ease((t - 15.45) / 0.1), turnH = ease((t - 15.55) / 0.2);
    return (
      <g>
        <RoomWide c={c} k={15.4} cy={-129} sy={610} f={face(c, {smile: 0.45, chin: ramp(t, 13.6, 14.2) * 0.9 - ramp(t, 15.4, 15.8) * 0.6, gx: -look * 0.9, turn: -turnH * 0.45, browR: ramp(t, 13.7, 14.0) * 0.5})} p={pose} />
        {hud}
      </g>
    );
  }
  // profile: he chuckles; one tile laughs a beat late; his smile stops first
  if (t < 22.2) {
    const m1 = mouthsAt(f, t)[1]; const laughing = speak(f, t).k === 1; const stop = ease((t - 20.9) / 0.25);
    const fc = face(c, {smile: lerp(laughing ? 0.85 : 0.6, 0.05, stop), frown: stop * 0.6, gx: stop * 0.6, lidR: laughing ? 0.35 : 0});
    const bob = laughing ? Math.abs(Math.sin((t - 17.95) * 9)) * (ENV.dennis[f] ?? 0) * 1.4 : 0;
    return (
      <g>
        <Cam k={13} cx={24} cy={-112} sy={760}>
          <Room mouths={[]} grille={0} cool={0} door={0} bare />
          <TileMouth x={46} y={-132} s={1.1} appear={m1.appear} talk={m1.talk} glow={m1.glow} />
          <ChairSide />
          <g transform={`translate(0 ${-bob})`}><SeatedProfile f={fc} p={pose} /></g>
        </Cam>
        {hud}
      </g>
    );
  }
  // minute twenty: identical wide, six mouths
  if (t < 24.6) return <g><RoomWide c={c} f={face(c, {smile: 0.3, gx: Math.sin(t * 2) * 0.9, turn: Math.sin(t * 2) * 0.15})} p={pose} />{hud}</g>;
  if (t < 26.4) return <Px><Notebook t={t} marks={Array.from({length: 6}, (_, i) => nw('lies').b + 0.25 + i * 0.2)} /></Px>;
  if (t < 29.2) return <Px><Diagram t={t - 26.4} /></Px>;
  if (t < 30.0) return <g><RoomWide c={c} f={face(c, {smile: 0.35})} p={pose} />{hud}</g>;
  // the two excuses
  if (t < 33.75) return <g><RoomWide c={c} k={15.4} cy={-129} sy={610} f={face(c, {smile: 0.4, browL: 0.3, browR: speak(f, t).k === 3 ? 0.6 : 0.2, gx: 0.3})} p={pose} />{hud}</g>;
  // pan between the opposing walls: "At work?" ... "In bed."
  if (t < 35.4) {
    const u = ease((t - 34.42) / 0.3);
    return (
      <g>
        <RoomWide c={c} k={9.5} cx={lerp(-62, 62, u)} cy={-120} sy={900} f={face(c, {smile: 0.2, gx: lerp(-1, 1, u), turn: lerp(-0.5, 0.5, u)})} p={pose} />
        {hud}
      </g>
    );
  }
  // over your newspaper: he looks at you, a page turns, he looks again
  if (t < 39.0) {
    const look1 = ramp(t, 35.4, 35.6) * (1 - ramp(t, 36.4, 36.6)), look2 = ramp(t, 37.7, 38.1);
    return (
      <g>
        <RoomWide c={c} k={11} cy={-122} sy={760} f={face(c, {smile: lerp(0.15, 0.45, look1), gx: lerp(-0.7, 0, Math.max(look1, look2)), gy: 0.2, browL: look1 * 0.6, browR: look2 * 0.3, turn: lerp(-0.25, 0, Math.max(look1, look2)), lidL: look2 * 0.25, lidR: look2 * 0.25})} p={pose} />
        <Px><Newspaper turn={clamp((t - 36.95) / 0.45)} corner={ramp(t, 38.3, 38.9)} /></Px>
        {hud}
      </g>
    );
  }
  // hour six: cooler light, arms folded, the mouths close one by one
  if (t < 43.6) return <g><RoomWide c={c} k={10.5} cy={-125} sy={820} cool={coolAt} f={face(c, {smile: ramp(t, 40.4, 41.2) * 0.4, lidL: 0.25, lidR: 0.25, gx: Math.sin(t * 1.5) * 0.4, tilt: ramp(t, 40.3, 40.8) * 3})} p={pose} />{hud}</g>;
  // locked wide: five quiet seconds; heel stops; eyes close
  if (t < 48.5) return <g><RoomWide c={c} cool={1} f={face(c, {smile: 0.45, lidL: lerp(0.3, 1, ramp(t, 47.6, 47.9)), lidR: lerp(0.3, 1, ramp(t, 47.6, 47.9)), tilt: 3})} p={pose} />{hud}</g>;
  // "I've won." He hasn't.
  if (t < 54.2) {
    const eyeOpen = ramp(t, 51.0, 51.15), panic = ramp(t, 51.9, 52.6);
    return (
      <g>
        <RoomWide c={c} k={12} cy={-129} sy={640} cool={1} f={face(c, {smile: lerp(0.6, 0.05, panic), lidL: 1 - panic, lidR: 1 - eyeOpen * (0.8 + panic * 0.2), gx: eyeOpen * 0.7, strain: panic * 0.6, browR: eyeOpen * 0.8, tilt: 3 * (1 - panic), frown: panic * 0.4})} p={pose} />
        {hud}
      </g>
    );
  }
  // tilt up: even the ceiling's doing it
  if (t < 56.7) {
    const u = ease((t - 54.2) / 0.55); const m9 = mouthsAt(f, t)[9];
    return (
      <g>
        <g transform={`translate(0 ${u * 1920})`}>
          <RoomWide c={c} k={12} cy={-129} sy={640} cool={1} f={face(c, {strain: 0.7, gy: -1, chin: 1.2, smile: 0, frown: 0.6})} p={pose} />
        </g>
        <g transform={`translate(0 ${(u - 1) * 1920})`}>
          <Cam k={9} cx={0} cy={0} sy={960} rot={Math.sin(t * 3) * 0.6}><Ceiling appear={m9.appear} talk={m9.talk} /></Cam>
        </g>
        {hud}
      </g>
    );
  }
  // doorway POV: strained, NERVE 1, swallows, looks into lens
  if (t < 60.6) {
    const sw = ramp(t, 58.9, 59.2) * (1 - ramp(t, 59.3, 59.6));
    return (
      <g>
        <RoomWide c={c} k={11.5} cy={-124} sy={780} cool={1} f={face(c, {strain: 1, sweat: ramp(t, 56.7, 57.4), smile: 0, frown: 0.8, swallow: sw, gx: 0, gy: 0, lidL: 0.15, lidR: 0.15, tooth: false})} p={{...pose, slump: 1.2}} />
        <rect x={0} y={0} width={70} height={1920} fill="#1A2428" /><rect x={62} y={0} width={14} height={1920} fill={C.ink} />
        <rect x={1010} y={0} width={70} height={1920} fill="#1A2428" /><rect x={1004} y={0} width={14} height={1920} fill={C.ink} />
        <rect x={0} y={0} width={1080} height={60} fill="#1A2428" /><rect x={0} y={56} width={1080} height={12} fill={C.ink} />
        {hud}
      </g>
    );
  }
  // confession: close, almost whispered
  if (t < 64.0) {
    const u = ease((t - 60.6) / 3.4);
    return (
      <Cam k={lerp(28, 33, u)} cx={0} cy={-129.5} sy={lerp(760, 780, u)}>
        <Room mouths={mouthsAt(f, t)} grille={1} cool={1} door={0} />
        <SeatedFront f={face(c, {strain: 0.8, sweat: 1, smile: 0, frown: 0.5, gx: 0.15, gy: 0.4, lidL: 0.3, lidR: 0.3, tooth: false, chin: -0.4})} p={{...pose, slump: 1.2}} />
      </Cam>
    );
  }
  if (t < 66.1) return <Px><Paper stamp={STAMP} t={t} /></Px>;
  return <Px><EndCards t={t} popA={nw('mirror').a} popB={nw('lift').a} frame={f} /></Px>;
};

export const JewelDirectorDay1: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30;
  const cap = CAPS.find((x) => t >= x.a && t < x.b);
  const lowCap = t >= 64.0;
  return (
    <AbsoluteFill style={{background: C.ink}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs>
          <filter id="sil"><feColorMatrix type="matrix" values="0.07 0 0 0 0.02  0 0.08 0 0 0.03  0 0 0.11 0 0.06  0 0 0 1 0" /></filter>
        </defs>
        <Shot c={{f, t}} />
        {cap && <Px><Caption text={cap.text} gold={GOLD} age={t - cap.a} italic={cap.italic} y={lowCap ? 1585 : 1290} /></Px>}
      </svg>
      <Img src={staticFile('jd/grain.png')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, mixBlendMode: 'multiply', opacity: 0.35}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(20,10,20,0.28) 100%)'}} />
      <Audio src={staticFile('audio/jd1.wav')} />
    </AbsoluteFill>
  );
};
