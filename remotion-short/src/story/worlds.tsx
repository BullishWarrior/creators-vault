import React from 'react';
import * as THREE from 'three';
import {Sky, Sun, Sea, BlockPerson, CamRig, FPArm, kf, V3} from './common';

type W = {t: number; p: number};
const M = (c: string, r = 0.9) => <meshStandardMaterial color={c} roughness={r} flatShading />;

const Rock: React.FC<{pos: V3; s: number; c?: string}> = ({pos, s, c = '#2e3440'}) => (
  <mesh position={pos} scale={[s, s * 0.8, s]} castShadow receiveShadow rotation={[0.3, pos[0], 0]}>
    <dodecahedronGeometry args={[1, 0]} />{M(c)}
  </mesh>
);

const Lighthouse: React.FC<{pos: V3}> = ({pos}) => (
  <group position={pos}>
    {[0, 1, 2, 3].map((i) => (
      <mesh key={i} position={[0, 1.5 + i * 3, 0]} castShadow>
        <cylinderGeometry args={[1.6 - i * 0.2, 1.8 - i * 0.2, 3, 12]} />{M(i % 2 ? '#e84040' : '#f4f4f4')}
      </mesh>
    ))}
    <mesh position={[0, 13, 0]}><cylinderGeometry args={[1.1, 1.1, 1.6, 12]} /><meshStandardMaterial color="#ffe9a0" emissive="#ffd060" emissiveIntensity={1.5} /></mesh>
    <mesh position={[0, 14.4, 0]}><coneGeometry args={[1.5, 1.4, 12]} />{M('#222')}</mesh>
  </group>
);

const Palm: React.FC<{pos: V3; h?: number}> = ({pos, h = 6}) => (
  <group position={pos}>
    <mesh position={[0, h / 2, 0]} rotation={[0, 0, 0.12]} castShadow><cylinderGeometry args={[0.22, 0.34, h, 7]} />{M('#8a6038')}</mesh>
    {[0, 1, 2, 3, 4, 5].map((i) => (
      <mesh key={i} position={[Math.cos((i / 6) * 6.28) * 1.4, h + 0.2, Math.sin((i / 6) * 6.28) * 1.4]} rotation={[Math.sin((i / 6) * 6.28) * 0.9, 0, -Math.cos((i / 6) * 6.28) * 0.9]} scale={[1, 0.12, 0.45]} castShadow>
        <boxGeometry args={[3.2, 1, 1]} />{M('#2f8f3a')}
      </mesh>
    ))}
  </group>
);

const Window: React.FC<{pos: V3}> = ({pos}) => (
  <mesh position={pos}><boxGeometry args={[1.1, 1.5, 0.3]} /><meshStandardMaterial color="#0d1118" emissive="#ffd890" emissiveIntensity={0.35} /></mesh>
);

export const Island: React.FC = () => (
  <group>
    <mesh position={[0, 4, 0]} castShadow receiveShadow><cylinderGeometry args={[15, 24, 12, 9]} />{M('#4b5262')}</mesh>
    <mesh position={[0, 10.2, 0]} receiveShadow><cylinderGeometry args={[15, 15, 0.6, 9]} />{M('#7a9a5a')}</mesh>
    {[[-18, 1, 8, 5], [20, 0.5, 6, 6], [-6, 0.5, 24, 5], [14, 0.5, -20, 7], [-22, 0, -10, 6]].map(([x, y, z, s], i) => <Rock key={i} pos={[x, y, z]} s={s} />)}
    <group position={[-2, 10.5, -2]}>
      <mesh position={[0, 3, 0]} castShadow><boxGeometry args={[16, 6, 9]} />{M('#b8bec8')}</mesh>
      <mesh position={[0, 6.3, 0]} castShadow><boxGeometry args={[17, 0.7, 10]} />{M('#d8dde5')}</mesh>
      {[-6, -3, 0, 3, 6].map((x) => [1.5, 4.2].map((y) => <Window key={`${x}${y}`} pos={[x, y, 4.55]} />))}
      <mesh position={[9, 4.5, 3]} castShadow><boxGeometry args={[2.6, 9, 2.6]} />{M('#9aa2ae')}</mesh>
      <mesh position={[-9, 4.5, 3]} castShadow><boxGeometry args={[2.6, 9, 2.6]} />{M('#9aa2ae')}</mesh>
    </group>
    <Lighthouse pos={[10, 10.5, 8]} />
    <Palm pos={[-9, 10.5, 9]} /><Palm pos={[6, 10.5, 12]} h={5} /><Palm pos={[-13, 10.5, 2]} h={7} />
  </group>
);

