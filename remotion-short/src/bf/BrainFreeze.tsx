import React, {useMemo} from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, interpolate, Easing} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {CamRig, V3, ramp, key} from '../det/util';
import {Toon} from '../hated/Toon';
import {Hero, Face, NEUTRAL, REST, Pose} from './Char';
import WORDS from './words.json';
import ENV from './env.json';

export const FPS = 30;
export const BF_LEN = 58;
const F_ = 'Liberation Sans, DejaVu Sans, Helvetica, Arial, sans-serif';

/* ───────── emotion timeline ───────── */
type K = Partial<Face>;
const KEYS: [number, K][] = [
  [0, {smile: 0.9, lid: 0.3, open: 0.2, bulge: 1, brow: 0.1}], [2.6, {smile: 0.9, open: 0.85, lid: 0.2}], [3.1, {open: 0, smile: 0.3, bulge: 1.05}],
  [3.45, {smile: 0, lid: 0, bulge: 1.2, brow: 0.5, tilt: -0.3, pupil: 0.6, tint: 0}],
  [3.95, {open: 1, wide: 0.8, bulge: 1.5, brow: 0.9, tilt: -0.55, pupil: 0.45, tint: 0.3, lid: 0, smile: -0.2}],
  [5.5, {open: 0.7, bulge: 1.4, tint: 0.5}], [6.8, {open: 0.45, bulge: 1.3, pupil: 0.5}], [7.9, {open: 0.9, wide: 0.85, bulge: 1.5, tint: 0.5}],
  [8.7, {open: 0, wide: 0.3, smile: 0, bulge: 1, brow: 0, tilt: 0, pupil: 1, tint: 0.15, lid: 0.5}], [9.3, {tint: 0}], [12, {lid: 0.55}],
  [14.9, {lid: 0.35, brow: 0.35, smile: 0.1}], [16.5, {lid: 0.3, smile: 0.15, brow: 0.2}], [17.3, {lid: 0.1, smile: 0.35, bulge: 1.05}], [26.5, {lid: 0.1, brow: 0.1}],
  [31.3, {brow: 0.6, tilt: -0.45, smile: -0.3, lid: 0, bulge: 1.2}], [35.3, {open: 0.2, wide: 0.2, smile: -0.5, brow: 0.7, tilt: -0.6, bulge: 1.3}],
  [38, {open: 0, smile: 0.2, lid: 0.35, brow: 0, tilt: 0, bulge: 1}], [43.8, {lid: 0.2, smile: 0.3}],
  [44.8, {wide: 0.85, tongue: 1, open: 0.55, smile: 0.4, lid: 0.15}], [47.4, {open: 0.1, tongue: 0, smile: 0.6, lid: 0.35, wide: 0.3}],
  [48.4, {lid: 0.45, smile: 0.15}], [49.6, {smile: 0.5, lid: 0.3}], [50.8, {open: 0.9, smile: 0.3, bulge: 1.1}],
  [51.6, {open: 0, bulge: 1.5, brow: 0.8, tilt: -0.5, tint: 0.4, pupil: 0.45, lid: 0, smile: -0.2}], [53, {tint: 0.55, open: 0.7, wide: 0.7}], [56, {lid: 0.3, tint: 0.5, open: 0, smile: -0.4, bulge: 1, brow: 0.3}],
];
const FIELDS = Object.keys(NEUTRAL) as (keyof Face)[];
const kv = (field: keyof Face, t: number): number => {
  const pts = KEYS.filter(([, k]) => k[field] !== undefined).map(([a, k]) => [a, k[field] as number] as [number, number]);
  if (!pts.length) return (NEUTRAL[field] as number) ?? 0;
  if (t <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (t < pts[i][0]) { const [a, va] = pts[i - 1], [b, vb] = pts[i]; const r = (t - a) / Math.max(0.05, Math.min(b - a, 0.35)); const q = Math.min(1, r); return va + (vb - va) * (q * q * (3 - 2 * q)); }
  return pts[pts.length - 1][1];
};
const envAt = (t: number) => { const i = Math.floor(t * FPS); return (ENV as number[])[i] ?? 0; };
const faceAt = (t: number): Face => {
  const f = {...NEUTRAL} as Face;
  for (const k of FIELDS) (f as unknown as Record<string, number>)[k] = kv(k, t);
  f.browR = kv('brow', t) + (t > 14.8 && t < 16.2 ? -0.4 : 0);
  const talking = t < 51.6;
  f.open = Math.min(1, f.open + (talking ? Math.pow(envAt(t), 0.8) * 0.75 : 0));
  f.lx = Math.sin(t * 1.3) * 0.5 * (t > 31.3 && t < 35 ? 2 : 0.3);
  // blink
  if (((t * 10) % 31) < 0.9 && t > 9) f.lid = Math.max(f.lid, 0.95);
  return f;
};

/* ───────── sets ───────── */
const Lights: React.FC<{c?: string; i?: number}> = ({c = '#fff4dd', i = 2.2}) => <><ambientLight intensity={1.05} color="#ffe9d6" /><directionalLight position={[3, 5, 6]} intensity={i} color={c} /><directionalLight position={[-4, 2, -3]} intensity={0.7} color="#ff9ad5" /></>;
const Beach: React.FC<{t: number}> = ({t}) => (
  <>
    <color attach="background" args={['#7fd3ff']} />
    <Lights />
    <mesh position={[-4, 6, -20]}><icosahedronGeometry args={[2.6, 1]} /><meshBasicMaterial color="#fff3a8" /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -3.1, -6]}><planeGeometry args={[80, 60]} /><meshStandardMaterial color="#f2d79a" flatShading /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -3.05, -30]}><planeGeometry args={[120, 30]} /><meshStandardMaterial color="#3aa6e6" flatShading /></mesh>
    {[-9, 7, 14].map((x, i) => <group key={i} position={[x, -3.1, -12 - i * 3]}><mesh position={[0, 2, 0]}><cylinderGeometry args={[0.06, 0.06, 4, 5]} /><meshStandardMaterial color="#8a6a4a" /></mesh><mesh position={[0, 4.1, 0]}><coneGeometry args={[2, 0.9, 8]} /><meshStandardMaterial color={i % 2 ? '#ff5a6a' : '#ffd23f'} flatShading /></mesh></group>)}
    {[0, 1, 2, 3].map((i) => <mesh key={i} position={[-18 + i * 12, -2.7 + Math.sin(t * 1.5 + i) * 0.1, -22]}><icosahedronGeometry args={[1.3, 0]} /><meshStandardMaterial color="#fff" flatShading /></mesh>)}
  </>
);
const gradTex = (a: string, b: string) => { const c = document.createElement('canvas'); c.width = 4; c.height = 256; const g = c.getContext('2d')!; const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, a); gr.addColorStop(1, b); g.fillStyle = gr; g.fillRect(0, 0, 4, 256); const t = new THREE.CanvasTexture(c); return t; };
const Studio: React.FC<{t: number; a?: string; b?: string}> = ({t, a = '#6a3df0', b = '#1a1a5c'}) => {
  const tex = useMemo(() => gradTex(a, b), [a, b]);
  return (
    <>
      <color attach="background" args={[b]} /><Lights c="#ffe9c8" i={2.4} />
      <mesh position={[0, 0, -9]}><planeGeometry args={[40, 30]} /><meshBasicMaterial map={tex} /></mesh>
      {[[-4, 3, -6], [4.5, -1, -7], [-3.5, -3, -5], [3.5, 3.5, -5]].map(([x, y, z], i) => <mesh key={i} position={[x, y + Math.sin(t * 0.8 + i) * 0.3, z]} rotation={[t * 0.3 + i, t * 0.4, 0]}><icosahedronGeometry args={[0.6 + (i % 2) * 0.3, 0]} /><meshStandardMaterial color={['#ffd23f', '#ff5a8a', '#3fe0c5', '#8ad0ff'][i]} flatShading emissive={['#ffd23f', '#ff5a8a', '#3fe0c5', '#8ad0ff'][i]} emissiveIntensity={0.35} /></mesh>)}
    </>
  );
};
const Cone: React.FC<{bitten?: boolean; s?: number}> = ({bitten, s = 1}) => (
  <group scale={s}>
    <mesh position={[0, -0.5, 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.34, 1.2, 6]} /><meshStandardMaterial color="#d9a05b" flatShading /></mesh>
    <mesh position={[0, 0.2, 0]}><icosahedronGeometry args={[0.46, 1]} /><meshStandardMaterial color="#ff9ec7" flatShading /></mesh>
    <mesh position={[0, 0.72, 0]} scale={bitten ? [1, 0.6, 1] : 1}><icosahedronGeometry args={[0.4, 1]} /><meshStandardMaterial color="#fff6ea" flatShading /></mesh>
    {!bitten && <mesh position={[0, 1.08, 0]}><icosahedronGeometry args={[0.2, 1]} /><meshStandardMaterial color="#e03a4a" flatShading /></mesh>}
  </group>
);
const Tube: React.FC<{pts: V3[]; r: number; color: string; emissive?: string; ei?: number}> = ({pts, r, color, emissive = '#000', ei = 0}) => {
  const g = useMemo(() => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))), 40, Math.max(0.01, r), 8, false), [pts, Math.round(r * 200)]); // eslint-disable-line
  return <mesh geometry={g}><meshStandardMaterial color={color} emissive={emissive} emissiveIntensity={ei} flatShading /></mesh>;
};

