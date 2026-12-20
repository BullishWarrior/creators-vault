// Dennis, 48: stocky, sloping shoulders, long nose, heavy brows, tired hazel eyes, salt-and-pepper stubble,
// receding brown hair with grey temples. Drawn in cm (y = -height). 178 tall, head 24 (7.4 heads).
import React, {useId} from 'react';
import {C, Shape, Line, Hatch, curveD, taperD, mirrorD, rng, usePx, clamp, lerp} from './ink';

type Pt = [number, number];
export type Vis = 'rest' | 'M' | 'F' | 'E' | 'O' | 'A';
export type Face = {
  turn: number; tilt: number; chin: number; smile: number; open: number; vis: Vis; lidL: number; lidR: number; gx: number; gy: number;
  browL: number; browR: number; strain: number; young?: boolean; mask: number; maskLift: number; hair: number; swallow: number; tooth: boolean; sweat: number; frown: number;
};
export const FACE0: Face = {turn: 0, tilt: 0, chin: 0, smile: 0.25, open: 0, vis: 'rest', lidL: 0, lidR: 0, gx: 0, gy: 0, browL: 0, browR: 0, strain: 0, mask: 0, maskLift: 0, hair: 0, swallow: 0, tooth: true, sweat: 0, frown: 0, young: false};
export type Pose = {arms: 'lap' | 'folded' | 'hang' | 'theft' | 'wave' | 'ears' | 'point' | 'mouth'; swing: number; heel: number; slump: number; breathe: number};
export const POSE0: Pose = {arms: 'lap', swing: 0, heel: 0, slump: 0, breathe: 0};

const R = rng(48); const STUB: [number, number, number][] = [];
for (let i = 0; i < 1400; i++) {
  const x = (R() * 2 - 1) * 7.6, y = 4.6 + R() * 8;
  const inFace = Math.abs(x) < 8.1 - Math.max(0, y - 6.5) * 0.62 && y < 12.3 - Math.abs(x) * 0.12;
  const nearMouth = Math.abs(x) < 2.9 && y > 7.4 && y < 9.3;
  const nose = Math.abs(x) < 2.2 && y < 6.6;
  if (inFace && !nearMouth && !nose && !(Math.abs(x) < 4.4 && y < 5.4)) STUB.push([x, y, R()]);
}

const PSTUB: [number, number, number][] = [];
for (let i = 0; i < 900; i++) {
  const x = -2.5 + R() * 10.4, y = 5.4 + R() * 7.4;
  const front = 7.5 - Math.max(0, y - 11) * 0.8; const back = -2.5 + (12 - y) * 0.2;
  if (x < front - 0.3 && x > back && !(y > 7.4 && y < 9.2 && x > 5.6) && !(y < 6.6 && x > 6.4)) PSTUB.push([x, y, R()]);
}
// ---------- FRONT HEAD (local: origin between the eyes, x right, y down, cm) ----------
const HEAD_R: Pt[] = [[0, -12.3], [4.6, -11.6], [7.0, -8.8], [7.5, -5.0], [7.8, -1.0], [8.2, 3.4], [8.0, 7.0], [6.2, 10.0], [3.6, 11.9], [0, 12.5]];
export const HEAD_D = curveD(mirrorD(HEAD_R).slice(0, -1), true);
const SKULL_SHADOW = curveD([[-7.4, -6.2], [-6.2, -2.0], [-6.0, 2.6], [-6.2, 6.6], [-4.4, 10.2], [-1.6, 12.2], [-3.6, 11.9], [-6.2, 10.0], [-8.0, 7.0], [-8.2, 3.4], [-7.8, -1.0]], true);

const Eye: React.FC<{side: -1 | 1; lid: number; gx: number; gy: number; strain: number; id: string}> = ({side, lid, gx, gy, strain, id}) => {
  const px = usePx(); const cx = 3.25 * side;
  const al: Pt[] = [[cx - 1.65 * side, 0.15], [cx - 0.6 * side, -0.72], [cx + 0.7 * side, -0.78], [cx + 1.7 * side, -0.05], [cx + 0.6 * side, 0.62], [cx - 0.7 * side, 0.6]];
  const d = curveD(al, true);
  const lidY = lerp(-0.3, 0.55, clamp(lid)) - strain * 0.15; // tired: lid already over the top of the iris
  const lidD = `M${cx - 2.2} -1.6 L${cx + 2.2} -1.6 L${cx + 2.2} ${lidY + 0.05 * side} Q${cx} ${lidY + 0.22} ${cx - 2.2} ${lidY - 0.05 * side} Z`;
  return (
    <g>
      <clipPath id={id}><path d={d} /></clipPath>
      <path d={d} fill={C.ivory} />
      <g clipPath={`url(#${id})`}>
        <circle cx={cx + gx * 0.75} cy={0.08 + gy * 0.3} r={0.68} fill="#7E6A3A" />
        <circle cx={cx + gx * 0.75} cy={0.08 + gy * 0.3} r={0.68} fill="none" stroke="#4E6A3F" strokeWidth={0.22} opacity={0.7} />
        <circle cx={cx + gx * 0.75} cy={0.08 + gy * 0.3} r={0.3} fill={C.ink} />
        <circle cx={cx + gx * 0.75 + 0.25} cy={-0.15 + gy * 0.3} r={0.12} fill="#fff" opacity={0.9} />
        <path d={lidD} fill={C.skinS} />
        <path d={`M${cx - 2} ${lidY - 0.05 * side} Q${cx} ${lidY + 0.22} ${cx + 2} ${lidY + 0.05 * side} L${cx + 2} ${lidY + 0.45} L${cx - 2} ${lidY + 0.45} Z`} fill="#000" opacity={0.12} />
      </g>
      {/* lid line, lower lid, crease and bags */}
      <path d={`M${cx - 1.75 * side} ${0.15} Q${cx - 0.3 * side} ${Math.min(lidY, 0.5) - 0.62} ${cx + 1.75 * side} ${-0.05 + Math.max(0, lidY) * 0.25}`} fill="none" stroke={C.ink} strokeWidth={px(3.6)} strokeLinecap="round" />
      <Line pts={[[cx - 1.2 * side, 0.68], [cx + 0.2 * side, 0.82], [cx + 1.5 * side, 0.3]]} w={1.6} o={0.8} />
      <Line pts={[[cx - 1.4 * side, -1.25 - strain * 0.2], [cx + 0.2 * side, -1.6 - strain * 0.2], [cx + 1.7 * side, -1.0]]} w={2.0} o={0.85} />
      <Line pts={[[cx - 1.0 * side, 1.25], [cx + 0.4 * side, 1.5], [cx + 1.6 * side, 1.0]]} w={1.6} o={0.55} />
      <Line pts={[[cx - 0.5 * side, 1.9], [cx + 0.6 * side, 2.05], [cx + 1.5 * side, 1.7]]} w={1.2} o={0.35} />
    </g>
  );
};