// 1. establishing shot
export const SceneIsland: React.FC<W> = ({t, p}) => (
  <>
    <Sky /><Sun pos={[60, 70, 40]} /><Sea t={t} /><Island />
    <CamRig t={t} bob={0.0} pos={kf(p, [[0, [-30, 3, 70]], [1, [-6, 7, 40]]])} look={kf(p, [[0, [0, 10, 0]], [1, [0, 13, 0]]])} />
  </>
);

// 2. first person in the cell, hanging the blanket
export const SceneCell: React.FC<W> = ({t, p}) => {
  const lift = Math.min(1, Math.max(0, (p - 0.15) / 0.55));
  return (
    <>
      <color attach="background" args={['#14161c']} />
      <hemisphereLight args={['#c8d8ff', '#2a2420', 0.5]} />
      <pointLight position={[0, 3.4, 1]} intensity={28} color="#ffcf90" distance={14} castShadow />
      <mesh position={[0, -0.05, -1]} receiveShadow><boxGeometry args={[6, 0.1, 9]} />{M('#6e6a66')}</mesh>
      <mesh position={[0, 3.6, -1]}><boxGeometry args={[6, 0.1, 9]} /><meshStandardMaterial color="#8a8f98" emissive="#555a64" /></mesh>
      <mesh position={[-3, 1.8, -1]} receiveShadow><boxGeometry args={[0.2, 3.7, 9]} />{M('#8a8f98')}</mesh>
      <mesh position={[3, 1.8, -1]} receiveShadow><boxGeometry args={[0.2, 3.7, 9]} />{M('#8a8f98')}</mesh>
      <mesh position={[0, 1.8, 3.5]}><boxGeometry args={[6, 3.7, 0.2]} />{M('#7a7f88')}</mesh>
      {/* back wall with window opening */}
      <mesh position={[-2.05, 1.8, -5.5]} receiveShadow><boxGeometry args={[1.9, 3.7, 0.3]} />{M('#8a8f98')}</mesh>
      <mesh position={[2.05, 1.8, -5.5]} receiveShadow><boxGeometry args={[1.9, 3.7, 0.3]} />{M('#8a8f98')}</mesh>
      <mesh position={[0, 0.5, -5.5]}><boxGeometry args={[2.2, 1.0, 0.3]} />{M('#8a8f98')}</mesh>
      <mesh position={[0, 3.2, -5.5]}><boxGeometry args={[2.2, 0.9, 0.3]} />{M('#8a8f98')}</mesh>
      <mesh position={[0, 2.1, -6.4]}><planeGeometry args={[2.4, 2.4]} /><meshBasicMaterial color="#8fd0ff" fog={false} /></mesh>
      {[-0.7, -0.23, 0.23, 0.7].map((x) => <mesh key={x} position={[x, 2.1, -5.45]}><boxGeometry args={[0.07, 2.2, 0.07]} />{M('#22262e', 0.4)}</mesh>)}
      {/* bunk */}
      <mesh position={[-2.2, 0.5, -2.8]} castShadow><boxGeometry args={[1.5, 0.3, 3.2]} />{M('#4a5060')}</mesh>
      <mesh position={[-2.2, 1.7, -2.8]} castShadow><boxGeometry args={[1.5, 0.3, 3.2]} />{M('#4a5060')}</mesh>
      {[[-2.9, -1.3], [-1.5, -1.3], [-2.9, -4.3], [-1.5, -4.3]].map(([x, z], i) => <mesh key={i} position={[x, 1.1, z]}><boxGeometry args={[0.1, 2.2, 0.1]} />{M('#22262e')}</mesh>)}
      <mesh position={[2.4, 0.25, -1.5]} castShadow><boxGeometry args={[0.9, 0.5, 0.9]} />{M('#9a8a6a')}</mesh>
      <CamRig t={t} pos={kf(p, [[0, [0, 1.7, 2]], [1, [0, 1.75, -1.6]]])} look={[0, 2.0 + lift * 0.2, -5.5]}>
        {/* blanket held between both hands, rising to the bars */}
        <mesh position={[0, -0.5 + lift * 0.45, -1.1]} rotation={[-0.5 + lift * 0.4, 0, 0]}>
          <planeGeometry args={[0.7, 0.5, 8, 8]} /><meshStandardMaterial color="#2f6fd6" roughness={0.9} side={THREE.DoubleSide} />
        </mesh>
        <FPArm side={-1} x={0.38} y={-0.55 + lift * 0.4} z={-0.7} rx={0.15} ry={0.12} />
        <FPArm side={1} x={0.38} y={-0.55 + lift * 0.4} z={-0.7} rx={0.15} ry={0.12} />
      </CamRig>
    </>
  );
};