/* ───────── scenes ───────── */
type SP = {t: number; u: number; face: Face};
const SceneBeach: React.FC<SP> = ({t, u, face}) => {
  const bite = t > 3.1;
  const pose: Pose = {armL: REST.armL, armR: {sh: [-1.25 - ramp(t, 2.3, 3.0) * 0.4, 0.2, 0.15], el: -1.3 - ramp(t, 2.3, 3.0) * 0.3}};
  return <><Beach t={t} /><Hero face={face} t={t} pose={pose} headRot={[0.05, -0.1 + Math.sin(t * 2) * 0.03, Math.sin(t * 1.6) * 0.04]} rhand={<group position={[0, -0.15, 0.1]} rotation={[0.4, 0, 0]}><Cone bitten={bite} s={1.25} /></group>} /></>;
};
const SceneScream: React.FC<SP> = ({t, u, face}) => {
  const up = ramp(t, 4.6, 5.2);
  const pose: Pose = {armL: {sh: [-2.4 * up, 0.4 * up, 0.3], el: -2.1 * up}, armR: {sh: [-2.4 * up, -0.4 * up, 0.3], el: -2.1 * up}, lean: 0.1};
  return <><Studio t={t} a="#2aa7ff" b="#0b2a7a" /><Hero face={face} t={t} pose={pose} shake={0.035} headRot={[0.12 * Math.sin(t * 25), Math.sin(t * 31) * 0.1, Math.sin(t * 19) * 0.1]} />
    {Array.from({length: 10}, (_, i) => <mesh key={i} position={[Math.sin(i * 2.4 + t * 5) * 2.4, Math.cos(i * 1.7 + t * 4) * 2.4, 1.2 + (i % 3) * 0.3]} rotation={[t * 2, i, t]}><octahedronGeometry args={[0.16 + (i % 3) * 0.06]} /><meshStandardMaterial color="#d9f3ff" emissive="#8fd4ff" emissiveIntensity={0.6} flatShading /></mesh>)}</>;
};
const SceneCalm: React.FC<SP> = ({t, face}) => <><Studio t={t} /><Hero face={face} t={t} pose={{armL: REST.armL, armR: {sh: [-0.5, 0, -0.5], el: -1.0}}} headRot={[0, 0.1 + Math.sin(t) * 0.05, 0]} /></>;
const SceneMouth: React.FC<SP> = ({t, u, face}) => {
  const cold = ramp(t, 21.6, 22.4), clamp = ramp(t, 22.7, 23.0) * (1 - ramp(t, 24.1, 24.2));
  const snap = ramp(t, 24.2, 24.5);
  let r = 0.17; if (t > 22.7 && t < 24.2) r = 0.17 - 0.11 * clamp; else if (t >= 24.2) r = 0.06 + (0.17 - 0.06) * 0 + 0.3 * snap + Math.max(0, Math.sin((t - 24.5) * 14)) * 0.03 * (1 - ramp(t, 24.5, 25.4));
  const col = t < 22.7 ? '#d83a3a' : t < 24.2 ? '#7a8fe0' : '#ff3a3a';
  const roof = (th: number): V3[] => Array.from({length: 7}, (_, i) => [3.15 * Math.sin(th + Math.sin(i * 1.3) * 0.05), 3.15 * Math.cos(th + Math.sin(i * 1.3) * 0.05) - 0.0, 4 - i * 2.2]);
  return <>
    <color attach="background" args={['#c8606c']} /><fog attach="fog" args={['#c8606c', 6, 16]} /><ambientLight intensity={1.0} color={cold > 0 ? '#9fb8ff' : '#ffd0d0'} /><pointLight position={[0, 1, 2]} intensity={120} color={cold > 0.5 ? '#9fd0ff' : '#ffe0c0'} distance={30} />
    <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 0, -4]}><cylinderGeometry args={[3.4, 3.4, 16, 14, 1, true]} /><meshStandardMaterial color="#e48e92" side={THREE.BackSide} flatShading /></mesh>
    <mesh position={[0, -2.6, -2]} scale={[2.6, 1.0, 5]}><icosahedronGeometry args={[1, 1]} /><meshStandardMaterial color="#ee7c8e" flatShading /></mesh>
    {[-0.42, 0, 0.42].map((th, i) => <Tube key={i} pts={roof(th)} r={r} color={col} emissive={col} ei={0.35} />)}
    {Array.from({length: 22}, (_, i) => { const ph = ((t * 0.9 + i * 0.37) % 4); return cold > 0 && cold < 1.01 && t < 24 ? <mesh key={i} position={[Math.sin(i * 3.1) * 2.5, 2.6 - ph * 0.9, 3 - (i % 7) * 1.1]} rotation={[t, i, 0]}><octahedronGeometry args={[0.1]} /><meshBasicMaterial color="#e8f6ff" /></mesh> : null; })}
  </>;
};
const nervePts: V3[] = [[0.85, -0.45, 0.0], [0.45, -0.3, 0.05], [0.1, 0.0, 0.08], [0.2, 0.45, 0.06], [0.72, 0.74, 0.0]];
const SceneNerve: React.FC<SP> = ({t, u, face}) => {
  const curve = useMemo(() => new THREE.CatmullRomCurve3(nervePts.map((p) => new THREE.Vector3(...p))), []);
  const send = ramp(t, 26.4, 28.0);
  return <><Studio t={t} a="#1b8f7a" b="#07302c" />
    <Hero face={{...face, open: 0, smile: -0.2, lid: 0.1}} t={t} ghost={0.3} showBody={false} headRot={[0, Math.PI / 2, 0]} />
    <Tube pts={nervePts} r={0.05} color="#ffe24a" emissive="#ffd23f" ei={1.4} />
    {[0, 1, 2].map((i) => { const p = curve.getPoint(((t * 0.55 + i / 3) % 1)); return t > 26.2 ? <mesh key={i} position={[p.x, p.y, p.z]}><icosahedronGeometry args={[0.13, 1]} /><meshBasicMaterial color="#fff6a8" /></mesh> : null; })}
    <mesh position={[0.9, -0.45, 0]}><icosahedronGeometry args={[0.12, 1]} /><meshBasicMaterial color="#ff5a6a" /></mesh>
    <mesh position={[0.78, 0.76, 0]} scale={1 + (t > 30.4 ? Math.sin((t - 30.4) * 12) * 0.2 : 0)}><icosahedronGeometry args={[0.12, 1]} /><meshBasicMaterial color="#ff5a6a" /></mesh>
  </>;
};
const SceneConfused: React.FC<SP> = ({t, face}) => {
  const pt = ramp(t, 35.2, 35.6);
  return <><Studio t={t} a="#e0405a" b="#3a0f2a" /><Hero face={face} t={t} pose={{armL: REST.armL, armR: {sh: [-2.3 * pt, -0.2, 0.3], el: -2.0 * pt}}} headRot={[0.05, Math.sin(t * 2.2) * 0.25 * (1 - pt), Math.sin(t * 1.7) * 0.12]} />
    {pt > 0.5 && <mesh position={[0, 0.85, 1.05]} scale={1 + Math.sin(t * 20) * 0.15}><octahedronGeometry args={[0.28]} /><meshBasicMaterial color="#ff2a3a" /></mesh>}</>;
};
const SceneBrain: React.FC<SP> = ({t, face}) => {
  const rad = t < 42.3 ? 0.03 : 0.03 + 0.1 * ramp(t, 42.3, 42.8);
  const art: V3[] = [[-0.55, 0.15, 0.45], [-0.25, 0.7, 0.3], [0.25, 0.72, 0.1], [0.6, 0.3, -0.1]];
  return <><Studio t={t} a="#7a3df0" b="#1a1052" />
    <Hero face={{...face, open: 0}} t={t} ghost={0.28} showBody={false} headRot={[0.1, -0.5, 0]} />
    <group position={[0, 0.2, 0]} rotation={[0.1, -0.5, 0]}>
      {[[-0.28, 0.1, 0], [0.28, 0.1, 0], [0, 0.25, -0.2], [0, -0.05, 0.25], [-0.3, -0.2, -0.1], [0.3, -0.2, -0.1]].map(([x, y, z], i) => <mesh key={i} position={[x, y, z]}><icosahedronGeometry args={[0.38, 1]} /><meshStandardMaterial color="#ff9fb8" flatShading /></mesh>)}
      <Tube pts={art} r={rad} color="#e0242e" emissive="#ff2a3a" ei={0.7} />
    </group></>;
};
const SceneFix: React.FC<SP> = ({t, face}) => <><Studio t={t} a="#ff8a3d" b="#5a1a3a" /><Hero face={face} t={t} pose={{armL: REST.armL, armR: {sh: [-0.4, 0, -0.5], el: -0.9}}} headRot={[0.05 - Math.sin(t * 6) * (t > 44.8 && t < 47.4 ? 0.0 : 0), 0, 0]} /></>;
const SceneNah: React.FC<SP> = ({t, face}) => {
  const bite = ramp(t, 50.6, 50.9);
  return <><Beach t={t} /><Hero face={face} t={t} pose={{armL: REST.armL, armR: {sh: [-1.25, 0.2, 0.15], el: -1.3}}} headRot={[0.02, -0.05, 0]} rhand={<group position={[0, -0.15, 0.1]} rotation={[0.4, 0, 0]}><Cone bitten={bite > 0.5} s={1.25} /></group>} /></>;
};
const SceneEnd: React.FC<SP> = ({t, face}) => <><Studio t={t} a="#3aa0ff" b="#0a1f5a" /><Hero face={face} t={t} shake={0.012} pose={{armL: {sh: [-2.2, 0.3, 0.3], el: -2.0}, armR: {sh: [-2.2, -0.3, 0.3], el: -2.0}}} headRot={[0.1, Math.sin(t * 3) * 0.06, 0]} /></>;

