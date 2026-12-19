import React from 'react';
import {AbsoluteFill} from 'remotion';

const INK = '#17101c';
type Style = {name: string; era: string; skin: string; hair: string; suit: string; trim: string; w: number; extra: 'crown' | 'cap' | 'beret' | 'peak' | 'sash'; brow: number; beard?: string; stache?: string; bald?: boolean};

export const CAST: Style[] = [
  {name: 'LEOPOLD II', era: 'KING', skin: '#f2c9a4', hair: '#d9d6cf', suit: '#7b1d2e', trim: '#f0c030', w: 1.05, extra: 'crown', brow: 0.4, beard: '#d9d6cf', stache: '#d9d6cf'},
  {name: 'CEAUȘESCU', era: 'PRESIDENT', skin: '#eab795', hair: '#7d7b78', suit: '#3b4350', trim: '#c9b457', w: 1.0, extra: 'sash', brow: 0.6, stache: '#4a4846'},
  {name: 'POL POT', era: 'LEADER', skin: '#d8a273', hair: '#17101c', suit: '#1f2326', trim: '#b02a2a', w: 1.1, extra: 'cap', brow: 0.2},
  {name: 'STALIN', era: 'GENERAL SECRETARY', skin: '#e8b890', hair: '#2b2623', suit: '#5b6b4a', trim: '#d9d9d9', w: 1.0, extra: 'peak', brow: 0.7, stache: '#2b2623'},
  {name: 'HITLER', era: 'FÜHRER', skin: '#f0c5a1', hair: '#2a2018', suit: '#6b5a3a', trim: '#8a8a8a', w: 0.95, extra: 'sash', brow: 0.9, stache: '#2a2018'},
];

