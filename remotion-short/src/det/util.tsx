import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';

export type V3 = [number, number, number];
export const smooth = (x: number) => x * x * x * (x * (x * 6 - 15) + 10);
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const ramp = (t: number, a: number, b: number) => smooth(clamp01((t - a) / (b - a)));

// time-keyed smooth interpolation of number arrays
export function key<T extends number[]>(t: number, keys: [number, T][]): T {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, va] = keys[i];
    const [b, vb] = keys[i + 1];
    if (t <= b) {
      const k = smooth((t - a) / (b - a));
      return va.map((v, j) => v + (vb[j] - v) * k) as T;
    }
  }
  return keys[keys.length - 1][1];
}

// head bob tied to footstep timing: [start, end, stepInterval, amplitude]
export const bob = (t: number, segs: [number, number, number, number][]) => {
  let y = 0, x = 0;
  for (const [a, b, step, amp] of segs) {
    if (t < a || t > b) continue;
    const fade = Math.min(1, (t - a) / 0.25, (b - t) / 0.25);
    const ph = ((t - a) / step) * Math.PI;
    y += -Math.abs(Math.sin(ph)) * amp * fade;
    x += Math.sin(ph) * amp * 0.5 * fade;
  }
  return [x, y] as const;
};

export const CamRig: React.FC<{t: number; pos: V3; look: V3; fov?: number; roll?: number; children?: React.ReactNode}> = ({t, pos, look, fov = 70, roll = 0, children}) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const sway = Math.sin(t * 0.9) * 0.012;
  camera.position.set(pos[0], pos[1], pos[2]);
  camera.up.set(0, 1, 0);
  camera.lookAt(look[0] + sway, look[1] + Math.sin(t * 0.7) * 0.01, look[2]);
  camera.rotateZ(roll + Math.sin(t * 0.6) * 0.004);
  camera.fov = fov; camera.near = 0.03; camera.far = 400;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  return <primitive object={camera}>{children}</primitive>;
};

export const useCanvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number]) =>
  useMemo(() => {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    draw(c.getContext('2d')!);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    if (repeat) { tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(repeat[0], repeat[1]); }
    return tex;
  }, []); // eslint-disable-line

export const NameTag: React.FC<{text: string; y: number; opacity?: number; color?: string}> = ({text, y, opacity = 1, color = '#1fa88a'}) => {
  const tex = useCanvasTex(320, 96, (g) => {
    g.font = '900 46px Inter, sans-serif';
    const w = Math.min(310, g.measureText(text).width + 60);
    g.fillStyle = color; g.beginPath(); g.roundRect((320 - w) / 2, 10, w, 76, 38); g.fill();
    g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 160, 50);
  });
  if (opacity <= 0.01) return null;
  return (
    <sprite position={[0, y, 0]} scale={[0.9, 0.27, 1]} renderOrder={10}>
      <spriteMaterial map={tex} depthTest={false} transparent opacity={opacity} />
    </sprite>
  );
};

export const SHADOW = {'shadow-mapSize': [2048, 2048], 'shadow-bias': -0.0004, 'shadow-normalBias': 0.03} as const;

// Insert new beats into an existing keyframed timeline.
// ins: [oldTime, duration][] (sorted). remap(newT) -> {o: old time (frozen during an insert), i: insert index or -1, u: time inside insert}
export type Ins = [number, number][];
export const remap = (t: number, ins: Ins) => {
  let off = 0;
  for (let i = 0; i < ins.length; i++) {
    const [at, d] = ins[i];
    if (t < at + off) return {o: t - off, i: -1, u: 0};
    if (t < at + off + d) return {o: at, i, u: t - at - off};
    off += d;
  }
  return {o: t - off, i: -1, u: 0};
};
// old time -> new time (events at or after an insert point move past it)
export const fwd = (o: number, ins: Ins) => o + ins.reduce((s, [at, d]) => (o >= at ? s + d : s), 0);
// new-time start of insert i
export const insStart = (i: number, ins: Ins) => ins[i][0] + ins.slice(0, i).reduce((s, [, d]) => s + d, 0);