type SD = {id: string; a: number; b: number; C: React.FC<SP>; cam: (u: number, t: number) => {pos: V3; look: V3; fov: number}};
const SCENES: SD[] = [
  {id: 'beach', a: 0, b: 3.3, C: SceneBeach, cam: (u) => ({pos: [0.1, -0.6, 11.5 - u * 1.8], look: [0.3, -0.7, 0], fov: 38})},
  {id: 'scream', a: 3.3, b: 8.6, C: SceneScream, cam: (u) => ({pos: [0, 0.1, 6.3 - u * 0.12], look: [0, -0.1, 0], fov: 38})},
  {id: 'calm', a: 8.6, b: 11.7, C: SceneCalm, cam: (u) => ({pos: [0.3, -0.5, 8.6 - u * 0.4], look: [0, -0.7, 0], fov: 38})},
  {id: 'word', a: 11.7, b: 16.9, C: SceneCalm, cam: (u) => ({pos: [0, 0.0, 7.4 - u * 0.3], look: [0, -0.1, 0], fov: 36})},
  {id: 'mouth', a: 16.9, b: 25.6, C: SceneMouth, cam: (u) => ({pos: [0, 0.2, 4.2 - u * 0.12], look: [0, 2.2, -4], fov: 74})},
  {id: 'nerve', a: 25.6, b: 31.5, C: SceneNerve, cam: (u) => ({pos: [0.2, 0.1, 6.0 - u * 0.1], look: [0.2, 0, 0], fov: 42})},
  {id: 'conf', a: 31.5, b: 38.0, C: SceneConfused, cam: (u) => ({pos: [0, -0.1, 6.7 - u * 0.1], look: [0, -0.1, 0], fov: 38})},
  {id: 'brain', a: 38.0, b: 44.0, C: SceneBrain, cam: (u) => ({pos: [0, 0.2, 6.2 - u * 0.1], look: [0, 0.1, 0], fov: 42})},
  {id: 'fix', a: 44.0, b: 48.5, C: SceneFix, cam: (u) => ({pos: [0, -0.2, 5.1 - u * 0.15], look: [0, -0.28, 0], fov: 38})},
  {id: 'nah', a: 48.5, b: 51.6, C: SceneNah, cam: (u) => ({pos: [0.1, -0.6, 11.0 - u * 1.5], look: [0.3, -0.7, 0], fov: 38})},
  {id: 'end', a: 51.6, b: 58.1, C: SceneEnd, cam: (u) => ({pos: [0, 0.0, 6.3 - u * 0.1], look: [0, -0.1, 0], fov: 38})},
];

