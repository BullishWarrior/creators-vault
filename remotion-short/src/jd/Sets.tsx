// Sets for Day 1: the lounge (doorway, wall, table) and the tall tiled room. World cm, y = -height.
import React, {useId} from 'react';
import {C, Shape, Line, Hatch, usePx, clamp, lerp, rng} from './ink';

// ---------- chairs ----------
export const ChairFront: React.FC<{wood?: boolean}> = ({wood}) => {
  const px = usePx(); const m = wood ? C.walnut : '#8A8F8C', s = wood ? C.walnutS : '#5F6462';
  return (
    <g>
      {/* contact shadow thrown left */}
      <ellipse cx={-10} cy={0.5} rx={34} ry={3} fill="#000" opacity={0.18} />
      {[-1, 1].map((k) => <Shape key={'b' + k} d={`M${k * 19.5 - 1.6} -1.5 L${k * 19.5 + 1.6} -1.5 L${k * 19.5 + 1.6} -44 L${k * 19.5 - 1.6} -44Z`} fill={s} w={5} />)}
      {[-1, 1].map((k) => <Shape key={'p' + k} d={`M${k * 23 - 1.8} -46 L${k * 23 + 1.8} -46 L${k * 22.6 + 1.8} -101 C${k * 22.6 + 1.8} -103 ${k * 22.6 - 1.8} -103 ${k * 22.6 - 1.8} -101Z`} fill={m} w={5} />)}
      <Shape d="M-23 -98 L23 -98 L23 -88 L-23 -88Z" fill={m} w={5} />
      {wood && <Shape d="M-23 -80 L23 -80 L23 -75 L-23 -75Z" fill={m} w={4} />}
      <Shape d="M-24.6 -48 L24.6 -48 L24 -43 L-24 -43Z" fill={m} w={5} />
      <path d="M-24 -44.2 L24 -44.2 L24 -43 L-24 -43Z" fill={s} />
      {[-1, 1].map((k) => <Shape key={'f' + k} d={`M${k * 22.4 - 1.9} -43 L${k * 22.4 + 1.9} -43 L${k * 22.2 + 1.7} 0 L${k * 22.2 - 1.7} 0Z`} fill={m} w={5} />)}
      {[-1, 1].map((k) => <rect key={'h' + k} x={k * 22.4 - 1.9} y={-43} width={1.2} height={43} fill={s} opacity={k < 0 ? 0.9 : 0.4} />)}
    </g>
  );
};
export const ChairSide: React.FC<{wood?: boolean}> = ({wood}) => {
  const m = wood ? C.walnut : '#8A8F8C', s = wood ? C.walnutS : '#5F6462';
  return (
    <g>
      <ellipse cx={0} cy={0.5} rx={36} ry={3} fill="#000" opacity={0.18} />
      <Shape d="M-17 0 L-13.6 0 L-13.6 -44 L-17 -44Z" fill={s} w={5} />
      <Shape d="M26 0 L29.4 0 L29.4 -44 L26 -44Z" fill={m} w={5} />
      <Shape d="M-18.4 -104 L-14.6 -104 L-13.2 -44 L-17 -44Z" fill={m} w={5} />
      <Shape d="M-19 -48 L31 -48 L31 -43 L-19 -43Z" fill={m} w={5} />
    </g>
  );
};

