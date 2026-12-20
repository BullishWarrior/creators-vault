// Timmy Patch, 25: lanky, big curly ginger hair, round glasses, freckles, orange hoodie, blue jeans, red high-tops,
// a brass time-dial strapped to his left wrist. Bold black ink — he never matches the era he lands in.
// World cm, feet at y=0, 170 tall, head ~30 (5.7 heads: cartoonier than Dennis on purpose).
import React, {useId} from 'react';
import {Shape, Line, usePx, curveD, rng, lerp} from '../jd/ink';

type Pt = [number, number];
export const T = {
  ink: '#1E1A22', skin: '#F2C29E', skinS: '#D99C78', blush: '#EE9C86', hair: '#C8622D', hairS: '#9E4520', hairL: '#E08A4E',
  hood: '#F28C28', hoodS: '#C96A12', hoodL: '#FFB060', jean: '#3F6FB0', jeanS: '#2D5288', shoe: '#D8343A', shoeS: '#A82228', sole: '#F4EFE6',
  brass: '#D9A441', brassS: '#A87722', glow: '#7FE3FF', lens: '#E8F6FF',
};
export type TFace = {open: number; vis: 'rest' | 'M' | 'O' | 'E' | 'A'; smile: number; brow: number; browTilt: number; lid: number; gx: number; gy: number; turn: number; sweat: number; panic: number};
export const TF0: TFace = {open: 0, vis: 'rest', smile: 0.4, brow: 0, browTilt: 0, lid: 0, gx: 0, gy: 0, turn: 0, sweat: 0, panic: 0};
export type TPose = {arms: 'hang' | 'point' | 'think' | 'shrug' | 'cheer' | 'dial'; swing: number; step: number; lean: number};
export const TP0: TPose = {arms: 'hang', swing: 0, step: 0, lean: 0};

const R = rng(77);
const CURLS = Array.from({length: 26}, (_, i) => { const a = Math.PI * (0.95 + (i / 25) * 1.1); const r = 13.5 + R() * 2.2; return [Math.cos(a) * r * 1.02, Math.sin(a) * r * 0.95 - 4 + R() * 1.5, 3.4 + R() * 1.8] as [number, number, number]; });
const FRECK = Array.from({length: 14}, () => [(R() < 0.5 ? -1 : 1) * (2.6 + R() * 4), 1.6 + R() * 2.6, 0.22 + R() * 0.16]);

