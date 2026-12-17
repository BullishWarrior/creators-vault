import React from 'react';
import {RoundedBox} from '@react-three/drei';
import * as THREE from 'three';
import {CamRig, key, ramp, bob, useCanvasTex, SHADOW, V3} from './util';
import {Person, CAST} from './Person';
import {Hand, HandP, DOWN} from './Hands';

const LockerRun: React.FC<{x: number; z0: number; z1: number; tex: THREE.Texture; side: 1 | -1}> = ({x, z0, z1, tex, side}) => {
  const len = z0 - z1;
  const t = tex.clone(); t.repeat.set(len / 0.52, 1); t.needsUpdate = true;
  return (
    <group position={[x, 0, (z0 + z1) / 2]}>
      <mesh position={[0, 1.08, 0]} castShadow receiveShadow>
        <boxGeometry args={[0.45, 1.95, len]} />
        <meshStandardMaterial attach="material-0" color="#fff" map={side > 0 ? t : undefined} roughness={0.45} metalness={0.2} />
        <meshStandardMaterial attach="material-1" color="#fff" map={side < 0 ? t : undefined} roughness={0.45} metalness={0.2} />
        <meshStandardMaterial attach="material-2" color="#2f6fa8" roughness={0.5} />
        <meshStandardMaterial attach="material-3" color="#2f6fa8" />
        <meshStandardMaterial attach="material-4" color="#2f6fa8" />
        <meshStandardMaterial attach="material-5" color="#2f6fa8" />
      </mesh>
      <mesh position={[0, 0.05, 0]}><boxGeometry args={[0.47, 0.1, len]} /><meshStandardMaterial color="#222" /></mesh>
    </group>
  );
};

