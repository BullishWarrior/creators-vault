// "The Laughing Epidemic" — itwastodd-style: cel/hatch-shaded 3D + ink outlines, 2D infographic panels,
// second-person narration, HUD counters, word-popped captions.
import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {CamRig, V3} from '../det/util';
import {Toon} from '../hated/Toon';
import {NEUTRAL, Face, Pose, REST} from '../bf/Char';
import {Hero2, MatCtx, Look2} from '../bf/Char2';
import {Ink} from './Ink';
import {AMANI, GIRL_B, GIRL_C, GIRL_D, DOCTOR} from './Cast';
import WJ from './words.json';

export const LAUGH_LEN = 67.2;
const FONT = 'Liberation Sans, DejaVu Sans, Helvetica, Arial, sans-serif';
const INK = '#16110e';
const cl = (x: number) => Math.max(0, Math.min(1, x));
const ss = (x: number) => { const t = cl(x); return t * t * (3 - 2 * t); };
const rp = (t: number, a: number, b: number) => ss((t - a) / (b - a));
const L = (a: number, b: number, k: number) => a + (b - a) * k;
const inkMat = (c: string, ds?: boolean, x?: {stripe?: string; stub?: string}) => <Ink c={c} ds={ds} stripe={x?.stripe} stub={x?.stub} />;
const I: React.FC<{c: string; ds?: boolean}> = ({c, ds}) => <Ink c={c} ds={ds} />;

// ---------- faces ----------
const laughF = (t: number, k = 1): Face => ({...NEUTRAL, open: (0.45 + Math.abs(Math.sin(t * 13)) * 0.35) * k, smile: 0.9 * k, lid: 0.15 + 0.75 * k, wide: 0.3 + 0.6 * k, brow: 0.5 * k, tongue: 0.3});
const cryF = (t: number): Face => ({...NEUTRAL, open: 0.35 + Math.abs(Math.sin(t * 9)) * 0.2, smile: -0.8, lid: 0.55, wide: 0.7, brow: 0.9, browR: 0.9, tilt: -0.5});
const blink = (t: number, seed = 0) => (((t + seed) % 3.7) < 0.12 ? 0.85 : 0);

// ---------- captions ----------
type Tok = {w: string; a: number; b: number};
const RAW: Tok[] = (WJ as {words: {text: string; start: number; end: number; type: string}[]}).words.filter((w) => w.type === 'word' && w.text !== '[pause]').map((w) => ({w: w.text, a: w.start, b: w.end}));
const MERGE: [string[], string][] = [
  [['nineteen', 'sixty-two.'], '1962.'], [['ninety-five'], '95'], [['hundred', 'and', 'fifty-nine'], '159'],
  [['march', 'eighteenth,'], 'March 18,'], [['two', 'hundred', 'and', 'seventeen'], '217'], [['a', 'thousand'], '1,000'],
  [['eighteen', 'months.'], '18 months.'], [['fourteen.'], '14.'],
];
const TOKS: Tok[] = (() => {
  const out: Tok[] = []; let i = 0;
  while (i < RAW.length) {
    const m = MERGE.find(([p]) => p.every((x, k) => RAW[i + k] && RAW[i + k].w.toLowerCase() === x));
    if (m) { out.push({w: m[1], a: RAW[i].a, b: RAW[i + m[0].length - 1].b}); i += m[0].length; } else { out.push(RAW[i]); i++; }
  }
  return out;
})();
const CHUNKS: Tok[][] = (() => {
  const cs: Tok[][] = []; let cur: Tok[] = [];
  const SMALL = new Set(['a', 'at', 'the', 'of', 'in', 'to', 'and', 'with', 'for', 'on', 'by', 'your', 'it', 'so', 'that', 'over']);
  for (const t of TOKS) { cur.push(t); if (/[.,?!]$/.test(t.w) || (cur.length >= 3 && !SMALL.has(t.w.toLowerCase())) || cur.length >= 4) { cs.push(cur); cur = []; } }
  if (cur.length) cs.push(cur); return cs;
})();
const HI = new Set(['14.', 'tanganyika.', '1962.', 'laughing.', 'stop.', 'crying.', 'fainting.', '95', '159', 'poison.', 'infection.', 'nothing.', 'march 18,', 'shuts.', 'home.', 'them.', 'nshamba,', '217', 'month.', 'another.', '1,000', '18 months.', 'brain.', 'strict', 'independent', 'psychogenic', 'symptoms.', 'copy', 'germ.', 'contagious.', 'smiled', "who's", 'laughing', 'now?']);
const Captions: React.FC<{t: number}> = ({t}) => {
  const idx = CHUNKS.findIndex((c, i) => t >= c[0].a - 0.05 && (i === CHUNKS.length - 1 ? t < c[c.length - 1].b + 1.2 : t < CHUNKS[i + 1][0].a - 0.05));
  if (idx < 0) return null; const c = CHUNKS[idx];
  const big = idx === CHUNKS.length - 1 || idx === CHUNKS.length - 2;
  return (
    <div style={{position: 'absolute', left: 40, right: 40, top: big ? 1180 : 1270, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: big ? 118 : 92, lineHeight: 1.05}}>
      {c.map((w, i) => { const k = cl((t - w.a + 0.02) / 0.09); const hi = HI.has(w.w.toLowerCase()); return (
        <span key={i} style={{display: 'inline-block', margin: '0 14px', opacity: k > 0 ? 1 : 0, transform: `scale(${0.7 + 0.3 * Easing.out(Easing.back(2.5))(k)})`, color: hi ? '#ffd23a' : '#fff', WebkitTextStroke: '16px ' + INK, paintOrder: 'stroke fill', textShadow: `0 7px 0 ${INK}`}}>{w.w}</span>); })}
    </div>
  );
};