const Limb: React.FC<{pts: Pt[]; w: number; fill: string; shade: string}> = ({pts, w, fill, shade}) => {
  const px = usePx(); const d = curveD(pts); const id = useId().replace(/:/g, '');
  return (
    <g>
      <mask id={id}><path d={d} stroke="#fff" strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" fill="none" /></mask>
      <path d={d} stroke={T.ink} strokeWidth={w + px(12)} strokeLinecap="round" strokeLinejoin="round" fill="none" />
      <path d={d} stroke={fill} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" fill="none" />
      <g mask={`url(#${id})`}><path d={curveD(pts.map(([x, y]) => [x - w * 0.45, y + 0.4] as Pt))} stroke={shade} strokeWidth={w * 0.5} strokeLinecap="round" fill="none" /></g>
    </g>
  );
};
const Mitt: React.FC<{x: number; y: number; rot: number; flip?: boolean; open?: boolean}> = ({x, y, rot, flip, open}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${flip ? -1 : 1} 1)`}>
    {open && [-2.6, -0.8, 1.0, 2.6].map((fx, i) => <Shape key={i} d={`M${fx - 0.9} 2 L${fx - 0.8 + i * 0.1} ${7.6 - Math.abs(i - 1.5) * 0.8} Q${fx} ${8.6 - Math.abs(i - 1.5) * 0.8} ${fx + 0.9} ${7.6 - Math.abs(i - 1.5) * 0.8} L${fx + 0.9} 2Z`} fill={T.skin} w={4} />)}
    <Shape d={`M-3.6 -1.2 C-4 2 -3.8 ${open ? 3.6 : 5.6} -2.6 ${open ? 4.0 : 6.4} C-1 ${open ? 4.6 : 7.4} 1.8 ${open ? 4.4 : 7.2} 3.2 ${open ? 3.8 : 6.0} C4 3.6 4 1.4 3.6 -1.2Z`} fill={T.skin} w={5} />
    <Shape d="M3.2 0.2 C5.4 0.8 6.0 3 4.8 4 C4.1 4.6 3.3 4 3.1 3Z" fill={T.skin} w={4} />
  </g>
);

export const TimmyHead: React.FC<{f: TFace}> = ({f}) => {
  const px = usePx(); const sx = f.turn * 2.2; const id = useId().replace(/:/g, '');
  const sm = f.smile, op = f.open;
  const mw = f.vis === 'O' ? 2.6 : f.vis === 'E' ? 4.6 : f.vis === 'A' ? 4.0 : f.vis === 'M' ? 4.2 : 4.4;
  const mouthY = 6.4;
  const head = 'M-11.6 -2 C-12.4 -11 -7 -15 0 -15 C7 -15 12.4 -11 11.6 -2 C11.2 5 8.6 11.6 0 12.6 C-8.6 11.6 -11.2 5 -11.6 -2Z';
  return (
    <g>
      {/* back curls */}
      {CURLS.map(([x, y, r], i) => <circle key={'b' + i} cx={x * 1.05 + sx * 0.3} cy={y - 1} r={r + 0.6} fill={T.ink} />)}
      {CURLS.map(([x, y, r], i) => <circle key={'c' + i} cx={x * 1.05 + sx * 0.3} cy={y - 1} r={r - 0.2} fill={i % 3 ? T.hair : T.hairS} />)}
      {/* ears */}
      {[-1, 1].map((s) => <Shape key={s} d={`M${s * 11} -2 C${s * 15.6} -4.4 ${s * 15.8} 3.4 ${s * 11.2} 3.6Z`} fill={T.skin} w={5} />)}
      <Shape d={head} fill={T.skin} w={7} />
      <clipPath id={id}><path d={head} /></clipPath>
      <g clipPath={`url(#${id})`}><path d="M-12 -2 C-12 6 -8 11 0 12.6 L-8 13 L-13 4Z" fill={T.skinS} opacity={0.7} /></g>
      {/* fringe curls */}
      {[-8, -4.2, -0.2, 3.8, 7.8].map((x, i) => <g key={i}><circle cx={x + sx * 0.5} cy={-12.6 + Math.abs(x) * 0.12} r={3.4} fill={T.ink} /><circle cx={x + sx * 0.5} cy={-12.6 + Math.abs(x) * 0.12} r={2.7} fill={i % 2 ? T.hair : T.hairL} /></g>)}
      <g transform={`translate(${sx} 0)`}>
        {FRECK.map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r} fill="#C9805C" opacity={0.75} />)}
        <ellipse cx={-6.4} cy={3.6} rx={2.3} ry={1.2} fill={T.blush} opacity={0.6} /><ellipse cx={6.4} cy={3.6} rx={2.3} ry={1.2} fill={T.blush} opacity={0.6} />
        {/* eyes behind round glasses */}
        {[-1, 1].map((s) => {
          const lid = Math.max(f.lid, 0); const er = f.panic > 0.5 ? 2.5 : 2.2;
          return (
            <g key={s}>
              <ellipse cx={s * 4.6} cy={-2} rx={er * 1.05} ry={er * (1 - lid * 0.9)} fill="#fff" stroke={T.ink} strokeWidth={px(3)} />
              {lid < 0.8 && <circle cx={s * 4.6 + f.gx * 1.1} cy={-2 + f.gy * 0.8} r={f.panic > 0.5 ? 0.7 : 1.1} fill={T.ink} />}
              {lid < 0.8 && <circle cx={s * 4.6 + f.gx * 1.1 + 0.4} cy={-2.5 + f.gy * 0.8} r={0.32} fill="#fff" />}
              <circle cx={s * 4.6} cy={-2} r={4.1} fill={T.lens} opacity={0.25} stroke={T.ink} strokeWidth={px(6)} />
              {/* brow */}
              <path d={`M${s * 2.2} ${-7.4 - f.brow * 1.6 + s * f.browTilt * 0.8} Q${s * 4.6} ${-8.6 - f.brow * 1.8} ${s * 7.2} ${-7.2 - f.brow * 1.4 - s * f.browTilt * 0.8}`} stroke={T.hairS} strokeWidth={px(9)} strokeLinecap="round" fill="none" />
            </g>
          );
        })}
        <path d="M-0.5 -2 L0.5 -2" stroke={T.ink} strokeWidth={px(5)} />
        {[-1, 1].map((s) => <path key={s} d={`M${s * 8.7} -2.6 L${s * 11.2} -3.4`} stroke={T.ink} strokeWidth={px(5)} />)}
        {/* nose */}
        <path d="M-0.2 0.4 Q1.8 2.8 0.4 3.6 Q-0.8 3.8 -1.2 3.2" stroke={T.ink} strokeWidth={px(4)} fill="none" strokeLinecap="round" />
        {/* mouth */}
        {op < 0.08 ? (
          <path d={`M${-mw} ${mouthY - sm * 0.6} Q0 ${mouthY + sm * 2.4 - f.panic * 1.6} ${mw} ${mouthY - sm * 0.6}`} stroke={T.ink} strokeWidth={px(6)} fill="none" strokeLinecap="round" />
        ) : (
          <g>
            <Shape d={`M${-mw} ${mouthY - sm * 0.5} Q0 ${mouthY - 0.8} ${mw} ${mouthY - sm * 0.5} Q${mw * 0.7} ${mouthY + op * 5.4} 0 ${mouthY + op * 5.8} Q${-mw * 0.7} ${mouthY + op * 5.4} ${-mw} ${mouthY - sm * 0.5}Z`} fill="#5A1E24" w={5} />
            <path d={`M${-mw * 0.7} ${mouthY - 0.2} L${mw * 0.7} ${mouthY - 0.2} L${mw * 0.6} ${mouthY + 0.8} L${-mw * 0.6} ${mouthY + 0.8}Z`} fill="#fff" />
            {op > 0.4 && <ellipse cx={0} cy={mouthY + op * 4.2} rx={mw * 0.45} ry={op * 1.2} fill="#D8606A" />}
          </g>
        )}
        {f.sweat > 0 && <path d="M10.4 -8 q1.4 2.6 0 3.6 q-1.4 -1 0 -3.6Z" fill="#BFE8FF" stroke={T.ink} strokeWidth={px(3)} opacity={f.sweat} />}
      </g>
    </g>
  );
};

