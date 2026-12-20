// Days 2–5 kit: evidence paper with any known slots, end cards with new art, new props and sets, episode shell.
import React, {useId} from 'react';
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame} from 'remotion';
import {C, Shape, Line, KCtx, usePx, clamp, lerp, ease, eOut, curveD} from './ink';
import {Caption, FONT, SERIF, Px, Clock, Nerve, YourHand} from './Inserts';
import {HeadFront, FACE0, Face, Vis, LooseMask} from './Dennis';
import {TileMouth} from './Sets';

export type DayJ = {day: number; len: number; frames: number; words: {s: string; w: string; a: number; b: number; line: number}[]; segs: {who: string; a: number; b: number; text: string}[]; marks: Record<string, number>; env: {suspect: number[]; room: number[]}};
export const ANSWER = ['UNDER', 'THE', 'OLD', 'BLUE', 'SOFA'];

// ---------- performance helpers ----------
const VIS = (ch: string): Vis => 'mbp'.includes(ch) ? 'M' : 'fv'.includes(ch) ? 'F' : 'eiy'.includes(ch) ? 'E' : 'ouw'.includes(ch) ? 'O' : 'a'.includes(ch) ? 'A' : 'E';
export const talkFor = (J: DayJ, f: number, t: number, who: string[], env: 'suspect' | 'room' = 'suspect', boost = 1.7) => {
  const L = J.segs.find((s) => who.includes(s.who) && t >= s.a && t <= s.b); if (!L) return {open: 0, vis: 'rest' as Vis, on: false};
  const e = (J.env[env][f] ?? 0) * boost; const letters = L.text.toLowerCase().replace(/[^a-z]/g, ''); const u = clamp((t - L.a) / (L.b - L.a));
  const ch = letters[Math.min(letters.length - 1, Math.floor(u * letters.length))] ?? 'e'; const open = clamp(e);
  return {open, vis: open < 0.12 ? 'M' as Vis : VIS(ch), on: true};
};
// a silent mouthing of a word (no audio): drives the reflection saying "blue"
export const mouthWord = (t: number, a: number, word: string, dur = 0.7) => {
  const u = (t - a) / dur; if (u < 0 || u > 1) return {open: 0, vis: 'rest' as Vis};
  const ch = word[Math.min(word.length - 1, Math.floor(u * word.length))]; return {open: Math.sin(u * Math.PI) * 0.8, vis: VIS(ch)};
};
const BL = [1.3, 4.6, 8.1, 11.9, 15.2, 18.7, 22.6, 26.0, 29.4, 33.5, 36.8, 40.2, 44.9, 48.1, 52.3, 55.6, 59.0];
export const blink = (t: number) => Math.max(0, ...BL.map((b) => { const u = (t - b) / 0.2; return u > 0 && u < 1 ? Math.sin(u * Math.PI) : 0; }));

