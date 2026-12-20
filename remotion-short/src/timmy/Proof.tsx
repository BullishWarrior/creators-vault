import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Cam} from '../jd/ink';
import {Timmy, TF0, TP0, TFace, TPose} from './Timmy';
import {TimeStack} from './Eras';
import {Pisa} from './Pisa';

// Timmy plus fading ghost copies of himself smeared back through time
const Ghosts: React.FC<{x: number; y: number; k: number; f: TFace; p: TPose; trail: [number, number][]}> = ({x, y, k, f, p, trail}) => (
  <g>
    {trail.map(([dx, dy], i) => <g key={i} opacity={0.5 - i * 0.12} style={{mixBlendMode: 'screen'}}><Cam k={k * (1 - (i + 1) * 0.06)} cx={0} cy={0} sx={x + dx} sy={y + dy}><g filter="url(#ghost)"><Timmy f={f} p={p} /></g></Cam></g>)}
    <Cam k={k} cx={0} cy={0} sx={x} sy={y}><Timmy f={f} p={p} /></Cam>
  </g>
);
const Defs = () => <defs><filter id="ghost"><feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.9  0 0 0 0 1  0 0 0 0.8 0" /></filter></defs>;

export const TimmyProof: React.FC<{v: number}> = ({v}) => {
  const f = useCurrentFrame(); const t = f / 30;
  if (v === 0) return (
    <AbsoluteFill style={{background: '#F1E6CC'}}>
      <svg width={1080} height={1920}>
        <Cam k={4.4} cx={0} cy={-90} sy={1500}><g transform="translate(-60 0)"><Timmy f={TF0} p={TP0} /></g><g transform="translate(60 0)"><Timmy f={{...TF0, open: 0.8, vis: 'A', smile: 0.6, brow: 1, gx: -0.6}} p={{...TP0, arms: 'point'}} /></g></Cam>
        {[[{...TF0, smile: 0.9, brow: 0.6}, 200], [{...TF0, panic: 1, open: 0.6, vis: 'O' as const, sweat: 1, brow: 1.2, browTilt: 1}, 540], [{...TF0, smile: -0.4, lid: 0.45, brow: -0.6, gx: 0.8}, 880]].map(([fc, x], i) => (
          <g key={i}><clipPath id={`fc${i}`}><circle cx={x as number} cy={380} r={150} /></clipPath><circle cx={x as number} cy={380} r={156} fill="#E2D2AE" stroke="#1E1A22" strokeWidth={8} /><g clipPath={`url(#fc${i})`}><Cam k={9} cx={0} cy={-146} sx={x as number} sy={390}><Timmy f={fc as TFace} p={TP0} /></Cam></g></g>
        ))}
      </svg>
    </AbsoluteFill>
  );
  if (v === 1 || v === 4) return (
    <AbsoluteFill>
      <svg width={1080} height={1920}>
        <Pisa t={t} camX={v === 4 ? 180 : 0} sty="fresco" floors={3} lean={5} curve={0} />
        <Cam k={3.3} cx={0} cy={0} sx={v === 4 ? 360 - 180 : 360} sy={1800}><Timmy f={{...TF0, smile: 0.7, gx: 0.8, turn: 0.4, open: 0.5, vis: 'A'}} p={{...TP0, arms: 'point'}} /></Cam>
      </svg>
    </AbsoluteFill>
  );
  if (v === 2) return (
    <AbsoluteFill>
      <svg width={1080} height={1920}>
        <Defs />
        <TimeStack t={t} u={0.35} lean={5} slices={[{year: '1173', floors: 1, curve: 0}, {year: '1178', floors: 3, curve: 0}, {year: '1272', floors: 5, curve: 0.8}, {year: '1372', floors: 7, curve: 1, bell: true}, {year: 'TODAY', floors: 7, curve: 1, bell: true}]} />
        <Ghosts x={300} y={1820} k={3.6} f={{...TF0, panic: 1, open: 0.7, vis: 'O', brow: 1.2}} p={{...TP0, arms: 'cheer', lean: -6}} trail={[[60, -90], [120, -180], [180, -270]]} />
      </svg>
    </AbsoluteFill>
  );
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920}>
        <Pisa t={t} camX={0} sty="ink" floors={7} lean={6} curve={2.2} bell />
        <Cam k={3.6} cx={0} cy={0} sx={300} sy={1880}><Timmy f={{...TF0, smile: 0, panic: 0.6, open: 0.4, vis: 'E', gx: -1, brow: 1, turn: -0.4}} p={{...TP0, arms: 'shrug'}} /></Cam>
      </svg>
    </AbsoluteFill>
  );
};
