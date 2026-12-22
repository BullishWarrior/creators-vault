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

const SKIN = {marcus:'#a96f4a', dale:'#efb98f', fin:'#c98f68'};
const SHIRT = {marcus:'#2f8f6b', dale:'#c2413b', fin:'#46557a'};
export const Person = ({kind='marcus', x, y, s=1, mood='neutral', flip=false, talk=false}) => {
  const f = useCurrentFrame(); const bob = Math.sin((f + (kind==='dale'?20:0))/17)*5;
  const blink = (f + (kind==='dale'?41:0)) % 110 > 104;
  const open = talk ? 8 + Math.abs(Math.sin(f/3.1))*22 : 0;
  const skin = SKIN[kind], ink = C.ink;
  const mouth = talk ? <ellipse cx={0} cy={-228} rx={22} ry={open/2+3} fill="#5a1f22"/>
    : mood==='happy' ? <path d="M-34 -240 Q0 -200 34 -240" fill="none" stroke={ink} strokeWidth={9} strokeLinecap="round"/>
    : mood==='smug' ? <path d="M-30 -228 Q8 -212 36 -244" fill="none" stroke={ink} strokeWidth={9} strokeLinecap="round"/>
    : mood==='sad' ? <path d="M-30 -218 Q0 -248 30 -218" fill="none" stroke={ink} strokeWidth={9} strokeLinecap="round"/>
    : mood==='shock' ? <ellipse cx={0} cy={-226} rx={17} ry={23} fill="#5a1f22"/>
    : <path d="M-24 -228 L24 -228" stroke={ink} strokeWidth={9} strokeLinecap="round"/>;
  const brow = mood==='sad' ? 14 : mood==='shock' ? -4 : mood==='smug' ? -10 : 0;
  return <g transform={`translate(${x} ${y}) scale(${flip?-s:s} ${s})`}>
    <ellipse cx={0} cy={196} rx={150} ry={22} fill="#00000025"/>
    <rect x={-70} y={40} width={56} height={150} rx={20} fill="#2b3550"/><rect x={14} y={40} width={56} height={150} rx={20} fill="#2b3550"/>
    <rect x={-82} y={166} width={80} height={32} rx={16} fill={ink}/><rect x={4} y={166} width={80} height={32} rx={16} fill={ink}/>
    <g transform={`translate(0 ${bob})`}>
      <rect x={-150} y={-120} width={52} height={170} rx={26} fill={SHIRT[kind]} transform="rotate(12 -124 -100)"/>
      <rect x={98} y={-120} width={52} height={170} rx={26} fill={SHIRT[kind]} transform="rotate(-12 124 -100)"/>
      <circle cx={-142} cy={56} r={28} fill={skin}/><circle cx={142} cy={56} r={28} fill={skin}/>
      <rect x={-105} y={-150} width={210} height={220} rx={60} fill={SHIRT[kind]}/>
      {kind==='marcus' && <path d="M-50 -148 Q0 -90 50 -148" fill="none" stroke="#ffffff80" strokeWidth={10}/>}
      {kind==='dale' && <path d="M-16 -140 L16 -140 L26 -10 L0 26 L-26 -10 Z" fill={C.yellow}/>}
      {kind==='fin' && <path d="M-46 -148 L0 -70 L46 -148 Z" fill="#fff"/>}
      <circle cx={-112} cy={-285} r={26} fill={skin}/><circle cx={112} cy={-285} r={26} fill={skin}/>
      <circle cx={0} cy={-290} r={115} fill={skin}/>
      {kind==='marcus' && <path d="M-116 -300 Q-125 -430 0 -420 Q125 -430 116 -300 Q80 -370 0 -362 Q-80 -370 -116 -300Z" fill="#241a17"/>}
      {kind==='dale' && <path d="M-114 -310 Q-110 -425 20 -418 Q135 -415 114 -305 Q70 -385 -20 -370 Q-90 -375 -114 -310Z" fill="#8a6a45"/>}
      {kind==='fin' && <path d="M-118 -280 Q-135 -420 0 -418 Q135 -420 118 -280 Q100 -370 0 -374 Q-100 -370 -118 -280Z" fill="#3a2b25"/>}
      {[-42,42].map(cx => blink ? <path key={cx} d={`M${cx-14} -300 L${cx+14} -300`} stroke={ink} strokeWidth={8} strokeLinecap="round"/>
        : <circle key={cx} cx={cx} cy={-300} r={mood==='shock'?18:13} fill={ink}/>)}
      <path d={`M-66 ${-334-brow} L-22 ${-334+brow}`} stroke={ink} strokeWidth={9} strokeLinecap="round"/>
      <path d={`M22 ${-334+brow} L66 ${-334-brow}`} stroke={ink} strokeWidth={9} strokeLinecap="round"/>
      {kind==='fin' && <g fill="none" stroke={ink} strokeWidth={7}><circle cx={-42} cy={-300} r={32}/><circle cx={42} cy={-300} r={32}/><path d="M-10 -300 L10 -300"/></g>}
      {kind==='dale' && !talk && <path d="M-46 -250 Q0 -268 46 -250" fill="none" stroke="#8a6a45" strokeWidth={14} strokeLinecap="round"/>}
      {mouth}
    </g>
  </g>;
};

