import React from 'react';
import {RoundedBox} from '@react-three/drei';
import * as THREE from 'three';
import {useCanvasTex, SHADOW, V3} from './util';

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

export const ClassroomSet: React.FC<{t: number; door?: number; children?: React.ReactNode}> = ({t, door = 0, children}) => {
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
      {children}
    </>
  );
};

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

const TrophyCase: React.FC = () => {
  const tape = useCanvasTex(512, 48, (g) => {
    g.fillStyle = '#f2c230'; g.fillRect(0, 0, 512, 48); g.fillStyle = '#111'; g.font = '900 30px Inter';
    for (let x = 0; x < 512; x += 250) g.fillText('DO NOT TOUCH', x + 10, 35);
  });
  return (
    <group position={[-1.95, 0, -7.5]}>
      <RoundedBox args={[0.5, 0.9, 2.5]} radius={0.03} position={[0, 0.45, 0]} castShadow><meshStandardMaterial color="#6a4222" /></RoundedBox>
      <RoundedBox args={[0.5, 0.1, 2.5]} radius={0.03} position={[0, 2.25, 0]}><meshStandardMaterial color="#6a4222" /></RoundedBox>
      <mesh position={[-0.2, 1.6, 0]}><boxGeometry args={[0.04, 1.3, 2.4]} /><meshStandardMaterial color="#3a2414" /></mesh>
      {[-0.8, -0.2, 0.5].map((z, i) => (
        <group key={z} position={[-0.05, 0.9, z]} rotation={i === 1 ? [0, 0, 1.3] : [0, 0, 0]}>
          <mesh position={[0, 0.08, 0]}><boxGeometry args={[0.14, 0.12, 0.14]} /><meshStandardMaterial color="#222" /></mesh>
          <mesh position={[0, 0.3, 0]}><cylinderGeometry args={[0.03, 0.03, 0.3, 10]} /><meshStandardMaterial color="#e0b040" metalness={0.9} roughness={0.25} /></mesh>
          <mesh position={[0, 0.52, 0]}><sphereGeometry args={[0.11, 16, 10, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /><meshStandardMaterial color="#e0b040" metalness={0.9} roughness={0.25} side={THREE.DoubleSide} /></mesh>
        </group>
      ))}
      {[[0.9, 1.9, 0.5, 0.3], [0.4, 1.2, -0.6, -0.4], [1.0, 1.0, 0.9, 0.9]].map(([w, y, z, r], i) => (
        <mesh key={i} position={[0.22, y, z]} rotation={[r, Math.PI / 2, 0]}><planeGeometry args={[w * 0.5, w * 0.6]} /><meshStandardMaterial color="#cfe8ff" transparent opacity={0.35} roughness={0} side={THREE.DoubleSide} /></mesh>
      ))}
      {[[-0.35, 1.5], [0.35, 1.25]].map(([r, y], i) => (
        <mesh key={i} position={[0.27, y, 0]} rotation={[r, Math.PI / 2, 0]}><planeGeometry args={[2.8, 0.13]} /><meshStandardMaterial map={tape} side={THREE.DoubleSide} /></mesh>
      ))}
      {[[0.5, 0.3], [0.8, -0.4], [0.35, 0.9], [0.95, 0.2]].map(([x, z], i) => (
        <mesh key={i} position={[x, 0.01, z]} rotation={[-Math.PI / 2, 0, i]}><circleGeometry args={[0.06 + i * 0.02, 3]} /><meshStandardMaterial color="#e6f4ff" roughness={0} metalness={0.5} /></mesh>
      ))}
    </group>
  );
};

const CCTVCam: React.FC<{t: number}> = ({t}) => (
  <group position={[-0.6, 2.9, -10.5]} rotation={[0.45, -0.55, 0]}>
    <mesh position={[0, 0.12, 0]}><cylinderGeometry args={[0.03, 0.03, 0.2, 8]} /><meshStandardMaterial color="#ddd" /></mesh>
    <RoundedBox args={[0.18, 0.16, 0.36]} radius={0.04}><meshStandardMaterial color="#eeeeee" roughness={0.4} /></RoundedBox>
    <mesh position={[0, 0, 0.19]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.06, 0.06, 0.04, 16]} /><meshStandardMaterial color="#111" roughness={0.1} /></mesh>
    <mesh position={[0.06, 0.05, 0.19]}><sphereGeometry args={[0.014, 8, 6]} /><meshBasicMaterial color={Math.floor(t * 2) % 2 ? '#ff2020' : '#550000'} /></mesh>
  </group>
);

export const CorridorSet: React.FC<{t: number; closet?: number; children?: React.ReactNode}> = ({t, closet = 0, children}) => {
  const sign = useCanvasTex(256, 96, (g) => {
    g.fillStyle = '#1d2a3a'; g.fillRect(0, 0, 256, 96); g.fillStyle = '#fff'; g.font = '900 34px Inter'; g.textAlign = 'center';
    g.fillText('JANITOR', 128, 42); g.fillStyle = '#ff5a4a'; g.font = '800 26px Inter'; g.fillText('CCTV ROOM', 128, 78);
  });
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
      <LockerRun x={-1.95} z0={-1} z1={-6.2} tex={locker} side={1} />
      <LockerRun x={-1.95} z0={-8.8} z1={-19.6} tex={locker} side={1} />
      <TrophyCase />
      <CCTVCam t={t} />
      <mesh position={[-2.12, 3.0, -15.6]}><boxGeometry args={[0.03, 0.03, 10.2]} /><meshStandardMaterial color="#111" /></mesh>
      <mesh position={[-1.35, 3.03, -10.5]}><boxGeometry args={[1.55, 0.03, 0.03]} /><meshStandardMaterial color="#111" /></mesh>
      <mesh position={[-2.18, 2.6, -21]} rotation={[0, Math.PI / 2, 0]}><planeGeometry args={[1.1, 0.42]} /><meshStandardMaterial map={sign} emissive="#ffffff" emissiveIntensity={0.15} emissiveMap={sign} /></mesh>
      <LockerRun x={-1.95} z0={-22.4} z1={-38} tex={locker} side={1} />
      <LockerRun x={1.95} z0={-1} z1={-13.3} tex={locker} side={-1} />
      <LockerRun x={1.95} z0={-15.7} z1={-38} tex={locker} side={-1} />
      <mesh position={[2.18, 2.45, -9]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[1.4, 0.9]} /><meshStandardMaterial map={notice} /></mesh>
      {/* janitor closet door */}
      <mesh position={[-2.25, 1.15, -21]} ><boxGeometry args={[0.12, 2.3, 1.1]} /><meshStandardMaterial color="#7a8a96" /></mesh>
      <group position={[-2.2, 0, -20.45]} rotation={[0, -closet * 1.4, 0]}>
        <RoundedBox args={[0.06, 2.2, 1.0]} radius={0.02} position={[0, 1.1, -0.5]}><meshStandardMaterial color="#5a6f80" /></RoundedBox>
      </group>
      <mesh position={[-4, 1.5, -21]}><boxGeometry args={[3, 3, 1.2]} /><meshBasicMaterial color="#1a1c22" /></mesh>
      {/* end doors glowing with daylight */}
      <mesh position={[0, 1.4, -38.5]}><planeGeometry args={[2.6, 2.6]} /><meshBasicMaterial color="#fff6e0" /></mesh>
      <mesh position={[0, 1.4, -38.45]}><boxGeometry args={[0.08, 2.6, 0.05]} /><meshStandardMaterial color="#555" /></mesh>
      <mesh position={[0, 2.8, -38.5]}><boxGeometry args={[4.4, 0.5, 0.2]} /><meshStandardMaterial color="#e9e2cf" /></mesh>
      {children}
    </>
  );
};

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