export const Hero: React.FC<{s: Style; sil?: boolean; size?: number}> = ({s, sil, size = 1}) => {
  const f = (c: string) => (sil ? '#241a2c' : c);
  const line = sil ? '#0d0812' : INK;
  const W = 190 * s.w;
  const id = s.name.replace(/[^A-Za-z0-9]/g, '');
  return (
    <svg viewBox="-230 -300 460 640" width={460 * size} height={640 * size} style={{overflow: 'visible'}}>
      <defs>
        <linearGradient id={`sh-${id}`} x1="0" x2="1"><stop offset="0" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity="0.28" /></linearGradient>
        <radialGradient id={`hl-${id}`} cx="0.35" cy="0.3"><stop offset="0" stopColor="#fff" stopOpacity="0.38" /><stop offset="0.6" stopColor="#fff" stopOpacity="0" /></radialGradient>
      </defs>
      <ellipse cx={0} cy={330} rx={190} ry={22} fill="#000" opacity={0.28} />
      {/* body block */}
      <path d={`M${-W} 340 L${-W + 14} 130 Q${-W + 20} 90 -60 84 L60 84 Q${W - 20} 90 ${W - 14} 130 L${W} 340 Z`} fill={f(s.suit)} stroke={line} strokeWidth={10} strokeLinejoin="round" />
      <path d={`M${-W} 340 L${-W + 14} 130 Q${-W + 20} 90 -60 84 L60 84 Q${W - 20} 90 ${W - 14} 130 L${W} 340 Z`} fill={`url(#sh-${id})`} />
      {!sil && <path d="M-70 84 L0 200 L70 84 Z" fill="#f4ecd8" stroke={line} strokeWidth={8} strokeLinejoin="round" />}
      {!sil && s.extra === 'sash' && <path d={`M${-W + 20} 120 L${W - 70} 340 L${W - 20} 340 L${-W + 60} 110 Z`} fill={s.trim} stroke={line} strokeWidth={6} opacity={0.9} />}
      {!sil && [0, 1, 2].map((i) => <circle key={i} cx={0} cy={230 + i * 38} r={9} fill={s.trim} stroke={line} strokeWidth={4} />)}
      {!sil && <><rect x={-W + 36} y={150} width={44} height={20} rx={4} fill={s.trim} stroke={line} strokeWidth={4} /><rect x={W - 80} y={150} width={44} height={20} rx={4} fill={s.trim} stroke={line} strokeWidth={4} /></>}
      {/* neck */}
      <rect x={-38} y={52} width={76} height={50} rx={10} fill={f(s.skin)} stroke={line} strokeWidth={9} />
      {/* head: chunky block */}
      <rect x={-112} y={-170} width={224} height={240} rx={78} fill={f(s.skin)} stroke={line} strokeWidth={10} />
      <rect x={-112} y={-170} width={224} height={240} rx={78} fill={`url(#sh-${id})`} />
      {!sil && <rect x={-112} y={-170} width={224} height={240} rx={78} fill={`url(#hl-${id})`} />}
      {/* ears */}
      {[-1, 1].map((d) => <ellipse key={d} cx={d * 116} cy={-40} rx={20} ry={32} fill={f(s.skin)} stroke={line} strokeWidth={8} />)}
      {/* hair */}
      {!s.bald && s.extra !== 'cap' && s.extra !== 'peak' && <path d={`M-112 -70 Q-120 -190 0 -192 Q120 -190 112 -70 Q96 -128 20 -132 Q-60 -134 -112 -70 Z`} fill={f(s.hair)} stroke={line} strokeWidth={8} strokeLinejoin="round" />}
      {/* face */}
      {!sil && (
        <g>
          {[-1, 1].map((d) => (
            <g key={d}>
              <ellipse cx={d * 48} cy={-48} rx={27} ry={23} fill="#fff" stroke={line} strokeWidth={7} />
              <circle cx={d * 48 + d * -3} cy={-46} r={12} fill="#2a1a10" />
              <circle cx={d * 48 + d * -3 + 4} cy={-51} r={4} fill="#fff" />
              <path d={`M${d * 48 - 38} ${-86 + s.brow * 14 * d * -1 * -1 * (d)} L${d * 48 + 38} ${-86 - s.brow * 14 * (d)}`} stroke={s.hair === '#17101c' ? '#17101c' : s.hair} strokeWidth={13} strokeLinecap="round" />
            </g>
          ))}
          <path d="M0 -36 Q22 6 0 18" fill="none" stroke={line} strokeWidth={7} strokeLinecap="round" />
          {s.beard && <path d="M-112 10 Q-124 170 0 196 Q124 170 112 10 Q70 90 0 82 Q-70 90 -112 10 Z" fill={s.beard} stroke={line} strokeWidth={8} strokeLinejoin="round" />}
          {s.stache ? <path d="M-62 42 Q-30 16 0 38 Q30 16 62 42 Q30 62 0 50 Q-30 62 -62 42 Z" fill={s.stache} stroke={line} strokeWidth={6} strokeLinejoin="round" /> : <path d="M-34 48 Q0 66 34 48" fill="none" stroke={line} strokeWidth={8} strokeLinecap="round" />}
        </g>
      )}
      {/* headwear */}
      {s.extra === 'crown' && <g><path d="M-100 -158 L-108 -258 L-54 -206 L0 -272 L54 -206 L108 -258 L100 -158 Z" fill={f(s.trim)} stroke={line} strokeWidth={9} strokeLinejoin="round" />{!sil && [-108, 0, 108].map((x) => <circle key={x} cx={x} cy={x === 0 ? -272 : -258} r={13} fill="#d3302c" stroke={line} strokeWidth={5} />)}</g>}
      {s.extra === 'cap' && <g><path d="M-116 -118 Q-120 -230 0 -232 Q120 -230 116 -118 Q60 -146 0 -146 Q-60 -146 -116 -118 Z" fill={f(s.suit)} stroke={line} strokeWidth={9} strokeLinejoin="round" />{!sil && <rect x={-112} y={-132} width={224} height={16} fill={s.trim} />}</g>}
      {s.extra === 'peak' && <g><path d="M-120 -112 Q-124 -236 0 -240 Q124 -236 120 -112 Q60 -140 0 -140 Q-60 -140 -120 -112 Z" fill={f(s.suit)} stroke={line} strokeWidth={9} strokeLinejoin="round" /><path d="M-124 -112 Q0 -148 124 -112 L124 -92 Q0 -128 -124 -92 Z" fill="#17101c" stroke={line} strokeWidth={6} />{!sil && <circle cx={0} cy={-170} r={14} fill={s.trim} stroke={line} strokeWidth={4} />}</g>}
      {sil && <text x={0} y={-30} textAnchor="middle" fontSize={190} fontWeight={900} fill="#6b5a86" fontFamily="Arial Black, Arial, sans-serif">?</text>}
    </svg>
  );
};

export const CastSheet: React.FC = () => (
  <AbsoluteFill style={{background: 'linear-gradient(#2b1c3a,#120a1c)', fontFamily: 'Arial Black, Arial, sans-serif'}}>
    <div style={{position: 'absolute', top: 40, width: '100%', textAlign: 'center', color: '#f3e6c8', fontSize: 60, fontWeight: 900, letterSpacing: 4}}>CHARACTER STYLE TEST</div>
    <div style={{position: 'absolute', top: 150, left: 0, right: 0, display: 'flex', justifyContent: 'space-around', padding: '0 20px'}}>
      {CAST.map((c, i) => (
        <div key={c.name} style={{textAlign: 'center', color: '#f3e6c8'}}>
          <Hero s={c} size={0.74} />
          <div style={{fontSize: 38, fontWeight: 900, marginTop: -6}}>{c.name}</div>
          <div style={{fontSize: 22, color: '#f0c030'}}>#{5 - i} · {c.era}</div>
        </div>
      ))}
    </div>
    <div style={{position: 'absolute', top: 700, width: '100%', textAlign: 'center', color: '#bba9d6', fontSize: 34, fontWeight: 900, letterSpacing: 3}}>HOW LOCKED SLOTS LOOK</div>
    <div style={{position: 'absolute', top: 760, left: 0, right: 0, display: 'flex', justifyContent: 'space-around', padding: '0 20px'}}>
      {CAST.map((c) => <Hero key={c.name} s={c} sil size={0.74} />)}
    </div>
  </AbsoluteFill>
);