export const Corridor: React.FC<{t: number}> = ({t}) => {
  const tile = useCanvasTex(256, 256, (g) => {
    g.fillStyle = '#e8e4dc'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#c9c3b8'; g.fillRect(0, 0, 128, 128); g.fillRect(128, 128, 128, 128);
    g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(0, 0, 256, 2); g.fillRect(0, 128, 256, 2); g.fillRect(0, 0, 2, 256); g.fillRect(128, 0, 2, 256);
  }, [4.4, 50]);
  const locker = useCanvasTex(128, 512, (g) => {
    g.fillStyle = '#2f6fa8'; g.fillRect(0, 0, 128, 512);
    g.fillStyle = '#255a8a'; g.fillRect(0, 0, 5, 512); g.fillRect(123, 0, 5, 512);
    g.fillStyle = '#1c4570'; for (let i = 0; i < 5; i++) g.fillRect(30, 40 + i * 14, 68, 6);
    g.fillStyle = '#c8ccd2'; g.fillRect(96, 230, 10, 50);
    g.fillStyle = '#1c4570'; for (let i = 0; i < 5; i++) g.fillRect(30, 400 + i * 14, 68, 6);
  });
  const notice = useCanvasTex(256, 192, (g) => {
    g.fillStyle = '#b07a48'; g.fillRect(0, 0, 256, 192);
    [['#fff', 20, 20], ['#f2c230', 120, 30], ['#8fd0ff', 40, 100], ['#ff9a8a', 150, 110]].forEach(([c, x, y]) => { g.fillStyle = c as string; g.fillRect(x as number, y as number, 80, 60); });
  });

  // ---- camera ----
  const pos = key<V3>(t, [[32.2, [0, 1.6, 1.0]], [37.9, [0.15, 1.6, -10.6]], [38.5, [0.3, 1.58, -11.2]], [40.0, [2.75, 1.52, -14.5]],
    [44.6, [2.75, 1.52, -14.5]], [45.6, [1.2, 1.58, -14.6]], [46.2, [1.1, 1.6, -14.8]]]);
  const look = key<V3>(t, [[32.2, [0, 1.5, -20]], [37.9, [0, 1.5, -25]], [38.25, [-1.4, 1.55, -20.5]], [38.7, [-1.4, 1.55, -20.5]],
    [40.0, [-2.2, 1.4, -15.2]], [42.4, [-2.2, 1.45, -15.0]], [43.0, [-0.9, 1.6, -15.2]], [44.6, [-1.0, 1.5, -13.0]], [45.6, [0, 1.5, -40]]]);
  const [fov, roll] = key<[number, number]>(t, [[32.2, [70, 0]], [38.0, [70, 0]], [38.25, [58, 0]], [38.8, [70, 0]], [44.6, [70, 0]], [45.6, [70, -0.12]]]);
  const [bx, by] = bob(t, [[32.2, 37.9, 0.48, 0.045], [38.5, 40.0, 0.3, 0.04]]);
  const breathe = t > 40 && t < 45 ? Math.sin(t * 2.2) * 0.008 : 0;

  // ---- hands ----
  const sw = Math.sin(((t - 32.2) / 0.48) * Math.PI);
  const walkL: HandP = [0.17, -0.36 + sw * 0.03, -0.55 - sw * 0.04, 0.35, 0.1, 0.4, 0.6];
  const walkR: HandP = [0.17, -0.36 - sw * 0.03, -0.55 + sw * 0.04, 0.35, 0.1, 0.4, 0.6];
  const hide: HandP = [0.12, -0.27, -0.5, 0.55, 0.25, 0.5, 0.25];
  const L = key<HandP>(t, [[32.2, walkL], [37.9, walkL], [38.4, DOWN], [40.0, DOWN], [40.6, hide], [44.6, hide], [45.4, DOWN]]);
  const R = key<HandP>(t, [[32.2, walkR], [37.9, walkR], [38.4, DOWN], [40.0, DOWN], [40.6, hide], [44.6, hide], [45.4, DOWN]]);

  // ---- janitor ----
  const jt = Math.max(0, t - 38.0);
  const jx = key<[number]>(t, [[37.9, [-2.45]], [39.3, [-0.9]]])[0];
  const jz = key<[number]>(t, [[39.4, [-21]], [46.2, [-8.8]]])[0];
  const jrot = key<[number]>(t, [[38.0, [Math.PI / 2]], [39.2, [Math.PI / 2]], [39.6, [0]]])[0];
  const look2 = ramp(t, 42.7, 43.1) * (1 - ramp(t, 43.8, 44.2));
  const walking = t > 38 && t < 46.2 && !(t > 42.9 && t < 43.9);
  const phase = (jt / 0.7) * Math.PI;

  const track = ramp(t, 40.3, 41.0) * (1 - ramp(t, 44.3, 44.9));
  const lk: V3 = [look[0] + (jx - look[0]) * track * 0.9, look[1] + (1.85 - look[1]) * track * 0.9, look[2] + (jz - look[2]) * track * 0.9];

  return (
    <>
      <color attach="background" args={['#cfe0f0']} />
      <hemisphereLight args={['#f4f8ff', '#6a6458', 0.9]} />
      <directionalLight position={[1.5, 7, -48]} intensity={1.6} color="#fff2dc" castShadow {...SHADOW}
        shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={10} shadow-camera-bottom={-10} shadow-camera-far={80} />
      {[-4, -14, -24, -34].map((z) => <pointLight key={z} position={[0, 2.9, z]} intensity={5} distance={10} color="#f6f8ff" />)}
      {/* shell */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -20]} receiveShadow><planeGeometry args={[4.4, 50]} /><meshStandardMaterial map={tile} roughness={0.3} metalness={0.05} /></mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, 3.1, -20]}><planeGeometry args={[4.4, 50]} /><meshStandardMaterial color="#e6e6e2" emissive="#9a9a96" /></mesh>
      {Array.from({length: 13}).map((_, i) => (
        <mesh key={i} position={[0, 3.08, 2 - i * 3.2]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[0.6, 1.3]} /><meshBasicMaterial color="#ffffff" /></mesh>
      ))}
      <mesh position={[-2.3, 1.55, -20]} receiveShadow><boxGeometry args={[0.2, 3.1, 50]} /><meshStandardMaterial color="#e9e2cf" /></mesh>
      <mesh position={[2.3, 1.55, -5.2]} receiveShadow><boxGeometry args={[0.2, 3.1, 16.6]} /><meshStandardMaterial color="#e9e2cf" /></mesh>
      <mesh position={[2.3, 1.55, -28.2]} receiveShadow><boxGeometry args={[0.2, 3.1, 25.4]} /><meshStandardMaterial color="#e9e2cf" /></mesh>
      {/* alcove (water fountain nook) */}
      <mesh position={[3.4, 1.55, -14.5]}><boxGeometry args={[0.2, 3.1, 2.2]} /><meshStandardMaterial color="#d8d0bc" /></mesh>
      <mesh position={[2.85, 1.55, -13.45]}><boxGeometry args={[1.1, 3.1, 0.1]} /><meshStandardMaterial color="#d8d0bc" /></mesh>
      <mesh position={[2.85, 1.55, -15.55]}><boxGeometry args={[1.1, 3.1, 0.1]} /><meshStandardMaterial color="#d8d0bc" /></mesh>
      <RoundedBox args={[0.4, 0.25, 0.5]} radius={0.05} position={[3.15, 0.9, -14.0]}><meshStandardMaterial color="#c8ccd2" metalness={0.6} roughness={0.25} /></RoundedBox>
      {/* lockers */}
      <LockerRun x={-1.95} z0={-1} z1={-19.6} tex={locker} side={1} />
      <LockerRun x={-1.95} z0={-22.4} z1={-38} tex={locker} side={1} />
      <LockerRun x={1.95} z0={-1} z1={-13.3} tex={locker} side={-1} />
      <LockerRun x={1.95} z0={-15.7} z1={-38} tex={locker} side={-1} />
      <mesh position={[2.18, 2.45, -9]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[1.4, 0.9]} /><meshStandardMaterial map={notice} /></mesh>
      {/* janitor closet door */}
      <mesh position={[-2.25, 1.15, -21]} ><boxGeometry args={[0.12, 2.3, 1.1]} /><meshStandardMaterial color="#7a8a96" /></mesh>
      <group position={[-2.2, 0, -20.45]} rotation={[0, -ramp(t, 37.6, 38.2) * 1.4, 0]}>
        <RoundedBox args={[0.06, 2.2, 1.0]} radius={0.02} position={[0, 1.1, -0.5]}><meshStandardMaterial color="#5a6f80" /></RoundedBox>
      </group>
      <mesh position={[-4, 1.5, -21]}><boxGeometry args={[3, 3, 1.2]} /><meshBasicMaterial color="#1a1c22" /></mesh>
      {/* end doors glowing with daylight */}
      <mesh position={[0, 1.4, -38.5]}><planeGeometry args={[2.6, 2.6]} /><meshBasicMaterial color="#fff6e0" /></mesh>
      <mesh position={[0, 1.4, -38.45]}><boxGeometry args={[0.08, 2.6, 0.05]} /><meshStandardMaterial color="#555" /></mesh>
      <mesh position={[0, 2.8, -38.5]}><boxGeometry args={[4.4, 0.5, 0.2]} /><meshStandardMaterial color="#e9e2cf" /></mesh>
      <Person look={CAST.janitor} pos={[jx, 0, jz]} rotY={jrot}
        pose={{walk: phase, walkAmt: walking ? 1 : 0, headY: look2 * 1.3, brow: look2 * -0.5, smile: -0.3,
          armR: [-0.55, 0.0, 0.15, -1.0], armL: [-0.45, 0.2, 0.1, -1.1]}}
        tag="JANITOR" tagOpacity={ramp(t, 38.05, 38.35) * (1 - ramp(t, 40.2, 40.6))}
        prop={<group position={[-0.1, 0.25, 0.45]} rotation={[0.25, 0, 0]}>
          <mesh position={[0, 0.3, 0]}><cylinderGeometry args={[0.02, 0.02, 1.5, 8]} /><meshStandardMaterial color="#c8a060" /></mesh>
          <mesh position={[0, -0.48, 0.05]}><sphereGeometry args={[0.13, 10, 8]} /><meshStandardMaterial color="#e8e0d0" roughness={1} /></mesh>
        </group>} />
      <group position={[jx + 0.35, 0, jz + 0.95]}>
        <RoundedBox args={[0.5, 0.42, 0.42]} radius={0.06} position={[0, 0.3, 0]} castShadow><meshStandardMaterial color="#f2c230" roughness={0.5} /></RoundedBox>
        <mesh position={[0, 0.5, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.4, 0.32]} /><meshStandardMaterial color="#6a8a9a" roughness={0.1} /></mesh>
      </group>

      <CamRig t={t} pos={[pos[0] + bx, pos[1] + by + breathe, pos[2]]} look={lk} fov={fov} roll={roll + bx * 0.5}>
        <Hand side={-1} p={L} />
        <Hand side={1} p={R} />
      </CamRig>
    </>
  );
};
