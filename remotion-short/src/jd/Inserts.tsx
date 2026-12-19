// Screen-space pieces (px): HUD, captions, inserts, evidence paper and end cards. KCtx = 1 here.
import React, {useId} from 'react';
import {C, Shape, Line, KCtx, clamp, lerp, ease, eOut, rng, curveD} from './ink';
import {HeadFront, FACE0, Face} from './Dennis';

export const FONT = "'Inter Display', 'Inter', 'Liberation Sans', sans-serif";
export const SERIF = "'Liberation Serif', 'DejaVu Serif', serif";
export const Px: React.FC<{children: React.ReactNode}> = ({children}) => <KCtx.Provider value={1}>{children}</KCtx.Provider>;

// ---------- HUD ----------
export const Clock: React.FC<{frac: number; label: string}> = ({frac, label}) => {
  const a = frac * Math.PI * 2 - Math.PI / 2, r = 64;
  const large = frac > 0.5 ? 1 : 0;
  const sector = frac > 0.001 ? `M0 0 L0 ${-r} A${r} ${r} 0 ${large} 1 ${Math.cos(a) * r} ${Math.sin(a) * r}Z` : '';
  return (
    <g transform="translate(150 205)">
      <circle r={78} fill={C.ink} />
      <circle r={70} fill={C.ivory} stroke={C.ink} strokeWidth={4} />
      {sector && <path d={sector} fill={C.red} opacity={0.85} />}
      {Array.from({length: 12}, (_, i) => { const b = (i / 12) * Math.PI * 2; return <line key={i} x1={Math.cos(b) * 58} y1={Math.sin(b) * 58} x2={Math.cos(b) * 66} y2={Math.sin(b) * 66} stroke={C.ink} strokeWidth={i % 3 ? 3 : 6} />; })}
      <line x1={0} y1={0} x2={Math.cos(a) * 52} y2={Math.sin(a) * 52} stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
      <line x1={0} y1={0} x2={0} y2={-34} stroke={C.ink} strokeWidth={9} strokeLinecap="round" />
      <circle r={7} fill={C.ink} />
      <path d="M-26 -82 L-14 -96 M26 -82 L14 -96" stroke={C.ink} strokeWidth={9} strokeLinecap="round" />
      <rect x={-92} y={88} width={184} height={50} rx={8} fill={C.ink} />
      <text x={0} y={124} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={32} fill="#fff" letterSpacing={1}>{label}</text>
    </g>
  );
};
export const Nerve: React.FC<{v: number}> = ({v}) => {
  // 9 = calm (right), 1 = gone (left, red)
  const u = clamp((v - 1) / 8); const ang = Math.PI + u * Math.PI; const r = 80;
  const arc = (a0: number, a1: number, rr: number) => `M${Math.cos(a0) * rr} ${Math.sin(a0) * rr} A${rr} ${rr} 0 0 1 ${Math.cos(a1) * rr} ${Math.sin(a1) * rr}`;
  return (
    <g transform="translate(845 235)">
      <path d={`${arc(Math.PI, Math.PI * 2, r + 12)} L${r + 12} 14 L${-r - 12} 14Z`} fill={C.ink} />
      <path d={`${arc(Math.PI, Math.PI * 2, r)} L${r} 4 L${-r} 4Z`} fill={C.ivory} />
      <path d={arc(Math.PI, Math.PI * 1.22, r - 12)} stroke={C.red} strokeWidth={18} fill="none" />
      <path d={arc(Math.PI * 1.22, Math.PI * 2, r - 12)} stroke="#CFC3A6" strokeWidth={6} fill="none" />
      {Array.from({length: 9}, (_, i) => { const b = Math.PI + (i / 8) * Math.PI; return <line key={i} x1={Math.cos(b) * (r - 24)} y1={Math.sin(b) * (r - 24)} x2={Math.cos(b) * (r - 4)} y2={Math.sin(b) * (r - 4)} stroke={C.ink} strokeWidth={3} />; })}
      <line x1={0} y1={0} x2={Math.cos(ang) * (r - 10)} y2={Math.sin(ang) * (r - 10)} stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
      <circle r={9} fill={C.ink} />
      <rect x={-92} y={26} width={184} height={50} rx={8} fill={C.ink} />
      <text x={0} y={63} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={34} fill="#fff" letterSpacing={2}>NERVE {Math.round(v)}</text>
    </g>
  );
};
export const DayBadge: React.FC<{t: number}> = ({t}) => {
  const s = eOut(t / 0.25) * (1 + Math.sin(clamp(t / 0.4) * Math.PI) * 0.08);
  return (
    <g transform={`translate(860 200) rotate(-4) scale(${s})`}>
      <rect x={-130} y={-56} width={260} height={112} rx={14} fill={C.ink} />
      <rect x={-122} y={-48} width={244} height={96} rx={10} fill={C.red} />
      <text x={0} y={30} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={84} fill="#fff" letterSpacing={-1}>DAY 1</text>
    </g>
  );
};

