import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {CamRig} from '../det/util';
import {Toon} from '../hated/Toon';
import {NEUTRAL} from '../bf/Char';
import {Hero2, MatCtx} from '../bf/Char2';
import {Ink} from './Ink';
import {AMANI, GIRL_B, GIRL_C, DOCTOR} from './Cast';

export const inkMat = (c: string, ds?: boolean, x?: {stripe?: string; stub?: string}) => <Ink c={c} ds={ds} stripe={x?.stripe} stub={x?.stub} />;

export const CastTest: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30; const {width, height} = useVideoConfig();
  const laugh = {...NEUTRAL, open: 0.5 + Math.abs(Math.sin(t * 14)) * 0.3, smile: 0.9, lid: 0.85, wide: 0.9, brow: 0.5};
  return (
    <AbsoluteFill style={{background: '#2b3350'}}>
      <ThreeCanvas width={width} height={height} gl={{antialias: true}}>
        <MatCtx.Provider value={inkMat}>
          <Toon thick={0.005}>
            <CamRig t={t} pos={[0, -1.2, 15]} look={[0, -1.4, 0]} fov={40}><group /></CamRig>
            <color attach="background" args={['#2b3350']} />
            <group position={[-2.4, 0.6, 0]} scale={0.8}><Hero2 face={{...NEUTRAL, smile: 0.3}} look={AMANI} t={t} /></group>
            <group position={[0, 0.6, 0]} scale={0.8}><Hero2 face={laugh} look={GIRL_B} t={t} tears={0.8} /></group>
            <group position={[2.4, 0.6, 0]} scale={0.8}><Hero2 face={laugh} look={GIRL_C} t={t} /></group>
            <group position={[0, -5, 0]} scale={0.9}><Hero2 face={{...NEUTRAL, brow: -0.4, smile: -0.3}} look={DOCTOR} t={t} /></group>
          </Toon>
        </MatCtx.Provider>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
