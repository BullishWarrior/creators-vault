// Timmy Patch • Episode 1 "Pisa" — he fixes the leaning tower; that's why it's curved.
import React from 'react';
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame} from 'remotion';
import J0 from './ep1.json';
import {Cam, clamp, lerp, ease, eOut, ramp} from '../jd/ink';
import {Caption, FONT, Px} from '../jd/Inserts';
import {Timmy, TF0, TP0, TFace, TPose, T} from './Timmy';
import {TimeStack} from './Eras';
import {Pisa} from './Pisa';

type W = {s: string; w: string; a: number; b: number; line: number};
const J = J0 as unknown as {len: number; frames: number; words: W[]; segs: {who: string; a: number; b: number; text: string}[]; marks: Record<string, number>; env: {narr: number[]; timmy: number[]}};
export const TIMMY1_FRAMES = J.frames;
const M = J.marks;
const wd = (txt: string, n = 0) => J.words.filter((w) => w.w.replace(/[^A-Za-z0-9']/g, '').toLowerCase() === txt)[n] ?? {a: 0, b: 0};

// ---------- Timmy's performance ----------
const VIS = (ch: string): TFace['vis'] => 'mbp'.includes(ch) ? 'M' : 'ouw'.includes(ch) ? 'O' : 'eiy'.includes(ch) ? 'E' : 'A';
const talk = (f: number, t: number) => {
  const L = J.segs.find((s) => s.who === 'timmy' && t >= s.a && t <= s.b); if (!L) return {open: 0, vis: 'rest' as TFace['vis']};
  const e = clamp((J.env.timmy[f] ?? 0) * 1.6); const lt = L.text.toLowerCase().replace(/[^a-z]/g, ''); const u = clamp((t - L.a) / (L.b - L.a));
  return {open: e, vis: e < 0.12 ? 'M' as const : VIS(lt[Math.min(lt.length - 1, Math.floor(u * lt.length))] ?? 'a')};
};
const BL = [1.2, 4.9, 9.3, 12.6, 16.2, 21.0, 23.4, 30.2, 33.6, 40.1, 44.5];
const blink = (t: number) => Math.max(0, ...BL.map((b) => { const u = (t - b) / 0.18; return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0; }));
const face = (f: number, t: number, o: Partial<TFace> = {}): TFace => ({...TF0, ...talk(f, t), lid: Math.max(blink(t), o.lid ?? 0), ...Object.fromEntries(Object.entries(o).filter(([k]) => k !== 'lid'))} as TFace);
const Tim: React.FC<{x: number; y?: number; k?: number; f: TFace; p?: Partial<TPose>; hop?: number}> = ({x, y = 1800, k = 3.3, f, p = {}, hop = 0}) => (
  <Cam k={k} cx={0} cy={0} sx={x} sy={y - hop}><Timmy f={f} p={{...TP0, ...p}} /></Cam>
);
// push-in: scale the whole frame around a point
const Push: React.FC<{s: number; x: number; y: number; children: React.ReactNode}> = ({s, x, y, children}) => <g transform={`translate(${x} ${y}) scale(${s}) translate(${-x} ${-y})`}>{children}</g>;

// ---------- overlays ----------
const Banner: React.FC<{text: string; age: number; fresco?: boolean}> = ({text, age, fresco}) => age < 0 ? null : (
  <g transform={`translate(540 ${lerp(120, 250, eOut(age / 0.35))}) rotate(-2)`} opacity={clamp(age / 0.2)}>
    <rect x={-300} y={-62} width={600} height={124} rx={fresco ? 4 : 16} fill={fresco ? '#EFE3C6' : '#241F28'} stroke={fresco ? '#6E4D35' : '#F28C28'} strokeWidth={8} />
    {fresco && <path d="M-300 -62 l-40 62 l40 62 M300 -62 l40 62 l-40 62" fill="#D9C79E" stroke="#6E4D35" strokeWidth={6} />}
    <text x={0} y={26} textAnchor="middle" fontFamily={fresco ? "'Liberation Serif', serif" : FONT} fontWeight={900} fontSize={76} fill={fresco ? '#6E4D35' : '#fff'} letterSpacing={fresco ? 6 : -1}>{text}</text>
  </g>
);
const TitleCard: React.FC<{age: number}> = ({age}) => age < 0 || age > 2.6 ? null : (
  <g transform={`translate(540 330) rotate(-4) scale(${age < 0.15 ? lerp(1.5, 1, age / 0.15) : 1})`} opacity={age > 2.3 ? 1 - (age - 2.3) / 0.3 : 1}>
    <text x={8} y={10} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={140} fill="#241F28" stroke="#241F28" strokeWidth={26} strokeLinejoin="round">TIMMY PATCH</text>
    <text x={0} y={0} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={140} fill={T.hood} stroke="#241F28" strokeWidth={8} paintOrder="stroke" strokeLinejoin="round">TIMMY PATCH</text>
    <rect x={-250} y={36} width={500} height={78} rx={12} fill="#241F28" />
    <text x={0} y={92} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={52} fill={T.glow} letterSpacing={4}>FIXES HISTORY</text>
  </g>
);
const Stamp: React.FC<{age: number; text: string; y?: number}> = ({age, text, y = 520}) => age < 0 ? null : (
  <g transform={`translate(540 ${y}) rotate(-9) scale(${age < 0.08 ? lerp(1.8, 0.95, age / 0.08) : lerp(0.95, 1, clamp((age - 0.08) / 0.1))})`}>
    <rect x={-330} y={-92} width={660} height={184} rx={16} fill="rgba(255,255,255,0.85)" stroke="#C8363B" strokeWidth={16} />
    <text x={0} y={48} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={104} fill="#C8363B" letterSpacing={2}>{text}</text>
  </g>
);
const Damage: React.FC<{age: number}> = ({age}) => age < 0 ? null : (
  <g transform={`translate(540 ${lerp(-120, 220, eOut(age / 0.3))})`}>
    <rect x={-330} y={-70} width={660} height={140} rx={20} fill="#241F28" stroke={T.glow} strokeWidth={6} />
    <text x={-300} y={-18} fontFamily={FONT} fontWeight={900} fontSize={40} fill={T.glow} letterSpacing={3}>TIMELINE DAMAGE</text>
    <rect x={-300} y={6} width={600} height={40} rx={8} fill="#3A3540" />
    <rect x={-300} y={6} width={600 * 0.01 * eOut((age - 0.5) / 0.4) + (age > 0.5 ? 8 : 0)} height={40} rx={8} fill="#C8363B" />
    <text x={300} y={-18} textAnchor="end" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#fff">{age > 0.6 ? '1%' : '0%'}</text>
  </g>
);
// gold dashed guide along the tower's axis, to make the curve obvious
const CurveGuide: React.FC<{u: number; x: number; y: number; s: number; lean: number; curve: number; floors: number}> = ({u, x, y, s, lean, curve, floors}) => {
  if (u <= 0) return null; const pts: [number, number][] = [[x, y]]; let cx = x, cy = y, ang = lean;
  for (let i = 0; i < floors; i++) { const h = (i === 0 ? 92 : 62) + 9; const a = ang * Math.PI / 180; cx += Math.sin(a) * h * s; cy -= Math.cos(a) * h * s; pts.push([cx, cy]); ang -= curve * 1.1; }
  const d = 'M' + pts.map((p) => p.join(' ')).join(' L'); const len = pts.length * 120;
  return <path d={d} stroke="#E7AF43" strokeWidth={12} fill="none" strokeDasharray="28 18" strokeDashoffset={0} strokeLinecap="round" style={{strokeDasharray: `${len * u} ${len}`}} opacity={0.95} />;
};

const JUMP_BACK = [{year: '1178', floors: 3, curve: 0}, {year: '1500', floors: 7, curve: 2, bell: true}, {year: '1900', floors: 7, curve: 2, bell: true}, {year: 'TODAY', floors: 7, curve: 2, bell: true}];
const JUMP_FWD = [{year: 'TODAY', floors: 7, curve: 2, bell: true}, {year: '1900', floors: 7, curve: 2, bell: true}, {year: '1600', floors: 7, curve: 2, bell: true}, {year: '1372', floors: 7, curve: 2, bell: true}];
const Ghosted: React.FC<{x: number; y: number; k: number; f: TFace; p: Partial<TPose>; n?: number}> = ({x, y, k, f, p, n = 3}) => (
  <g>
    {Array.from({length: n}, (_, i) => <g key={i} opacity={0.45 - i * 0.12} filter="url(#ghost)"><Tim x={x + (i + 1) * 55} y={y - (i + 1) * 80} k={k * (1 - (i + 1) * 0.06)} f={f} p={p} /></g>)}
    <Tim x={x} y={y} k={k} f={f} p={p} />
  </g>
);

const Shot: React.FC<{f: number; t: number}> = ({f, t}) => {
  // present day: Timmy walks in; title
  if (t < M.jump1) {
    const walk = ease(t / 2.2); const x = lerp(-80, 330, walk); const pointing = t > M.point + 0.3 && t < M.point + 2.4; const dial = t > M.jump1 - 0.8;
    const push = ramp(t, M.point, M.point + 2.8);
    return (
      <g>
        <Push s={lerp(1, 1.18, push)} x={420} y={1500}>
          <Pisa t={t} camX={lerp(140, 0, ease(t / 3))} sty="ink" floors={7} lean={6} curve={2.2} bell />
          <Tim x={x} f={face(f, t, {smile: t > 1.4 ? 0.8 : 0.5, gx: pointing ? 1 : 0.3, turn: pointing ? 0.4 : 0.1, brow: t > 1.4 && t < 3.2 ? 0.6 : 0})} p={{arms: dial ? 'dial' : pointing ? 'point' : t > 1.5 && t < 3.3 ? 'cheer' : 'hang', swing: walk < 1 ? t * 7 : 0, step: walk < 1 ? t * 1.7 : 0}} />
        </Push>
        <Px><TitleCard age={t - 0.9} /></Px>
        {dial && <circle cx={x - 30} cy={1420} r={lerp(10, 900, ease((t - M.jump1 + 0.4) / 0.4))} fill={T.glow} opacity={0.35 * ramp(t, M.jump1 - 0.4, M.jump1)} />}
      </g>
    );
  }
  // the 4D jump: back through the tower's whole life
  if (t < M.pisa) {
    const u = ease((t - M.jump1) / (M.pisa - M.jump1));
    return <g><TimeStack t={t} u={u} lean={5} slices={JUMP_BACK} /><Ghosted x={lerp(260, 380, u)} y={1820} k={3.4} f={{...TF0, panic: 1, open: 0.7, vis: 'O', brow: 1.2}} p={{arms: 'cheer', lean: -8}} /><rect width={1080} height={1920} fill="#fff" opacity={ramp(t, M.pisa - 0.15, M.pisa) * 0.9} /></g>;
  }
  // 1178, as a fresco
  const lean = t < wd('lean').a ? 1 : lerp(1, 5, eOut((t - wd('lean').a) / 0.7));
  const abandoned = t < M.stop + 1.0 ? 0 : t < M.finish ? lerp(0.5, 1, ramp(t, M.stop + 1.0, M.finish - 0.5)) : 0;
  if (t < M.idea) {
    const land = t - M.pisa; const hop = land < 0.4 ? Math.sin(land / 0.4 * Math.PI) * 60 : 0;
    return (
      <g>
        <Pisa t={t} camX={lerp(160, 0, ease(land / 4))} sty="fresco" floors={3} lean={lean} curve={0} />
        <Tim x={330} hop={hop} f={face(f, t, {smile: 0.6, gx: t > wd('lean').a ? 1 : 0.4, brow: t > wd('lean').a ? 0.8 : 0, turn: 0.3})} p={{arms: t > wd('lean').a + 0.4 ? 'think' : 'hang'}} />
        <rect width={1080} height={1920} fill="#fff" opacity={0.9 * (1 - clamp(land / 0.3))} />
        <Px><Banner text="PISA · 1178" age={land - 0.3} fresco /></Px>
      </g>
    );
  }
  // "Easy. Just build the next floors taller on the low side!"
  if (t < M.love) {
    return (
      <Push s={1.45} x={420} y={1560}>
        <Pisa t={t} camX={0} sty="fresco" floors={3} lean={5} curve={0} />
        <Tim x={330} f={face(f, t, {smile: 0.85, brow: 0.7, gx: 1, turn: 0.35})} p={{arms: t < wd('taller').a ? 'shrug' : 'point'}} />
      </Push>
    );
  }
  // the builders love it; then they stop for a century
  if (t < M.hundred) {
    const leaving = ramp(t, M.stop + 0.3, M.stop + 1.2);
    return (
      <g>
        <Pisa t={t} camX={0} sty="fresco" floors={3} lean={5} curve={0} abandoned={abandoned} />
        <Tim x={330} f={face(f, t, {smile: lerp(0.9, 0.2, leaving), gx: lerp(0.6, -1, leaving), turn: lerp(0.3, -0.3, leaving), brow: leaving * 0.8})} p={{arms: t < M.stop ? 'cheer' : 'hang'}} />
        {t > wd('wars').a - 0.2 && <Px><Banner text="WARS · 1180s–1270s" age={t - wd('wars').a + 0.2} fresco /></Px>}
      </g>
    );
  }
  // "A hundred years?"
  if (t < M.wait) return <Push s={2.3} x={330} y={1360}><Pisa t={t} camX={0} sty="fresco" floors={3} lean={5} curve={0} abandoned={1} /><Tim x={330} f={face(f, t, {panic: 1, sweat: 1, brow: 1.3, browTilt: 1})} p={{arms: 'shrug'}} /></Push>;
  // a century passes: days strobe, the year counter spins, cobwebs
  if (t < M.finish) {
    const u = clamp((t - M.wait) / (M.finish - M.wait)); const year = Math.round(lerp(1178, 1272, ease(u)));
    const night = (Math.sin(u * Math.PI * 14) + 1) / 2;
    return (
      <g>
        <Pisa t={t} camX={0} sty="fresco" floors={3} lean={5} curve={0} abandoned={1} />
        <Tim x={330} f={face(f, t, {smile: -0.3, lid: 0.55, brow: -0.4})} p={{arms: 'hang'}} />
        {u > 0.3 && <g stroke="#fff" strokeWidth={2} opacity={0.7 * ramp(u, 0.3, 0.8)} fill="none"><path d="M250 1260 L420 1420 M420 1260 L250 1420 M335 1240 L335 1440 M240 1340 L430 1340" /><circle cx={335} cy={1340} r={40} /><circle cx={335} cy={1340} r={80} /></g>}
        <rect width={1080} height={1920} fill="#0E1630" opacity={night * 0.45} />
        <Px><Banner text={`${year}`} age={1} fresco /></Px>
      </g>
    );
  }
  // they finish it with his plan: floors go up, each one bending back
  if (t < M.worse) {
    const g = ease((t - M.finish) / 2.6); const floors = Math.min(7, 3 + Math.floor(g * 4.999)); const bell = g > 0.95;
    const tilt = ramp(t, M.bends, M.bends + 0.8);
    return (
      <g>
        <Push s={1} x={720} y={1500}>
          <Pisa t={t} camX={0} sty="fresco" floors={floors} lean={5} curve={2} bell={bell} zoom={lerp(1.32, 1.12, tilt)} />
          <Tim x={330} f={face(f, t, {smile: lerp(0.8, 0, tilt), gx: 1, gy: -1, turn: 0.4, brow: tilt * 0.8})} p={{arms: tilt > 0.5 ? 'hang' : 'cheer'}} />
        </Push>
        <Px><Banner text={g > 0.95 ? '1372' : `${Math.round(lerp(1272, 1372, g))}`} age={1} fresco /></Px>
        <g transform={`translate(540 1940) scale(${lerp(1.32, 1.12, tilt)}) translate(-540 -1940)`}><Push s={1} x={720} y={1500}><CurveGuide u={ramp(t, wd('bends').a, wd('bends').a + 0.6)} x={700} y={1500} s={1.65} lean={5} curve={2} floors={8} /></Push></g>
      </g>
    );
  }
  // "That's... worse."
  if (t < M.jump2) return <Push s={2.3} x={330} y={1360}><Pisa t={t} camX={0} sty="fresco" floors={7} lean={5} curve={2} bell /><Tim x={330} f={face(f, t, {smile: -0.4, lid: 0.45, brow: -0.6, gx: 0.8})} p={{arms: 'hang'}} /></Push>;
  // jump forward to today
  if (t < M.today) {
    const u = ease((t - M.jump2) / (M.today - M.jump2));
    return <g><TimeStack t={t} u={u} lean={5} slices={JUMP_FWD} /><Ghosted x={lerp(380, 260, u)} y={1820} k={3.4} f={{...TF0, smile: -0.2, open: 0.3, vis: 'O', brow: 0.6}} p={{arms: 'dial', lean: 6}} /><rect width={1080} height={1920} fill="#fff" opacity={ramp(t, M.today - 0.15, M.today) * 0.9} /></g>;
  }
  // today: that's why it's curved. True story.
  const land = t - M.today;
  return (
    <g>
      <Pisa t={t} camX={lerp(-120, 0, ease(land / 3))} sty="ink" floors={7} lean={6} curve={2.2} bell />
      <g transform="translate(540 1940) scale(1.32) translate(-540 -1940)"><g transform={`translate(${-lerp(-120, 0, ease(land / 3)) * 0.6} 0)`}><CurveGuide u={ramp(t, wd('curved').a, wd('curved').a + 0.7) * (t < M.damage ? 1 : 1 - ramp(t, M.damage, M.damage + 0.3))} x={700} y={1500} s={1.15} lean={6} curve={2.2} floors={8} /></g></g>
      <Tim x={300} f={face(f, t, {smile: t > M.damage ? -0.2 : 0.3, gx: t < M.damage ? 1 : 0, turn: t < M.damage ? 0.4 : 0, brow: 0.5})} p={{arms: t > M.damage ? 'shrug' : 'hang'}} />
      <rect width={1080} height={1920} fill="#fff" opacity={0.9 * (1 - clamp(land / 0.3))} />
      <Px><Stamp age={t - M.truestamp} text="TRUE STORY" /></Px>
      <Px><Damage age={t - M.damage} /></Px>
      {t > M.damage + 2.2 && <Px><g opacity={ramp(t, M.damage + 2.2, M.damage + 2.5)}><rect x={0} y={1080} width={1080} height={120} fill="#241F28" /><text x={540} y={1160} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={56} fill="#fff">NEXT: TIMMY FIXES <tspan fill={T.hood}>THE CLOCK</tspan></text></g></Px>}
    </g>
  );
};

const GOLD = ['timmy', 'history', 'lean', 'hundred', 'wars', 'plan', 'bends', 'worse', 'curved', 'banana', 'true', 'story', 'damage', '1178'];
type Cap = {text: string; a: number; b: number; italic?: boolean};
const CAPS: Cap[] = (() => {
  const out: Cap[] = []; let cur: W[] = [];
  const flush = () => { if (cur.length) { const q = cur[0].s === 'timmy'; out.push({text: (q ? '“' : '') + cur.map((w) => w.w).join(' ') + (q ? '”' : ''), a: cur[0].a, b: cur[cur.length - 1].b}); } cur = []; };
  for (const w of J.words) { if (cur.length && (cur[0].line !== w.line || cur.length >= 3 || w.a - cur[cur.length - 1].b > 0.35)) flush(); cur.push(w); if (/[.,?!]$/.test(w.w)) flush(); }
  flush();
  for (let i = 0; i < out.length; i++) { const nx = out[i + 1]?.a ?? J.len; out[i].b = Math.min(nx, Math.max(out[i].b + 0.25, out[i].a + 8 / 30)); }
  return out;
})();

export const TimmyEp1: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30; const cap = CAPS.find((x) => t >= x.a && t < x.b);
  return (
    <AbsoluteFill style={{background: '#241F28'}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs><filter id="ghost"><feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.9  0 0 0 0 1  0 0 0 0.8 0" /></filter></defs>
        <Shot f={f} t={t} />
        {cap && <Px><Caption text={cap.text} gold={GOLD} age={t - cap.a} y={880} /></Px>}
      </svg>
      <Img src={staticFile('jd/grain.png')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, mixBlendMode: 'multiply', opacity: 0.22}} />
      <Audio src={staticFile('audio/timmy1.wav')} />
    </AbsoluteFill>
  );
};