// ---------- shell: captions, HUD, grain, audio ----------
const GOLDW = ['under', 'blue', 'the', 'old', 'sofa', 'mirror', 'radio', 'rewinds', 'backwards', 'double', 'colour', 'lunch', 'jewels', 'thoughts', 'younger', 'auction', 'sold', 'gavel', 'pick', 'no', 'mask', 'jewel', 'twenty'];
type Cap = {text: string; a: number; b: number; italic?: boolean};
export const buildCaps = (J: DayJ): Cap[] => {
  const out: Cap[] = []; let cur: DayJ['words'] = [];
  const flush = () => { if (cur.length) { const s = cur[0].s; const q = s !== 'narr'; out.push({text: (q ? '“' : '') + cur.map((w) => w.w).join(' ') + (q ? '”' : ''), a: cur[0].a, b: cur[cur.length - 1].b, italic: ['mirror', 'radio', 'room'].includes(s)}); } cur = []; };
  for (const w of J.words) {
    if (cur.length && (cur[0].line !== w.line || cur.length >= 3 || w.a - cur[cur.length - 1].b > 0.35)) flush();
    cur.push(w); if (/[.,?!]$/.test(w.w)) flush();
  }
  flush(); out.forEach((c) => (c.text = c.text.replace(/^““/, '“').replace(/””$/, '”')));
  for (let i = 0; i < out.length; i++) { const nx = out[i + 1]?.a ?? J.len; out[i].b = Math.min(nx, Math.max(out[i].b + 0.25, out[i].a + 8 / 30)); }
  return out;
};
export const Shell: React.FC<{J: DayJ; render: (f: number, t: number) => React.ReactNode; capY?: (t: number) => number}> = ({J, render, capY}) => {
  const f = useCurrentFrame(); const t = f / 30; const caps = React.useMemo(() => buildCaps(J), [J]);
  const cap = caps.find((x) => t >= x.a && t < x.b);
  return (
    <AbsoluteFill style={{background: C.ink}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs><filter id="sil"><feColorMatrix type="matrix" values="0.07 0 0 0 0.02  0 0.08 0 0 0.03  0 0 0.11 0 0.06  0 0 0 1 0" /></filter></defs>
        {render(f, t)}
        {cap && <Px><Caption text={cap.text.replace(/“”/g, '')} gold={GOLDW} age={t - cap.a} italic={cap.italic} y={capY ? capY(t) : 1290} /></Px>}
      </svg>
      <Img src={staticFile('jd/grain.png')} style={{position: 'absolute', inset: 0, width: 1080, height: 1920, mixBlendMode: 'multiply', opacity: 0.35}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(20,10,20,0.28) 100%)'}} />
      <Audio src={staticFile(`audio/jd${J.day}.wav`)} />
    </AbsoluteFill>
  );
};
export const Hud: React.FC<{t: number; clock: [number, string, number][]; nerve: [number, number][]}> = ({t, clock, nerve}) => {
  let c = clock[0]; for (const x of clock) if (t >= x[0]) c = x;
  const spin = clamp((t - c[0]) / 0.7); const frac = (c[2] + (1 - ease(spin)) * 1.5) % 1;
  let v = nerve[0][1], prev = nerve[0][1]; for (const [a, n] of nerve) if (t >= a) { prev = v; v = n; }
  const na = [...nerve].reverse().find(([a]) => t >= a)?.[0] ?? 0; const nv = lerp(prev, v, eOut((t - na) / 0.35));
  return <Px><Clock frac={frac} label={c[1]} /><Nerve v={nv} /></Px>;
};

// ---------- evidence paper: known slots, the new one stamped ----------
export const Paper2: React.FC<{known: number[]; fresh?: number; stamp?: number; t: number; heading?: [string, string]; tint?: number}> = ({known, fresh, stamp = -1, t, heading = ['STOLEN', 'JEWELLERY']}) => {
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
      <text x={525} y={510} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={112} fill={C.red} letterSpacing={-2}>{heading[0]}</text>
      <text x={525} y={600} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={76} fill={C.ink} letterSpacing={-1}>{heading[1]}</text>
      <g transform="translate(525 790)">
        <Shape d="M-300 -150 L300 -150 L300 150 L-300 150Z" fill="#C6DAD6" w={7} />
        <Shape d="M-220 0 L220 0 L200 60 L-200 60Z" fill={C.velvet} w={7} />
        <path d="M-200 10 L200 10 L188 48 L-188 48Z" fill="#3A4F86" />
        {[-150, -70, 10, 90, 160].map((x, i) => <ellipse key={i} cx={x} cy={28} rx={22} ry={9} fill="#26355E" />)}
        <text x={0} y={-60} textAnchor="middle" fontFamily={SERIF} fontStyle="italic" fontSize={46} fill={C.ink}>last seen: here</text>
      </g>
      <text x={525} y={1040} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={64} fill={C.ink}>THEY ARE:</text>
      {slots.map(([x, y], i) => {
        const n = i + 1; const isFresh = n === fresh && st >= 0; const isKnown = known.includes(n) && n !== fresh;
        if (!isFresh && !isKnown) return <rect key={i} x={x - 128} y={y - 46} width={256} height={92} rx={6} fill={C.ink} />;
        return (
          <g key={i} transform={`translate(${x} ${y}) scale(${isFresh ? s : 1})`}>
            <rect x={-134} y={-56} width={268} height={112} rx={8} fill="#F7EFD9" stroke={isFresh ? C.wine : C.ink} strokeWidth={7} />
            <text x={0} y={25} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={68} fill={isFresh ? C.wine : C.ink} letterSpacing={-1}>{ANSWER[i]}</text>
          </g>
        );
      })}
    </g>
  );
};

