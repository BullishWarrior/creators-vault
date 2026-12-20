// Jewel Director • Day 4 "The room that rewinds" — every lie plays backwards, then it rewinds twenty years.
import React from 'react';
import J0 from './day4.json';
import {C, Cam, clamp, lerp, ease, ramp} from './ink';
import {FACE0, POSE0, Pose, Face, SeatedFront, StandingFront} from './Dennis';
import {Room, ChairFront} from './Sets';
import {Px, FONT} from './Inserts';
import {DayJ, Shell, Hud, Paper2, EndCards2, ArtAuction, ArtLost, WallClock, Vhs, mkFace, mouthWord, word, Badge} from './Kit2';

const J = J0 as unknown as DayJ;
export const JD4_FRAMES = J.frames;
const M = J.marks;
const breathe = (t: number) => Math.sin(t * 1.6);
const REVA = M.rev, REVB = M.rev + 1.42;
const rewinding = (t: number) => (t > REVA && t < REVB) || (t > M.lastweek && t < M.young);
// clock hand angle: ticks forward, spins backward while rewinding
const clockA = (t: number) => {
  let a = t * 0.1;
  const back = (x0: number, x1: number, sp: number) => { if (t > x0) a -= (Math.min(t, x1) - x0) * sp; };
  back(REVA, REVB, 9); back(M.lastweek, M.years, 14); back(M.years, M.young, 40);
  return a;
};
const OLD = -24, YNG = 24;
const old = (f: number, t: number, o: Partial<Face>) => {
  const inRev = t > REVA && t < REVB;
  return mkFace(J, f, t, o, inRev ? ['room'] : ['dennis'], inRev ? 'room' : 'suspect');
};
const young = (f: number, t: number, o: Partial<Face>) => mkFace(J, f, t, {young: true, mask: 0.18, ...o}, ['young']);
// silent bickering
const bicker = (t: number, ph: number) => { const m = mouthWord(((t + ph) % 0.9) + 10, 10, 'oaeoa', 0.8); return {open: m.open, vis: m.vis}; };

const Backwall: React.FC<{t: number; door?: number}> = ({t, door = 0}) => (
  <>
    <Room mouths={[]} grille={0} cool={0} door={door} bare={door === 0} bulb={1} />
    <g transform={`translate(-24 -224)`}><WallClock r={16} a={clockA(t)} /></g>
  </>
);
const Sepia: React.FC<{v: number}> = ({v}) => v <= 0 ? null : <rect width={1080} height={1920} fill="#9A7440" opacity={0.38 * v} style={{mixBlendMode: 'multiply'}} />;
const Label: React.FC<{text: string; age: number}> = ({text, age}) => age < 0 ? null : (
  <g transform={`translate(540 560) rotate(-3) scale(${lerp(1.3, 1, clamp(age / 0.12))})`}>
    <rect x={-330} y={-70} width={660} height={130} rx={12} fill={C.ink} />
    <text x={0} y={30} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={88} fill={C.gold} letterSpacing={-1}>{text}</text>
  </g>
);
const Two: React.FC<{f: number; t: number; o: Partial<Face>; y: Partial<Face>; k?: number; cx?: number; cy?: number; sy?: number; po?: Partial<Pose>; py?: Partial<Pose>}> = ({f, t, o, y, k = 9.3, cx = 0, cy = -115, sy = 860, po = {}, py = {}}) => (
  <Cam k={k} cx={cx} cy={cy} sy={sy}>
    <Backwall t={t} />
    <g transform={`translate(${OLD} 0)`}><ChairFront /><SeatedFront f={old(f, t, o)} p={{...POSE0, breathe: breathe(t), ...po}} /></g>
    <g transform={`translate(${YNG} 0)`}><ChairFront /><SeatedFront f={young(f, t, y)} p={{...POSE0, breathe: breathe(t + 1), ...py}} /></g>
  </Cam>
);
const CloseOn: React.FC<{f: number; t: number; x: number; face: Face; p?: Partial<Pose>; k?: number}> = ({t, x, face, p = {}, k = 24}) => (
  <Cam k={k} cx={x} cy={-127} sy={760}>
    <Backwall t={t} />
    <g transform={`translate(${x} 0)`}><SeatedFront f={face} p={{...POSE0, breathe: breathe(t), ...p}} /></g>
  </Cam>
);

