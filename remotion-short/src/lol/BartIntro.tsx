import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {CamRig} from '../det/util';
import {Toon} from '../hated/Toon';
import {NEUTRAL, Face, Pose} from '../bf/Char';
import {Hero2, MatCtx} from '../bf/Char2';
import {Ink} from './Ink';
import {BART} from './Cast';

const FONT = 'Liberation Sans, DejaVu Sans, Helvetica, Arial, sans-serif';
const INK = '#16110e';
const cl = (x: number) => Math.max(0, Math.min(1, x));
const rp = (t: number, a: number, b: number) => { const k = cl((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const L = (a: number, b: number, k: number) => a + (b - a) * k;
const inkMat = (c: string, ds?: boolean, x?: {stripe?: string; stub?: string}) => <Ink c={c} ds={ds} stripe={x?.stripe} stub={x?.stub} />;

const Sparkle: React.FC<{x: number; y: number; k: number; s?: number}> = ({x, y, k, s = 1}) => k <= 0 ? null : (
  <svg style={{position: 'absolute', left: x - 60, top: y - 60}} width={120} height={120} viewBox="-60 -60 120 120">
    <g transform={`scale(${s * Math.sin(k * Math.PI)}) rotate(${k * 90})`}><path d="M0 -55 L10 -10 L55 0 L10 10 L0 55 L-10 10 L-55 0 L-10 -10 Z" fill="#fff" stroke={INK} strokeWidth="5" strokeLinejoin="round" /></g>
  </svg>
);

export const BartIntro: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30; const {width, height} = useVideoConfig();
  const flex = rp(t, 1.2, 1.6) * (1 - rp(t, 3.4, 3.8)); // shows off the watch
  const laugh = rp(t, 3.9, 4.2);
  const brow = rp(t, 0.4, 0.7);
  const face: Face = laugh > 0 ? {...NEUTRAL, open: (0.45 + Math.abs(Math.sin(t * 12)) * 0.3) * laugh, smile: 0.9, lid: 0.55 + 0.4 * laugh, wide: 0.9, brow: 0.6, bulge: 0.72, pupil: 0.6, tongue: 0.25}
    : {...NEUTRAL, smile: 0.75, open: 0, wide: 0.75, lid: 0.42 + ((t % 3.1) < 0.1 ? 0.5 : 0), brow: brow * 0.7, browR: -0.3 * brow, tilt: 0.15, bulge: 0.72, pupil: 0.6, lx: flex * -0.7, ly: flex * -0.5};
  const pose: Pose = {armL: {sh: [L(0.1, -1.6, flex), 0, L(0.22, 0.9, flex)], el: L(-0.25, -1.4, flex)}, armR: laugh > 0 ? {sh: [-0.6, 0, -0.3], el: -1.4} : {sh: [0.1, 0, -0.22], el: -0.25}};
  const camZ = L(8.6, 7.4, rp(t, 0, 3.8)) + laugh * 1.2;
  const glint = cl((t - 1.7) / 0.5), glint2 = cl((t - 2.6) / 0.5), glint3 = cl((t - 0.9) / 0.5);
  const cap = t < 1.4 ? ['This is', 'BART.'] : t < 3.9 ? ['Bart keeps', 'BREAKING IN.'] : ['Not for', 'LONG.'];
  return (
    <AbsoluteFill style={{background: '#2b2547'}}>
      <ThreeCanvas width={width} height={height} gl={{antialias: true}}>
        <MatCtx.Provider value={inkMat}>
          <Toon thick={0.005}>
            <CamRig t={t} pos={[0.3, -0.5, camZ]} look={[0, -0.7, 0]} fov={38}><group /></CamRig>
            <color attach="background" args={['#2b2547']} />
            {/* night window + moon behind */}
            <mesh position={[3.2, 2.2, -6]}><boxGeometry args={[3.4, 4.2, 0.2]} /><Ink c="#3f5f8f" /></mesh>
            <mesh position={[3.9, 3.0, -5.8]}><sphereGeometry args={[0.6, 24, 16]} /><meshBasicMaterial color="#fff2c4" /></mesh>
            <mesh position={[3.2, 2.2, -5.85]}><boxGeometry args={[0.15, 4.2, 0.1]} /><Ink c="#e9dcc0" /></mesh>
            <mesh position={[3.2, 2.2, -5.85]}><boxGeometry args={[3.4, 0.15, 0.1]} /><Ink c="#e9dcc0" /></mesh>
            <group position={[0, 0.3 + (laugh > 0 ? Math.abs(Math.sin(t * 12)) * 0.08 : 0), 0]} rotation={[-laugh * 0.18, 0, 0]}>
              <Hero2 face={face} look={BART} pose={pose} t={t} headRot={[-laugh * 0.25, L(0.15, -0.1, brow) * (1 - laugh), laugh * Math.sin(t * 6) * 0.08]} />
            </group>
          </Toon>
        </MatCtx.Provider>
      </ThreeCanvas>
      <Sparkle x={300} y={1080} k={glint} s={1.1} />
      <Sparkle x={560} y={1010} k={glint2} s={0.8} />
      <Sparkle x={505} y={905} k={glint3} s={0.7} />
      <div style={{position: 'absolute', left: 40, right: 40, top: 1300, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 104, lineHeight: 1.05}}>
        {cap.map((w, i) => <div key={i} style={{color: i ? '#ffd23a' : '#fff', WebkitTextStroke: `16px ${INK}`, paintOrder: 'stroke fill', textShadow: `0 7px 0 ${INK}`, transform: `scale(${Easing.out(Easing.back(2))(cl((t % 100 - (t < 1.4 ? 0.1 : t < 3.9 ? 1.4 : 3.9)) / 0.12)) * 0.3 + 0.7})`}}>{w}</div>)}
      </div>
    </AbsoluteFill>
  );
};
