import React from 'react';
import {RoundedBox} from '@react-three/drei';
import * as THREE from 'three';
import {CamRig, key, ramp, bob, useCanvasTex, SHADOW, V3} from './util';
import {Person, CAST} from './Person';
import {Hand, HandP, DOWN} from './Hands';

const Tree: React.FC<{pos: V3; s?: number}> = ({pos, s = 1}) => (
  <group position={pos} scale={s}>
    <mesh position={[0, 1.4, 0]} castShadow><cylinderGeometry args={[0.16, 0.24, 2.8, 10]} /><meshStandardMaterial color="#6a4a2e" /></mesh>
    {[[0, 3.4, 0, 1.5], [0.9, 2.9, 0.3, 1.0], [-0.9, 3.0, -0.2, 1.1], [0.2, 4.2, -0.3, 1.0]].map(([x, y, z, r], i) => (
      <mesh key={i} position={[x, y, z]} castShadow><sphereGeometry args={[r, 18, 14]} /><meshStandardMaterial color={['#3f8a3a', '#4f9a44', '#367a34', '#5aa84c'][i]} roughness={0.9} /></mesh>
    ))}
  </group>
);

const Bench: React.FC<{pos: V3; rotY?: number}> = ({pos, rotY = 0}) => (
  <group position={pos} rotation={[0, rotY, 0]}>
    <RoundedBox args={[1.6, 0.06, 0.45]} radius={0.02} position={[0, 0.45, 0]} castShadow><meshStandardMaterial color="#a8783e" /></RoundedBox>
    <RoundedBox args={[1.6, 0.35, 0.06]} radius={0.02} position={[0, 0.7, -0.2]} castShadow><meshStandardMaterial color="#a8783e" /></RoundedBox>
    {[-0.7, 0.7].map((x) => <mesh key={x} position={[x, 0.22, 0]}><boxGeometry args={[0.06, 0.45, 0.4]} /><meshStandardMaterial color="#333" /></mesh>)}
  </group>
);

