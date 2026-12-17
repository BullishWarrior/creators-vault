import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';

export type V3 = [number, number, number];
export const ease = (x: number) => x * x * (3 - 2 * x);

// keyframes: [progress 0..1, value]; smooth interpolation
export const kf = (p: number, keys: [number, V3][]): V3 => {
  if (p <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, va] = keys[i];
    const [b, vb] = keys[i + 1];
    if (p <= b) {
      const k = ease((p - a) / (b - a));
      return [va[0] + (vb[0] - va[0]) * k, va[1] + (vb[1] - va[1]) * k, va[2] + (vb[2] - va[2]) * k];
    }
  }
  return keys[keys.length - 1][1];
};

export const Sun: React.FC<{pos: V3}> = ({pos}) => (
  <>
    <mesh position={pos}><sphereGeometry args={[9, 24, 24]} /><meshBasicMaterial color="#fff6c8" fog={false} /></mesh>
    <directionalLight position={pos} intensity={2.6} color="#fff0d0" castShadow
      shadow-mapSize={[2048, 2048]} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} shadow-camera-far={200} />
  </>
);

export const Sky: React.FC<{top?: string}> = ({top = '#6cc0ff'}) => (
  <>
    <color attach="background" args={[top]} />
    <fog attach="fog" args={['#bfe4ff', 40, 260]} />
    <hemisphereLight args={['#bfe0ff', '#4a5a6a', 0.9]} />
  </>
);

export const Sea: React.FC<{t: number}> = ({t}) => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(500, 500, 90, 90);
    g.rotateX(-Math.PI / 2);
    const pos = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), z = pos.getZ(i);
      pos.setY(i, Math.sin(x * 0.12 + t * 1.6) * 0.35 + Math.cos(z * 0.1 + t * 1.2) * 0.3 + Math.sin((x + z) * 0.31 + t * 2.4) * 0.12);
    }
    g.computeVertexNormals();
    return g;
  }, [t]);
  return (
    <mesh geometry={geo} receiveShadow position={[0, -0.2, 0]}>
      <meshStandardMaterial color="#1f86d8" roughness={0.25} metalness={0.1} flatShading />
    </mesh>
  );
};

const tagTexture = (text: string, hot: boolean) => {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 80;
  const g = c.getContext('2d')!;
  g.fillStyle = hot ? '#ffd23a' : '#1fa88a';
  g.beginPath(); g.roundRect(6, 8, 244, 64, 32); g.fill();
  g.fillStyle = '#fff'; if (hot) g.fillStyle = '#222';
  g.font = '800 40px Inter, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(text, 128, 42);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
};

export const NameTag: React.FC<{text: string; y: number; hot?: boolean; s?: number}> = ({text, y, hot, s = 1}) => {
  const tex = useMemo(() => tagTexture(text, !!hot), [text, hot]);
  return (
    <sprite position={[0, y, 0]} scale={[1.5 * s, 0.47 * s, 1]}>
      <spriteMaterial map={tex} depthTest={false} transparent fog={false} />
    </sprite>
  );
};

const SKIN = '#c98b5e';
export const BlockPerson: React.FC<{pos: V3; rotY?: number; tag?: string; hot?: boolean; suit?: string; scale?: number; arms?: number; legs?: number; headband?: string; sit?: boolean}> =
  ({pos, rotY = 0, tag, hot, suit = '#ff7a1a', scale = 1, arms = 0, legs = 0, headband, sit}) => (
  <group position={pos} rotation={[0, rotY, 0]} scale={scale}>
    <group position={[0, sit ? -0.25 : 0, 0]}>
      <mesh position={[0, 1.0, 0]} castShadow><boxGeometry args={[0.7, 0.8, 0.38]} /><meshStandardMaterial color={suit} roughness={0.7} /></mesh>
      <mesh position={[0, 1.0, 0.2]}><boxGeometry args={[0.22, 0.18, 0.02]} /><meshStandardMaterial color="#fff" /></mesh>
      {[-1, 1].map((s) => (
        <group key={s} position={[s * 0.46, 1.35, 0]} rotation={[arms * s, 0, s * 0.08]}>
          <mesh position={[0, -0.38, 0]} castShadow><boxGeometry args={[0.22, 0.7, 0.24]} /><meshStandardMaterial color={suit} roughness={0.7} /></mesh>
          <mesh position={[0, -0.8, 0]}><boxGeometry args={[0.2, 0.18, 0.22]} /><meshStandardMaterial color={SKIN} /></mesh>
        </group>
      ))}
      {[-1, 1].map((s) => (
        <group key={s} position={[s * 0.18, sit ? 0.55 : 0.6, 0]} rotation={[sit ? -1.4 : legs * s, 0, 0]}>
          <mesh position={[0, -0.3, 0]} castShadow><boxGeometry args={[0.3, 0.6, 0.3]} /><meshStandardMaterial color={suit} roughness={0.7} /></mesh>
        </group>
      ))}
      <mesh position={[0, 1.78, 0]} castShadow><boxGeometry args={[0.62, 0.62, 0.58]} /><meshStandardMaterial color={SKIN} roughness={0.8} /></mesh>
      <mesh position={[0, 2.12, -0.02]}><boxGeometry args={[0.66, 0.16, 0.6]} /><meshStandardMaterial color={headband ?? '#2a1d14'} /></mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * 0.15, 1.82, 0.3]}><boxGeometry args={[0.1, 0.1, 0.02]} /><meshBasicMaterial color="#111" /></mesh>
      ))}
    </group>
    {tag && <NameTag text={tag} hot={hot} y={2.7} s={0.8} />}
  </group>
);

// First-person camera + visible arms attached to the camera
export const CamRig: React.FC<{pos: V3; look: V3; t: number; bob?: number; children?: React.ReactNode}> = ({pos, look, t, bob = 0.04, children}) => {
  const camera = useThree((s) => s.camera);
  camera.position.set(pos[0], pos[1] + Math.sin(t * 7) * bob, pos[2]);
  camera.lookAt(look[0], look[1] + Math.cos(t * 3.5) * bob * 0.5, look[2]);
  (camera as THREE.PerspectiveCamera).fov = 70;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  return <primitive object={camera}>{children}</primitive>;
};

export const FPArm: React.FC<{side: 1 | -1; x?: number; y?: number; z?: number; rx?: number; ry?: number}> = ({side, x = 0.38, y = -0.42, z = -0.55, rx = 0, ry = 0}) => (
  <group position={[side * x, y, z]} rotation={[rx, ry * side, 0]}>
    <mesh position={[0, 0, 0.25]}><boxGeometry args={[0.2, 0.2, 0.7]} /><meshStandardMaterial color="#ff7a1a" roughness={0.7} /></mesh>
    <mesh position={[0, 0, -0.18]}><boxGeometry args={[0.18, 0.17, 0.22]} /><meshStandardMaterial color="#c98b5e" roughness={0.8} /></mesh>
  </group>
);
