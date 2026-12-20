// Jewel Director • Day 3 "The thought radio" — it plays whatever he's thinking.
import React from 'react';
import J0 from './day3.json';
import {C, Cam, clamp, lerp, ease, ramp} from './ink';
import {POSE0, Pose, Face, SeatedFront, LooseMask} from './Dennis';
import {Room, Lounge, ChairFront} from './Sets';
import {Px} from './Inserts';
import {DayJ, Shell, Hud, Paper2, EndCards2, ArtRewind, ArtCalendar, Radio, Thought, mkFace, talkFor, word, Badge} from './Kit2';

const J = J0 as unknown as DayJ;
export const JD3_FRAMES = J.frames;
const M = J.marks;
const breathe = (t: number) => Math.sin(t * 1.6);
const RX = 46;
const radioTalk = (f: number, t: number) => talkFor(J, f, t, ['radio'], 'room', 1.6).open;
const glow = (f: number, t: number) => clamp(0.35 + radioTalk(f, t) * 0.8 + (t > M.crackle && t < 38 ? Math.abs(Math.sin(t * 23)) * 0.5 : 0));
const shake = (t: number) => (t > M.crackle && t < 37.6 ? Math.sin(t * 61) * 1.2 : 0);
// what the bubble shows
const icon = (t: number): 'sandwich' | 'jewels' | 'bigsandwich' => {
  const jw = word(J, 'jewels').a, hd = word(J, 'harder').a;
  if (t < M.lunch + 0.2) return 'sandwich'; if (t < 17.3) return 'sandwich'; if (t < jw) return 'sandwich'; if (t < hd - 0.4) return 'jewels'; if (t < M.dont) return 'bigsandwich'; return 'jewels';
};

const RadioTable: React.FC<{f: number; t: number}> = ({f, t}) => (
  <g transform={`translate(${RX + shake(t)} 0)`}>
    <path d="M-16 0 L-14 -58 M16 0 L14 -58" stroke={C.ink} strokeWidth={2.2} /><path d="M-16 0 L-14 -58 M16 0 L14 -58" stroke={C.walnut} strokeWidth={1.4} />
    <rect x={-20} y={-62} width={40} height={4} fill={C.walnut} stroke={C.ink} strokeWidth={0.7} />
    <g transform="translate(0 -77) scale(0.11)"><Radio glow={glow(f, t)} talk={radioTalk(f, t)} /></g>
  </g>
);
const Two: React.FC<{f: number; t: number; o: Partial<Face>; p?: Partial<Pose>; k?: number; cx?: number; cy?: number; sy?: number; cool?: number; bubble?: number}> = ({f, t, o, p = {}, k = 9.6, cx = 8, cy = -110, sy = 860, cool = 0, bubble = 0}) => {
  const hx = 540 + (-26 - cx) * k, hy = sy + (-129 - cy) * k; // his head in px
  return (
    <g>
      <Cam k={k} cx={cx} cy={cy} sy={sy}>
        <Room mouths={[]} grille={0} cool={cool} door={0} bare />
        <RadioTable f={f} t={t} />
        <g transform="translate(-26 0)"><ChairFront /><SeatedFront f={mkFace(J, f, t, o)} p={{...POSE0, breathe: breathe(t), ...p}} /></g>
      </Cam>
      <Px><Thought x={hx + 260} y={hy - 420} s={bubble * 1.45} icon={icon(t)} /></Px>
    </g>
  );
};
const CloseRadio: React.FC<{f: number; t: number}> = ({f, t}) => (
  <g>
    <rect width={1080} height={1920} fill={C.teal} />
    {Array.from({length: 8}, (_, i) => <path key={i} d={`M${i * 150} 0 L${i * 150} 1920`} stroke={C.tealS} strokeWidth={5} />)}
    {Array.from({length: 13}, (_, i) => <path key={'h' + i} d={`M0 ${i * 150} L1080 ${i * 150}`} stroke={C.tealS} strokeWidth={5} />)}
    <rect x={0} y={1260} width={1080} height={60} fill={C.walnut} stroke={C.ink} strokeWidth={8} />
    <g transform={`translate(${540 + shake(t) * 10} 1060) scale(${2.6 + radioTalk(f, t) * 0.06})`}><Radio glow={glow(f, t)} talk={radioTalk(f, t)} /></g>
    {/* sound waves */}
    {[0, 1, 2].map((i) => { const r = radioTalk(f, t); return r > 0.05 && <path key={i} d={`M${880 + i * 50} ${880 - i * 30} q40 ${180 + i * 30} 0 ${360 + i * 60}`} stroke="#fff" strokeWidth={12} fill="none" strokeLinecap="round" opacity={r * (1 - i * 0.25)} />; })}
    {[0, 1, 2].map((i) => { const r = radioTalk(f, t); return r > 0.05 && <path key={'l' + i} d={`M${200 - i * 50} ${880 - i * 30} q-40 ${180 + i * 30} 0 ${360 + i * 60}`} stroke="#fff" strokeWidth={12} fill="none" strokeLinecap="round" opacity={r * (1 - i * 0.25)} />; })}
  </g>
);
const Close: React.FC<{f: number; t: number; o: Partial<Face>; p?: Partial<Pose>; k?: number; cool?: number; boost?: number}> = ({f, t, o, p = {}, k = 24, cool = 0, boost = 1.7}) => (
  <Cam k={k} cx={-26} cy={-127} sy={760}>
    <Room mouths={[]} grille={0} cool={cool} door={0} bare />
    <g transform="translate(-26 0)"><SeatedFront f={mkFace(J, f, t, o, ['dennis'], 'suspect', boost)} p={{...POSE0, breathe: breathe(t), ...p}} /></g>
  </Cam>
);

