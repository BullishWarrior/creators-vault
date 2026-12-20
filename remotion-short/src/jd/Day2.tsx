// Jewel Director • Day 2 "The mirror room" — his reflection confesses first.
import React from 'react';
import J0 from './day2.json';
import {C, Cam, clamp, lerp, ease, eOut, ramp} from './ink';
import {FACE0, POSE0, Pose, Face, SeatedFront, StandingFront, LooseMask} from './Dennis';
import {Room, Lounge, ChairFront, Doorway, DoorFrame} from './Sets';
import {Px} from './Inserts';
import {DayJ, Shell, Hud, Paper2, EndCards2, ArtPortraits, ArtRadio, MirrorFrame, mkFace, mouthWord, word, Badge} from './Kit2';

const J = J0 as unknown as DayJ;
export const JD2_FRAMES = J.frames;
const M = J.marks;
const breathe = (t: number) => Math.sin(t * 1.6);

// the reflection leads Dennis by half a second
const reflFace = (f: number, t: number, o: Partial<Face>): Face => {
  const base = mkFace(J, f, t, o, ['mirror']);
  const mw = [mouthWord(t, 38.05, 'blue', 0.6), mouthWord(t, 39.0, 'blue', 0.6)].find((m) => m.open > 0);
  return mw ? {...base, open: mw.open, vis: mw.vis} : base;
};
const MX = 50; // mirror x
const MirrorStand: React.FC<{f: number; t: number; o: Partial<Face>; lead?: Partial<Face>}> = ({f, t, o, lead = {}}) => (
  <g transform={`translate(${MX} 0)`}>
    {[-20, 20].map((x) => <path key={x} d={`M${x} 0 L${x * 0.8} -62`} stroke={C.ink} strokeWidth={1.6} />)}
    {[-20, 20].map((x) => <path key={'w' + x} d={`M${x} 0 L${x * 0.8} -62`} stroke={C.walnut} strokeWidth={1.0} />)}
    <g transform="translate(0 -60)">
      <MirrorFrame w={46} h={112}>
        <g transform="translate(0 50) scale(-0.86 0.86)">
          <ChairFront />
          <SeatedFront f={reflFace(f, t, {...o, ...lead})} p={{...POSE0, breathe: breathe(t + 0.5)}} />
        </g>
      </MirrorFrame>
    </g>
  </g>
);
const TwoShot: React.FC<{f: number; t: number; k?: number; cx?: number; cy?: number; sy?: number; o: Partial<Face>; ro?: Partial<Face>; p?: Partial<Pose>; door?: number}> = ({f, t, k = 9.2, cx = 10, cy = -112, sy = 860, o, ro, p = {}, door = 0}) => (
  <Cam k={k} cx={cx} cy={cy} sy={sy}>
    <Room mouths={[]} grille={0} cool={0} door={door} bulb={1} />
    <MirrorStand f={f} t={t} o={ro ?? o} />
    <g transform="translate(-28 0)">
      <ChairFront />
      <SeatedFront f={mkFace(J, f, t, o)} p={{...POSE0, breathe: breathe(t), ...p}} />
    </g>
  </Cam>
);

