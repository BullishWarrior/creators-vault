import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, Easing} from 'remotion';

const F = 'Liberation Sans, DejaVu Sans, Helvetica, Arial, sans-serif';
const S = 'Helvetica, Arial, sans-serif';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.out(Easing.cubic);
const rnd = (n: number) => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const Grain: React.FC<{o?: number}> = ({o = 0.16}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{mixBlendMode: 'overlay', opacity: o}}><svg width="100%" height="100%"><filter id={`g${f % 6}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={f % 6} /></filter><rect width="100%" height="100%" filter={`url(#g${f % 6})`} /></svg></AbsoluteFill>;
};
const Vig: React.FC = () => <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.65) 100%)'}} />;

/* 1 ── THE LAST 24 HOURS: clock + route map + timestamped lines */
export const LastHours: React.FC = () => {
  const f = useCurrentFrame();
  const mins = interpolate(f, [0, 150], [11 * 60 + 40, 12 * 60 + 12], clamp);
  const hh = Math.floor(mins / 60), mm = Math.floor(mins % 60);
  const route = interpolate(f, [40, 120], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const lines = [[18, '11:44', 'Crowds break through the police lines'], [62, '12:08', 'He flees by helicopter from the roof']];
  const B = {x: 560, y: 1230}, T = {x: 330, y: 930};
  const path = `M${B.x} ${B.y} C ${B.x - 40} ${B.y - 180}, ${T.x + 160} ${T.y + 170}, ${T.x} ${T.y}`;
  return (
    <AbsoluteFill style={{background: '#07090d', fontFamily: S}}>
      <AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(120,160,200,.07) 1px, transparent 1px), linear-gradient(90deg, rgba(120,160,200,.07) 1px, transparent 1px)', backgroundSize: '60px 60px'}} />
      <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', color: '#7d8ea3', fontSize: 34, letterSpacing: 10}}>22 DECEMBER 1989</div>
      <div style={{position: 'absolute', top: 170, width: '100%', textAlign: 'center', color: '#fff', fontFamily: F, fontWeight: 900, fontSize: 250, letterSpacing: -6, fontVariantNumeric: 'tabular-nums'}}>{String(hh).padStart(2, '0')}<span style={{opacity: f % 30 < 15 ? 1 : 0.25}}>:</span>{String(mm).padStart(2, '0')}</div>
      <svg width="1080" height="1920" style={{position: 'absolute', inset: 0}}>
        <path d={path} fill="none" stroke="#2a3340" strokeWidth="6" strokeDasharray="4 16" />
        <path d={path} fill="none" stroke="#ff4d4d" strokeWidth="9" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - route} />
        {[[B, 'BUCHAREST'], [T, 'TÂRGOVIȘTE']].map(([p, n], i) => { const pt = p as {x: number; y: number}; return <g key={i}><circle cx={pt.x} cy={pt.y} r={14} fill={i ? '#fff' : '#ff4d4d'} /><circle cx={pt.x} cy={pt.y} r={14 + (f % 40)} fill="none" stroke={i ? '#fff' : '#ff4d4d'} opacity={1 - (f % 40) / 40} /><text x={pt.x + 30} y={pt.y + 10} fill="#cfd8e3" fontSize="34" fontFamily={F} fontWeight={900} letterSpacing="2">{n as string}</text></g>; })}
      </svg>
      <div style={{position: 'absolute', left: 70, right: 70, top: 520}}>
        {lines.map(([s, t, txt], i) => { const k = interpolate(f, [s as number, (s as number) + 10], [0, 1], {...clamp, easing: ease}); return <div key={i} style={{opacity: k, transform: `translateY(${(1 - k) * 30}px)`, borderLeft: '8px solid #ff4d4d', padding: '10px 22px', marginBottom: 22, background: 'rgba(255,255,255,.06)'}}><div style={{color: '#ff4d4d', fontFamily: F, fontWeight: 900, fontSize: 34, letterSpacing: 3}}>{t as string}</div><div style={{color: '#fff', fontSize: 46, fontWeight: 800, lineHeight: 1.15}}>{txt as string}</div></div>; })}
      </div>
      <div style={{position: 'absolute', bottom: 150, width: '100%', textAlign: 'center', color: '#fff', fontFamily: F, fontWeight: 900, fontSize: 58, opacity: interpolate(f, [100, 115], [0, 1], clamp)}}>HIS LAST 3 DAYS <span style={{color: '#ff4d4d'}}>▸</span></div>
      <Vig /><Grain o={0.1} />
    </AbsoluteFill>
  );
};