// ---------- tile mouths ----------
// appear: 0 = sealed tile crack, 1 = full grin. talk: 0..1 jaw open
export const TileMouth: React.FC<{x: number; y: number; s?: number; appear: number; talk: number; skew?: number; sx?: number; glow?: number}> = ({x, y, s = 1, appear, talk, skew = 0, sx = 1, glow = 0}) => {
  const px = usePx(); const a = clamp(appear); if (a <= 0.01) return null;
  const w = 6.4 * (0.35 + 0.65 * a), op = 0.6 + talk * 3.6;
  const up = `M${-w} 0 Q${-w * 0.5} ${-2.2 * a} 0 ${-1.6 * a} Q${w * 0.5} ${-2.2 * a} ${w} 0`;
  const lo = `Q${w * 0.55} ${(2.6 + op) * a} 0 ${(3.0 + op) * a} Q${-w * 0.55} ${(2.6 + op) * a} ${-w} 0`;
  const id = useId().replace(/:/g, '');
  return (
    <g transform={`translate(${x} ${y}) skewY(${skew}) scale(${s * sx} ${s})`}>
      {glow > 0 && <ellipse cx={0} cy={1} rx={w * 1.6} ry={6} fill={C.gold} opacity={0.18 * glow} />}
      {/* raised ceramic lips */}
      <path d={`M${-w - 1.4} -0.2 Q${-w * 0.5} ${-3.6 * a} 0 ${-2.9 * a} Q${w * 0.5} ${-3.6 * a} ${w + 1.4} -0.2 Q${w * 0.6} ${(4.4 + op) * a} 0 ${(4.8 + op) * a} Q${-w * 0.6} ${(4.4 + op) * a} ${-w - 1.4} -0.2Z`} fill={C.tealS} stroke={C.ink} strokeWidth={px(5)} strokeLinejoin="round" />
      <path d={`M${-w - 1.2} 0 Q0 ${-2.6 * a} ${w + 1.2} 0`} fill="none" stroke="#fff" strokeWidth={px(2)} opacity={0.25} />
      <clipPath id={id}><path d={up + ' ' + lo + 'Z'} /></clipPath>
      <path d={up + ' ' + lo + 'Z'} fill={C.ink} />
      <g clipPath={`url(#${id})`}>
        <rect x={-w} y={-2.4 * a} width={w * 2} height={1.6 * a + 0.4} fill={C.ivory} />
        {[-0.6, -0.2, 0.2, 0.6].map((k, i) => <line key={i} x1={k * w} x2={k * w} y1={-3} y2={0.2} stroke={C.ivoryS} strokeWidth={px(1.5)} />)}
        <rect x={-w} y={(1.6 + op) * a} width={w * 2} height={1.4} fill={C.ivory} opacity={talk > 0.15 ? 1 : 0} />
        <ellipse cx={0} cy={(2.6 + op) * a} rx={w * 0.45} ry={1.2 * a} fill="#6E2F35" opacity={talk > 0.1 ? 1 : 0} />
      </g>
      <path d={up + ' ' + lo + 'Z'} fill="none" stroke={C.ink} strokeWidth={px(4)} strokeLinejoin="round" />
    </g>
  );
};