// ---------- HUD ----------
const Badge: React.FC<{x: number; y: number; children: React.ReactNode; bg?: string; s?: number}> = ({x, y, children, bg = '#fff', s = 1}) => (
  <div style={{position: 'absolute', left: x, top: y, transform: `scale(${s})`, transformOrigin: 'left top', background: bg, border: `6px solid ${INK}`, borderRadius: 22, padding: '10px 22px', fontFamily: FONT, fontWeight: 900, fontSize: 40, color: INK, boxShadow: `0 7px 0 ${INK}`, display: 'flex', alignItems: 'center', gap: 14}}>{children}</div>
);
const Clock: React.FC<{t: number}> = ({t}) => (
  <svg width="54" height="54" viewBox="-30 -30 60 60"><circle r="26" fill="#fff" stroke={INK} strokeWidth="5" /><line x1="0" y1="0" x2="0" y2="-17" stroke={INK} strokeWidth="5" strokeLinecap="round" transform={`rotate(${t * 40})`} /><line x1="0" y1="0" x2="12" y2="0" stroke={INK} strokeWidth="5" strokeLinecap="round" transform={`rotate(${t * 4})`} /></svg>
);
const HUD: React.FC<{t: number}> = ({t}) => {
  const date = t < 22.4 ? 'JAN 1962' : t < 34.6 ? 'MAR 1962' : t < 41.3 ? '1962 → 63' : null;
  // affected counter: the number most recently said
  const cnt: [string, string] | null = t < 8.4 ? null : t < 15.6 ? ['3', 'IN YOUR CLASS'] : t < 31.1 ? [String(Math.round(L(3, 95, rp(t, 15.6, 17.5)))), 'AT YOUR SCHOOL'] : t < 38.2 ? [String(Math.round(L(0, 217, rp(t, 31.1, 32.6)))), 'IN NSHAMBA'] : t < 41.3 ? ['1,000+', 'BY SOME COUNTS'] : null;
  const pop = (a: number) => 1 + 0.25 * Math.max(0, 1 - Math.abs(t - a) / 0.15);
  return (<>
    {date && t > 0.4 && <Badge x={50} y={90}><Clock t={t} />{date}</Badge>}
    {cnt && <div style={{position: 'absolute', right: 50, top: 80, textAlign: 'center', transform: `scale(${pop(8.4) * pop(31.1) * pop(38.4)})`, transformOrigin: 'right top'}}>
      <div style={{background: '#e8443a', border: `6px solid ${INK}`, borderRadius: 22, padding: '6px 26px', fontFamily: FONT, fontWeight: 900, fontSize: 78, color: '#fff', WebkitTextStroke: `4px ${INK}`, paintOrder: 'stroke fill', boxShadow: `0 7px 0 ${INK}`}}>{cnt[0]}</div>
      <div style={{marginTop: 10, fontFamily: FONT, fontWeight: 900, fontSize: 30, color: '#fff', WebkitTextStroke: `8px ${INK}`, paintOrder: 'stroke fill'}}>{cnt[1]}</div>
    </div>}
  </>);
};

