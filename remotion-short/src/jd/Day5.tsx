// Jewel Director • Day 5 "The dream auction" — finale: under the old blue sofa.
import React from 'react';
import J0 from './day5.json';
import {C, Cam, KCtx, clamp, lerp, ease, eOut, ramp} from './ink';
import {POSE0, Face, SeatedFront, StandingFront, LooseMask} from './Dennis';
import {Room, Lounge, ChairFront} from './Sets';
import {Px, FONT, YourHand} from './Inserts';
import {DayJ, Shell, Hud, Paper2, Sofa, Tray, mkFace, word, Badge} from './Kit2';

const J = J0 as unknown as DayJ;
export const JD5_FRAMES = J.frames;
const M = J.marks;
const breathe = (t: number) => Math.sin(t * 1.6);
const sold1 = word(J, 'sold').a, sold2 = word(J, 'sold', 1).a;

// ---------- the dream stage (px) ----------
const Gavel: React.FC<{t: number}> = ({t}) => {
  const hit = (b: number) => { const u = (t - b + 0.12) / 0.12; return u < 0 ? 0 : u < 1 ? u : Math.max(0, 1 - (t - b) / 0.35); };
  const down = Math.max(hit(sold1), hit(sold2));
  const up = t > M.gavelup ? eOut((t - M.gavelup) / 0.5) : 0;
  const ang = -25 + down * 55 - up * 45 + (t > M.wait ? Math.sin(t * 30) * 2 : 0);
  return (
    <g transform="translate(800 1150) scale(0.85)">
      <rect x={-110} y={0} width={220} height={260} fill={C.walnut} stroke={C.ink} strokeWidth={9} />
      <rect x={-110} y={0} width={220} height={40} fill={C.walnutS} stroke={C.ink} strokeWidth={9} />
      <ellipse cx={-30} cy={-6} rx={46} ry={12} fill={C.walnutS} stroke={C.ink} strokeWidth={6} />
      <g transform={`translate(60 -20) rotate(${ang})`}>
        <rect x={-150} y={-12} width={160} height={24} rx={8} fill={C.walnut} stroke={C.ink} strokeWidth={7} />
        <rect x={-210} y={-44} width={70} height={88} rx={14} fill={C.walnut} stroke={C.ink} strokeWidth={8} />
        <rect x={-196} y={-44} width={14} height={88} fill={C.gold} stroke={C.ink} strokeWidth={4} />
      </g>
      {down > 0.85 && [0, 1, 2, 3].map((i) => <path key={i} d={`M${-40 + i * 30 - 40} -40 l${-20 + i * 14} -40`} stroke="#fff" strokeWidth={8} strokeLinecap="round" />)}
    </g>
  );
};
const Stage: React.FC<{t: number; f: number; lot: number; children?: React.ReactNode}> = ({t, f, lot, children}) => (
  <g>
    <rect width={1080} height={1920} fill="#5E1720" />
    {Array.from({length: 12}, (_, i) => <path key={i} d={`M${i * 96 + 20} 0 q${Math.sin(f / 20 + i) * 8 + 30} 960 0 1920`} stroke="#7A1F2B" strokeWidth={36} fill="none" />)}
    <path d="M0 0 L1080 0 L1080 160 Q810 260 540 170 Q270 260 0 160Z" fill="#7A1F2B" stroke={C.ink} strokeWidth={9} />
    {Array.from({length: 9}, (_, i) => <circle key={i} cx={60 + i * 120} cy={170 + Math.sin(i) * 20} r={10} fill={C.gold} stroke={C.ink} strokeWidth={4} />)}
    <path d="M540 0 L300 1400 L780 1400Z" fill="#FFF2C4" opacity={0.16} />
    <ellipse cx={540} cy={1400} rx={260} ry={46} fill="#FFF2C4" opacity={0.25} />
    {/* pedestal */}
    <rect x={380} y={1180} width={320} height={260} fill={C.ivory} stroke={C.ink} strokeWidth={9} />
    <rect x={350} y={1150} width={380} height={44} fill={C.ivoryS} stroke={C.ink} strokeWidth={9} />
    <rect x={350} y={1420} width={380} height={40} fill={C.ivoryS} stroke={C.ink} strokeWidth={9} />
    <rect x={0} y={1460} width={1080} height={460} fill="#3A1A20" />
    <path d="M0 1460 L1080 1460" stroke={C.ink} strokeWidth={10} />
    {/* lot card */}
    <g transform={`translate(290 520) rotate(-6)`}>
      <rect x={-120} y={-60} width={240} height={120} rx={10} fill={C.cream} stroke={C.ink} strokeWidth={8} />
      <text x={0} y={26} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={70} fill={C.ink}>LOT {lot}</text>
    </g>
    {children}
    <Gavel t={t} />
  </g>
);
const Sold: React.FC<{age: number}> = ({age}) => age < 0 || age > 1.6 ? null : (
  <g transform={`translate(540 760) rotate(-8) scale(${age < 0.08 ? lerp(1.7, 0.95, age / 0.08) : 1})`}>
    <rect x={-250} y={-90} width={500} height={180} rx={14} fill="none" stroke={C.red} strokeWidth={18} />
    <text x={0} y={52} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={150} fill={C.red} letterSpacing={4}>SOLD</text>
  </g>
);
// cloud edge: this is a dream
const DreamEdge: React.FC<{f: number}> = ({f}) => (
  <g>
    {Array.from({length: 26}, (_, i) => { const a = (i / 26) * Math.PI * 2; const r = 1240 + Math.sin(f / 9 + i) * 20; return <circle key={i} cx={540 + Math.cos(a) * r * 0.66} cy={960 + Math.sin(a) * r} r={230} fill="#EDE6F2" stroke={C.ink} strokeWidth={8} />; })}
  </g>
);
const Zs: React.FC<{t: number; x: number; y: number}> = ({t, x, y}) => (
  <g>{[0, 1, 2].map((i) => { const u = ((t * 0.6 + i / 3) % 1); return <text key={i} x={x + u * 120} y={y - u * 260} fontFamily={FONT} fontWeight={900} fontSize={60 + u * 50} fill="#fff" stroke={C.ink} strokeWidth={6} paintOrder="stroke" opacity={1 - u}>Z</text>; })}</g>
);
const Pin: React.FC = () => <g transform="translate(540 1060)"><circle r={86} fill={C.gold} stroke={C.ink} strokeWidth={9} /><circle r={60} fill="none" stroke={C.goldS} strokeWidth={8} /><text y={36} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={100} fill={C.ink}>D</text></g>;
const inWorld = (k: number, x: number, y: number, el: React.ReactNode) => <KCtx.Provider value={k}><g transform={`translate(${x} ${y}) scale(${k})`}>{el}</g></KCtx.Provider>;