// ---------- captions ----------
export const Caption: React.FC<{text: string; gold?: string[]; y?: number; age: number; italic?: boolean}> = ({text, gold = [], y = 1290, age, italic}) => {
  const words = text.split(' '); const s = 0.92 + 0.08 * eOut(age / 0.12);
  // two lines max, 860 wide: rough measure at 78px
  const est = (w: string) => w.length * 41 + 22;
  const lines: string[][] = [[]]; let wsum = 0;
  for (const w of words) { if (wsum + est(w) > 860 && lines[lines.length - 1].length) { lines.push([]); wsum = 0; } lines[lines.length - 1].push(w); wsum += est(w); }
  return (
    <g transform={`translate(540 ${y}) scale(${s})`} fontFamily={FONT} fontWeight={900} fontSize={78} fontStyle={italic ? 'italic' : 'normal'} textAnchor="middle" letterSpacing={-1}>
      {lines.map((ln, i) => {
        const yy = (i - (lines.length - 1) / 2) * 88 + 28;
        const spans = ln.map((w, j) => <tspan key={j} fill={gold.includes(w.replace(/[^A-Za-z']/g, '').toLowerCase()) ? C.gold : '#fff'}>{w + (j < ln.length - 1 ? ' ' : '')}</tspan>);
        return (
          <g key={i}>
            <text x={4} y={yy + 4} fill="#000" stroke="#000" strokeWidth={16} strokeLinejoin="round" opacity={0.55}>{ln.join(' ')}</text>
            <text x={0} y={yy} fill={C.ink} stroke={C.ink} strokeWidth={16} strokeLinejoin="round">{ln.join(' ')}</text>
            <text x={0} y={yy}>{spans}</text>
          </g>
        );
      })}
    </g>
  );
};

// ---------- your hand (foreground), from a navy sleeve ----------
export const YourHand: React.FC<{x: number; y: number; rot: number; s?: number; grip?: number}> = ({x, y, rot, s = 1, grip = 1}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <Shape d="M-60 -900 L60 -900 L54 -40 C40 -20 -40 -20 -54 -40Z" fill={C.sleeve} w={8} />
    <path d="M-60 -900 L-20 -900 L-24 -30 C-36 -26 -48 -32 -54 -40Z" fill={C.sleeveS} />
    <Shape d="M-58 -60 L58 -60 L56 -20 L-56 -20Z" fill={C.sleeveS} w={7} />
    <Shape d={`M-46 -22 C-60 20 -58 ${60 + 30 * (1 - grip)} -36 ${84 + 40 * (1 - grip)} C-10 ${96 + 40 * (1 - grip)} 26 ${94 + 40 * (1 - grip)} 44 ${76 + 30 * (1 - grip)} C58 40 58 10 46 -22Z`} fill={C.handSkin} w={7} />
    <path d="M-46 -22 C-60 20 -58 60 -36 84 L-20 84 C-36 50 -36 10 -30 -22Z" fill={C.handSkinS} />
    {[-24, -4, 16].map((fx, i) => <path key={i} d={`M${fx + 8} 20 Q${fx + 6} 54 ${fx + 10} ${80 + 30 * (1 - grip)}`} stroke={C.ink} strokeWidth={3.5} fill="none" opacity={0.75} />)}
    <Shape d="M40 -6 C74 0 84 34 66 52 C56 60 44 50 40 36Z" fill={C.handSkin} w={6} />
  </g>
);

// ---------- theft close: tray, chains, gems, bag ----------
const RG = rng(21);
const GEMS = Array.from({length: 14}, (_, i) => ({x: (RG() - 0.5) * 140, y: (RG() - 0.5) * 34, c: i % 3 === 0 ? C.emerald : i % 3 === 1 ? C.ruby : C.gold, r: 10 + RG() * 8, d: RG() * 0.5, k: i}));
export const TheftProps: React.FC<{t: number}> = ({t}) => {
  // t local seconds from shot start; tray tips 0.4→1.2, gems fall into the bag
  const tip = ease((t - 0.35) / 0.6) * 28;
  return (
    <g>
      {/* bag held open at right */}
      <g transform="translate(720 1220)">
        <Shape d="M-130 -60 C-150 60 -110 210 0 230 C110 210 150 60 130 -60 C60 -40 -60 -40 -130 -60Z" fill="#9C7A4E" w={8} />
        <path d="M-130 -60 C-150 60 -110 210 0 230 C-60 180 -90 80 -84 -46Z" fill="#7A5B36" />
        {Array.from({length: 9}, (_, i) => <path key={i} d={`M${-110 + i * 27} -40 Q${-100 + i * 25} 90 ${-60 + i * 15} 210`} stroke="#7A5B36" strokeWidth={3} fill="none" opacity={0.6} />)}
        <ellipse cx={0} cy={-52} rx={130} ry={28} fill="#2A2018" stroke={C.ink} strokeWidth={7} />
        <path d="M-130 -60 C-60 -30 60 -30 130 -60" stroke={C.ink} strokeWidth={7} fill="none" />
      </g>
      {/* falling gems */}
      {GEMS.map((g) => {
        const u = clamp((t - 0.7 - g.d) / 0.55); if (u <= 0 || u >= 1) return null;
        const x = lerp(430 + g.x * 0.6, 700 + g.x * 0.5, u), y = lerp(1100 + g.y, 1180, u) - Math.sin(u * Math.PI) * 60 + u * u * 40;
        return <g key={g.k} transform={`translate(${x} ${y}) rotate(${u * 300})`}><path d={`M0 ${-g.r} L${g.r * 0.8} 0 L0 ${g.r} L${-g.r * 0.8} 0Z`} fill={g.c} stroke={C.ink} strokeWidth={4} /><path d={`M0 ${-g.r} L${g.r * 0.3} 0 L0 ${g.r * 0.4}Z`} fill="#fff" opacity={0.4} /></g>;
      })}
      {/* tray at left in his hand, tipping toward the bag */}
      <g transform={`translate(420 1110) rotate(${tip})`}>
        <Shape d="M-170 -24 L170 -24 L160 26 L-160 26Z" fill={C.velvet} w={8} />
        <path d="M-158 -14 L158 -14 L152 18 L-152 18Z" fill="#3A4F86" />
        {GEMS.map((g) => (t - 0.7 - g.d) > 0 ? null : <g key={g.k} transform={`translate(${g.x} ${g.y * 0.4 - 4})`}><path d={`M0 ${-g.r} L${g.r * 0.8} 0 L0 ${g.r} L${-g.r * 0.8} 0Z`} fill={g.c} stroke={C.ink} strokeWidth={4} /></g>)}
        {t < 1.0 && <path d="M-140 -6 Q-100 18 -60 -4 Q-20 18 20 -4 Q60 18 100 -6" stroke={C.gold} strokeWidth={9} fill="none" strokeLinecap="round" />}
        {t < 1.0 && <path d="M-140 -6 Q-100 18 -60 -4 Q-20 18 20 -4 Q60 18 100 -6" stroke={C.goldS} strokeWidth={3} fill="none" strokeDasharray="6 8" />}
      </g>
      {/* a chain sliding over the lip */}
      {t > 0.75 && t < 1.6 && (() => { const u = clamp((t - 0.75) / 0.8); return <path d={`M${560 + u * 60} ${1120 + u * 40} q30 ${20 + u * 40} 60 ${10 + u * 70} q30 ${-10 + u * 30} 60 ${20 + u * 30}`} stroke={C.gold} strokeWidth={10} fill="none" strokeLinecap="round" opacity={1 - u * 0.6} />; })()}
    </g>
  );
};

// ---------- empty bag upside down in your hand ----------
export const EmptyBag: React.FC<{t: number}> = ({t}) => {
  const sway = Math.sin(t * 5) * 3 * Math.exp(-t * 1.2);
  const thread = clamp((t - 1.0) / 0.9);
  return (
    <g>
      <rect width={1080} height={1920} fill={C.plaster} />
      {Array.from({length: 7}, (_, i) => <rect key={i} x={i * 160} y={0} width={56} height={1920} fill={C.plasterS} opacity={0.35} />)}
      <rect width={1080} height={1920} fill="#1E2A44" opacity={0.3} />
      <g transform={`translate(540 330) rotate(${sway})`}>
        <Shape d="M-120 40 C-170 260 -150 520 -170 760 C-60 800 60 800 170 760 C150 520 170 260 120 40 C60 70 -60 70 -120 40Z" fill="#9C7A4E" w={9} />
        <path d="M-120 40 C-170 260 -150 520 -170 760 C-120 770 -100 770 -90 770 C-110 520 -120 260 -60 60Z" fill="#7A5B36" />
        {Array.from({length: 8}, (_, i) => <path key={i} d={`M${-90 + i * 26} 70 Q${-100 + i * 28} 400 ${-130 + i * 37} 760`} stroke="#7A5B36" strokeWidth={4} fill="none" opacity={0.6} />)}
        <ellipse cx={0} cy={770} rx={170} ry={40} fill="#2A2018" stroke={C.ink} strokeWidth={8} />
        <path d="M-150 790 Q0 830 150 790" stroke={C.ink} strokeWidth={5} fill="none" />
        {/* one loose thread drifts down */}
        <path d={`M30 800 q${10 + thread * 20} ${60 + thread * 300} ${-20 + Math.sin(t * 6) * 18} ${100 + thread * 560}`} stroke="#C9A878" strokeWidth={5} fill="none" strokeLinecap="round" />
        <YourHand x={0} y={-10} rot={0} s={1.1} grip={1} />
      </g>
    </g>
  );
};

// ---------- notebook: six pencil marks ----------
export const Notebook: React.FC<{marks: number[]; t: number}> = ({marks, t}) => {
  const n = marks.filter((m) => t > m).length;
  const pen = marks.find((m) => t < m + 0.15) ?? marks[marks.length - 1];
  return (
    <g>
      <rect width={1080} height={1920} fill="#3A3238" />
      <g transform="rotate(-4 540 960)">
        <rect x={110} y={380} width={860} height={1160} rx={12} fill="#000" opacity={0.35} transform="translate(16 18)" />
        <Shape d="M110 380 L970 380 L970 1540 L110 1540Z" fill={C.cream} w={8} />
        {Array.from({length: 16}, (_, i) => <line key={i} x1={110} x2={970} y1={470 + i * 66} y2={470 + i * 66} stroke="#8FB3C9" strokeWidth={3} />)}
        <line x1={230} x2={230} y1={380} y2={1540} stroke="#D46A6A" strokeWidth={4} />
        {Array.from({length: 9}, (_, i) => <circle key={i} cx={150} cy={430 + i * 125} r={14} fill="#3A3238" />)}
        <text x={290} y={590} fontFamily={SERIF} fontStyle="italic" fontSize={64} fill="#38414F">lies</text>
        {Array.from({length: 6}, (_, i) => {
          const u = clamp((t - marks[i]) / 0.12); if (u <= 0) return null;
          const gate = i === 4;
          const x0 = gate ? 330 : 330 + i * 70, y0 = gate ? 790 : 680, x1 = gate ? 640 : 330 + i * 70 + 14, y1 = gate ? 690 : 900;
          const ix = i === 5 ? 760 : x0, ix1 = i === 5 ? 774 : x1;
          return <line key={i} x1={ix} y1={y0} x2={lerp(ix, ix1, u)} y2={lerp(y0, y1, u)} stroke="#2E2C30" strokeWidth={13} strokeLinecap="round" />;
        })}
        {/* pencil */}
        {(() => { const i = Math.min(5, marks.indexOf(pen)); const px = i === 4 ? 600 : i === 5 ? 770 : 340 + i * 70; const lift = Math.abs(Math.sin((t - pen) * 9)) * 30; return (
          <g transform={`translate(${px} ${860 - lift}) rotate(28)`}>
            <path d="M-14 0 L14 0 L14 -520 L-14 -520Z" fill={C.gold} stroke={C.ink} strokeWidth={6} />
            <path d="M-14 0 L14 0 L0 46Z" fill="#E8C9A0" stroke={C.ink} strokeWidth={6} />
            <path d="M-5 32 L5 32 L0 46Z" fill={C.ink} />
            <rect x={-14} y={-560} width={28} height={40} fill="#E59AA0" stroke={C.ink} strokeWidth={6} />
          </g>
        ); })()}
      </g>
      <text x={540} y={1720} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={0}>{n}</text>
    </g>
  );
};

// ---------- cream diagram: one waveform copied between six squares ----------
const wave = (cx: number, cy: number, w: number, amp: number) => {
  const pts: [number, number][] = [];
  for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push([cx - w / 2 + u * w, cy - Math.sin(u * Math.PI * 4) * amp * Math.sin(u * Math.PI)]); }
  return curveD(pts);
};
export const Diagram: React.FC<{t: number}> = ({t}) => {
  const sq = [[260, 640], [540, 640], [820, 640], [820, 980], [540, 980], [260, 980]];
  const route = curveD([[160, 420], [260, 520], [260, 640], [400, 640], [540, 640], [680, 640], [820, 640], [820, 810], [820, 980], [680, 980], [540, 980], [400, 980], [260, 980], [260, 1150], [380, 1260]]);
  const prog = clamp(t / 2.4);
  return (
    <g>
      <rect width={1080} height={1920} fill={C.cream} />
      {Array.from({length: 40}, (_, i) => <line key={i} x1={0} x2={1080} y1={i * 52} y2={i * 52} stroke={C.creamS} strokeWidth={2} opacity={0.6} />)}
      <path d={route} stroke={C.ink} strokeWidth={7} fill="none" strokeDasharray="3000" strokeDashoffset={3000 * (1 - prog)} strokeLinecap="round" />
      {sq.map(([x, y], i) => {
        const hit = clamp((prog * 6.4 - i - 0.3) * 3);
        return (
          <g key={i}>
            <rect x={x - 105} y={y - 105} width={210} height={210} fill={hit > 0 ? '#FBF4E2' : C.cream} stroke={C.ink} strokeWidth={8} rx={6} />
            {hit > 0 && <path d={wave(x, y, 150, 48 * eOut(hit))} stroke={C.wine} strokeWidth={9} fill="none" strokeLinecap="round" />}
            {hit > 0 && hit < 1 && <circle cx={x} cy={y} r={130 * hit} fill="none" stroke={C.wine} strokeWidth={4} opacity={1 - hit} />}
          </g>
        );
      })}
      {/* the original lie, travelling */}
      {prog < 1 && (() => { const g = Math.min(5, Math.floor(prog * 6.4)); return <g opacity={0.9}><path d={wave(160 + prog * 120, 420, 90, 24)} stroke={C.ink} strokeWidth={6} fill="none" opacity={g < 1 ? 1 : 0} /></g>; })()}
      <text x={540} y={1450} textAnchor="middle" fontFamily={SERIF} fontStyle="italic" fontSize={60} fill={C.ink} opacity={0.75}>fig. 1 — one lie, six copies</text>
    </g>
  );
};

// ---------- newspaper POV foreground ----------
export const Newspaper: React.FC<{turn: number; corner: number}> = ({turn, corner}) => {
  const top = 1180 - corner * 40;
  const cols = (x0: number, x1: number, y0: number) => Array.from({length: 9}, (_, i) => <rect key={i} x={x0} y={y0 + i * 34} width={(x1 - x0) * (i % 4 === 3 ? 0.6 : 1)} height={12} fill="#8E8A80" opacity={0.6} />);
  const flip = turn > 0 && turn < 1;
  return (
    <g>
      <path d={`M-20 ${top + 20} L1100 ${top} L1100 1960 L-20 1960Z`} fill="#000" opacity={0.25} transform="translate(0 -18)" />
      <Shape d={`M-20 ${top + 20} L540 ${top + 6} L1100 ${top} L1100 1960 L-20 1960Z`} fill="#ECE6D6" w={8} />
      <path d={`M540 ${top + 6} L540 1960`} stroke="#B9B2A0" strokeWidth={5} />
      <text x={270} y={top + 100} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={70} fill={C.ink}>THE DAILY</text>
      <rect x={40} y={top + 130} width={460} height={8} fill={C.ink} />
      <text x={270} y={top + 210} textAnchor="middle" fontFamily={SERIF} fontWeight={700} fontSize={44} fill={C.ink}>JEWELS STILL MISSING</text>
      {cols(50, 250, top + 250)}{cols(290, 490, top + 250)}
      <rect x={590} y={top + 60} width={440} height={240} fill="#B9B2A0" />
      <path d={`M600 ${top + 290} L700 ${top + 160} L780 ${top + 230} L860 ${top + 130} L1020 ${top + 290}Z`} fill="#8E8A80" />
      {cols(590, 790, top + 330)}{cols(830, 1030, top + 330)}
      {/* page turning from right to left */}
      {flip && (() => { const x = lerp(1100, -20, ease(turn)); const lift = Math.sin(turn * Math.PI) * 220; return (
        <Shape d={`M540 ${top + 6} L${x} ${top - lift} Q${(x + 540) / 2} ${top + 600 - lift * 0.5} ${x} 1960 L540 1960Z`} fill="#F4EFE2" w={7} />
      ); })()}
      {corner > 0 && <Shape d={`M1100 ${top} L${1100 - 140 * corner} ${top} Q${1100 - 60 * corner} ${top - 80 * corner} 1100 ${top + 180 * corner}Z`} fill="#F4EFE2" w={6} />}
      {/* your thumbs */}
      <g transform={`translate(70 ${top + 90}) rotate(-80)`}><Shape d="M0 0 C40 -20 120 -16 150 10 C140 40 40 50 0 36Z" fill={C.handSkin} w={6} /></g>
      <g transform={`translate(1010 ${top + 80}) rotate(-100) scale(1 -1)`}><Shape d="M0 0 C40 -20 120 -16 150 10 C140 40 40 50 0 36Z" fill={C.handSkin} w={6} /></g>
    </g>
  );
};

// ---------- evidence paper ----------
export const Paper: React.FC<{stamp: number; t: number}> = ({stamp, t}) => {
  const st = t - stamp; const s = st < 0 ? 0 : st < 0.08 ? lerp(1.6, 0.94, st / 0.08) : lerp(0.94, 1, clamp((st - 0.08) / 0.1));
  const shake = st > 0 && st < 0.15 ? Math.sin(st * 120) * 6 * (1 - st / 0.15) : 0;
  const slots = [[245, 1135], [540, 1135], [835, 1135], [392, 1285], [688, 1285]];
  return (
    <g transform={`translate(${shake} 0)`}>
      <rect width={1080} height={1920} fill="#3E5654" />
      {Array.from({length: 14}, (_, i) => <line key={i} x1={i * 80} x2={i * 80} y1={0} y2={1920} stroke="#344947" strokeWidth={4} />)}
      {Array.from({length: 26}, (_, i) => <line key={'h' + i} x1={0} x2={1080} y1={i * 80} y2={i * 80} stroke="#344947" strokeWidth={4} />)}
      <rect x={86} y={380} width={910} height={1080} fill="#000" opacity={0.35} />
      <Shape d="M70 360 L980 360 L980 1440 L70 1440Z" fill={C.cream} w={9} />
      <circle cx={525} cy={392} r={16} fill={C.red} stroke={C.ink} strokeWidth={5} />
      <text x={525} y={510} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={112} fill={C.red} letterSpacing={-2}>STOLEN</text>
      <text x={525} y={600} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={76} fill={C.ink} letterSpacing={-1}>JEWELLERY</text>
      {/* picture: the empty velvet tray */}
      <g transform="translate(525 790)">
        <Shape d="M-300 -150 L300 -150 L300 150 L-300 150Z" fill="#C6DAD6" w={7} />
        <Shape d="M-220 0 L220 0 L200 60 L-200 60Z" fill={C.velvet} w={7} />
        <path d="M-200 10 L200 10 L188 48 L-188 48Z" fill="#3A4F86" />
        {[-150, -70, 10, 90, 160].map((x, i) => <ellipse key={i} cx={x} cy={28} rx={22} ry={9} fill="#26355E" />)}
        <text x={0} y={-60} textAnchor="middle" fontFamily={SERIF} fontStyle="italic" fontSize={46} fill={C.ink}>last seen: here</text>
      </g>
      <text x={525} y={1040} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={64} fill={C.ink}>THEY ARE:</text>
      {slots.map(([x, y], i) => (
        <g key={i}>
          {i === 0 && st > 0 ? (
            <g transform={`translate(${x} ${y}) scale(${s})`}>
              <rect x={-134} y={-56} width={268} height={112} rx={8} fill="#F7EFD9" stroke={C.wine} strokeWidth={7} />
              <text x={0} y={25} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={68} fill={C.wine} letterSpacing={-1}>UNDER</text>
            </g>
          ) : (
            <rect x={x - 128} y={y - 46} width={256} height={92} rx={6} fill={C.ink} />
          )}
        </g>
      ))}
    </g>
  );
};

// ---------- end cards ----------
export const EndCards: React.FC<{t: number; popA: number; popB: number; frame: number}> = ({t, popA, popB, frame}) => {
  const pa = clamp((t - popA) / 0.18), pb = clamp((t - popB) / 0.18);
  const bounce = (u: number) => u <= 0 ? 0.9 : u < 1 ? 0.9 + Math.sin(u * Math.PI) * 0.2 + u * 0.1 : 1;
  const face: Face = {...FACE0, turn: Math.sin(frame / 14) * 0.8, gx: Math.sin(frame / 14 + 1.2), smile: 0.3, browL: 0.3};
  const floor = Math.floor(frame / 3) % 99;
  const Card: React.FC<{x: number; letter: string; label: string[]; pop: number; children: React.ReactNode; tint: string}> = ({x, letter, label, pop, children, tint}) => (
    <g transform={`translate(${x + 205} 1080) scale(${bounce(pop)}) translate(${-205} -360)`}>
      <rect x={10} y={14} width={410} height={720} rx={26} fill="#000" opacity={0.3} />
      <rect x={0} y={0} width={410} height={720} rx={26} fill={tint} stroke={C.ink} strokeWidth={9} />
      {children}
      <circle cx={205} cy={0} r={72} fill={C.ink} />
      <circle cx={205} cy={0} r={62} fill={C.gold} />
      <text x={205} y={34} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={96} fill={C.ink}>{letter}</text>
      {label.map((l, i) => <text key={i} x={205} y={600 + i * 78} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={70} fill={C.ink} letterSpacing={-1}>{l}</text>)}
    </g>
  );
  return (
    <g>
      <rect width={1080} height={1920} fill={C.plaster} />
      {Array.from({length: 7}, (_, i) => <rect key={i} x={i * 160} y={0} width={56} height={1920} fill={C.plasterS} opacity={0.35} />)}
      <g transform={`translate(540 ${430}) rotate(-3)`}>
        <text x={6} y={8} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={118} fill={C.ink} stroke={C.ink} strokeWidth={22} strokeLinejoin="round">TOMORROW,</text>
        <text x={0} y={0} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={118} fill={C.gold} stroke={C.ink} strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">TOMORROW,</text>
        <text x={6} y={138} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={118} fill={C.ink} stroke={C.ink} strokeWidth={22} strokeLinejoin="round">YOU PICK</text>
        <text x={0} y={130} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={118} fill="#fff" stroke={C.ink} strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">YOU PICK</text>
      </g>
      <Card x={110} letter="A" label={['MIRROR', 'ROOM']} pop={pa} tint="#CFE0DD">
        <ellipse cx={205} cy={270} rx={150} ry={200} fill={C.gold} stroke={C.ink} strokeWidth={8} />
        <ellipse cx={205} cy={270} rx={124} ry={174} fill="#B9D3D6" stroke={C.ink} strokeWidth={6} />
        <clipPath id="mirA"><ellipse cx={205} cy={270} rx={124} ry={174} /></clipPath>
        <g clipPath="url(#mirA)">
          <KCtx.Provider value={9}><g transform="translate(205 300) scale(9)"><HeadFront f={face} /></g></KCtx.Provider>
          <path d="M100 120 L180 120 L80 300Z" fill="#fff" opacity={0.25} />
        </g>
      </Card>
      <Card x={560} letter="B" label={['ENDLESS', 'LIFT']} pop={pb} tint="#E8D3C7">
        <rect x={120} y={92} width={170} height={56} rx={8} fill={C.ink} />
        <text x={205} y={136} textAnchor="middle" fontFamily="'JetBrains Mono', monospace" fontWeight={800} fontSize={48} fill="#FF8A3D">{String(floor).padStart(2, '0')}</text>
        <path d={`M190 82 L205 64 L220 82Z`} fill="#FF8A3D" opacity={frame % 10 < 5 ? 1 : 0.3} />
        <rect x={70} y={170} width={270} height={320} fill="#9AA5A2" stroke={C.ink} strokeWidth={8} />
        <rect x={80} y={180} width={122} height={300} fill="#B8C2BF" stroke={C.ink} strokeWidth={5} />
        <rect x={208} y={180} width={122} height={300} fill="#B8C2BF" stroke={C.ink} strokeWidth={5} />
        <path d="M100 200 L130 200 L90 300Z" fill="#fff" opacity={0.3} />
        <circle cx={360} cy={300} r={14} fill={C.gold} stroke={C.ink} strokeWidth={5} />
      </Card>
    </g>
  );
};