const Shot: React.FC<{f: number; t: number}> = ({f, t}) => {
  if (t < 3.9) return <Px><Paper2 known={[1, 4]} t={t} heading={['SO FAR', 'TWO WORDS']} /></Px>;
  if (t < M.room) {
    return (
      <Cam k={lerp(13, 17, ease((t - 3.9) / 2.9))} cx={-14} cy={-126} sy={700}>
        <Lounge />
        <g transform="translate(-48 -79)"><LooseMask fold={1} /></g>
        <ChairFront wood />
        <SeatedFront f={mkFace(J, f, t, {smile: t > M.chuckle ? 0.85 : 0.6, lidL: t > M.chuckle ? 0.35 : 0, lidR: t > M.chuckle ? 0.35 : 0, browL: 0.3}, ['dennis'], 'suspect', 1.2)} p={{...POSE0, breathe: breathe(t)}} />
      </Cam>
    );
  }
  if (t < M.min1) return <g><Two f={f} t={t} k={lerp(6.2, 7.6, ease((t - M.room) / 3.3))} cy={-150} sy={1000} o={{smile: 0.5, turn: 0.35, gx: 0.9}} /><Px><Badge t={t - M.room - 0.3} n={3} /></Px></g>;
  const hud = <Hud t={t} clock={[[M.min1, 'MINUTE 1', 1 / 60], [M.min30, 'MINUTE 30', 0.5], [M.hour6, 'HOUR 6', 0.5]]} nerve={[[0, 9], [M.dont, 7], [M.crackle, 4], [M.hour6, 3], [M.reveal + 1.2, 1]]} />;
  if (t < M.lunch) return <g><Two f={f} t={t} o={{smile: 0.45, gx: 0.5, turn: 0.15}} />{hud}</g>;
  // "Lunch. Lunch. A big sandwich."
  if (t < M.think) return <g><Two f={f} t={t} k={11} cy={-118} sy={900} bubble={ease((t - M.lunch) / 0.3)} o={{smile: 0.7, gy: -0.8, gx: 0.4, lidL: 0.25, lidR: 0.25}} />{hud}</g>;
  // lunch, jewels, lunch harder
  if (t < M.dont) {
    const hard = ramp(t, word(J, 'harder').a - 0.4, word(J, 'harder').a);
    return <g><Two f={f} t={t} k={11} cy={-118} sy={900} bubble={1} o={{smile: 0.5 - hard * 0.3, gy: -0.8, strain: hard, lidL: hard * 0.8, lidR: hard * 0.8, browL: -hard, browR: -hard}} />{hud}</g>;
  }
  if (t < M.min30) return <g><CloseRadio f={f} t={t} />{hud}</g>;
  if (t < M.noidea) return <g><Two f={f} t={t} k={lerp(9.6, 12.5, ease((t - M.min30) / 4.4))} cy={-120} sy={860} o={{smile: 0.35, sweat: 0.4, gx: 0.7, turn: 0.3}} />{hud}</g>;
  if (t < M.crackle) return <g><Close f={f} t={t} o={{smile: 0.55, browL: 0.4, gx: -0.1}} />{hud}</g>;
  // crackle; panic
  if (t < M.lala) {
    const pan = ramp(t, 35.0, 35.4);
    if (t < 35.0) return <g><CloseRadio f={f} t={t} />{hud}</g>;
    return <g><Two f={f} t={t} k={11} cy={-118} sy={900} o={{smile: 0, strain: pan, sweat: 1, frown: 0.6, turn: 0.5, gx: 1, browL: 0.8, browR: 0.8}} p={{arms: t > 37.2 ? 'ears' : 'lap'}} />{hud}</g>;
  }
  // "La la la la la la!"
  if (t < M.hour6) return <g><Close f={f} t={t} k={17} boost={2.2} o={{smile: 0.2, strain: 0.9, sweat: 1, lidL: 0.9, lidR: 0.9, browL: -0.6, browR: -0.6}} p={{arms: 'ears'}} />{hud}</g>;
  // hour six: voice gone, the radio isn't
  if (t < M.dont2) return <g><Two f={f} t={t} k={9.6} cool={ramp(t, M.hour6, M.hour6 + 0.8)} o={{smile: 0, sweat: 1, strain: 0.6, lidL: 0.4, lidR: 0.4, tilt: 4, frown: 0.5}} p={{slump: 1.2, arms: 'folded'}} />{hud}</g>;
  if (t < 47.2) return <g><CloseRadio f={f} t={t} />{hud}</g>;
  if (t < M.reveal) return <g><Two f={f} t={t} k={12} cy={-120} sy={880} cool={1} bubble={1} o={{smile: 0, sweat: 1, strain: 1, lidL: 1, lidR: 1, frown: 0.7}} p={{arms: 'ears', slump: 1.2}} />{hud}</g>;
  // "They're under the... no."
  if (t < 52.3) {
    const no = word(J, 'no', 0, 'dennis').a || 51.6;
    return <g><Close f={f} t={t} k={lerp(26, 31, ease((t - M.reveal) / 2.3))} cool={1} boost={2.2} o={{strain: 0.8, sweat: 1, smile: 0, frown: 0.5, gy: 0.4, lidL: 0.3, lidR: 0.3, tooth: false, browL: t > no ? 0.9 : 0, browR: t > no ? 0.9 : 0}} p={{slump: 1.2}} />{hud}</g>;
  }
  if (t < M.tomorrow) return <Px><Paper2 known={[1, 4]} fresh={2} stamp={M.stamp} t={t} /></Px>;
  return <Px><EndCards2 t={t} frame={f} popA={word(J, 'rewinds').a} popB={word(J, 'calendar').a} A={['REWIND', 'ROOM', <ArtRewind f={f} />]} B={['YEAR', 'CALENDAR', <ArtCalendar f={f} />]} /></Px>;
};

export const JewelDirectorDay3: React.FC = () => <Shell J={J} render={(f, t) => <Shot f={f} t={t} />} capY={(t) => (t >= 52.3 || t < 3.9 ? 1585 : 1290)} />;
