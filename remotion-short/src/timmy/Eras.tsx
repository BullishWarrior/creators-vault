// Era worlds for Timmy. Each era has its own art style; Timmy stays bold ink.
// Px space (1080×1920). Parallax: every layer slides by camX × depth, so a camera move gives depth.
import React from 'react';
import {rng} from '../jd/ink';

export const FR = {line: '#6E4D35', plaster: '#EADCC0', ochre: '#D7B27A', ochreS: '#B98F55', terra: '#B9643F', terraS: '#8E472B', sky: '#9DB3B8', skyL: '#C8D5D0',
  marble: '#F1E9D8', marbleS: '#D2C4A8', green: '#9BA77A', greenS: '#7C8A5E', tunicA: '#A9573E', tunicB: '#5F7C8C', tunicC: '#C79A4B', skin: '#D9A882', wood: '#8A6440'};

const Layer: React.FC<{camX: number; depth: number; children: React.ReactNode}> = ({camX, depth, children}) => <g transform={`translate(${-camX * depth} 0)`}>{children}</g>;

// tower: floors stacked on a tilted axis; `curve` straightens each upper floor (the builders' fix)
export const Tower: React.FC<{x: number; y: number; floors: number; lean: number; curve: number; style: 'fresco' | 'ink'; s?: number; bell?: boolean}> = ({x, y, floors, lean, curve, style, s = 1, bell}) => {
  const L = style === 'ink' ? '#241F28' : FR.line, W = style === 'ink' ? 7 : 4;
  const fill = style === 'ink' ? '#F3EAD6' : FR.marble, shade = style === 'ink' ? '#D9CDB3' : FR.marbleS;
  const out: React.ReactNode[] = []; let cx = 0, cy = 0, ang = lean;
  const fh = 66, fw = 150;
  for (let i = 0; i < floors + (bell ? 1 : 0); i++) {
    const isBell = bell && i === floors; const w = isBell ? fw * 0.74 : fw; const h = i === 0 ? fh * 1.25 : isBell ? fh * 0.9 : fh;
    const a = ang * Math.PI / 180;
    out.push(
      <g key={i} transform={`translate(${cx} ${cy}) rotate(${ang})`}>
        <rect x={-w / 2} y={-h} width={w} height={h} fill={fill} stroke={L} strokeWidth={W} />
        <rect x={-w / 2} y={-h} width={w * 0.22} height={h} fill={shade} />
        {Array.from({length: isBell ? 4 : 6}, (_, j) => { const n = isBell ? 4 : 6; const aw = w / n; const ax = -w / 2 + aw * j + aw * 0.18;
          return <path key={j} d={`M${ax} ${-6} L${ax} ${-h + 22} Q${ax + aw * 0.32} ${-h + 6} ${ax + aw * 0.64} ${-h + 22} L${ax + aw * 0.64} ${-6}`} fill={style === 'ink' ? '#C9BFA8' : '#CDBB98'} stroke={L} strokeWidth={W * 0.6} />; })}
        <rect x={-w / 2 - 6} y={-h - 8} width={w + 12} height={8} fill={shade} stroke={L} strokeWidth={W * 0.7} />
        {isBell && <path d={`M${-w / 2} ${-h - 8} Q0 ${-h - 34} ${w / 2} ${-h - 8}Z`} fill={style === 'ink' ? '#B9643F' : FR.terra} stroke={L} strokeWidth={W * 0.7} />}
      </g>
    );
    cx += Math.sin(a) * (h + 8); cy -= Math.cos(a) * (h + 8); ang -= curve * 1.1;
  }
  return <g transform={`translate(${x} ${y}) scale(${s})`}>{out}</g>;
};

const RP = rng(9);
const BLOTCH = Array.from({length: 40}, () => [RP() * 1080, RP() * 1920, 60 + RP() * 180, RP()]);
const CRACK = Array.from({length: 14}, () => { let x = RP() * 1080, y = RP() * 1920; const pts = [[x, y]]; for (let i = 0; i < 6; i++) { x += (RP() - 0.5) * 70; y += 20 + RP() * 50; pts.push([x, y]); } return pts; });
export const Plaster: React.FC<{o?: number}> = ({o = 1}) => (
  <g opacity={o} style={{mixBlendMode: 'multiply'}}>
    {BLOTCH.map(([x, y, r, k], i) => <circle key={i} cx={x} cy={y} r={r} fill={k > 0.5 ? '#C9B58E' : '#E8DDC6'} opacity={0.18} />)}
    {CRACK.map((p, i) => <path key={i} d={'M' + p.map((q) => q.join(' ')).join(' L')} stroke="#8C7558" strokeWidth={2} fill="none" opacity={0.45} />)}
  </g>
);

const Worker: React.FC<{x: number; y: number; c: string; carry?: boolean; t: number; ph: number}> = ({x, y, c, carry, t, ph}) => {
  const b = Math.sin(t * 4 + ph) * 3;
  return (
    <g transform={`translate(${x} ${y + b})`} stroke={FR.line} strokeWidth={3}>
      <path d="M-14 0 L-10 -60 L10 -60 L14 0Z" fill={c} />
      <circle cx={0} cy={-74} r={13} fill={FR.skin} />
      <path d="M-12 -80 Q0 -94 12 -80" fill={FR.ochreS} />
      {carry && <rect x={-26} y={-104} width={52} height={22} fill={FR.marble} />}
      <path d="M-8 0 L-8 16 M8 0 L8 16" />
    </g>
  );
};

