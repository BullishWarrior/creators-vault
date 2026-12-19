import React from 'react';
import {useCanvasTex, V3} from '../det/util';

const M: React.FC<{p: V3; s: V3; c: string; r?: number; m?: number; e?: string; ei?: number; rot?: V3}> = ({p, s, c, r = 0.6, m = 0.1, e, ei = 1, rot}) => (
  <mesh position={p} rotation={rot}><boxGeometry args={s} /><meshStandardMaterial color={c} roughness={r} metalness={m} emissive={e ?? '#000'} emissiveIntensity={ei} /></mesh>
);
const Cyl: React.FC<{p: V3; r: number; l: number; c: string; rot?: V3; m?: number; rough?: number; seg?: number}> = ({p, r, l, c, rot = [0, 0, Math.PI / 2], m = 0.1, rough = 0.7, seg = 20}) => (
  <mesh position={p} rotation={rot}><cylinderGeometry args={[r, r, l, seg]} /><meshStandardMaterial color={c} roughness={rough} metalness={m} /></mesh>
);
const GLASS = '#1d2a38';

const Wheel: React.FC<{p: V3; r?: number; w?: number; side: 1 | -1}> = ({p, r = 0.52, w = 0.34, side}) => (
  <group position={p}>
    <Cyl p={[0, 0, 0]} r={r} l={w} c="#141416" rough={0.95} seg={28} />
    <Cyl p={[side * (w / 2 + 0.005), 0, 0]} r={r * 0.62} l={0.04} c="#9aa0a8" m={0.8} rough={0.35} seg={24} />
    <Cyl p={[side * (w / 2 + 0.03), 0, 0]} r={r * 0.22} l={0.06} c="#55595f" m={0.8} rough={0.4} />
    {Array.from({length: 8}, (_, i) => { const a = (i / 8) * Math.PI * 2; return <mesh key={i} position={[side * (w / 2 + 0.04), Math.cos(a) * r * 0.42, Math.sin(a) * r * 0.42]}><sphereGeometry args={[0.028, 6, 6]} /><meshStandardMaterial color="#c8ccd2" metalness={0.9} roughness={0.3} /></mesh>; })}
    <Cyl p={[0, 0, 0]} r={r * 1.02} l={w * 0.6} c="#0c0c0e" rough={1} seg={28} />
  </group>
);

