// Pisa, two ways: 1178 as a fresco (muted pigment, brown outlines, plaster) and today in clean ink.
// Px space 1080×1920. Layers slide by camX × depth: sky 0.03, hills 0.15, city 0.35, square 0.6, ground 1, foreground 1.5.
import React from 'react';
import {rng} from '../jd/ink';
import {Plaster} from './Eras';

type Sty = 'fresco' | 'ink';
const P = {
  fresco: {line: '#6E4D35', lw: 3.5, marble: '#EFE6D2', marbleS: '#CFC0A2', marbleD: '#A99878', gallery: '#7C6A55', roof: '#B9643F', roofS: '#8E472B', stripe: '#9AA39C',
    sky: '#8FB3C2', skyH: '#EEDDB6', cloud: '#F2EAD6', hill1: '#A9B08A', hill2: '#8E9A70', hill3: '#77845B', cypress: '#5E6B46', house: '#E3CFA6', wall: '#D2AC74', wallS: '#B48E5A',
    lawn: '#A8AE78', lawnS: '#949A64', path: '#D8BC8A', wood: '#8A6440', woodS: '#6A4A2E', rope: '#B59A6A', flower: '#B9583F'},
  ink: {line: '#241F28', lw: 6, marble: '#F6F0E2', marbleS: '#DCD1BA', marbleD: '#B9AC91', gallery: '#55504E', roof: '#C9603C', roofS: '#9A4429', stripe: '#8C96A0',
    sky: '#7FC0E8', skyH: '#CDEBF7', cloud: '#FFFFFF', hill1: '#9CCB86', hill2: '#7DB26A', hill3: '#5E9852', cypress: '#3F7A45', house: '#F1DDB0', wall: '#E6C188', wallS: '#C79D60',
    lawn: '#6DBB55', lawnS: '#5AA645', path: '#E8D7B2', wood: '#7A5236', woodS: '#5A3A25', rope: '#C9A86A', flower: '#E2453C'},
};
const L: React.FC<{camX: number; d: number; children: React.ReactNode}> = ({camX, d, children}) => <g transform={`translate(${-camX * d} 0)`}>{children}</g>;

// ---------- the tower, properly: blind-arcade base, six galleries of columns, bell chamber ----------
export const BellTower: React.FC<{x: number; y: number; floors: number; lean: number; curve: number; s?: number; sty: Sty; bell?: boolean}> = ({x, y, floors, lean, curve, s = 1, sty, bell}) => {
  const c = P[sty]; const W = 150; const out: React.ReactNode[] = []; let cx = 0, cy = 0, ang = lean;
  const total = floors + (bell && floors >= 7 ? 1 : 0);
  for (let i = 0; i < total; i++) {
    const isBell = bell && i === 7; const base = i === 0; const w = isBell ? W * 0.72 : W; const h = base ? 92 : isBell ? 58 : 62;
    const n = base ? 5 : isBell ? 5 : 8; const aw = w / n;
    out.push(
      <g key={i} transform={`translate(${cx} ${cy}) rotate(${ang})`}>
        <rect x={-w / 2} y={-h} width={w} height={h} fill={c.marble} stroke={c.line} strokeWidth={c.lw} />
        {/* gallery shadow behind the columns */}
        {!base && <rect x={-w / 2 + 4} y={-h + 10} width={w - 8} height={h - 16} fill={c.gallery} opacity={0.55} />}
        {Array.from({length: n}, (_, j) => {
          const ax = -w / 2 + aw * j;
          return base ? (
            <g key={j}><path d={`M${ax + 5} -4 L${ax + 5} ${-h + 30} Q${ax + aw / 2} ${-h + 8} ${ax + aw - 5} ${-h + 30} L${ax + aw - 5} -4`} fill={c.marbleS} stroke={c.line} strokeWidth={c.lw * 0.6} />
              <rect x={ax + aw / 2 - 3} y={-h + 34} width={6} height={h - 38} fill={c.marble} stroke={c.line} strokeWidth={c.lw * 0.4} /></g>
          ) : (
            <g key={j}>
              <path d={`M${ax} ${-h + 22} Q${ax + aw / 2} ${-h + 6} ${ax + aw} ${-h + 22}`} stroke={c.line} strokeWidth={c.lw * 0.6} fill="none" />
              <rect x={ax + aw - 3} y={-h + 20} width={6} height={h - 26} fill={c.marble} stroke={c.line} strokeWidth={c.lw * 0.45} />
            </g>
          );
        })}
        {/* left-side shading: light comes from the right */}
        <rect x={-w / 2} y={-h} width={w * 0.2} height={h} fill="#000" opacity={0.1} />
        <rect x={-w / 2 - 7} y={-h - 9} width={w + 14} height={9} fill={c.marbleS} stroke={c.line} strokeWidth={c.lw * 0.7} />
        <rect x={-w / 2 - 4} y={-4} width={w + 8} height={6} fill={c.marbleD} stroke={c.line} strokeWidth={c.lw * 0.5} />
        {isBell && <><path d={`M${-w / 2 - 6} ${-h - 9} Q0 ${-h - 40} ${w / 2 + 6} ${-h - 9}Z`} fill={c.roof} stroke={c.line} strokeWidth={c.lw * 0.7} /><circle cx={0} cy={-h - 40} r={5} fill={c.roofS} /></>}
        {i === floors - 1 && !bell && sty === 'fresco' && Array.from({length: 7}, (_, k) => <rect key={k} x={-w / 2 + k * (w / 7) + 2} y={-h - 9 - 8 - (k % 2) * 6} width={w / 7 - 4} height={8 + (k % 2) * 6} fill={c.marbleS} stroke={c.line} strokeWidth={c.lw * 0.5} />)}
      </g>
    );
    const a = ang * Math.PI / 180; cx += Math.sin(a) * (h + 9); cy -= Math.cos(a) * (h + 9); ang -= curve * 1.1;
  }
  return <g transform={`translate(${x} ${y}) scale(${s})`}>{out}</g>;
};