// ---------- the room ----------
export type MouthSpec = {x: number; y: number; s: number; skew?: number; sx?: number};
export const MOUTHS: MouthSpec[] = [
  {x: -27, y: -140, s: 0.9}, {x: 40, y: -102, s: 0.95}, {x: -47, y: -82, s: 0.95}, {x: 45, y: -62, s: 0.95}, {x: -26, y: -186, s: 0.9}, {x: 46, y: -28, s: 0.85},
  {x: -101, y: -124, s: 1.15, skew: -26, sx: 0.55}, {x: 103, y: -116, s: 1.15, skew: 26, sx: 0.55}, {x: 16, y: -130, s: 0.72},
];
const RT = rng(5); const CRACKS = Array.from({length: 26}, () => [Math.floor(RT() * 10) - 5, Math.floor(RT() * 20), RT()]);
export const Room: React.FC<{mouths: {appear: number; talk: number; glow?: number}[]; grille: number; cool: number; door: number; bulb?: number; skipMouth8?: boolean; bare?: boolean}> = ({mouths, grille, cool, door, bulb = 1, skipMouth8, bare}) => {
  const px = usePx(); const id = useId().replace(/:/g, ''); const T = 15;
  const grout: string[] = [];
  for (let x = -75; x <= 75.01; x += T) grout.push(`M${x} -300 L${x} 0`);
  for (let y = 0; y >= -300; y -= T) grout.push(`M-75 ${y} L75 ${y}`);
  // side walls in perspective: back edge x=±75, front edge x=±150; heights scale up toward us
  const side = (k: number) => {
    const g: string[] = []; const N = 7;
    for (let i = 0; i <= N; i++) { const u = i / N, d = u * u * 0.6 + u * 0.4; const x = k * lerp(75, 150, d); g.push(`M${x} ${lerp(-300, -380, d)} L${x} ${lerp(0, 40, d)}`); }
    for (let y = 0; y >= -300; y -= T) { const r = y / -300; g.push(`M${k * 75} ${y} L${k * 150} ${lerp(40, -380, r)}`); }
    return g.join('');
  };
  const floorG: string[] = [];
  for (let x = -75; x <= 75.01; x += T) floorG.push(`M${x} 0 L${x * 2} 40`);
  [0, 7, 16, 27, 40].forEach((y) => floorG.push(`M${-75 - y * 1.875} ${y} L${75 + y * 1.875} ${y}`));
  const slots = Array.from({length: 5}, (_, i) => i);
  return (
    <g>
      <defs><clipPath id={`${id}w`}><rect x={-75} y={-300} width={150} height={300} /></clipPath></defs>
      {/* back wall */}
      <rect x={-75} y={-300} width={150} height={300} fill={C.teal} />
      <rect x={-75} y={-300} width={150} height={300} fill={`url(#${id}lg)`} />
      <linearGradient id={`${id}lg`} x1="1" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff" stopOpacity={0.16} /><stop offset="0.6" stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={0.18} /></linearGradient>
      <path d={grout.join('')} stroke={C.tealS} strokeWidth={px(3)} />
      {CRACKS.map(([cx, cy, r], i) => <path key={i} d={`M${cx * T + 2} ${-cy * T - 3} l${2 + r * 3} ${1.4} l${1} ${2 + r}`} stroke={C.tealS} strokeWidth={px(1.6)} fill="none" opacity={0.6} />)}
      {Array.from({length: 10}, (_, i) => <path key={'s' + i} d={`M${-75 + i * T + 1.2} ${-300} L${-75 + i * T + 1.2} 0`} stroke="#fff" strokeWidth={px(1.4)} opacity={0.12} />)}
      {/* side walls, darker; floor; ceiling */}
      {[-1, 1].map((k) => (
        <g key={k}>
          <path d={`M${k * 75} 0 L${k * 75} -300 L${k * 150} -380 L${k * 150} 40Z`} fill={k < 0 ? C.tealS : C.teal} />
          <path d={side(k)} stroke={k < 0 ? '#324947' : C.tealS} strokeWidth={px(3)} />
          <path d={`M${k * 75} 0 L${k * 75} -300`} stroke={C.ink} strokeWidth={px(5)} />
        </g>
      ))}
      <path d="M-75 0 L75 0 L150 40 L-150 40Z" fill="#5E6E6A" />
      <path d={floorG.join('')} stroke="#46534F" strokeWidth={px(3)} />
      <path d="M-75 -300 L75 -300 L150 -380 L-150 -380Z" fill="#6F8784" />
      <path d="M-75 0 L75 0" stroke={C.ink} strokeWidth={px(5)} />
      {/* steel door on the left wall */}
      {!bare && <g>
        <path d={`M-92 6 L-92 -196 L${lerp(-92, -128, 1 - door) + 0} ${lerp(-196, -236, 1 - door)} L${lerp(-92, -128, 1 - door)} ${lerp(6, 20, 1 - door)}Z`} fill="#1A2428" />
        <Shape d={`M-92 6 L-92 -196 L-128 -236 L-128 20Z`} fill="none" w={6} />
        <Shape d={`M-92 6 L-92 -196 L${lerp(-92, -128, door)} ${lerp(-196, -236, door)} L${lerp(-92, -128, door)} ${lerp(6, 20, door)}Z`} fill="#8A9592" w={6} />
        <circle cx={lerp(-92, -122, door)} cy={lerp(-92, -104, door)} r={1.8} fill={C.gold} stroke={C.ink} strokeWidth={px(3)} />
      </g>}
      {/* speaker grille, its slots curl into a smile */}
      {!bare && <g transform="translate(48 -140)">
        <Shape d="M-13 -9 L13 -9 Q15 -9 15 -7 L15 7 Q15 9 13 9 L-13 9 Q-15 9 -15 7 L-15 -7 Q-15 -9 -13 -9Z" fill="#9AA5A2" w={6} />
        <path d="M-13 -8 L13 -8 L13 -6 L-13 -6Z" fill="#fff" opacity={0.3} />
        {slots.map((i) => { const y = -5.4 + i * 2.7, c = grille * (2.6 - Math.abs(i - 2) * 0.4) * (i >= 2 ? 1 : 0.6); return <path key={i} d={`M-10.5 ${y} Q0 ${y + c * 2} 10.5 ${y}`} stroke={C.ink} strokeWidth={px(5)} strokeLinecap="round" fill="none" />; })}
        {[-12, 12].map((x) => <circle key={x} cx={x} cy={-6.6} r={0.8} fill={C.ink} />)}
      </g>}
      {/* mouths */}
      {MOUTHS.map((m, i) => (i === 8 && skipMouth8) ? null : <TileMouth key={i} x={m.x} y={m.y} s={m.s} skew={m.skew} sx={m.sx} appear={mouths[i]?.appear ?? 0} talk={mouths[i]?.talk ?? 0} glow={mouths[i]?.glow} />)}
      {/* bulb */}
      <g>
        <path d="M0 -300 L0 -206" stroke={C.ink} strokeWidth={px(3)} />
        <Shape d="M-3 -207 L3 -207 L3 -203 L-3 -203Z" fill="#555" w={4} />
        <circle cx={0} cy={-197.5} r={6} fill={bulb > 0.5 ? '#FFF2C4' : '#CFC8B2'} stroke={C.ink} strokeWidth={px(5)} />
        {bulb > 0.5 && <circle cx={0} cy={-197.5} r={22} fill="#FFF2C4" opacity={0.12} />}
      </g>
      {/* cooler light at hour six */}
      {cool > 0 && <rect x={-200} y={-420} width={400} height={480} fill="#2A4B6B" opacity={0.22 * cool} style={{mixBlendMode: 'multiply'}} />}
    </g>
  );
};