// ---------- 3D props ----------
const Box: React.FC<{p: V3; s: V3; c: string; r?: V3}> = ({p, s, c, r = [0, 0, 0]}) => <mesh position={p} rotation={r}><boxGeometry args={s} /><I c={c} /></mesh>;
const Desk: React.FC<{p: V3}> = ({p}) => (
  <group position={p}>
    <Box p={[0, 0, 0]} s={[2.4, 0.16, 1.3]} c="#9a6a40" />
    <Box p={[0, -0.75, 0.55]} s={[2.3, 1.4, 0.1]} c="#7f5532" />
    {[-1, 1].map((s) => <Box key={s} p={[s * 1.1, -0.85, -0.5]} s={[0.12, 1.6, 0.12]} c="#6a4628" />)}
    <Box p={[-0.4, 0.12, 0.05]} s={[0.9, 0.06, 0.65]} c="#f2ecdc" r={[0, 0.2, 0]} />
  </group>
);
const Classroom: React.FC = () => (
  <group>
    <Box p={[0, 2, -9]} s={[30, 16, 0.4]} c="#e7d9b8" />
    <Box p={[0, -4.9, -2]} s={[30, 0.4, 20]} c="#a8724c" />
    <Box p={[0, -4.6, -8.8]} s={[30, 0.6, 0.2]} c="#7a5236" />
    <Box p={[-1.5, 2.6, -8.7]} s={[8, 3.4, 0.2]} c="#2f4a3a" />
    <Box p={[-1.5, 0.82, -8.55]} s={[8.4, 0.18, 0.4]} c="#8a6038" />
    {[[-4.3, 3.4], [-3.2, 3.0], [-2.2, 2.6], [-0.8, 3.2], [0.6, 2.4]].map(([x, y], i) => <Box key={i} p={[x, y, -8.55]} s={[0.8 + (i % 2) * 0.5, 0.06, 0.05]} c="#e8efe8" r={[0, 0, (i - 2) * 0.1]} />)}
    <Box p={[6.5, 3, -8.7]} s={[3, 3.8, 0.2]} c="#bfe6ff" />
    <Box p={[6.5, 3, -8.55]} s={[0.12, 3.8, 0.1]} c="#f4efe6" /><Box p={[6.5, 3, -8.55]} s={[3, 0.12, 0.1]} c="#f4efe6" />
    <Box p={[-8.5, 3.4, -8.6]} s={[1.6, 1.1, 0.1]} c="#fff6dc" />
  </group>
);
const Hut: React.FC<{p: V3; s?: number}> = ({p, s = 1}) => (
  <group position={p} scale={s}>
    <mesh position={[0, 0.7, 0]}><cylinderGeometry args={[1.2, 1.25, 1.4, 24]} /><I c="#b07848" /></mesh>
    <mesh position={[0, 2.0, 0]}><coneGeometry args={[1.75, 1.6, 24]} /><I c="#cfa552" /></mesh>
    <Box p={[0, 0.5, 1.2]} s={[0.55, 0.9, 0.1]} c="#3a2a1c" />
  </group>
);
const Tree: React.FC<{p: V3; s?: number}> = ({p, s = 1}) => (
  <group position={p} scale={s}>
    <mesh position={[0, 1.2, 0]}><cylinderGeometry args={[0.18, 0.28, 2.4, 10]} /><I c="#6b4a2e" /></mesh>
    <mesh position={[0, 3.0, 0]} scale={[1.6, 0.7, 1.6]}><icosahedronGeometry args={[1.2, 2]} /><I c="#4f8a3c" /></mesh>
  </group>
);
const School: React.FC<{door?: number}> = ({door = -1.7}) => (
  <group>
    <Box p={[0, 1.6, 0]} s={[12, 3.2, 4]} c="#efe7d6" />
    {[-1, 1].map((k) => <Box key={k} p={[0, 3.75, k * 1.15]} s={[12.8, 0.16, 2.7]} c="#8d939b" r={[k * 0.42, 0, 0]} />)}
    <Box p={[0, 3.3, 0]} s={[12, 0.3, 4]} c="#efe7d6" />
    <Box p={[0, 0.2, 2.05]} s={[12.2, 0.4, 0.15]} c="#c46a44" />
    {[-4.5, -2.6, 2.6, 4.5].map((x) => <group key={x}><Box p={[x, 1.9, 2.02]} s={[1.2, 1.3, 0.1]} c="#41566b" /><Box p={[x, 1.9, 2.08]} s={[0.08, 1.3, 0.05]} c="#efe7d6" /></group>)}
    <Box p={[0, 1.25, 2.0]} s={[1.9, 2.5, 0.1]} c="#2a2018" />
    {[-1, 1].map((s) => <group key={s} position={[s * 0.95, 1.25, 2.08]} rotation={[0, s * -door, 0]}><Box p={[-s * 0.47, 0, 0]} s={[0.94, 2.45, 0.12]} c="#8a5a34" /><Box p={[-s * 0.8, 0, 0.09]} s={[0.08, 0.3, 0.08]} c="#d8b04a" /></group>)}
    <mesh position={[-7.2, 2.5, 1]}><cylinderGeometry args={[0.06, 0.06, 5, 8]} /><I c="#d8d8d8" /></mesh>
  </group>
);
const Ground: React.FC<{c?: string}> = ({c = '#b5603e'}) => <Box p={[0, -0.25, -20]} s={[120, 0.5, 120]} c={c} />;

const Brain: React.FC<{t: number; swell: number; sweat: number; look?: number}> = ({t, swell, sweat, look = 0}) => {
  const g = useMemo(() => {
    const geo = new THREE.IcosahedronGeometry(1, 6); const p = geo.attributes.position as THREE.BufferAttribute; const v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i).normalize();
      let r = 1 + 0.045 * Math.sin(v.x * 11 + Math.sin(v.y * 7) * 2) * Math.sin(v.y * 13 + v.z * 5) + 0.03 * Math.sin(v.z * 17 + v.x * 3);
      r -= 0.12 * Math.exp(-(v.x * v.x) / 0.004) * cl(v.y + 0.3);   // central fissure
      v.multiplyScalar(r); v.set(v.x * 1.1, v.y * 0.88, v.z * 1.3); p.setXYZ(i, v.x, v.y, v.z);
    }
    geo.computeVertexNormals(); return geo;
  }, []);
  const s = 1 + swell * 0.18 + Math.sin(t * (6 + swell * 20)) * 0.02 * swell;
  return (
    <group scale={s} rotation={[0.1, Math.sin(t * 0.8) * 0.2, Math.sin(t * 30) * 0.03 * swell]}>
      <mesh geometry={g}><I c={new THREE.Color('#f2a3b0').lerp(new THREE.Color('#e8604f'), swell * 0.6).getStyle()} /></mesh>
      {[-1, 1].map((k) => <group key={k} position={[k * 0.36, 0.05, 1.18]}>
        <mesh scale={[1, 1.1 + swell * 0.3, 0.6]}><sphereGeometry args={[0.24, 24, 16]} /><I c="#fbfaf6" /></mesh>
        <mesh position={[look * 0.08, -0.02, 0.15]}><sphereGeometry args={[0.08 - swell * 0.03, 14, 10]} /><meshBasicMaterial color={INK} /></mesh>
      </group>)}
      <mesh position={[0, -0.42, 1.12]} rotation={[0, 0, swell > 0.5 ? 0 : Math.PI]} scale={[0.22, 0.08 + swell * 0.06, 0.1]}><torusGeometry args={[1, 0.25, 8, 20, Math.PI]} /><I c="#7a2d38" /></mesh>
      {sweat > 0 && [0, 1, 2].map((k) => { const ph = (t * 1.2 + k * 0.33) % 1; return <mesh key={k} position={[0.9 - k * 0.8, 0.8 - ph * 1.4, 1.0]} scale={sweat}><sphereGeometry args={[0.11, 14, 10]} /><I c="#8fd8ff" /></mesh>; })}
    </group>
  );
};
const Magnifier: React.FC = () => (
  <group position={[0, -0.85, 0.1]}>
    <mesh><sphereGeometry args={[0.2, 18, 12]} /><I c={DOCTOR.skin} /></mesh>
    <group position={[0, 0.05, 0.25]} rotation={[0.2, 0, 0]}>
      <mesh position={[0, -0.05, 0]}><capsuleGeometry args={[0.06, 0.4, 6, 12]} /><I c="#3a2a22" /></mesh>
      <group position={[0, 0.55, 0]}><mesh><torusGeometry args={[0.36, 0.06, 12, 32]} /><I c="#2a2a2e" /></mesh><mesh><circleGeometry args={[0.34, 32]} /><meshBasicMaterial color="#cfeefc" transparent opacity={0.45} /></mesh></group>
    </group>
  </group>
);