const Duomo: React.FC<{x: number; y: number; s: number; sty: Sty}> = ({x, y, s, sty}) => {
  const c = P[sty];
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} stroke={c.line} strokeWidth={c.lw}>
      {/* nave behind */}
      <path d="M-40 -150 L420 -150 L420 0 L-40 0Z" fill={c.marbleS} />
      <path d="M-40 -150 L190 -205 L420 -150" fill={c.roof} />
      <ellipse cx={300} cy={-210} rx={60} ry={34} fill={c.roof} />
      <rect x={270} y={-245} width={60} height={14} fill={c.marbleS} />
      {/* facade */}
      <path d="M-140 0 L-140 -170 L0 -250 L140 -170 L140 0Z" fill={c.marble} />
      {Array.from({length: 6}, (_, i) => <path key={i} d={`M-140 ${-24 - i * 26} L140 ${-24 - i * 26}`} stroke={c.stripe} strokeWidth={4} opacity={0.6} />)}
      {[0, 1, 2, 3].map((r) => { const yy = -70 - r * 38; const span = r === 0 ? 140 : 120 - r * 22; const n = r === 0 ? 7 : 9 - r; return Array.from({length: n}, (_, j) => { const ax = -span + (2 * span / n) * j; return <path key={`${r}-${j}`} d={`M${ax + 4} ${yy + 30} L${ax + 4} ${yy + 10} Q${ax + span / n} ${yy - 4} ${ax + 2 * span / n - 4} ${yy + 10} L${ax + 2 * span / n - 4} ${yy + 30}`} fill={c.gallery} fillOpacity={0.35} strokeWidth={c.lw * 0.5} />; }); })}
      {[-70, 0, 70].map((dx) => <path key={dx} d={`M${dx - 18} 0 L${dx - 18} -40 Q${dx} -58 ${dx + 18} -40 L${dx + 18} 0Z`} fill={c.woodS} strokeWidth={c.lw * 0.7} />)}
    </g>
  );
};
const Baptistery: React.FC<{x: number; y: number; s: number; sty: Sty; built?: number}> = ({x, y, s, sty, built = 1}) => {
  const c = P[sty];
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} stroke={c.line} strokeWidth={c.lw}>
      <path d="M-150 0 L-150 -150 L150 -150 L150 0Z" fill={c.marble} />
      {Array.from({length: 9}, (_, j) => <path key={j} d={`M${-140 + j * 31} -10 L${-140 + j * 31} -100 Q${-125 + j * 31} -120 ${-110 + j * 31} -100 L${-110 + j * 31} -10`} fill={c.gallery} fillOpacity={0.3} strokeWidth={c.lw * 0.5} />)}
      <rect x={-160} y={-160} width={320} height={12} fill={c.marbleS} />
      {built > 0.5 && <path d="M-130 -160 Q-130 -330 0 -350 Q130 -330 130 -160Z" fill={sty === 'ink' ? '#9FB3C4' : c.marbleS} />}
      {built <= 0.5 && Array.from({length: 4}, (_, k) => <path key={k} d={`M${-130 + k * 80} -160 L${-110 + k * 80} -200`} stroke={c.wood} strokeWidth={8} />)}
    </g>
  );
};

