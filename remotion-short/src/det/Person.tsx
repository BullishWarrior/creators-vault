import React from 'react';
import {RoundedBox} from '@react-three/drei';
import {NameTag, V3} from './util';

// Sculpted, rounded stylised character. Origin at feet, facing +z.
export type Look = {
  skin: string; top: string; pants: string; shirt?: string; tie?: string;
  hair: 'short' | 'afro' | 'bald' | 'bun' | 'cap'; hairColor: string;
  glasses?: boolean; mustache?: boolean; height?: number; build?: number;
};
// arm: [shoulderForward(-)/back(+), shoulderYaw, shoulderOut, elbowBend(-)]
export type Arm = [number, number, number, number];
export type Pose = {
  walk?: number; walkAmt?: number; sit?: boolean; lean?: number;
  headX?: number; headY?: number; eyeL?: number; eyeR?: number; brow?: number; smile?: number; talk?: number;
  armL?: Arm; armR?: Arm;
};

const Mat: React.FC<{c: string; r?: number}> = ({c, r = 0.75}) => <meshStandardMaterial color={c} roughness={r} />;

const Limb: React.FC<{len: number; r: number; c: string}> = ({len, r, c}) => (
  <mesh position={[0, -len / 2, 0]} castShadow>
    <capsuleGeometry args={[r, len, 6, 14]} /><Mat c={c} />
  </mesh>
);

const ArmRig: React.FC<{side: 1 | -1; a: Arm; top: string; skin: string; shirt: string}> = ({side, a, top, skin}) => (
  <group position={[side * 0.25, 0, 0]} rotation={[a[0], a[1] * side, a[2] * side, 'YXZ']}>
    <mesh castShadow><sphereGeometry args={[0.085, 16, 12]} /><Mat c={top} /></mesh>
    <Limb len={0.24} r={0.068} c={top} />
    <group position={[0, -0.3, 0]} rotation={[a[3], 0, 0]}>
      <Limb len={0.2} r={0.062} c={top} />
      <mesh position={[0, -0.29, 0]} castShadow scale={[0.85, 1.1, 0.75]}><sphereGeometry args={[0.07, 16, 12]} /><Mat c={skin} r={0.6} /></mesh>
    </group>
  </group>
);

const Leg: React.FC<{side: 1 | -1; hip: number; knee: number; pants: string}> = ({side, hip, knee, pants}) => (
  <group position={[side * 0.1, 0.78, 0]} rotation={[hip, 0, 0]}>
    <Limb len={0.3} r={0.085} c={pants} />
    <group position={[0, -0.38, 0]} rotation={[knee, 0, 0]}>
      <Limb len={0.28} r={0.078} c={pants} />
      <RoundedBox args={[0.17, 0.1, 0.3]} radius={0.045} position={[0, -0.39, 0.06]} castShadow><Mat c="#1a1a1e" r={0.4} /></RoundedBox>
    </group>
  </group>
);

const Eye: React.FC<{x: number; open: number; look: number}> = ({x, open, look}) => (
  <group position={[x, 0.03, 0.165]} scale={[1, Math.max(0.08, open), 1]}>
    <mesh scale={[1, 1.15, 0.6]}><sphereGeometry args={[0.045, 18, 14]} /><meshStandardMaterial color="#fbfbf7" roughness={0.2} /></mesh>
    <mesh position={[look * 0.012, -0.004, 0.022]} scale={[1, 1, 0.5]}><sphereGeometry args={[0.027, 16, 12]} /><meshStandardMaterial color="#3a2414" roughness={0.2} /></mesh>
    <mesh position={[look * 0.012, -0.004, 0.034]} scale={[1, 1, 0.4]}><sphereGeometry args={[0.014, 12, 10]} /><meshBasicMaterial color="#050505" /></mesh>
    <mesh position={[look * 0.012 + 0.01, 0.01, 0.04]}><sphereGeometry args={[0.006, 8, 6]} /><meshBasicMaterial color="#fff" /></mesh>
  </group>
);

