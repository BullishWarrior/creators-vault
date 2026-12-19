// Smooth-sculpted version of the Brain Freeze rig: same proportions, same Face/Pose API,
// same toon outlines (via <Toon>), but rounded forms instead of faceted low-poly.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {V3} from '../det/util';
import {Face, Pose, Arm, REST} from './Char';

export type Look2 = {skin: string; skinD: string; hair: string; shirt: string; shirt2: string; pants: string; lips: string; beanie?: string; glasses?: boolean; curls?: boolean; hairStyle?: 'cap' | 'curly' | 'puffs' | 'balding'; top?: 'hoodie' | 'dress' | 'coat' | 'tee' | 'open'; nose?: number; socks?: string; jowls?: boolean; stubble?: string; bags?: boolean; lines?: boolean; goldTooth?: boolean; chain?: boolean; watch?: boolean; stripe?: string; pompom?: boolean; browT?: number; hatUp?: number; mouthY?: number; temple?: string; hairK?: number; iris?: string; noseLen?: number; bulk?: number; noBlush?: boolean; chest?: React.ReactNode};
export const MAYA2: Look2 = {skin: '#b0714a', skinD: '#935a38', hair: '#1a110c', shirt: '#7b5cff', shirt2: '#e9e3ff', pants: '#2b2b3a', lips: '#8e4a4a', beanie: '#ffc83d', glasses: true, curls: true};

const mix = (a: string, b: string, t: number) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), Math.max(0, Math.min(1, t))).getHexString();
// Optional material override (e.g. the Ink cel/hatch shader) supplied by the scene
export const MatCtx = React.createContext<null | ((c: string, ds?: boolean, x?: {stripe?: string; stub?: string}) => React.ReactElement)>(null);
const M: React.FC<{c: string; r?: number; ds?: boolean; stripe?: string; stub?: string}> = ({c, r = 0.55, ds, stripe, stub}) => { const o = React.useContext(MatCtx); return o ? o(c, ds, {stripe, stub}) : <meshStandardMaterial color={c} roughness={r} side={ds ? THREE.DoubleSide : THREE.FrontSide} />; };

// head: sphere sculpted into a soft cartoon skull — fuller cranium, tapered jaw, rounded chin, slight cheeks
const useHead = () => useMemo(() => {
  const g = new THREE.SphereGeometry(1, 72, 56);
  const p = g.attributes.position as THREE.BufferAttribute; const v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const down = Math.max(0, -v.y);              // 0 at equator → 1 at chin
    v.x *= 1 - 0.22 * down * down;               // jaw taper
    v.z *= 1 - 0.1 * down * down;
    if (v.z > 0) v.z += 0.06 * Math.exp(-((v.y + 0.25) ** 2) / 0.05) * Math.exp(-((Math.abs(v.x) - 0.45) ** 2) / 0.04); // cheeks
    if (v.z > 0 && v.y < -0.6) v.z += 0.05 * (down - 0.6);  // chin forward
    v.y *= 1.1;
    if (v.y > 0) v.z *= 1 + 0.04 * v.y;          // fuller back cranium
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
}, []);

const Eye2: React.FC<{x: number; f: Face; skin: string; lid: number; iris?: string}> = ({x, f, skin, lid, iris = '#3d2416'}) => {
  const R = 0.25 * f.bulge;
  const top = -1.5 + lid * 1.55, bot = 1.35 - Math.max(0, f.smile) * 0.25; // upper / lower lid angles
  return (
    <group position={[x, 0.2, 0.8]} rotation={[0, x * 0.35, 0]}>
      <mesh scale={[1, 1.08, 0.85]}><sphereGeometry args={[R, 32, 24]} /><M c="#fbfbf8" r={0.25} /></mesh>
      <group position={[f.lx * 0.09, f.ly * 0.09, R * 0.87]}>
        <mesh scale={[1, 1, 0.4]}><circleGeometry args={[0.13 * f.pupil + 0.04, 32]} /><meshStandardMaterial color={iris} roughness={0.3} /></mesh>
        <mesh position={[0, 0, 0.005]}><circleGeometry args={[0.07 * f.pupil + 0.02, 24]} /><meshBasicMaterial color="#0c0806" /></mesh>
        <mesh position={[0.04, 0.045, 0.01]}><circleGeometry args={[0.026, 12]} /><meshBasicMaterial color="#fff" /></mesh>
      </group>
      {/* upper lid */}
      <mesh rotation={[top, 0, 0]} scale={[1.08, 1.12, 1.05]}><sphereGeometry args={[R, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2]} /><M c={skin} ds /></mesh>
      {/* lower lid */}
      <mesh rotation={[bot + Math.PI / 2, 0, 0]} scale={[1.06, 1.08, 1.03]}><sphereGeometry args={[R, 32, 8, 0, Math.PI * 2, 0, 0.55]} /><M c={skin} ds /></mesh>
    </group>
  );
};

