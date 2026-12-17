import React from 'react';
import {RoundedBox} from '@react-three/drei';
import * as THREE from 'three';
import {CamRig, key, ramp, bob, useCanvasTex, SHADOW, V3} from './util';
import {Person, CAST} from './Person';
import {Hand, HandP, DOWN} from './Hands';

const M: React.FC<{c: string; r?: number; map?: THREE.Texture}> = ({c, r = 0.8, map}) => <meshStandardMaterial color={c} roughness={r} map={map} />;

const Desk: React.FC<{pos: V3; chair?: boolean}> = ({pos, chair = true}) => (
  <group position={pos}>
    <RoundedBox args={[1.05, 0.05, 0.62]} radius={0.02} position={[0, 0.74, 0]} castShadow receiveShadow><M c="#c79a62" r={0.55} /></RoundedBox>
    {[[-0.46, -0.26], [0.46, -0.26], [-0.46, 0.26], [0.46, 0.26]].map(([x, z], i) => (
      <mesh key={i} position={[x, 0.36, z]} castShadow><cylinderGeometry args={[0.018, 0.018, 0.72, 8]} /><M c="#5a5f68" r={0.4} /></mesh>
    ))}
    <RoundedBox args={[0.9, 0.16, 0.5]} radius={0.02} position={[0, 0.6, 0]}><M c="#6a6f78" r={0.5} /></RoundedBox>
    {chair && (
      <group position={[0, 0, 0.6]}>
        <RoundedBox args={[0.46, 0.04, 0.42]} radius={0.015} position={[0, 0.45, 0]} castShadow><M c="#2f6fb5" r={0.5} /></RoundedBox>
        <RoundedBox args={[0.46, 0.36, 0.04]} radius={0.015} position={[0, 0.72, 0.2]} castShadow><M c="#2f6fb5" r={0.5} /></RoundedBox>
        {[[-0.2, -0.18], [0.2, -0.18], [-0.2, 0.18], [0.2, 0.18]].map(([x, z], i) => (
          <mesh key={i} position={[x, 0.22, z]}><cylinderGeometry args={[0.014, 0.014, 0.44, 6]} /><M c="#5a5f68" r={0.4} /></mesh>
        ))}
      </group>
    )}
  </group>
);

const Clock: React.FC<{t: number}> = ({t}) => {
  const face = useCanvasTex(256, 256, (g) => {
    g.fillStyle = '#fff'; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill();
    g.fillStyle = '#222';
    for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; g.fillRect(124 + Math.sin(a) * 100, 124 - Math.cos(a) * 100, 8, 8); }
  });
  const sec = t; const min = t / 60;
  return (
    <group position={[-3.2, 2.75, -5.92]}>
      <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.36, 0.36, 0.06, 32]} /><M c="#1a1a1a" r={0.3} /></mesh>
      <mesh position={[0, 0, 0.032]}><circleGeometry args={[0.32, 32]} /><meshStandardMaterial map={face} roughness={0.4} /></mesh>
      <mesh position={[0, 0, 0.04]} rotation={[0, 0, -(min / 60) * Math.PI * 2]}><boxGeometry args={[0.02, 0.5, 0.01]} /><M c="#111" /></mesh>
      <mesh position={[0, 0, 0.042]} rotation={[0, 0, -((3 + min / 60) / 12) * Math.PI * 2]}><boxGeometry args={[0.03, 0.32, 0.01]} /><M c="#111" /></mesh>
      <mesh position={[0, 0, 0.045]} rotation={[0, 0, -(sec / 60) * Math.PI * 2]}><boxGeometry args={[0.008, 0.56, 0.01]} /><meshBasicMaterial color="#d22" /></mesh>
    </group>
  );
};

