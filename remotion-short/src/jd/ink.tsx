// Shared drawing kit for the Jewel Director episodes: palette, px-per-cm context, tapered ink strokes, hatching.
import React, {createContext, useContext} from 'react';

export const C = {
  plaster: '#E5D6B7', plasterS: '#CDB993', teal: '#547573', tealS: '#3F5B5A', tealL: '#6B8D8A', walnut: '#79503A', walnutS: '#5A3828',
  wine: '#822B38', wineS: '#5E1C27', ink: '#241F28', gold: '#E7AF43', goldS: '#B9802A', ivory: '#F3EAD6', ivoryS: '#D9CDB3',
  skin: '#E8B48F', skinS: '#C98C6C', skinD: '#A96B53', blush: '#DE987D', coat: '#3E3D45', coatS: '#2C2B33', coatL: '#55545E',
  trouser: '#3A3940', trouserS: '#29282F', shoe: '#6B4029', shoeS: '#4A2B1B', hair: '#5A3F2E', hairS: '#3E2B20', grey: '#A9A39B', greyS: '#7F7973',
  knit: '#26232A', knitL: '#3B3740', red: '#C8363B', cream: '#F1E6CC', creamS: '#DCCDAA', night: '#22304A', nightL: '#33476A',
  sleeve: '#3D5872', sleeveS: '#2C4157', handSkin: '#C98F6B', handSkinS: '#A5704F', velvet: '#2D3E6E', emerald: '#2E9E6B', ruby: '#C42A45',
};

// px per world cm, set by the camera; used so line weights stay in screen pixels at any zoom
export const KCtx = createContext(10);
export const useK = () => useContext(KCtx);
export const usePx = () => { const k = useK(); return (px: number) => px / k; };

type Pt = [number, number];
// Catmull-Rom through points, sampled
export const spline = (pts: Pt[], n = 10): Pt[] => {
  if (pts.length < 3) return pts;
  const out: Pt[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let s = 0; s < n; s++) {
      const t = s / n, t2 = t * t, t3 = t2 * t;
      out.push([0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
        0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)]);
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
};
const f = (n: number) => n.toFixed(3);
// a filled stroke that is thick in the middle and thin at both ends (or follows a width list)
export const taperD = (pts: Pt[], w: number | number[], ends = 0.15): string => {
  const s = spline(pts, 8); const L: Pt[] = [], R: Pt[] = [];
  for (let i = 0; i < s.length; i++) {
    const a = s[Math.max(0, i - 1)], b = s[Math.min(s.length - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1]; const m = Math.hypot(dx, dy) || 1; dx /= m; dy /= m;
    const u = i / (s.length - 1);
    let ww: number;
    if (Array.isArray(w)) { const p = u * (w.length - 1), k = Math.floor(p), r = p - k; ww = w[k] * (1 - r) + (w[Math.min(w.length - 1, k + 1)] ?? w[k]) * r; }
    else ww = ends <= 0 ? w : w * Math.min(1, (0.12 + Math.sin(Math.PI * u)) / Math.sin(Math.PI * Math.min(0.5, ends)));
    ww = Math.max(ww, 0) / 2;
    L.push([s[i][0] - dy * ww, s[i][1] + dx * ww]); R.push([s[i][0] + dy * ww, s[i][1] - dx * ww]);
  }
  return 'M' + L.map((p) => f(p[0]) + ' ' + f(p[1])).join('L') + 'L' + R.reverse().map((p) => f(p[0]) + ' ' + f(p[1])).join('L') + 'Z';
};
// smooth closed/open path through points
export const curveD = (pts: Pt[], close = false): string => {
  const s = spline(close ? [...pts, pts[0], pts[1]] : pts, 8);
  const ss = close ? s.slice(8, s.length - 8 + 1) : s;
  return 'M' + ss.map((p) => f(p[0]) + ' ' + f(p[1])).join('L') + (close ? 'Z' : '');
};
export const mirrorD = (pts: Pt[]): Pt[] => [...pts, ...pts.slice(0, -1).reverse().map(([x, y]) => [-x, y] as Pt)];

// Tapered ink stroke in screen px
export const Line: React.FC<{pts: Pt[]; w?: number; c?: string; o?: number; ends?: number}> = ({pts, w = 3, c = C.ink, o = 1, ends}) => {
  const px = usePx();
  return <path d={taperD(pts, px(w), ends)} fill={c} opacity={o} />;
};
// Filled shape with a solid ink outline in screen px
export const Shape: React.FC<{d: string; fill: string; w?: number; c?: string; o?: number; clip?: string; filter?: string}> = ({d, fill, w = 6, c = C.ink, o = 1, clip, filter}) => {
  const px = usePx();
  return <path d={d} fill={fill} stroke={w > 0 ? c : 'none'} strokeWidth={px(w)} strokeLinejoin="round" strokeLinecap="round" opacity={o} clipPath={clip} filter={filter} />;
};
// Diagonal hatching inside a clip path (light from upper right, so hatching runs down-left)
export const Hatch: React.FC<{clip: string; x0: number; y0: number; x1: number; y1: number; gap?: number; w?: number; o?: number; ang?: number; c?: string}> = ({clip, x0, y0, x1, y1, gap = 9, w = 1.4, o = 0.5, ang = 0.85, c = C.ink}) => {
  const px = usePx(); const g = px(gap); const lines: string[] = [];
  const h = y1 - y0;
  for (let x = x0 - h * ang; x < x1; x += g) lines.push(`M${f(x)} ${f(y1)}L${f(x + h * ang)} ${f(y0)}`);
  return <path d={lines.join('')} stroke={c} strokeWidth={px(w)} opacity={o} clipPath={`url(#${clip})`} fill="none" />;
};
// deterministic RNG
export const rng = (seed: number) => () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const ease = (t: number) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const eOut = (t: number) => { t = clamp(t); return 1 - Math.pow(1 - t, 3); };
export const ramp = (t: number, a: number, b: number) => ease((t - a) / (b - a));

// Camera: world in cm, y = -height. Places world point (cx, cy) at screen (sx, sy) with k px/cm.
export const Cam: React.FC<{k: number; cx: number; cy: number; sx?: number; sy?: number; rot?: number; children: React.ReactNode}> = ({k, cx, cy, sx = 540, sy = 960, rot = 0, children}) => (
  <KCtx.Provider value={k}>
    <g transform={`translate(${sx} ${sy}) rotate(${rot}) scale(${k}) translate(${-cx} ${-cy})`}>{children}</g>
  </KCtx.Provider>
);