// ---------- scenes ----------
type SP = {t: number; u: number; d: number};
const Sky: React.FC<{c: string}> = ({c}) => <color attach="background" args={[c]} />;

const SExt: React.FC<SP> = ({t}) => (<>
  <Sky c="#9fd3e8" /><Ground />
  <group position={[0, 0, -6]}><School door={-1.5} /></group>
  <Tree p={[-9, 0, -4]} s={1.4} /><Tree p={[9.5, 0, -8]} s={1.7} /><Tree p={[-15, 0, -16]} s={2} />
  <Box p={[0, -0.02, 2]} s={[3, 0.1, 14]} c="#c9784f" />
  {[[-1.5, 1, AMANI], [1.6, -0.5, GIRL_B], [-0.2, -2.5, GIRL_C]].map(([x, z, lk], i) => (
    <group key={i} position={[x as number, 2.35 + Math.abs(Math.sin(t * 5 + i)) * 0.06, z as number]} scale={0.5} rotation={[0, Math.PI + 0.2 * (i - 1), 0]}><Hero2 face={NEUTRAL} look={lk as Look2} t={t} /></group>))}
</>);

const ClassSet: React.FC<{t: number; front: Face; frontHead: V3; back: Face[]; backShake: number; fpose?: Pose}> = ({t, front, frontHead, back, backShake, fpose}) => (<>
  <Sky c="#e7d9b8" /><Classroom />
  <group position={[0, 0.25, 0]}><Hero2 face={front} headRot={frontHead} look={AMANI} t={t} pose={fpose ?? {armL: {sh: [-0.55, 0, 0.18], el: -0.55}, armR: {sh: [-0.55, 0, -0.18], el: -0.55}}} /></group>
  <Desk p={[0, -2.35, 1.0]} />
  {[GIRL_B, GIRL_C, GIRL_D].map((lk, i) => { const x = (i - 1) * 3.4; return (
    <group key={i}>
      <group position={[x, 0.25 + Math.abs(Math.sin(t * 11 + i)) * 0.12 * backShake, -4.6]} rotation={[backShake * 0.15 * Math.sin(t * 6 + i), 0, backShake * 0.08 * Math.sin(t * 9 + i * 2)]}>
        <Hero2 face={back[i]} look={lk} t={t + i} shake={0.015 * backShake} pose={backShake > 0.5 ? {armL: {sh: [-0.4, 0, 0.9], el: -1.6}, armR: {sh: [-0.3, 0, -0.5], el: -1.5}} : {armL: {sh: [-0.55, 0, 0.18], el: -0.55}, armR: {sh: [-0.55, 0, -0.18], el: -0.55}}} />
      </group>
      <Desk p={[x, -2.35, -3.6]} />
    </group>); })}
</>);

