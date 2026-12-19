import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {CamRig} from '../det/util';
import {Toon} from '../hated/Toon';
import {NEUTRAL, Face, Pose} from './Char';
import {Hero2, MAYA2} from './Char2';

const F = 'Liberation Sans, DejaVu Sans, Helvetica, Arial, sans-serif';
const L = (a: number, b: number, t: number) => a + (b - a) * Math.max(0, Math.min(1, t));
const sm = (x: number) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };

export const MayaTest: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30; const {width, height} = useVideoConfig();
  // beats: 0-2 happy talk, 2-4 shock, 4-6 dread
  const a = sm((t - 1.8) / 0.25), b = sm((t - 3.9) / 0.4);
  const face: Face = {...NEUTRAL,
    open: Math.abs(Math.sin(t * 11)) * 0.5 * (t < 1.8 ? 1 : 0) + a * (1 - b) * 0.9 + b * 0.25,
    smile: L(L(0.7, -0.2, a), -0.9, b), wide: L(0.3, 0.9, a), lid: L(0.12, -0.1, a) + b * 0.45,
    brow: L(0.2, 1.4, a) - b * 1.2, browR: L(0.2, 1.4, a) - b * 0.2, tilt: b * 0.4, pupil: L(1, 0.4, a), lx: Math.sin(t * 1.5) * 0.3 * (1 - a), tongue: 0.2};
  const pose: Pose = {armL: {sh: [0.1 - a * 1.5 * (1 - b), 0, 0.22 + a * 0.6], el: -0.25 - a * 1.2}, armR: {sh: [0.1 + Math.sin(t * 5) * 0.5 * (t < 1.8 ? 1 : 0), 0, -0.22], el: -0.25 - (t < 1.8 ? 0.8 : 0)}, lean: b * 0.12};
  const cam = L(L(9, 6.5, a), 7.5, b);
  const bg = b > 0 ? '#2a1747' : a > 0.5 ? '#ff5e7a' : '#46c2ff';
  return (
    <AbsoluteFill style={{background: bg}}>
      <ThreeCanvas width={width} height={height} shadows={false} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
        <Toon thick={0.0052}>
          <CamRig t={t} pos={[0.1, -0.6, cam + 2]} look={[0, -0.8, 0]} fov={38}><group /></CamRig>
          <color attach="background" args={[bg]} />
          <ambientLight intensity={1.1} color="#ffe9d6" /><directionalLight position={[3, 5, 6]} intensity={2.4} color="#fff0d8" /><directionalLight position={[-4, 2, -3]} intensity={0.8} color="#ff9ad5" />
          <group position={[0, Math.sin(t * 2) * 0.05 + 0.2, 0]}><Hero2 face={face} look={MAYA2} pose={pose} headRot={[0.05 + b * 0.2, Math.sin(t * 1.2) * 0.25 * (1 - a), (a - b) * Math.sin(t * 30) * 0.03]} t={t} shake={b * 0.012} /></group>
        </Toon>
      </ThreeCanvas>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1560, textAlign: 'center', fontFamily: F, fontWeight: 900, fontSize: 104, color: '#fff', WebkitTextStroke: '14px #1a1020', paintOrder: 'stroke fill', textTransform: 'uppercase'}}>
        {t < 1.8 ? 'MEET MAYA' : t < 3.9 ? 'WAIT. WHAT?!' : 'OH NO.'}
      </div>
    </AbsoluteFill>
  );
};