const Mouth: React.FC<{f: Face; id: string}> = ({f, id}) => {
  const px = usePx(); const s = f.smile, o = clamp(f.open);
  let w = 2.6 + s * 0.5, h = 0, round = 0;
  if (f.vis === 'A') { h = 1.25 * o; w = 2.5; } else if (f.vis === 'E') { h = 0.6 * o; w = 2.95; } else if (f.vis === 'O') { h = 1.15 * o; w = 1.55; round = 1; }
  else if (f.vis === 'F') { h = 0.35 * o; w = 2.3; } else if (f.vis === 'M') { h = 0; w = 2.4; } else h = 0.25 * o;
  const cy = 8.15, cl = cy - s * 0.85 + f.frown * 0.55; const sw = (f.vis === 'M' ? 0.2 : 0) + f.strain * 0.25;
  const up = `M${-w} ${cl} Q${-w * 0.45} ${cy - 0.18 - h * 0.25} 0 ${cy - 0.1 - h * 0.3} Q${w * 0.45} ${cy - 0.18 - h * 0.25} ${w} ${cl - s * 0.12}`;
  const lo = `Q${w * 0.5} ${cy + h * (round ? 1.0 : 0.95) + s * 0.3} 0 ${cy + h + s * 0.2} Q${-w * 0.5} ${cy + h * (round ? 1.0 : 0.95) + s * 0.3} ${-w} ${cl}`;
  const showTeeth = h > 0.15 || s > 0.45;
  return (
    <g>
      {showTeeth && (
        <g>
          <path d={up + ' ' + lo + 'Z'} fill="#4A1C22" />
          <clipPath id={`${id}mc`}><path d={up + ' ' + lo + 'Z'} /></clipPath>
          <g clipPath={`url(#${id}mc)`}>
            <rect x={-w} y={cy - 0.5 - h * 0.3} width={w * 2} height={0.5 + Math.min(0.35, h * 0.4) + s * 0.12} fill={C.ivory} />
            {f.tooth && <rect x={0.55} y={cy - 0.5 - h * 0.3} width={0.62} height={0.6 + Math.min(0.35, h * 0.4) + s * 0.12} fill={C.gold} stroke={C.goldS} strokeWidth={px(1.2)} />}
            {[-1.7, -0.6, 0.55, 1.17, 2.0].map((x, i) => <line key={i} x1={x} x2={x} y1={cy - 1} y2={cy + 0.4} stroke={C.ivoryS} strokeWidth={px(1.2)} />)}
            <ellipse cx={0} cy={cy + h + 0.4} rx={w * 0.6} ry={0.5 + h * 0.3} fill="#9C4A4D" />
          </g>
        </g>
      )}
      <path d={showTeeth ? up + ' ' + lo : up} fill="none" stroke={C.ink} strokeWidth={px(showTeeth ? 3.4 : 4.2 + sw * 6)} strokeLinecap="round" strokeLinejoin="round" />
      {/* lip shading, corners, chin dimple */}
      <Line pts={[[-1.5, cy + 1.05 + h + s * 0.25], [0, cy + 1.25 + h + s * 0.25], [1.5, cy + 1.05 + h + s * 0.25]]} w={2.2} o={0.5} />
      <Line pts={[[-w - 0.25, cl - 0.35], [-w + 0.05, cl + 0.05], [-w - 0.1, cl + 0.45]]} w={1.8} o={0.6} />
      <Line pts={[[w + 0.25, cl - 0.45], [w - 0.05, cl - 0.05], [w + 0.1, cl + 0.35]]} w={1.8} o={0.6} />
      <Line pts={[[-0.9, 11.0 + f.swallow * 0.2], [0, 11.2], [0.9, 11.0]]} w={1.6} o={0.45} />
    </g>
  );
};