const Shot: React.FC<{f: number; t: number}> = ({f, t}) => {
  if (t < M.room) return <Px><Paper2 known={[1, 2, 4]} t={t} heading={['SO FAR', 'THREE WORDS']} /></Px>;
  const hud = <Hud t={t} clock={[[M.room + 2.6, 'MINUTE 1', 1 / 60], [M.lastweek, 'MINUTE 10', 10 / 60], [word(J, 'hour').a, 'HOUR 1', 1 / 12], [word(J, 'hour', 1).a, 'HOUR 2', 2 / 12], [M.argue, 'HOUR 3', 3 / 12]]} nerve={[[0, 9], [M.rev, 7], [M.young, 6], [M.ylaugh, 4], [M.reveal, 2], [M.argue, 1]]} />;
  const vhs = <Px><Vhs on={rewinding(t) ? 1 : 0} f={f} /></Px>;
  // the rewind room, wide; DAY 4
  if (t < M.lie) {
    const u = ease((t - M.room) / (M.lie - M.room));
    return (
      <g>
        <Cam k={lerp(6.4, 9, u)} cx={OLD * u} cy={lerp(-160, -140, u)} sy={1000}>
          <Backwall t={t} />
          <g transform={`translate(${OLD} 0)`}><ChairFront /><SeatedFront f={old(f, t, {smile: 0.5, gy: -0.6, gx: 0.3})} p={{...POSE0, breathe: breathe(t)}} /></g>
        </Cam>
        {t > M.room + 2.6 && hud}
        {t < M.room + 2.6 && <Px><Badge t={t - M.room - 0.3} n={4} /></Px>}
      </g>
    );
  }
  // "I was in bed." — and back it comes, reversed
  if (t < M.lastweek) {
    const jit = rewinding(t) ? Math.sin(f * 1.7) * 6 : 0;
    return (
      <g>
        <g transform={`translate(0 ${jit})`}><CloseOn f={f} t={t} x={OLD} k={18} face={old(f, t, {smile: rewinding(t) ? 0.2 : 0.5, browL: rewinding(t) ? 0.9 : 0.2, browR: rewinding(t) ? 0.9 : 0.2, strain: rewinding(t) ? 0.5 : 0})} /></g>
        {vhs}{hud}
      </g>
    );
  }
  // rewinding: last week, last year, twenty years
  if (t < M.young) {
    const sep = ramp(t, M.years, M.young - 1);
    const lbl = t < M.years ? 'LAST WEEK' : t < word(J, 'twenty').a ? 'LAST YEAR' : '20 YEARS AGO';
    const la = t < M.years ? M.lastweek + 1.6 : t < word(J, 'twenty').a ? word(J, 'year').a : word(J, 'twenty').a;
    const jit = Math.sin(f * 1.3) * 4;
    return (
      <g>
        <g transform={`translate(${jit} 0)`}>
          <Cam k={lerp(10, 8, ease((t - M.lastweek) / 9))} cx={-6} cy={-150} sy={1000}>
            <Backwall t={t} />
            <g transform={`translate(${OLD} 0)`}><ChairFront /><SeatedFront f={old(f, t, {smile: 0.2, gy: -1, chin: 0.8, gx: 0.3, browL: 0.6, browR: 0.6})} p={{...POSE0}} /></g>
          </Cam>
        </g>
        <Px><Sepia v={sep} /></Px>
        <Px><Label text={lbl} age={t - la} /></Px>
        {vhs}{hud}
      </g>
    );
  }
  // a younger Dennis walks in: more hair, same mask
  if (t < M.sit) {
    const u = ease((t - M.young) / 3.6); const x = lerp(-110, YNG, u); const step = (t - M.young) * 1.5;
    return (
      <g>
        <Cam k={8.4} cx={0} cy={-140} sy={1000}>
          <Backwall t={t} door={1 - ramp(t, 24.8, 25.4)} />
          <g transform={`translate(${YNG} 0)`}><ChairFront /></g>
          <g transform={`translate(${OLD} 0)`}><ChairFront /><SeatedFront f={old(f, t, {smile: 0, frown: 0.5, turn: -0.5 + u, gx: lerp(-1, 1, u), browL: 0.7, browR: 0.7})} p={{...POSE0, breathe: breathe(t)}} /></g>
          <g transform={`translate(${x} ${-Math.abs(Math.sin(step * Math.PI)) * 1.2})`}><StandingFront f={young(f, t, {smile: 0.7, turn: -0.2, gx: -0.4})} p={{...POSE0, arms: 'hang', swing: Math.sin(t * 5)}} step={u < 1 ? step : 0} /></g>
        </Cam>
        <Px><Sepia v={1 - ramp(t, M.young, M.young + 1.2)} /></Px>
        {hud}
      </g>
    );
  }
  // side by side; neither likes it; the young one laughs
  if (t < M.ask) {
    const side = ramp(t, 27.6, 28.0);
    return <g><Two f={f} t={t} o={{smile: 0, frown: 0.6, turn: 0.5 * side, gx: side, browL: -0.4, browR: -0.4}} y={{smile: t > M.ylaugh ? 0.85 : 0.1, frown: t > M.ylaugh ? 0 : 0.5, turn: -0.5 * side, gx: -side, lidL: t > M.ylaugh ? 0.35 : 0, lidR: t > M.ylaugh ? 0.35 : 0}} po={{arms: 'folded'}} />{hud}</g>;
  }
  if (t < M.brandnew) return <g><Two f={f} t={t} k={lerp(10, 12, ease((t - M.ask) / 3.3))} cy={-120} sy={860} o={{smile: 0.3, sweat: 0.4, gx: 0.2}} y={{smile: 0.5, gx: -0.6, turn: -0.3}} po={{arms: 'folded'}} />{hud}</g>;
  // "Under a brand new... thing."
  if (t < 37.5) return <g><CloseOn f={f} t={t} x={OLD} face={old(f, t, {smile: 0.25, sweat: 0.6, gx: 0.4, browL: 0.5, gy: -0.3})} />{hud}</g>;
  // young Dennis: "It's old! Obviously!"
  if (t < 40.95) return <g><CloseOn f={f} t={t} x={YNG} k={lerp(17, 20, ease((t - 37.5) / 3.4))} face={young(f, t, {smile: t > M.reveal ? 0.6 : 0.4, browL: 0.6, gx: -0.8, turn: -0.3})} p={{arms: t > M.reveal ? 'point' : 'lap'}} />{hud}</g>;
  if (t < 43.3) return <Px><Paper2 known={[1, 2, 4]} fresh={3} stamp={M.stamp} t={t} /></Px>;
  // he tries to argue with himself, for an hour
  if (t < M.tomorrow) {
    const a = bicker(t, 0), b = bicker(t, 0.45);
    return <g><Two f={f} t={t} k={11} cy={-120} sy={880} o={{...a, smile: 0, frown: 0.8, strain: 0.7, sweat: 1, turn: 0.5, gx: 1, browL: -0.8, browR: -0.8}} y={{...b, smile: 0, frown: 0.8, strain: 0.5, turn: -0.5, gx: -1, browL: -0.8, browR: -0.8}} py={{arms: 'point'}} />{hud}</g>;
  }
  return <Px><EndCards2 t={t} frame={f} popA={word(J, 'dream').a} popB={word(J, 'lost').a} A={['DREAM', 'AUCTION', <ArtAuction f={f} />]} B={['LOST', 'PROPERTY', <ArtLost f={f} />]} /></Px>;
};

export const JewelDirectorDay4: React.FC = () => <Shell J={J} render={(f, t) => <Shot f={f} t={t} />} capY={(t) => ((t >= 40.95 && t < 43.3) || t < M.room ? 1585 : t >= M.tomorrow ? 1585 : 1290)} />;