// ---------- end cards ----------
export const EndCards2: React.FC<{t: number; popA: number; popB: number; frame: number; A: [string, string, React.ReactNode]; B: [string, string, React.ReactNode]}> = ({t, popA, popB, A, B}) => {
  const pa = clamp((t - popA) / 0.18), pb = clamp((t - popB) / 0.18);
  const bounce = (u: number) => u <= 0 ? 0.9 : u < 1 ? 0.9 + Math.sin(u * Math.PI) * 0.2 + u * 0.1 : 1;
  const Card = ({x, letter, card, pop, tint}: {x: number; letter: string; card: [string, string, React.ReactNode]; pop: number; tint: string}) => (
    <g transform={`translate(${x + 205} 1080) scale(${bounce(pop)}) translate(-205 -360)`}>
      <rect x={10} y={14} width={410} height={720} rx={26} fill="#000" opacity={0.3} />
      <rect x={0} y={0} width={410} height={720} rx={26} fill={tint} stroke={C.ink} strokeWidth={9} />
      <clipPath id={`card${letter}`}><rect x={20} y={70} width={370} height={460} rx={14} /></clipPath>
      <g clipPath={`url(#card${letter})`}>{card[2]}</g>
      <circle cx={205} cy={0} r={72} fill={C.ink} /><circle cx={205} cy={0} r={62} fill={C.gold} />
      <text x={205} y={34} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={96} fill={C.ink}>{letter}</text>
      {[card[0], card[1]].map((l, i) => <text key={i} x={205} y={600 + i * 78} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={l.length > 8 ? 60 : 70} fill={C.ink} letterSpacing={-1}>{l}</text>)}
    </g>
  );
  return (
    <g>
      <rect width={1080} height={1920} fill={C.plaster} />
      {Array.from({length: 7}, (_, i) => <rect key={i} x={i * 160} y={0} width={56} height={1920} fill={C.plasterS} opacity={0.35} />)}
      <g transform="translate(540 430) rotate(-3)">
        {[['TOMORROW,', 0, C.gold], ['YOU PICK', 130, '#fff']].map(([s, y, c]) => (
          <g key={s as string}>
            <text x={6} y={(y as number) + 8} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={118} fill={C.ink} stroke={C.ink} strokeWidth={22} strokeLinejoin="round">{s}</text>
            <text x={0} y={y as number} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={118} fill={c as string} stroke={C.ink} strokeWidth={6} strokeLinejoin="round" paintOrder="stroke">{s}</text>
          </g>
        ))}
      </g>
      <Card x={110} letter="A" card={A} pop={pa} tint="#CFE0DD" />
      <Card x={560} letter="B" card={B} pop={pb} tint="#E8D3C7" />
    </g>
  );
};
// card art (card space 410×720, art window y 70..530)
export const ArtPortraits: React.FC<{f: number}> = ({f}) => (
  <KCtx.Provider value={6}>
    <rect x={0} y={60} width={410} height={480} fill="#5E2A2E" />
    {[[110, 200, 0], [300, 200, 1], [205, 400, 2]].map(([x, y, i]) => (
      <g key={i}>
        <rect x={x - 80} y={y - 95} width={160} height={190} fill={C.gold} stroke={C.ink} strokeWidth={6} />
        <rect x={x - 64} y={y - 79} width={128} height={158} fill="#3B4A3E" />
        <clipPath id={`pc${i}`}><rect x={x - 64} y={y - 79} width={128} height={158} /></clipPath>
        <g clipPath={`url(#pc${i})`}><g transform={`translate(${x} ${y + 10}) scale(5.4)`}><HeadFront f={{...FACE0, turn: Math.sin(f / 18 + i) * 0.5, gx: Math.sin(f / 18 + i + 1), smile: 0, frown: 1, browL: -0.3, browR: -0.3}} /></g></g>
        <path d={`M${x - 30} ${y - 70} q30 -30 60 0 v22 h-60z`} fill="#EEE7DA" stroke={C.ink} strokeWidth={4} />
      </g>
    ))}
    <rect x={150} y={480} width={110} height={40} fill={C.walnut} stroke={C.ink} strokeWidth={5} />
  </KCtx.Provider>
);
export const ArtRadio: React.FC<{f: number}> = ({f}) => <g transform="translate(205 300) scale(1.25)"><Radio glow={0.6 + Math.sin(f / 4) * 0.3} talk={Math.abs(Math.sin(f / 3))} /></g>;
export const ArtRewind: React.FC<{f: number}> = ({f}) => (
  <g transform="translate(205 290)">
    <circle r={150} fill={C.ivory} stroke={C.ink} strokeWidth={9} />
    {Array.from({length: 12}, (_, i) => { const a = (i / 12) * Math.PI * 2; return <line key={i} x1={Math.cos(a) * 120} y1={Math.sin(a) * 120} x2={Math.cos(a) * 138} y2={Math.sin(a) * 138} stroke={C.ink} strokeWidth={6} />; })}
    <line x1={0} y1={0} x2={Math.cos(-f / 3) * 100} y2={Math.sin(-f / 3) * 100} stroke={C.ink} strokeWidth={10} strokeLinecap="round" />
    <line x1={0} y1={0} x2={Math.cos(-f / 30) * 64} y2={Math.sin(-f / 30) * 64} stroke={C.red} strokeWidth={12} strokeLinecap="round" />
    <path d="M-60 190 L-110 220 L-60 250Z M0 190 L-50 220 L0 250Z" fill={C.ink} />
  </g>
);
export const ArtCalendar: React.FC<{f: number}> = ({f}) => (
  <g transform="translate(205 300)">
    {Array.from({length: 5}, (_, i) => { const u = ((f / 12 + i / 5) % 1); return (
      <g key={i} transform={`translate(${u * 140} ${-u * 240}) rotate(${u * 50})`} opacity={1 - u}>
        <rect x={-110} y={-130} width={220} height={260} fill="#fff" stroke={C.ink} strokeWidth={6} />
        <rect x={-110} y={-130} width={220} height={60} fill={C.red} stroke={C.ink} strokeWidth={6} />
        <text x={0} y={60} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={110} fill={C.ink}>{2026 - Math.floor(f / 12 + i)}</text>
      </g>
    ); })}
  </g>
);
export const ArtAuction: React.FC<{f: number}> = ({f}) => (
  <g>
    <rect x={0} y={60} width={410} height={480} fill="#7A1F2B" />
    {Array.from({length: 8}, (_, i) => <path key={i} d={`M${i * 55} 60 q27 240 0 480`} stroke="#5E1720" strokeWidth={10} fill="none" />)}
    <g transform={`translate(260 ${250 - Math.max(0, Math.sin(f / 5)) * 40}) rotate(${-30 + Math.max(0, Math.sin(f / 5)) * 40})`}>
      <rect x={-14} y={-10} width={28} height={170} fill={C.walnut} stroke={C.ink} strokeWidth={6} />
      <rect x={-60} y={-50} width={120} height={50} rx={10} fill={C.walnut} stroke={C.ink} strokeWidth={6} />
    </g>
    <rect x={60} y={400} width={290} height={120} fill={C.walnut} stroke={C.ink} strokeWidth={7} />
    <text x={205} y={480} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={60} fill={C.gold}>SOLD</text>
  </g>
);
export const ArtLost: React.FC<{f: number}> = ({f}) => (
  <g>
    <rect x={0} y={60} width={410} height={480} fill="#C7B794" />
    {[160, 300, 440].map((y) => <rect key={y} x={20} y={y} width={370} height={14} fill={C.walnut} stroke={C.ink} strokeWidth={5} />)}
    {Array.from({length: 9}, (_, i) => { const x = 50 + (i % 3) * 115, y = [160, 300, 440][Math.floor(i / 3)]; return (
      <g key={i}><rect x={x} y={y - 70} width={90} height={70} fill={['#9C7A4E', '#B54A3B', '#58729A'][i % 3]} stroke={C.ink} strokeWidth={5} />
        <rect x={x + 50} y={y - 40} width={34} height={22} fill="#fff" stroke={C.ink} strokeWidth={3} transform={`rotate(${Math.sin(f / 8 + i) * 12} ${x + 50} ${y - 40})`} /></g>
    ); })}
  </g>
);

