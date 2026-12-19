import React from 'react';
import * as THREE from 'three';
import {V3} from '../det/util';

export type Face = {open: number; wide: number; smile: number; lid: number; bulge: number; lx: number; ly: number; brow: number; tilt: number; pupil: number; tint: number; tongue: number; browR?: number};
export const NEUTRAL: Face = {open: 0, wide: 0.3, smile: 0.2, lid: 0.15, bulge: 1, lx: 0, ly: 0, brow: 0, tilt: 0, pupil: 1, tint: 0, tongue: 0};
export type Arm = {sh: [number, number, number]; el: number};
export type Pose = {armL: Arm; armR: Arm; lean?: number};
export const REST: Pose = {armL: {sh: [0.1, 0, 0.22], el: -0.25}, armR: {sh: [0.1, 0, -0.22], el: -0.25}};

const D_SKIN = '#f6a869', D_SKIN_D = '#dc8a52', D_HAIR = '#2a1a12', D_SHIRT = '#f0693a';
export type Look = {skin: string; skinD: string; hair: string; shirt: string; pants: string; beanie?: string; glasses?: boolean};
export const MAYA: Look = {skin: '#a8683f', skinD: '#8a4f2e', hair: '#1c120d', shirt: '#7b5cff', pants: '#2b2b3a', beanie: '#ffc83d', glasses: true};
const mix = (a: string, b: string, t: number) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), Math.max(0, Math.min(1, t))).getHexString();