const Seated: React.FC<{f: number; t: number; o: Partial<Face>; k?: number; cy?: number; sy?: number; cool?: number}> = ({f, t, o, k = 9, cy = -120, sy = 900, cool = 0}) => (
  <Cam k={k} cx={0} cy={cy} sy={sy}>
    <Room mouths={[]} grille={0} cool={cool} door={0} bare />
    <ChairFront />
    <SeatedFront f={mkFace(J, f, t, o)} p={{...POSE0, breathe: breathe(t)}} />
  </Cam>
);

const Shot: React.FC<{f: number; t: number}> = ({f, t}) => {
  if (t < M.room) return <Px><Paper2 known={[1, 2, 3, 4]} t={t} heading={['ONE WORD', 'LEFT']} /></Px>;
  const hud = <Hud t={t} clock={[[M.room + 2.2, 'MINUTE 1', 1 / 60], [M.lot1, 'HOUR 1', 1 / 12], [M.lot3, 'HOUR 4', 4 / 12], [M.wait, 'HOUR 8', 8 / 12]]} nerve={[[0, 9], [M.wait, 3], [M.reveal, 1]]} />;
  // the room; DAY 5; he nods off
  if (t < 9.0) {
    const sleep = ramp(t, M.asleep, M.asleep + 1.4);
    return (
      <g>
        <Seated f={f} t={t} k={lerp(7, 11, ease((t - M.room) / 4.3))} cy={-128} o={{smile: 0.5 - sleep * 0.3, lidL: sleep, lidR: sleep, tilt: sleep * 8, chin: -sleep * 0.6}} />
        {sleep > 0.8 && <Px><Zs t={t} x={640} y={640} /></Px>}
        {t < M.room + 2.2 ? <Px><Badge t={t - M.room - 0.3} n={5} /></Px> : hud}
      </g>
    );
  }
  // the bidding starts: dream opens
  if (t < M.lot1) {
    const u = ease((t - 9.0) / 1.2);
    return (
      <g>
        <Stage t={t} f={f} lot={1}><Pin /></Stage>
        <g opacity={1 - u}><Seated f={f} t={t} k={11} cy={-128} o={{smile: 0.2, lidL: 1, lidR: 1, tilt: 8, chin: -0.6}} /></g>
        <DreamEdge f={f} />{hud}
      </g>
    );
  }
  // lot one: the gold pin
  if (t < M.lot2) return <g><Stage t={t} f={f} lot={1}><Pin /></Stage><Px><Sold age={t - sold1} /></Px><DreamEdge f={f} />{hud}</g>;
  // lot two: the lucky mask; he sleeps through all of it
  const sleeps = word(J, 'sleeps').a - 0.2;
  if (t < sleeps) return <g><Stage t={t} f={f} lot={2}>{inWorld(9, 540, 1140, <g transform="scale(1.4)"><LooseMask fold={1} /></g>)}</Stage><Px><Sold age={t - sold2} /></Px><DreamEdge f={f} />{hud}</g>;
  if (t < M.lot3) return <g><Seated f={f} t={t} k={13} cy={-126} o={{smile: 0.45, lidL: 1, lidR: 1, tilt: 8, chin: -0.6}} /><Px><Zs t={t} x={640} y={600} /></Px>{hud}</g>;
  // lot three: something old, something blue, something you sit on
  if (t < 27.9) {
    const peek = ramp(t, word(J, 'blue').a, word(J, 'blue').a + 0.3);
    const sit = word(J, 'sit').a; const push = ease((t - sit) / 1.5);
    return (
      <g>
        <g transform={`translate(540 1100) scale(${lerp(1, 1.25, push)}) translate(-540 -1100)`}>
          <Stage t={t} f={f} lot={3}>
            <g transform="translate(540 1150)">
              <path d="M-300 0 C-310 -120 -260 -230 -160 -250 C-60 -270 60 -270 160 -250 C260 -230 310 -120 300 0Z" fill="#F4F0E6" stroke={C.ink} strokeWidth={9} />
              <path d={`M200 0 L300 0 L${300 - peek * 4} ${-60 * peek} Z`} fill="#3D5C8C" stroke={C.ink} strokeWidth={6} />
              {[-180, -60, 60, 180].map((x) => <path key={x} d={`M${x} -240 Q${x + 20} -120 ${x - 10} 0`} stroke={C.ivoryS} strokeWidth={8} fill="none" />)}
              <path d="M-220 -30 Q-140 -50 -60 -32" stroke={C.ivoryS} strokeWidth={6} fill="none" />
            </g>
          </Stage>
        </g>
        <DreamEdge f={f} />{hud}
      </g>
    );
  }
  // "Wait. Wait, wait, wait."
  if (t < M.reveal) return <g><Seated f={f} t={t} k={24} cy={-128} sy={760} o={{smile: 0, strain: 0.9, sweat: 1, browL: 1, browR: 1, frown: 0.4, lidL: 1 - ramp(t, M.wait - 0.2, M.wait), lidR: 1 - ramp(t, M.wait - 0.2, M.wait)}} />{hud}</g>;
  // "Sofa! Not the sofa!" — the cloth slides away
  if (t < 32.45) {
    const off = ease((t - word(J, 'sofa', 0, 'dennis').a) / 0.6);
    return (
      <g>
        <Stage t={t} f={f} lot={3}>
          {inWorld(3.4, 540, 1160, <Sofa />)}
          <g transform={`translate(${540 + off * 900} ${1150 - off * 200}) rotate(${off * 40})`}><path d="M-300 0 C-310 -120 -260 -230 -160 -250 C-60 -270 60 -270 160 -250 C260 -230 310 -120 300 0Z" fill="#F4F0E6" stroke={C.ink} strokeWidth={9} /></g>
        </Stage>
        <g transform="translate(140 1680) scale(0.55)">{inWorld(12, 0, 0, <StandingFront f={mkFace(J, f, t, {smile: 0, strain: 1, sweat: 1, browL: 1, browR: 1, turn: 0.5, gx: 1})} p={{...POSE0, arms: 'ears'}} />)}</g>
        <DreamEdge f={f} />{hud}
      </g>
    );
  }
  if (t < M.home) return <Px><Paper2 known={[1, 2, 3, 4]} fresh={5} stamp={M.stamp} t={t} /></Px>;
  // home: the sofa in your lounge
  if (t < M.under) {
    const u = ease((t - M.home) / (M.under - M.home));
    return (
      <Cam k={lerp(6, 8, u)} cx={lerp(10, 30, u)} cy={lerp(-110, -70, u)} sy={1000}>
        <Lounge />
        <g transform="translate(-48 -79)"><LooseMask fold={1} /></g>
        <g transform="translate(70 0)"><Sofa /></g>
      </Cam>
    );
  }
  // under the old blue sofa: your hand slides the tray out
  if (t < M.jewels) {
    const pull = ease((t - M.under - 0.3) / 1.2);
    return (
      <g>
        <Cam k={5} cx={0} cy={-40} sy={800}>
          <Lounge table={false} />
          <rect x={-200} y={40} width={400} height={200} fill="#6A4532" />
          {[60, 85, 115, 150].map((y) => <path key={y} d={`M-200 ${y} L200 ${y}`} stroke={C.walnutS} strokeWidth={0.5} />)}
          <Sofa lift={1} />
          <g transform={`translate(0 ${lerp(-4, 14, pull)}) scale(${lerp(1.4, 2.8, pull)})`}><Tray /></g>
        </Cam>
        <Px><rect x={507} y={lerp(1040, 1150, pull) + 400} width={66} height={1000} fill={C.sleeve} stroke={C.ink} strokeWidth={5} /><YourHand x={540} y={lerp(1040, 1150, pull)} rot={180} s={0.55} grip={1} /></Px>
      </g>
    );
  }
  // every last jewel
  if (t < M.question) return <g><rect width={1080} height={1920} fill="#6A4532" /><Cam k={26} cx={0} cy={-4} sy={900}><Tray /></Cam>{[[300, 820], [760, 900], [560, 1100], [420, 1040], [700, 780]].map(([x, y], i) => { const s = Math.max(0, Math.sin((t - M.jewels) * 6 + i * 1.3)); return <path key={i} d={`M${x} ${y - 40 * s} L${x + 10 * s} ${y} L${x} ${y + 40 * s} L${x - 10 * s} ${y}Z M${x - 40 * s} ${y} L${x} ${y - 10 * s} L${x + 40 * s} ${y} L${x} ${y + 10 * s}Z`} fill="#fff" />; })}</g>;
  // one question
  if (t < M.table) return <Seated f={f} t={t} k={lerp(20, 26, ease((t - M.question) / 4))} cy={-128} sy={760} o={{smile: t > M.maskback ? 0.6 : 0.2, browL: t > M.maskback ? 0.8 : 0.3, browR: t > M.maskback ? 0.8 : 0.3, gy: -0.2, sweat: 0.5, tooth: true}} />;
  // the mask on your table. "No."
  if (t < 46.9) return <Cam k={lerp(22, 25, ease((t - M.table) / 1.0))} cx={-54} cy={-82} sy={1000}><Lounge /><g transform="translate(-48 -79)"><LooseMask fold={1} /></g></Cam>;
  const age = t - 46.9;
  return (
    <Px>
      <Paper2 known={[1, 2, 3, 4, 5]} t={t} heading={['CASE', 'CLOSED']} />
      <g transform={`translate(540 860) rotate(-10) scale(${age < 0.1 ? lerp(1.8, 1, age / 0.1) : 1})`} opacity={clamp(age / 0.05)}>
        <rect x={-360} y={-110} width={720} height={220} rx={18} fill={C.cream} stroke={C.red} strokeWidth={20} />
        <text x={0} y={60} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={170} fill={C.red} letterSpacing={2}>THE END</text>
      </g>
    </Px>
  );
};

export const JewelDirectorDay5: React.FC = () => <Shell J={J} render={(f, t) => <Shot f={f} t={t} />} capY={(t) => ((t >= 32.45 && t < M.home) || t < M.room || t > M.table ? 1585 : 1290)} />;