export const Car = ({x, y, s=1, color=C.blue}) => <g transform={`translate(${x} ${y}) scale(${s})`}>
  <ellipse cx={0} cy={70} rx={290} ry={24} fill="#00000025"/>
  <path d="M-270 40 L-260 -30 L-160 -50 L-95 -130 Q-85 -145 -60 -145 L90 -145 Q115 -145 130 -128 L190 -52 L260 -36 Q285 -28 282 5 L278 40 Z" fill={color} stroke={C.ink} strokeWidth={9} strokeLinejoin="round"/>
  <path d="M-130 -52 L-78 -120 L-8 -120 L-8 -52 Z M16 -120 L92 -120 L150 -52 L16 -52 Z" fill="#d9f0ff" stroke={C.ink} strokeWidth={7}/>
  {[-160,165].map(cx => <g key={cx}><circle cx={cx} cy={45} r={58} fill={C.ink}/><circle cx={cx} cy={45} r={24} fill="#cfd5e0"/></g>)}
</g>;

export const Lot = () => <g>
  <rect width={1920} height={1080} fill={C.sky}/>
  <circle cx={1700} cy={170} r={80} fill={C.yellow}/>
  <rect y={760} width={1920} height={320} fill="#9aa3b2"/>
  {[0,1,2,3,4,5,6,7].map(i => <path key={i} d={`M${i*260+40} 230 l60 0 l-30 60 z`} fill={i%2?C.red:C.yellow}/>)}
  <path d="M0 225 L1920 225" stroke={C.ink} strokeWidth={4}/>
</g>;

export const Office = () => <g>
  <rect width={1920} height={1080} fill="#e9e2d3"/>
  <rect y={780} width={1920} height={300} fill="#b08968"/>
  <rect x={120} y={230} width={330} height={260} rx={10} fill={C.sky} stroke={C.ink} strokeWidth={10}/>
  <path d="M285 230 L285 490 M120 360 L450 360" stroke={C.ink} strokeWidth={8}/>
  <circle cx={1760} cy={260} r={70} fill={C.paper} stroke={C.ink} strokeWidth={10}/><path d="M1760 215 L1760 260 L1795 280" stroke={C.ink} strokeWidth={9} fill="none"/>
</g>;

export const Flat = ({fill}) => <g><rect width={1920} height={1080} fill={fill}/>
  {[0,1,2,3,4,5,6,7,8].map(i => <path key={i} d={`M${i*300-600} 1080 L${i*300+100} 0`} stroke="#ffffff" strokeOpacity={0.16} strokeWidth={90}/>)}
</g>;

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
