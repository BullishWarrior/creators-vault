// Jewel mystery — Day 1 "The empty velvet box". Ink/hatch 3D (Char2 rig) + 2D comic panels.
// Timeline is driven by the recorded performance (timeline.json, built by audio/make_jewel.py).
import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {CamRig, V3} from '../det/util';
import {Toon} from '../hated/Toon';
import {NEUTRAL, Face, Pose, REST} from '../bf/Char';
import {Hero2, MatCtx, Look2} from '../bf/Char2';
import {Ink, MaskU} from '../lol/Ink';
import TL from './timeline.json';

export const JEWEL_LEN = 70.0;
const FONT = 'Liberation Sans, DejaVu Sans, Helvetica, Arial, sans-serif';
const INK = '#16110e';
const INDIGO = '#1f1a4d';
const CREAM = '#efe4c8';
const cl = (x: number) => Math.max(0, Math.min(1, x));
const ss = (x: number) => { const k = cl(x); return k * k * (3 - 2 * k); };
const rp = (t: number, a: number, b: number) => ss((t - a) / (b - a));
const L = (a: number, b: number, k: number) => a + (b - a) * k;
const back = (k: number) => Easing.out(Easing.back(2.2))(cl(k));
const I: React.FC<{c: string; ds?: boolean}> = ({c, ds}) => <Ink c={c} ds={ds} />;
const inkMat = (c: string, ds?: boolean, x?: {stripe?: string; stub?: string}) => <Ink c={c} ds={ds} stripe={x?.stripe} stub={x?.stub} />;

// ---------- performance ----------
type W = {s: string; w: string; a: number; b: number};
const WORDS = (TL as {words: W[]}).words;
const speaking = (t: number, s: string) => WORDS.some((w) => w.s === s && t >= w.a - 0.03 && t <= w.b + 0.02);
const lip = (t: number, s: string) => (speaking(t, s) ? 0.22 + 0.3 * Math.abs(Math.sin(t * 15)) : 0);
const line = (s: string, a: number, b: number) => WORDS.filter((w) => w.s === s && w.a >= a && w.a < b);

