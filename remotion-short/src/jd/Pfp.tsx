// Channel avatar: Dennis, knit mask rolled up, one brow up, gold tooth. Safe inside a circle crop.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Cam, C} from './ink';
import {SeatedFront, FACE0, POSE0} from './Dennis';
import {TileMouth} from './Sets';
export const Pfp: React.FC = () => (
  <AbsoluteFill style={{background: C.teal}}>
    <svg width={1080} height={1080} viewBox="0 0 1080 1080">
      <defs><radialGradient id="g" cx="0.55" cy="0.4" r="0.7"><stop offset="0" stopColor="#7FA3A0" /><stop offset="1" stopColor={C.tealS} /></radialGradient></defs>
      <rect width={1080} height={1080} fill="url(#g)" />
      {Array.from({length: 10}, (_, i) => <line key={i} x1={i * 120} x2={i * 120} y1={0} y2={1080} stroke={C.tealS} strokeWidth={6} />)}
      {Array.from({length: 10}, (_, i) => <line key={'h' + i} x1={0} x2={1080} y1={i * 120} y2={i * 120} stroke={C.tealS} strokeWidth={6} />)}
      <Cam k={27} cx={0} cy={-130} sx={540} sy={500}>
        <TileMouth x={-14.6} y={-127} s={0.34} appear={1} talk={0.35} />
        <TileMouth x={14.8} y={-132} s={0.34} appear={1} talk={0.15} />
        <SeatedFront f={{...FACE0, mask: 0.3, smile: 1.0, open: 0.25, vis: 'E', tooth: true, browL: 1.3, browR: -0.2, gx: 0.35, gy: 0.1, turn: 0.12}} p={POSE0} />
      </Cam>
      <circle cx={540} cy={540} r={520} fill="none" stroke={C.gold} strokeWidth={22} />
      <circle cx={540} cy={540} r={531} fill="none" stroke={C.ink} strokeWidth={8} />
    </svg>
    <Img src={staticFile('jd/grain.png')} style={{position: 'absolute', inset: 0, width: 1080, height: 1080, objectFit: 'cover', mixBlendMode: 'multiply', opacity: 0.3}} />
  </AbsoluteFill>
);
