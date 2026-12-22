import React from 'react';
import {useCurrentFrame, useVideoConfig, spring, interpolate} from 'remotion';

export const C = {ink:'#1d2433', paper:'#fffaf0', red:'#e5484d', green:'#1f9d63', yellow:'#ffc53d', blue:'#3b6fd8', sky:'#bfe3ff', grey:'#8a93a6'};
export const FONT = 'Nunito, sans-serif';
export const useT = () => useCurrentFrame() / useVideoConfig().fps;
const clamp = {extrapolateLeft:'clamp', extrapolateRight:'clamp'};
export const ramp = (t, a, b, from=0, to=1) => interpolate(t, [a, b], [from, to], clamp);

export const Pop = ({at=0, until=1e9, x=0, y=0, r=0, children}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f/fps;
  if (t < at || t >= until) return null;
  const s = spring({frame: f - Math.round(at*fps), fps, config:{damping:13, mass:0.6}});
  return <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}>{children}</g>;
};

export const T = ({x=0, y=0, size=48, fill=C.ink, w=800, anchor='middle', children, ...p}) =>
  <text x={x} y={y} fontSize={size} fill={fill} fontWeight={w} textAnchor={anchor} fontFamily={FONT} {...p}>{children}</text>;

export const Card = ({w, h, fill=C.paper, stroke=C.ink}) => <g>
  <rect x={-w/2+10} y={-h/2+14} width={w} height={h} rx={28} fill="#00000030"/>
  <rect x={-w/2} y={-h/2} width={w} height={h} rx={28} fill={fill} stroke={stroke} strokeWidth={8}/>
</g>;

export const Tag = ({label, value, w=520, h=190, color=C.ink, fill=C.paper}) => <g>
  <Card w={w} h={h} fill={fill}/>
  <T y={-h/2+62} size={38} fill={C.grey}>{label}</T>
  <T y={h/2-40} size={78} w={900} fill={color}>{value}</T>
</g>;

export const money = (n) => '$' + Math.round(n).toLocaleString('en-US');
export const Count = ({at, dur=1.2, from=0, to, ...p}) => {
  const t = useT(); return <T {...p}>{money(ramp(t, at, at+dur, from, to))}</T>;
};

export const Head = ({text, at=0, until, color=C.ink}) => <Pop at={at} until={until} x={960} y={120}>
  <Card w={Math.max(500, text.length*34+100)} h={120} fill={color}/>
  <T y={21} size={60} w={900} fill="#fff">{text}</T>
</Pop>;

// Characters, car and sets are drawn in 3D (three.jsx); these keep the card layer simple.
export const Person = () => null;
export const Car = () => null;
export const Lot = () => null;
export const Office = () => null;
export const Flat = () => null;

export const Bubble = ({w=640, lines, tail='left', fill='#fff'}) => {
  const h = lines.length*62+60; const tx = tail==='left' ? -w/4 : w/4;
  return <g><Card w={w} h={h} fill={fill}/>
    <path d={`M${tx-35} ${h/2-4} L${tx+(tail==='left'?-60:60)} ${h/2+70} L${tx+35} ${h/2-4}`} fill={fill} stroke={C.ink} strokeWidth={8} strokeLinejoin="round"/>
    <rect x={tx-38} y={h/2-14} width={76} height={14} fill={fill}/>
    {lines.map((l,i) => <T key={i} y={-h/2+75+i*62} size={46}>{l}</T>)}
  </g>;
};

export const Row = ({label, value, color=C.ink, w=900}) => <g>
  <Card w={w} h={104}/>
  <T x={-w/2+45} y={16} size={46} anchor="start">{label}</T>
  <T x={w/2-45} y={17} size={52} w={900} anchor="end" fill={color}>{value}</T>
</g>;

export const Mark = ({ok=false}) => <g><circle r={46} fill={ok?C.green:C.red} stroke={C.ink} strokeWidth={8}/>
  <path d={ok?'M-20 2 L-5 18 L22 -16':'M-17 -17 L17 17 M17 -17 L-17 17'} stroke="#fff" strokeWidth={12} fill="none" strokeLinecap="round"/></g>;