// ---------- textures ----------
const useTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => useMemo(() => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8; return tx;
}, []); // eslint-disable-line
const drawD = (g: CanvasRenderingContext2D) => {
  g.lineJoin = 'round'; g.font = `900 200px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineWidth = 26; g.strokeStyle = INK; g.strokeText('D', 128, 138); g.fillStyle = '#f2c23a'; g.fillText('D', 128, 138);
};
const DBadge: React.FC<{p: V3; s?: number; r?: V3}> = ({p, s = 0.34, r = [-0.12, 0, 0]}) => {
  const tex = useTex(256, 256, drawD);
  return <mesh position={p} rotation={r}><planeGeometry args={[s, s]} /><meshBasicMaterial map={tex} transparent depthWrite={false} /></mesh>;
};

// ---------- cast ----------
const Snow: React.FC = () => <>{[-0.5, -0.25, 0, 0.25, 0.5].map((x, i) => <mesh key={i} position={[x, -2.4, 0.535 * Math.sqrt(Math.max(0, 1 - (x / 0.86) ** 2)) + 0.01]}><icosahedronGeometry args={[0.045, 0]} /><meshBasicMaterial color="#f6efe2" /></mesh>)}</>;
const DENNIS: Look2 = {skin: '#e2a888', skinD: '#c4866a', hair: '#5a3f2c', temple: '#b3ada4', shirt: '#3a3c42', shirt2: '#7d1f2c', pants: '#25272e', lips: '#a85f57', top: 'open', hairStyle: 'balding', nose: 1.4, noseLen: 1.35, stubble: '#6f675f', bags: true, lines: true, browT: 1.9, iris: '#7d6a35', bulk: 1.16, noBlush: true,
  chest: <><DBadge p={[0, -1.85, 0.585]} s={0.4} /><Snow /></>};
const P: V3 = [0, 0.3, 0]; // Dennis' head origin in world space (both sets)

const tired = (t: number, o: Partial<Face> = {}): Face => ({...NEUTRAL, smile: -0.15, lid: 0.42 + ((t % 3.3) < 0.11 ? 0.55 : 0), wide: 0.35, brow: 0.35, browR: 0.5, tilt: -0.25, bulge: 0.8, pupil: 0.62, ...o});

const Dennis: React.FC<{t: number; face: Face; pose?: Pose; headRot?: V3; mask?: number; hairK?: number; pos?: V3; children?: React.ReactNode}> = ({t, face, pose = REST, headRot = [0, 0, 0], mask, hairK = 1, pos = P, children}) => {
  // mask: undefined = no mask; otherwise world-space y of the mask's lower edge (knit covers everything above it)
  const look = useMemo(() => ({...DENNIS, hairK}), [hairK]);
  const e = new THREE.Euler(...headRot);
  const eye = (x: number) => new THREE.Vector3(x, 0.2, 0.8).applyEuler(e).add(new THREE.Vector3(...pos));
  const e1 = eye(-0.36), e2 = eye(0.36);
  const mu: MaskU | undefined = mask === undefined ? undefined : {y: mask, headC: [pos[0], pos[1], pos[2]], headR: [1.28, 1.42, 1.7], eyes: [e1.x, e1.y, e2.x, e2.y], eyeR: [0.27, 0.23]};
  const mat = useMemo(() => (c: string, ds?: boolean, x?: {stripe?: string; stub?: string}) => <Ink c={c} ds={ds} stripe={x?.stripe} stub={mu ? undefined : x?.stub} mask={mu} />, [mu?.y, e1.x, e1.y, e2.x]); // eslint-disable-line
  return (
    <MatCtx.Provider value={mat}>
      <group position={pos}><Hero2 face={face} look={look} pose={pose} t={t} headRot={headRot} />{children}</group>
    </MatCtx.Provider>
  );
};

const Parrot: React.FC<{t: number; p: V3; s?: number; r?: V3; talk?: number; look?: number}> = ({t, p, s = 1, r = [0, 0, 0], talk = 0, look = 0}) => {
  const G = '#3fae4b', GD = '#2f8a3b';
  const bl = (t % 2.7) < 0.1 ? 0.15 : 1;
  return (
    <group position={p} scale={s} rotation={r}>
      <mesh scale={[0.78, 1.05, 0.78]}><sphereGeometry args={[0.5, 28, 20]} /><I c={G} /></mesh>
      {/* tiny matching jumper */}
      <mesh scale={[0.83, 1.07, 0.83]}><sphereGeometry args={[0.5, 28, 20, 0, Math.PI * 2, 1.05, 1.35]} /><I c="#7d1f2c" ds /></mesh>
      <mesh position={[0, 0.27, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.36, 0.05, 8, 24]} /><I c="#5f1520" /></mesh>
      <DBadge p={[0, -0.04, 0.43]} s={0.3} r={[0, 0, 0]} />
      {[-0.22, 0, 0.22].map((x, i) => <mesh key={i} position={[x, -0.33, 0.37 - Math.abs(x) * 0.4]}><icosahedronGeometry args={[0.035, 0]} /><meshBasicMaterial color="#f6efe2" /></mesh>)}
      {[-1, 1].map((k) => <mesh key={k} position={[k * 0.38, 0.02, -0.05]} rotation={[0.2, 0, k * 0.25]} scale={[0.32, 0.85, 0.6]}><sphereGeometry args={[0.45, 18, 14]} /><I c={GD} /></mesh>)}
      <group position={[0, 0.72, 0.02]} rotation={[0, look * 0.6, 0]}>
        <mesh><sphereGeometry args={[0.36, 28, 20]} /><I c={G} /></mesh>
        {[-0.12, 0, 0.12].map((x, i) => <mesh key={i} position={[x, 0.36, -0.06]} rotation={[-0.4, 0, x * 2.5]}><capsuleGeometry args={[0.05, 0.22, 4, 8]} /><I c="#e8443a" /></mesh>)}
        {[-1, 1].map((k) => <group key={k} position={[k * 0.17, 0.08, 0.27]}>
          <mesh scale={[1, bl, 1]}><sphereGeometry args={[0.12, 18, 14]} /><I c="#fbfbf8" /></mesh>
          <mesh position={[look * 0.03, 0, 0.1]} scale={[1, bl, 1]}><sphereGeometry args={[0.055, 12, 10]} /><meshBasicMaterial color="#0c0806" /></mesh>
        </group>)}
        {/* hooked beak: upper + hinged lower */}
        <mesh position={[0, -0.05, 0.36]} rotation={[1.9, 0, 0]}><coneGeometry args={[0.13, 0.3, 16]} /><I c="#f2b33d" /></mesh>
        <group position={[0, -0.12, 0.28]} rotation={[0.35 * talk, 0, 0]}><mesh position={[0, -0.03, 0.06]} scale={[0.8, 0.5, 1]}><sphereGeometry args={[0.1, 14, 10]} /><I c="#d99a2c" /></mesh></group>
      </group>
      <mesh position={[0, -0.6, -0.32]} rotation={[0.5, 0, 0]}><capsuleGeometry args={[0.08, 0.5, 4, 10]} /><I c="#3a7bd5" /></mesh>
    </group>
  );
};

// ---------- props & sets ----------
const Box: React.FC<{p: V3; s: V3; c: string; r?: V3}> = ({p, s, c, r = [0, 0, 0]}) => <mesh position={p} rotation={r}><boxGeometry args={s} /><I c={c} /></mesh>;
const GEMS: {c: string; p: V3}[] = [
  {c: '#3ad1ff', p: [-0.5, 0, -0.15]}, {c: '#45e08a', p: [-0.25, 0, 0.12]}, {c: '#ffd23a', p: [0.0, 0, -0.1]}, {c: '#c070ff', p: [0.25, 0, 0.1]}, {c: '#ffffff', p: [-0.05, 0, 0.2]},
  {c: '#3ad1ff', p: [0.48, 0, -0.12]}, {c: '#ffd23a', p: [-0.42, 0, 0.18]}, {c: '#45e08a', p: [0.18, 0, -0.22]},
];
const RUBY: V3 = [0.35, 0.02, 0.18]; // in tray space
const Gem: React.FC<{c: string; s?: number}> = ({c, s = 0.11}) => <mesh><octahedronGeometry args={[s, 0]} /><I c={c} /></mesh>;
const Tray: React.FC<{p: V3; r?: V3; children?: React.ReactNode}> = ({p, r = [0, 0, 0], children}) => (
  <group position={p} rotation={r}>
    <Box p={[0, -0.05, 0]} s={[1.5, 0.08, 0.8]} c="#e6c14a" />
    {[-1, 1].map((k) => <Box key={k} p={[0, 0.02, k * 0.4]} s={[1.5, 0.12, 0.05]} c="#c9a237" />)}
    {[-1, 1].map((k) => <Box key={k} p={[k * 0.75, 0.02, 0]} s={[0.05, 0.12, 0.8]} c="#c9a237" />)}
    <Box p={[0, -0.005, 0]} s={[1.38, 0.02, 0.7]} c="#7b1c3a" />
    {children}
  </group>
);
const TRAY: V3 = [0.15, -2.37, 1.45];
const Lamp: React.FC<{p: V3}> = ({p}) => (
  <group position={p}><mesh position={[0, 1.4, 0]}><cylinderGeometry args={[0.05, 0.05, 2.8, 8]} /><I c="#3a3530" /></mesh><mesh position={[0, 2.9, 0]}><cylinderGeometry args={[0.45, 0.7, 0.8, 24, 1, true]} /><I c="#fff1c2" ds /></mesh><mesh position={[0, 0.03, 0]}><cylinderGeometry args={[0.45, 0.5, 0.08, 20]} /><I c="#3a3530" /></mesh></group>
);
const Room: React.FC<{t: number; trayFull?: number; maskOnTable?: boolean}> = ({t, maskOnTable}) => (
  <group>
    <Sky c="#f2deac" />
    <Box p={[0, 1, -5]} s={[30, 14, 0.3]} c="#f4dfa8" />
    {[-6, -3, 0, 3, 6].map((x) => <Box key={x} p={[x, 1, -4.8]} s={[0.5, 14, 0.05]} c="#ead09a" />)}
    <Box p={[0, -4.45, 0]} s={[30, 0.3, 14]} c="#b3784e" />
    <Box p={[0, -4.25, -4.75]} s={[30, 0.4, 0.2]} c="#f6efe2" />
    {/* old blue sofa, blue clock, blue vase — all on screen from the start */}
    <group position={[-4.3, -3.6, -3.6]}>
      <Box p={[0, 0.2, 0]} s={[3.8, 0.9, 1.4]} c="#5c7fb8" /><Box p={[0, 1.0, -0.55]} s={[3.8, 1.3, 0.35]} c="#5277b0" />
      {[-1, 1].map((k) => <Box key={k} p={[k * 1.95, 0.55, 0]} s={[0.4, 1.3, 1.4]} c="#4a6ca3" />)}
      <Box p={[0.7, 0.72, 0.1]} s={[0.7, 0.12, 0.6]} c="#3f5f91" r={[0, 0.2, 0.05]} />
    </group>
    <group position={[3.6, 1.9, -4.75]}><mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.6, 0.6, 0.15, 32]} /><I c="#4f8fd8" /></mesh><mesh position={[0, 0, 0.09]}><circleGeometry args={[0.47, 32]} /><meshBasicMaterial color="#fbf6ea" /></mesh>
      <mesh position={[0, 0.15, 0.1]}><boxGeometry args={[0.05, 0.32, 0.02]} /><meshBasicMaterial color={INK} /></mesh><mesh position={[0.1, 0, 0.1]} rotation={[0, 0, -1.2]}><boxGeometry args={[0.05, 0.24, 0.02]} /><meshBasicMaterial color={INK} /></mesh></group>
    <Box p={[4.4, -3.0, -4.2]} s={[2.4, 2.6, 0.9]} c="#8a5a36" />
    <group position={[4.0, -1.35, -4.1]}><mesh scale={[1, 1.3, 1]}><sphereGeometry args={[0.35, 24, 16]} /><I c="#3f78c9" /></mesh><mesh position={[0, 0.5, 0]}><cylinderGeometry args={[0.13, 0.18, 0.4, 16]} /><I c="#3f78c9" /></mesh></group>
    <Lamp p={[-1.4, -4.3, -4.3]} />
    <Box p={[0.6, 2.6, -4.8]} s={[1.8, 1.3, 0.1]} c="#7a5236" /><Box p={[0.6, 2.6, -4.74]} s={[1.5, 1.0, 0.05]} c="#9fd0e6" />
    {/* the table */}
    <Box p={[0, -2.52, 1.4]} s={[6.4, 0.16, 1.9]} c="#9a6a40" />
    <Box p={[0, -3.45, 2.3]} s={[6.2, 1.7, 0.1]} c="#7f5532" />
    {maskOnTable && <group position={[-1.55, -2.36, 1.55]} rotation={[0, 0.4, 0]}><mesh scale={[0.75, 0.22, 0.55]}><sphereGeometry args={[0.6, 24, 14]} /><I c="#1d1d22" /></mesh>
      {[-1, 1].map((k) => <mesh key={k} position={[k * 0.15, 0.13, 0.12]} rotation={[-Math.PI / 2, 0, 0]}><ringGeometry args={[0.05, 0.08, 16]} /><meshBasicMaterial color="#4a4a52" /></mesh>)}</group>}
    <ambientLight intensity={0.6} />
  </group>
);
const Sky: React.FC<{c: string}> = ({c}) => <mesh><sphereGeometry args={[80, 24, 16]} /><meshBasicMaterial color={c} side={THREE.BackSide} transparent opacity={1} /></mesh>;
const Challenge: React.FC = () => (
  <group>
    <Sky c={INDIGO} />
    {[...Array(14)].map((_, i) => <mesh key={i} position={[Math.sin(i * 2.1) * 9, 2 + Math.cos(i * 1.3) * 5, -12]}><circleGeometry args={[0.08 + (i % 3) * 0.04, 8]} /><meshBasicMaterial color="#8e86e8" /></mesh>)}
    <mesh position={[0, -4.5, -1]}><cylinderGeometry args={[9, 9, 0.3, 64]} /><I c="#2c2668" /></mesh>
    <mesh position={[0, -4.33, 0]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[3.4, 48]} /><meshBasicMaterial color="#4a43a0" /></mesh>
    <mesh position={[0, 4.5, 0]}><coneGeometry args={[3.6, 9, 40, 1, true]} /><meshBasicMaterial color="#fff6c8" transparent opacity={0.07} side={THREE.DoubleSide} depthWrite={false} /></mesh>
  </group>
);

// the talking safe: dial splits into a jaw, eyes grow
const SAFE_P: V3 = [3.15, -3.0, 0.5];
const Safe: React.FC<{t: number; p?: V3; mouth?: number; talk?: number; eyes?: number; wob?: number; grin?: number}> = ({t, p = SAFE_P, mouth = 0, talk = 0, eyes = 0, wob = 0, grin = 0}) => {
  const open = mouth * (0.12 + talk * 0.25);
  const spin = mouth * 4 + wob * Math.sin(t * 60) * 0.15;
  return (
    <group position={p} rotation={[0, -0.35, 0]}>
      <Box p={[0, 0, 0]} s={[2.0, 2.4, 1.8]} c="#6f8a8c" />
      <Box p={[0, 0, 0.92]} s={[1.7, 2.1, 0.06]} c="#7f9a9b" />
      {[-0.7, 0.7].map((y) => <Box key={y} p={[-0.98, y, 0.9]} s={[0.12, 0.35, 0.12]} c="#4c6163" />)}
      <Box p={[0, -1.32, 0]} s={[2.1, 0.25, 1.9]} c="#4c6163" />
      {/* handle */}
      <group position={[0.55, -0.55, 1.0]} rotation={[0, 0, t * 0.0]}>{[0, 1, 2].map((k) => <mesh key={k} rotation={[0, 0, (k * Math.PI) / 3]}><capsuleGeometry args={[0.04, 0.42, 4, 8]} /><I c="#c9d3d0" /></mesh>)}</group>
      {/* dial → mouth */}
      <group position={[0, 0.15, 1.0]}>
        {mouth > 0 && <mesh position={[0, 0, -0.02]} scale={[0.5 + grin * 0.15, 0.06 + open * 1.6 + grin * 0.08, 1]}><circleGeometry args={[1, 32]} /><meshBasicMaterial color="#2a0b12" /></mesh>}
        {mouth > 0 && <mesh position={[0, 0.02 + open * 0.75, 0.0]} scale={[0.36, 0.06, 1]}><planeGeometry args={[1, 1]} /><meshBasicMaterial color="#fbf8f2" /></mesh>}
        {[0, 1].map((k) => <group key={k} position={[0, (k ? -1 : 1) * open * 0.8, 0]} rotation={[Math.PI / 2, (k ? Math.PI : 0) + spin, 0]}>
          <mesh><cylinderGeometry args={[0.42, 0.42, 0.14, 32, 1, false, 0, Math.PI]} /><I c="#d9dcd4" /></mesh>
          {[0.3, 0.9, 1.5, 2.1, 2.7].map((a) => <mesh key={a} position={[Math.cos(a) * 0.33, 0.08, Math.sin(a) * 0.33]} rotation={[0, -a, 0]}><boxGeometry args={[0.1, 0.02, 0.025]} /><meshBasicMaterial color={INK} /></mesh>)}
        </group>)}
        <mesh position={[0, 0, 0.09]}><cylinderGeometry args={[0.08, 0.08, 0.06, 16]} /><I c="#9aa29b" /></mesh>
      </group>
      {eyes > 0 && [-1, 1].map((k) => <group key={k} position={[k * 0.42, 0.78, 0.96]} scale={eyes}>
        <mesh scale={[1, 1.15, 0.6]}><sphereGeometry args={[0.24, 24, 18]} /><I c="#fbfbf8" /></mesh>
        <mesh position={[-0.04 - k * 0.0, -0.03, 0.15]}><sphereGeometry args={[0.1, 16, 12]} /><meshBasicMaterial color="#0c0806" /></mesh>
        <mesh position={[0, 0.31, 0.05]} rotation={[0, 0, k * -0.25 * grin]}><boxGeometry args={[0.36, 0.07, 0.05]} /><I c="#2c3a3b" /></mesh>
      </group>)}
    </group>
  );
};

// ---------- 2D bits ----------
const Bubble: React.FC<{x: number; y: number; text: React.ReactNode; k: number; tail?: [number, number]; w?: number; fs?: number; shout?: boolean}> = ({x, y, text, k, tail = [0, 120], w = 640, fs = 64, shout}) => {
  if (k <= 0) return null;
  return (
    <div style={{position: 'absolute', left: x - w / 2, top: y, width: w, transform: `scale(${0.6 + 0.4 * back(k)})`, transformOrigin: `${w / 2 + tail[0]}px ${tail[1] + 60}px`}}>
      <svg width={w} height={260} style={{position: 'absolute', left: 0, top: 40, overflow: 'visible'}}>
        <path d={`M${w / 2 - 50} 60 L${w / 2 + tail[0]} ${tail[1] + 60} L${w / 2 + 40} 60 Z`} fill="#fff" stroke={INK} strokeWidth="8" strokeLinejoin="round" />
      </svg>
      <div style={{position: 'relative', background: '#fff', border: `8px solid ${INK}`, borderRadius: shout ? 18 : 60, padding: '26px 34px', fontFamily: FONT, fontWeight: 900, fontSize: fs, color: INK, textAlign: 'center', lineHeight: 1.08, boxShadow: `0 8px 0 ${INK}`}}>{text}</div>
    </div>
  );
};
const SAID = (s: string, a: number, b: number, t: number, up = false) => <>{line(s, a, b).map((w, i) => <span key={i} style={{opacity: t >= w.a - 0.05 ? 1 : 0.12}}>{(up ? w.w.toUpperCase() : w.w) + ' '}</span>)}</>;

type Slot = {w: string; at: number};
const ANSWER_SLOTS: Record<number, Slot> = {1: {w: 'UNDER', at: 30.38}, 2: {w: 'THE', at: 41.18}, 4: {w: 'BLUE', at: 51.83}};
const Tiles: React.FC<{t: number; y: number; s?: number; hiAt?: number[]}> = ({t, y, s = 1, hiAt = []}) => (
  <g transform={`translate(540 ${y}) scale(${s})`}>
    {[1, 2, 3, 4, 5].map((n, i) => {
      const slot = ANSWER_SLOTS[n]; const got = slot && t >= slot.at; const k = slot ? cl((t - slot.at) / 0.25) : 0;
      const hi = hiAt[i] !== undefined && t >= hiAt[i] && t < hiAt[i] + 0.55 ? 1 : 0;
      const x = (i - 2) * 196; const lift = hi ? -18 : 0;
      return (
        <g key={n} transform={`translate(${x} ${lift}) scale(${got ? 1 + 0.25 * Math.sin(k * Math.PI) : 1})`}>
          <rect x={-88} y={-70} width={176} height={140} rx={16} fill={got ? '#fffaf0' : '#2c2668'} stroke={INK} strokeWidth="8" />
          <rect x={-88} y={-70} width={176} height={140} rx={16} fill="none" stroke={hi ? '#ffd23a' : 'none'} strokeWidth="10" />
          {got ? <text y={20} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={slot.w.length > 4 ? 46 : 58} fill={INK}>{slot.w}</text>
            : <text y={26} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={70} fill="#6d65c9">?</text>}
          <circle cx={0} cy={-70} r={13} fill="#e8443a" stroke={INK} strokeWidth="5" />
          <text y={108} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={28} fill={got ? INK : '#cfc9ff'} opacity={0.75}>{n}</text>
          {got && k < 1 && <circle r={110 + 80 * k} fill="none" stroke="#ffd23a" strokeWidth={14 * (1 - k)} />}
        </g>
      );
    })}
  </g>
);
const Paper: React.FC<{c: string; children: React.ReactNode}> = ({c, children}) => (
  <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
    <defs><pattern id="hatch" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(40)"><line x1="0" y1="0" x2="0" y2="16" stroke={INK} strokeWidth="3" /></pattern>
      <filter id="grain"><feTurbulence baseFrequency="0.9" numOctaves="2" seed="4" /><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.08 0" /></filter></defs>
    <rect width={1080} height={1920} fill={c} />
    {children}
    <rect width={1080} height={1920} filter="url(#grain)" />
  </svg>
);
const Board: React.FC<{t: number}> = ({t}) => {
  const hi = [52.63, 53.71, 54.33, 55.3, 56.38];
  const two = rp(t, 57.15, 57.35);
  return (<Paper c={CREAM}>
    {[...Array(9)].map((_, i) => <line key={i} x1={0} y1={260 + i * 190} x2={1080} y2={250 + i * 190} stroke="#d9cba6" strokeWidth="3" />)}
    <g transform="translate(540 430) rotate(-3)"><rect x={-300} y={-70} width={600} height={140} fill="#fffaf0" stroke={INK} strokeWidth="7" /><text y={20} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={44} fill={INK}>WHERE ARE THE JEWELS?</text><circle cx={-260} cy={-60} r={14} fill="#e8443a" stroke={INK} strokeWidth="5" /><circle cx={260} cy={-60} r={14} fill="#e8443a" stroke={INK} strokeWidth="5" /></g>
    <Tiles t={t} y={820} hiAt={t > 52.5 ? hi : []} />
    {two > 0 && <g transform={`translate(540 1060) scale(${back(two)})`}><path d="M-300 0 Q-150 60 0 0 T300 0" fill="none" stroke="#e8443a" strokeWidth="10" strokeDasharray="20 14" /><g transform="translate(-196 -110)"><circle r={115} fill="none" stroke="#e8443a" strokeWidth="9" /></g><g transform="translate(196 -110)"><circle r={115} fill="none" stroke="#e8443a" strokeWidth="9" /></g></g>}
  </Paper>);
};
const Diagram: React.FC<{t: number}> = ({t}) => {
  const lie = rp(t, 17.35, 17.6), fly = rp(t, 17.9, 18.4), chomp = t > 18.4 && t < 18.9 ? Math.abs(Math.sin((t - 18.4) * 18)) : 0, out = rp(t, 19.05, 19.5);
  const bx = L(250, 560, fly), by = L(520, 640, fly) - Math.sin(fly * Math.PI) * 120;
  return (<Paper c={INDIGO}>
    {/* suspect icon */}
    <g transform="translate(220 760)"><circle r={130} fill="#e2a888" stroke={INK} strokeWidth="9" /><path d="M-130 -20 Q-120 -150 0 -140 Q120 -150 130 -20 Q90 -95 0 -100 Q-90 -95 -130 -20 Z" fill="#5a3f2c" stroke={INK} strokeWidth="7" /><ellipse cx={0} cy={25} rx={34} ry={56} fill="#e8a080" stroke={INK} strokeWidth="7" /><circle cx={-50} cy={-25} r={14} fill={INK} /><circle cx={50} cy={-25} r={14} fill={INK} /><path d="M-80 -60 L-20 -50 M20 -50 L80 -60" stroke={INK} strokeWidth="14" strokeLinecap="round" /><path d="M-40 92 Q0 80 40 92" stroke={INK} strokeWidth="8" fill="none" /></g>
    {lie > 0 && out < 1 && <g transform={`translate(${bx} ${by}) scale(${(1 - fly * 0.6) * back(lie)})`}><path d="M-110 -60 H110 Q130 -60 130 -40 V40 Q130 60 110 60 H-20 L-60 100 L-50 60 H-110 Q-130 60 -130 40 V-40 Q-130 -60 -110 -60 Z" fill="#fff" stroke={INK} strokeWidth="8" /><path d="M-90 -15 Q-60 -35 -30 -15 T30 -15 T90 -15 M-90 20 Q-60 0 -30 20 T30 20" fill="none" stroke={INK} strokeWidth="7" strokeLinecap="round" /></g>}
    {/* safe icon */}
    <g transform="translate(660 760)"><rect x={-150} y={-170} width={300} height={340} rx={20} fill="#6f8a8c" stroke={INK} strokeWidth="9" /><rect x={-120} y={-140} width={240} height={280} rx={10} fill="#7f9a9b" stroke={INK} strokeWidth="6" />
      <ellipse cx={0} cy={10} rx={70} ry={8 + chomp * 40} fill="#2a0b12" stroke={INK} strokeWidth="6" /><circle cx={-45} cy={-80} r={24} fill="#fff" stroke={INK} strokeWidth="5" /><circle cx={45} cy={-80} r={24} fill="#fff" stroke={INK} strokeWidth="5" /><circle cx={-40} cy={-78} r={10} fill={INK} /><circle cx={50} cy={-78} r={10} fill={INK} /></g>
    <path d="M350 700 Q450 600 530 700" fill="none" stroke="#ffd23a" strokeWidth="9" strokeDasharray="20 16" opacity={0.6} />
    {/* the earned tile pops out of the safe */}
    {out > 0 && <g transform={`translate(${L(660, 344, out)} ${L(770, 1150, out)}) rotate(${(1 - out) * 300}) scale(${0.5 + out * 0.5})`}><rect x={-88} y={-70} width={176} height={140} rx={16} fill="#ffd23a" stroke={INK} strokeWidth="8" /><text y={26} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={70} fill={INK}>★</text></g>}
    {t > 16.45 && <g opacity={rp(t, 16.45, 16.7)}><Tiles t={0} y={1150} s={0.92} /></g>}
  </Paper>);
};
const BlackEyes: React.FC<{t: number}> = ({t}) => {
  const bl = [38.7, 39.3, 40.9].some((b) => t > b && t < b + 0.12) ? 0.1 : 1;
  const lk = Math.sin(t * 3) * 6;
  return (<svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0}}>
    <rect width={1080} height={1920} fill="#050408" />
    {[-1, 1].map((k) => <g key={k} transform={`translate(${540 + k * 95} 860) scale(1 ${bl})`}><ellipse rx={62} ry={70} fill="#f4f1e6" /><circle cx={lk} cy={6} r={28} fill="#050408" /><circle cx={lk + 10} cy={-6} r={9} fill="#fff" /></g>)}
  </svg>);
};
const Initials: React.FC<{t: number}> = ({t}) => {
  const a = rp(t, 50.0, 50.25), b = rp(t, 50.35, 50.6);
  const D = (x: number, k: number, c: string, lab: string) => <g transform={`translate(${x} 820) scale(${back(k)})`}><circle r={230} fill={c} stroke={INK} strokeWidth="10" />
    {[...Array(7)].map((_, i) => <circle key={i} cx={-150 + i * 50} cy={150} r={12} fill="#f6efe2" />)}
    <text y={75} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={230} fill="#f2c23a" stroke={INK} strokeWidth={14} paintOrder="stroke">D</text>
    <g transform="translate(0 -290)">{lab === 'p' ? <g><ellipse cx={0} cy={0} rx={40} ry={34} fill="#3fae4b" stroke={INK} strokeWidth="6" /><path d="M30 -5 Q60 5 35 25 Z" fill="#f2b33d" stroke={INK} strokeWidth="5" /><circle cx={10} cy={-8} r={7} fill={INK} /></g>
      : <g><circle r={40} fill="#e2a888" stroke={INK} strokeWidth="6" /><ellipse cx={0} cy={10} rx={11} ry={20} fill="#e8a080" stroke={INK} strokeWidth="5" /><path d="M-40 -5 Q-35 -50 0 -45 Q35 -50 40 -5 Q25 -30 0 -30 Q-25 -30 -40 -5" fill="#5a3f2c" stroke={INK} strokeWidth="5" /></g>}</g>
  </g>;
  return (<Paper c="#7d1f2c">
    {[...Array(14)].map((_, i) => <path key={i} d={`M${(i * 160) % 1080} ${180 + Math.floor(i / 7) * 1400} l20 -40 l20 40 z`} fill="#f6efe2" opacity={0.25} />)}
    {D(290, a, '#7d1f2c', 'd')}{D(790, b, '#7d1f2c', 'p')}
    {b > 0.9 && <text x={540} y={845} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={140} fill="#fff" stroke={INK} strokeWidth={12} paintOrder="stroke">=</text>}
  </Paper>);
};
const BlueThings: React.FC<{t: number}> = ({t}) => {
  const k = [rp(t, 60.3, 60.5), rp(t, 60.55, 60.75), rp(t, 60.8, 61.0)];
  const panel = (i: number, art: React.ReactNode) => <g transform={`translate(${200 + i * 340} 760) rotate(${[-4, 2, -2][i]}) scale(${back(k[i])})`}>
    <rect x={-155} y={-230} width={310} height={460} fill="#fffaf0" stroke={INK} strokeWidth="9" /><rect x={-130} y={-205} width={260} height={330} fill="#f4dfa8" stroke={INK} strokeWidth="5" />{art}
    <text y={195} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={84} fill="#e8443a">?</text></g>;
  return (<Paper c={CREAM}>
    {panel(0, <g transform="translate(0 -40)"><circle r={95} fill="#4f8fd8" stroke={INK} strokeWidth="8" /><circle r={72} fill="#fbf6ea" stroke={INK} strokeWidth="5" /><line x1={0} y1={0} x2={0} y2={-50} stroke={INK} strokeWidth="8" strokeLinecap="round" /><line x1={0} y1={0} x2={36} y2={12} stroke={INK} strokeWidth="8" strokeLinecap="round" /></g>)}
    {panel(1, <g transform="translate(0 -30)"><path d="M-30 -130 H30 V-95 Q90 -60 85 20 Q80 100 0 110 Q-80 100 -85 20 Q-90 -60 -30 -95 Z" fill="#3f78c9" stroke={INK} strokeWidth="8" strokeLinejoin="round" /><path d="M-60 0 Q0 -30 60 0" stroke="#9cc0ef" strokeWidth="8" fill="none" /></g>)}
    {panel(2, <g transform="translate(0 -20)"><rect x={-120} y={-70} width={240} height={90} rx={14} fill="#5277b0" stroke={INK} strokeWidth="7" /><rect x={-125} y={0} width={250} height={70} rx={12} fill="#5c7fb8" stroke={INK} strokeWidth="7" /><rect x={-138} y={-40} width={36} height={110} rx={10} fill="#4a6ca3" stroke={INK} strokeWidth="6" /><rect x={102} y={-40} width={36} height={110} rx={10} fill="#4a6ca3" stroke={INK} strokeWidth="6" /><path d="M-40 25 l25 -6 M30 30 l20 -3" stroke={INK} strokeWidth="5" /></g>)}
  </Paper>);
};
const Vote: React.FC<{t: number}> = ({t}) => {
  const a = rp(t, 62.85, 63.1), b = rp(t, 63.55, 63.8), ab = rp(t, 67.35, 67.6);
  const bob = Math.sin(t * 5) * 14;
  const card = (x: number, k: number, letter: string, c: string, art: React.ReactNode, pulse: number) => <g transform={`translate(${x} 800) rotate(${letter === 'A' ? -3 : 3}) scale(${back(k) * (1 + pulse * 0.05)})`}>
    <rect x={-230} y={-300} width={460} height={600} rx={30} fill="#fffaf0" stroke={INK} strokeWidth="10" />
    <circle cx={0} cy={-300} r={70} fill={c} stroke={INK} strokeWidth="9" /><text y={-272} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={84} fill="#fff" stroke={INK} strokeWidth={8} paintOrder="stroke">{letter}</text>{art}</g>;
  const recorder = <g transform={`translate(0 ${40 + bob})`}><rect x={-120} y={-150} width={240} height={300} rx={26} fill="#3a3c42" stroke={INK} strokeWidth="8" /><rect x={-90} y={-120} width={180} height={110} rx={10} fill="#c9d3d0" stroke={INK} strokeWidth="6" />
    {[-1, 1].map((s) => <circle key={s} cx={s * 45} cy={-65} r={28} fill="#fffaf0" stroke={INK} strokeWidth="6" />)}<circle cx={-60} cy={60} r={24} fill="#e8443a" stroke={INK} strokeWidth="6" /><rect x={-10} y={40} width={90} height={40} rx={10} fill="#8a8f96" stroke={INK} strokeWidth="6" />
    <g transform="translate(150 -150)"><ellipse rx={50} ry={42} fill="#3fae4b" stroke={INK} strokeWidth="6" /><path d="M38 -5 Q75 8 42 30 Z" fill="#f2b33d" stroke={INK} strokeWidth="5" /><circle cx={12} cy={-10} r={8} fill={INK} /></g>
    {[0, 1, 2].map((i) => <path key={i} d={`M${140 + i * 28} 10 q14 22 0 44`} fill="none" stroke={INK} strokeWidth="6" opacity={((t * 2 + i * 0.3) % 1)} />)}</g>;
  const dial = <g transform="translate(0 40)"><circle r={150} fill="#d9dcd4" stroke={INK} strokeWidth="9" />{[...Array(12)].map((_, i) => <line key={i} x1={0} y1={-150} x2={0} y2={-125} stroke={INK} strokeWidth="6" transform={`rotate(${i * 30})`} />)}
    <path d={`M-85 20 Q0 ${110 + Math.sin(t * 6) * 10} 85 20 Q0 60 -85 20 Z`} fill="#2a0b12" stroke={INK} strokeWidth="7" /><path d="M-60 32 H60" stroke="#fff" strokeWidth="10" />
    <circle cx={-50} cy={-45} r={24} fill="#fff" stroke={INK} strokeWidth="6" /><circle cx={50} cy={-45} r={24} fill="#fff" stroke={INK} strokeWidth="6" /><circle cx={-46} cy={-42} r={10} fill={INK} /><circle cx={54} cy={-42} r={10} fill={INK} />
    <g transform="translate(150 -170)"><ellipse rx={56} ry={50} fill="#fff" stroke={INK} strokeWidth="6" /><text y={22} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={64} fill={INK}>?</text></g></g>;
  return (<Paper c={INDIGO}>
    {[...Array(12)].map((_, i) => <line key={i} x1={540} y1={800} x2={540 + Math.cos(i * 0.52 + t * 0.2) * 1600} y2={800 + Math.sin(i * 0.52 + t * 0.2) * 1600} stroke="#2c2668" strokeWidth="80" />)}
    {card(290, a, 'A', '#3a7bd5', recorder, ab * Math.abs(Math.sin(t * 8)))}
    {card(790, b, 'B', '#e8443a', dial, ab * Math.abs(Math.cos(t * 8)))}
    {ab > 0 && <text x={540} y={1300} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={110 * back(ab)} fill="#ffd23a" stroke={INK} strokeWidth={16} paintOrder="stroke">COMMENT</text>}
  </Paper>);
};
const Footage: React.FC<{t: number}> = ({t}) => (
  <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
    <div style={{position: 'absolute', inset: 0, boxShadow: 'inset 0 0 260px 90px rgba(0,0,0,0.85)', borderRadius: 60}} />
    <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.12) 0 3px, transparent 3px 7px)'}} />
    <div style={{position: 'absolute', left: 70, top: 1600, fontFamily: 'DejaVu Sans Mono, monospace', fontWeight: 700, fontSize: 44, color: '#fff', textShadow: '0 3px 0 #000'}}>
      <span style={{color: '#ff3a3a', opacity: (t * 2) % 1 < 0.6 ? 1 : 0.15}}>●</span> REC · FRONT DOOR<br />02:13:{String(Math.floor(41 + (t - 26.6))).padStart(2, '0')} AM
    </div>
  </div>
);

// ---------- captions (narrator only) ----------
const NARR = WORDS.filter((w) => w.s === 'narr');
const CHUNKS: W[][] = (() => {
  const cs: W[][] = []; let cur: W[] = []; const SMALL = new Set(['a', 'at', 'the', 'of', 'in', 'to', 'and', 'his', 'your', 'every', 'he', 'you', 'him', 'let', 'or', 'do', 'it', 'one', 'that', 'where']);
  NARR.forEach((w, i) => { cur.push(w); const nx = NARR[i + 1]; const gap = nx ? nx.a - w.b : 9;
    if (/[.,?!]$/.test(w.w) || gap > 0.35 || (cur.length >= 3 && !SMALL.has(w.w.toLowerCase())) || cur.length >= 4) { cs.push(cur); cur = []; } });
  if (cur.length) cs.push(cur); return cs;
})();
const NOCAP: [number, number][] = [[52.5, 57.1], [67.3, 70]];   // tiles / vote cards already show these words
const Captions: React.FC<{t: number}> = ({t}) => {
  if (NOCAP.some(([a, b]) => t >= a && t < b)) return null;
  const idx = CHUNKS.findIndex((c, i) => t >= c[0].a - 0.05 && t < Math.min(c[c.length - 1].b + 0.5, CHUNKS[i + 1] ? CHUNKS[i + 1][0].a - 0.05 : 99));
  if (idx < 0) return null; const c = CHUNKS[idx];
  return (
    <div style={{position: 'absolute', left: 40, right: 40, top: 1290, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 96, lineHeight: 1.05}}>
      {c.map((w, i) => { const k = cl((t - w.a + 0.02) / 0.09); return (
        <span key={i} style={{display: 'inline-block', margin: '0 12px', opacity: k > 0 ? 1 : 0, transform: `scale(${0.7 + 0.3 * back(k)})`, color: '#ffd23a', WebkitTextStroke: '17px ' + INK, paintOrder: 'stroke fill', textShadow: `0 8px 0 ${INK}`}}>{w.w.replace(/\.\.\.$/, '').toUpperCase()}</span>); })}
    </div>
  );
};

// ---------- HUD ----------
const ROUNDS = [20.35, 31.15, 41.9];
const HUD: React.FC<{t: number}> = ({t}) => {
  const score = Object.values(ANSWER_SLOTS).filter((s) => t >= s.at).length;
  const inRounds = t >= 20.35 && t < 62.4;
  const r0 = [...ROUNDS].reverse().find((r) => t >= r) ?? 0; const left = Math.max(0, 10 - Math.floor(t - r0));
  const pop = Object.values(ANSWER_SLOTS).reduce((m, s) => Math.max(m, cl(1 - Math.abs(t - s.at - 0.1) / 0.18)), 0);
  return (<>
    <div style={{position: 'absolute', right: 46, top: 64, transform: 'rotate(7deg)', background: '#e8443a', border: `7px solid ${INK}`, borderRadius: 18, padding: '8px 26px', fontFamily: FONT, fontWeight: 900, fontSize: 58, color: '#fff', WebkitTextStroke: `3px ${INK}`, paintOrder: 'stroke fill', boxShadow: `0 7px 0 ${INK}`}}>DAY 1</div>
    {inRounds && <>
      <div style={{position: 'absolute', left: 46, top: 70, display: 'flex', alignItems: 'center', gap: 14, background: '#fff', border: `6px solid ${INK}`, borderRadius: 22, padding: '8px 22px', fontFamily: FONT, fontWeight: 900, fontSize: 46, color: INK, boxShadow: `0 7px 0 ${INK}`}}>
        <svg width="54" height="54" viewBox="-30 -30 60 60"><circle r="26" fill="#fff" stroke={INK} strokeWidth="5" /><path d={`M0 0 L0 -24 A24 24 0 ${left > 5 ? 1 : 0} 1 ${Math.sin(((10 - left) / 10) * 6.283) * -24 * -1} ${-Math.cos(((10 - left) / 10) * 6.283) * 24} Z`} fill="#ffd23a" opacity={0.9} /><line x1="0" y1="0" x2="0" y2="-18" stroke={INK} strokeWidth="5" strokeLinecap="round" transform={`rotate(${(t - r0) * 36})`} /></svg>
        0:{String(left).padStart(2, '0')}
      </div>
      <div style={{position: 'absolute', right: 46, top: 190, transform: `scale(${1 + pop * 0.3})`, transformOrigin: 'right top', background: '#ffd23a', border: `6px solid ${INK}`, borderRadius: 22, padding: '6px 22px', fontFamily: FONT, fontWeight: 900, fontSize: 44, color: INK, boxShadow: `0 7px 0 ${INK}`}}>WORDS {score}/5</div>
    </>}
  </>);
};

// ---------- scenes ----------
type SP = {t: number; u: number};
const camWide = {pos: [0, -0.7, 11.5] as V3, look: [0, -1.2, 0] as V3, fov: 42};

const STheft: React.FC<SP> = ({t}) => {
  const tip = rp(t, 0.35, 0.9) * (1 - rp(t, 1.9, 2.4));
  const trayP: V3 = [L(TRAY[0], 0.05, rp(t, 0.1, 0.4)), L(TRAY[1], -1.95, rp(t, 0.1, 0.4)), L(TRAY[2], 1.05, rp(t, 0.1, 0.4))];
  const ruby = (() => { // ruby pops out of the coat, bounces along the table and off the front edge
    const a0 = 1.85; if (t < a0) return null; const u = t - a0;
    const hops: [number, number][] = [[0.5, 0.55], [0.36, 0.3], [0.24, 0.12]]; // [duration, height]
    let y = -2.33, rest = u; let k = 0;
    if (u < 0.22) y = L(-1.85, -2.33, (u / 0.22) ** 2); else { rest = u - 0.22; while (k < hops.length && rest > hops[k][0]) { rest -= hops[k][0]; k++; } y = k < hops.length ? -2.33 + 4 * hops[k][1] * (rest / hops[k][0]) * (1 - rest / hops[k][0]) : -2.33; }
    const x = 0.25 + u * 1.25, z = L(0.8, 2.25, cl(u / 1.4));
    if (z >= 2.25) y = -2.33 - (u - 1.4) * 8;
    return <group position={[x, y, z]} rotation={[u * 9, u * 6, 0]}><Gem c="#e8243a" s={0.2} /></group>;
  })();
  const pose: Pose = {armL: {sh: [-1.15, 0, 0.42], el: -0.5}, armR: {sh: [-1.15, 0, -0.42], el: -0.5}};
  const face = tired(t, {smile: 0.5, lid: 0.3, brow: 0.6, browR: 0.6, tilt: 0.2, lx: -0.2, ly: -0.6});
  return (<group>
    <Room t={t} />
    <Dennis t={t} face={face} pose={pose} mask={-5} headRot={[0.2, 0, 0]} />
    <Tray p={trayP} r={[-tip * 0.9, 0, 0]}>
      {GEMS.map((g, i) => { const go = rp(t, 0.55 + i * 0.07, 0.85 + i * 0.07); return <group key={i} position={[g.p[0] * (1 - go * 0.5), 0.07 + go * 0.1, g.p[2] - go * 0.9]} scale={1 - go}><Gem c={g.c} /></group>; })}
      {t < 0.95 && <group position={[RUBY[0], 0.07 + rp(t, 0.6, 0.9) * 0.1, RUBY[2] - rp(t, 0.6, 0.9) * 0.9]} scale={1 - rp(t, 0.7, 0.95)}><Gem c="#e8243a" s={0.15} /></group>}
    </Tray>
    {ruby}
  </group>);
};
const SUnmask: React.FC<SP> = ({t}) => {
  const grab = rp(t, 5.1, 5.45), pull = rp(t, 5.55, 6.85), off = rp(t, 6.85, 7.6);
  const edge = L(P[1] - 1.75, P[1] + 1.45, pull);
  const masked = pull < 1;
  const spring = t > 6.85 ? 1 + 0.9 * Math.exp(-(t - 6.85) * 5) * Math.cos((t - 6.85) * 22) : 0.35;
  // the knit gathers into a lump on the crown while you pull, then flies left onto the table
  const lumpP: V3 = [L(0, -1.55, off), L(P[1] + 1.25 + pull * 0.35, -2.3, off) + Math.sin(off * Math.PI) * 1.4, L(0, 1.55, off)];
  const handY = L(5.5, P[1] + 1.55 + pull * 0.35, grab) + (off > 0 ? off * 3 : 0);
  const face = tired(t, {lid: masked ? 0.25 : 0.35 + (t > 7.4 && t < 7.52 ? 0.55 : 0), brow: masked ? 0.9 : 0.55, browR: masked ? 0.9 : 0.75, smile: -0.35, wide: 0.45, ly: masked ? 0.5 : 0.1, bulge: masked ? 0.95 : 0.8});
  return (<group>
    <Room t={t} />
    <Dennis t={t} face={face} mask={masked ? edge : undefined} hairK={spring} headRot={[masked ? -0.08 - pull * 0.1 : 0.05, 0, 0]} />
    {pull > 0.02 && <group position={lumpP} rotation={[0, 0, off * 2]}><mesh scale={[0.7 + pull * 0.25, 0.35 + pull * 0.25, 0.6 + pull * 0.2]}><sphereGeometry args={[0.7, 24, 16]} /><I c="#1d1d22" /></mesh></group>}
    {/* your hand + sleeve from the top of frame */}
    <group position={[0.15 + (off > 0 ? -off * 1.5 : 0), handY, 0.35]} rotation={[0.25, 0, -0.15]}>
      <mesh position={[0, 0.25, 0]} scale={[1, 0.85, 0.75]}><sphereGeometry args={[0.36, 24, 16]} /><I c="#c98b62" /></mesh>
      {[-0.18, -0.06, 0.06, 0.18].map((x, i) => <mesh key={i} position={[x, -0.02, 0.18]} rotation={[0.6, 0, 0]}><capsuleGeometry args={[0.08, 0.16, 4, 10]} /><I c="#c98b62" /></mesh>)}
      <mesh position={[0, 1.5, -0.05]}><capsuleGeometry args={[0.3, 2.2, 8, 16]} /><I c="#3f6fb0" /></mesh>
    </group>
  </group>);
};
const SPoint: React.FC<SP> = ({t}) => {
  const pt = rp(t, 8.9, 9.3);
  const pose: Pose = {armL: REST.armL, armR: {sh: [-0.25 * pt + 0.1, 0, L(-0.22, 1.3, pt)], el: L(-0.25, -0.1, pt)}};
  return (<group>
    <Challenge />
    <Dennis t={t} face={tired(t, {lx: L(0, 0.9, rp(t, 8.8, 8.9)), smile: L(-0.2, 0.3, pt), brow: 0.5})} pose={pose} headRot={[0, L(0, 0.35, rp(t, 8.9, 9.05)), 0]} />
    <Safe t={t} />
  </group>);
};
const SSafe: React.FC<SP> = ({t}) => {
  const mouth = rp(t, 13.85, 14.3), eyes = back(cl((t - 14.35) / 0.4));
  const wob = t > 12.55 && t < 13.45 ? 1 : 0;
  return (<group>
    <Challenge />
    <Dennis t={t} face={tired(t, {lx: 0.9})} headRot={[0, 0.35, 0]} />
    <Safe t={t} mouth={mouth} eyes={t > 14.35 ? eyes : 0} wob={wob} grin={rp(t, 15.0, 15.4)} talk={0} />
  </group>);
};
const SRound: React.FC<SP & {parrot?: 'pocket' | 'shoulder'; wig?: number}> = ({t, parrot, wig = 0}) => {
  const talk = lip(t, 'dennis');
  const nerv = speaking(t, 'dennis');
  const face = tired(t, {open: talk, wide: talk ? 0.5 : 0.35, smile: nerv ? 0.35 : -0.15, brow: nerv ? 0.85 : 0.35, browR: nerv ? 0.85 : 0.5, lx: nerv ? Math.sin(t * 2) * 0.3 : Math.sin(t * 0.9) * 0.2, ly: nerv ? -0.2 : 0});
  const sweat = nerv ? 0.12 : 0;
  const ptalk = lip(t, 'parrot');
  return (<group>
    <Challenge />
    <Dennis t={t} face={face} headRot={[0, nerv ? Math.sin(t * 7) * 0.05 : 0, nerv ? 0.06 : 0]}>
      {sweat > 0 && <mesh position={[0.85, 0.55 - ((t * 0.6) % 1) * 0.5, 0.6]}><sphereGeometry args={[0.07, 12, 10]} /><I c="#8fd8ff" /></mesh>}
    </Dennis>
    {parrot === 'pocket' && <group position={[-0.74, -2.2, 0.42]} rotation={[0, -0.75, 0]}>
      <group position={[0, Math.abs(Math.sin(t * 14)) * 0.06 * wig, 0]} rotation={[0, 0, Math.sin(t * 17) * 0.15 * wig]}>
        <mesh position={[0, -0.15, 0]} scale={[1, 1, 0.35]}><sphereGeometry args={[0.3, 20, 12]} /><I c="#34363c" /></mesh>
        <mesh position={[0, 0.0, 0.07]}><boxGeometry args={[0.6, 0.12, 0.08]} /><I c="#2a2c31" /></mesh>
      </group>
      {wig > 0.5 && <mesh position={[0.1, 0.18 + Math.sin(t * 20) * 0.03, 0.02]} rotation={[0, 0, -0.4]}><capsuleGeometry args={[0.04, 0.24, 4, 8]} /><I c="#e8443a" /></mesh>}
    </group>}
    {parrot === 'shoulder' && <Parrot t={t} p={[-1.02, -0.62, 0.02]} s={0.7} r={[0, 0.25, 0]} talk={ptalk} look={nerv ? 1 : 0.3} />}
  </group>);
};
const SFeet: React.FC<SP> = ({t}) => {
  const wipe = (k: number) => Math.sin(t * 11 + k * Math.PI) * 0.35 * rp(t, 27.0, 27.3);
  const matTex = useTex(512, 256, (g) => {
    g.fillStyle = '#c49a58'; g.fillRect(0, 0, 512, 256); g.strokeStyle = '#b08848'; g.lineWidth = 4;
    for (let i = 0; i < 40; i++) { g.beginPath(); g.moveTo(i * 14, 0); g.lineTo(i * 14 - 30, 256); g.stroke(); }
    g.fillStyle = '#5a2a1a'; g.font = `900 96px ${FONT}`; g.textAlign = 'center'; g.fillText('WELCOME', 256, 120); g.font = `900 52px ${FONT}`; g.fillText('THE SMITHS', 256, 200);
  });
  return (<group>
    <Sky c="#6b7a6e" />
    <Box p={[0, -0.2, -3]} s={[12, 8, 0.3]} c="#d8d2c0" />
    <Box p={[0, -4.1, 0]} s={[14, 0.2, 10]} c="#8a8a82" />
    <mesh position={[0, -3.97, 0.9]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[3.6, 1.8]} /><meshBasicMaterial map={matTex} /></mesh>
    {/* coat hem + legs + shoes */}
    <mesh position={[0, -0.6, -0.4]}><cylinderGeometry args={[0.95, 1.05, 1.6, 40]} /><I c="#3a3c42" /></mesh>
    {[-1, 1].map((k) => <group key={k} position={[k * 0.36, -2.52, -0.4]}>
      <mesh position={[0, 0.5, 0]}><capsuleGeometry args={[0.3, 1.7, 8, 20]} /><I c="#25272e" /></mesh>
      <group position={[0, -1.45, 0.25 + wipe(k > 0 ? 1 : 0)]}><mesh scale={[1, 0.55, 1.7]}><sphereGeometry args={[0.32, 20, 12]} /><I c="#18120f" /></mesh></group>
    </group>)}
  </group>);
};
const SLoop: React.FC<SP> = ({t}) => {
  const u = t - 69.0; const b = [0, 0.3, 0.55, 0.72];
  let y = 1.5;
  if (u < b[1]) y = -2.3 + 0.9 * (1 - u / b[1]) ** 2 * 3.8; else if (u < b[2]) { const v = (u - b[1]) / (b[2] - b[1]); y = -2.3 + Math.sin(v * Math.PI) * 0.55; } else if (u < b[3]) { const v = (u - b[2]) / (b[3] - b[2]); y = -2.3 + Math.sin(v * Math.PI) * 0.2; } else y = -2.3;
  const x = L(1.5, TRAY[0] + RUBY[0], cl(u / 0.72)), z = L(2.2, TRAY[2] + RUBY[2], cl(u / 0.72));
  return (<group>
    <Room t={t} maskOnTable />
    <Tray p={TRAY} />
    <group position={[x, y + 0.07, z]} rotation={[u > 0.72 ? 0 : u * 9, u > 0.72 ? 0 : u * 5, 0]}><Gem c="#e8243a" s={0.17} /></group>
  </group>);
};

type SD = {a: number; b: number; kind: '3d' | '2d'; C: React.FC<SP>; cam?: (t: number, u: number) => {pos: V3; look: V3; fov: number}; filter?: string};
const roundCam = (t: number, u: number) => ({pos: [L(0.4, 0.1, u), -0.4, L(10.2, 9.2, u)] as V3, look: [0.35, -1.05, 0] as V3, fov: 40});
const SCENES: SD[] = [
  {a: 0, b: 4.95, kind: '3d', C: STheft, cam: (t, u) => ({pos: [L(0, 0.3, u), -0.7, L(11.5, 10.4, u)], look: [0, -1.2, 0], fov: 42})},
  {a: 4.95, b: 8.25, kind: '3d', C: SUnmask, cam: (t, u) => ({pos: [L(0.2, 0, u), 0.0, L(7.6, 9.6, rp(t, 6.8, 7.6))], look: [L(0, -0.7, rp(t, 6.9, 7.6)), L(0.2, -0.6, rp(t, 6.9, 7.6)), 0], fov: 40})},
  {a: 8.25, b: 10.4, kind: '3d', C: SPoint, cam: (t, u) => ({pos: [L(1.0, 1.3, u), -0.6, 10.2], look: [1.2, -1.2, 0], fov: 42})},
  {a: 10.4, b: 16.3, kind: '3d', C: SSafe, cam: (t, u) => { const k = rp(t, 13.6, 14.4); const d = L(3.2, 2.9, u) + k * 3.6; return ({pos: [2.81 - 0.343 * d, -2.75 + k * 0.25, 1.44 + 0.94 * d], look: [2.81, -2.8 + k * 0.25, 1.44], fov: 34}); }},
  {a: 16.3, b: 20.35, kind: '2d', C: ({t}) => <Diagram t={t} />},
  {a: 20.35, b: 26.6, kind: '3d', C: ({t, u}) => <SRound t={t} u={u} />, cam: roundCam},
  {a: 26.6, b: 30.3, kind: '3d', C: SFeet, cam: (t, u) => ({pos: [0.4, -2.2, 6.2], look: [0, -3.1, 0], fov: L(74, 70, u)}), filter: 'saturate(0.35) contrast(1.15) sepia(0.25) brightness(1.05)'},
  {a: 30.3, b: 31.15, kind: '2d', C: ({t}) => <Board t={t} />},
  {a: 31.15, b: 36.1, kind: '3d', C: ({t, u}) => <SRound t={t} u={u} parrot="pocket" />, cam: roundCam},
  {a: 36.1, b: 38.4, kind: '3d', C: ({t, u}) => <SRound t={t} u={u} parrot="pocket" wig={rp(t, 36.9, 37.1)} />, cam: (t, u) => ({pos: [L(-0.2, -0.5, u), L(-1.2, -1.8, u), L(5.5, 3.6, ss(u))], look: [-0.72, -2.15, 0.4], fov: 40})},
  {a: 38.4, b: 41.0, kind: '2d', C: ({t}) => <BlackEyes t={t} />},
  {a: 41.0, b: 41.9, kind: '2d', C: ({t}) => <Board t={t} />},
  {a: 41.9, b: 48.1, kind: '3d', C: ({t, u}) => <SRound t={t} u={u} parrot="shoulder" />, cam: roundCam},
  {a: 48.1, b: 50.0, kind: '3d', C: ({t, u}) => <SRound t={t} u={u} parrot="shoulder" />, cam: (t, u) => ({pos: [L(-0.6, -1.0, u), L(-0.3, -0.4, u), L(5.0, 3.2, ss(u))], look: [-1.0, -0.55, 0.1], fov: 38})},
  {a: 50.0, b: 51.6, kind: '2d', C: ({t}) => <Initials t={t} />},
  {a: 51.6, b: 58.55, kind: '2d', C: ({t}) => <Board t={t} />},
  {a: 58.55, b: 60.25, kind: '3d', C: ({t}) => <SRound t={t} u={0} />, cam: (t, u) => ({pos: [0, 0.15, L(5.0, 4.5, u)], look: [0, 0.05, 0], fov: 36})},
  {a: 60.25, b: 62.4, kind: '2d', C: ({t}) => <BlueThings t={t} />},
  {a: 62.4, b: 69.0, kind: '2d', C: ({t}) => <Vote t={t} />},
  {a: 69.0, b: JEWEL_LEN, kind: '3d', C: SLoop, cam: () => camWide},
];

export const JewelDay1: React.FC = () => {
  const frame = useCurrentFrame(); const {fps, width, height} = useVideoConfig(); const t = frame / fps;
  const sc = SCENES.find((s) => t >= s.a && t < s.b) ?? SCENES[SCENES.length - 1];
  const u = cl((t - sc.a) / (sc.b - sc.a)); const since = t - sc.a; const punch = since < 0.2 ? 1 + 0.05 * (1 - since / 0.2) : 1;
  const cam = sc.cam?.(t, u); const C = sc.C;
  // eye-dart close-up: eyes lead, head follows 3 frames later
  const Dart = sc.a === 58.55;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Audio src={staticFile('audio/jewel1.wav')} />
      <AbsoluteFill style={{transform: `scale(${punch})`, filter: sc.filter}}>
        {sc.kind === '3d' && cam ? (
          <ThreeCanvas width={width} height={height} gl={{antialias: true}}>
            <MatCtx.Provider value={inkMat}>
              <Toon thick={0.0048}>
                <CamRig t={t} pos={cam.pos} look={cam.look} fov={cam.fov}><group /></CamRig>
                {Dart ? <group>
                  <Challenge />
                  <Dennis t={t} face={tired(t, {lx: L(0, -1.0, rp(t, 59.75, 59.82)), ly: L(0, -0.15, rp(t, 59.75, 59.82)), brow: 0.2, browR: 0.65, smile: -0.1, lid: 0.45})} headRot={[0, L(0, -0.16, rp(t, 59.85, 60.05)), 0]} />
                </group> : <C t={t} u={u} />}
              </Toon>
            </MatCtx.Provider>
          </ThreeCanvas>
        ) : <C t={t} u={u} />}
        {sc.C === SFeet && <Footage t={t} />}
        {/* suspect + parrot + safe speech */}
        <Bubble x={560} y={250} text={SAID('dennis', 24, 27, t)} k={cl((t - 24.45) / 0.12) * (t < 26.6 ? 1 : 0)} tail={[-30, 170]} />
        <Bubble x={560} y={250} text={SAID('dennis', 34, 36, t)} k={cl((t - 34.4) / 0.12) * (t < 36.1 ? 1 : 0)} tail={[-30, 170]} />
        <Bubble x={600} y={250} text={SAID('dennis', 46, 48, t)} k={cl((t - 46.55) / 0.12) * (t < 48.1 ? 1 : 0)} tail={[-40, 170]} />
        <Bubble x={540} y={1060} text={SAID('parrot', 38, 41, t, true)} k={cl((t - 39.1) / 0.1) * (t < 41.0 ? 1 : 0)} tail={[0, -150]} fs={74} shout w={860} />
        <Bubble x={330} y={560} text="wrong." k={cl((t - 12.56) / 0.1) * (t < 13.75 ? 1 : 0)} tail={[120, 230]} fs={46} w={300} />
        <HUD t={t} />
      </AbsoluteFill>
      <Captions t={t} />
    </AbsoluteFill>
  );
};
