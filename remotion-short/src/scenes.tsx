import React from 'react';
import {useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import type {SceneKind} from './episodes';

const Moon: React.FC<{pos: [number, number, number]}> = ({pos}) => (
  <mesh position={pos}>
    <sphereGeometry args={[1.2, 32, 32]} />
    <meshBasicMaterial color="#e9eeff" />
  </mesh>
);

const Hut: React.FC<{x?: number}> = ({x = 0}) => (
  <group position={[x, 0, 0]}>
    <mesh position={[0, 1, 0]}><cylinderGeometry args={[1.6, 1.6, 2, 24]} /><meshStandardMaterial color="#d9c9b0" /></mesh>
    <mesh position={[0, 2.8, 0]}><coneGeometry args={[2.3, 1.8, 24]} /><meshStandardMaterial color="#7a5a2e" /></mesh>
    <mesh position={[0, 0.8, 1.58]}><boxGeometry args={[0.7, 1.4, 0.1]} /><meshStandardMaterial color="#2a1a10" emissive="#ff8a30" emissiveIntensity={0.5} /></mesh>
  </group>
);

const Person: React.FC<{pos: [number, number, number]; color: string; h: number}> = ({pos, color, h}) => (
  <group position={pos}>
    <mesh position={[0, h / 2, 0]}><capsuleGeometry args={[0.2, h - 0.4, 6, 12]} /><meshStandardMaterial color={color} /></mesh>
    <mesh position={[0, h + 0.15, 0]}><sphereGeometry args={[0.22, 16, 16]} /><meshStandardMaterial color="#5a3a28" /></mesh>
  </group>
);

const HutScene: React.FC<{t: number}> = ({t}) => (
  <>
    <color attach="background" args={['#241a3a']} />
    <fog attach="fog" args={['#241a3a', 8, 22]} />
    <ambientLight intensity={0.5} color="#8a7ac0" />
    <directionalLight position={[3, 5, 4]} intensity={1.2} color="#ffb070" />
    <mesh rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[60, 60]} /><meshStandardMaterial color="#6b4a30" /></mesh>
    <Hut />
    <Person pos={[-1.6, 0, 3 - t * 0.2]} color="#2e4a9a" h={1.1} />
    <Person pos={[-0.9, 0, 3 - t * 0.2]} color="#e6c020" h={0.8} />
  </>
);

const Bed: React.FC = () => (
  <group>
    {[[-0.9, 0.55], [0.9, 0.55], [-0.9, -0.55], [0.9, -0.55]].map(([x, z], i) => (
      <mesh key={i} position={[x, 0.2, z]}><boxGeometry args={[0.35, 0.4, 0.3]} /><meshStandardMaterial color="#8c3b2a" /></mesh>
    ))}
    <mesh position={[0, 0.6, 0]}><boxGeometry args={[2.4, 0.25, 1.4]} /><meshStandardMaterial color="#6a4a3a" /></mesh>
    <mesh position={[0, 0.8, 0]}><boxGeometry args={[2.3, 0.15, 1.3]} /><meshStandardMaterial color="#b0a090" /></mesh>
  </group>
);

const BedroomScene: React.FC<{t: number}> = ({t}) => (
  <>
    <color attach="background" args={['#05060c']} />
    <fog attach="fog" args={['#05060c', 4, 12]} />
    <ambientLight intensity={0.7} color="#6a7ac0" />
    <pointLight position={[2, 3, 1]} intensity={30} color="#9ab0ff" distance={10} />
    <mesh rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[30, 30]} /><meshStandardMaterial color="#2a2530" /></mesh>
    <mesh position={[0, 3, -3]}><boxGeometry args={[14, 8, 0.2]} /><meshStandardMaterial color="#3a3a48" /></mesh>
    <Bed />
    <mesh position={[0.2 + Math.sin(t) * 0.02, 0.02, 1.6]}><circleGeometry args={[0.05 + t * 0.01, 16]} /><meshBasicMaterial color="#000" /></mesh>
  </>
);