const RH = rng(31);
const CYP = Array.from({length: 14}, (_, i) => [-300 + i * 130 + RH() * 60, RH()]);
const HOUSES = Array.from({length: 8}, (_, i) => [-260 + i * 190 + RH() * 70, RH()]);
const TUFT = Array.from({length: 46}, (_, i) => [((i * 97) % 1500) - 200, RH(), RH()]);

const Treadwheel: React.FC<{x: number; y: number; t: number; c: typeof P.fresco; turning: boolean}> = ({x, y, t, c, turning}) => {
  const a = turning ? t * 40 : 0;
  return (
    <g transform={`translate(${x} ${y})`} stroke={c.line} strokeWidth={c.lw}>
      <path d="M-90 0 L0 -260 L90 0" fill="none" stroke={c.wood} strokeWidth={16} />
      <path d="M-90 0 L0 -260 L90 0" fill="none" />
      <path d="M0 -260 L130 -250 L130 -120" stroke={c.rope} strokeWidth={5} fill="none" />
      <rect x={110} y={-120} width={44} height={30} fill={c.marble} />
      <g transform={`translate(0 -110) rotate(${a})`}>
        <circle r={100} fill="none" stroke={c.wood} strokeWidth={18} />
        <circle r={100} fill="none" />
        {Array.from({length: 8}, (_, k) => <line key={k} x1={0} y1={0} x2={Math.cos(k * Math.PI / 4) * 96} y2={Math.sin(k * Math.PI / 4) * 96} stroke={c.woodS} strokeWidth={8} />)}
        <circle r={12} fill={c.woodS} />
      </g>
    </g>
  );
};
const Mason: React.FC<{x: number; y: number; c: typeof P.fresco; robe: string; hat: string; t: number; ph: number; carry?: boolean; s?: number}> = ({x, y, c, robe, hat, t, ph, carry, s = 1}) => {
  const b = Math.abs(Math.sin(t * 3 + ph)) * 4;
  return (
    <g transform={`translate(${x} ${y - b}) scale(${s})`} stroke={c.line} strokeWidth={3}>
      <path d="M-9 0 L-7 22 M9 0 L7 22" strokeWidth={5} />
      <path d="M-22 0 C-20 -40 -16 -70 0 -76 C16 -70 20 -40 22 0Z" fill={robe} />
      <path d="M-14 -40 L14 -40" stroke="#6E4D35" strokeWidth={4} />
      <circle cx={0} cy={-92} r={15} fill="#D9A882" />
      <path d="M-6 -94 l2 0 M5 -94 l2 0" strokeWidth={3} />
      <path d="M-4 -85 q4 3 8 0" fill="none" strokeWidth={2.5} />
      <path d="M-16 -100 Q0 -118 16 -100 L18 -96 L-18 -96Z" fill={hat} />
      {carry ? <><path d="M-20 -60 L-24 -112 M20 -60 L24 -112" strokeWidth={6} stroke="#D9A882" /><rect x={-34} y={-130} width={68} height={22} fill={c.marble} /></> : <path d="M20 -60 L38 -34" strokeWidth={6} stroke="#D9A882" />}
    </g>
  );
};