export const Timmy: React.FC<{f: TFace; p: TPose}> = ({f, p}) => {
  const px = usePx();
  const arm = (s: -1 | 1): {up: Pt[]; lo: Pt[]; hand: [number, number, number]; open?: boolean} => {
    const sw = Math.sin(p.swing) * 6 * s;
    if (p.arms === 'point' && s > 0) return {up: [[15, -124], [26, -126], [36, -128]], lo: [[36, -128], [44, -130], [51, -132]], hand: [53, -132, -95], open: false};
    if (p.arms === 'think' && s > 0) return {up: [[15, -124], [20, -108], [14, -100]], lo: [[14, -100], [8, -110], [4, -136]], hand: [4, -138, 170]};
    if (p.arms === 'shrug') return {up: [[15 * s, -124], [24 * s, -116], [27 * s, -106]], lo: [[27 * s, -106], [34 * s, -114], [38 * s, -124]], hand: [39 * s, -126, s * 150], open: true};
    if (p.arms === 'cheer') return {up: [[15 * s, -124], [22 * s, -138], [26 * s, -150]], lo: [[26 * s, -150], [28 * s, -162], [29 * s, -172]], hand: [29 * s, -174, 180], open: true};
    if (p.arms === 'dial' && s < 0) return {up: [[-15, -124], [-19, -110], [-16, -98]], lo: [[-16, -98], [-8, -100], [0, -104]], hand: [2, -104, -80]};
    if (p.arms === 'dial' && s > 0) return {up: [[15, -124], [19, -110], [14, -98]], lo: [[14, -98], [8, -102], [4, -106]], hand: [5, -108, 60]};
    return {up: [[15 * s, -124], [17 * s + sw * 0.3, -108], [18 * s + sw * 0.5, -96]], lo: [[18 * s + sw * 0.5, -96], [18 * s + sw * 0.8, -86], [17 * s + sw, -76]], hand: [17 * s + sw, -75, sw * 2]};
  };
  const legs = ([-1, 1] as const).map((s) => {
    const lift = Math.max(0, Math.sin(p.step * Math.PI * 2 + (s > 0 ? Math.PI : 0))) * 4;
    return {s, lift};
  });
  const torso = 'M-15 -128 C-17.6 -120 -17.4 -100 -16.6 -84 L-17 -76 L17 -76 L16.6 -84 C17.4 -100 17.6 -120 15 -128 C9 -131 -9 -131 -15 -128Z';
  return (
    <g transform={`rotate(${p.lean} 0 0)`}>
      <ellipse cx={0} cy={0} rx={20} ry={2} fill="#000" opacity={0.22} />
      {legs.map(({s, lift}) => (
        <g key={s} transform={`translate(0 ${-lift})`}>
          <Shape d={`M${s * 1} -80 C${s * 1.6} -56 ${s * 3.6} -30 ${s * 4.6} -9 L${s * 13} -9 C${s * 13.6} -32 ${s * 15} -56 ${s * 15.6} -80Z`} fill={T.jean} w={6} />
          <path d={`M${s * 2} -78 C${s * 2.6} -56 ${s * 4.2} -30 ${s * 5.2} -10 L${s * 7.6} -10 C${s * 6.6} -30 ${s * 5} -56 ${s * 5} -78Z`} fill={T.jeanS} />
          <Shape d={`M${s * 3.4} -12 L${s * 14} -12 L${s * 14.6} -4 C${s * 19} -3 ${s * 20} -1 ${s * 19.6} 0 L${s * 3} 0Z`} fill={T.shoe} w={6} />
          <path d={`M${s * 3} -1.6 L${s * 19.8} -1.6 L${s * 19.6} 0 L${s * 3} 0Z`} fill={T.sole} stroke={T.ink} strokeWidth={px(3)} />
          <circle cx={s * 8.6} cy={-8} r={1.2} fill={T.sole} stroke={T.ink} strokeWidth={px(2)} />
        </g>
      ))}
      {/* backpack straps behind */}
      {([-1, 1] as const).map((s) => <Limb key={'u' + s} pts={arm(s).up} w={8.6} fill={T.hood} shade={T.hoodS} />)}
      <path d="M-8 -133 C-6 -126 6 -126 8 -133 C12 -128 14 -124 13 -121 C8 -126 -8 -126 -13 -121 C-14 -124 -12 -128 -8 -133Z" fill={T.hoodS} stroke={T.ink} strokeWidth={px(5)} />
      <Shape d={torso} fill={T.hood} w={7} />
      <path d="M-15 -128 C-17.6 -120 -17.4 -100 -16.6 -84 L-17 -76 L-11 -76 C-12 -96 -12 -118 -10 -129Z" fill={T.hoodS} />
      <path d="M8 -129 C12 -126 14 -116 14.6 -104" stroke={T.hoodL} strokeWidth={px(6)} fill="none" opacity={0.7} />
      <Shape d="M-9 -98 L9 -98 L11 -84 L-11 -84Z" fill={T.hood} w={5} />
      <path d="M-17 -79 L17 -79" stroke={T.ink} strokeWidth={px(5)} />
      {[-2.4, 2.4].map((x) => <Line key={x} pts={[[x, -127], [x * 1.1, -118], [x * 1.3, -112]]} w={2} c={T.sole} />)}
      {([-1, 1] as const).map((s) => {
        const a = arm(s);
        return (
          <g key={s}>
            <Limb pts={a.lo} w={7.8} fill={T.hood} shade={T.hoodS} />
            <Mitt x={a.hand[0]} y={a.hand[1]} rot={a.hand[2]} flip={s > 0} open={a.open} />
            {s < 0 && (
              <g transform={`translate(${a.lo[2][0]} ${a.lo[2][1]})`}>
                <rect x={-4} y={-2.6} width={8} height={5.2} rx={1} fill={T.brassS} stroke={T.ink} strokeWidth={px(4)} />
                <circle r={3} fill={T.brass} stroke={T.ink} strokeWidth={px(4)} />
                <circle r={1.8} fill={T.glow} />
                <path d="M0 0 L0 -1.6" stroke={T.ink} strokeWidth={px(3)} />
              </g>
            )}
          </g>
        );
      })}
      {/* neck + head */}
      <Shape d="M-3.6 -136 L-3.6 -129 L3.6 -129 L3.6 -136Z" fill={T.skinS} w={5} />
      <g transform={`translate(0 ${-148 + lerp(0, 0.6, Math.sin(p.swing) * 0.5)})`}><TimmyHead f={f} /></g>
    </g>
  );
};