const WaterScene: React.FC<{t: number}> = ({t}) => {
  const rings = [0, 1, 2, 3, 4];
  return (
    <>
      <color attach="background" args={['#04050a']} />
      <ambientLight intensity={0.2} />
      <pointLight position={[0, 4, 2]} intensity={25} color="#cfe0ff" />
      <mesh position={[0, 0, 0]}><cylinderGeometry args={[1.6, 1.4, 1, 48, 1, true]} /><meshStandardMaterial color="#8a5a30" side={THREE.DoubleSide} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.3, 0]}><circleGeometry args={[1.5, 48]} /><meshStandardMaterial color="#06101c" metalness={0.8} roughness={0.1} /></mesh>
      {rings.map((i) => {
        const p = ((t * 0.6 + i / rings.length) % 1);
        return (
          <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.32, 0]}>
            <ringGeometry args={[p * 1.4, p * 1.4 + 0.03, 64]} />
            <meshBasicMaterial color="#bcd4ff" transparent opacity={1 - p} />
          </mesh>
        );
      })}
    </>
  );
};

const CreatureScene: React.FC<{t: number}> = ({t}) => (
  <>
    <color attach="background" args={['#0a0a14']} />
    <fog attach="fog" args={['#0a0a14', 5, 16]} />
    <ambientLight intensity={0.15} />
    <Moon pos={[-3, 3.5, -6]} />
    <pointLight position={[-3, 3.5, -4]} intensity={30} color="#cfd8ff" />
    <mesh rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[40, 40]} /><meshStandardMaterial color="#12141c" /></mesh>
    <group position={[1.2, 0, 4 - t * 0.35]}>
      <mesh position={[0, 0.7, 0]} scale={[1, 1.1, 0.8]}><sphereGeometry args={[0.5, 24, 24]} /><meshStandardMaterial color="#0b0b0e" /></mesh>
      <mesh position={[-0.15, 1.05, 0.38]}><sphereGeometry args={[0.07, 12, 12]} /><meshBasicMaterial color="#ffe030" /></mesh>
      <mesh position={[0.15, 1.05, 0.38]}><sphereGeometry args={[0.07, 12, 12]} /><meshBasicMaterial color="#ffe030" /></mesh>
    </group>
  </>
);

const sets: Record<SceneKind, React.FC<{t: number}>> = {hut: HutScene, bedroom: BedroomScene, water: WaterScene, creature: CreatureScene};

const cams: Record<SceneKind, {from: [number, number, number]; to: [number, number, number]; look: [number, number, number]}> = {
  hut: {from: [0, 1.6, 9], to: [0, 1.4, 6], look: [0, 1.4, 0]},
  bedroom: {from: [4.5, 2.6, 6], to: [2.2, 1.4, 4.2], look: [0, 0.5, 0]},
  water: {from: [0, 3.2, 3.2], to: [0, 2.2, 1.6], look: [0, 0.3, 0]},
  creature: {from: [0, 1.2, 6], to: [0.4, 1, 5], look: [1.2, 0.9, 0]},
};

export const SceneView: React.FC<{kind: SceneKind; frames: number}> = ({kind, frames}) => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const Set = sets[kind];
  const p = interpolate(frame, [0, frames], [0, 1]);
  const c = cams[kind];
  const pos = c.from.map((v, i) => v + (c.to[i] - v) * p) as [number, number, number];
  return (
    <ThreeCanvas width={width} height={height} camera={{position: pos, fov: 55}}>
      <CamDriver pos={pos} look={c.look} />
      <Set t={frame / fps} />
    </ThreeCanvas>
  );
};

const CamDriver: React.FC<{pos: [number, number, number]; look: [number, number, number]}> = ({pos, look}) => {
  const camera = useThree((s) => s.camera);
  camera.position.set(...pos);
  camera.lookAt(...look);
  camera.updateProjectionMatrix();
  return null;
};