export const Yard: React.FC<{t: number}> = ({t}) => {
  const sky = useCanvasTex(16, 512, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 512);
    gr.addColorStop(0, '#2c4a8e'); gr.addColorStop(0.45, '#7a8ad0'); gr.addColorStop(0.7, '#ff9e6a'); gr.addColorStop(1, '#ffd49a');
    g.fillStyle = gr; g.fillRect(0, 0, 16, 512);
  });
  const grass = useCanvasTex(256, 256, (g) => {
    g.fillStyle = '#5a9a40'; g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 1400; i++) { g.fillStyle = Math.random() > 0.5 ? '#4e8c38' : '#68a84c'; g.fillRect(Math.random() * 256, Math.random() * 256, 2, 5); }
  }, [40, 40]);
  const path = useCanvasTex(128, 128, (g) => {
    g.fillStyle = '#c9c2b4'; g.fillRect(0, 0, 128, 128); g.fillStyle = 'rgba(0,0,0,.15)'; g.fillRect(0, 0, 128, 2); g.fillRect(0, 0, 2, 128);
  }, [3, 34]);
  const brick = useCanvasTex(128, 256, (g) => {
    g.fillStyle = '#8a3a2a'; g.fillRect(0, 0, 128, 256); g.fillStyle = '#c8b8a0';
    for (let y = 0; y < 256; y += 16) { g.fillRect(0, y, 128, 2); for (let x = (y / 16) % 2 ? 0 : 32; x < 128; x += 64) g.fillRect(x, y, 2, 16); }
  });

  // ---- camera: sprint to the gate, then freeze on the principal ----
  const pos = key<V3>(t, [[46.1, [0, 1.6, -0.6]], [52.6, [0, 1.62, -25.6]], [52.95, [0, 1.55, -26.2]], [53.6, [0, 1.62, -26.4]], [57, [0, 1.66, -27.4]]]);
  const look = key<V3>(t, [[46.1, [0, 1.35, -32]], [52.6, [0, 1.4, -32]], [53.2, [0.25, 1.85, -30.3]], [57, [0.25, 1.95, -30.3]]]);
  const [fov] = key<[number]>(t, [[46.1, [74]], [52.8, [76]], [53.0, [62]], [53.8, [44]], [57, [36]]]);
  const [bx, by] = bob(t, [[46.4, 52.6, 0.3, 0.07]]);
  const jolt = t > 52.8 && t < 53.15 ? Math.sin((t - 52.8) * 60) * 0.02 * (1 - (t - 52.8) / 0.35) : 0;

  // ---- hands ----
  const ph = ((t - 46.4) / 0.3) * Math.PI;
  const runL: HandP = [0.16, -0.3 + Math.sin(ph) * 0.07, -0.52 + Math.sin(ph) * 0.06, 0.6, 0.15, 0.5, 0.95];
  const runR: HandP = [0.16, -0.3 - Math.sin(ph) * 0.07, -0.52 - Math.sin(ph) * 0.06, 0.6, 0.15, 0.5, 0.95];
  const shock: HandP = [0.13, -0.2, -0.55, -1.1, 0.25, 0.1, 0.05];
  const L = key<HandP>(t, [[46.1, DOWN], [46.6, runL], [52.6, runL], [53.1, shock], [55.5, shock], [56.4, DOWN]]);
  const R = key<HandP>(t, [[46.1, DOWN], [46.6, runR], [52.6, runR], [53.1, shock], [55.5, shock], [56.4, DOWN]]);

  // ---- principal steps out from behind the hedge ----
  const step = ramp(t, 52.35, 52.9);
  const px = 2.6 - step * 2.35;

  return (
    <>
      <mesh><sphereGeometry args={[220, 32, 16]} /><meshBasicMaterial map={sky} side={THREE.BackSide} fog={false} /></mesh>
      <fog attach="fog" args={['#ffc69a', 45, 200]} />
      <hemisphereLight args={['#ffd8b8', '#4a5a3a', 0.8]} />
      <directionalLight position={[3, 6, 20]} intensity={1.3} color="#ffe6cc" />
      <mesh position={[-20, 12, -180]}><sphereGeometry args={[12, 24, 16]} /><meshBasicMaterial color="#fff0c0" fog={false} /></mesh>
      <directionalLight position={[-12, 9, -60]} intensity={2.8} color="#ffc890" castShadow {...SHADOW}
        shadow-camera-left={-14} shadow-camera-right={14} shadow-camera-top={20} shadow-camera-bottom={-20} shadow-camera-far={120} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -30]} receiveShadow><planeGeometry args={[200, 200]} /><meshStandardMaterial map={grass} roughness={1} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -16]} receiveShadow><planeGeometry args={[3, 34]} /><meshStandardMaterial map={path} roughness={0.9} /></mesh>
      {/* fence with the gate */}
      {Array.from({length: 26}).map((_, i) => {
        const x = -26 + i * 2.08; if (Math.abs(x) < 1.6) return null;
        return <mesh key={i} position={[x, 0.9, -30.4]} castShadow><cylinderGeometry args={[0.05, 0.05, 1.8, 8]} /><meshStandardMaterial color="#2e3238" metalness={0.5} roughness={0.4} /></mesh>;
      })}
      {[-1, 1].map((s) => (
        <group key={s}>
          {[0.4, 1.0, 1.6].map((y) => <mesh key={y} position={[s * 14, y, -30.4]}><boxGeometry args={[24.8, 0.04, 0.04]} /><meshStandardMaterial color="#2e3238" metalness={0.5} /></mesh>)}
          <mesh position={[s * 1.55, 1.15, -30.4]} castShadow><boxGeometry args={[0.55, 2.3, 0.55]} /><meshStandardMaterial map={brick} /></mesh>
          <mesh position={[s * 1.55, 2.35, -30.4]}><boxGeometry args={[0.65, 0.12, 0.65]} /><meshStandardMaterial color="#d8d0c0" /></mesh>
          <group position={[s * 1.25, 0, -30.4]} rotation={[0, s * 1.2, 0]}>
            <mesh position={[-s * 0.6, 0.9, 0]}><boxGeometry args={[1.2, 1.6, 0.04]} /><meshStandardMaterial color="#2e3238" wireframe /></mesh>
          </group>
        </group>
      ))}
      <RoundedBox args={[3.4, 1.9, 0.9]} radius={0.35} position={[3.6, 0.95, -29.6]} castShadow><meshStandardMaterial color="#2f6a30" roughness={1} /></RoundedBox>
      <RoundedBox args={[3.4, 1.7, 0.9]} radius={0.35} position={[-3.8, 0.85, -29.6]} castShadow><meshStandardMaterial color="#2f6a30" roughness={1} /></RoundedBox>
      <Tree pos={[-6, 0, -8]} /><Tree pos={[7, 0, -14]} s={1.2} /><Tree pos={[-8, 0, -22]} s={1.1} /><Tree pos={[9, 0, -26]} />
      <Tree pos={[-14, 0, -40]} s={1.4} /><Tree pos={[12, 0, -44]} s={1.3} /><Tree pos={[3, 0, -52]} s={1.5} />
      <Bench pos={[-3.2, 0, -12]} rotY={Math.PI / 2} /><Bench pos={[3.2, 0, -19]} rotY={-Math.PI / 2} />
      {[-1.6, -0.8, 0, 0.8].map((x) => <mesh key={x} position={[5 + x, 0.45, -5]}><torusGeometry args={[0.35, 0.03, 8, 20, Math.PI]} /><meshStandardMaterial color="#888" metalness={0.6} /></mesh>)}
      {/* houses beyond the fence */}
      {[-12, 0, 13].map((x, i) => (
        <group key={x} position={[x, 0, -62 - i * 4]}>
          <mesh position={[0, 2.5, 0]}><boxGeometry args={[7, 5, 5]} /><meshStandardMaterial color={['#e8d8c0', '#d8c8e0', '#c8e0d8'][i]} /></mesh>
          <mesh position={[0, 6, 0]} rotation={[0, Math.PI / 4, 0]}><coneGeometry args={[5.2, 2.6, 4]} /><meshStandardMaterial color="#8a4a3a" /></mesh>
        </group>
      ))}
      <Person look={CAST.principal} pos={[px, 0, -30.05]} rotY={-step * 0.15}
        pose={{walk: step * Math.PI * 2, walkAmt: step > 0 && step < 1 ? 1 : 0, brow: -0.8, smile: -0.5, headX: -0.08,
          armL: [-1.25, -1.25, 0.15, -1.45], armR: [-1.15, -1.25, 0.15, -1.45]}}
        tag="PRINCIPAL" tagOpacity={ramp(t, 53.2, 53.6)} />

      <CamRig t={t} pos={[pos[0] + bx, pos[1] + by + jolt, pos[2]]} look={look} fov={fov} roll={bx * 0.8}>
        <Hand side={-1} p={L} />
        <Hand side={1} p={R} />
      </CamRig>
    </>
  );
};