// 3. climbing the wall on a rope
export const SceneClimb: React.FC<W> = ({t, p}) => {
  const y = 2 + p * 14;
  return (
    <>
      <Sky /><Sun pos={[40, 70, 60]} /><Sea t={t} />
      <mesh position={[0, 15, -4]} castShadow receiveShadow><boxGeometry args={[30, 34, 3]} />{M('#4a505c')}</mesh>
      {Array.from({length: 14}).map((_, i) => <mesh key={i} position={[((i * 37) % 11) - 5, 2 + ((i * 53) % 26), -2.45]}><boxGeometry args={[1.8, 1.1, 0.1]} />{M('#3a404c')}</mesh>)}
      <mesh position={[0, 16, -2.4]}><cylinderGeometry args={[0.09, 0.09, 34, 8]} />{M('#f0ead8')}</mesh>
      <BlockPerson pos={[-0.7, y + 3.2, -2.2]} rotY={Math.PI} tag="MOOSE" arms={Math.PI} legs={0.3} scale={0.9} />
      <BlockPerson pos={[0.7, y + 7.5, -2.2]} rotY={Math.PI} tag="NACHO" arms={Math.PI} legs={-0.3} scale={0.9} />
      <BlockPerson pos={[0, y - 3.4, -2.2]} rotY={Math.PI} tag="YOU" hot arms={Math.PI} legs={0.2} scale={0.9} />
      <CamRig t={t} bob={0.07} pos={[0.1, y + 1.1, -0.1]} look={[0, y + 4.5, -3]}>
        <FPArm side={-1} x={0.28} y={-0.2 + Math.sin(t * 5) * 0.1} z={-0.8} rx={-1.1} ry={0.08} />
        <FPArm side={1} x={0.28} y={-0.2 + Math.cos(t * 5) * 0.1} z={-0.8} rx={-1.1} ry={0.08} />
      </CamRig>
    </>
  );
};

// 4. escape by dinghy
export const SceneBoat: React.FC<W> = ({t, p}) => {
  const bob = Math.sin(t * 1.8) * 0.18;
  return (
    <>
      <Sky /><Sun pos={[-30, 60, -90]} /><Sea t={t} />
      {[[-25, 0, -80, 7], [14, 0, -100, 9], [-5, 0, -130, 12], [40, 0, -90, 6]].map(([x, y, z, s], i) => <Rock key={i} pos={[x, y, z]} s={s} />)}
      <group position={[0, bob, -p * 18]}>
        <mesh position={[0, 0.35, 0]} scale={[1, 1, 1.55]} rotation={[Math.PI / 2, 0, 0]} castShadow><torusGeometry args={[1.5, 0.5, 12, 24]} />{M('#59647a', 0.6)}</mesh>
        <mesh position={[0, 0.05, 0]} scale={[1, 1, 1.55]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[1.5, 24]} />{M('#6a7384')}</mesh>
        <BlockPerson pos={[-0.75, 0.2, -1.5]} rotY={0} tag="NACHO" headband="#d83030" sit scale={0.85} />
        <BlockPerson pos={[0.75, 0.2, -1.4]} rotY={0} tag="MOOSE" sit scale={0.85} />
        <mesh position={[0, 0.6, -0.2]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.07, 0.07, 3.2, 8]} />{M('#d8c8a0')}</mesh>
        <CamRig t={t} bob={0.06} pos={[0, 2.0, 1.6]} look={[0, 1.2, -8]}>
          <FPArm side={-1} x={0.45} y={-0.5} z={-0.55} rx={0.25 + Math.sin(t * 4) * 0.1} ry={0.2} />
          <FPArm side={1} x={0.45} y={-0.5} z={-0.55} rx={0.25 + Math.cos(t * 4) * 0.1} ry={0.2} />
        </CamRig>
      </group>
    </>
  );
};
