import React from 'react';
import {AbsoluteFill} from 'remotion';
import {Cam, C} from './ink';
import {SeatedFront, StandingFront, SeatedProfile, FACE0, POSE0} from './Dennis';
export const DennisProof: React.FC<{v: number}> = ({v}) => (
  <AbsoluteFill style={{background: C.plaster}}>
    <svg width={1080} height={1920} viewBox="0 0 1080 1920">
      {v === 0 && <Cam k={15.4} cx={0} cy={-129} sy={610}><SeatedFront f={FACE0} p={POSE0} /></Cam>}
      {v === 1 && <Cam k={8.427} cx={0} cy={-178} sy={165}><StandingFront f={FACE0} p={{...POSE0, arms: 'hang'}} /></Cam>}
      {v === 2 && <Cam k={15.4} cx={14} cy={-129} sy={610}><SeatedProfile f={FACE0} p={POSE0} /></Cam>}
      {v === 3 && <Cam k={15.4} cx={0} cy={-129} sy={610}><SeatedFront f={{...FACE0, mask: 0.55}} p={POSE0} /></Cam>}
      {v === 4 && <Cam k={40} cx={0} cy={-129} sy={760}><SeatedFront f={{...FACE0, smile: 0.7}} p={POSE0} /></Cam>}
      {v === 5 && <Cam k={15.4} cx={0} cy={-129} sy={610}><SeatedFront f={{...FACE0, mask: 1}} p={POSE0} /></Cam>}
    </svg>
  </AbsoluteFill>
);