export const HeadFront: React.FC<{f: Face}> = ({f}) => {
  const id = useId().replace(/:/g, ''); const px = usePx();
  const t = f.turn, fx = t * 1.5, nx = t * 2.3;
  const browY = (side: number) => -3.25 - (side < 0 ? f.browL : f.browR) * 0.9 + f.strain * 0.25;
  const brow = (side: -1 | 1) => {
    const y = browY(side), inner = f.strain * 0.45 - f.frown * 0.3;
    return [[1.0 * side + fx, y + 0.55 - inner], [2.6 * side + fx, y - 0.25 - inner * 0.4], [4.6 * side + fx, y - 0.4], [6.3 * side + fx, y + 0.35]] as Pt[];
  };
  return (
    <g transform={`rotate(${f.tilt}) translate(0 ${-f.chin})`}>
      <defs><clipPath id={`${id}h`}><path d={HEAD_D} /></clipPath></defs>
      {/* ears */}
      {([-1, 1] as const).map((s) => {
        const sh = 1 - Math.max(0, t * s) * 0.55;
        return (
          <g key={s} transform={`translate(${s * 7.6} 1.5) scale(${s * sh} 1)`}>
            <Shape d="M0 -3.2 C1.8 -4.2 2.6 -1.2 2.1 1.4 C1.8 3.4 0.9 4.3 0.1 3.7 Z" fill={C.skin} w={5} />
            <Line pts={[[0.6, -2.1], [1.5, -1.2], [1.3, 1.0], [0.7, 2.2]]} w={1.8} o={0.7} />
            <path d="M0 -3.2 C1.0 -3.6 1.4 -2.0 1.2 -0.6 L0 0 Z" fill={C.skinS} opacity={s < 0 ? 0.9 : 0.3} />
          </g>
        );
      })}
      <Shape d={HEAD_D} fill={C.skin} w={7} />
      <g clipPath={`url(#${id}h)`}>
        <path d={SKULL_SHADOW} fill={C.skinS} transform={`translate(${Math.min(0, t) * 0.8} 0)`} />
        <Hatch clip={`${id}h`} x0={-8.5} y0={-14} x1={-6.2} y1={13} gap={7} w={1.3} o={0.3} />
        {/* forehead creases, temple shadow */}
        <Line pts={[[-3.2 + fx, -6.4 - f.browR * 0.3], [0 + fx, -6.8 - f.browR * 0.4], [3.4 + fx, -6.5 - f.browR * 0.5]]} w={1.6} o={0.35 + f.strain * 0.3} />
        <Line pts={[[-2.4 + fx, -7.6], [0.6 + fx, -7.9], [2.8 + fx, -7.6]]} w={1.3} o={0.25 + f.strain * 0.3} />
        {/* cheek warmth */}
        <ellipse cx={-4.6 + fx} cy={3.6} rx={1.9} ry={1.2} fill={C.blush} opacity={0.35} />
        <ellipse cx={4.8 + fx} cy={3.6} rx={1.9} ry={1.2} fill={C.blush} opacity={0.35} />
        {/* stubble: salt and pepper stipple */}
        {!f.young && STUB.map(([x, y, r], i) => <circle key={i} cx={x + fx * 0.5} cy={y + f.open * (y > 8.4 ? 0.9 : 0) * 0.6} r={0.035 + r * 0.035} fill={r > 0.7 ? '#9A948C' : '#4B3A33'} opacity={0.42} />)}
        <path d="M-7.6 6 C-6 10.6 -2.6 12.4 0 12.4 C2.6 12.4 6 10.6 7.6 6 C6 8.6 3 9.4 0 9.6 C-3 9.4 -6 8.6 -7.6 6Z" fill="#6B5A52" opacity={0.13} />
        {/* jowl crease */}
        <Line pts={[[-6.3, 7.4], [-5.2, 9.8], [-3.6, 11.4]]} w={2.2} o={0.5} />
        <Line pts={[[6.3, 7.4], [5.3, 9.6], [3.8, 11.3]]} w={1.6} o={0.3} />
      </g>
      {/* hair: receding brown cap with grey temples */}
      <g transform={`translate(0 ${-f.hair})`}>
        {f.young ? <Shape d="M-7.9 -2.0 C-8.9 -10.8 -4.8 -14.2 0 -14.2 C4.8 -14.2 8.9 -10.8 7.9 -2.0 C7.4 -4.6 6.8 -6.6 5.6 -7.4 C3.6 -6.6 1.4 -7.6 -0.6 -6.8 C-2.6 -7.6 -4.6 -6.6 -5.8 -7.2 C-6.8 -6.4 -7.4 -4.6 -7.9 -2.0 Z" fill="#4A3020" w={6} /> :
        <Shape d="M-7.6 -5.4 C-8.2 -10.8 -4.6 -13.2 0 -13.2 C4.6 -13.2 8.2 -10.8 7.6 -5.4 C7.1 -7.4 6.2 -8.8 5.0 -9.6 C4.2 -10.6 3.4 -10.9 2.6 -10.6 C1.6 -10.0 0.8 -9.1 0 -9.2 C-0.8 -9.1 -1.6 -10.0 -2.6 -10.6 C-3.4 -10.9 -4.2 -10.6 -5.0 -9.6 C-6.2 -8.8 -7.1 -7.4 -7.6 -5.4 Z" fill={C.hair} w={6} />}
        <path d="M-7.6 -5.4 C-8.2 -10.8 -4.6 -13.2 0 -13.2 C-3.0 -12.6 -5.8 -11.2 -6.6 -8.2 Z" fill={C.hairS} />
        {[-4.2, -2.2, 0.2, 2.4, 4.4].map((x, i) => <Line key={i} pts={[[x - 0.6, -12.6], [x + 0.2, -11.5], [x + 0.4, -10.4]]} w={1.3} o={0.55} />)}
        {([-1, 1] as const).map((s) => (
          <g key={s}>
            {!f.young && <Shape d={`M${7.3 * s} -6.4 C${8.1 * s} -5.0 ${8.2 * s} -2.6 ${7.95 * s} -0.4 C${7.7 * s} -1.8 ${7.4 * s} -3.6 ${6.9 * s} -5.4 Z`} fill={C.grey} w={2.5} />}
            <Line pts={[[7.4 * s, -5.2], [7.7 * s, -3.4], [7.8 * s, -1.2]]} w={1.2} c={C.greyS} />
          </g>
        ))}
      </g>
      {/* brows: heavy, the left one higher */}
      <path d={taperD(brow(-1), [px(4), 1.15, 1.05, px(4)])} fill={C.hairS} />
      <path d={taperD(brow(1), [px(4), 1.15, 1.05, px(4)])} fill={C.hairS} />
      <path d={taperD(brow(-1).map(([x, y]) => [x, y - 0.15] as Pt), [0, 0.3, 0.3, 0])} fill={C.grey} opacity={0.5} />
      <g transform={`translate(${fx} 0)`}>
        <Eye side={-1} lid={f.lidL} gx={f.gx} gy={f.gy} strain={f.strain} id={`${id}el`} />
        <Eye side={1} lid={f.lidR} gx={f.gx} gy={f.gy} strain={f.strain} id={`${id}er`} />
      </g>
      {/* nose: distinct bridge and a long rounded tip, shadow thrown left */}
      <g transform={`translate(${nx} 0)`}>
        <path d="M-0.4 -1.6 C-1.1 0.6 -1.4 2.6 -2.0 4.3 C-2.5 5.7 -1.3 6.5 -0.2 6.3 L-0.1 5.8 C-0.9 5.4 -1.0 2.2 -0.2 -1.6 Z" fill={C.skinS} />
        <path d="M-0.6 6.5 C-1.6 7.1 -2.5 6.9 -2.9 6.4 C-2.0 7.6 -0.6 7.5 -0.4 6.6 Z" fill={C.skinD} opacity={0.6} />
        <Line pts={[[-0.55, -1.4], [-0.95, 1.2], [-1.25, 3.2]]} w={2.2} o={0.6} />
        <Line pts={[[0.75, -0.6], [0.9, 1.8], [1.15, 3.3]]} w={1.4} o={0.3} />
        <Shape d="M-1.05 4.1 C-1.25 2.7 1.65 2.6 1.45 4.1 C1.95 5.7 0.95 6.4 0.2 6.3 C-0.6 6.4 -1.55 5.7 -1.05 4.1 Z" fill={C.skin} w={0} />
        <ellipse cx={0.6} cy={3.9} rx={0.55} ry={0.4} fill="#fff" opacity={0.35} />
        <ellipse cx={0.1} cy={4.9} rx={1.2} ry={0.9} fill={C.blush} opacity={0.18} />
        <path d="M-1.4 4.9 C-1.0 6.2 0.2 6.5 1.6 5.6" fill="none" stroke={C.ink} strokeWidth={px(3.4)} strokeLinecap="round" />
        <path d={taperD([[-1.0, 4.9], [-2.4, 4.7], [-2.6, 5.9], [-1.5, 6.4]], [px(2), px(4.5), px(4.5), px(2)])} fill={C.ink} />
        <path d={taperD([[1.2, 4.9], [2.3, 4.8], [2.4, 5.8], [1.5, 6.2]], [px(1.5), px(3), px(3), px(1.5)])} fill={C.ink} opacity={0.85} />
        <ellipse cx={-0.85} cy={6.12} rx={0.42} ry={0.17} fill={C.ink} />
        <ellipse cx={0.95} cy={6.0} rx={0.36} ry={0.15} fill={C.ink} />
      </g>
      {/* nostril creases down to the mouth corners */}
      <Line pts={[[-2.7 + fx, 5.0], [-3.3 + fx, 6.8 - f.smile * 0.4], [-3.4 + fx, 8.6 - f.smile * 0.5]]} w={2.4} o={0.6 + f.smile * 0.2} />
      <Line pts={[[2.8 + fx, 5.0], [3.4 + fx, 6.8 - f.smile * 0.4], [3.5 + fx, 8.6 - f.smile * 0.5]]} w={2.0} o={0.45 + f.smile * 0.2} />
      <g transform={`translate(${fx} 0)`}><Mouth f={f} id={id} /></g>
      {/* sweat */}
      {f.sweat > 0 && [[-5.6, -5.4], [5.2, -6.6], [6.4, -2.0]].map(([x, y], i) => (
        <path key={i} d={`M${x} ${y + i * 0.3 * f.sweat} q0.5 0.9 0 1.25 q-0.5 -0.35 0 -1.25Z`} fill="#BFE0E6" stroke={C.ink} strokeWidth={px(1.6)} opacity={clamp(f.sweat * 1.5 - i * 0.3)} />
      ))}
      {f.mask > 0 && <MaskOn f={f} id={id} />}
    </g>
  );
};