// ---------- props and sets (world cm) ----------
export const Sofa: React.FC<{lift?: number}> = ({lift = 0}) => {
  const px = usePx(); const B = '#3D5C8C', BS = '#2C4468', BL = '#5679AD';
  return (
    <g>
      <ellipse cx={0} cy={1} rx={110} ry={4} fill="#000" opacity={0.25} />
      {[-88, 88].map((x) => <Shape key={x} d={`M${x - 3} 0 L${x + 3} 0 L${x + 2} -10 L${x - 2} -10Z`} fill={C.walnutS} w={4} />)}
      <Shape d="M-92 -84 C-92 -94 92 -94 92 -84 L92 -42 L-92 -42Z" fill={B} w={6} />
      {[-46, 0, 46].map((x) => <Shape key={x} d={`M${x - 44} -82 C${x - 44} -88 ${x + 44} -88 ${x + 44} -82 L${x + 44} -46 L${x - 44} -46Z`} fill={BL} w={4} />)}
      <Shape d="M-96 -48 L96 -48 L96 -10 L-96 -10Z" fill={B} w={6} />
      {[-46, 0, 46].map((x) => <Shape key={'s' + x} d={`M${x - 44} -50 C${x - 44} -54 ${x + 44} -54 ${x + 44} -50 L${x + 44} -34 L${x - 44} -34Z`} fill={BL} w={4} />)}
      {[-1, 1].map((k) => <Shape key={k} d={`M${k * 92} -66 C${k * 108} -66 ${k * 110} -60 ${k * 108} -48 L${k * 106} -10 L${k * 90} -10 L${k * 90} -64Z`} fill={BS} w={6} />)}
      <path d="M-96 -24 L96 -24" stroke={BS} strokeWidth={px(3)} />
      {/* worn patches: it's old */}
      <ellipse cx={-30} cy={-42} rx={10} ry={2.5} fill="#7E97BF" opacity={0.6} />
      <ellipse cx={44} cy={-70} rx={7} ry={3} fill="#7E97BF" opacity={0.5} />
      <path d="M60 -30 l5 4 l-3 5" stroke={C.ink} strokeWidth={px(2)} fill="none" />
      {/* the gap underneath */}
      <rect x={-86} y={-10} width={172} height={10} fill="#140F14" opacity={0.85} />
      {lift > 0 && <rect x={-60} y={-10} width={120} height={10} fill="#000" />}
    </g>
  );
};
export const Tray: React.FC<{full?: boolean}> = ({full = true}) => {
  const px = usePx();
  return (
    <g>
      <Shape d="M-24 -3 L24 -3 L22 3 L-22 3Z" fill={C.velvet} w={5} />
      {full && <>
        <path d="M-19 -3 Q-14 1 -9 -3 Q-4 1 1 -3 Q6 1 11 -3" stroke={C.gold} strokeWidth={px(7)} fill="none" strokeLinecap="round" />
        {[[-16, C.emerald], [-6, C.ruby], [4, C.emerald], [13, C.ruby], [19, C.gold]].map(([x, c], i) => <path key={i} d={`M${x} -6 l2.2 2.4 l-2.2 2.4 l-2.2 -2.4z`} fill={c as string} stroke={C.ink} strokeWidth={px(3)} />)}
      </>}
    </g>
  );
};
export const MirrorFrame: React.FC<{w: number; h: number; children?: React.ReactNode}> = ({w, h, children}) => {
  const id = useId().replace(/:/g, ''); const px = usePx();
  return (
    <g>
      <rect x={-w / 2 - 6} y={-h - 6} width={w + 12} height={h + 12} rx={4} fill={C.gold} stroke={C.ink} strokeWidth={px(7)} />
      <rect x={-w / 2 - 2} y={-h - 2} width={w + 4} height={h + 4} fill={C.goldS} />
      <clipPath id={id}><rect x={-w / 2} y={-h} width={w} height={h} /></clipPath>
      <rect x={-w / 2} y={-h} width={w} height={h} fill="#9DB8BC" />
      <g clipPath={`url(#${id})`}>{children}<rect x={-w / 2} y={-h} width={w} height={h} fill="#BFE0E8" opacity={0.16} /><path d={`M${-w / 2} ${-h * 0.6} L${-w / 2 + w * 0.3} ${-h} L${-w / 2 + w * 0.45} ${-h} L${-w / 2} ${-h * 0.4}Z`} fill="#fff" opacity={0.22} /></g>
      <rect x={-w / 2} y={-h} width={w} height={h} fill="none" stroke={C.ink} strokeWidth={px(5)} />
    </g>
  );
};
// radio in px space (centre at 0,0, ~220 wide) — speaker cloth pulses with the voice
export const Radio: React.FC<{glow: number; talk: number}> = ({glow, talk}) => (
  <g>
    <ellipse cx={0} cy={125} rx={150} ry={12} fill="#000" opacity={0.25} />
    <path d="M-140 120 L-140 -40 C-140 -130 140 -130 140 -40 L140 120Z" fill={C.walnut} stroke={C.ink} strokeWidth={8} />
    <path d="M-140 120 L-140 -40 C-140 -90 -110 -115 -70 -122 C-100 -80 -110 0 -105 120Z" fill={C.walnutS} />
    <path d="M-100 40 L-100 -30 C-100 -90 100 -90 100 -30 L100 40Z" fill="#D9C79F" stroke={C.ink} strokeWidth={6} />
    {Array.from({length: 9}, (_, i) => <line key={i} x1={-90 + i * 22} x2={-90 + i * 22} y1={-60} y2={38} stroke="#B49D72" strokeWidth={5} />)}
    <ellipse cx={0} cy={-10} rx={70 + talk * 10} ry={40 + talk * 8} fill="#000" opacity={0.08 + talk * 0.12} />
    <rect x={-80} y={58} width={160} height={36} rx={6} fill={`rgba(255,${180 + glow * 60},90,${0.35 + glow * 0.5})`} stroke={C.ink} strokeWidth={5} />
    {Array.from({length: 9}, (_, i) => <line key={i} x1={-66 + i * 16.5} x2={-66 + i * 16.5} y1={62} y2={i % 2 ? 72 : 78} stroke={C.ink} strokeWidth={3} />)}
    <line x1={-20 + talk * 30} x2={-20 + talk * 30} y1={60} y2={92} stroke={C.red} strokeWidth={5} />
    {[-110, 110].map((x) => <circle key={x} cx={x} cy={76} r={18} fill={C.gold} stroke={C.ink} strokeWidth={5} />)}
    {glow > 0.7 && <ellipse cx={0} cy={76} rx={160} ry={60} fill="#FFD98A" opacity={(glow - 0.7) * 0.5} />}
  </g>
);
// a big wall clock (world cm) whose hands can run backwards
export const WallClock: React.FC<{r: number; a: number}> = ({r, a}) => {
  const px = usePx();
  return (
    <g>
      <circle r={r + 4} fill={C.walnut} stroke={C.ink} strokeWidth={px(8)} />
      <circle r={r} fill={C.ivory} stroke={C.ink} strokeWidth={px(5)} />
      {Array.from({length: 12}, (_, i) => { const b = (i / 12) * Math.PI * 2; return <line key={i} x1={Math.cos(b) * r * 0.82} y1={Math.sin(b) * r * 0.82} x2={Math.cos(b) * r * 0.94} y2={Math.sin(b) * r * 0.94} stroke={C.ink} strokeWidth={px(i % 3 ? 4 : 8)} />; })}
      <line x1={0} y1={0} x2={Math.sin(a) * r * 0.78} y2={-Math.cos(a) * r * 0.78} stroke={C.ink} strokeWidth={px(9)} strokeLinecap="round" />
      <line x1={0} y1={0} x2={Math.sin(a / 12) * r * 0.5} y2={-Math.cos(a / 12) * r * 0.5} stroke={C.ink} strokeWidth={px(13)} strokeLinecap="round" />
      <circle r={r * 0.05} fill={C.red} stroke={C.ink} strokeWidth={px(3)} />
    </g>
  );
};
// VHS rewind overlay in px
export const Vhs: React.FC<{on: number; f: number; label?: string}> = ({on, f, label = '◀◀ REW'}) => on <= 0 ? null : (
  <g opacity={on}>
    {Array.from({length: 48}, (_, i) => <rect key={i} x={0} y={i * 40 + ((f * 7) % 40)} width={1080} height={4} fill="#fff" opacity={0.08} />)}
    <rect x={0} y={(f * 53) % 1920} width={1080} height={70} fill="#fff" opacity={0.16} />
    <rect x={0} y={(f * 53 + 700) % 1920} width={1080} height={18} fill="#000" opacity={0.3} />
    <text x={80} y={1640} fontFamily="'JetBrains Mono', monospace" fontWeight={800} fontSize={72} fill="#fff" stroke={C.ink} strokeWidth={6} paintOrder="stroke">{label}</text>
  </g>
);
// thought bubble in px, with an icon
export const Thought: React.FC<{x: number; y: number; s: number; icon: 'sandwich' | 'jewels' | 'bigsandwich'}> = ({x, y, s, icon}) => s <= 0 ? null : (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <circle cx={-150} cy={190} r={16} fill="#fff" stroke={C.ink} strokeWidth={6} /><circle cx={-110} cy={140} r={26} fill="#fff" stroke={C.ink} strokeWidth={6} />
    <path d="M-150 0 C-170 -90 -60 -140 0 -110 C60 -150 170 -90 150 0 C190 70 90 130 0 100 C-90 130 -190 70 -150 0Z" fill="#fff" stroke={C.ink} strokeWidth={8} />
    {icon !== 'jewels' ? (
      <g transform={`scale(${icon === 'bigsandwich' ? 1.25 : 0.95})`}>
        <path d="M-100 20 L100 20 L80 -40 L-80 -40Z" fill="#E7C27D" stroke={C.ink} strokeWidth={7} />
        <path d="M-104 0 Q0 30 104 0 L104 12 Q0 40 -104 12Z" fill="#7FB045" stroke={C.ink} strokeWidth={5} />
        <rect x={-96} y={-18} width={192} height={16} fill="#D8574A" stroke={C.ink} strokeWidth={5} />
        <path d="M-90 30 L90 30 L100 52 L-100 52Z" fill="#E7C27D" stroke={C.ink} strokeWidth={7} />
      </g>
    ) : (
      <g><path d="M-110 10 L110 10 L100 46 L-100 46Z" fill={C.velvet} stroke={C.ink} strokeWidth={7} />
        {[[-70, C.emerald], [-20, C.ruby], [30, C.emerald], [80, C.ruby]].map(([x0, c], i) => <path key={i} d={`M${x0} -30 l18 20 l-18 20 l-18 -20z`} fill={c as string} stroke={C.ink} strokeWidth={5} />)}
        <path d="M-90 0 Q-60 20 -30 0 Q0 20 30 0 Q60 20 90 0" stroke={C.gold} strokeWidth={10} fill="none" /></g>
    )}
  </g>
);
export {YourHand, LooseMask, TileMouth, Line};

