import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Cam} from '../jd/ink';
import {Timmy, TF0, TP0} from './Timmy';
import {Pisa1178, PisaToday} from './Eras';

export const TimmyProof: React.FC<{v: number}> = ({v}) => {
  const f = useCurrentFrame(); const t = f / 30;
  if (v === 0) return (
    <AbsoluteFill style={{background: '#F1E6CC'}}>
      <svg width={1080} height={1920}>
        <Cam k={4.4} cx={0} cy={-90} sy={1180}><g transform="translate(-60 0)"><Timmy f={TF0} p={TP0} /></g><g transform="translate(60 0)"><Timmy f={{...TF0, open: 0.8, vis: 'A', smile: 0.6, brow: 1, gx: -0.6}} p={{...TP0, arms: 'point'}} /></g></Cam>
        <Cam k={14} cx={0} cy={-148} sy={420}>
          <g transform="translate(-28 148)"><Timmy f={{...TF0, smile: 0.9, brow: 0.6}} p={TP0} /></g>
          <g transform="translate(28 148)"><Timmy f={{...TF0, panic: 1, open: 0.6, vis: 'O', sweat: 1, brow: 1.2, browTilt: 1}} p={TP0} /></g>
        </Cam>
      </svg>
    </AbsoluteFill>
  );
  if (v === 1 || v === 2) return (
    <AbsoluteFill>
      <svg width={1080} height={1920}>
        <Pisa1178 t={t} camX={v === 1 ? 0 : 160} floors={3} lean={4} curve={v === 2 ? 0.8 : 0} />
        <Cam k={5.2} cx={0} cy={0} sx={330 - (v === 2 ? 160 : 0)} sy={1700}><Timmy f={{...TF0, smile: 0.7, gx: 0.8, turn: 0.4}} p={{...TP0, arms: v === 1 ? 'point' : 'think'}} /></Cam>
      </svg>
    </AbsoluteFill>
  );
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920}>
        <PisaToday t={t} camX={0} />
        <Cam k={5.6} cx={0} cy={0} sx={540} sy={1820}><Timmy f={{...TF0, smile: 0, panic: 0.6, open: 0.4, vis: 'E', gy: -1, brow: 1}} p={{...TP0, arms: 'shrug'}} /></Cam>
      </svg>
    </AbsoluteFill>
  );
};