// ---------- KNITTED MASK ----------
// mask = how much of the head the knit still covers: 1 = all of it, 0 = clear. The lower edge rides up chin, nose, forehead.
const MASK_D = curveD(mirrorD([[0, -13.8], [4.9, -13.0], [7.8, -9.6], [8.3, -4.8], [8.5, 0], [8.8, 4.0], [8.6, 8.0], [7.6, 11.6], [7.0, 15.0], [0, 15.6]]).slice(0, -1), true);
const MaskOn: React.FC<{f: Face; id: string}> = ({f, id}) => {
  const px = usePx(); const edge = lerp(-14.5, 16, clamp(f.mask)); const st = f.maskLift; // stretch toward the hand
  const rib: string[] = [];
  for (let x = -8.6; x <= 8.6; x += 0.9) rib.push(`M${x} -14 L${x * (1 + 0.02)} 16`);
  const stitches: string[] = [];
  for (let y = -13; y < 16; y += 0.8) for (let x = -8.2 + ((y * 10) % 2 ? 0.45 : 0); x <= 8.2; x += 0.9) stitches.push(`M${x - 0.18} ${y} l0.18 0.32 l0.18 -0.32`);
  return (
    <g transform={`translate(0 ${-st * 1.4}) scale(1 ${1 + st * 0.08})`}>
      <defs>
        <clipPath id={`${id}mk`}><rect x={-12} y={-20} width={24} height={edge + 20} /></clipPath>
        <mask id={`${id}mh`}>
          <rect x={-12} y={-20} width={24} height={40} fill="#fff" />
          <ellipse cx={-3.25 + f.turn * 1.5} cy={0} rx={2.25} ry={1.35} fill="#000" />
          <ellipse cx={3.25 + f.turn * 1.5} cy={0} rx={2.25} ry={1.35} fill="#000" />
        </mask>
      </defs>
      <g clipPath={`url(#${id}mk)`}>
        <g mask={`url(#${id}mh)`}>
          <Shape d={MASK_D} fill={C.knit} w={7} />
          <clipPath id={`${id}ms`}><path d={MASK_D} /></clipPath>
          <g clipPath={`url(#${id}ms)`}><path d={rib.join('')} stroke={C.knitL} strokeWidth={px(2)} opacity={0.8} />
          <path d={stitches.join('')} stroke="#4A4550" strokeWidth={px(1.2)} fill="none" opacity={0.55} /></g>
          <path d="M-8.4 -4 C-8 4 -7.4 10 -5 15.5 L-8.6 15 C-9 8 -9 2 -8.4 -4Z" fill="#000" opacity={0.35} />
          <path d="M3 -13 C6 -12 7.6 -9.5 7.9 -6 C6.5 -9 5 -11.5 3 -13Z" fill="#fff" opacity={0.12} />
        </g>
        {/* eye hole rims */}
        {[-1, 1].map((s) => <ellipse key={s} cx={3.25 * s + f.turn * 1.5} cy={0} rx={2.25} ry={1.35} fill="none" stroke={C.ink} strokeWidth={px(4)} />)}
      </g>
      {/* rolled lower edge while it travels */}
      {f.mask < 0.98 && edge > -13.5 && (
        <g>
          <path d={taperD([[-8.6 + Math.max(0, -edge) * 0.05, edge], [0, edge + 0.5], [8.6 - Math.max(0, -edge) * 0.05, edge]], [1.6, 1.9, 1.6], 0)} fill={C.knit} stroke={C.ink} strokeWidth={px(4)} />
          {Array.from({length: 18}, (_, i) => -8 + i * 0.95).map((x, i) => <line key={i} x1={x} x2={x + 0.2} y1={edge - 0.6} y2={edge + 1.1} stroke={C.knitL} strokeWidth={px(1.6)} />)}
        </g>
      )}
    </g>
  );
};

// A loose mask (off the head), crumpled; fold = 0 hanging from a grip, 1 lying flat
export const LooseMask: React.FC<{fold: number}> = ({fold}) => {
  const px = usePx(); const h = lerp(16, 6, fold), w = lerp(9, 15, fold);
  const d = `M${-w / 2} 0 C${-w / 2 - 1} ${h * 0.4} ${-w / 2 + 0.6} ${h} 0 ${h + 0.6} C${w / 2 - 0.6} ${h} ${w / 2 + 1} ${h * 0.4} ${w / 2} 0 C${w / 4} -1.2 ${-w / 4} -1.2 ${-w / 2} 0Z`;
  return (
    <g>
      <Shape d={d} fill={C.knit} w={6} />
      {Array.from({length: 9}, (_, i) => -w / 2 + 0.8 + i * (w - 1.6) / 8).map((x, i) => <line key={i} x1={x} y1={0} x2={x * 0.85} y2={h} stroke={C.knitL} strokeWidth={px(2)} />)}
      <path d={`M${-w * 0.25} ${h * 0.45} q1.2 -0.6 2.4 0 q-1.2 0.6 -2.4 0Z`} fill={C.ink} opacity={0.8} />
      <path d={`M${w * 0.05} ${h * 0.45} q1.2 -0.6 2.4 0 q-1.2 0.6 -2.4 0Z`} fill={C.ink} opacity={0.8} />
      <Line pts={[[-w / 2 + 0.5, h * 0.7], [0, h * 0.8], [w / 2 - 0.6, h * 0.6]]} w={2} o={0.8} c="#000" />
    </g>
  );
};