const Hair: React.FC<{style: Look['hair']; c: string}> = ({style, c}) => {
  const m = <Mat c={c} r={0.9} />;
  if (style === 'afro') return <mesh position={[0, 0.05, -0.04]} scale={[1.2, 1.15, 1.2]} castShadow><sphereGeometry args={[0.2, 22, 16, 0, Math.PI * 2, 0, Math.PI * 0.5]} />{m}</mesh>;
  if (style === 'bald') return (
    <>{[-1, 1].map((s) => <mesh key={s} position={[s * 0.18, 0.0, -0.06]} scale={[0.5, 0.8, 1]} castShadow><sphereGeometry args={[0.11, 12, 10]} />{m}</mesh>)}</>
  );
  if (style === 'cap') return (
    <group>
      <mesh position={[0, 0.07, 0]} castShadow><sphereGeometry args={[0.215, 20, 14, 0, Math.PI * 2, 0, Math.PI / 2]} /><Mat c="#2f5fb0" /></mesh>
      <mesh position={[0, 0.07, 0.18]} rotation={[0.15, 0, 0]} scale={[1, 0.15, 1]}><cylinderGeometry args={[0.16, 0.16, 0.1, 20, 1, false, -Math.PI / 2, Math.PI]} /><Mat c="#2f5fb0" /></mesh>
    </group>
  );
  return (
    <group>
      <mesh position={[0, 0.03, -0.01]} castShadow scale={[1.06, 1.05, 1.08]}><sphereGeometry args={[0.2, 22, 16, 0, Math.PI * 2, 0, Math.PI * 0.52]} />{m}</mesh>
      <mesh position={[0, 0.13, 0.13]} rotation={[0.5, 0, 0]} scale={[1.1, 0.35, 0.6]} castShadow><sphereGeometry args={[0.12, 14, 10]} />{m}</mesh>
      {style === 'bun' && <mesh position={[0, 0.12, -0.2]} castShadow><sphereGeometry args={[0.1, 14, 12]} />{m}</mesh>}
    </group>
  );
};