const Label: React.FC<{text: string; w: number; h: number; p: V3; rot?: V3; bg: string; fg: string}> = ({text, w, h, p, rot, bg, fg}) => {
  const tex = useCanvasTex(512, Math.round(512 * h / w), (g) => { g.fillStyle = bg; g.fillRect(0, 0, 512, 512); g.fillStyle = fg; g.font = '900 90px Arial Black, Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 256, g.canvas.height / 2); });
  return <mesh position={p} rotation={rot}><planeGeometry args={[w, h]} /><meshBasicMaterial map={tex} /></mesh>;
};

/** Cab-over style box truck. Front faces +Z. Origin: ground centre. Length ~7.4, width 2.5 */
export const Truck: React.FC<{body?: string; cab?: string; label?: string; lights?: boolean}> = ({body = '#d9d4c6', cab = '#2f5a7a', label, lights = true}) => (
  <group>
    {/* chassis + underside */}
    <M p={[0, 0.72, 0.2]} s={[1.9, 0.28, 7.0]} c="#1a1b1e" r={0.9} />
    <Cyl p={[0, 0.7, 1.2]} r={0.18} l={0.9} c="#2a2c30" rot={[0, 0, Math.PI / 2]} />
    <Cyl p={[1.0, 0.8, 0.6]} r={0.22} l={1.4} c="#6a6e74" rot={[Math.PI / 2, 0, 0]} m={0.7} />
    {/* cargo box with ribs */}
    <M p={[0, 2.35, -0.8]} s={[2.5, 2.6, 4.9]} c={body} r={0.55} />
    <M p={[0, 3.67, -0.8]} s={[2.56, 0.07, 4.96]} c="#b8b3a4" />
    <M p={[0, 1.03, -0.8]} s={[2.56, 0.1, 4.96]} c="#8c8878" />
    {[-2.6, -1.8, -1.0, -0.2, 0.6, 1.0].slice(0, 5).map((z, i) => [-1, 1].map((sd) => <M key={`${i}${sd}`} p={[sd * 1.26, 2.35, z - 0.6]} s={[0.04, 2.5, 0.08]} c="#aaa595" />))}
    <M p={[0, 2.35, -3.28]} s={[2.4, 2.4, 0.06]} c="#c4bfb0" />
    {[-0.5, 0.5].map((x) => <M key={x} p={[x, 2.35, -3.33]} s={[0.04, 2.3, 0.04]} c="#555" m={0.8} />)}
    {[-0.9, 0.9].map((x) => <M key={`t${x}`} p={[x, 1.2, -3.34]} s={[0.35, 0.14, 0.04]} c="#a01616" e="#a01616" ei={lights ? 0.8 : 0} />)}
    {label && [-1, 1].map((sd) => <Label key={sd} text={label} w={2.3} h={0.7} p={[sd * 1.275, 2.5, -0.8]} rot={[0, sd * Math.PI / 2, 0]} bg="#a81c26" fg="#f2e6c8" />)}
    {/* cab lower */}
    <M p={[0, 1.45, 3.15]} s={[2.4, 1.3, 1.9]} c={cab} r={0.4} m={0.25} />
    {/* cab upper w/ sloped windscreen */}
    <M p={[0, 2.45, 2.75]} s={[2.36, 0.95, 1.2]} c={cab} r={0.4} m={0.25} />
    <mesh position={[0, 2.45, 3.4]} rotation={[-0.28, 0, 0]}><boxGeometry args={[2.1, 0.8, 0.05]} /><meshStandardMaterial color={GLASS} roughness={0.08} metalness={0.7} /></mesh>
    {[-1, 1].map((sd) => <M key={sd} p={[sd * 1.185, 2.5, 2.9]} s={[0.04, 0.6, 0.85]} c={GLASS} r={0.08} m={0.7} />)}
    <M p={[0, 3.0, 2.75]} s={[2.3, 0.07, 1.25]} c="#e8e4d8" />
    {/* cab front: grille, bumper, headlights */}
    <M p={[0, 1.4, 4.12]} s={[1.7, 0.75, 0.06]} c="#141516" r={0.5} />
    {[0, 1, 2, 3, 4].map((i) => <M key={i} p={[0, 1.15 + i * 0.14, 4.16]} s={[1.6, 0.04, 0.03]} c="#b9bec6" m={0.9} r={0.3} />)}
    <M p={[0, 0.9, 4.18]} s={[2.5, 0.26, 0.28]} c="#c8ccd2" m={0.85} r={0.3} />
    {[-1, 1].map((sd) => (
      <group key={sd}>
        <M p={[sd * 0.98, 1.55, 4.12]} s={[0.34, 0.26, 0.06]} c="#fff7da" e="#fff3c4" ei={lights ? 2.5 : 0.2} />
        <M p={[sd * 0.98, 1.55, 4.1]} s={[0.4, 0.32, 0.04]} c="#9ea3ab" m={0.9} />
        <M p={[sd * 1.34, 2.15, 3.9]} s={[0.08, 0.5, 0.22]} c="#111" />
        <M p={[sd * 1.42, 2.45, 3.82]} s={[0.04, 0.5, 0.18]} c="#1c1c1f" />
        <M p={[sd * 1.23, 0.7, 4.0]} s={[0.06, 0.4, 0.2]} c="#0f0f10" />
      </group>
    ))}
    <M p={[0, 1.9, 4.0]} s={[2.0, 0.06, 0.4]} c={cab} />
    <Label text="ROM" w={0.5} h={0.18} p={[0, 0.9, 4.335]} bg="#e8e8e8" fg="#111" />
    {/* exhaust stack, fuel tank, steps */}
    <Cyl p={[-1.28, 2.5, 2.2]} r={0.07} l={1.9} c="#8a8e94" rot={[0, 0, 0]} m={0.9} rough={0.3} seg={10} />
    <Cyl p={[1.15, 0.78, 1.5]} r={0.26} l={1.1} c="#a8acb2" rot={[Math.PI / 2, 0, 0]} m={0.85} rough={0.35} />
    {/* wheels: front single, rear dual */}
    {[-1, 1].map((sd) => (
      <group key={sd}>
        <Wheel p={[sd * 1.13, 0.52, 3.15]} side={sd as 1 | -1} />
        <Wheel p={[sd * 1.13, 0.52, -1.5]} side={sd as 1 | -1} />
        <Wheel p={[sd * 1.13 + sd * 0.0, 0.52, -2.35]} side={sd as 1 | -1} />
        <M p={[sd * 1.2, 0.95, 3.15]} s={[0.12, 0.06, 1.15]} c={cab} />
        <M p={[sd * 1.15, 0.2, -3.1]} s={[0.04, 0.5, 0.4]} c="#0f0f10" />
      </group>
    ))}
  </group>
);

/** Long-distance coach, front faces +Z. Origin ground centre. ~9 long */
export const Bus: React.FC<{body?: string; stripe?: string}> = ({body = '#b0a880', stripe = '#8a2230'}) => (
  <group>
    <M p={[0, 0.85, 0]} s={[2.5, 0.3, 9.0]} c="#1a1b1e" r={0.9} />
    <M p={[0, 1.85, 0]} s={[2.5, 1.9, 9.0]} c={body} r={0.5} m={0.2} />
    <M p={[0, 3.2, 0]} s={[2.4, 0.9, 8.9]} c={body} r={0.5} m={0.2} />
    <M p={[0, 3.68, 0]} s={[2.1, 0.12, 8.7]} c="#d8d4c4" />
    <M p={[0, 1.55, 0]} s={[2.54, 0.18, 9.02]} c={stripe} />
    {[-1, 1].map((sd) => (
      <group key={sd}>
        {Array.from({length: 7}, (_, i) => <M key={i} p={[sd * 1.215, 3.0, -3.6 + i * 1.2]} s={[0.05, 0.75, 1.0]} c={GLASS} r={0.08} m={0.7} />)}
        {Array.from({length: 3}, (_, i) => <M key={`l${i}`} p={[sd * 1.26, 1.95, -2.0 + i * 2.4]} s={[0.03, 0.5, 0.9]} c="#8a8570" />)}
        <M p={[sd * 1.26, 2.0, 3.3]} s={[0.06, 1.7, 0.9]} c="#5a5648" />
        <M p={[sd * 1.6, 3.0, 4.35]} s={[0.05, 0.6, 0.2]} c="#111" />
      </group>
    ))}
    <mesh position={[0, 2.85, 4.5]} rotation={[-0.12, 0, 0]}><boxGeometry args={[2.3, 1.25, 0.06]} /><meshStandardMaterial color={GLASS} roughness={0.08} metalness={0.7} /></mesh>
    <M p={[0, 1.1, 4.52]} s={[2.5, 0.34, 0.12]} c="#c8ccd2" m={0.85} r={0.3} />
    {[-1, 1].map((sd) => <M key={sd} p={[sd * 0.85, 1.55, 4.52]} s={[0.4, 0.22, 0.06]} c="#fff7da" e="#fff3c4" ei={2} />)}
    <Label text="TURISM" w={1.4} h={0.3} p={[0, 3.62, 4.53]} bg="#222" fg="#f2d36b" />
    {[-1, 1].map((sd) => (
      <group key={`w${sd}`}>
        <Wheel p={[sd * 1.2, 0.55, 3.1]} r={0.55} w={0.4} side={sd as 1 | -1} />
        <Wheel p={[sd * 1.2, 0.55, -2.6]} r={0.55} w={0.4} side={sd as 1 | -1} />
        <Wheel p={[sd * 1.2, 0.55, -3.5]} r={0.55} w={0.4} side={sd as 1 | -1} />
      </group>
    ))}
    <M p={[0, 1.4, -4.52]} s={[2.0, 0.5, 0.06]} c="#111" />
  </group>
);