// ---------- HANDS ----------
export const Hand: React.FC<{x: number; y: number; rot: number; s?: number; flip?: boolean; skin?: string; shade?: string; pose?: 'rest' | 'grip' | 'hold'}> = ({x, y, rot, s = 1, flip, skin = C.skin, shade = C.skinS, pose = 'rest'}) => {
  const fin = pose === 'grip' ? [[-2.6, 4.2], [-0.8, 4.6], [1.0, 4.4], [2.6, 3.8]] : [[-2.7, 6.4], [-0.9, 7.2], [0.9, 7.0], [2.6, 6.0]];
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${(flip ? -1 : 1) * s} ${s})`}>
      <Shape d={`M-3.4 -1.2 C-3.8 1.8 -3.7 ${pose === 'grip' ? 4.4 : 6.4} -2.6 ${pose === 'grip' ? 5.0 : 7.0} C-1 ${pose === 'grip' ? 5.6 : 7.8} 1.6 ${pose === 'grip' ? 5.4 : 7.6} 3.0 ${pose === 'grip' ? 4.6 : 6.6} C3.8 4 3.9 1.6 3.4 -1.2 Z`} fill={skin} w={5} />
      <path d="M-3.4 -1.2 C-3.8 1.8 -3.7 4.4 -2.8 5.6 L-1.6 5.6 C-2.4 3.6 -2.2 1.0 -1.8 -1.2Z" fill={shade} />
      {fin.slice(0, 3).map(([fx, fy], i) => <Line key={i} pts={[[fx + 0.9, 1.6], [fx + 0.85, (fy + 1.6) / 2 + 0.3], [fx + 0.9, fy]]} w={1.6} o={0.7} />)}
      {/* thumb */}
      <Shape d="M3.0 0.0 C5.0 0.6 5.6 2.6 4.6 3.6 C4.0 4.2 3.2 3.6 3.0 2.8 Z" fill={skin} w={4} />
      <path d="M-3.6 -1.6 L3.6 -1.6" stroke={C.ink} strokeWidth={0} />
    </g>
  );
};

// ---------- FRONT BODY (upper-body local: hip pivot at 0, shoulders at -54, eyes at -74) ----------
const Limb: React.FC<{pts: Pt[]; w: number[]; fill: string; shade: string; id: string}> = ({pts, w, fill, shade, id}) => {
  const px = usePx(); const d = curveD(pts); const ww = Math.max(...w);
  return (
    <g>
      <mask id={id}><path d={d} stroke="#fff" strokeWidth={ww} strokeLinecap="round" strokeLinejoin="round" fill="none" /></mask>
      <path d={d} stroke={C.ink} strokeWidth={ww + px(12)} strokeLinecap="round" strokeLinejoin="round" fill="none" />
      <path d={d} stroke={fill} strokeWidth={ww} strokeLinecap="round" strokeLinejoin="round" fill="none" />
      <g mask={`url(#${id})`}>
        <path d={curveD(pts.map(([x, y]) => [x - ww * 0.42, y + 0.5] as Pt))} stroke={shade} strokeWidth={ww * 0.5} strokeLinecap="round" fill="none" />
        <path d={curveD(pts.map(([x, y]) => [x + ww * 0.36, y] as Pt))} stroke="#fff" strokeWidth={ww * 0.12} strokeLinecap="round" fill="none" opacity={0.08} />
      </g>
    </g>
  );
};

export const UpperFront: React.FC<{f: Face; p: Pose; standing?: boolean}> = ({f, p, standing}) => {
  const id = useId().replace(/:/g, ''); const px = usePx(); const br = p.breathe * 0.35;
  const torso = `M-6.2 -58.6 C-10 -57.4 -16 -55.4 -20.6 -52.6 C-23.4 -50.6 -23.6 -46.6 -21.6 -42 C-20.4 -36 -19.6 -28 -20.4 -18 C-21 -8 -22.6 ${standing ? 6 : -1} -22.4 ${standing ? 14 : 2} L22.4 ${standing ? 14 : 2} C22.6 ${standing ? 6 : -1} 21 -8 20.4 -18 C19.6 -28 20.4 -36 21.6 -42 C23.6 -46.6 23.4 -50.6 20.6 -52.6 C16 -55.4 10 -57.4 6.2 -58.6 Z`;
  const vest = `M-6.0 -56 L-10.6 -40 C-11.8 -28 -11.6 -14 -10.4 -6 L0 1.5 L10.4 -6 C11.6 -14 11.8 -28 10.6 -40 L6.0 -56 Z`;
  const shirt = `M-5.6 -58 L-3.6 -40 L0 -36 L3.6 -40 L5.6 -58 Z`;
  const lapL = `M-6.6 -58 L-12.8 -40 L-10.6 -36 L-13.6 -33 L-4.0 -14 L-8.4 -40 Z`;
  const lapR = `M6.6 -58 L12.8 -40 L10.6 -36 L13.6 -33 L4.0 -14 L8.4 -40 Z`;
  const arms = (s: -1 | 1) => {
    if (p.arms === 'wave' && s > 0) { const wv = Math.sin(p.swing * 9) * 10; return {up: [[19.8, -49], [29, -58], [32, -70]] as Pt[], fore: [[32, -70], [33 + wv * 0.3, -84], [31 + wv * 0.6, -97]] as Pt[], hand: [31 + wv * 0.6, -97, 180 + wv]}; }
    if (p.arms === 'wave' && s < 0) return {up: [[-19.8, -49], [-21, -34], [-21.4, -21]] as Pt[], fore: [[-21.4, -21], [-21.4, -8], [-20.8, 3]] as Pt[], hand: [-20.8, 4, 0]};
    if (p.arms === 'ears') return {up: [[19.8 * s, -49], [28 * s, -42], [30 * s, -34]] as Pt[], fore: [[30 * s, -34], [22 * s, -55], [12 * s, -71]] as Pt[], hand: [10.6 * s, -72, s * 165]};
    if (p.arms === 'point' && s < 0) return {up: [[-19.8, -49], [-27, -42], [-31, -37]] as Pt[], fore: [[-31, -37], [-40, -39], [-48, -41]] as Pt[], hand: [-50, -41, 95]};
    if (p.arms === 'mouth' && s > 0) return {up: [[19.8, -49], [26, -36], [24, -26]] as Pt[], fore: [[24, -26], [14, -42], [4, -58]] as Pt[], hand: [2, -60, 150]};
    if ((p.arms === 'point' || p.arms === 'mouth')) return {up: [[19.8 * s, -49], [21.8 * s, -35], [21.8 * s, -21]] as Pt[], fore: [[21.8 * s, -21], [19 * s, -8], [15.5 * s, 1.5]] as Pt[], hand: [14.8 * s, 2, s * 18]};
    if (p.arms === 'folded') return {up: [[19.6 * s, -49], [22 * s, -36], [20.6 * s, -23]] as Pt[], fore: [[20.6 * s, -23], [8 * s, -26.5], [-7 * s, -30]] as Pt[], hand: [-11 * s, -30, s * 80]};
    if (p.arms === 'hang') { const sw = p.swing * s * 6; return {up: [[19.8 * s, -49], [21 * s + sw * 0.3, -34], [21.4 * s + sw * 0.5, -21]] as Pt[], fore: [[21.4 * s + sw * 0.5, -21], [21.4 * s + sw * 0.8, -8], [20.8 * s + sw, 3]] as Pt[], hand: [20.8 * s + sw, 4, sw * 1.5]}; }
    if (p.arms === 'theft') return s < 0 ? {up: [[-19.8, -49], [-22, -34], [-21, -21]] as Pt[], fore: [[-21, -21], [-17, -17], [-12, -14]] as Pt[], hand: [-11, -13, -70]} : {up: [[19.8, -49], [22, -34], [21, -21]] as Pt[], fore: [[21, -21], [17, -15], [12, -11]] as Pt[], hand: [10.5, -10, 70]};
    return {up: [[19.8 * s, -49], [21.8 * s, -35], [21.8 * s, -21]] as Pt[], fore: [[21.8 * s, -21], [19 * s, -8], [15.5 * s, 1.5]] as Pt[], hand: [14.8 * s, 2, s * 18]};
  };
  return (
    <g transform={`translate(0 ${p.slump})`}>
      <defs><clipPath id={`${id}t`}><path d={torso} /></clipPath></defs>
      {/* neck */}
      <Shape d="M-5.4 -66 L-5.6 -55 L5.6 -55 L5.4 -66 Z" fill={C.skin} w={6} />
      <path d="M-5.4 -66 L-5.6 -57 L5.6 -57 L5.4 -63 C2 -61 -2 -61 -5.4 -66Z" fill={C.skinS} />
      {f.swallow > 0 && <Line pts={[[-0.6, -61 + f.swallow * 1.6], [0, -60.4 + f.swallow * 1.6], [0.6, -61 + f.swallow * 1.6]]} w={2.2} o={0.7} />}
      {([-1, 1] as const).map((s) => <Limb key={s} pts={arms(s).up} w={[9.6]} fill={C.coat} shade={C.coatS} id={`${id}u${s}`} />)}
      <g transform={`scale(${1 + br * 0.01} 1)`}>
        <Shape d={torso} fill={C.coat} w={7} />
        <g clipPath={`url(#${id}t)`}>
          <path d="M-24 -52 C-17 -40 -16 -14 -18 14 L-27 14 Z" fill={C.coatS} />
          <Hatch clip={`${id}t`} x0={-27} y0={-56} x1={-15} y1={14} gap={9} o={0.3} />
          <path d="M20 -54 C23 -50 24 -44 23.6 -38 C22 -44 20 -50 15 -55Z" fill={C.coatL} opacity={0.7} />
        </g>
        <Shape d={vest} fill={C.wine} w={5} />
        <path d="M-6 -56 L-10.6 -40 C-11.8 -28 -11.6 -14 -10.4 -6 L-6 -2.8 C-8 -16 -8 -36 -6 -56Z" fill={C.wineS} />
        {[-31, -24, -17, -10].map((y, i) => <circle key={i} cx={0} cy={y} r={0.75} fill={C.gold} stroke={C.ink} strokeWidth={px(2)} />)}
        <path d="M-9.5 -20 C-5 -18.6 5 -18.6 9.5 -20" fill="none" stroke={C.wineS} strokeWidth={px(2)} />
        <Shape d={shirt} fill={C.ivory} w={4} />
        <path d="M-5.6 -58 L-2 -55 L-1 -50 L-4.2 -52Z M5.6 -58 L2 -55 L1 -50 L4.2 -52Z" fill={C.ivory} stroke={C.ink} strokeWidth={px(3)} strokeLinejoin="round" />
        <circle cx={0} cy={-52} r={0.45} fill={C.ivoryS} stroke={C.ink} strokeWidth={px(1.5)} />
        <Shape d={lapL} fill={C.coatL} w={5} />
        <Shape d={lapR} fill={C.coat} w={5} />
        {/* gold D pin */}
        <g transform="translate(10.6 -42.5)">
          <circle r={1.55} fill={C.gold} stroke={C.ink} strokeWidth={px(3)} />
          <path d="M-0.55 -0.8 L-0.55 0.8 L0 0.8 C0.75 0.8 0.95 0.3 0.95 0 C0.95 -0.3 0.75 -0.8 0 -0.8 Z" fill="none" stroke={C.ink} strokeWidth={px(2)} />
        </g>
        <Line pts={[[-15, -18], [-13, -10], [-12.6, 0]]} w={2} o={0.45} />
        {/* pocket flaps */}
        <path d="M-21.6 -12 L-14.4 -12.6" stroke={C.ink} strokeWidth={px(3)} />
        <path d="M21.6 -12 L14.4 -12.6" stroke={C.ink} strokeWidth={px(3)} />
      </g>
      {([-1, 1] as const).map((s) => {
        const a = arms(s);
        return (
          <g key={s}>
                        <Limb pts={a.fore} w={[8.4]} fill={C.coat} shade={C.coatS} id={`${id}f${s}`} />
            {p.arms !== 'folded' && <ellipse cx={a.fore[2][0]} cy={a.fore[2][1] + 0.6} rx={3.4} ry={1.1} fill={C.ivory} stroke={C.ink} strokeWidth={px(3)} transform={`rotate(${a.hand[2] * 0.5} ${a.fore[2][0]} ${a.fore[2][1]})`} />}
            {p.arms !== 'folded' && <Hand x={a.hand[0]} y={a.hand[1]} rot={a.hand[2]} flip={s > 0} pose={p.arms === 'theft' ? 'hold' : 'rest'} />}
          </g>
        );
      })}
      {p.arms === 'folded' && <path d="M-14 -28 L14 -32" stroke={C.ink} strokeWidth={px(4)} />}
      <g transform="translate(0 -74)"><HeadFront f={f} /></g>
    </g>
  );
};