/* ───────── overlays ───────── */
const HI = new Set(['HEAD!', 'MOUTH!', 'freeze.', 'sphenopalatine', 'ganglioneuralgia.', 'vessels,', 'clamp', 'snap', 'trigeminal', 'forehead.', 'confused.', 'referred', 'pain.', '2012', 'artery', 'widens', 'tongue', 'slower.', 'Nah.', 'Ahhh!', 'Massive', 'bite.', 'AND', 'cold.']);
const chunks = (() => {
  const w = WORDS as [string, number, number][]; const out: {a: number; b: number; ws: string[]}[] = []; let cur: typeof out[number] | null = null;
  w.forEach(([t, a, b], i) => {
    if (!cur) cur = {a, b, ws: []};
    cur.ws.push(t); cur.b = b;
    const end = /[.?!,]$/.test(t) || cur.ws.length >= 3 || t.length > 11;
    if (end) { out.push(cur); cur = null; }
  });
  if (cur) out.push(cur);
  return out.map((c, i, arr) => ({...c, b: Math.max(c.b + 0.15, Math.min(arr[i + 1]?.a ?? c.b + 0.4, c.b + 0.55))}));
})();
const Caption: React.FC<{t: number}> = ({t}) => {
  const c = chunks.find((x) => t >= x.a && t < x.b);
  if (!c) return null;
  const k = Math.min(1, (t - c.a) / 0.1); const long = c.ws.some((w) => w.length > 12);
  return <div style={{position: 'absolute', left: 30, right: 30, top: 1330, textAlign: 'center', transform: `scale(${0.85 + 0.15 * k})`, fontFamily: F_, fontWeight: 900, fontSize: long ? 92 : 124, lineHeight: 1.0, textTransform: 'uppercase', letterSpacing: -1}}>
    {c.ws.map((w, i) => <span key={i} style={{color: HI.has(w) ? '#ffd426' : '#fff', WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', textShadow: '0 8px 0 #000', marginRight: 22, display: 'inline-block'}}>{w}</span>)}
  </div>;
};
type Lb = {a: number; b: number; text: string; sub?: string; x: number; y: number; c: string; rot?: number; big?: boolean};
const LABELS: Lb[] = [
  {a: 0.1, b: 3.0, text: 'WHY BRAIN FREEZE HURTS YOUR HEAD', sub: 'not your mouth', x: 540, y: 190, c: '#ff4d6d', big: true},
  {a: 9.6, b: 11.7, text: 'BRAIN FREEZE', x: 540, y: 250, c: '#4dd2ff', big: true},
  {a: 12.2, b: 16.8, text: 'SPHENOPALATINE\nGANGLIONEURALGIA', x: 540, y: 230, c: '#ffd426', big: true},
  {a: 19.7, b: 22.5, text: 'BLOOD VESSELS', x: 540, y: 230, c: '#ff6b6b'},
  {a: 22.8, b: 24.2, text: 'CLAMP', x: 540, y: 230, c: '#7aa2ff', big: true}, {a: 24.3, b: 25.6, text: 'SNAP OPEN', x: 540, y: 230, c: '#ff5a5a', big: true},
  {a: 27.0, b: 29.4, text: 'TRIGEMINAL NERVE', sub: 'pain signal', x: 540, y: 230, c: '#ffd426'},
  {a: 29.6, b: 31.5, text: 'ONE NERVE', sub: 'mouth + forehead', x: 540, y: 230, c: '#ffd426', big: true},
  {a: 36.3, b: 38.0, text: 'REFERRED PAIN', x: 540, y: 230, c: '#ff4d6d', big: true},
  {a: 40.3, b: 44.0, text: '2012 STUDY', sub: 'brain artery widens', x: 540, y: 230, c: '#ff6b6b'},
  {a: 44.9, b: 48.3, text: 'TONGUE → ROOF OF MOUTH', sub: 'warm it up', x: 540, y: 230, c: '#4dffb0'},
  {a: 51.8, b: 58.1, text: 'YOUR BRAIN-FREEZE CURE?', sub: 'comment below 👇', x: 540, y: 330, c: '#ffd426', big: true},
];
const LabelView: React.FC<{t: number}> = ({t}) => <>{LABELS.filter((l) => t >= l.a && t < l.b).map((l, i) => {
  const k = interpolate(t, [l.a, l.a + 0.18], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.back(2)) });
  return <div key={i} style={{position: 'absolute', left: 0, right: 0, top: l.y, textAlign: 'center', transform: `scale(${k}) rotate(${(l.rot ?? -2) * (1 - k * 0.5)}deg)`}}>
    <div style={{display: 'inline-block', background: l.c, color: '#10101a', fontFamily: F_, fontWeight: 900, fontSize: l.big ? 84 : 64, lineHeight: 1.04, padding: '14px 36px', borderRadius: 26, border: '7px solid #10101a', boxShadow: '0 10px 0 #10101a', whiteSpace: 'pre-line', letterSpacing: -1}}>{l.text}</div>
    {l.sub && <div style={{marginTop: 18}}><span style={{background: '#10101a', color: '#fff', fontFamily: F_, fontWeight: 800, fontSize: 44, padding: '8px 26px', borderRadius: 18}}>{l.sub}</span></div>}
  </div>;
})}</>;

export const BrainFreeze: React.FC = () => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig(); const t = f / FPS;
  const sc = SCENES.find((s) => t >= s.a && t < s.b) ?? SCENES[SCENES.length - 1];
  const u = t - sc.a; const face = faceAt(t); const cam = sc.cam(u, t);
  const punch = Math.max(0, 1 - u / 0.14); // quick zoom punch at each cut
  const flash = t > 3.1 && t < 3.4 ? 1 - (t - 3.1) / 0.3 : 0;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${1 + punch * 0.07})`}}>
        <ThreeCanvas width={width} height={height} shadows={false} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
          <Toon thick={0.0034}>
            <CamRig t={t} pos={cam.pos} look={cam.look} fov={cam.fov} roll={sc.id === 'scream' ? Math.sin(t * 40) * 0.012 : 0}><group /></CamRig>
            <sc.C t={t} u={u} face={face} />
          </Toon>
        </ThreeCanvas>
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.5) 100%)'}} />
      {flash > 0 && <AbsoluteFill style={{background: '#fff', opacity: flash * 0.9}} />}
      <LabelView t={t} />
      <Caption t={t} />
    </AbsoluteFill>
  );
};