// looking straight up: ceiling tiles, the bulb toward us and one huge mouth
export const Ceiling: React.FC<{appear: number; talk: number}> = ({appear, talk}) => {
  const px = usePx(); const g: string[] = [];
  for (let x = -90; x <= 90; x += 15) g.push(`M${x} -160 L${x} 160`);
  for (let y = -150; y <= 150; y += 15) g.push(`M-90 ${y} L90 ${y}`);
  return (
    <g>
      <rect x={-100} y={-170} width={200} height={340} fill="#6F8784" />
      <path d={g.join('')} stroke={C.tealS} strokeWidth={px(3)} />
      <circle cx={0} cy={0} r={60} fill="#FFF2C4" opacity={0.1} />
      <TileMouth x={0} y={28} s={5.2} appear={appear} talk={talk} />
      <g transform="translate(0 -62)">
        <circle r={9} fill="#FFF2C4" stroke={C.ink} strokeWidth={px(6)} />
        <circle r={4} fill="none" stroke={C.ink} strokeWidth={px(3)} />
        <circle r={34} fill="#FFF2C4" opacity={0.15} />
      </g>
    </g>
  );
};

// ---------- the lounge ----------
export const Lounge: React.FC<{night?: boolean; table?: boolean}> = ({night, table = true}) => {
  const px = usePx(); const id = useId().replace(/:/g, '');
  return (
    <g>
      <rect x={-260} y={-320} width={520} height={320} fill={C.plaster} />
      <linearGradient id={`${id}g`} x1="1" y1="0" x2="0" y2="0.6"><stop offset="0" stopColor="#fff" stopOpacity={0.2} /><stop offset="1" stopColor="#000" stopOpacity={0.12} /></linearGradient>
      <rect x={-260} y={-320} width={520} height={320} fill={`url(#${id}g)`} />
      {/* wallpaper stripe + dado */}
      {Array.from({length: 26}, (_, i) => <rect key={i} x={-260 + i * 20} y={-320} width={7} height={230} fill={C.plasterS} opacity={0.35} />)}
      <Shape d="M-260 -92 L260 -92 L260 -86 L-260 -86Z" fill={C.walnut} w={4} />
      <Shape d="M-260 -12 L260 -12 L260 0 L-260 0Z" fill={C.walnut} w={5} />
      <path d="M-260 -3 L260 -3" stroke={C.walnutS} strokeWidth={px(3)} />
      <rect x={-260} y={0} width={520} height={60} fill="#6A4532" />
      {[6, 15, 27, 42].map((y, i) => <path key={i} d={`M-260 ${y} L260 ${y}`} stroke={C.walnutS} strokeWidth={px(2.5)} />)}
      {/* framed picture: hills */}
      <g transform="translate(34 -170)">
        <Shape d="M-24 -18 L24 -18 L24 18 L-24 18Z" fill={C.gold} w={6} />
        <Shape d="M-20 -14 L20 -14 L20 14 L-20 14Z" fill="#BFD6D4" w={3} />
        <path d="M-20 6 Q-8 -6 4 4 Q12 -2 20 3 L20 14 L-20 14Z" fill="#7F9C6A" stroke={C.ink} strokeWidth={px(2.5)} />
        <circle cx={10} cy={-6} r={3} fill={C.ivory} />
        <path d="M-24 18 L-20 22 L28 22 L24 18Z" fill="#000" opacity={0.15} />
      </g>
      {/* wall sconce */}
      <g transform="translate(-70 -175)">
        <Shape d="M-5 0 L5 0 L7 -10 L-7 -10Z" fill={C.ivory} w={4} />
        <rect x={-1} y={0} width={2} height={6} fill={C.goldS} />
        {night && <circle r={26} cy={-5} fill="#FFE4A6" opacity={0.18} />}
      </g>
      {table && (
        <g transform="translate(-54 0)">
          <ellipse cx={-6} cy={0.5} rx={22} ry={2.4} fill="#000" opacity={0.2} />
          <Shape d="M-22 -75 L22 -75 L22 -71 L-22 -71Z" fill={C.walnut} w={5} />
          <Shape d="M-19 -71 L-16 -71 L-16 0 L-19 0Z" fill={C.walnutS} w={4} />
          <Shape d="M16 -71 L19 -71 L19 0 L16 0Z" fill={C.walnut} w={4} />
          <path d="M-22 -72.4 L22 -72.4" stroke={C.walnutS} strokeWidth={px(2)} />
        </g>
      )}
      {night && <rect x={-260} y={-320} width={520} height={400} fill="#1E2A44" opacity={0.42} style={{mixBlendMode: 'multiply'}} />}
    </g>
  );
};