// seated front: lower body + chair are drawn by the set; this draws legs, shoes and the upper body
export const SeatedFront: React.FC<{f: Face; p: Pose}> = ({f, p}) => {
  const id = useId().replace(/:/g, ''); const px = usePx();
  return (
    <g>
      <ellipse cx={0} cy={0} rx={30} ry={2.6} fill="#000" opacity={0.22} />
      {([-1, 1] as const).map((s) => {
        const lift = s > 0 ? p.heel : 0;
        const leg = `M${s * 6.5} -50 C${s * 6} -36 ${s * 7.8} -20 ${s * 8.4} -8 L${s * 18.6} -8 C${s * 19.2} -20 ${s * 20.6} -36 ${s * 20.6} -50 Z`;
        return (
          <g key={s}>
            <clipPath id={`${id}l${s}`}><path d={leg} /></clipPath>
            <Shape d={leg} fill={C.trouser} w={6} />
            <g clipPath={`url(#${id}l${s})`}><rect x={s < 0 ? -21 : 6} y={-50} width={s < 0 ? 6 : 3} height={44} fill={C.trouserS} /><Hatch clip={`${id}l${s}`} x0={-22} y0={-50} x1={22} y1={-6} gap={11} o={0.2} /></g>
            <Line pts={[[s * 13.6, -46], [s * 13.4, -30], [s * 13.4, -12]]} w={1.6} o={0.4} />
            <g transform={`translate(0 ${-lift})`}>
              <Shape d={`M${s * 7.4} -8.6 C${s * 6.6} -4 ${s * 6.2} -0.6 ${s * 8} 0 L${s * 19.4} 0 C${s * 21.4} -0.6 ${s * 20.6} -4.6 ${s * 19.6} -8.6 Z`} fill={C.shoe} w={6} />
              <path d={`M${s * 9} -1.2 C${s * 12} -0.3 ${s * 16} -0.3 ${s * 19} -1.4 L${s * 19.4} 0 L${s * 8} 0Z`} fill={C.shoeS} />
              <ellipse cx={s * 15.6} cy={-5.8} rx={1.7} ry={0.8} fill="#fff" opacity={0.35} />
              {[-7.4, -6.2, -5.0].map((y, i) => <line key={i} x1={s * 11.4} x2={s * 15.4} y1={y} y2={y} stroke={C.ivoryS} strokeWidth={px(2)} />)}
            </g>
          </g>
        );
      })}
      {/* thighs foreshortened toward us, knees */}
      <Shape d="M-24 -58 C-25 -52 -23 -47.6 -19 -46.6 C-14 -45.6 -8 -46.4 -2 -48.4 C-1 -48.6 1 -48.6 2 -48.4 C8 -46.4 14 -45.6 19 -46.6 C23 -47.6 25 -52 24 -58 Z" fill={C.trouser} w={6} />
      <path d="M-24 -58 C-25 -52 -23 -47.6 -19 -46.6 C-21 -50 -21 -54 -20 -58Z" fill={C.trouserS} />
      <Line pts={[[-13, -50], [-12.5, -47.6], [-11.4, -46.2]]} w={1.6} o={0.5} />
      <Line pts={[[13, -50], [12.5, -47.6], [11.4, -46.2]]} w={1.6} o={0.4} />
      <g transform="translate(0 -55)"><UpperFront f={f} p={p} /></g>
    </g>
  );
};

