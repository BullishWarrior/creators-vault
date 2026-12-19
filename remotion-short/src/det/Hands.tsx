import React from 'react';
import {RoundedBox} from '@react-three/drei';

// First-person hand in camera space. Fingers point to -z, palm faces -y.
// p = [x, y, z, pitch, yaw, roll, curl(0 open..1 fist)]
export type HandP = [number, number, number, number, number, number, number];

const SKIN = '#7a4a2e';
const SLEEVE = '#22305a';

const Finger: React.FC<{x: number; len: number; curl: number; spread: number; SKIN?: string}> = ({x, len, curl, spread, SKIN = '#7a4a2e'}) => (
  <group position={[x, 0, -0.075]} rotation={[-curl * 1.2, spread, 0]}>
    <mesh position={[0, 0, -len * 0.5]} rotation={[Math.PI / 2, 0, 0]} castShadow>
      <capsuleGeometry args={[0.0175, len, 6, 10]} /><meshStandardMaterial color={SKIN} roughness={0.55} />
    </mesh>
    <group position={[0, 0, -len]} rotation={[-curl * 1.5, 0, 0]}>
      <mesh position={[0, 0, -len * 0.42]} rotation={[Math.PI / 2, 0, 0]} castShadow>
        <capsuleGeometry args={[0.0165, len * 0.8, 6, 10]} /><meshStandardMaterial color={SKIN} roughness={0.55} />
      </mesh>
      <mesh position={[0, 0.012, -len * 0.75]} scale={[0.8, 0.3, 1]}><sphereGeometry args={[0.012, 8, 6]} /><meshStandardMaterial color="#c99a80" roughness={0.3} /></mesh>
    </group>
  </group>
);

export const Hand: React.FC<{side: 1 | -1; p: HandP; skin?: string; sleeve?: string}> = ({side, p, skin: SKIN = '#7a4a2e', sleeve: SLEEVE = '#22305a'}) => {
  const [x, y, z, pitch, yaw, roll, curl] = p;
  return (
    <group position={[x * side, y, z]} rotation={[pitch, yaw * side, roll * side]}>
      {/* sleeve and cuff */}
      <mesh position={[0, 0.005, 0.33]} rotation={[Math.PI / 2, 0, 0]} castShadow>
        <cylinderGeometry args={[0.072, 0.08, 0.5, 18]} /><meshStandardMaterial color={SLEEVE} roughness={0.8} />
      </mesh>
      <mesh position={[0, 0.005, 0.08]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.064, 0.066, 0.04, 18]} /><meshStandardMaterial color="#f2f2ee" roughness={0.7} />
      </mesh>
      <mesh position={[0, 0, 0.04]} rotation={[Math.PI / 2, 0, 0]} scale={[1, 1, 0.75]}>
        <cylinderGeometry args={[0.045, 0.05, 0.08, 16]} /><meshStandardMaterial color={SKIN} roughness={0.55} />
      </mesh>
      <RoundedBox args={[0.15, 0.05, 0.13]} radius={0.024} smoothness={4} position={[0, 0, -0.02]} castShadow>
        <meshStandardMaterial color={SKIN} roughness={0.55} />
      </RoundedBox>
      <Finger x={-0.051 * side} len={0.046} curl={curl} spread={0.05 * side} SKIN={SKIN} />
      <Finger x={-0.017 * side} len={0.05} curl={curl * 0.95} spread={0.015 * side} SKIN={SKIN} />
      <Finger x={0.017 * side} len={0.046} curl={curl * 0.92} spread={-0.02 * side} SKIN={SKIN} />
      <Finger x={0.05 * side} len={0.036} curl={curl * 0.88} spread={-0.07 * side} SKIN={SKIN} />
      {/* thumb on the inner side */}
      <group position={[-0.072 * side, -0.008, 0.01]} rotation={[-curl * 0.4, (0.6 + curl * 0.5) * side, 0]}>
        <mesh position={[0, 0, -0.035]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <capsuleGeometry args={[0.02, 0.05, 6, 10]} /><meshStandardMaterial color={SKIN} roughness={0.55} />
        </mesh>
      </group>
    </group>
  );
};

// Hands rest out of frame at this pose
export const DOWN: HandP = [0.3, -0.9, -0.4, 0.4, 0, 0, 0.4];