// doorway (204 tall) seen from inside the lounge; door swings into frame
export const Doorway: React.FC<{open: number}> = ({open}) => {
  const px = usePx(); const w = 46;
  return (
    <g>
      <rect x={-w} y={-204} width={w * 2} height={204} fill={C.night} />
      <circle cx={24} cy={-170} r={7} fill={C.ivory} opacity={0.85} />
      <path d={`M${-w} -60 L${w} -60 L${w} 0 L${-w} 0Z`} fill={C.nightL} opacity={0.5} />
      <path d={`M${-w} -60 Q0 -70 ${w} -58`} stroke="#22304A" strokeWidth={px(3)} fill="none" />
    </g>
  );
};
export const DoorLeaf: React.FC<{open: number}> = ({open}) => {
  const px = usePx(); const w = 46; const x2 = lerp(w, -w - 30, open); const flare = open * 10;
  return (
    <g>
      <Shape d={`M${-w} -204 L${x2} ${-204 - flare} L${x2} ${flare * 0.5} L${-w} 0Z`} fill={C.walnut} w={6} />
      <Shape d={`M${lerp(-w + 8, x2 + 8 * Math.sign(x2 + w), 0.5) * 0 + (-w + (x2 + w) * 0.15)} -186 L${-w + (x2 + w) * 0.85} ${-186 - flare * 0.8} L${-w + (x2 + w) * 0.85} ${-112 - flare * 0.4} L${-w + (x2 + w) * 0.15} -112Z`} fill={C.walnutS} w={3} />
      <circle cx={-w + (x2 + w) * 0.88} cy={-98 - flare * 0.3} r={2} fill={C.gold} stroke={C.ink} strokeWidth={px(3)} />
    </g>
  );
};
export const DoorFrame: React.FC = () => (
  <g>
    <Shape d="M-54 0 L-46 0 L-46 -204 L46 -204 L46 0 L54 0 L54 -212 L-54 -212Z" fill={C.ivory} w={6} />
  </g>
);