export const YardSet: React.FC<{children?: React.ReactNode}> = ({children}) => {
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
      {children}
    </>
  );
};

// ---------------- CCTV closet ----------------
export type ScreenMode = {mode: 'idle' | 'tape' | 'footage' | 'zoom' | 'save'; p?: number; t: number};

const drawScreen = (g: CanvasRenderingContext2D, s: ScreenMode) => {
  const W = 640, H = 400, p = s.p ?? 0;
  g.fillStyle = '#071018'; g.fillRect(0, 0, W, H);
  g.font = '700 22px "DejaVu Sans Mono", monospace';
  const stamp = (txt: string) => { g.fillStyle = '#e8f0ff'; g.fillText(txt, 16, H - 16); };
  if (s.mode === 'idle') {
    for (let i = 0; i < 4; i++) {
      const x = (i % 2) * 320, y = Math.floor(i / 2) * 200;
      g.fillStyle = ['#2a3a44', '#33403a', '#3a3440', '#2e3a3e'][i]; g.fillRect(x + 4, y + 4, 312, 192);
      g.fillStyle = 'rgba(255,255,255,.12)'; for (let k = 0; k < 6; k++) g.fillRect(x + 20 + k * 48, y + 60, 30, 110);
      g.fillStyle = '#fff'; g.fillText(`CAM ${i + 1}`, x + 14, y + 30);
    }
  } else if (s.mode === 'tape') {
    g.fillStyle = '#9fe0ff'; g.font = '900 30px "DejaVu Sans Mono", monospace'; g.fillText('RECORDINGS', 24, 50);
    g.font = '700 24px "DejaVu Sans Mono", monospace';
    ['CAM 1  FRONT GATE', 'CAM 2  CANTEEN', 'CAM 3  TROPHY CASE', 'CAM 4  GYM'].forEach((l, i) => {
      if (i === 2) { g.fillStyle = '#1c6aa8'; g.fillRect(16, 78 + i * 46, W - 32, 40); }
      g.fillStyle = '#fff'; g.fillText(l + '   12:41', 28, 106 + i * 46);
    });
    g.fillStyle = '#ff4a3a'; g.font = '900 30px "DejaVu Sans Mono", monospace';
    const left = Math.max(0, 6840 - Math.floor(s.t)); g.fillText(`AUTO-WIPE IN ${Math.floor(left / 3600)}:${String(Math.floor(left % 3600 / 60)).padStart(2, '0')}:${String(left % 60).padStart(2, '0')}`, 24, 340);
  } else if (s.mode === 'footage') {
    g.fillStyle = '#3a4248'; g.fillRect(0, 0, W, H);
    g.fillStyle = '#5a6268'; g.beginPath(); g.moveTo(0, H); g.lineTo(220, 170); g.lineTo(420, 170); g.lineTo(W, H); g.fill();
    g.fillStyle = '#2a4a66'; for (let i = 0; i < 6; i++) g.fillRect(430 + i * 34, 120 - i * 6, 28, 200 - i * 12);
    g.fillStyle = '#6a4222'; g.fillRect(90, 150, 150, 170); g.fillStyle = p > 0.62 ? 'rgba(200,230,255,.15)' : 'rgba(200,230,255,.5)'; g.fillRect(100, 160, 130, 90);
    g.fillStyle = '#e0b040'; g.fillRect(140, 215, 14, 30); g.fillRect(185, 215, 14, 30);
    const x = 250 - Math.min(1, p * 1.4) * 40, sw = Math.sin(p * 18) * 0.9;
    g.fillStyle = '#22305a'; g.fillRect(x - 18, 200, 36, 70); g.fillRect(x - 15, 270, 12, 50); g.fillRect(x + 3, 270, 12, 50);
    g.fillStyle = '#e0b48e'; g.beginPath(); g.arc(x, 185, 16, 0, 7); g.fill();
    g.fillStyle = '#c2873a'; g.beginPath(); g.arc(x, 178, 17, Math.PI, 0); g.fill();
    g.save(); g.translate(x - 16, 210); g.rotate(-1.2 + sw); g.fillStyle = '#22305a'; g.fillRect(-6, 0, 12, 46); g.restore();
    if (p > 0.62) { g.strokeStyle = '#e6f4ff'; g.lineWidth = 3; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(165, 205); g.lineTo(165 + Math.cos(i) * 80, 205 + Math.sin(i * 2.3) * 60); g.stroke(); } }
    g.fillStyle = 'rgba(255,0,0,.9)'; g.beginPath(); g.arc(W - 30, 28, 9, 0, 7); g.fill(); g.fillStyle = '#fff'; g.fillText('REC  CAM 3', W - 190, 36);
    stamp(`12:41:${String(Math.floor(p * 9) + 2).padStart(2, '0')}`);
  } else if (s.mode === 'zoom') {
    g.fillStyle = '#3a4248'; g.fillRect(0, 0, W, H);
    const px = 16;
    for (let y = 0; y < H; y += px) for (let x = 0; x < W; x += px) {
      const dx = (x - 320) / 120, dy = (y - 200) / 120, r = dx * dx + dy * dy;
      let c = '#3a4248';
      if (r < 1) c = dy < -0.35 ? '#c2873a' : '#e0b48e';
      if (r < 1 && Math.abs(dy + 0.05) < 0.1 && (Math.abs(dx - 0.35) < 0.12 || Math.abs(dx + 0.35) < 0.12)) c = '#1a1a1a';
      if (r >= 1 && r < 1.6 && dy < -0.2) c = '#c2873a';
      g.fillStyle = c; g.fillRect(x, y, px - 1, px - 1);
    }
    g.fillStyle = 'rgba(255,40,30,.9)'; g.fillRect(0, H - 70, W, 70);
    g.fillStyle = '#fff'; g.font = '900 40px "DejaVu Sans Mono", monospace'; g.fillText('MATCH: KAI', 170, H - 22);
  } else {
    g.fillStyle = '#9fe0ff'; g.font = '900 32px "DejaVu Sans Mono", monospace'; g.fillText(p < 1 ? 'SAVING TO USB...' : 'SAVED TO USB', 120, 150);
    g.strokeStyle = '#9fe0ff'; g.lineWidth = 4; g.strokeRect(100, 190, 440, 50);
    g.fillStyle = '#3ad070'; g.fillRect(106, 196, 428 * Math.min(1, p), 38);
    g.fillStyle = '#fff'; g.fillText(`${Math.floor(Math.min(1, p) * 100)}%`, 280, 300);
  }
  g.fillStyle = 'rgba(255,255,255,.05)'; for (let y = 0; y < H; y += 4) g.fillRect(0, y, W, 1);
};