const Eye: React.FC<{x: number; f: Face; skin: string; lidV: number; ghost: number}> = ({x, f, skin, lidV, ghost}) => {
  const R = 0.27 * f.bulge;
  const a = -1.45 + lidV * 2.95;
  return (
    <group position={[x, 0.22, 0.8]}>
      <mesh scale={[1, 1.05, 0.9]}><sphereGeometry args={[R, 18, 14]} /><meshStandardMaterial color="#fbfbf6" roughness={0.35} transparent={ghost < 1} opacity={ghost} /></mesh>
      <mesh position={[f.lx * 0.1, f.ly * 0.1, R * 0.8]}><sphereGeometry args={[0.1 * f.pupil + 0.04, 12, 10]} /><meshStandardMaterial color="#14100e" roughness={0.2} /></mesh>
      <mesh position={[f.lx * 0.1 + 0.035, f.ly * 0.1 + 0.04, R * 0.8 + 0.07]}><sphereGeometry args={[0.028, 8, 6]} /><meshBasicMaterial color="#fff" /></mesh>
      <mesh rotation={[a, 0, 0]} scale={1.1}><sphereGeometry args={[R * 1.03, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshStandardMaterial color={skin} flatShading side={THREE.DoubleSide} transparent={ghost < 1} opacity={ghost} /></mesh>
    </group>
  );
};

export const Hero: React.FC<{face: Face; headRot?: V3; pose?: Pose; look?: Look; ghost?: number; showBody?: boolean; shake?: number; t?: number; children?: React.ReactNode; hand?: React.ReactNode; rhand?: React.ReactNode}> = ({face, headRot = [0, 0, 0], pose = REST, look, ghost = 1, showBody = true, shake = 0, t = 0, hand, rhand}) => {
  const f = face;
  const SKIN = look?.skin ?? D_SKIN, SKIN_D = look?.skinD ?? D_SKIN_D, HAIR = look?.hair ?? D_HAIR, SHIRT = look?.shirt ?? D_SHIRT, PANTS = look?.pants ?? '#2a3d66';
  const skin = mix(SKIN, '#9fd6f2', f.tint);
  const mw = 0.2 + 0.15 * f.wide, mh = 0.025 + 0.3 * f.open;
  const lidV = Math.max(0, Math.min(1, f.lid));
  const sx = shake ? Math.sin(t * 90) * shake : 0, sy = shake ? Math.cos(t * 77) * shake : 0;
  const op = ghost;
  const sk = (c: string) => <meshStandardMaterial color={op < 1 ? '#bfe6ff' : c} flatShading roughness={0.4} transparent={op < 1} opacity={op < 1 ? 0.35 : 1} depthWrite={op >= 1} />;
  const arm = (side: 1 | -1, a: Arm) => (
    <group position={[side * 0.98, -1.35, 0]} rotation={[a.sh[0], a.sh[1], a.sh[2] * side]}>
      <mesh position={[0, -0.45, 0]}><capsuleGeometry args={[0.2, 0.7, 4, 10]} /><meshStandardMaterial color={SHIRT} flatShading roughness={0.8} /></mesh>
      <group position={[0, -0.9, 0]} rotation={[a.el, 0, 0]}>
        <mesh position={[0, -0.4, 0]}><capsuleGeometry args={[0.17, 0.6, 4, 10]} /><meshStandardMaterial color={SKIN} flatShading roughness={0.7} /></mesh>
        <mesh position={[0, -0.85, 0]}><icosahedronGeometry args={[0.24, 1]} /><meshStandardMaterial color={SKIN} flatShading roughness={0.7} /></mesh>
        {side === 1 ? rhand : hand}
      </group>
    </group>
  );
  return (
    <group position={[sx, sy, 0]}>
      <group rotation={headRot as unknown as THREE.Euler}>
        <mesh scale={[1, 1.1, 0.98]}><icosahedronGeometry args={[1, 2]} />{sk(skin)}</mesh>
        <mesh position={[0, 0.12, -0.05]} rotation={[-0.25, 0, 0]}><sphereGeometry args={[1.09, 10, 8, 0, Math.PI * 2, 0, 1.38]} /><meshStandardMaterial color={HAIR} flatShading roughness={0.8} transparent={op < 1} opacity={op} /></mesh>
        {!look?.beanie && <mesh position={[0.1, 1.2, 0.28]} rotation={[0.5, 0, -0.35]}><coneGeometry args={[0.22, 0.5, 5]} /><meshStandardMaterial color={HAIR} flatShading /></mesh>}
        {[-1, 1].map((s) => <mesh key={s} position={[s * 1.0, -0.02, 0]} scale={[0.5, 1, 0.8]}><icosahedronGeometry args={[0.24, 1]} />{sk(SKIN_D)}</mesh>)}
        <mesh position={[0, -0.06, 0.98]} rotation={[Math.PI / 2, 0, 0]}><coneGeometry args={[0.13, 0.32, 5]} />{sk(skin)}</mesh>
        {op >= 1 && look?.beanie && <group>
          <mesh position={[0, 0.3, -0.02]}><sphereGeometry args={[1.12, 12, 9, 0, Math.PI * 2, 0, 1.0]} /><meshStandardMaterial color={look.beanie} flatShading roughness={0.9} /></mesh>
          <mesh position={[0, 0.88, 0.02]} rotation={[Math.PI / 2 - 0.1, 0, 0]}><torusGeometry args={[0.95, 0.15, 6, 20]} /><meshStandardMaterial color={look.beanie} flatShading roughness={0.9} /></mesh>
          <mesh position={[0, 1.38, -0.1]}><icosahedronGeometry args={[0.24, 1]} /><meshStandardMaterial color="#fff" flatShading /></mesh>
        </group>}
        {op >= 1 && look?.glasses && [-1, 1].map((s) => <mesh key={s} position={[s * 0.37, 0.22, 0.97]}><torusGeometry args={[0.27, 0.03, 6, 20]} /><meshStandardMaterial color="#14100e" /></mesh>)}
        {op >= 1 && look?.glasses && <mesh position={[0, 0.25, 0.98]}><boxGeometry args={[0.2, 0.035, 0.035]} /><meshStandardMaterial color="#14100e" /></mesh>}
        {op >= 1 && <><Eye x={-0.37} f={f} skin={skin} lidV={lidV} ghost={op} /><Eye x={0.37} f={f} skin={skin} lidV={lidV} ghost={op} /></>}
        {op >= 1 && [-1, 1].map((s) => <mesh key={s} position={[s * 0.38, 0.6 + (s < 0 ? f.brow : f.browR ?? f.brow) * 0.25, 0.9]} rotation={[-0.15, 0, s * f.tilt * -1]}><boxGeometry args={[0.38, 0.08, 0.08]} /><meshStandardMaterial color={HAIR} flatShading /></mesh>)}
        {op >= 1 && <group position={[0, -0.42, 0.93]}>
          {f.open > 0.1 ? <>
            <mesh scale={[mw, mh, 0.1]}><sphereGeometry args={[1, 18, 14]} /><meshStandardMaterial color="#3a0b14" roughness={0.6} /></mesh>
            <mesh position={[0, -mh * 0.45 + f.tongue * mh * 1.2, 0.03]} scale={[mw * 0.62, mh * 0.42, 0.08]}><sphereGeometry args={[1, 12, 10]} /><meshStandardMaterial color="#ee7c8e" roughness={0.5} /></mesh>
            <mesh position={[0, mh * 0.72, 0.075]}><boxGeometry args={[mw * 1.2, 0.07, 0.03]} /><meshStandardMaterial color="#fff" /></mesh>
            <mesh scale={[mw * 1.04, mh * 1.04, 1]} position={[0, 0, 0.1]}><torusGeometry args={[1, 0.1, 6, 24]} /><meshStandardMaterial color="#c24a54" roughness={0.6} /></mesh>
          </> : <mesh position={[0, f.smile * -0.04, 0.1]} rotation={[0, 0, f.smile >= 0 ? Math.PI : 0]} scale={[mw * 1.1, 0.04 + 0.28 * Math.abs(f.smile), 1]}><torusGeometry args={[1, 0.11, 6, 18, Math.PI]} /><meshStandardMaterial color="#b8454f" roughness={0.6} /></mesh>}
        </group>}
        {f.tint > 0.15 && <mesh position={[0, 0.2, 0]} scale={[1.03, 1.12, 1.0]}><icosahedronGeometry args={[1, 1]} /><meshBasicMaterial color="#cfeeff" wireframe transparent opacity={0.25 * f.tint} /></mesh>}
      </group>
      <mesh position={[0, -1.15, 0]}><cylinderGeometry args={[0.32, 0.38, 0.5, 8]} />{sk(SKIN_D)}</mesh>
      {showBody && <group rotation={[pose.lean ?? 0, 0, 0]}>
        <mesh position={[0, -1.95, 0]}><boxGeometry args={[1.6, 1.5, 0.95]} /><meshStandardMaterial color={SHIRT} flatShading roughness={0.85} /></mesh>
        <mesh position={[0, -1.3, 0.05]}><boxGeometry args={[0.78, 0.2, 0.9]} /><meshStandardMaterial color="#fff2e6" flatShading /></mesh>
        <mesh position={[0, -2.95, 0]}><boxGeometry args={[1.5, 0.7, 0.9]} /><meshStandardMaterial color={PANTS} flatShading /></mesh>
        {arm(-1, pose.armL)}{arm(1, pose.armR)}
      </group>}
    </group>
  );
};