export const Classroom: React.FC<{t: number}> = ({t}) => {
  const floor = useCanvasTex(512, 512, (g) => {
    for (let i = 0; i < 8; i++) { g.fillStyle = ['#b98a5a', '#b0814f', '#c09160', '#a97b4c'][i % 4]; g.fillRect(0, i * 64, 512, 64); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, i * 64, 512, 2); g.fillRect(((i * 197) % 512), i * 64, 2, 64); }
  }, [4, 4]);
  const board = useCanvasTex(1024, 320, (g) => {
    g.fillStyle = '#23402f'; g.fillRect(0, 0, 1024, 320);
    g.fillStyle = 'rgba(255,255,255,.08)'; for (let i = 0; i < 40; i++) g.fillRect(Math.random() * 1024, Math.random() * 320, 120, 3);
    g.fillStyle = '#f4f1e6'; g.font = '700 92px "DejaVu Serif", serif'; g.textAlign = 'center'; g.fillText('DETENTION', 512, 130);
    g.font = '500 48px "DejaVu Serif", serif'; g.fillText('No talking. No leaving.  3:00 - 5:00', 512, 230);
  });
  const poster = useCanvasTex(256, 360, (g) => {
    g.fillStyle = '#f2c230'; g.fillRect(0, 0, 256, 360); g.fillStyle = '#c0392b'; g.beginPath(); g.arc(128, 150, 80, 0, 7); g.fill();
    g.fillStyle = '#222'; g.font = '900 40px Inter'; g.textAlign = 'center'; g.fillText('READ!', 128, 310);
  });
  const sky = useCanvasTex(16, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#5aa8f0'); gr.addColorStop(1, '#ffe2b0'); g.fillStyle = gr; g.fillRect(0, 0, 16, 256); });

  // ---- camera path (seconds) ----
  const SEAT: V3 = [0, 1.15, 3.1];
  const pos = key<V3>(t, [
    [0, SEAT], [12.6, SEAT], [14.2, [0.05, 1.62, 3.05]], [15.4, [1.3, 1.6, 2.5]], [17.4, [1.3, 1.58, 0.4]],
    [19.8, [1.45, 1.56, -2.4]], [20.3, [1.55, 1.52, -2.75]], [24.6, [1.55, 1.52, -2.75]], [27.1, [2.3, 1.58, -3.0]],
    [28.3, [3.95, 1.6, -3.0]], [30.2, [4.05, 1.6, -3.0]], [32.2, [6.2, 1.6, -3.1]],
  ]);
  const look = key<V3>(t, [
    [0, [-3.2, 2.6, -6]], [3.0, [-3.2, 2.55, -6]], [4.3, [2.2, 1.05, -5.1]], [7.7, [2.1, 1.0, -5.1]], [8.9, [2.6, 1.15, 3.1]],
    [11.7, [2.6, 1.1, 3.0]], [12.4, [0.0, 0.7, 1.8]], [13.4, [0.0, 0.8, 1.6]], [14.6, [0.6, 1.3, 0]], [17.0, [1.4, 1.3, -4]],
    [19.4, [2.2, 1.0, -5.0]], [20.3, [2.2, 1.3, -5.0]], [24.4, [2.2, 1.3, -5.0]], [25.6, [4.9, 1.2, -3.0]], [32.2, [10, 1.5, -3.1]],
  ]);
  const [fov] = key<[number]>(t, [[0, [68]], [19.9, [68]], [20.6, [34]], [23.9, [30]], [24.8, [68]]]);
  const [bx, by] = bob(t, [[14.6, 19.8, 0.62, 0.035], [27.2, 28.3, 0.62, 0.03], [30.3, 32.2, 0.5, 0.04]]);
  const shake = t > 13.2 && t < 13.9 ? Math.sin(t * 90) * 0.004 : 0;

  // ---- hands ----
  const rest: HandP = [0.13, -0.31, -0.58, 0.1, 0.3, 0.15, 0.45];
  const press: HandP = [0.13, -0.34, -0.55, 0.0, 0.25, 0.05, 0.05];
  const sneak: HandP = [0.14, -0.28, -0.56, 0.35, 0.2, 0.3, 0.55];
  const L = key<HandP>(t, [[0, rest], [12.2, rest], [12.8, press], [13.6, press], [14.4, DOWN], [14.9, DOWN], [15.6, sneak], [19.6, sneak], [20.2, DOWN], [31, DOWN]]);
  const reach: HandP = [0.07, -0.2, -0.6, 0.15, -0.3, -0.9, 0.85];
  const pull: HandP = [0.11, -0.22, -0.48, 0.15, -0.3, -0.9, 0.9];
  const R = key<HandP>(t, [[0, rest], [12.2, rest], [12.8, press], [13.6, press], [14.4, DOWN], [14.9, DOWN], [15.6, sneak], [19.6, sneak], [20.2, DOWN],
    [26.8, DOWN], [27.8, reach], [28.6, reach], [30.0, pull], [30.6, DOWN]]);
  const wig = Math.sin(t * 10.1) * 0.006;

  // ---- characters ----
  const eyeOpen = ramp(t, 20.25, 20.5) * (1 - ramp(t, 23.5, 23.9));
  const tagIn = (a: number, b: number) => ramp(t, a, a + 0.4) * (1 - ramp(t, b, b + 0.4));
  const devPoint = ramp(t, 9.0, 9.6) * (1 - ramp(t, 11.8, 12.4));
  const door = ramp(t, 28.4, 30.0) * 1.35;

  return (
    <>
      <color attach="background" args={['#cfe6ff']} />
      <hemisphereLight args={['#fff4e6', '#7a6450', 0.75]} />
      <ambientLight intensity={0.15} />
      <directionalLight position={[-14, 9, 2]} intensity={2.4} color="#ffe2b8" castShadow {...SHADOW}
        shadow-camera-left={-9} shadow-camera-right={9} shadow-camera-top={9} shadow-camera-bottom={-9} />
      <pointLight position={[0, 3.3, 0]} intensity={6} distance={12} color="#fff6e8" />
      {/* room shell */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[10, 12.2]} /><M c="#ffffff" r={0.5} map={floor} /></mesh>
      <mesh position={[0, 3.4, 0]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[10, 12.2]} /><meshStandardMaterial color="#efece4" emissive="#bdb8ac" /></mesh>
      {[[-1.5, -2], [1.5, -2], [-1.5, 2], [1.5, 2]].map(([x, z], i) => (
        <mesh key={i} position={[x, 3.38, z]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[1.2, 0.5]} /><meshBasicMaterial color="#fffdf5" /></mesh>
      ))}
      <mesh position={[0, 1.7, -6.1]} receiveShadow><boxGeometry args={[10, 3.4, 0.2]} /><M c="#ece3cf" /></mesh>
      <mesh position={[0, 1.7, 6.1]} receiveShadow><boxGeometry args={[10, 3.4, 0.2]} /><M c="#ece3cf" /></mesh>
      <mesh position={[0, 0.5, -5.98]}><boxGeometry args={[10, 1.0, 0.05]} /><M c="#4f7a64" /></mesh>
      <mesh position={[0, 0.5, 5.98]}><boxGeometry args={[10, 1.0, 0.05]} /><M c="#4f7a64" /></mesh>
      {/* left wall with windows */}
      <mesh position={[-5.1, 0.45, 0]} receiveShadow><boxGeometry args={[0.2, 0.9, 12.2]} /><M c="#4f7a64" /></mesh>
      <mesh position={[-5.1, 3.05, 0]}><boxGeometry args={[0.2, 0.7, 12.2]} /><M c="#ece3cf" /></mesh>
      {[-4.6, -1.5, 1.6, 4.7].map((z) => <mesh key={z} position={[-5.1, 1.8, z]}><boxGeometry args={[0.22, 1.9, 0.6]} /><M c="#ece3cf" /></mesh>)}
      {[-3.05, 0.05, 3.15].map((z) => (
        <group key={z}>
          <mesh position={[-5.05, 1.8, z]}><boxGeometry args={[0.06, 1.9, 0.06]} /><M c="#f8f8f8" r={0.3} /></mesh>
          <mesh position={[-5.05, 1.8, z]}><boxGeometry args={[0.06, 0.05, 2.5]} /><M c="#f8f8f8" r={0.3} /></mesh>
        </group>
      ))}
      <mesh position={[-9, 2, 0]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[30, 12]} /><meshBasicMaterial map={sky} /></mesh>
      {[-3, 1, 4].map((z, i) => <mesh key={z} position={[-11, 1.2 + i * 0.3, z]}><sphereGeometry args={[1.6, 16, 12]} /><meshStandardMaterial color="#4f9a48" /></mesh>)}
      {/* right wall with door */}
      <mesh position={[5.1, 1.7, 1.75]} receiveShadow><boxGeometry args={[0.2, 3.4, 8.7]} /><M c="#ece3cf" /></mesh>
      <mesh position={[5.1, 1.7, -5.0]} receiveShadow><boxGeometry args={[0.2, 3.4, 2.2]} /><M c="#ece3cf" /></mesh>
      <mesh position={[5.1, 2.85, -3.15]}><boxGeometry args={[0.2, 1.1, 1.5]} /><M c="#ece3cf" /></mesh>
      <mesh position={[5.1, 0.5, 1.75]}><boxGeometry args={[0.25, 1.0, 8.7]} /><M c="#4f7a64" /></mesh>
      <mesh position={[7.5, 1.6, -3.1]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[6, 4]} /><meshBasicMaterial color="#fffaf0" /></mesh>
      <group position={[5.05, 0, -2.45]} rotation={[0, door, 0]}>
        <RoundedBox args={[0.07, 2.28, 1.0]} radius={0.02} position={[0, 1.14, -0.5]} castShadow><M c="#9a6a3c" r={0.6} /></RoundedBox>
        <mesh position={[0, 1.65, -0.5]}><boxGeometry args={[0.08, 0.5, 0.35]} /><meshStandardMaterial color="#cfe8ff" roughness={0.1} /></mesh>
        <mesh position={[-0.07, 1.05, -0.88]}><sphereGeometry args={[0.04, 12, 10]} /><M c="#c8b070" r={0.2} /></mesh>
      </group>
      {/* front: board, clock, poster */}
      <mesh position={[0.4, 1.75, -5.95]}><planeGeometry args={[4.4, 1.4]} /><meshStandardMaterial map={board} roughness={0.9} /></mesh>
      <mesh position={[0.4, 1.75, -5.97]}><boxGeometry args={[4.6, 1.6, 0.05]} /><M c="#8a6a48" /></mesh>
      <Clock t={t} />
      <mesh position={[-4.98, 1.7, 5.0]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[0.7, 1.0]} /><meshStandardMaterial map={poster} /></mesh>
      <mesh position={[4.98, 1.7, 3.5]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[0.7, 1.0]} /><meshStandardMaterial map={poster} /></mesh>
      {/* desks */}
      {[-2.6, 0, 2.6].map((x) => [-1.5, 0.5, 2.5].map((z) => <Desk key={`${x}${z}`} pos={[x, 0, z]} />))}
      {/* books + pencil on my desk */}
      <RoundedBox args={[0.3, 0.04, 0.22]} radius={0.01} position={[-0.25, 0.79, 2.4]} rotation={[0, 0.2, 0]}><M c="#c0392b" /></RoundedBox>
      <mesh position={[0.2, 0.775, 2.35]} rotation={[0, 0.6, Math.PI / 2]}><cylinderGeometry args={[0.008, 0.008, 0.18, 6]} /><M c="#f2c230" /></mesh>
      {/* teacher desk */}
      <group position={[2.2, 0, -4.4]}>
        <RoundedBox args={[1.7, 0.08, 0.85]} radius={0.02} position={[0, 0.78, 0]} castShadow receiveShadow><M c="#7a4e2a" r={0.5} /></RoundedBox>
        <RoundedBox args={[1.6, 0.7, 0.05]} radius={0.02} position={[0, 0.4, 0.38]}><M c="#6a4222" /></RoundedBox>
        <mesh position={[-0.5, 0.86, 0.1]}><sphereGeometry args={[0.06, 14, 12]} /><M c="#c0302a" r={0.3} /></mesh>
        <RoundedBox args={[0.4, 0.12, 0.3]} radius={0.01} position={[0.45, 0.88, 0]}><M c="#2c5a8a" /></RoundedBox>
        <mesh position={[0.1, 0.83, 0.15]} rotation={[-Math.PI / 2, 0, 0.3]}><planeGeometry args={[0.5, 0.35]} /><M c="#eae6da" /></mesh>
      </group>
      <Person look={CAST.grimes} pos={[2.2, 0, -5.15]} pose={{sit: true, headX: 0.55 - eyeOpen * 0.25, eyeL: 0.06, eyeR: 0.06 + eyeOpen, brow: eyeOpen * 0.6, smile: -0.2, lean: 0.12,
        armL: [-1.1, 0.25, 0.1, -0.9], armR: [-1.1, 0.25, 0.1, -0.9]}} tag="MR. GRIMES" tagOpacity={tagIn(4.3, 7.6)} />
      <Person look={CAST.dev} pos={[2.6, 0, 3.15]} rotY={Math.PI}
        pose={{sit: true, headY: 1.15 * ramp(t, 8.6, 9.2) * (1 - ramp(t, 12.4, 13)), brow: 0.6 * devPoint, smile: 0.5,
          armR: [-1.45 * devPoint - 0.5 * (1 - devPoint), -0.9 * devPoint, 0.1, -0.2 - 0.6 * (1 - devPoint)], armL: [-0.5, 0, 0.1, -0.8]}}
        tag="DEV" tagOpacity={tagIn(8.8, 12.0)} />
      <Person look={CAST.kai} pos={[-2.6, 0, -0.85]} rotY={Math.PI} pose={{sit: true, headX: 1.0, lean: 0.4, eyeL: 0.06, eyeR: 0.06, armL: [-1.4, 0.3, 0.2, -1.2], armR: [-1.4, 0.3, 0.2, -1.2]}} />

      <CamRig t={t} pos={[pos[0] + bx, pos[1] + by + shake, pos[2]]} look={look} fov={fov} roll={bx * 0.6}>
        <Hand side={-1} p={[L[0], L[1] + wig, L[2], L[3], L[4], L[5], L[6]]} />
        <Hand side={1} p={[R[0], R[1] - wig, R[2], R[3], R[4], R[5], R[6]]} />
      </CamRig>
    </>
  );
};
