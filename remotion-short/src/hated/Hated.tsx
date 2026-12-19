import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

const INK = '#1b1220';
const PAPER = '#f3e6c8';

type Ruler = {rank: number; name: string; era: string; hook: string; skin: string; robe: string; hat: 'crown' | 'laurel' | 'fur'; beard: boolean};
export const RULERS: Ruler[] = [
  {rank: 5, name: 'KING LEOPOLD II', era: 'Belgium, 1865–1909', hook: 'Ran the Congo as his private estate.', skin: '#f0c8a0', robe: '#7a1f2b', hat: 'crown', beard: true},
  {rank: 4, name: 'CEAUȘESCU', era: 'Romania, 1965–1989', hook: 'Booed by his own crowd.', skin: '#eab795', robe: '#3b4350', hat: 'fur', beard: false},
];

const Face: React.FC<{r: Ruler; scale?: number; mad?: number}> = ({r, scale = 1, mad = 0}) => (
  <svg viewBox="-200 -260 400 520" width={400 * scale} height={520 * scale} style={{overflow: 'visible'}}>
    {/* robe + shoulders */}
    <path d="M-170 260 Q-160 120 -70 100 L70 100 Q160 120 170 260 Z" fill={r.robe} stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    <path d="M-60 100 L0 190 L60 100" fill="#fff4dc" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
    {[0, 1, 2].map((i) => <circle key={i} cx={0} cy={150 + i * 30} r={7} fill="#e8b93a" stroke={INK} strokeWidth={4} />)}
    {/* neck */}
    <rect x={-34} y={60} width={68} height={60} fill={r.skin} stroke={INK} strokeWidth={8} />
    {/* head */}
    <rect x={-100} y={-120} width={200} height={200} rx={70} fill={r.skin} stroke={INK} strokeWidth={8} />
    {/* beard */}
    {r.beard && <path d="M-100 0 Q-110 140 0 170 Q110 140 100 0 Q60 70 0 62 Q-60 70 -100 0 Z" fill="#e9e4da" stroke={INK} strokeWidth={8} strokeLinejoin="round" />}
    {/* mustache */}
    <path d="M-60 28 Q-30 4 0 26 Q30 4 60 28 Q30 44 0 34 Q-30 44 -60 28Z" fill="#e9e4da" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
    {/* eyes */}
    {[-40, 40].map((x) => (
      <g key={x}>
        <ellipse cx={x} cy={-30} rx={20} ry={16} fill="#fff" stroke={INK} strokeWidth={6} />
        <circle cx={x} cy={-28} r={8} fill={INK} />
        <path d={`M${x - 30} ${-62 + mad * 10 * (x < 0 ? -1 : 1) * -1} L${x + 30} ${-62 + mad * 10 * (x < 0 ? 1 : -1) * -1}`} stroke={INK} strokeWidth={10} strokeLinecap="round" />
      </g>
    ))}
    {/* nose */}
    <path d="M0 -20 Q16 8 0 14" fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" />
    {/* crown */}
    {r.hat === 'crown' && (
      <g>
        <path d="M-90 -118 L-96 -200 L-48 -158 L0 -214 L48 -158 L96 -200 L90 -118 Z" fill="#f2c230" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
        {[-96, 0, 96].map((x) => <circle key={x} cx={x} cy={-208 + (x === 0 ? -6 : 8)} r={11} fill="#d6322e" stroke={INK} strokeWidth={5} />)}
      </g>
    )}
  </svg>
);

const Slot: React.FC<{rank: number; revealed?: Ruler; active?: boolean; y: number}> = ({rank, revealed, active, y}) => (
  <div style={{position: 'absolute', left: 60, right: 60, top: y, height: 190, border: `8px solid ${INK}`, borderRadius: 26, background: revealed ? '#fff4dc' : active ? '#ffdf6b' : '#c9b98f', boxShadow: `0 10px 0 ${INK}`, display: 'flex', alignItems: 'center', padding: '0 34px', gap: 30}}>
    <div style={{fontFamily: 'Impact, Anton, sans-serif', fontSize: 120, color: INK, width: 90, textAlign: 'center'}}>{rank}</div>
    <div style={{flex: 1, fontFamily: 'Impact, Anton, sans-serif', fontSize: revealed ? 64 : 84, color: INK, letterSpacing: 2}}>
      {revealed ? revealed.name : '? ? ? ? ?'}
      {revealed && <div style={{fontFamily: 'Arial, sans-serif', fontWeight: 700, fontSize: 30, letterSpacing: 0}}>{revealed.era}</div>}
    </div>
    {!revealed && <div style={{fontSize: 90}}>🔒</div>}
  </div>
);

export const Board: React.FC<{reveal?: number; ranks?: number[]; guess?: number}> = ({reveal = 0, ranks = reveal ? [5] : [], guess}) => (
  <AbsoluteFill style={{background: PAPER}}>
    <AbsoluteFill style={{backgroundImage: `radial-gradient(${INK}14 2px, transparent 2px)`, backgroundSize: '28px 28px'}} />
    <div style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center', fontFamily: 'Impact, Anton, sans-serif', color: INK}}>
      <div style={{fontSize: 56, letterSpacing: 6}}>TOP 5</div>
      <div style={{fontSize: 118, lineHeight: 1}}>MOST HATED</div>
      <div style={{fontSize: 118, lineHeight: 1, color: '#c3262e'}}>RULERS</div>
    </div>
    {[5, 4, 3, 2, 1].map((rk, i) => <Slot key={rk} rank={rk} y={560 + i * 235} active={rk === guess} revealed={ranks.includes(rk) ? RULERS.find((r) => r.rank === rk) : undefined} />)}
  </AbsoluteFill>
);

export const Reveal: React.FC = () => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const r = RULERS[0];
  const pop = spring({frame: f - 6, fps, config: {damping: 11}});
  const bob = Math.sin(f / 8) * 6;
  return (
    <AbsoluteFill style={{background: '#7a1f2b'}}>
      <AbsoluteFill style={{background: `repeating-conic-gradient(#8d2634 0 10deg, #6a1824 10deg 20deg)`, opacity: 0.8}} />
      <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', fontFamily: 'Impact, Anton, sans-serif', fontSize: 380, color: PAPER, WebkitTextStroke: `10px ${INK}`, lineHeight: 1}}>#{r.rank}</div>
      <div style={{position: 'absolute', top: 560, left: 0, right: 0, display: 'flex', justifyContent: 'center', transform: `translateY(${bob}px) scale(${pop})`}}><Face r={r} scale={1.7} mad={interpolate(f, [30, 60], [0, 1], {extrapolateRight: 'clamp'})} /></div>
      <div style={{position: 'absolute', bottom: 330, left: 50, right: 50, background: PAPER, border: `8px solid ${INK}`, borderRadius: 24, padding: '20px 30px', textAlign: 'center', boxShadow: `0 10px 0 ${INK}`}}>
        <div style={{fontFamily: 'Impact, Anton, sans-serif', fontSize: 84, color: INK}}>{r.name}</div>
        <div style={{fontFamily: 'Arial, sans-serif', fontWeight: 800, fontSize: 40, color: '#c3262e'}}>{r.era}</div>
      </div>
      <div style={{position: 'absolute', bottom: 140, width: '100%', textAlign: 'center', fontFamily: 'Arial, sans-serif', fontWeight: 900, fontSize: 52, color: '#fff', WebkitTextStroke: `2px ${INK}`, paintOrder: 'stroke fill', textShadow: `0 4px 0 ${INK}`}}>{r.hook}</div>
    </AbsoluteFill>
  );
};
