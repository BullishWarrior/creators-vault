import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';

const F = 'Liberation Sans, DejaVu Sans, Helvetica, Arial, sans-serif';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const rr = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
const INK = '#1a1020';
const rnd = (n: number) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };

const Ghost: React.FC<{x: number; y: number; s: number; t: number; i: number}> = ({x, y, s, t, i}) => (
  <g transform={`translate(${x + Math.sin(t * 1.6 + i) * 40} ${y + Math.cos(t * 1.3 + i * 2) * 36}) scale(${s})`}>
    <ellipse rx={46} ry={56} fill={['#ff6fb5', '#7df0c9', '#ffd23f', '#9b8cff'][i % 4]} stroke={INK} strokeWidth={8} />
    <circle cx={-15} cy={-8} r={13} fill="#fff" stroke={INK} strokeWidth={4} /><circle cx={15} cy={-8} r={13} fill="#fff" stroke={INK} strokeWidth={4} />
    <circle cx={-13 + Math.sin(t * 5 + i) * 4} cy={-8} r={5} fill={INK} /><circle cx={17 + Math.sin(t * 5 + i) * 4} cy={-8} r={5} fill={INK} />
    <path d="M-16 20 Q0 34 16 20" fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />
  </g>
);

export const FlatAwake: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30;
  const tired = rr(t, 1.8, 3.4), hall = rr(t, 3.9, 4.7);
  const day = t < 2.2 ? 1 : t < 4.1 ? 4 : 11;
  const bob = Math.sin(t * (4 + tired * -2.5 + hall * 12)) * (10 + tired * 6) + tired * 40;
  const squash = 1 + Math.sin(t * 8) * 0.012 * (1 - tired);
  const tilt = tired * Math.sin(t * 1.6) * 3 + hall * Math.sin(t * 9) * 3;
  const lid = 0.05 + tired * 0.5 - hall * 0.4;
  const blink = ((t * 3.1) % 4) < 0.1 && tired < 0.3 ? 0.9 : 0;
  const L = Math.max(0, Math.min(1, lid + blink));
  const skin = '#f9c8a0', skinD = '#f08f78', jumper = '#2ec4b6';
  const caps: [number, number, string[]][] = [[0.15, 1.5, ['THIS GUY']], [1.5, 3.0, ['STAYED', 'AWAKE']], [3.0, 4.4, ['FOR', '11 DAYS']], [4.4, 6.0, ['AND THEN', 'HE SAW']]];
  const cap = caps.find(([a, b]) => t >= a && t < b);
  return (
    <AbsoluteFill style={{background: '#181a3c', fontFamily: F}}>
      <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
        {/* background pattern */}
        <defs><pattern id="tri" width="120" height="104" patternUnits="userSpaceOnUse"><path d="M0 104 L60 0 L120 104 Z" fill="#20244d" /><path d="M0 0 L60 104 L120 0 Z" fill="#1b1e43" /></pattern></defs>
        <rect width="1080" height="1920" fill="url(#tri)" />
        <rect width="1080" height="1920" fill={`rgba(120,0,90,${hall * 0.35})`} />
        {hall > 0.3 && [0, 1, 2, 3, 4].map((i) => <Ghost key={i} x={[170, 900, 130, 930, 540][i]} y={[430, 520, 1150, 1230, 330][i]} s={0.8 + (i % 2) * 0.3} t={t} i={i} />)}
        {/* character */}
        <g transform={`translate(540 ${960 + bob}) rotate(${tilt}) scale(1 ${squash}) translate(-540 -960)`}>
          <path d="M250 1500 Q250 1160 540 1130 Q830 1160 830 1500 Z" fill={jumper} stroke={INK} strokeWidth={10} strokeLinejoin="round" />
          <path d="M440 1135 Q540 1200 640 1135 L620 1110 Q540 1160 460 1110 Z" fill="#fff" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
          <circle cx={540} cy={1330} r={14} fill="#ffd23f" stroke={INK} strokeWidth={6} />
          {/* ears */}
          {[-1, 1].map((s) => <ellipse key={s} cx={540 + s * 262} cy={760} rx={44} ry={64} fill={skin} stroke={INK} strokeWidth={10} />)}
          {/* head */}
          <ellipse cx={540} cy={740} rx={255} ry={275} fill={skin} stroke={INK} strokeWidth={11} />
          <path d="M300 600 Q330 440 480 440 Q520 400 600 450 Q780 440 790 610 Q700 520 540 540 Q400 530 300 600 Z" fill="#3b2418" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
          <path d="M540 470 Q500 380 580 390 Q560 430 610 470" fill="#3b2418" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
          {/* cheeks */}
          {[-1, 1].map((s) => <ellipse key={s} cx={540 + s * 150} cy={850} rx={50} ry={32} fill="#ff8f9e" opacity={0.55 * (1 - tired)} />)}
          {/* eye bags */}
          {[-1, 1].map((s) => <path key={s} d={`M${540 + s * 100 - 70} ${775} Q${540 + s * 100} ${835} ${540 + s * 100 + 70} ${775}`} fill="none" stroke="#7c4a8a" strokeWidth={16 * tired} strokeLinecap="round" opacity={tired} />)}
          {/* glasses + eyes */}
          {[-1, 1].map((s, k) => { const cx = 540 + s * 100, cy = 700, r = 88 * (k === 1 ? 1 + hall * 0.28 : 1 - hall * 0.1);
            return <g key={s}>
              <circle cx={cx} cy={cy} r={r} fill="#fff" stroke={INK} strokeWidth={13} />
              <circle cx={cx + Math.sin(t * (2 + hall * 18) + k) * (10 + hall * 26)} cy={cy + Math.cos(t * (1.4 + hall * 14) + k) * (6 + hall * 20)} r={hall > 0.5 ? 14 : 30} fill={INK} />
              {hall > 0.5 && <path d={`M${cx - 40} ${cy} a40 40 0 1 1 40 40 a24 24 0 1 1 -24 -24`} fill="none" stroke="#ff2a8a" strokeWidth={7} opacity={hall} />}
              <clipPath id={`c${k}`}><circle cx={cx} cy={cy} r={r - 6} /></clipPath>
              <rect x={cx - r} y={cy - r} width={r * 2} height={r * 2 * L} fill={skin} clipPath={`url(#c${k})`} stroke="none" />
              <path d={`M${cx - r} ${cy - r + r * 2 * L} L${cx + r} ${cy - r + r * 2 * L}`} stroke={INK} strokeWidth={9} clipPath={`url(#c${k})`} />
            </g>; })}
          <path d="M540 700 L540 700" />
          <path d="M452 700 Q540 660 628 700" fill="none" stroke={INK} strokeWidth={13} />
          {/* brows */}
          <path d={`M${420} ${590 - hall * 25} Q${470} ${570 - hall * 40 + tired * 10} ${530} ${595 - hall * 20}`} fill="none" stroke={INK} strokeWidth={16} strokeLinecap="round" />
          <path d={`M${550} ${595 - hall * 20} Q${610} ${570 - hall * 40 + tired * 10} ${660} ${590 - hall * 25}`} fill="none" stroke={INK} strokeWidth={16} strokeLinecap="round" />
          {/* nose */}
          <ellipse cx={540} cy={800} rx={78} ry={96} fill={skinD} stroke={INK} strokeWidth={11} />
          <ellipse cx={515} cy={770} rx={20} ry={28} fill="#ffc9b8" opacity={0.7} />
          {/* mouth */}
          {hall > 0.4 ? <g><ellipse cx={540} cy={960} rx={80} ry={60 + Math.sin(t * 14) * 12} fill="#7a1230" stroke={INK} strokeWidth={10} /><ellipse cx={540} cy={985} rx={44} ry={26} fill="#ff6a8a" /></g>
            : <path d={`M${450} ${935 + tired * 12} Q540 ${935 + (1 - tired) * 70 - tired * 12} ${630} ${935 + tired * 12}`} fill="none" stroke={INK} strokeWidth={13} strokeLinecap="round" />}
          {tired > 0.3 && hall < 0.4 && <g fill="#6ad3ff" stroke={INK} strokeWidth={5} opacity={tired}><path d={`M${760} ${560 + ((t * 120) % 90)} q22 36 0 58 q-22 -22 0 -58 z`} /></g>}
        </g>
        {/* coffee cups piling in */}
        {[0, 1, 2, 3].map((i) => { const a = 2.2 + i * 0.45; const k = rr(t, a, a + 0.2); if (k <= 0) return null; return <g key={i} transform={`translate(${900 - (i % 2) * 20} ${1580 - i * 90 - (1 - k) * 60}) scale(${k})`} opacity={k}><path d="M-50 -60 H50 L38 60 H-38 Z" fill="#fff" stroke={INK} strokeWidth={9} strokeLinejoin="round" /><rect x={-50} y={-18} width={100} height={40} fill="#8a4a2a" stroke={INK} strokeWidth={6} /></g>; })}
        {/* HUD */}
        <g transform="translate(60 80)"><rect width={250} height={110} rx={22} fill="#ff3b4a" stroke={INK} strokeWidth={9} /><text x={125} y={76} textAnchor="middle" fontFamily={F} fontWeight={900} fontSize={66} fill="#fff" stroke={INK} strokeWidth={0}>DAY {day}</text></g>
        <g transform="translate(790 80)"><rect width={230} height={110} rx={22} fill="#fff" stroke={INK} strokeWidth={9} /><rect x={20} y={38} width={190} height={34} rx={17} fill="#e8e8f2" stroke={INK} strokeWidth={5} /><rect x={20} y={38} width={190 * (1 - Math.min(1, t / 4.4))} height={34} rx={17} fill="#46d37b" stroke={INK} strokeWidth={5} /><text x={115} y={26} textAnchor="middle" fontFamily={F} fontWeight={900} fontSize={22} fill={INK}>SLEEP LEFT</text></g>
      </svg>
      {cap && <div style={{position: 'absolute', left: 30, right: 30, top: 1580, textAlign: 'center', fontFamily: F, fontWeight: 900, fontSize: 118, lineHeight: 1.02, textTransform: 'uppercase', transform: `scale(${0.85 + 0.15 * Math.min(1, (t - cap[0]) / 0.1)})`}}>
        {cap[2].map((w, i) => <div key={i} style={{color: (w === '11 DAYS' || w === 'AWAKE' || w === 'HE SAW') ? '#ffd23f' : '#fff', WebkitTextStroke: '14px #1a1020', paintOrder: 'stroke fill', textShadow: '0 8px 0 #1a1020'}}>{w}</div>)}
      </div>}
    </AbsoluteFill>
  );
};