/* 2 ── PHONE POV: group chat on the night the Wall opened */
export const PhoneChat: React.FC = () => {
  const f = useCurrentFrame();
  const msgs: [number, boolean, string][] = [[8, false, 'did you see the press conference??'], [34, true, 'he said travel is free. immediately'], [62, false, 'they cannot mean tonight'], [92, false, 'EVERYONE is going to Bornholmer Str'], [122, true, 'coming. wait for me']];
  const bump = interpolate(f, [0, 150], [0, 1]);
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#1a1a22,#0b0b10)', fontFamily: S}}>
      <div style={{position: 'absolute', left: 70, top: 120, width: 940, height: 1680, borderRadius: 90, background: '#0f1218', border: '6px solid #2b303b', boxShadow: '0 40px 90px #000'}}>
        <div style={{padding: '60px 50px 24px', borderBottom: '2px solid #222833', color: '#fff'}}>
          <div style={{fontSize: 30, color: '#6f7a8c', letterSpacing: 3}}>9 NOV 1989 · 19:0{Math.min(9, 4 + Math.floor(bump * 5))}</div>
          <div style={{fontSize: 56, fontWeight: 800, marginTop: 6}}>Lena 🇩🇪 (East Berlin)</div>
        </div>
        <div style={{padding: '40px 40px'}}>
          {msgs.map(([s, me, t], i) => { const k = interpolate(f, [s, s + 8], [0, 1], {...clamp, easing: ease}); const typing = f > s - 18 && f < s; return <React.Fragment key={i}>
            {typing && !me && <div style={{background: '#232a36', borderRadius: 40, padding: '20px 30px', width: 150, marginBottom: 20, color: '#8b96a8', fontSize: 52, letterSpacing: 6}}>•••</div>}
            {f >= s && <div style={{display: 'flex', justifyContent: me ? 'flex-end' : 'flex-start', opacity: k, transform: `scale(${0.92 + 0.08 * k})`, transformOrigin: me ? 'right' : 'left', marginBottom: 22}}><div style={{maxWidth: 680, background: me ? '#2f7cf6' : '#232a36', color: '#fff', borderRadius: 44, padding: '26px 36px', fontSize: 46, lineHeight: 1.22, fontWeight: 600}}>{t}</div></div>}
          </React.Fragment>; })}
        </div>
      </div>
      <div style={{position: 'absolute', top: 40, width: '100%', textAlign: 'center', color: '#fff', fontFamily: F, fontWeight: 900, fontSize: 36, opacity: 0.8}}>YOU ARE IN EAST BERLIN</div>
      <Vig /><Grain o={0.06} />
    </AbsoluteFill>
  );
};