export const mkFace = (J: DayJ, f: number, t: number, o: Partial<Face> = {}, who: string[] = ['dennis'], env: 'suspect' | 'room' = 'suspect', boost = 1.7): Face => {
  const sp = talkFor(J, f, t, who, env, boost); const b = blink(t);
  const {lidL = 0, lidR = 0, ...rest} = o;
  return {...FACE0, open: sp.open, vis: sp.vis, lidL: Math.max(b, lidL), lidR: Math.max(b, lidR), ...rest};
};
export const word = (J: DayJ, txt: string, n = 0, s = 'narr') => J.words.filter((w) => w.s === s && w.w.replace(/[^A-Za-z']/g, '').toLowerCase() === txt)[n] ?? {a: 0, b: 0};
export const Badge: React.FC<{t: number; n: number}> = ({t, n}) => {
  const s = eOut(t / 0.25) * (1 + Math.sin(clamp(t / 0.4) * Math.PI) * 0.08);
  return (
    <g transform={`translate(860 200) rotate(-4) scale(${s})`}>
      <rect x={-130} y={-56} width={260} height={112} rx={14} fill={C.ink} />
      <rect x={-122} y={-48} width={244} height={96} rx={10} fill={C.red} />
      <text x={0} y={30} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={84} fill="#fff" letterSpacing={-1}>DAY {n}</text>
    </g>
  );
};