export const Pisa: React.FC<{t: number; camX: number; sty: Sty; floors: number; lean: number; curve: number; bell?: boolean; abandoned?: number; zoom?: number}> = ({t, camX, sty, floors, lean, curve, bell, abandoned = 0, zoom = 1.32}) => {
  const c = P[sty]; const fresco = sty === 'fresco';
  return (
    <g>
      <defs>
        <linearGradient id={`sky${sty}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={c.sky} /><stop offset="1" stopColor={c.skyH} /></linearGradient>
        <filter id="fgblur"><feGaussianBlur stdDeviation={6} /></filter>
      </defs>
      <rect width={1080} height={1920} fill={`url(#sky${sty})`} />
      {/* clouds drift */}
      <L camX={camX - t * 6} d={0.05}>
        {[[200, 420, 1.3], [700, 300, 1], [1150, 560, 1.4], [-200, 640, 1.1]].map(([x, y, k], i) => (
          <path key={i} d={`M${x - 120 * k} ${y} q${30 * k} ${-60 * k} ${90 * k} ${-40 * k} q${40 * k} ${-50 * k} ${110 * k} ${-10 * k} q${60 * k} ${-10 * k} ${70 * k} ${40 * k} q${30 * k} ${20 * k} ${-10 * k} ${30 * k}Z`} fill={c.cloud} stroke={fresco ? c.line : 'none'} strokeWidth={fresco ? 2.5 : 0} opacity={fresco ? 0.85 : 0.95} />
        ))}
        {fresco && <g><circle cx={860} cy={250} r={64} fill="#E6C063" stroke={c.line} strokeWidth={3.5} />{Array.from({length: 12}, (_, i) => <path key={i} d={`M${860 + Math.cos(i * Math.PI / 6) * 78} ${250 + Math.sin(i * Math.PI / 6) * 78} L${860 + Math.cos(i * Math.PI / 6) * 100} ${250 + Math.sin(i * Math.PI / 6) * 100}`} stroke="#C99A3E" strokeWidth={6} strokeLinecap="round" />)}</g>}
      </L>
      <g transform={`translate(540 1940) scale(${zoom}) translate(-540 -1940)`}>
      {/* far hills, three bands, paler with distance */}
      <L camX={camX} d={0.12}>
        <path d="M-500 1060 Q-250 930 0 990 Q260 900 520 970 Q800 890 1080 960 Q1350 900 1700 980 L1700 1500 L-500 1500Z" fill={c.hill1} stroke={fresco ? c.line : 'none'} strokeWidth={2.5} opacity={0.9} />
        {HOUSES.map(([x, r], i) => <g key={i} transform={`translate(${x} ${1000 - r * 40})`} stroke={fresco ? c.line : c.line} strokeWidth={fresco ? 2 : 3}><rect x={-16} y={-20} width={32} height={20} fill={c.house} /><path d="M-20 -20 L0 -34 L20 -20Z" fill={c.roof} /></g>)}
      </L>
      <L camX={camX} d={0.2}>
        <path d="M-500 1120 Q-200 1020 120 1080 Q420 1000 720 1070 Q1000 1010 1300 1080 L1700 1060 L1700 1500 L-500 1500Z" fill={c.hill2} stroke={fresco ? c.line : 'none'} strokeWidth={2.5} />
        {CYP.map(([x, r], i) => <g key={i} transform={`translate(${x} ${1085 - r * 30})`}><path d={`M0 0 C-12 -20 -10 -70 0 -${90 + r * 40} C10 -70 12 -20 0 0Z`} fill={c.cypress} stroke={c.line} strokeWidth={fresco ? 2.5 : 4} /></g>)}
      </L>
      {/* city wall with gate towers */}
      <L camX={camX} d={0.35}>
        <rect x={-600} y={1110} width={2400} height={120} fill={c.wall} stroke={c.line} strokeWidth={c.lw} />
        {Array.from({length: 34}, (_, i) => <rect key={i} x={-600 + i * 72} y={1090} width={40} height={22} fill={c.wall} stroke={c.line} strokeWidth={c.lw * 0.8} />)}
        {[-260, 300, 980].map((x) => <g key={x} stroke={c.line} strokeWidth={c.lw}><rect x={x} y={1020} width={90} height={210} fill={c.wallS} /><rect x={x + 30} y={1060} width={30} height={40} fill={c.gallery} />{Array.from({length: 3}, (_, k) => <rect key={k} x={x + k * 32} y={1004} width={22} height={18} fill={c.wallS} />)}</g>)}
        {Array.from({length: 20}, (_, i) => <path key={i} d={`M${-600 + i * 130} ${1150 + (i % 3) * 20} l40 0`} stroke={c.wallS} strokeWidth={3} />)}
      </L>
      {/* the square: baptistery, cathedral, tower */}
      <L camX={camX} d={0.6}>
        <rect x={-700} y={1220} width={2600} height={300} fill={c.lawn} stroke={c.line} strokeWidth={c.lw * 0.6} />
        <Baptistery x={-120} y={1300} s={0.9} sty={sty} built={fresco ? 0 : 1} />
        <Duomo x={190} y={1330} s={0.95} sty={sty} />
        {fresco && floors < 7 && <>
          {[-140, 140].map((dx) => <path key={dx} d={`M${700 + dx} 1500 L${700 + dx + lean * 11} ${1500 - 60 - floors * 120}`} stroke={c.wood} strokeWidth={12} />)}
          {Array.from({length: floors}, (_, i) => <path key={'p' + i} d={`M${560 + lean * 2 * (i + 1)} ${1500 - (i + 1) * 112} l290 0`} stroke={c.wood} strokeWidth={9} />)}
        </>}
        <BellTower x={700} y={1500} floors={floors} lean={lean} curve={curve} bell={bell} s={fresco ? 1.65 : 1.15} sty={sty} />
        {fresco && abandoned < 0.5 && <Treadwheel x={950} y={1500} t={t} c={c} turning />}
      </L>
      {/* near ground */}
      <L camX={camX} d={1}>
        <path d="M-700 1480 L1900 1480 L1900 1940 L-700 1940Z" fill={c.lawn} stroke={c.line} strokeWidth={c.lw * 0.7} />
        {Array.from({length: 12}, (_, i) => <rect key={i} x={-700 + i * 220} y={1480} width={110} height={460} fill={c.lawnS} opacity={0.45} />)}
        <path d="M300 1940 C380 1700 520 1560 640 1480 L780 1480 C700 1560 620 1720 600 1940Z" fill={c.path} stroke={c.line} strokeWidth={c.lw * 0.6} />
        {fresco ? (
          <>
            {[[120, 1600, 1], [230, 1640, 0.8], [860, 1620, 1.1]].map(([x, y, k], i) => <g key={i} transform={`translate(${x} ${y}) scale(${k})`} stroke={c.line} strokeWidth={c.lw}><path d="M-50 0 L50 0 L60 -30 L-40 -30Z" fill={c.marble} /><path d="M50 0 L60 -30 L64 -24 L56 4Z" fill={c.marbleS} /></g>)}
            {abandoned < 0.5 && <>
              <Mason x={170} y={1720} c={c} robe="#A9573E" hat="#7C8A5E" t={t} ph={0} carry s={1.3} />
              <Mason x={900} y={1700} c={c} robe="#5F7C8C" hat="#B98F55" t={t} ph={1.4} s={1.25} />
              <Mason x={1000} y={1780} c={c} robe="#C79A4B" hat="#8E472B" t={t} ph={2.2} carry s={1.35} />
            </>}
            {abandoned >= 0.5 && TUFT.map(([x, r], i) => <path key={i} d={`M${x} ${1560 + r * 360} l-6 -30 l12 18 l6 -34 l6 34 l12 -18 l-6 30Z`} fill={c.hill3} stroke={c.line} strokeWidth={2} opacity={Math.min(1, (abandoned - 0.5) * 2)} />)}
          </>
        ) : (
          <>
            {/* tourists doing the push-the-tower pose */}
            {[[150, 1680, '#E2574C', 1], [330, 1720, '#4C8BE2', -1], [880, 1700, '#3FAE6A', 1]].map(([x, y, col, d], i) => (
              <g key={i} transform={`translate(${x} ${y}) scale(${1.25})`} stroke={c.line} strokeWidth={5}>
                <path d="M-8 0 L-8 26 M8 0 L8 26" strokeWidth={7} />
                <path d="M-20 0 L-16 -70 L16 -70 L20 0Z" fill={col as string} />
                <circle cx={0} cy={-90} r={18} fill="#F2C29E" />
                <path d={`M${(d as number) * 14} -62 L${(d as number) * 44} ${-80 - Math.sin(t * 2 + i) * 3} M${(d as number) * 14} -50 L${(d as number) * 44} -66`} stroke={col as string} strokeWidth={10} strokeLinecap="round" />
              </g>
            ))}
          </>
        )}
      </L>
      {/* blurred foreground frames the shot */}
      <L camX={camX} d={1.5}>
        <g filter="url(#fgblur)">
          {fresco ? (
            <>
              <rect x={-60} y={0} width={70} height={1920} fill={c.woodS} />
              <path d="M10 600 Q60 640 40 720 Q20 800 70 860" stroke={c.rope} strokeWidth={14} fill="none" />
              <circle cx={40} cy={600} r={28} fill={c.wood} />
            </>
          ) : (
            <>
              {[-40, 200, 1000].map((x) => <rect key={x} x={x} y={1780} width={34} height={200} rx={8} fill="#55504E" />)}
              <path d="M-40 1800 Q80 1840 200 1800 M1000 1800 Q1060 1830 1120 1810" stroke="#C8363B" strokeWidth={16} fill="none" />
            </>
          )}
          {TUFT.slice(0, 28).map(([x, r, k], i) => <path key={i} d={`M${x * 0.8} ${1940} q${-10 + k * 20} ${-60 - r * 60} ${4 + k * 8} ${-110 - r * 70}`} stroke={c.hill3} strokeWidth={10} fill="none" />)}
          {TUFT.slice(0, 10).map(([x, r], i) => <circle key={'f' + i} cx={x * 0.8 + 10} cy={1820 - r * 70} r={12} fill={c.flower} />)}
        </g>
      </L>
      </g>
      {fresco && <Plaster />}
    </g>
  );
};