/* 3 ── COLLAPSE CARTOGRAM: 15 republics go dark */
const REP: [string, string][] = [['LITHUANIA', 'Mar 1990'], ['LATVIA', 'May 1990'], ['GEORGIA', 'Apr 1991'], ['ESTONIA', 'Aug 1991'], ['UKRAINE', 'Aug 1991'], ['BELARUS', 'Aug 1991'], ['MOLDOVA', 'Aug 1991'], ['AZERBAIJAN', 'Aug 1991'], ['KYRGYZSTAN', 'Aug 1991'], ['UZBEKISTAN', 'Aug 1991'], ['TAJIKISTAN', 'Sep 1991'], ['ARMENIA', 'Sep 1991'], ['TURKMENISTAN', 'Oct 1991'], ['KAZAKHSTAN', 'Dec 1991'], ['RUSSIA', 'Dec 1991']];
export const Collapse: React.FC = () => {
  const f = useCurrentFrame();
  const gone = Math.min(15, Math.floor(interpolate(f, [12, 120], [0, 15.99], {...clamp, easing: Easing.in(Easing.quad)})));
  const cur = REP[Math.max(0, gone - 1)];
  return (
    <AbsoluteFill style={{background: '#0b0608', fontFamily: F, fontWeight: 900}}>
      <div style={{position: 'absolute', top: 110, width: '100%', textAlign: 'center', color: '#e63946', fontSize: 40, letterSpacing: 12}}>SOVIET UNION</div>
      <div style={{position: 'absolute', top: 170, width: '100%', textAlign: 'center', color: '#fff', fontSize: 330, lineHeight: 1}}>{15 - gone}</div>
      <div style={{position: 'absolute', top: 520, width: '100%', textAlign: 'center', color: '#9a8f92', fontSize: 38, letterSpacing: 6}}>REPUBLICS LEFT</div>
      <div style={{position: 'absolute', top: 640, left: 60, right: 60, display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 16}}>
        {REP.map(([n], i) => { const dead = i < gone; const justNow = i === gone - 1; const sh = justNow ? Math.sin(f * 2.5) * 6 : 0; return <div key={n} style={{height: 170, borderRadius: 14, background: dead ? '#1a1416' : '#c1121f', color: dead ? '#3b3236' : '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 28, textAlign: 'center', letterSpacing: 1, border: justNow ? '5px solid #fff' : '5px solid transparent', transform: `translateX(${sh}px)`, textDecoration: dead ? 'line-through' : 'none'}}>{n}</div>; })}
      </div>
      <div style={{position: 'absolute', bottom: 180, width: '100%', textAlign: 'center', color: '#fff', fontSize: 66}}>{gone > 0 && <>{cur[0]} <span style={{color: '#e63946'}}>LEAVES · {cur[1]}</span></>}</div>
      <Vig /><Grain o={0.1} />
    </AbsoluteFill>
  );
};

/* 4 ── ARCHIVAL PHOTO TREATMENT (stand-in image until a licensed photo is dropped into public/photos/) */
export const Archival: React.FC<{src?: string}> = ({src}) => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, 150], [1.0, 1.18]);
  const px = interpolate(f, [0, 150], [0, -40]);
  const flick = 0.92 + rnd(Math.floor(f / 2)) * 0.12;
  const ph = (
    <div style={{position: 'absolute', inset: -80, transform: `scale(${z}) translateX(${px}px)`}}>
      {src ? <img src={src} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : <>
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(#6b7078,#a9a49a 60%,#3d3a36)'}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: '48%', height: 200, background: '#2a2926'}} />
        {Array.from({length: 46}, (_, i) => { const x = rnd(i) * 1100, h = 160 + rnd(i + 9) * 150, y = 1040 + rnd(i + 3) * 160; return <div key={i} style={{position: 'absolute', left: x, top: y - h, width: 56 + rnd(i + 5) * 24, height: h, borderRadius: '30px 30px 6px 6px', background: `rgba(${20 + rnd(i) * 30},${18 + rnd(i) * 25},${18 + rnd(i) * 20},.92)`}} />; })}
      </>}
    </div>
  );
  return (
    <AbsoluteFill style={{background: '#000', filter: `sepia(.55) contrast(1.12) brightness(${flick})`}}>
      {ph}
      <AbsoluteFill style={{background: 'linear-gradient(rgba(0,0,0,.0) 55%, rgba(0,0,0,.85))'}} />
      <Vig /><Grain o={0.32} />
      <AbsoluteFill style={{pointerEvents: 'none'}}>{Array.from({length: 5}, (_, i) => <div key={i} style={{position: 'absolute', left: rnd(Math.floor(f / 3) + i) * 1080, top: 0, width: 2, height: 1920, background: 'rgba(255,255,255,.08)'}} />)}</AbsoluteFill>
      <div style={{position: 'absolute', left: 70, right: 70, bottom: 200, color: '#fff', fontFamily: F, fontWeight: 900, fontSize: 80, lineHeight: 1.02, opacity: interpolate(f, [20, 38], [0, 1], clamp), transform: `translateY(${interpolate(f, [20, 38], [26, 0], clamp)}px)`}}>THE NIGHT <span style={{color: '#ffd166'}}>NOBODY</span> WENT HOME</div>
      <div style={{position: 'absolute', left: 74, bottom: 150, color: '#c9c2b4', fontFamily: S, fontSize: 30, letterSpacing: 6, opacity: interpolate(f, [50, 70], [0, 1], clamp)}}>BERLIN · 9 NOVEMBER 1989</div>
    </AbsoluteFill>
  );
};

/* 5 ── PAPER-CUTOUT STYLE: one consistent flat character kit */
const Cut: React.FC<{x: number; y: number; s?: number; c: string; hat?: string; arm?: boolean; t: number; sign?: string}> = ({x, y, s = 1, c, hat, arm, t, sign}) => {
  const bob = Math.sin(t * 0.25 + x) * 6;
  return (
    <g transform={`translate(${x} ${y + bob}) scale(${s})`} style={{filter: 'drop-shadow(8px 10px 0 rgba(0,0,0,.28))'}}>
      <rect x={-34} y={-20} width={68} height={130} rx={24} fill={c} />
      <circle cx={0} cy={-62} r={38} fill="#f0c9a0" />
      {hat && <path d={`M-40 -70 Q0 -118 40 -70 Z`} fill={hat} />}
      <circle cx={-13} cy={-62} r={4.5} fill="#222" /><circle cx={13} cy={-62} r={4.5} fill="#222" />
      <rect x={-26} y={106} width={20} height={44} rx={8} fill="#2c2c34" /><rect x={6} y={106} width={20} height={44} rx={8} fill="#2c2c34" />
      {arm && <g transform={`rotate(${-150 + Math.sin(t * 0.4) * 14} 34 0)`}><rect x={30} y={-6} width={18} height={78} rx={9} fill={c} /></g>}
      {sign && <g><rect x={36} y={-190 + bob * 0.2} width={14} height={140} fill="#6b4a2c" /><rect x={-40} y={-250} width={190} height={84} rx={8} fill="#f6f1e4" /><text x={55} y={-196} textAnchor="middle" fontFamily={F} fontWeight={900} fontSize={34} fill="#c1121f">{sign}</text></g>}
    </g>
  );
};
export const Cutout: React.FC = () => {
  const f = useCurrentFrame();
  const pan = interpolate(f, [0, 150], [0, -90]);
  const crowd = [...Array(9)].map((_, i) => ({x: 90 + i * 120, y: 1280 + (i % 3) * 34, c: ['#e63946', '#457b9d', '#f4a261', '#2a9d8f', '#8d6cc2'][i % 5], hat: i % 3 === 0 ? '#3b3b44' : undefined, arm: i % 2 === 0, sign: i === 4 ? 'FREE!' : undefined}));
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#f3d9a4,#e9b872 55%,#c98b4f)', fontFamily: F, fontWeight: 900}}>
      <svg width="1080" height="1920" style={{position: 'absolute', inset: 0}}>
        <g transform={`translate(${pan * 0.3} 0)`}>
          <circle cx={800} cy={1000} r={130} fill="#fff6dc" opacity={.9} />
          {[[40, 760, 200, 520], [280, 640, 220, 640], [540, 720, 190, 560], [760, 600, 230, 680]].map(([x, y, w, h], i) => <g key={i}><rect x={x} y={y} width={w} height={h} fill="#7a6a5a" /><rect x={x} y={y} width={w} height={h} fill="url(#hatch)" opacity={.18} />{[0, 1, 2, 3].map((r) => [0, 1].map((c) => <rect key={`${r}${c}`} x={x + 30 + c * 90} y={y + 50 + r * 110} width={50} height={70} fill="#e9d9a8" opacity={.75} />))}</g>)}
        </g>
        <defs><pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="14" fill="#000" /></pattern></defs>
        <rect y={1300} width={1080} height={620} fill="#5b4636" />
        <g transform={`translate(${pan} 0)`}>{crowd.slice(0, 5).map((p, i) => <Cut key={i} {...p} y={p.y - 40} s={0.8} t={f} />)}</g>
        <g transform={`translate(${pan * 0.6} 0)`}>{crowd.slice(4).map((p, i) => <Cut key={i} {...p} x={p.x - 40} s={1.2} t={f} />)}</g>
      </svg>
      <AbsoluteFill style={{filter: 'url(#paper)', mixBlendMode: 'multiply', opacity: 0.35}}><svg width="100%" height="100%"><filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="4" /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#paper)" /></svg></AbsoluteFill>
      <div style={{position: 'absolute', top: 120, left: 70, right: 70, color: '#2b1d12', fontSize: 84, lineHeight: 1.02, opacity: interpolate(f, [8, 26], [0, 1], clamp), transform: `translateY(${interpolate(f, [8, 26], [-30, 0], clamp)}px)`}}>BUCHAREST,<br /><span style={{color: '#c1121f'}}>DEC 21, 1989</span></div>
      <div style={{position: 'absolute', top: 380, left: 74, color: '#2b1d12', fontFamily: S, fontWeight: 800, fontSize: 42, opacity: interpolate(f, [50, 70], [0, 1], clamp)}}>You came to cheer. Then someone booed.</div>
      <Vig /><Grain o={0.1} />
    </AbsoluteFill>
  );
};

/* ── RELATABLE: 3 a.m. brain notifications ── */
export const Brain3am: React.FC = () => {
  const f = useCurrentFrame();
  const N: [number, string, string][] = [[10, 'Remember that thing you said in 2014?', 'now'], [38, 'What if everyone noticed?', 'now'], [66, 'You have a big day tomorrow. Sleep!', 'now'], [94, 'Why did you wave back at someone who wasn\'t waving at you', 'now'], [122, 'Anyway. Are we awake?', 'now']];
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 20%, #1c2540, #05060c 70%)', fontFamily: F, fontWeight: 900}}>
      <div style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center', color: '#fff', fontSize: 210, letterSpacing: -4}}>3:07</div>
      <div style={{position: 'absolute', top: 390, width: '100%', textAlign: 'center', color: '#8793ad', fontSize: 40, fontWeight: 700, letterSpacing: 4}}>WEDNESDAY · 3:07 AM</div>
      <div style={{position: 'absolute', top: 520, left: 50, right: 50}}>
        {N.map(([s, t], i) => { const k = interpolate(f, [s, s + 9], [0, 1], {...clamp, easing: Easing.out(Easing.back(1.8))}); if (f < s) return null; const shake = f > s && f < s + 8 ? Math.sin(f * 4) * 6 : 0;
          return <div key={i} style={{opacity: Math.min(1, k * 2), transform: `translateY(${(1 - k) * -60}px) translateX(${shake}px)`, background: 'rgba(240,244,255,.13)', backdropFilter: 'blur(8px)', borderRadius: 36, padding: '24px 32px', marginBottom: 22, display: 'flex', gap: 26, alignItems: 'center', border: '2px solid rgba(255,255,255,.12)'}}>
            <div style={{width: 82, height: 82, borderRadius: 22, background: 'linear-gradient(#ff7a7a,#c1121f)', fontSize: 52, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>🧠</div>
            <div style={{flex: 1}}><div style={{display: 'flex', justifyContent: 'space-between', color: '#9aa6c0', fontSize: 28, fontWeight: 700}}><span>YOUR BRAIN</span><span>now</span></div><div style={{color: '#fff', fontSize: 40, fontWeight: 800, lineHeight: 1.15, marginTop: 4}}>{t}</div></div>
          </div>; })}
      </div>
      <Vig /><Grain o={0.07} />
    </AbsoluteFill>
  );
};

/* ── WHAT IF: $1 every second ── */
export const DollarSecond: React.FC = () => {
  const f = useCurrentFrame();
  const stages: [number, number, string, string][] = [[0, 45, '1 MINUTE', '$60'], [45, 80, '1 HOUR', '$3,600'], [80, 110, '1 DAY', '$86,400'], [110, 150, '1 YEAR', '$31,536,000']];
  const st = stages.find(([a, b]) => f >= a && f < b) ?? stages[3];
  const p = interpolate(f, [st[0], st[0] + 14], [0, 1], {...clamp, easing: ease});
  const big = st[2] === '1 YEAR';
  return (
    <AbsoluteFill style={{background: big ? '#0c2a12' : '#07140a', fontFamily: F, fontWeight: 900}}>
      <div style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center', color: '#7ed492', fontSize: 52, letterSpacing: 6}}>WHAT IF YOU EARNED</div>
      <div style={{position: 'absolute', top: 230, width: '100%', textAlign: 'center', color: '#fff', fontSize: 170}}>$1 / SECOND?</div>
      <div style={{position: 'absolute', top: 760, width: '100%', textAlign: 'center', color: '#7ed492', fontSize: 80, opacity: p, transform: `translateY(${(1 - p) * 40}px)`}}>IN {st[2]}</div>
      <div style={{position: 'absolute', top: 900, width: '100%', textAlign: 'center', color: '#fff', fontSize: big ? 150 : 230, opacity: p, transform: `scale(${0.8 + 0.2 * p})`, textShadow: '0 0 60px rgba(80,255,120,.45)'}}>{st[3]}</div>
      {Array.from({length: 18}, (_, i) => { const y = ((f * (6 + rnd(i) * 6) + rnd(i + 4) * 2400) % 2200) - 200; return <div key={i} style={{position: 'absolute', left: rnd(i + 8) * 980, top: y, fontSize: 70, opacity: 0.22, transform: `rotate(${rnd(i) * 80 - 40 + f * 2}deg)`}}>💵</div>; })}
      <div style={{position: 'absolute', bottom: 150, width: '100%', textAlign: 'center', color: '#9bb', fontSize: 40, fontWeight: 700}}>{big ? 'You\'d be a millionaire in under 12 days.' : ' '}</div>
      <Vig /><Grain o={0.07} />
    </AbsoluteFill>
  );
};

/* ── FUNNY: texts from the landlord who is clearly a vampire ── */
export const Landlord: React.FC = () => {
  const f = useCurrentFrame();
  const M: [number, boolean, string][] = [[6, false, 'Reminder: rent is due Friday.'], [32, true, 'can i pay Monday?'], [58, false, 'I am only reachable after sunset. So yes.'], [88, true, 'also why are there no mirrors in the apartment'], [116, false, 'Budget cuts.']];
  return (
    <AbsoluteFill style={{background: '#0d0b12', fontFamily: S}}>
      <div style={{position: 'absolute', left: 70, top: 130, width: 940, height: 1660, borderRadius: 90, background: '#14111c', border: '6px solid #2c2638', boxShadow: '0 0 120px rgba(150,40,60,.25)'}}>
        <div style={{padding: '56px 50px 24px', borderBottom: '2px solid #26202f', display: 'flex', alignItems: 'center', gap: 26}}>
          <div style={{width: 96, height: 96, borderRadius: 48, background: 'radial-gradient(#e9e2d6,#8c8478)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 56}}>🧛</div>
          <div><div style={{color: '#fff', fontSize: 54, fontWeight: 800}}>Landlord (Vlad)</div><div style={{color: '#7f748f', fontSize: 30}}>last seen: never in daylight</div></div>
        </div>
        <div style={{padding: '40px 40px'}}>
          {M.map(([s, me, t], i) => { const k = interpolate(f, [s, s + 7], [0, 1], {...clamp, easing: ease}); return <React.Fragment key={i}>
            {f >= s - 16 && f < s && !me && <div style={{background: '#272033', borderRadius: 40, padding: '18px 30px', width: 150, marginBottom: 18, color: '#8b7fa0', fontSize: 52, letterSpacing: 6}}>•••</div>}
            {f >= s && <div style={{display: 'flex', justifyContent: me ? 'flex-end' : 'flex-start', opacity: k, transform: `scale(${0.92 + 0.08 * k})`, transformOrigin: me ? 'right' : 'left', marginBottom: 22}}><div style={{maxWidth: 700, background: me ? '#2f7cf6' : '#272033', color: '#fff', borderRadius: 44, padding: '26px 36px', fontSize: 46, lineHeight: 1.22, fontWeight: 600}}>{t}</div></div>}
          </React.Fragment>; })}
        </div>
      </div>
      <div style={{position: 'absolute', top: 44, width: '100%', textAlign: 'center', color: '#c1121f', fontFamily: F, fontWeight: 900, fontSize: 38, letterSpacing: 5}}>TEXTS FROM MY LANDLORD · EP 1</div>
      <Vig /><Grain o={0.06} />
    </AbsoluteFill>
  );
};