const Shot: React.FC<{f: number; t: number}> = ({f, t}) => {
  // recap board: one word so far
  if (t < 3.35) return <Px><Paper2 known={[1]} t={t} heading={['DAY 1', 'ONE WORD']} /></Px>;
  // continuity: the lounge, unmasked, the beanie on the table where it fell
  if (t < M.room) {
    const shake = t > 4.9 && t < 6.2 ? Math.sin((t - 4.9) * 9) * 0.7 * (1 - ramp(t, 5.9, 6.2)) : 0;
    return (
      <Cam k={lerp(12, 15, ease((t - 3.35) / 3.4))} cx={-14} cy={-125} sy={700}>
        <Lounge />
        <g transform="translate(-48 -79)"><LooseMask fold={1} /></g>
        <ChairFront wood />
        <SeatedFront f={mkFace(J, f, t, {smile: 0.6, turn: shake, gx: shake * 0.8, browL: 0.3})} p={{...POSE0, breathe: breathe(t)}} />
      </Cam>
    );
  }
  // the mirror room, wide; DAY 2
  if (t < M.min1) {
    const u = ease((t - M.room) / (M.min1 - M.room));
    return (
      <g>
        <TwoShot f={f} t={t} k={lerp(6.0, 7.2, u)} cx={10} cy={-150} sy={1000} o={{smile: 0.5, gx: 0.8, turn: 0.25}} />
        <Px><Badge t={t - M.room - 0.3} n={2} /></Px>
      </g>
    );
  }
  const hud = <Hud t={t} clock={[[M.min1, 'MINUTE 1', 1 / 60], [M.min40, 'MINUTE 40', 40 / 60], [M.hour5, 'HOUR 5', 5 / 12]]} nerve={[[0, 9], [19.6, 7], [29.5, 5], [M.hour5, 4], [M.reveal, 2]]} />;
  // minute one: the reflection turns its head before he does
  if (t < M.refl) {
    const lead = ramp(t, 11.2, 11.6) * (1 - ramp(t, 13.6, 14.0)); const late = ramp(t, 11.8, 12.2) * (1 - ramp(t, 14.2, 14.6));
    const notice = ramp(t, 14.2, 14.5);
    return <g><TwoShot f={f} t={t} o={{smile: 0.45 - notice * 0.2, turn: late * 0.5 + notice * 0.45, gx: late * 0.9 + notice * 0.9, browR: notice * 0.6}} ro={{smile: 0.45, turn: lead * 0.5, gx: lead * 0.9}} />{hud}</g>;
  }
  // the reflection says it
  if (t < M.den) {
    return (
      <g>
        <Cam k={21} cx={MX} cy={-122} sy={760}>
          <Room mouths={[]} grille={0} cool={0} door={0} bare />
          <MirrorStand f={f} t={t} o={{smile: 0.55, gx: 0.2, browL: 0.3}} />
        </Cam>
        {hud}
      </g>
    );
  }
  // Dennis says it, a second too late
  if (t < 19.6) return <g><Cam k={22} cx={-28} cy={-129} sy={760}><Room mouths={[]} grille={0} cool={0} door={0} bare /><g transform="translate(-28 0)"><ChairFront /><SeatedFront f={mkFace(J, f, t, {smile: 0.5, gx: 0.3})} p={{...POSE0, breathe: breathe(t)}} /></g></Cam>{hud}</g>;
  // too late: he stares at the glass
  if (t < M.min40) return <g><TwoShot f={f} t={t} k={10.6} cx={8} cy={-122} sy={800} o={{smile: 0.05, frown: ramp(t, 19.7, 20.2) * 0.7, turn: 0.5, gx: 1, browL: -0.4, browR: -0.4}} ro={{smile: 0.6, turn: -0.5, gx: -1, browL: 0.4}} />{hud}</g>;
  // minute forty: up, and walking out backwards toward the door
  if (t < M.double) {
    const u = ease((t - 23.6) / 3.4); const x = lerp(-28, -78, u); const waving = t > M.leave;
    const step = t < 27.0 && t > 23.6 ? (t - 23.6) * 1.4 : 0; const up = ease((t - 22.6) / 0.6);
    return (
      <g>
        <Cam k={7.4} cx={-20} cy={-140} sy={1000}>
          <Room mouths={[]} grille={0} cool={0} door={ramp(t, 28.4, 28.9)} />
          <MirrorStand f={f} t={t} o={{smile: 0.6, turn: -0.5, gx: -1, browL: 0.3}} />
          <g transform="translate(-28 0)"><ChairFront /></g>
          {up < 1 ? <g transform="translate(-28 0)"><SeatedFront f={mkFace(J, f, t, {frown: 0.5, smile: 0})} p={POSE0} /></g> : (
            <g transform={`translate(${x} ${-Math.abs(Math.sin(step * Math.PI)) * 1.2})`}>
              <StandingFront f={mkFace(J, f, t, {smile: waving ? 0.7 : 0.3, turn: waving ? 0 : 0.3, gx: waving ? 0 : 0.6})} p={{...POSE0, arms: waving ? 'wave' : 'hang', swing: waving ? t : Math.sin(t * 5)}} step={step} />
            </g>
          )}
        </Cam>
        {hud}
      </g>
    );
  }
  // the doorway: his double is already outside, waving
  if (t < M.hour5) {
    const frz = ramp(t, 30.0, 30.4);
    return (
      <g>
        <Cam k={7.6} cx={10} cy={-125} sy={900}>
          <rect x={-200} y={-320} width={400} height={360} fill={C.teal} />
          {Array.from({length: 27}, (_, i) => <path key={i} d={`M${-200 + i * 15} -320 L${-200 + i * 15} 0`} stroke={C.tealS} strokeWidth={0.4} />)}
          {Array.from({length: 22}, (_, i) => <path key={'h' + i} d={`M-200 ${-i * 15} L200 ${-i * 15}`} stroke={C.tealS} strokeWidth={0.4} />)}
          <rect x={-200} y={0} width={400} height={60} fill="#5E6E6A" />
          <Doorway open={1} />
          <g transform="translate(0 -6) scale(0.78)" opacity={0.95}>
            <StandingFront f={{...FACE0, smile: 0.8, gx: 0.2, lidL: 0.1, lidR: 0.1}} p={{...POSE0, arms: 'wave', swing: t}} />
          </g>
          <rect x={-46} y={-204} width={92} height={204} fill="#22304A" opacity={0.35} />
          <DoorFrame />
          <g transform="translate(62 30) scale(1.18)">
            <StandingFront f={mkFace(J, f, t, {smile: lerp(0.6, 0, frz), frown: frz * 0.6, turn: -0.55, gx: -1, browL: frz * 0.8, browR: frz * 0.8, strain: frz * 0.4})} p={{...POSE0, arms: frz > 0.5 ? 'hang' : 'wave', swing: frz > 0.5 ? 0 : t}} />
          </g>
        </Cam>
        {hud}
      </g>
    );
  }
  // hour five: back in the chair, sweating
  if (t < M.mouths) {
    const u = ease((t - M.hour5) / (M.mouths - M.hour5));
    return <g><TwoShot f={f} t={t} k={lerp(9.2, 13, u)} cx={lerp(10, -10, u)} cy={-122} sy={800} o={{smile: 0.1, sweat: 0.7, strain: 0.3, lidL: 0.2, lidR: 0.2, browL: t > M.colour ? 0.5 : 0, browR: t > M.colour ? 0.5 : 0}} ro={{smile: 0.4, sweat: 0.7, lidL: 0.2, lidR: 0.2}} p={{arms: 'folded'}} />{hud}</g>;
  }
  // the reflection mouths it. Twice.
  if (t < 39.75) return <g><Cam k={21} cx={MX} cy={-122} sy={760}><Room mouths={[]} grille={0} cool={0} door={0} bare /><MirrorStand f={f} t={t} o={{smile: 0.3, sweat: 0.6, gx: 0.4, browL: 0.4}} /></Cam>{hud}</g>;
  if (t < M.reveal) return <g><TwoShot f={f} t={t} k={10.6} cx={8} cy={-122} sy={800} o={{smile: 0, strain: 0.8, sweat: 1, turn: 0.5, gx: 1, frown: 0.6, swallow: ramp(t, 40.6, 40.8) * (1 - ramp(t, 40.9, 41.1))}} ro={{smile: 0.5, sweat: 0.6, turn: -0.5, gx: -1}} />{hud}</g>;
  // "Blue."
  if (t < 43.35) return <g><Cam k={lerp(26, 30, ease((t - M.reveal) / 1.05))} cx={-28} cy={-129.5} sy={770}><Room mouths={[]} grille={0} cool={0.5} door={0} bare /><g transform="translate(-28 0)"><SeatedFront f={mkFace(J, f, t, {strain: 0.8, sweat: 1, smile: 0, frown: 0.5, gy: 0.4, lidL: 0.3, lidR: 0.3, tooth: false}, ['dennis'], 'suspect', 2.4)} p={{...POSE0, slump: 1.2}} /></g></Cam>{hud}</g>;
  if (t < M.tomorrow) return <Px><Paper2 known={[1]} fresh={4} stamp={M.stamp} t={t} /></Px>;
  return <Px><EndCards2 t={t} frame={f} popA={word(J, 'portrait').a} popB={word(J, 'thought').a} A={['PORTRAIT', 'COURT', <ArtPortraits f={f} />]} B={['THOUGHT', 'RADIO', <ArtRadio f={f} />]} /></Px>;
};

export const JewelDirectorDay2: React.FC = () => <Shell J={J} render={(f, t) => <Shot f={f} t={t} />} capY={(t) => (t >= 43.35 || t < 3.35 ? 1585 : 1290)} />;
