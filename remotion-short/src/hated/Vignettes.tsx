import React, {useMemo} from 'react';
import * as THREE from 'three';
import {Person, Look} from '../det/Person';
import {Hand, HandP} from '../det/Hands';
import {NameTag, useCanvasTex, key, ramp, V3} from '../det/util';

type P3 = V3;
const B: React.FC<{p: P3; s: P3; c: string; r?: number; e?: string; ei?: number; rot?: P3}> = ({p, s, c, r = 0.9, e, ei = 1, rot}) => (
  <mesh position={p} rotation={rot} castShadow><boxGeometry args={s} /><meshStandardMaterial color={c} roughness={r} emissive={e ?? '#000'} emissiveIntensity={ei} /></mesh>
);
const seeded = (n: number) => { let s = n * 9301 + 49297; return () => ((s = (s * 9301 + 49297) % 233280) / 233280); };
const COATS = ['#4a4f58', '#5c4a3a', '#2f3a45', '#6a5a48', '#3b3b40', '#7a3a32', '#4c5a4a', '#8a7a62', '#2a2d34'];
const SK = ['#e9bf9a', '#d9a97c', '#f0cdaa', '#c99668', '#e2b48c'];
const look = (i: number, o: Partial<Look> = {}): Look => { const r = seeded(i + 3); return {skin: SK[Math.floor(r() * 5)], top: COATS[Math.floor(r() * COATS.length)], pants: '#2a2a32', shirt: '#d8d2c4', hair: (['short', 'cap', 'bun', 'cap', 'short'] as const)[Math.floor(r() * 5)], hairColor: ['#2a1d14', '#4a3524', '#8a8a8a', '#171210'][Math.floor(r() * 4)], height: 0.92 + r() * 0.15, ...o}; };