export const Person: React.FC<{look: Look; pose?: Pose; pos: V3; rotY?: number; tag?: string; tagOpacity?: number; prop?: React.ReactNode}> = ({look, pose = {}, pos, rotY = 0, tag, tagOpacity = 1, prop}) => {
  const {skin, top, pants, shirt = '#f2f2ee', tie} = look;
  const H = look.height ?? 1;
  const w = pose.walk ?? 0, wa = pose.walkAmt ?? 0;
  const swing = Math.sin(w) * 0.55 * wa;
  const bounce = Math.abs(Math.cos(w)) * 0.04 * wa;
  const sit = !!pose.sit;
  const armL = pose.armL ?? [swing * 0.8, 0, 0.08, -0.25 - Math.max(0, swing) * 0.4];
  const armR = pose.armR ?? [-swing * 0.8, 0, 0.08, -0.25 - Math.max(0, -swing) * 0.4];
  const b = look.build ?? 1;
  return (
    <group position={pos} rotation={[0, rotY, 0]} scale={[H * b, H, H * b]}>
      <group position={[0, sit ? -0.32 : bounce, 0]}>
        <Leg side={1} hip={sit ? -1.5 : swing} knee={sit ? 1.5 : Math.max(0, swing) * 0.6} pants={pants} />
        <Leg side={-1} hip={sit ? -1.5 : -swing} knee={sit ? 1.5 : Math.max(0, -swing) * 0.6} pants={pants} />
        <group position={[0, 0.8, 0]} rotation={[pose.lean ?? 0, 0, 0]}>
          <RoundedBox args={[0.38, 0.2, 0.24]} radius={0.08} position={[0, 0.02, 0]} castShadow><Mat c={pants} /></RoundedBox>
          <mesh position={[0, 0.33, 0]} scale={[1.08, 1, 0.72]} castShadow><capsuleGeometry args={[0.19, 0.3, 8, 18]} /><Mat c={top} /></mesh>
          <mesh position={[0, 0.48, 0.12]} rotation={[0.25, 0, 0]} scale={[1, 1.4, 0.3]}><coneGeometry args={[0.08, 0.16, 3]} /><Mat c={shirt} /></mesh>
          {tie && <RoundedBox args={[0.055, 0.22, 0.02]} radius={0.01} position={[0, 0.36, 0.14]}><Mat c={tie} r={0.5} /></RoundedBox>}
          <group position={[0, 0.54, 0]}>
            <ArmRig side={1} a={armL} top={top} skin={skin} shirt={shirt} />
            <ArmRig side={-1} a={armR} top={top} skin={skin} shirt={shirt} />
          </group>
          {prop}
          <mesh position={[0, 0.62, 0]}><cylinderGeometry args={[0.06, 0.07, 0.12, 12]} /><Mat c={skin} r={0.6} /></mesh>
          <group position={[0, 0.84, 0]} rotation={[pose.headX ?? 0, pose.headY ?? 0, 0, 'YXZ']}>
            <mesh scale={[1, 1.07, 0.96]} castShadow><sphereGeometry args={[0.2, 28, 22]} /><meshStandardMaterial color={skin} roughness={0.55} /></mesh>
            {[-1, 1].map((s) => <mesh key={s} position={[s * 0.195, 0.0, -0.01]} scale={[0.5, 1, 0.8]}><sphereGeometry args={[0.05, 12, 10]} /><Mat c={skin} r={0.6} /></mesh>)}
            <mesh position={[0, -0.03, 0.195]} scale={[1, 1, 0.9]}><sphereGeometry args={[0.034, 14, 10]} /><Mat c={skin} r={0.5} /></mesh>
            <Eye x={-0.075} open={pose.eyeR ?? 1} look={0} />
            <Eye x={0.075} open={pose.eyeL ?? 1} look={0} />
            {[-1, 1].map((s) => (
              <RoundedBox key={s} args={[0.075, 0.018, 0.02]} radius={0.008} position={[s * 0.075, 0.1 + (pose.brow ?? 0) * 0.025, 0.175]} rotation={[0, 0, -s * (pose.brow ?? 0) * 0.35]}>
                <Mat c={look.hairColor === '#d8d8d8' ? '#9a9a9a' : '#2a1a10'} />
              </RoundedBox>
            ))}
            <mesh position={[0, -0.095, 0.17]} rotation={[0, 0, (pose.smile ?? 0) >= 0 ? Math.PI : 0]}>
              <torusGeometry args={[0.035, 0.008, 6, 16, Math.PI * (0.35 + Math.abs(pose.smile ?? 0.2) * 0.5)]} />
              <meshStandardMaterial color="#5a2418" />
            </mesh>
            {(pose.talk ?? 0) > 0.02 && <mesh position={[0, -0.1, 0.168]} scale={[1, 0.25 + (pose.talk ?? 0) * 0.9, 0.35]}><sphereGeometry args={[0.032, 14, 10]} /><meshStandardMaterial color="#3a0e0a" /></mesh>}
            {look.mustache && <mesh position={[0, -0.06, 0.18]} rotation={[0, 0, Math.PI / 2]} scale={[0.6, 1, 0.6]}><capsuleGeometry args={[0.025, 0.09, 4, 10]} /><Mat c={look.hairColor} r={0.9} /></mesh>}
            {look.glasses && (
              <group position={[0, 0.03, 0.2]}>
                {[-1, 1].map((s) => <mesh key={s} position={[s * 0.075, 0, 0]}><torusGeometry args={[0.05, 0.008, 8, 24]} /><Mat c="#1a1a1a" r={0.3} /></mesh>)}
                <mesh><boxGeometry args={[0.05, 0.008, 0.008]} /><Mat c="#1a1a1a" /></mesh>
              </group>
            )}
            <Hair style={look.hair} c={look.hairColor} />
          </group>
        </group>
      </group>
      {tag && <NameTag text={tag} y={2.05} opacity={tagOpacity} />}
    </group>
  );
};

export const CAST: Record<string, Look> = {
  dev: {skin: '#7a4a2e', top: '#22305a', pants: '#3a3d44', tie: '#b02a2a', hair: 'afro', hairColor: '#17110c', height: 0.95},
  kai: {skin: '#e0b48e', top: '#22305a', pants: '#3a3d44', tie: '#b02a2a', hair: 'short', hairColor: '#c2873a', height: 0.93},
  grimes: {skin: '#e6b896', top: '#7a5a3a', pants: '#4a4036', shirt: '#e8e4d8', tie: '#2c5a3a', hair: 'bald', hairColor: '#d8d8d8', glasses: true, mustache: true, height: 1.1, build: 1.12},
  janitor: {skin: '#b07850', top: '#3f6b8a', pants: '#3f6b8a', shirt: '#3f6b8a', hair: 'cap', hairColor: '#222', mustache: true, height: 1.08, build: 1.1},
  principal: {skin: '#8a5a3a', top: '#5a1e2a', pants: '#2a2a30', shirt: '#f0e8e0', hair: 'bun', hairColor: '#1a120c', glasses: true, height: 1.08},
};