export const StandingFront: React.FC<{f: Face; p: Pose; step?: number}> = ({f, p, step = 0}) => {
  const id = useId().replace(/:/g, ''); const px = usePx();
  return (
    <g>
      <ellipse cx={0} cy={0} rx={24} ry={2.2} fill="#000" opacity={0.25} />
      {([-1, 1] as const).map((s) => {
        const lift = Math.max(0, Math.sin(step * Math.PI * 2 + (s > 0 ? Math.PI : 0))) * 3;
        const leg = `M${s * 1.2} -80 C${s * 1.4} -50 ${s * 4.4} -28 ${s * 5.4} -8 L${s * 16.4} -8 C${s * 16.8} -30 ${s * 19.6} -52 ${s * 20.4} -80 Z`;
        return (
          <g key={s} transform={`translate(0 ${-lift})`}>
            <clipPath id={`${id}s${s}`}><path d={leg} /></clipPath>
            <Shape d={leg} fill={C.trouser} w={6} />
            <g clipPath={`url(#${id}s${s})`}><rect x={s < 0 ? -21 : 3} y={-80} width={6} height={72} fill={C.trouserS} /></g>
            <Line pts={[[s * 10.4, -74], [s * 10.6, -50], [s * 10.8, -12]]} w={1.6} o={0.4} />
            <Shape d={`M${s * 4.6} -8.6 C${s * 3.6} -4 ${s * 3.2} -0.6 ${s * 5} 0 L${s * 17.4} 0 C${s * 19.4} -0.6 ${s * 18.6} -4.6 ${s * 17.4} -8.6 Z`} fill={C.shoe} w={6} />
            <ellipse cx={s * 13} cy={-5.8} rx={1.6} ry={0.7} fill="#fff" opacity={0.35} />
          </g>
        );
      })}
      <g transform="translate(0 -92)"><UpperFront f={f} p={p} standing /></g>
    </g>
  );
};

// ---------- PROFILE (facing right), seated ----------
const PHEAD: Pt[] = [[-1.5, -12.4], [3.4, -11.5], [6.2, -8.6], [7.1, -4.6], [7.3, -2.8], [6.9, -1.6], [7.8, 0.6], [9.6, 2.9], [10.9, 4.6], [10.4, 5.9], [8.6, 6.1], [7.7, 6.6], [8.0, 7.6], [7.7, 8.4], [7.9, 9.3], [7.4, 10.4], [7.6, 11.4], [6.4, 12.6], [3.6, 12.9], [0.8, 11.6], [-2.6, 9.2], [-6.0, 8.4], [-8.9, 5.6], [-10.1, 0.4], [-9.6, -5.6], [-6.6, -10.4]];
const PHEAD_D = curveD(PHEAD, true);
export const HeadProfile: React.FC<{f: Face}> = ({f}) => {
  const id = useId().replace(/:/g, ''); const px = usePx(); const o = clamp(f.open), s = f.smile;
  return (
    <g transform={`rotate(${f.tilt}) translate(0 ${-f.chin})`}>
      <clipPath id={`${id}p`}><path d={PHEAD_D} /></clipPath>
      <Shape d={PHEAD_D} fill={C.skin} w={7} />
      <g clipPath={`url(#${id}p)`}>
        <path d="M-11 -6 C-7 -3 -5 4 -3 9.6 L-11 9.6Z" fill={C.skinS} />
        <path d="M0 9 C3 11.6 6 12.6 8 12 L8 14 L-2 14Z" fill={C.skinS} />
        <Hatch clip={`${id}p`} x0={-11} y0={-6} x1={-5} y1={10} gap={7} o={0.3} />
        {PSTUB.map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={0.035 + r * 0.035} fill={r > 0.7 ? '#9A948C' : '#4B3A33'} opacity={0.42} />)}
        <ellipse cx={5.2} cy={3.6} rx={1.8} ry={1.1} fill={C.blush} opacity={0.35} />
      </g>
      {/* ear */}
      <Shape d="M-3.6 -1.6 C-1.4 -2.8 -0.6 0.4 -1.0 2.6 C-1.3 4.4 -2.4 5.0 -3.4 4.4 C-4.2 2.6 -4.4 0 -3.6 -1.6Z" fill={C.skin} w={5} />
      <Line pts={[[-2.6, -0.6], [-1.8, 0.8], [-2.2, 2.6]]} w={1.8} o={0.7} />
      {/* hair */}
      <g transform={`translate(0 ${-f.hair})`}>
        <Shape d="M-10.0 -3.6 C-10.4 -9 -6.6 -13.2 -1.4 -13.1 C1.6 -13.0 3.6 -12.4 4.4 -11.2 C2.6 -10.9 0.6 -10.6 -1.2 -9.8 C-3.0 -8.6 -3.6 -6.4 -4.6 -4.0 C-6.4 -4.4 -8.4 -4.2 -10.0 -3.6Z" fill={C.hair} w={6} />
        <Shape d="M-3.0 -4.4 C-1.8 -4.6 -1.0 -3.4 -1.0 -2.0 C-1.9 -2.3 -2.9 -2.1 -3.6 -1.6 C-4.2 -2.6 -3.9 -3.9 -3.0 -4.4Z" fill={C.grey} w={2.5} />
        {[-7.4, -5, -2.6, 0.2].map((x, i) => <Line key={i} pts={[[x - 1, -12.0], [x, -11.0], [x + 0.6, -9.6]]} w={1.3} o={0.5} />)}
      </g>
      {/* brow, eye */}
      <path d={taperD([[3.4, -2.9 - f.browR * 0.8], [5.4, -3.8 - f.browR * 0.8], [7.0, -3.4 - f.browR * 0.6]], [px(4), 1.15, px(5)])} fill={C.hairS} />
      <path d={`M4.4 -0.1 C5.0 -0.9 6.0 -0.9 6.6 -0.4 L6.4 0.6 C5.6 0.9 4.9 0.6 4.4 -0.1Z`} fill={C.ivory} />
      <ellipse cx={6.05 + f.gx * 0.2} cy={-0.05} rx={0.35} ry={0.6} fill="#7E6A3A" />
      <ellipse cx={6.15 + f.gx * 0.2} cy={-0.05} rx={0.16} ry={0.32} fill={C.ink} />
      <path d={`M4.2 -0.9 L7 -0.9 L7 ${lerp(-0.2, 0.55, f.lidR)} L4.2 ${lerp(-0.4, 0.4, f.lidR)}Z`} fill={C.skinS} />
      <path d={`M4.3 ${lerp(-0.3, 0.4, f.lidR)} Q5.6 ${lerp(-0.9, 0.5, f.lidR)} 6.8 ${lerp(-0.3, 0.55, f.lidR)}`} fill="none" stroke={C.ink} strokeWidth={px(3.4)} strokeLinecap="round" />
      <Line pts={[[4.4, -1.6], [5.6, -1.9], [6.6, -1.5]]} w={1.8} o={0.8} />
      <Line pts={[[4.8, 1.3], [5.8, 1.6], [6.6, 1.2]]} w={1.4} o={0.5} />
      {/* nostril, nasolabial crease, mouth */}
      <path d={taperD([[8.6, 4.6], [9.0, 5.4], [8.4, 5.9]], [px(2), px(4), px(2)])} fill={C.ink} />
      <Line pts={[[8.0, 5.0], [7.0, 6.8 - s * 0.4], [6.6, 8.6 - s * 0.6]]} w={2.2} o={0.6} />
      <path d={`M7.75 ${8.2 + o * 0.2} Q6.6 ${8.3 + o * 0.4 - s * 0.2} ${5.8} ${8.0 - s * 0.7}`} fill="none" stroke={C.ink} strokeWidth={px(3.6)} strokeLinecap="round" />
      {o > 0.1 && <path d={`M7.75 8.1 Q7.2 ${8.4 + o * 1.0} 6.3 ${8.3 + o * 0.6}`} fill="#4A1C22" stroke={C.ink} strokeWidth={px(2.4)} />}
      <Line pts={[[5.6, 9.6 + o * 0.6], [6.8, 9.8 + o * 0.6], [7.6, 9.6 + o * 0.6]]} w={1.6} o={0.4} />
      {f.sweat > 0 && <path d="M2.6 -6.6 q0.5 0.9 0 1.25 q-0.5 -0.35 0 -1.25Z" fill="#BFE0E6" stroke={C.ink} strokeWidth={px(1.6)} opacity={f.sweat} />}
    </g>
  );
};