export const Monitor: React.FC<{pos: V3; rotY?: number; size?: [number, number]; screen: ScreenMode}> = ({pos, rotY = 0, size = [0.72, 0.45], screen}) => {
  const {canvas, tex} = React.useMemo(() => {
    const c = document.createElement('canvas'); c.width = 640; c.height = 400;
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace;
    return {canvas: c, tex: tx};
  }, []);
  drawScreen(canvas.getContext('2d')!, screen);
  tex.needsUpdate = true;
  return (
    <group position={pos} rotation={[0, rotY, 0]}>
      <RoundedBox args={[size[0] + 0.06, size[1] + 0.06, 0.05]} radius={0.015}><meshStandardMaterial color="#15171c" roughness={0.4} /></RoundedBox>
      <mesh position={[0, 0, 0.027]}><planeGeometry args={size} /><meshBasicMaterial map={tex} toneMapped={false} /></mesh>
      <mesh position={[0, -size[1] / 2 - 0.12, -0.02]}><boxGeometry args={[0.05, 0.2, 0.05]} /><meshStandardMaterial color="#15171c" /></mesh>
      <pointLight position={[0, 0, 0.4]} intensity={1.2} distance={2.5} color="#9fd0ff" />
    </group>
  );
};

export const ClosetSet: React.FC<{t: number; screen: ScreenMode; exit?: number; children?: React.ReactNode}> = ({t, screen, exit = 0, children}) => {
  const exitSign = useCanvasTex(256, 96, (g) => { g.fillStyle = '#0f8a3a'; g.fillRect(0, 0, 256, 96); g.fillStyle = '#fff'; g.font = '900 60px Inter'; g.textAlign = 'center'; g.fillText('EXIT', 128, 70); });
  const swing = Math.sin(t * 1.3) * 0.12;
  return (
    <>
      <color attach="background" args={['#05070a']} />
      <hemisphereLight args={['#8090a8', '#2a2018', 0.35]} />
      <group position={[Math.sin(swing) * 0.3, 2.45, -0.2]}>
        <mesh><sphereGeometry args={[0.06, 12, 10]} /><meshBasicMaterial color="#ffe0a0" /></mesh>
        <pointLight intensity={5} distance={7} color="#ffcf8a" castShadow {...SHADOW} />
      </group>
      <mesh position={[0, 2.75, -0.2]}><cylinderGeometry args={[0.005, 0.005, 0.5, 4]} /><meshBasicMaterial color="#222" /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[3.4, 3.6]} /><meshStandardMaterial color="#5a5650" roughness={0.9} /></mesh>
      <mesh position={[0, 2.9, 0]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[3.4, 3.6]} /><meshStandardMaterial color="#3a3a3a" /></mesh>
      <mesh position={[0, 1.45, -1.75]} receiveShadow><boxGeometry args={[3.4, 2.9, 0.1]} /><meshStandardMaterial color="#6a7068" /></mesh>
      <mesh position={[-1.7, 1.45, 0]} receiveShadow><boxGeometry args={[0.1, 2.9, 3.6]} /><meshStandardMaterial color="#6a7068" /></mesh>
      <mesh position={[1.7, 1.45, 0.75]} receiveShadow><boxGeometry args={[0.1, 2.9, 2.1]} /><meshStandardMaterial color="#6a7068" /></mesh>
      <mesh position={[1.7, 2.6, -1.05]}><boxGeometry args={[0.1, 0.6, 1.3]} /><meshStandardMaterial color="#6a7068" /></mesh>
      <mesh position={[1.7, 1.45, -1.65]}><boxGeometry args={[0.1, 2.9, 0.1]} /><meshStandardMaterial color="#6a7068" /></mesh>
      <group position={[1.68, 0, -0.45]} rotation={[0, exit * 1.3, 0]}>
        <RoundedBox args={[0.06, 2.25, 1.1]} radius={0.02} position={[0, 1.12, -0.55]}><meshStandardMaterial color="#4a6a5a" /></RoundedBox>
        <mesh position={[-0.06, 1.0, -0.95]}><boxGeometry args={[0.05, 0.05, 0.5]} /><meshStandardMaterial color="#ccc" metalness={0.7} /></mesh>
      </group>
      <mesh position={[3.5, 1.2, -1.0]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[4, 3]} /><meshBasicMaterial color="#ffd9a8" /></mesh>
      <mesh position={[1.64, 2.55, -1.0]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[0.5, 0.19]} /><meshBasicMaterial map={exitSign} /></mesh>
      <mesh position={[1.62, 2.55, -1.0]}><boxGeometry args={[0.01, 0.01, 0.01]} /><meshBasicMaterial /></mesh>
      <pointLight position={[1.4, 2.5, -1.0]} intensity={1} distance={2} color="#40ff80" />
      {/* desk + monitors */}
      <RoundedBox args={[2.0, 0.06, 0.7]} radius={0.02} position={[0, 0.78, -1.3]} castShadow receiveShadow><meshStandardMaterial color="#4a3a2a" /></RoundedBox>
      {[-0.9, 0.9].map((x) => <mesh key={x} position={[x, 0.39, -1.3]}><boxGeometry args={[0.06, 0.78, 0.6]} /><meshStandardMaterial color="#2a2a2a" /></mesh>)}
      <Monitor pos={[0, 1.27, -1.5]} size={[0.8, 0.5]} screen={screen} />
      <Monitor pos={[-0.7, 1.2, -1.4]} rotY={0.4} size={[0.5, 0.32]} screen={{mode: 'idle', t}} />
      <Monitor pos={[0.7, 1.2, -1.4]} rotY={-0.4} size={[0.5, 0.32]} screen={{mode: 'idle', t: t + 7}} />
      <RoundedBox args={[0.5, 0.025, 0.16]} radius={0.01} position={[0, 0.82, -1.08]}><meshStandardMaterial color="#222" /></RoundedBox>
      <mesh position={[0.55, 0.86, -1.1]}><cylinderGeometry args={[0.04, 0.035, 0.1, 14]} /><meshStandardMaterial color="#b03a2a" /></mesh>
      {/* shelves with cleaning supplies */}
      {[0.5, 1.1, 1.7].map((y) => (
        <group key={y}>
          <mesh position={[-1.45, y, 0.4]}><boxGeometry args={[0.4, 0.04, 1.8]} /><meshStandardMaterial color="#7a6a50" /></mesh>
          {[-0.4, 0.0, 0.45, 0.9].map((z, i) => (
            <mesh key={z} position={[-1.45, y + 0.14, z + 0.1]} castShadow><cylinderGeometry args={[0.08, 0.08, 0.24, 12]} /><meshStandardMaterial color={['#d84a3a', '#3a8ad8', '#e8d04a', '#e0e0e0'][(i + Math.round(y * 3)) % 4]} /></mesh>
          ))}
        </group>
      ))}
      <RoundedBox args={[0.5, 0.42, 0.42]} radius={0.06} position={[1.1, 0.25, 0.9]} castShadow><meshStandardMaterial color="#f2c230" /></RoundedBox>
      <mesh position={[0, 1.4, 1.8]}><boxGeometry args={[3.4, 2.9, 0.1]} /><meshStandardMaterial color="#6a7068" /></mesh>
      {children}
    </>
  );
};