const SClass1: React.FC<SP> = ({t}) => <ClassSet t={t} front={{...NEUTRAL, smile: 0.3, lid: 0.15 + blink(t)}} frontHead={[0.05, Math.sin(t * 0.7) * 0.12, 0]} back={[0, 1, 2].map((i) => ({...NEUTRAL, smile: 0.2, lid: 0.15 + blink(t, i)}))} backShake={0} />;
const SClass2: React.FC<SP> = ({t, u}) => {
  const k = rp(t, 8.5, 8.9); const turn = rp(t, 9.5, 10.1);
  return <ClassSet t={t} front={{...NEUTRAL, smile: L(0.3, -0.3, turn), open: turn * 0.25, wide: 0.5, brow: turn * 0.8, lx: -turn * 0.6}} frontHead={[0.05, turn * 1.05, 0]} back={[0, 1, 2].map((i) => (k > 0 ? laughF(t + i * 0.3, k) : {...NEUTRAL, smile: 0.2}))} backShake={k} />;
};
const SClose: React.FC<SP> = ({t}) => {
  const cry = rp(t, 12.15, 12.5), faint = rp(t, 13.5, 14.3);
  const face: Face = faint > 0.05 ? {...NEUTRAL, open: 0.25, lid: 0.55 + faint * 0.4, ly: 1, smile: -0.2, brow: -0.3} : cry > 0.5 ? cryF(t) : laughF(t);
  return (<>
    <Sky c="#d9c9a6" /><Classroom />
    <group position={[0, 0.2 - faint * 2.5, 2]} rotation={[-faint * 0.5, 0, faint * 0.9]}>
      <Hero2 face={face} look={GIRL_B} t={t} tears={cry > 0.5 && faint < 0.3 ? 1 : 0} shake={faint < 0.1 ? 0.02 : 0} pose={{armL: {sh: [-0.5, 0, 0.6], el: -1.8}, armR: {sh: [-0.5, 0, -0.6], el: -1.8}}} />
    </group>
  </>);
};
const SDoc: React.FC<SP> = ({t}) => {
  const shrug = rp(t, 21.5, 21.9);
  return (<>
    <Sky c="#d7e3df" />
    <Box p={[0, 2, -6]} s={[30, 16, 0.4]} c="#dfe9e4" /><Box p={[0, -4.9, -2]} s={[30, 0.4, 20]} c="#9aa5a0" />
    <Box p={[5, -1.5, -5.6]} s={[3.6, 0.15, 1.2]} c="#c8ccd0" />
    {[0, 1, 2, 3, 4].map((i) => <mesh key={i} position={[3.7 + i * 0.6, -0.95, -5.5]}><cylinderGeometry args={[0.14, 0.14, 0.9, 14]} /><I c={['#9fd6a0', '#e8a07a', '#a8c6f0', '#f0d27a', '#d0a0e0'][i]} /></mesh>)}
    <group position={[2.0, -0.4, -1]} rotation={[0, -0.5, 0]}>
      <Hero2 face={{...laughF(t, 0.6), lid: 0.6}} look={AMANI} t={t} shake={0.01} />
    </group>
    <group position={[-2.1, 0.5, 0]} rotation={[0, 0.55, 0]}>
      <Hero2 face={{...NEUTRAL, brow: L(-0.5, 0.9, shrug), browR: L(0.3, 0.9, shrug), smile: L(-0.2, -0.5, shrug), lx: 0.6 - shrug * 0.6, lid: 0.2}} look={DOCTOR} t={t}
        pose={shrug > 0 ? {armL: {sh: [-0.2, 0, 1.2 * shrug + 0.2], el: -1.6 * shrug}, armR: {sh: [-0.2, 0, -1.2 * shrug - 0.2], el: -1.6 * shrug}} : {armL: REST.armL, armR: {sh: [-1.3, 0.3, -0.3], el: -0.6}}}
        rhand={shrug > 0 ? undefined : <Magnifier />} headRot={[0.1, -0.15 + shrug * 0.15, shrug * 0.15]} />
    </group>
  </>);
};
const SDoor: React.FC<SP> = ({t}) => {
  const shut = Easing.in(Easing.quad)(rp(t, 23.7, 24.25)); const slam = t > 24.25 ? Math.exp(-(t - 24.25) * 8) * Math.sin((t - 24.25) * 50) * 0.06 : 0;
  return (<><Sky c="#9fd3e8" /><Ground /><group position={[0, 0, -4]}><School door={L(-1.6, 0, shut) + slam} /></group><Tree p={[-8, 0, -3]} s={1.4} /></>);
};
const SRoad: React.FC<SP> = ({t}) => (<>
  <Sky c="#f2b27a" /><Ground c="#b9663f" />
  <mesh position={[0, 0.02, -20]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[3.2, 60]} /><meshBasicMaterial color="#d48a5c" /></mesh>
  {[[-6, -26], [-2, -32], [5, -29], [9, -36], [-11, -38]].map(([x, z], i) => <Hut key={i} p={[x, 0, z]} s={1.3} />)}
  <Tree p={[7, 0, -14]} s={1.6} /><Tree p={[-8, 0, -18]} s={1.5} />
  {[AMANI, GIRL_C, GIRL_D].map((lk, i) => { const z = -2 - i * 2.2 - (t - 26.5) * 1.2; return (
    <group key={i} position={[(i - 1) * 0.7, 2.25 + Math.abs(Math.sin(t * 6 + i)) * 0.1, z]} scale={0.5} rotation={[0, Math.PI, Math.sin(t * 6 + i) * 0.05]}>
      <Hero2 face={NEUTRAL} look={lk} t={t} pose={{armL: {sh: [Math.sin(t * 6 + i) * 0.4, 0, 0.15], el: -0.3}, armR: {sh: [-Math.sin(t * 6 + i) * 0.4, 0, -0.15], el: -0.3}}} />
    </group>); })}
</>);
const SBrain: React.FC<SP> = ({t}) => {
  const swell = rp(t, 44.0, 47.4) * 0.6 + rp(t, 50.6, 52.2) * 0.4; const sweat = rp(t, 45.3, 46) ;
  const ruler = rp(t, 43.8, 44.25), cal = rp(t, 45.1, 45.6);
  return (<>
    <Sky c="#16214a" />
    <group position={[0, 1.1, 0]}><Brain t={t} swell={swell} sweat={sweat} look={Math.sin(t * 2) * 0.5} /></group>
    {/* strict school: ruler bonks in from left */}
    <group position={[L(-9, -1.9, ruler), L(3.5, 2.0, ruler), 0.6]} rotation={[0, 0, L(2, 0.5, ruler) + (t > 44.25 ? Math.sin((t - 44.25) * 20) * 0.08 * Math.exp(-(t - 44.25) * 3) : 0)]}>
      <Box p={[0, 0, 0]} s={[3.4, 0.5, 0.12]} c="#e8c770" />{[...Array(9)].map((_, i) => <Box key={i} p={[-1.5 + i * 0.37, 0.15, 0.07]} s={[0.04, 0.2, 0.02]} c="#6a4b20" />)}
    </group>
    {/* new country: calendar page */}
    <group position={[L(9, 2.0, cal), L(-2, -0.4, cal), 0.6]} rotation={[0, 0, L(-1.5, -0.25, cal)]}>
      <Box p={[0, 0, 0]} s={[1.8, 2.1, 0.12]} c="#f6f2e8" /><Box p={[0, 0.8, 0.05]} s={[1.8, 0.5, 0.06]} c="#d83a32" />
    </group>
    {t > 52.2 && [...Array(8)].map((_, i) => { const ph = ((t - 52.2) * 0.9 + i / 8) % 1; return <mesh key={i} position={[Math.sin(i * 2.3) * (0.5 + ph * 1.5), 2.2 + ph * 3.5, 0.3]} scale={0.3 + ph * 0.6}><icosahedronGeometry args={[0.6, 2]} /><I c="#f4f4f8" /></mesh>; })}
  </>);
};
const SHeads: React.FC<SP> = ({t}) => {
  const looks = [AMANI, GIRL_B, GIRL_C, GIRL_D, GIRL_B];
  const sp = L(-1, 5, rp(t, 54.2, 57.6)); // spark position index
  return (<>
    <Sky c="#2a2550" />
    {looks.map((lk, i) => { const hit = cl((sp - i) * 2.5); return (
      <group key={i} position={[0, 0, (i - 2) * -3.1]}>
        <group position={[0, Math.abs(Math.sin(t * 12 + i)) * 0.08 * hit, 0]} rotation={[0, 0, 0]}><Hero2 face={hit > 0.3 ? laughF(t + i, hit) : {...NEUTRAL, lid: 0.15 + blink(t, i)}} look={lk} t={t} /></group>
      </group>); })}
    <mesh position={[0, 1.5, (cl(sp) * 0 + (sp - 2)) * -3.1]}><sphereGeometry args={[0.32, 18, 14]} /><meshBasicMaterial color="#ffe14a" /></mesh>
  </>);
};
const SFinal: React.FC<SP> = ({t}) => {
  const brow = rp(t, 63.8, 64.2), grin = rp(t, 64.75, 65.0), laugh = rp(t, 65.6, 65.9);
  const face: Face = laugh > 0 ? laughF(t, laugh) : {...NEUTRAL, smile: L(0.1, 0.9, grin) + rp(t, 61.3, 62.0) * 0.25, open: 0, wide: 0.3 + grin * 0.5, brow: brow * 0.9, browR: brow * -0.2, lid: 0.15 + blink(t) - grin * 0.05, lx: 0, ly: 0};
  return <ClassSet t={t} front={face} frontHead={[0.05 - laugh * 0.15, 0, brow * 0.12 - grin * 0.1]} back={[0, 1, 2].map((i) => (laugh > 0 ? laughF(t + i, laugh) : {...NEUTRAL, smile: 0.4, lid: 0.15 + blink(t, i), lx: -0.2}))} backShake={laugh} fpose={laugh > 0 ? {armL: {sh: [-1.2, 0, 0.3], el: -1.9}, armR: {sh: [-1.2, 0, -0.3], el: -1.9}} : undefined} />;
};