export const SeatedProfile: React.FC<{f: Face; p: Pose}> = ({f, p}) => {
  const id = useId().replace(/:/g, ''); const px = usePx();
  const thigh = 'M-10 -62 C-6 -66 20 -64 44 -61 C49 -60 50 -50 45 -46 C30 -45 0 -45 -11 -48 Z';
  const shin = `M36 -54 C37 -40 37 -24 36 -8 L46 -8 C47 -24 48 -40 48 -52 Z`;
  return (
    <g>
      <ellipse cx={20} cy={0} rx={36} ry={2.6} fill="#000" opacity={0.22} />
      <Shape d={shin} fill={C.trouser} w={6} />
      <path d="M36 -54 C37 -40 37 -24 36 -8 L40 -8 C40 -24 40 -40 40 -54Z" fill={C.trouserS} />
      <g transform={`translate(0 ${-p.heel})`}>
        <Shape d="M34 -8.6 C33 -4 33 -0.4 35 0 L62 0 C64 -0.6 63.4 -3 60 -4.4 C55 -6 50 -7 47 -8.6 Z" fill={C.shoe} w={6} />
        <path d="M35 -1.2 L62 -1.2 L62 0 L35 0Z" fill={C.shoeS} />
        <ellipse cx={56} cy={-4.2} rx={2.2} ry={0.7} fill="#fff" opacity={0.35} />
      </g>
      <clipPath id={`${id}th`}><path d={thigh} /></clipPath>
      <Shape d={thigh} fill={C.trouser} w={6} />
      <g clipPath={`url(#${id}th)`}><rect x={-12} y={-50} width={64} height={6} fill={C.trouserS} /></g>
      <g transform={`translate(0 ${-55 + p.slump})`}>
        {/* neck leaning forward into a rounded back and a full chest */}
        <Shape d="M-4.6 -68 C-5.6 -63 -6.4 -59 -7.4 -55 L6.6 -55 C6.4 -59 6.2 -63 5.8 -66 Z" fill={C.skin} w={6} />
        <path d="M-4.6 -68 C-5.6 -63 -6.4 -59 -7.4 -55 L-1 -55 C-0.8 -60 0 -63 1 -64Z" fill={C.skinS} />
        <clipPath id={`${id}pt`}><path d="M-8 -57 C-13 -54 -14.6 -46 -14.2 -36 C-13.8 -24 -13 -10 -11.6 3 L15.6 3 C17.4 -6 18.6 -16 17.6 -26 C16.8 -36 14.8 -46 11 -53 C9 -56 6 -57.6 4 -58 Z" /></clipPath>
        <Shape d="M-8 -57 C-13 -54 -14.6 -46 -14.2 -36 C-13.8 -24 -13 -10 -11.6 3 L15.6 3 C17.4 -6 18.6 -16 17.6 -26 C16.8 -36 14.8 -46 11 -53 C9 -56 6 -57.6 4 -58 Z" fill={C.coat} w={7} />
        <g clipPath={`url(#${id}pt)`}>
          <path d="M-15 -50 C-10 -40 -9 -10 -8 4 L-16 4Z" fill={C.coatS} />
          <path d="M6 -58 C10 -48 13 -36 13.4 -24 C13.8 -12 13 -4 12.4 4 L20 4 L20 -58Z" fill={C.wine} />
          <path d="M6 -58 C10 -48 13 -36 13.4 -24 C13.8 -12 13 -4 12.4 4" fill="none" stroke={C.ink} strokeWidth={px(4)} />
          <path d="M3.6 -58.6 L7.8 -56.6 L9.4 -48 L6.6 -50 Z" fill={C.ivory} stroke={C.ink} strokeWidth={px(3)} />
          <path d="M1 -57 L9 -44 L11 -30" fill="none" stroke={C.ink} strokeWidth={px(4)} />
          <Hatch clip={`${id}pt`} x0={-15} y0={-58} x1={-6} y1={4} gap={9} o={0.3} />
        </g>
        {/* arm hangs from a sloping shoulder, forearm rests on the thigh */}
        <Limb pts={[[0.5, -49], [1.5, -36], [3, -22]]} w={[9.8]} fill={C.coat} shade={C.coatS} id={`${id}pa`} />
        <Limb pts={[[3, -22], [15, -14], p.arms === 'folded' ? [12, -28] : [27, -7]]} w={[8.4]} fill={C.coat} shade={C.coatS} id={`${id}pf`} />
        {p.arms !== 'folded' && <ellipse cx={27.6} cy={-6.6} rx={1.2} ry={3.2} transform="rotate(-50 27.6 -6.6)" fill={C.ivory} stroke={C.ink} strokeWidth={px(3)} />}
        <g transform="translate(0.5 -74)"><HeadProfile f={f} /></g>
        {p.arms !== 'folded' && <Hand x={30} y={-5.4} rot={-78} />}
      </g>
    </g>
  );
};