const Hand: React.FC<{c: string; side: 1 | -1; curl: number}> = ({c, side, curl}) => (
  <group position={[0, -0.82, 0]}>
    <mesh scale={[1, 1.05, 0.55]}><sphereGeometry args={[0.2, 24, 16]} /><M c={c} /></mesh>
    {[-0.1, -0.033, 0.033, 0.1].map((x, i) => (
      <group key={i} position={[x, -0.16, 0.02]} rotation={[curl, 0, 0]}>
        <mesh position={[0, -0.08, 0]}><capsuleGeometry args={[0.042, 0.13 - Math.abs(x) * 0.25, 6, 12]} /><M c={c} /></mesh>
      </group>
    ))}
    <group position={[side * -0.16, -0.02, 0.06]} rotation={[0.3, 0, side * 0.8]}>
      <mesh position={[0, -0.07, 0]}><capsuleGeometry args={[0.048, 0.1, 6, 12]} /><M c={c} /></mesh>
    </group>
  </group>
);

export const Hero2: React.FC<{face: Face; headRot?: V3; pose?: Pose; look: Look2; shake?: number; t?: number; hand?: React.ReactNode; rhand?: React.ReactNode; curl?: number; tears?: number}> = ({tears = 0, face: f, headRot = [0, 0, 0], pose = REST, look, shake = 0, t = 0, hand, rhand, curl = 0.35}) => {
  const head = useHead();
  const skin = mix(look.skin, '#9fd6f2', f.tint);
  const mw = 0.19 + 0.15 * f.wide, mh = 0.02 + 0.3 * f.open;
  const lid = Math.max(0, Math.min(1, f.lid));
  const sx = shake ? Math.sin(t * 90) * shake : 0, sy = shake ? Math.cos(t * 77) * shake : 0;
  const torso = useMemo(() => new THREE.LatheGeometry([[0.0, -0.78], [0.66, -0.78], [0.72, -0.5], [0.74, -0.1], [0.8, 0.35], [0.72, 0.62], [0.42, 0.78], [0.0, 0.8]].map(([x, y]) => new THREE.Vector2(x, y)), 40), []);
  const coatShell = useMemo(() => new THREE.LatheGeometry([[0.66, -0.78], [0.72, -0.5], [0.74, -0.1], [0.8, 0.35], [0.72, 0.62], [0.46, 0.8]].map(([x, y]) => new THREE.Vector2(x, y)), 40, 0.62, Math.PI * 2 - 1.24), []);
  const arm = (side: 1 | -1, a: Arm) => (
    <group position={[side * 0.86 * (look.bulk ?? 1), -1.42 - ((look.bulk ?? 1) - 1) * 0.6, 0]} rotation={[a.sh[0], a.sh[1], a.sh[2] * side]}>
      <mesh><sphereGeometry args={[0.22, 24, 18]} /><M c={look.shirt} r={0.85} stripe={look.stripe} /></mesh>
      <mesh position={[0, -0.42, 0]}><capsuleGeometry args={[0.215, 0.6, 8, 20]} /><M c={look.shirt} r={0.85} stripe={look.stripe} /></mesh>
      <group position={[0, -0.85, 0]} rotation={[a.el, 0, 0]}>
        <mesh position={[0, -0.12, 0]}><capsuleGeometry args={[0.2, 0.18, 8, 20]} /><M c={look.shirt} r={0.85} stripe={look.stripe} /></mesh>
        <mesh position={[0, -0.3, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.17, 0.05, 10, 24]} /><M c={look.shirt2} r={0.9} /></mesh>
        <mesh position={[0, -0.5, 0]}><capsuleGeometry args={[0.13, 0.3, 8, 16]} /><M c={look.skin} /></mesh>
        {look.watch && side === -1 && <group position={[0, -0.6, 0]}>
          <mesh rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.14, 0.045, 10, 28]} /><M c="#f2c23a" /></mesh>
          <group position={[0, 0, 0.15]}>
            <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.13, 0.13, 0.06, 28]} /><M c="#f2c23a" /></mesh>
            <mesh position={[0, 0, 0.032]}><circleGeometry args={[0.09, 24]} /><meshBasicMaterial color="#1c2a44" /></mesh>
            {[...Array(10)].map((_, i) => { const a = (i / 10) * Math.PI * 2; return <mesh key={i} position={[Math.cos(a) * 0.112, Math.sin(a) * 0.112, 0.04]}><icosahedronGeometry args={[0.022, 0]} /><meshBasicMaterial color="#ffffff" /></mesh>; })}
          </group>
        </group>}
        {(side === 1 ? rhand : hand) ?? <Hand c={look.skin} side={side} curl={curl} />}
      </group>
    </group>
  );
  return (
    <group position={[sx, sy, 0]}>
      <group rotation={headRot as unknown as THREE.Euler}>
        <mesh geometry={head}><M c={skin} r={0.5} stub={look.stubble} /></mesh>
        {look.jowls && <>
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.55, -0.58, 0.46]} scale={[0.75, 0.95, 0.6]}><sphereGeometry args={[0.3, 28, 20]} /><M c={skin} stub={look.stubble} /></mesh>)}
          <mesh position={[0, -0.96, 0.38]} scale={[1.15, 0.45, 0.75]}><sphereGeometry args={[0.36, 28, 20]} /><M c={skin} stub={look.stubble} /></mesh>
        </>}
        {look.bags && [-1, 1].map((s) => <mesh key={s} position={[s * 0.36, 0.0, 0.93]} rotation={[0.2, s * 0.35, Math.PI]} scale={[1, 0.55, 1]}><torusGeometry args={[0.21, 0.04, 8, 24, Math.PI]} /><M c={look.skinD} /></mesh>)}
        {look.lines && <>
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.33, -0.4, 0.97]} rotation={[0.1, s * 0.3, s * 0.3]}><capsuleGeometry args={[0.011, 0.16, 4, 8]} /><M c={look.skinD} /></mesh>)}
          {[-1, 1].map((s) => [0, 1].map((k) => <mesh key={`${s}${k}`} position={[s * 0.7, 0.22 - k * 0.1, 0.72]} rotation={[0, s * 0.8, s * (0.2 - k * 0.45)]}><capsuleGeometry args={[0.016, 0.12, 4, 8]} /><M c={look.skinD} /></mesh>))}
        </>}
        {/* ears */}
        {[-1, 1].map((s) => <group key={s} position={[s * 0.96, 0.02, -0.02]} rotation={[0, s * 0.5, 0]}>
          <mesh scale={[0.45, 1, 0.75]}><sphereGeometry args={[0.24, 24, 16]} /><M c={look.skinD} /></mesh>
          <mesh position={[s * 0.03, 0, 0.06]} scale={[0.25, 0.6, 0.4]}><sphereGeometry args={[0.22, 16, 12]} /><M c={mix(look.skinD, '#000', 0.25)} /></mesh>
        </group>)}
        {/* nose: bridge + rounded bulb + nostril wings */}
        <group position={[0, -0.1 + ((look.nose ?? 1) - 1) * 0.16, 0.95]} scale={[look.nose ?? 1, (look.nose ?? 1) * (1 + ((look.noseLen ?? 1) - 1) * 0.5), (look.nose ?? 1) * (look.noseLen ?? 1)]}><group position={[0, 0.1, -0.95]}>
        <mesh position={[0, 0.02, 0.98]} rotation={[0.25, 0, 0]} scale={[0.55, 1, 0.55]}><capsuleGeometry args={[0.1, 0.18, 8, 16]} /><M c={skin} /></mesh>
        <mesh position={[0, -0.12, 1.06]}><sphereGeometry args={[0.15, 28, 20]} /><M c={mix(skin, '#c0504a', 0.12)} /></mesh>
        {[-1, 1].map((s) => <mesh key={s} position={[s * 0.12, -0.16, 1.0]}><sphereGeometry args={[0.075, 16, 12]} /><M c={skin} /></mesh>)}
        </group></group>
        {tears > 0 && [-1, 1].map((s) => [0, 1].map((k) => { const ph = (t * 1.3 + k * 0.5 + (s > 0 ? 0.25 : 0)) % 1; return <mesh key={`${s}${k}`} position={[s * (0.5 + ph * 0.08), -0.02 - ph * 0.9, 0.92 - ph * 0.15]} scale={[tears * 0.8, tears * 1.1, tears * 0.8]}><sphereGeometry args={[0.07, 14, 10]} /><M c="#8fd8ff" /></mesh>; }))}
        {/* cheeks blush */}
        {!look.noBlush && [-1, 1].map((s) => <mesh key={s} position={[s * 0.52, -0.22, 0.86]} rotation={[0, s * 0.55, 0]}><circleGeometry args={[0.15, 24]} /><meshBasicMaterial color="#ff7a7a" transparent opacity={0.18 + Math.max(0, f.smile) * 0.12} depthWrite={false} /></mesh>)}
        <Eye2 x={-0.36} f={f} skin={skin} lid={lid} iris={look.iris} /><Eye2 x={0.36} f={f} skin={skin} lid={lid} iris={look.iris} />
        {look.glasses && <group position={[0, 0.2, 1.0]}>
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.37, 0, 0]} scale={[1, 0.92, 1]}><torusGeometry args={[0.28, 0.032, 12, 40]} /><M c="#15100d" r={0.3} /></mesh>)}
          <mesh position={[0, 0.03, 0.02]} rotation={[0, 0, Math.PI / 2]}><capsuleGeometry args={[0.02, 0.14, 4, 8]} /><M c="#15100d" r={0.3} /></mesh>
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.75, 0.02, -0.4]} rotation={[Math.PI / 2, 0, 0]}><capsuleGeometry args={[0.022, 0.8, 4, 8]} /><M c="#15100d" r={0.3} /></mesh>)}
        </group>}
        {/* brows: arched capsules */}
        {[-1, 1].map((s) => { const b = s < 0 ? f.brow : f.browR ?? f.brow; return (
          <group key={s} position={[s * 0.37, (look.beanie ? (look.hatUp ? 0.5 : 0.52) : 0.58) + b * (look.beanie ? (look.hatUp ? 0.09 : 0.1) : 0.22), 0.93]} rotation={[-0.25, s * 0.3, s * -f.tilt]}>
            <mesh rotation={[0, 0, Math.PI / 2 + s * 0.12]} scale={[1, 1, 0.7]}><capsuleGeometry args={[0.05 * (look.browT ?? 1), 0.28, 6, 12]} /><M c={look.hair} r={0.8} /></mesh>
          </group>); })}
        {/* mouth */}
        <group position={[0, look.mouthY ?? -0.47, 0.93 - ((look.mouthY ?? -0.47) + 0.47) * 0.4]} rotation={[-0.2, 0, 0]}>
          {f.open > 0.08 ? <>
            <mesh scale={[mw, mh, 0.12]}><sphereGeometry args={[1, 32, 20]} /><meshStandardMaterial color="#3a0b14" roughness={0.6} /></mesh>
            <mesh position={[0, -mh * 0.45 + f.tongue * mh * 1.1, 0.04]} scale={[mw * 0.6, mh * 0.4, 0.08]}><sphereGeometry args={[1, 20, 14]} /><M c="#e77a8a" /></mesh>
            <mesh position={[0, mh * 0.7, 0.06]} scale={[mw * 0.62, 0.06, 0.04]}><sphereGeometry args={[1, 16, 10]} /><M c="#fbf8f2" r={0.2} /></mesh>
            {look.goldTooth && <mesh position={[mw * 0.25, mh * 0.66, 0.1]}><boxGeometry args={[0.06, 0.07, 0.03]} /><M c="#f2c23a" /></mesh>}
            <mesh scale={[mw * 1.05, mh * 1.05 + 0.03, 1]} position={[0, 0, 0.1]}><torusGeometry args={[1, 0.08, 12, 40]} /><M c={look.lips} /></mesh>
          </> : <mesh position={[0, f.smile * -0.03, 0.1]} rotation={[0, 0, f.smile >= 0 ? Math.PI : 0]} scale={[mw * 1.1, 0.04 + 0.26 * Math.abs(f.smile), 1]}><torusGeometry args={[1, 0.1, 12, 32, Math.PI]} /><M c={look.lips} /></mesh>}
        </group>
        {/* hair: smooth cap + clumps */}
        {look.beanie && look.hairStyle === 'balding' && [-1, 1].map((s) => <mesh key={s} position={[s * 0.9, 0.2, -0.1]} scale={[0.3, 0.75, 0.7]}><sphereGeometry args={[0.5, 24, 16]} /><M c={look.hair} r={0.9} /></mesh>)}
        {look.lines && look.hatUp && [-0.2, 0.2].map((x, i) => <mesh key={i} position={[x * 1.3, 0.7 + Math.abs(x) * 0.05, 0.79]} rotation={[-0.6, x * 1.2, Math.PI / 2 + x * 0.6]}><capsuleGeometry args={[0.016, 0.3, 4, 8]} /><M c={look.skinD} /></mesh>)}
        {look.beanie ? <group position={[0, look.hatUp ?? 0, 0]}>
          {look.curls && [-1, 1].map((s) => [0, 1, 2].map((k) => <mesh key={`${s}${k}`} position={[s * (0.9 - k * 0.05), 0.42 - k * 0.2, -0.15 - k * 0.12]}><sphereGeometry args={[0.17, 18, 14]} /><M c={look.hair} r={0.85} /></mesh>))}
          <mesh scale={[1.07, 1.17, 1.07]} position={[0, 0.02, -0.01]}><sphereGeometry args={[1, 48, 24, 0, Math.PI * 2, 0, 1.05]} /><M c={look.beanie} r={0.95} /></mesh>
          <mesh position={[0, 0.74, -0.01]} rotation={[-0.06, 0, 0]}><cylinderGeometry args={[0.9, 0.97, 0.3, 56, 1, true]} /><M c={mix(look.beanie!, '#000', 0.1)} r={0.95} ds /></mesh>
          {look.pompom !== false && <mesh position={[0, 1.27, -0.05]}><icosahedronGeometry args={[0.22, 4]} /><M c="#fff6e6" r={1} /></mesh>}
        </group> : look.hairStyle === 'curly' ? <>
          <mesh position={[0, 0.16, -0.06]} rotation={[-0.32, 0, 0]} scale={1.07}><sphereGeometry args={[1, 48, 24, 0, Math.PI * 2, 0, 1.25]} /><M c={look.hair} r={0.9} /></mesh>
          {Array.from({length: 34}).map((_, i) => { const u = (i * 2.399) % (Math.PI * 2), v = 0.15 + (i / 34) * 1.05; const r = 1.1; return <mesh key={i} position={[Math.sin(v) * Math.sin(u) * r, 0.16 + Math.cos(v) * r * 1.05, Math.sin(v) * Math.cos(u) * r - 0.06]}><icosahedronGeometry args={[0.15 + (i % 3) * 0.02, 2]} /><M c={look.hair} r={0.9} /></mesh>; }).filter((_, i) => { const u = (i * 2.399) % (Math.PI * 2), v = 0.15 + (i / 34) * 1.05; return !(Math.cos(u) > 0.35 && v > 0.75); })}
        </> : look.hairStyle === 'puffs' ? <>
          <mesh position={[0, 0.16, -0.06]} rotation={[-0.32, 0, 0]} scale={1.06}><sphereGeometry args={[1, 48, 24, 0, Math.PI * 2, 0, 1.25]} /><M c={look.hair} r={0.9} /></mesh>
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.82, 0.95, -0.2]}><icosahedronGeometry args={[0.42, 3]} /><M c={look.hair} r={0.9} /></mesh>)}
        </> : look.hairStyle === 'balding' ? <>
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.86, 0.25, -0.25]} scale={[0.35, 0.6, 0.8]}><sphereGeometry args={[0.6, 24, 16]} /><M c={look.hair} r={0.9} /></mesh>)}
          {look.temple && [-1, 1].map((s) => <mesh key={s} position={[s * 0.93, 0.12, 0.12]} scale={[0.25, 0.42, 0.35]}><sphereGeometry args={[0.6, 20, 14]} /><M c={look.temple!} r={0.9} /></mesh>)}
          <mesh position={[0, 0.3, -0.6]} scale={[1, 0.6, 0.5]}><sphereGeometry args={[0.85, 24, 16]} /><M c={look.hair} r={0.9} /></mesh>
          {[-0.2, 0, 0.2].map((x, i) => <mesh key={i} position={[x, 1.08 + ((look.hairK ?? 1) - 1) * 0.12, 0.1]} rotation={[0.3 - ((look.hairK ?? 1) - 1) * 0.8, 0, x * (look.hairK ?? 1)]} scale={[0.8, 0.3 * (look.hairK ?? 1), 1.4]}><sphereGeometry args={[0.12, 12, 8]} /><M c={look.hair} r={0.9} /></mesh>)}
        </> : <>
          <mesh position={[0, 0.14, -0.05]} rotation={[-0.3, 0, 0]} scale={1.06}><sphereGeometry args={[1, 48, 24, 0, Math.PI * 2, 0, 1.3]} /><M c={look.hair} r={0.7} /></mesh>
          {[-0.45, -0.15, 0.15, 0.45].map((x, i) => <mesh key={i} position={[x, 0.86, 0.5]} rotation={[0.9, 0, -x * 0.6]} scale={[1, 1.5, 0.7]}><sphereGeometry args={[0.2, 18, 14]} /><M c={look.hair} r={0.7} /></mesh>)}
        </>}
        {f.tint > 0.15 && <mesh scale={[1.03, 1.14, 1.0]}><icosahedronGeometry args={[1, 2]} /><meshBasicMaterial color="#cfeeff" wireframe transparent opacity={0.25 * f.tint} /></mesh>}
      </group>
      {/* neck */}
      <mesh position={[0, -1.12, 0]}><cylinderGeometry args={[0.28, 0.33, 0.5, 24]} /><M c={look.skinD} /></mesh>
      <group rotation={[pose.lean ?? 0, 0, 0]}>
        <mesh geometry={torso} position={[0, -2.08, 0]} scale={[look.bulk ?? 1, 1, 0.66 * (1 + ((look.bulk ?? 1) - 1) * 0.6)]}><M c={look.top === 'open' ? look.shirt2 : look.shirt} r={0.85} stripe={look.stripe} /></mesh>
        {look.top === 'open' && <mesh geometry={coatShell} position={[0, -2.08, 0]} scale={[(look.bulk ?? 1) * 1.05, 1.01, 0.66 * (1 + ((look.bulk ?? 1) - 1) * 0.6) * 1.08]}><M c={look.shirt} r={0.85} ds /></mesh>}
        {((look.top ?? 'hoodie') === 'hoodie' || look.top === 'tee') && <>
        {look.top !== 'tee' && <>
        <mesh position={[0, -1.32, -0.12]} rotation={[Math.PI / 2 - 0.25, 0, 0]} scale={[1, 0.8, 1]}><torusGeometry args={[0.42, 0.14, 14, 40]} /><M c={look.shirt} r={0.85} stripe={look.stripe} /></mesh>
        {[-1, 1].map((s) => <group key={s} position={[s * 0.15, -1.55, 0.5]}>
          <mesh position={[0, -0.22, 0]}><capsuleGeometry args={[0.022, 0.4, 4, 8]} /><M c={look.shirt2} /></mesh>
          <mesh position={[0, -0.46, 0]}><capsuleGeometry args={[0.032, 0.06, 4, 8]} /><M c="#c9c2e6" /></mesh>
        </group>)}
        <mesh position={[0, -2.42, 0.5]} rotation={[-0.08, 0, 0]} scale={[1, 0.45, 0.15]}><sphereGeometry args={[0.5, 32, 16]} /><M c={mix(look.shirt, '#000', 0.08)} r={0.85} /></mesh>
        </>}
        {look.top === 'tee' && <mesh position={[0, -1.33, 0]} rotation={[Math.PI / 2, 0, 0]} scale={[1, 0.75, 1]}><torusGeometry args={[0.36, 0.06, 10, 32]} /><M c={look.stripe ?? look.shirt2} /></mesh>}
        <mesh position={[0, -2.88, 0]} scale={[1, 1, 0.66]}><cylinderGeometry args={[0.66, 0.68, 0.18, 40]} /><M c={look.shirt2} r={0.9} /></mesh>
        {[-1, 1].map((s) => <mesh key={s} position={[s * 0.32, -3.35, 0]}><capsuleGeometry args={[0.32, 0.6, 8, 20]} /><M c={look.pants} r={0.85} /></mesh>)}
        </>}
        {look.top === 'dress' && <>
          {/* white peter-pan collar */}
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.24, -1.36, 0.36]} rotation={[-0.9, 0, s * 0.5]} scale={[1, 0.65, 0.2]}><sphereGeometry args={[0.3, 24, 14]} /><M c={look.shirt2} /></mesh>)}
          {[0, 1, 2].map((k) => <mesh key={k} position={[0, -1.75 - k * 0.3, 0.52]}><sphereGeometry args={[0.045, 12, 8]} /><M c={look.shirt2} /></mesh>)}
          <mesh position={[0, -2.75, 0]} scale={[1, 1, 0.7]}><cylinderGeometry args={[0.74, 0.7, 0.14, 40]} /><M c={mix(look.shirt, '#000', 0.25)} /></mesh>
          {/* skirt */}
          <mesh position={[0, -3.25, 0]} scale={[1, 1, 0.72]}><cylinderGeometry args={[0.72, 0.95, 0.9, 40]} /><M c={look.shirt} /></mesh>
          {[-1, 1].map((s) => <group key={s} position={[s * 0.3, -3.7, 0]}>
            <mesh position={[0, -0.35, 0]}><capsuleGeometry args={[0.13, 0.55, 8, 16]} /><M c={look.skin} /></mesh>
            <mesh position={[0, -0.72, 0]}><cylinderGeometry args={[0.15, 0.14, 0.22, 20]} /><M c={look.socks ?? '#f4f1ea'} /></mesh>
            <mesh position={[0, -0.88, 0.1]} scale={[1, 0.6, 1.5]}><sphereGeometry args={[0.17, 20, 12]} /><M c="#18120f" /></mesh>
          </group>)}
        </>}
        {look.top === 'coat' && <>
          {/* shirt + tie visible in the V, coat lapels */}
          <mesh position={[0, -1.6, 0.47]} rotation={[-0.15, 0, 0]} scale={[0.5, 0.7, 0.1]}><sphereGeometry args={[0.5, 20, 12]} /><M c={look.shirt2} /></mesh>
          <mesh position={[0, -1.72, 0.54]} rotation={[-0.1, 0, 0]}><boxGeometry args={[0.11, 0.55, 0.04]} /><M c={look.pants} /></mesh>
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.24, -1.7, 0.5]} rotation={[-0.15, 0, s * -0.35]}><boxGeometry args={[0.12, 0.85, 0.06]} /><M c={mix(look.shirt, '#000', 0.12)} /></mesh>)}
          <mesh position={[-0.42, -2.3, 0.52]}><boxGeometry args={[0.32, 0.05, 0.04]} /><M c={mix(look.shirt, '#000', 0.2)} /></mesh>
          <mesh position={[0, -3.25, 0]} scale={[1, 1, 0.68]}><cylinderGeometry args={[0.72, 0.8, 0.9, 40]} /><M c={look.shirt} /></mesh>
          {[-1, 1].map((s) => <mesh key={s} position={[s * 0.32, -3.95, 0]}><capsuleGeometry args={[0.28, 0.5, 8, 20]} /><M c={look.pants} r={0.85} /></mesh>)}
        </>}
        {look.top === 'open' && <>
          <mesh position={[0, -1.33, 0.02]} rotation={[Math.PI / 2, 0, 0]} scale={[1, 0.75, 1]}><torusGeometry args={[0.34, 0.08, 10, 32]} /><M c={mix(look.shirt2, '#000', 0.2)} /></mesh>
          {/* coat collar turned up at the back */}
          <mesh position={[0, -1.3, -0.12]} rotation={[Math.PI / 2 - 0.3, 0, 0]} scale={[(look.bulk ?? 1) * 1.1, 0.85, 1]}><torusGeometry args={[0.45, 0.11, 10, 36, Math.PI * 1.4]} /><M c={mix(look.shirt, '#000', 0.1)} /></mesh>
          {look.chest}
          <mesh position={[0, -3.0, 0]} scale={[(look.bulk ?? 1) * 0.95, 1, 0.62]}><cylinderGeometry args={[0.7, 0.7, 0.3, 32]} /><M c={mix(look.shirt2, '#000', 0.2)} /></mesh>
          <mesh position={[0, -3.3, 0]} scale={[look.bulk ?? 1, 1, 0.68]}><cylinderGeometry args={[0.8, 0.86, 0.9, 40, 1, true, 0.62, Math.PI * 2 - 1.24]} /><M c={look.shirt} ds /></mesh>
          <mesh position={[0, -3.3, 0]} scale={[(look.bulk ?? 1) * 0.9, 1, 0.6]}><cylinderGeometry args={[0.74, 0.74, 0.9, 32]} /><M c={look.pants} /></mesh>
          {[-1, 1].map((s) => <group key={s} position={[s * 0.32, -3.95, 0]}>
            <mesh><capsuleGeometry args={[0.28, 0.5, 8, 20]} /><M c={look.pants} r={0.85} /></mesh>
            <mesh position={[0, -0.55, 0.14]} scale={[1, 0.55, 1.6]}><sphereGeometry args={[0.26, 20, 12]} /><M c="#18120f" /></mesh>
          </group>)}
        </>}
        {look.chain && <group>
          {[...Array(26)].map((_, i) => { const a = -1.5 + (i / 25) * 3.0; return <mesh key={i} position={[Math.sin(a) * 0.5, -1.38 - (1 - Math.cos(a)) * -0.05 - Math.cos(a) * 0.34, 0.18 + Math.cos(a) * 0.38]} rotation={[0, a, i % 2 ? 0 : Math.PI / 2]}><torusGeometry args={[0.045, 0.018, 6, 12]} /><M c="#f2c23a" /></mesh>; })}
          <group position={[0, -1.86, 0.6]} rotation={[0.25, 0, 0]}><mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.15, 0.15, 0.05, 28]} /><M c="#f2c23a" /></mesh><mesh position={[0, 0, 0.03]}><icosahedronGeometry args={[0.06, 0]} /><meshBasicMaterial color="#ffffff" /></mesh></group>
        </group>}
        {arm(-1, pose.armL)}{arm(1, pose.armR)}
      </group>
    </group>
  );
};