export const Pisa1178: React.FC<{t: number; camX: number; floors: number; lean: number; curve: number; bell?: boolean; years?: number}> = ({t, camX, floors, lean, curve, bell, years = 0}) => (
  <g>
    <rect width={1080} height={1920} fill={FR.sky} />
    <rect y={0} width={1080} height={700} fill={FR.skyL} opacity={0.6} />
    <circle cx={820} cy={300} r={70} fill="#E9C56A" stroke={FR.line} strokeWidth={4} />
    <Layer camX={camX} depth={0.15}>
      <path d="M-400 1080 Q-100 900 200 1010 Q500 880 800 1000 Q1100 900 1500 1040 L1500 1300 L-400 1300Z" fill={FR.green} stroke={FR.line} strokeWidth={4} />
      {Array.from({length: 9}, (_, i) => <path key={i} d={`M${-300 + i * 200} 1030 l12 -70 l12 70z`} fill={FR.greenS} stroke={FR.line} strokeWidth={3} />)}
    </Layer>
    <Layer camX={camX} depth={0.4}>
      {/* city wall and the cathedral */}
      <rect x={-500} y={1040} width={2200} height={110} fill={FR.ochre} stroke={FR.line} strokeWidth={4} />
      {Array.from({length: 30}, (_, i) => <rect key={i} x={-500 + i * 74} y={1018} width={40} height={26} fill={FR.ochre} stroke={FR.line} strokeWidth={4} />)}
      <g transform="translate(-160 1150)">
        <path d="M-200 0 L-200 -230 L0 -330 L200 -230 L200 0Z" fill={FR.marble} stroke={FR.line} strokeWidth={4} />
        {[-150, -90, -30, 30, 90, 150].map((x) => <path key={x} d={`M${x - 20} -20 L${x - 20} -150 Q${x} -180 ${x + 20} -150 L${x + 20} -20`} fill="#CDBB98" stroke={FR.line} strokeWidth={3} />)}
        {Array.from({length: 7}, (_, i) => <path key={'s' + i} d={`M-200 ${-30 - i * 30} L200 ${-30 - i * 30}`} stroke={FR.marbleS} strokeWidth={6} />)}
        <path d="M-210 -230 L0 -340 L210 -230" stroke={FR.terra} strokeWidth={16} fill="none" />
      </g>
    </Layer>
    <Layer camX={camX} depth={0.65}>
      <g>
        {/* scaffolding */}
        {[-110, 110].map((dx) => <path key={dx} d={`M${620 + dx} 1460 L${620 + dx + lean * 6} ${1460 - 80 - floors * 74}`} stroke={FR.wood} strokeWidth={10} />)}
        <Tower x={620} y={1460} floors={floors} lean={lean} curve={curve} bell={bell} style="fresco" s={1.15} />
      </g>
    </Layer>
    <Layer camX={camX} depth={1}>
      <rect x={-600} y={1440} width={2400} height={500} fill={FR.ochre} stroke={FR.line} strokeWidth={4} />
      {Array.from({length: 22}, (_, i) => <path key={i} d={`M${-600 + i * 110} 1440 L${-800 + i * 150} 1920`} stroke={FR.ochreS} strokeWidth={4} />)}
      {[[160, 1520], [260, 1560], [880, 1540]].map(([x, y], i) => <rect key={i} x={x} y={y} width={90} height={44} fill={FR.marble} stroke={FR.line} strokeWidth={4} />)}
      {years < 1 && <>
        <Worker x={300} y={1520} c={FR.tunicA} carry t={t} ph={0} />
        <Worker x={860} y={1510} c={FR.tunicB} t={t} ph={1.3} />
        <Worker x={960} y={1560} c={FR.tunicC} carry t={t} ph={2.1} />
      </>}
      {years >= 1 && <g opacity={Math.min(1, years)}>{/* grass grows over the abandoned site */}
        {Array.from({length: 40}, (_, i) => <path key={i} d={`M${(i * 61) % 1300 - 100} ${1450 + (i * 37) % 300} l6 -26 l6 26`} fill={FR.green} stroke={FR.line} strokeWidth={2} />)}
      </g>}
    </Layer>
    <Plaster />
  </g>
);

// present day, clean ink: tourists photograph the banana
export const PisaToday: React.FC<{t: number; camX: number}> = ({t, camX}) => (
  <g>
    <rect width={1080} height={1920} fill="#8FC3E0" />
    <rect y={0} width={1080} height={600} fill="#B8DDF0" />
    <Layer camX={camX} depth={0.3}>
      <rect x={-400} y={1300} width={2000} height={200} fill="#7FB26A" stroke="#241F28" strokeWidth={6} />
    </Layer>
    <Layer camX={camX} depth={0.6}>
      <Tower x={560} y={1400} floors={7} lean={5} curve={0.75} bell style="ink" s={0.95} />
    </Layer>
    <Layer camX={camX} depth={1}>
      <rect x={-600} y={1400} width={2400} height={600} fill="#E8DCC0" stroke="#241F28" strokeWidth={6} />
      {[[180, '#E2574C'], [340, '#4C8BE2'], [820, '#3FAE6A'], [960, '#E2B34C']].map(([x, c], i) => (
        <g key={i} transform={`translate(${x} ${1600 + (i % 2) * 40})`} stroke="#241F28" strokeWidth={6}>
          <path d="M-22 0 L-18 -90 L18 -90 L22 0Z" fill={c as string} />
          <circle cx={0} cy={-112} r={20} fill="#F2C29E" />
          <path d={`M18 -84 L${i % 2 ? 60 : 48} ${-140 - Math.sin(t * 2 + i) * 4}`} strokeWidth={10} stroke={c as string} />
          <rect x={i % 2 ? 50 : 38} y={-160} width={26} height={18} fill="#333" />
          <path d="M-12 0 L-12 30 M12 0 L12 30" />
        </g>
      ))}
    </Layer>
  </g>
);