const Lbl: React.FC<{text: string; w: number; h: number; p: P3; rot?: P3; bg?: string; fg?: string; size?: number}> = ({text, w, h, p, rot, bg = '#e8e0cc', fg = '#1b1220', size = 90}) => {
  const tex = useCanvasTex(512, Math.round(512 * h / w), (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, 512, 512); g.fillStyle = fg; g.font = `900 ${size}px Arial Black, Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    const lines = text.split('\n'); lines.forEach((l, i) => g.fillText(l, 256, (g.canvas.height / (lines.length + 1)) * (i + 1)));
  });
  return <mesh position={p} rotation={rot}><planeGeometry args={[w, h]} /><meshBasicMaterial map={tex} /></mesh>;
};
const Breath: React.FC<{p: P3; at: number; seed?: number}> = ({p, at, seed = 0}) => (
  <>{[0, 1, 2].map((k) => { const ph = ((at * 0.5 + k / 3 + seed) % 1); return <mesh key={k} position={[p[0], p[1] + ph * 0.35, p[2] + 0.12 + ph * 0.2]} scale={0.04 + ph * 0.1}><sphereGeometry args={[1, 8, 6]} /><meshBasicMaterial color="#e8f0ff" transparent opacity={0.45 * (1 - ph)} /></mesh>; })}</>
);
const Ground: React.FC<{c?: string; z?: number}> = ({c = '#5e5e66', z = -20}) => <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, z]}><planeGeometry args={[120, 120]} /><meshStandardMaterial color={c} roughness={1} /></mesh>;
const Room: React.FC<{w: number; d: number; h: number; wall: string; floor: string}> = ({w, d, h, wall, floor}) => (
  <>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -d / 2 + 2]}><planeGeometry args={[w, d]} /><meshStandardMaterial color={floor} roughness={1} /></mesh>
    <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, h, -d / 2 + 2]}><planeGeometry args={[w, d]} /><meshStandardMaterial color="#3a3a3e" /></mesh>
    <mesh position={[0, h / 2, 2 - d]}><planeGeometry args={[w, h]} /><meshStandardMaterial color={wall} roughness={1} /></mesh>
    <mesh rotation={[0, Math.PI / 2, 0]} position={[-w / 2, h / 2, -d / 2 + 2]}><planeGeometry args={[d, h]} /><meshStandardMaterial color={wall} roughness={1} /></mesh>
    <mesh rotation={[0, -Math.PI / 2, 0]} position={[w / 2, h / 2, -d / 2 + 2]}><planeGeometry args={[d, h]} /><meshStandardMaterial color={wall} roughness={1} /></mesh>
    <mesh rotation={[0, Math.PI, 0]} position={[0, h / 2, 2.4]}><planeGeometry args={[w, h]} /><meshStandardMaterial color={wall} roughness={1} /></mesh>
  </>
);
const Fog: React.FC<{c: string; n?: number; f?: number}> = ({c, n = 8, f = 60}) => <><color attach="background" args={[c]} /><fog attach="fog" args={[c, n, f]} /></>;

export type Cam = {pos: V3; look: V3; fov: number};
export type Vig = {Scene: React.FC<{u: number; at: number}>; cam: (u: number) => Cam; hands?: (u: number) => React.ReactNode};

const ceau: Look = {skin: '#e2b48c', top: '#26262c', pants: '#26262c', shirt: '#e8e4d8', hair: 'short', hairColor: '#8a8a8a', height: 1.0};

// ---------- 1. the ruler at the rally ----------
const Rally: Vig = {
  cam: (u) => ({pos: [0, 1.5, 1.2 - u * 0.12], look: [0, 2.3, -8], fov: 58}),
  Scene: ({u, at}) => (
    <>
      <Fog c="#9ea5b3" n={14} f={90} />
      <hemisphereLight args={['#d6dcea', '#4a4540', 1.1]} /><directionalLight position={[-6, 12, 8]} intensity={2.2} color="#ffe6c4" />
      <Ground />
      {[-9, -4.5, 4.5, 9].map((x, i) => <group key={x} position={[x, 4.2, -12]}><B p={[0, 0, 0]} s={[2.6, 8, 0.1]} c="#a81c26" /><mesh position={[0, 1, 0.07]}><circleGeometry args={[0.8, 24]} /><meshStandardMaterial color="#f2d36b" /></mesh></group>)}
      <B p={[0, 0.5, -9]} s={[5, 1, 3]} c="#8d887e" /><B p={[0, 1.3, -9.6]} s={[1.2, 1.4, 0.5]} c="#6a4a30" />
      <Person look={ceau} pos={[0, 1, -9]} rotY={0} pose={{talk: 0.4 + 0.3 * Math.abs(Math.sin(at * 6)), armR: [-2.2 + Math.sin(at * 2.2) * 0.3, 0, 0.5, -0.4], armL: [-0.3, 0, 0.2, -0.5]}} tag="CEAUȘESCU" />
      {Array.from({length: 24}, (_, i) => { const r = seeded(i + 9); return <Person key={i} look={look(i)} pos={[(r() - 0.5) * 12, 0, -2 - Math.floor(i / 6) * 1.8 - r()]} rotY={Math.PI} pose={{headX: -0.2, armL: Math.sin(at * 3 + i) > 0.4 ? [-2.7, 0, 0.3, -0.5] : undefined}} />; })}
    </>
  ),
};

// ---------- 2. food leaving the country ----------
const Crate: React.FC<{p: P3; s?: number}> = ({p, s = 0.6}) => <group position={p}><B p={[0, s / 2, 0]} s={[s, s, s]} c="#b88a4a" /><Lbl text="EXPORT" w={s * 0.8} h={s * 0.3} p={[0, s * 0.55, s / 2 + 0.005]} size={110} /></group>;
const Depot: Vig = {
  cam: (u) => ({pos: [-1.5 + u * 0.15, 1.6, 4.5], look: [1.2, 1.2, -2], fov: 62}),
  Scene: ({u, at}) => (
    <>
      <Fog c="#9aa0ab" n={10} f={60} />
      <hemisphereLight args={['#d6dcea', '#4a4540', 1.0]} /><directionalLight position={[-6, 12, 8]} intensity={2.0} color="#ffe6c4" />
      <Ground c="#6c6c70" />
      <B p={[-6, 2.5, -8]} s={[0.3, 5, 14]} c="#8a8478" /><B p={[0, 4.5, -14]} s={[16, 9, 0.3]} c="#8a8478" />
      {[0, 1, 2].map((x) => [0, 1, 2].map((y) => <Crate key={`${x}${y}`} p={[-4.3 + x * 0.7, y * 0.6, -5]} />))}
      {/* truck */}
      <group position={[3.2, 0, -5.5]}><B p={[0, 1.5, 0]} s={[2.4, 2.4, 5.5]} c="#d8d4c8" /><B p={[0, 1.2, 3.5]} s={[2.3, 1.9, 1.6]} c="#2f5a7a" />
        {[[-1.2, 2.2], [1.2, 2.2], [-1.2, -1.8], [1.2, -1.8]].map(([x, z], i) => <mesh key={i} position={[x, 0.45, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.45, 0.45, 0.3, 14]} /><meshStandardMaterial color="#1a1a1e" /></mesh>)}
        <Lbl text="EXPORT" w={2.2} h={0.7} p={[-1.21, 2.0, 0]} rot={[0, -Math.PI / 2, 0]} size={120} /></group>
      {[0, 1, 2].map((k) => { const ph = ((at * 0.22 + k / 3) % 1); const x = -3.5 + ph * 5.8; const back = ph > 0.5;
        return <Person key={k} look={look(20 + k, {top: '#5a5240'})} pos={[x, 0, -4 + (k - 1) * 0.5]} rotY={Math.PI / 2} pose={{walk: at * 6 + k, walkAmt: 0.5, armL: [-1.1, 0, 0.1, -1.4], armR: [-1.1, 0, 0.1, -1.4]}} prop={!back ? <B p={[0, 0.5, 0.3]} s={[0.4, 0.4, 0.4]} c="#b88a4a" /> : undefined} />; })}
      {[0, 1, 2].map((k) => <Person key={`w${k}`} look={look(40 + k)} pos={[-3.5 + k * 1.1, 0, 0.5]} rotY={0.6} pose={{walkAmt: 0}} />)}
    </>
  ),
};

// ---------- 3. empty shelves, ration queue ----------
const Shop: Vig = {
  cam: (u) => ({pos: [2.0, 2.0, 5.6 - u * 0.25], look: [-0.3, 1.2, -4], fov: 62}),
  hands: (u) => <Hand side={1} p={[0.12, -0.32, -0.55, 0.3, 0, 0, 0.5] as HandP} skin="#d9a97c" sleeve="#4a4f58" />,
  Scene: ({u, at}) => (
    <>
      <Fog c="#4a4a50" n={6} f={30} />
      <hemisphereLight args={['#cfd3dc', '#403a34', 0.9]} /><pointLight position={[0, 3.2, 0]} intensity={40} distance={14} color="#ffe9bd" />
      <Room w={9} d={14} h={3.6} wall="#8a8478" floor="#5a5650" />
      {[0, 1, 2].map((r) => <B key={r} p={[-0.5, 0.7 + r * 0.7, -6.3]} s={[7, 0.06, 0.6]} c="#6a5a46" />)}
      {[0.9, 1.2, 1.9, 2.0, 2.4].map((x, i) => <mesh key={i} position={[-2.8 + x * 1.5, 0.84 + (i % 3) * 0.7, -6.3]}><cylinderGeometry args={[0.07, 0.07, 0.13, 10]} /><meshStandardMaterial color="#9a9a9a" metalness={0.6} roughness={0.4} /></mesh>)}
      <B p={[0, 0.55, -4]} s={[6, 1.1, 0.6]} c="#7a6a50" />
      <Lbl text="ALIMENTARA" w={2.6} h={0.55} p={[0, 3.0, -6.8]} size={90} bg="#7a1f2b" fg="#f2d36b" />
      <Person look={look(60, {top: '#d8d4c8', hair: 'bun'})} pos={[0, 0.0, -4.9]} rotY={0} pose={{armL: [-0.2, 0, 0.3, -1.0]}} />
      {Array.from({length: 7}, (_, i) => <Person key={i} look={look(70 + i)} pos={[(i % 2 ? 0.45 : -0.1) + (i > 2 ? 0.2 : 0), 0, 2.2 - i * 1.15 - 0.2]} rotY={Math.PI + (i % 2 ? 0.15 : -0.15) * 0.3} pose={{headX: -0.1, lean: 0.05 * (i % 2)}} />)}
      <Breath p={[0.4, 1.6, 1.5]} at={at} />
    </>
  ),
};

// ---------- 4a. freezing apartment ----------
const Cold: Vig = {
  cam: (u) => ({pos: key<V3>(u, [[0, [1.6, 1.6, 1.4]], [4, [1.0, 1.4, 0.6]]]), look: [0.3, 0.95, -2.4], fov: 62}),
  Scene: ({u, at}) => {
    const flick = 0.35 + 0.25 * Math.abs(Math.sin(at * 13)) * (Math.sin(at * 1.7) > 0.7 ? 0.3 : 1);
    return (
      <>
        <Fog c="#1d2430" n={4} f={16} />
        <hemisphereLight args={['#8aa4c8', '#2a3038', 1.1]} /><pointLight position={[0.4, 2.2, -1.6]} intensity={30 * flick} distance={9} color="#ffd89a" />
        <Room w={5} d={6} h={2.6} wall="#6d7782" floor="#3f3a36" />
        <B p={[0, 2.35, -2]} s={[0.04, 0.5, 0.04]} c="#222" /><mesh position={[0, 2.08, -2]}><sphereGeometry args={[0.1, 12, 10]} /><meshBasicMaterial color={flick > 0.4 ? '#ffe2a8' : '#b89a66'} /></mesh>
        <B p={[-1.8, 0.45, -3.9]} s={[1.4, 0.7, 0.12]} c="#5a7a94" e="#2a4a66" ei={0.5} /><Lbl text="" w={0.01} h={0.01} p={[0, 0, 0]} />
        <B p={[1.4, 1.4, -3.95]} s={[1.3, 1.1, 0.06]} c="#bcd2e6" e="#6a8aa8" ei={0.8} />
        <B p={[1.4, 1.4, -3.9]} s={[0.05, 1.2, 0.08]} c="#333" /><B p={[1.4, 1.4, -3.9]} s={[1.4, 0.05, 0.08]} c="#333" />
        <B p={[0.4, 0.2, -2.4]} s={[2.0, 0.4, 1.0]} c="#5a4a3a" /><B p={[0.4, 0.5, -2.4]} s={[1.8, 0.2, 0.9]} c="#7a6a5a" />
        <Person look={look(90, {top: '#5a4a3a', hair: 'cap'})} pos={[0.4, 0, -2.4]} rotY={0.3} pose={{armL: [-0.9, 0.5, 0.7, -1.7], armR: [-0.9, -0.5, 0.7, -1.7], headX: 0.2, lean: 0.1}} />
        <Breath p={[0.4, 1.0, -2.2]} at={at} />
      </>
    );
  },
};
// ---------- 4b. hospital on four hours of power ----------
const Hospital: Vig = {
  cam: (u) => ({pos: [0, 1.5, 3.5 - u * 0.25], look: [0, 1.0, -6], fov: 64}),
  Scene: ({u, at}) => (
    <>
      <Fog c="#11151c" n={3} f={22} />
      <hemisphereLight args={['#5a6a80', '#16181c', 0.4]} />
      <pointLight position={[0, 2.4, -2]} intensity={10 * (0.5 + 0.5 * Math.abs(Math.sin(at * 9)) * (Math.sin(at * 2.3) > 0.5 ? 0.3 : 1))} distance={8} color="#cfe0ff" />
      <Room w={6} d={14} h={2.8} wall="#5d6a70" floor="#3a3f42" />
      {[-1, 1].map((s) => [0, 1, 2].map((k) => <group key={`${s}${k}`} position={[s * 2.1, 0, -1.5 - k * 3]}><B p={[0, 0.35, 0]} s={[0.9, 0.5, 2.0]} c="#aeb6ba" /><B p={[0, 0.65, 0.1]} s={[0.8, 0.14, 1.6]} c="#c9cec8" />{(k + (s > 0 ? 1 : 0)) % 2 === 0 && <B p={[0, 0.78, -0.2]} s={[0.5, 0.18, 0.7]} c="#9a8a7a" />}</group>))}
      <Person look={look(101, {top: '#e0ddd5', hair: 'bun', pants: '#e0ddd5'})} pos={[0.3, 0, -7]} rotY={0.3} pose={{armR: [-0.9, 0, 0.3, -1.5], walk: at * 4, walkAmt: 0.25}} />
      <pointLight position={[0.3, 1.3, -6.7]} intensity={5} distance={4} color="#ffb060" /><mesh position={[0.3, 1.2, -6.65]}><sphereGeometry args={[0.04, 8, 6]} /><meshBasicMaterial color="#ffd080" /></mesh>
      <Lbl text="4 ORE" w={0.9} h={0.35} p={[0, 2.2, -13.6]} size={110} bg="#3a1a1a" fg="#ff9a7a" />
    </>
  ),
};

// ---------- 5. the night queue in the snow ----------
const Snow: React.FC<{at: number}> = ({at}) => {
  const pts = useMemo(() => { const r = seeded(5); const a = new Float32Array(900 * 3); for (let i = 0; i < 900; i++) { a[i * 3] = (r() - 0.5) * 20; a[i * 3 + 1] = r() * 9; a[i * 3 + 2] = 3 - r() * 30; } return a; }, []);
  const g = useMemo(() => { const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(pts.slice(), 3)); return gg; }, [pts]);
  const arr = g.attributes.position.array as Float32Array;
  for (let i = 0; i < 900; i++) arr[i * 3 + 1] = (pts[i * 3 + 1] - at * 0.9 + 90) % 9;
  g.attributes.position.needsUpdate = true;
  return <points geometry={g}><pointsMaterial color="#ffffff" size={0.07} sizeAttenuation transparent opacity={0.85} /></points>;
};
const NightQueue: Vig = {
  cam: (u) => ({pos: [1.5, 2.0, 2.0 - u * 0.15], look: [-0.1, 1.3, -9], fov: 62}),
  Scene: ({u, at}) => (
    <>
      <Fog c="#0d1220" n={5} f={42} />
      <hemisphereLight args={['#7a8ab0', '#2a2c34', 1.0]} />
      <Ground c="#5a5e6a" />
      {[0, 1, 2, 3].map((k) => <group key={k} position={[2.6, 0, -2 - k * 6]}><B p={[0, 2.4, 0]} s={[0.1, 4.8, 0.1]} c="#222" /><pointLight position={[-0.3, 4.6, 0]} intensity={30} distance={11} color="#ffcf8a" /><mesh position={[-0.2, 4.7, 0]}><sphereGeometry args={[0.2, 10, 8]} /><meshBasicMaterial color="#ffe2a8" /></mesh></group>)}
      <B p={[-4, 4, -12]} s={[0.3, 8, 40]} c="#2a2c36" />
      {Array.from({length: 16}, (_, i) => <group key={i}><Person look={look(120 + i, {top: ['#3a3d46', '#4a3a36', '#2f3a42'][i % 3]})} pos={[(i % 2) * 0.35 - 0.15, 0, -0.2 - i * 1.15]} rotY={Math.PI} pose={{headX: 0.05, lean: Math.sin(at * 2 + i) * 0.03}} />{i < 8 && <Breath p={[(i % 2) * 0.35 - 0.15, 1.7, -0.2 - i * 1.15]} at={at} seed={i * 0.17} />}</group>)}
      <Snow at={at} />
    </>
  ),
};

// ---------- 6. the informer ----------
const Informer: Vig = {
  cam: (u) => ({pos: key<V3>(u, [[0, [1.8, 1.5, 2.4]], [8, [0.6, 1.25, 0.6]]]), look: [0, 1.0, -2.2], fov: 56}),
  Scene: ({u, at}) => (
    <>
      <Fog c="#0e0c12" n={3} f={14} />
      <hemisphereLight args={['#6a6078', '#16141a', 0.35]} /><pointLight position={[0, 1.9, -2]} intensity={22} distance={7} color="#ffcf8a" />
      <Room w={6} d={7} h={2.8} wall="#4a4650" floor="#2e2a28" />
      <B p={[0, 0.7, -2.4]} s={[2.2, 0.08, 1.0]} c="#6a4a30" />{[-1, 1].map((s) => <B key={s} p={[s * 1.0, 0.35, -2.4]} s={[0.1, 0.7, 0.8]} c="#4a3220" />)}
      <mesh position={[0, 1.55, -2.4]}><coneGeometry args={[0.35, 0.3, 14]} /><meshStandardMaterial color="#2a5a3a" /></mesh><B p={[0, 1.35, -2.4]} s={[0.03, 0.4, 0.03]} c="#222" />
      <B p={[0.3, 0.76, -2.3]} s={[0.4, 0.03, 0.55]} c="#e6dcc0" /><B p={[0.3, 0.8, -2.3]} s={[0.22, 0.02, 0.1]} c="#a81c26" />
      {[-2.2, -1.6, 2.0, 2.6].map((x, i) => <B key={i} p={[x, 1.0, -4.8]} s={[0.55, 2.0, 0.5]} c="#5a6068" />)}
      <Person look={look(140, {top: '#2a2a30', hair: 'cap', hairColor: '#171210', height: 1.08, build: 1.1})} pos={[0, 0.45, -3.2]} rotY={0} pose={{sit: true, armL: [-1.0, 0, 0.1, -1.2], armR: [-1.0, 0, 0.1, -1.2], headX: 0.3}} />
      <Person look={look(141, {top: '#6a5a8a', hair: 'short', height: 0.55})} pos={[-0.7, 0, -1.6]} rotY={0.7} pose={{talk: 0.4 + 0.4 * Math.abs(Math.sin(at * 8)), armL: [-0.3, 0, 0.15, -0.3]}} />
      <mesh position={[0.5, 0.62, -2.4]}><cylinderGeometry args={[0.025, 0.025, 0.1, 8]} /><meshStandardMaterial color="#c8ccd2" metalness={0.7} /></mesh>
    </>
  ),
};

// ---------- 7a. closed clinic ----------
const Clinic: Vig = {
  cam: (u) => ({pos: [0.4, 2.5, 7 - u * 0.4], look: [0, 1.4, -2.2], fov: 56}),
  Scene: ({u, at}) => (
    <>
      <Fog c="#8f95a3" n={10} f={50} />
      <hemisphereLight args={['#d6dcea', '#4a4540', 1.0]} /><directionalLight position={[-6, 10, 8]} intensity={1.8} color="#ffe6c4" />
      <Ground c="#6a6a70" />
      <B p={[0, 2.5, -3.2]} s={[10, 5, 0.4]} c="#b9b3a6" /><B p={[0, 1.1, -2.95]} s={[1.3, 2.2, 0.1]} c="#5a4a3a" />
      <B p={[0, 1.1, -2.88]} s={[0.07, 0.07, 0.07]} c="#d0b050" />
      <Lbl text={'DECRET\n770'} w={0.9} h={0.7} p={[0, 1.55, -2.85]} size={95} bg="#f2e6c8" fg="#a81c26" />
      <Lbl text="POLICLINICA" w={2.4} h={0.5} p={[0, 3.0, -2.98]} size={80} bg="#3a5a7a" fg="#fff" />
      {Array.from({length: 7}, (_, i) => <Person key={i} look={look(160 + i, {hair: i % 2 ? 'bun' : 'cap', top: ['#5a3a4a', '#3a4a5a', '#6a5a48'][i % 3]})} pos={[-2.2 + (i % 4) * 1.1 + (i > 3 ? 0.4 : 0), 0, -1.4 + Math.floor(i / 4) * 1.2]} rotY={Math.PI * 0.05 * (i % 2)} pose={{headX: 0.1 * (i % 2), armL: i % 3 === 0 ? [-0.9, 0, 0.1, -1.6] : undefined}} />)}
      <Breath p={[0.6, 1.6, -0.3]} at={at} />
    </>
  ),
};
// ---------- 7b. orphanage ----------
const Orphanage: Vig = {
  cam: (u) => ({pos: [0, 1.4, 4 - u * 0.3], look: [0, 0.9, -6], fov: 62}),
  Scene: ({u, at}) => (
    <>
      <Fog c="#1a1a20" n={3} f={22} />
      <hemisphereLight args={['#7a8498', '#1c1c20', 0.55]} /><pointLight position={[0, 2.6, -3]} intensity={16} distance={10} color="#e8e0c8" />
      <Room w={7} d={14} h={3} wall="#6a7078" floor="#3a3a3c" />
      {[-1, 1].map((s) => [0, 1, 2, 3].map((k) => <group key={`${s}${k}`} position={[s * 2.4, 0, -0.5 - k * 2.6]}><B p={[0, 0.3, 0]} s={[1.0, 0.1, 1.6]} c="#8a8a90" />{[[-0.5, -0.8], [0.5, -0.8], [-0.5, 0.8], [0.5, 0.8]].map(([x, z], i) => <B key={i} p={[x, 0.55, z]} s={[0.04, 0.6, 0.04]} c="#c8c8cc" />)}
        <Person look={look(180 + k + (s > 0 ? 5 : 0), {height: 0.5, hair: k % 2 ? 'short' : 'bun'})} pos={[0, 0.34, 0]} rotY={-s * 1.2 + Math.sin(at + k) * 0.1} pose={{sit: true, headX: 0.15 + 0.1 * Math.sin(at * 0.8 + k), armL: [-0.5, 0, 0.1, -0.8], armR: [-0.5, 0, 0.1, -0.8]}} /></group>))}
      <Person look={look(199, {top: '#d8d4c8', hair: 'bun'})} pos={[0, 0, -9]} rotY={0} pose={{walkAmt: 0}} />
    </>
  ),
};

// ---------- 8. Timisoara at night ----------
const Timisoara: Vig = {
  cam: (u) => ({pos: [0, 2.2, 3.5], look: [0, 1.4, -14], fov: 60}),
  Scene: ({u, at}) => {
    const flash = [1.9, 2.35, 3.2, 3.6].some((f) => u > f && u < f + 0.07) ? 1 : 0;
    const duck = ramp(u, 1.85, 2.4);
    return (
      <>
        <Fog c="#080a14" n={6} f={44} />
        <hemisphereLight args={['#4a5a88', '#1a1c24', 0.8 + flash * 1.5]} /><pointLight position={[0, 3, -9]} intensity={flash * 600} distance={40} color="#fff2cf" />
        <Ground c="#3a3d48" />
        {/* the Securitate trucks: headlights */}
        {[-3.5, 3.5].map((x) => <group key={x} position={[x, 0, -22]}><B p={[0, 1.2, 0]} s={[2.6, 2.4, 5]} c="#2a3a2a" />{[-0.8, 0.8].map((dx) => <mesh key={dx} position={[dx, 1.0, 2.55]}><sphereGeometry args={[0.2, 10, 8]} /><meshBasicMaterial color="#fffbe0" /></mesh>)}<spotLight position={[0, 1.1, 2.6]} angle={0.5} penumbra={0.5} intensity={900} distance={40} color="#fff6d8" target-position={[0, 1, 20]} /></group>)}
        {Array.from({length: 30}, (_, i) => { const r = seeded(i + 200); const x = (r() - 0.5) * 11, z = -2.5 - r() * 9; return (
          <group key={i}><Person look={look(210 + i, {top: ['#2a2a30', '#3a3a42', '#32303a'][i % 3]})} pos={[x, 0, z]} rotY={Math.PI} pose={{headX: -0.05, lean: duck * 0.35 * (i % 3 ? 1 : 0.5), armL: i % 4 === 0 ? [-2.4, 0, 0.3, -0.6] : undefined}} />
            {i % 5 === 0 && <><pointLight position={[x + 0.3, 1.1, z - 0.3]} intensity={3} distance={3} color="#ffb060" /><mesh position={[x + 0.3, 1.0, z - 0.3]}><sphereGeometry args={[0.04, 6, 6]} /><meshBasicMaterial color="#ffd080" /></mesh></>}</group>); })}
      </>
    );
  },
};

// ---------- 9. the buses that brought you in ----------
const Buses: Vig = {
  cam: (u) => ({pos: [1.4, 1.9, 4.2], look: [-1.5 + u * 0.1, 1.2, -6], fov: 64}),
  Scene: ({u, at}) => (
    <>
      <Fog c="#a2a8b5" n={14} f={80} />
      <hemisphereLight args={['#d6dcea', '#4a4540', 1.1]} /><directionalLight position={[8, 12, 6]} intensity={2.0} color="#ffe6c4" />
      <Ground />
      {[-9, -17].map((z, bi) => <group key={z} position={[-3.8, 0, z]}><B p={[0, 1.7, 0]} s={[2.5, 2.7, 8]} c={bi ? '#c8c0a0' : '#b0a880'} />
        {[-3, -1.5, 0, 1.5, 3].map((dz) => <B key={dz} p={[1.26, 2.1, dz]} s={[0.04, 0.8, 1.0]} c="#2a3446" />)}
        {[-2.8, 2.8].map((dz) => [-1.25, 1.25].map((dx) => <mesh key={`${dz}${dx}`} position={[dx, 0.5, dz]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.5, 0.5, 0.3, 14]} /><meshStandardMaterial color="#1a1a1e" /></mesh>))}</group>)}
      {Array.from({length: 10}, (_, i) => { const ph = ((at * 0.16 + i / 10) % 1); return <Person key={i} look={look(240 + i)} pos={[-2.2 + ph * 4.2, 0, -8 + ph * 8 - (i % 2) * 1.0]} rotY={0.4} pose={{walk: at * 5 + i, walkAmt: 0.45}} />; })}
      <Person look={look(260, {top: '#26262c', hair: 'cap', height: 1.1})} pos={[-0.9, 0, -3.2]} rotY={1.0} pose={{armR: [-1.4, 0.3, 0.3, -0.3], talk: 0.5 + 0.3 * Math.abs(Math.sin(at * 6))}} />
    </>
  ),
};

export const VIGS: Record<string, Vig[]> = {
  years: [Rally], debt: [Depot], ration: [Shop], heat: [Cold, Hospital], living: [NightQueue], sec: [Informer], decree: [Clinic, Orphanage], tim: [Timisoara], today: [Buses],
};