// ---------- 2D panels (paper + hatch) ----------
const Paper: React.FC<{c?: string; children: React.ReactNode}> = ({c = '#efe5cf', children}) => (
  <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
    <defs>
      <pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="14" stroke={INK} strokeWidth="3" opacity="0.5" /></pattern>
      <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="2" fill={INK} opacity="0.12" /></pattern>
    </defs>
    <rect width="1080" height="1920" fill={c} /><rect width="1080" height="1920" fill="url(#dots)" />
    {children}
  </svg>
);
const Title: React.FC<{y: number; text: string; s?: number; color?: string}> = ({y, text, s = 64, color = INK}) => <text x={540} y={y} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={s} fill={color}>{text}</text>;
const SDots: React.FC<SP> = ({t}) => {
  const n = Math.round(L(3, 95, rp(t, 15.6, 17.5)));
  return (<Paper>
    <Title y={330} text="STUDENTS AT THE SCHOOL" s={56} />
    {[...Array(159)].map((_, i) => { const col = i % 12, row = Math.floor(i / 12); const on = i < n; const pop = on ? 1 + 0.3 * cl(1 - (t - (15.6 + (i / 95) * 1.9)) * 5) : 1; return (
      <g key={i} transform={`translate(${150 + col * 71} ${400 + row * 48}) scale(${pop})`}>
        <circle r="22" fill={on ? '#e8443a' : '#fffaf0'} stroke={INK} strokeWidth="5" />{on && <path d="M-9 4 Q0 13 9 4" fill="none" stroke={INK} strokeWidth="4" strokeLinecap="round" />}
      </g>); })}
    <Title y={1150} text={`${n} / 159`} s={130} color="#e8443a" />
  </Paper>);
};
const SMap: React.FC<SP> = ({t}) => {
  const path = rp(t, 29.8, 31.1), n = Math.round(L(0, 217, rp(t, 31.1, 32.6)));
  return (<Paper c="#e9e1c8"><g transform="translate(0 -170)">
    <path d="M520 380 C700 330 900 420 960 560 C1010 700 980 900 900 1010 C820 1120 640 1130 560 1060 C500 1000 470 900 500 800 C520 720 470 620 480 520 C485 450 490 400 520 380 Z" fill="#7fbfd8" stroke={INK} strokeWidth="8" />
    <path d="M520 380 C700 330 900 420 960 560 C1010 700 980 900 900 1010 C820 1120 640 1130 560 1060 C500 1000 470 900 500 800 C520 720 470 620 480 520 C485 450 490 400 520 380 Z" fill="url(#hatch)" opacity="0.35" />
    {n > 0 && <text x={540} y={1240} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={110} fill="#e8443a">{n} PEOPLE</text>}
    {t > 33.4 && <text x={540} y={1320} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={54} fill={INK}>IN ABOUT A MONTH</text>}
    <text x={740} y={760} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={42} fill="#2a5a72">LAKE VICTORIA</text>
    <path d={`M330 600 Q260 720 300 ${L(600, 880, path)}`} fill="none" stroke="#e8443a" strokeWidth="10" strokeDasharray="22 16" strokeLinecap="round" />
    <g transform="translate(330 600)"><circle r="26" fill="#ffd23a" stroke={INK} strokeWidth="7" /><text x={-40} y={-44} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill={INK}>KASHASHA</text><text x={-40} y={-4 - 90} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} fill={INK} opacity={0.7}>THE SCHOOL</text></g>
    {path > 0.95 && <g transform={`translate(300 880) scale(${1 + 0.4 * cl(1 - (t - 31.1) * 4)})`}><circle r={30 + n * 0.25} fill="#e8443a" stroke={INK} strokeWidth="7" opacity={0.9} /><text y={150 + n * 0.25} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={44} fill={INK}>NSHAMBA</text></g>}
    
    </g><text x={1040} y={1880} textAnchor="end" fontFamily={FONT} fontWeight={700} fontSize={24} fill={INK} opacity={0.6}>MAP NOT TO SCALE</text>
  </Paper>);
};
const SchoolIcon: React.FC<{x: number; y: number; closed: number}> = ({x, y, closed}) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-150} y={-90} width={300} height={180} fill="#fffaf0" stroke={INK} strokeWidth="8" /><path d="M-175 -90 L0 -190 L175 -90 Z" fill="#9aa1a8" stroke={INK} strokeWidth="8" strokeLinejoin="round" />
    <rect x={-40} y={10} width={80} height={80} fill={closed > 0.5 ? '#8a5a34' : '#2a2018'} stroke={INK} strokeWidth="6" />
    {closed > 0 && <g transform={`rotate(-12) scale(${1 + 0.6 * (1 - closed)})`} opacity={closed}><rect x={-140} y={-40} width={280} height={84} rx={10} fill="none" stroke="#d8342c" strokeWidth="10" /><text y={24} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={64} fill="#d8342c">CLOSED</text></g>}
  </g>
);
const SSchools: React.FC<SP> = ({t}) => {
  const big = rp(t, 38.3, 38.7), months = Math.round(L(1, 18, rp(t, 39.6, 41.0)));
  return (<Paper c="#efe5cf">
    <g opacity={1 - big * 0.85}><SchoolIcon x={300} y={760} closed={rp(t, 35.2, 35.45)} /><SchoolIcon x={780} y={760} closed={rp(t, 36.1, 36.35)} /></g>
    {big > 0 && <g transform={`translate(540 720) scale(${0.6 + 0.4 * Easing.out(Easing.back(2))(big)})`}>
      {[...Array(60)].map((_, i) => <circle key={i} cx={Math.sin(i * 2.4) * (120 + (i % 7) * 40)} cy={Math.cos(i * 1.7) * (90 + (i % 5) * 34)} r={16} fill={i % 3 ? '#e8443a' : '#ffb03a'} stroke={INK} strokeWidth="4" />)}
      <text y={40} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={200} fill="#fff" stroke={INK} strokeWidth={14} paintOrder="stroke">1,000+</text>
    </g>}
    {t > 39.5 && <g transform="translate(540 1060)"><rect x={-170} y={-40} width={340} height={230} rx={18} fill="#fffaf0" stroke={INK} strokeWidth="8" /><rect x={-170} y={-40} width={340} height={64} rx={18} fill="#d83a32" stroke={INK} strokeWidth="8" /><text y={14} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#fff">MONTH</text><text y={160} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={130} fill={INK}>{months}</text></g>}
    <Title y={1420} text={t > 37.0 ? 'BY SOME COUNTS' : ''} s={50} />
  </Paper>);
};
const Definition: React.FC<{t: number}> = ({t}) => {
  const k = Easing.out(Easing.back(1.6))(rp(t, 47.7, 48.1)); const sy = rp(t, 52.2, 52.6);
  if (t < 47.7) return null;
  const icons = [['😂', 'LAUGHING'], ['😭', 'CRYING'], ['😵', 'FAINTING']];
  return (<svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
    <g transform={`translate(540 ${L(2200, 1560, k)})`}>
      <rect x={-470} y={-150} width={940} height={300} rx={26} fill="#fffaf0" stroke={INK} strokeWidth="9" />
      <text y={-70} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={60} fill="#d8342c">MASS PSYCHOGENIC</text>
      <text y={0} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={60} fill="#d8342c">ILLNESS</text>
      <text y={70} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={36} fill={INK}>real symptoms, spread by stress, not a germ</text>
    </g>
    {sy > 0 && icons.map(([e, l], i) => <g key={i} transform={`translate(${250 + i * 290} ${L(700, 560 - (i % 2) * 40, sy)}) scale(${sy})`}>
      <circle r={88} fill="#fffaf0" stroke={INK} strokeWidth="8" /><text y={34} textAnchor="middle" fontSize={96}>{e}</text>
      <text y={140} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill="#fff" stroke={INK} strokeWidth={8} paintOrder="stroke">{l}</text></g>)}
  </svg>);
};

type SD = {a: number; b: number; C: React.FC<SP>; kind: '3d' | '2d'; cam?: (t: number, u: number) => {pos: V3; look: V3; fov: number}};
const SCENES: SD[] = [
  {a: 0, b: 4.4, C: SExt, kind: '3d', cam: (t, u) => ({pos: [L(-4, 0, u), L(7, 4.5, u), L(26, 20, u)], look: [0, 3.2, -5], fov: 44})},
  {a: 4.4, b: 7.2, C: SClass1, kind: '3d', cam: (t, u) => ({pos: [0, -0.2, L(10.5, 8.5, u)], look: [0, -0.6, 0], fov: 38})},
  {a: 7.2, b: 11.1, C: SClass2, kind: '3d', cam: (t, u) => ({pos: [L(3, 1.5, u), 0.6, L(13, 11, u)], look: [0, -0.5, -2.5], fov: 40})},
  {a: 11.1, b: 14.6, C: SClose, kind: '3d', cam: (t, u) => ({pos: [0, 0.2, L(9.5, 8.2, u)], look: [0, -0.3, 2], fov: 34})},
  {a: 14.6, b: 19.0, C: SDots, kind: '2d'},
  {a: 19.0, b: 22.5, C: SDoc, kind: '3d', cam: (t, u) => ({pos: [L(-0.4, -0.2, u), 0.3, L(14.5, 13, u)], look: [-0.2, -0.5, -0.5], fov: 40})},
  {a: 22.5, b: 26.5, C: SDoor, kind: '3d', cam: (t, u) => ({pos: [0, L(2.6, 2.2, u), L(9.5, 7.5, u)], look: [0, 1.6, -2], fov: 42})},
  {a: 26.5, b: 29.5, C: SRoad, kind: '3d', cam: (t, u) => ({pos: [1.5, 3.2, L(7, 5, u)], look: [0, 1.6, -10], fov: 44})},
  {a: 29.5, b: 34.6, C: SMap, kind: '2d'},
  {a: 34.6, b: 41.3, C: SSchools, kind: '2d'},
  {a: 41.3, b: 47.6, C: SBrain, kind: '3d', cam: (t, u) => ({pos: [0, 0.6, L(11, 9.5, u)], look: [0, 0.6, 0], fov: 40})},
  {a: 47.6, b: 53.6, C: SBrain, kind: '3d', cam: (t, u) => ({pos: [L(-1.2, 1.2, u), 1.6, 14], look: [0, 2.6, 0], fov: 42})},
  {a: 53.6, b: 58.7, C: SHeads, kind: '3d', cam: (t, u) => ({pos: [12, 1.2, L(6, -6, u)], look: [0, 0.4, L(3, -3, u)], fov: 40})},
  {a: 58.7, b: LAUGH_LEN, C: SFinal, kind: '3d', cam: (t, u) => { const punch = rp(t, 64.75, 64.95); const pull = rp(t, 65.6, 66.2); return ({pos: [0, L(-0.2, 0.1, punch), L(L(9.5, 7.5, rp(t, 58.7, 63.7)), 5.2, punch) + pull * 5], look: [0, L(-0.6, 0.2, punch) - pull * 0.6, 0], fov: 38}); }},
];

export const LaughEpidemic: React.FC = () => {
  const frame = useCurrentFrame(); const {fps, width, height} = useVideoConfig(); const t = frame / fps;
  const sc = SCENES.find((s) => t >= s.a && t < s.b) ?? SCENES[SCENES.length - 1];
  const u = cl((t - sc.a) / (sc.b - sc.a));
  const since = t - sc.a; const punch = since < 0.2 ? 1 + 0.06 * (1 - since / 0.2) : 1;
  const C = sc.C;
  const cam = sc.cam?.(t, u);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Audio src={staticFile('audio/laugh.wav')} />
      <AbsoluteFill style={{transform: `scale(${punch})`}}>
        {sc.kind === '3d' && cam ? (
          <ThreeCanvas width={width} height={height} gl={{antialias: true}}>
            <MatCtx.Provider value={inkMat}>
              <Toon thick={0.0048}>
                <CamRig t={t} pos={cam.pos} look={cam.look} fov={cam.fov}><group /></CamRig>
                <C t={t} u={u} d={sc.b - sc.a} />
              </Toon>
            </MatCtx.Provider>
          </ThreeCanvas>
        ) : <C t={t} u={u} d={sc.b - sc.a} />}
        {sc.C === SDoor && t > 24.3 && <div style={{position: 'absolute', left: 0, right: 0, top: 520, display: 'flex', justifyContent: 'center'}}><div style={{transform: `rotate(-4deg) scale(${1 + 0.5 * cl(1 - (t - 24.3) * 6)})`, background: '#fffaf0', border: `9px solid ${INK}`, borderRadius: 14, padding: '14px 40px', fontFamily: FONT, fontWeight: 900, fontSize: 84, color: '#d8342c', boxShadow: `0 10px 0 ${INK}`}}>SCHOOL CLOSED</div></div>}
        {sc.C === SBrain && <Definition t={t} />}
        {sc.C === SBrain && t < 47.6 && <>
          {t > 43.9 && <div style={{position: 'absolute', left: 60, top: 520, transform: 'rotate(-6deg)'}}><Badge x={0} y={0} bg="#ffd23a">STRICT SCHOOL</Badge></div>}
          {t > 45.2 && <div style={{position: 'absolute', right: 380, top: 1080, transform: 'rotate(5deg)'}}><Badge x={0} y={0} bg="#fff">NEW COUNTRY · DEC 1961</Badge></div>}
          <div style={{position: 'absolute', left: 50, top: 90}}><Badge x={0} y={0}>STRESS <span style={{display: 'inline-block', width: 220, height: 30, border: `5px solid ${INK}`, borderRadius: 15, background: '#fff', overflow: 'hidden'}}><span style={{display: 'block', height: '100%', width: `${20 + 80 * rp(t, 43.8, 47.4)}%`, background: '#e8443a'}} /></span></Badge></div>
        </>}
        <HUD t={t} />
      </AbsoluteFill>
      <Captions t={t} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 40, textAlign: 'center', fontFamily: FONT, fontWeight: 700, fontSize: 22, color: '#fff', opacity: 0.55}}>Dramatisation · characters are fictional</div>
    </AbsoluteFill>
  );
};
