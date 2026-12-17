import React from 'react';
import {RoundedBox} from '@react-three/drei';
import {CamRig, key, ramp, bob, useCanvasTex, V3, remap, Ins} from './util';
import {Person, CAST} from './Person';
import {Hand, HandP, DOWN} from './Hands';
import {ClassroomSet, CorridorSet, ClosetSet, YardSet, ScreenMode} from './sets';

// ---------- shared poses ----------
const REST: HandP = [0.13, -0.31, -0.58, 0.1, 0.3, 0.15, 0.45];
const PRESS: HandP = [0.13, -0.34, -0.55, 0.0, 0.25, 0.05, 0.05];
const SNEAK: HandP = [0.14, -0.28, -0.56, 0.35, 0.2, 0.3, 0.55];
const REACH: HandP = [0.07, -0.2, -0.6, 0.15, -0.3, -0.9, 0.85];
const PULL: HandP = [0.11, -0.22, -0.48, 0.15, -0.3, -0.9, 0.9];
const HIDE: HandP = [0.12, -0.27, -0.5, 0.55, 0.25, 0.5, 0.25];
const SHOCK: HandP = [0.13, -0.2, -0.55, -1.1, 0.25, 0.1, 0.05];
const TYPE: HandP = [0.11, -0.36, -0.55, 0.15, 0.3, 0.1, 0.35];
const HOLD: HandP = [0.07, -0.27, -0.47, -0.2, 0.2, 0.4, 0.75];
const SEAT: V3 = [0, 1.15, 3.1];
const T_FACE: V3 = [2.2, 1.3, -5.0];
const talk = (t: number, on: number) => on * (0.35 + 0.65 * Math.abs(Math.sin(t * 13) * Math.sin(t * 5.3)));
const walkL = (t: number, t0: number, step: number): HandP => {
  const s = Math.sin(((t - t0) / step) * Math.PI);
  return [0.17, -0.36 + s * 0.03, -0.55 - s * 0.04, 0.35, 0.1, 0.4, 0.6];
};
const walkR = (t: number, t0: number, step: number): HandP => {
  const s = -Math.sin(((t - t0) / step) * Math.PI);
  return [0.17, -0.36 + s * 0.03, -0.55 - s * 0.04, 0.35, 0.1, 0.4, 0.6];
};
const run = (t: number, side: 1 | -1): HandP => {
  const ph = (t / 0.3) * Math.PI * side;
  return [0.21, -0.45 + Math.sin(ph) * 0.07, -0.56 + Math.sin(ph) * 0.05, 0.95, 0.15, 0.6, 0.95];
};

const Rig: React.FC<{t: number; pos: V3; look: V3; fov: number; b?: readonly [number, number]; L: HandP; R: HandP; roll?: number; children?: React.ReactNode}> = ({t, pos, look, fov, b = [0, 0], L, R, roll = 0, children}) => (
  <CamRig t={t} pos={[pos[0] + b[0], pos[1] + b[1], pos[2]]} look={look} fov={fov} roll={roll + b[0] * 0.6}>
    <Hand side={-1} p={L} />
    <Hand side={1} p={R} />
    {children}
  </CamRig>
);

const Slip: React.FC<{pos: V3; rot: V3; s?: number}> = ({pos, rot, s = 1}) => {
  const tex = useCanvasTex(400, 280, (g) => {
    g.fillStyle = '#ffd6e0'; g.fillRect(0, 0, 400, 280);
    g.fillStyle = '#7a1a2a'; g.font = '900 34px Inter'; g.fillText('DETENTION NOTICE', 30, 52);
    g.fillStyle = '#333'; g.font = '600 22px Inter'; g.fillText('Offence: smashing the', 30, 104); g.fillText('school trophy case.', 30, 134);
    g.fillText('Time: 3:00 - 5:00 pm', 30, 176); g.font = 'italic 600 22px "DejaVu Serif"'; g.fillText('- The Principal', 30, 226);
    g.save(); g.translate(290, 200); g.rotate(-0.3); g.strokeStyle = '#d0202a'; g.lineWidth = 6; g.strokeRect(-80, -32, 160, 64);
    g.fillStyle = '#d0202a'; g.font = '900 40px Inter'; g.textAlign = 'center'; g.fillText('GUILTY', 0, 14); g.restore();
  });
  return <mesh position={pos} rotation={rot} scale={s}><planeGeometry args={[0.3, 0.21]} /><meshStandardMaterial map={tex} roughness={0.9} /></mesh>;
};

const Note: React.FC<{pos: V3; rot: V3}> = ({pos, rot}) => {
  const tex = useCanvasTex(400, 300, (g) => {
    g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, 400, 300); g.strokeStyle = '#9ac0e8'; g.lineWidth = 2;
    for (let y = 50; y < 300; y += 38) { g.beginPath(); g.moveTo(0, y); g.lineTo(400, y); g.stroke(); }
    g.strokeStyle = '#e8a0a0'; g.beginPath(); g.moveTo(40, 0); g.lineTo(40, 300); g.stroke();
    g.fillStyle = '#1a2a6a'; g.font = 'italic 700 34px "DejaVu Serif"'; g.fillText('CCTV room ->', 56, 80); g.fillText('end of the hall.', 56, 118);
    g.fillStyle = '#b01818'; g.fillText('Go when he', 56, 186); g.fillText('SNORES.', 56, 224); g.fillStyle = '#1a2a6a'; g.fillText('- D', 290, 270);
  });
  return <mesh position={pos} rotation={rot}><planeGeometry args={[0.28, 0.21]} /><meshStandardMaterial map={tex} roughness={0.95} /></mesh>;
};

const Bucket: React.FC<{x: number; z: number}> = ({x, z}) => (
  <group position={[x, 0, z]}>
    <RoundedBox args={[0.5, 0.42, 0.42]} radius={0.06} position={[0, 0.3, 0]} castShadow><meshStandardMaterial color="#f2c230" roughness={0.5} /></RoundedBox>
    <mesh position={[0, 0.5, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[0.4, 0.32]} /><meshStandardMaterial color="#6a8a9a" roughness={0.1} /></mesh>
  </group>
);
const Mop = <group position={[-0.1, 0.25, 0.45]} rotation={[0.25, 0, 0]}>
  <mesh position={[0, 0.3, 0]}><cylinderGeometry args={[0.02, 0.02, 1.5, 8]} /><meshStandardMaterial color="#c8a060" /></mesh>
  <mesh position={[0, -0.48, 0.05]}><sphereGeometry args={[0.13, 10, 8]} /><meshStandardMaterial color="#e8e0d0" roughness={1} /></mesh>
</group>;

// ---------- characters in the classroom ----------
const Grimes: React.FC<{t: number; eye: number; tag?: number; stir?: number; mumble?: number}> = ({t, eye, tag = 0, stir = 0, mumble = 0}) => (
  <Person look={CAST.grimes} pos={[2.2, 0, -5.15]} tag="MR. GRIMES" tagOpacity={tag}
    pose={{sit: true, headX: 0.55 - eye * 0.25 - stir * 0.38 + Math.sin(t * 1.6) * 0.03 * (1 - eye), headY: stir * 0.12 * Math.sin(t * 2.1), eyeL: 0.06 + stir * 0.3, eyeR: 0.06 + eye * 0.94 + stir * 0.25,
      brow: eye * 0.6 - stir * 0.5, smile: -0.2 - stir * 0.3, lean: 0.12 - stir * 0.08, talk: talk(t, mumble) * 0.6,
      armL: [-1.1, 0.25, 0.1, -0.9], armR: [-1.1, 0.25, 0.1, -0.9]}} />
);

// principal: arms folded across the chest
const FOLD_L: [number, number, number, number] = [-0.3, -1.05, 0.05, -1.75];
const FOLD_R: [number, number, number, number] = [-0.22, -1.0, 0.05, -1.95];
const BRACE: HandP = [0.17, -0.3, -0.5, -0.5, 0.45, 0.25, 0.15];

// ================= COLD OPEN (shared hook) =================
// 0-2.45 sprint to the gate, 2.0-2.6 principal steps in, 2.6-3.3 skid + fall, 3.3-5.4 low angle "Going somewhere?"
export const COLD_LEN = 5.4;
export const coldOpen = (t: number) => {
  const pos = key<V3>(t, [[0, [0, 1.6, -13.5]], [2.45, [0, 1.6, -26.4]], [2.85, [0.02, 1.45, -27.15]], [3.25, [0.06, 0.72, -26.9]], [3.45, [0.06, 0.66, -26.95]], [5.4, [0.06, 0.64, -27.2]]]);
  const look = key<V3>(t, [[0, [0, 1.35, -40]], [2.0, [0, 1.45, -40]], [2.6, [0.25, 1.8, -30.3]], [3.0, [0.3, 1.2, -30.3]], [3.4, [0.25, 1.78, -30.3]], [5.4, [0.25, 1.82, -30.3]]]);
  const [fov, roll] = key<[number, number]>(t, [[0, [80, 0]], [2.4, [76, 0]], [2.75, [60, 0.04]], [3.05, [56, -0.2]], [3.4, [50, 0.07]], [3.8, [52, -0.03]], [5.4, [44, 0]]]);
  const b = bob(t, [[0, 2.5, 0.29, 0.075]]);
  const land = t > 3.22 && t < 3.6 ? Math.sin((t - 3.22) * 55) * 0.03 * (1 - (t - 3.22) / 0.38) : 0;
  const L = key<HandP>(t, [[0, run(t, 1)], [2.4, run(t, 1)], [2.65, BRACE], [3.1, BRACE], [3.35, DOWN]]);
  const R = key<HandP>(t, [[0, run(t, -1)], [2.4, run(t, -1)], [2.65, BRACE], [3.1, BRACE], [3.35, DOWN]]);
  const step = ramp(t, 2.0, 2.6);
  const lean = ramp(t, 3.4, 4.0);
  return (
    <YardSet t={t}>
      <Person look={CAST.principal} pos={[2.6 - step * 2.35, 0, -30.05]} rotY={-step * 0.12} tag="PRINCIPAL" tagOpacity={ramp(t, 3.5, 3.9)}
        pose={{walk: step * Math.PI * 2, walkAmt: step > 0 && step < 1 ? 1 : 0, lean: lean * 0.12, headX: 0.05 + lean * 0.28, brow: -0.9, smile: -0.55,
          talk: talk(t, t > 3.55 && t < 4.6 ? 1 : 0), eyeL: 0.8, eyeR: 0.8, armL: FOLD_L, armR: FOLD_R}} />
      <Rig t={t} pos={[pos[0] + b[0], pos[1] + land, pos[2]]} look={look} fov={fov} b={[0, b[1]]} roll={roll} L={L} R={R} />
    </YardSet>
  );
};

// ================= EPISODE 1 — THE NAP =================
export const S1 = COLD_LEN + 2.6 + 1.2; // story start (after the hook, freeze card and "one hour earlier")
// [old story time, duration]: 0 = Dev's note + Grimes stirs, 1 = floorboard creak
export const EP1_INS: Ins = [[20.6, 21], [38.6, 9]];
const DEV_V: V3 = [2.6, 1.15, 3.1];
export const ep1Class = (t: number) => {
  const {o: c, i: ins, u} = remap(t - S1, EP1_INS);
  const a = ins === 0, b = ins === 1;
  let pos = key<V3>(c, [[0, SEAT], [34.0, SEAT], [35.4, [0.05, 1.62, 3.05]], [36.6, [1.3, 1.6, 2.5]], [39.0, [1.3, 1.58, 0.2]],
    [42.8, [1.45, 1.56, -2.3]], [43.3, [1.47, 1.42, -2.35]], [44.6, [1.5, 1.55, -2.5]], [45.4, [1.55, 1.52, -2.75]]]);
  let look = key<V3>(c, [[0, [-3.2, 2.6, -6]], [3.2, [-3.2, 2.55, -6]], [4.4, [2.2, 1.05, -5.1]], [7.6, [2.1, 1.0, -5.1]],
    [8.6, [0, 0.7, 1.9]], [12.2, [0, 0.75, 1.8]], [13.0, [2.6, 1.2, 3.1]], [20.6, [2.6, 1.15, 3.1]], [21.6, [-3.2, 2.6, -6]], [24.6, [-3.2, 2.55, -6]],
    [25.8, [-2.6, 1.05, -0.85]], [32.2, [-2.6, 1.1, -0.85]], [33.0, [0, 0.72, 1.8]], [34.2, [0, 0.8, 1.6]], [35.4, [0.6, 1.3, 0]],
    [38, [1.4, 1.3, -4]], [42.6, [2.2, 1.0, -5]], [43.2, [1.5, 0, -2.9]], [43.9, [1.5, 0, -2.95]], [44.7, T_FACE]]);
  let [fov] = key<[number]>(c, [[0, [68]], [25.6, [68]], [26.6, [44]], [32.2, [44]], [33.0, [68]], [44.8, [68]], [45.6, [36]], [51, [30]]]);
  const bb = bob(c, [[35.6, 42.8, 0.62, 0.035]]);
  const slipUp = ramp(c, 9.3, 10.0) * (1 - ramp(c, 12.3, 12.8));
  let L = key<HandP>(c, [[0, REST], [32.8, REST], [33.3, PRESS], [34.0, PRESS], [34.8, DOWN], [35.6, DOWN], [36.4, SNEAK], [42.8, SNEAK], [43.3, DOWN]]);
  let R = key<HandP>(c, [[0, REST], [8.8, REST], [9.4, [0.08, -0.36, -0.6, 0.1, 0.2, 0.1, 0.8]], [10.0, [0.11, -0.12, -0.5, -0.2, 0.2, 0.4, 0.75]], [12.3, [0.11, -0.12, -0.5, -0.2, 0.2, 0.4, 0.75]], [12.9, REST], [32.8, REST],
    [33.3, PRESS], [34.0, PRESS], [34.8, DOWN], [35.6, DOWN], [36.4, SNEAK], [42.8, SNEAK], [43.3, DOWN]]);
  const kaiUp = ramp(c, 25.6, 26.8);
  const shush = ramp(c, 28.6, 29.1) * (1 - ramp(c, 32.2, 32.7));
  const devOn = ramp(c, 12.5, 13.1) * (1 - ramp(c, 20.8, 21.4));
  let devPoint = ramp(c, 16.9, 17.5) * (1 - ramp(c, 20.4, 21));
  let devTalk = (c > 12.8 && c < 16.6) || (c > 16.9 && c < 20.6) ? 1 : 0;
  let stir = 0, mumble = 0, dip = 0, noteUp = 0, ball: V3 | null = null;
  if (a) {
    // Dev flicks a note over, the paper wakes Grimes for a moment
    devTalk = u > 0.3 && u < 1.6 ? 1 : 0;
    devPoint = ramp(u, 1.3, 1.7) * (1 - ramp(u, 2.2, 2.8));
    const fly = ramp(u, 1.75, 2.45);
    if (u > 1.7 && u < 3.4) ball = [2.25 - fly * 2.1, 1.05 + Math.sin(fly * Math.PI) * 0.35 - fly * 0.27, 3.0 - fly * 0.45];
    noteUp = ramp(u, 3.4, 3.9) * (1 - ramp(u, 9.1, 9.6));
    look = key<V3>(u, [[0, DEV_V], [1.7, DEV_V], [2.3, [1.2, 0.9, 2.7]], [2.8, [0.15, 0.76, 2.2]], [3.6, [0, 0.75, 1.8]], [9.9, [0, 0.75, 1.8]], [10.5, T_FACE], [18.4, T_FACE], [19.8, DEV_V]]);
    [fov] = key<[number]>(u, [[0, [68]], [10.2, [68]], [11.6, [42]], [17.8, [42]], [19.0, [68]]]);
    R = key<HandP>(u, [[0, REST], [2.8, REST], [3.2, [0.06, -0.4, -0.58, 0.1, 0.2, 0.1, 0.8]], [3.5, [0.08, -0.36, -0.6, 0.1, 0.2, 0.1, 0.8]], [3.9, [0.11, -0.12, -0.5, -0.2, 0.2, 0.4, 0.75]], [9.1, [0.11, -0.12, -0.5, -0.2, 0.2, 0.4, 0.75]], [9.6, REST]]);
    stir = ramp(u, 10.7, 11.5) * (1 - ramp(u, 16.4, 17.4));
    mumble = u > 12.4 && u < 16.2 ? 1 : 0;
  }
  if (b) {
    // floorboard creak mid-sneak
    dip = Math.sin(Math.min(1, u / 0.4) * Math.PI) * -0.03;
    const back = look;
    look = key<V3>(u, [[0, back], [0.3, back], [1.1, T_FACE], [6.8, T_FACE], [8.2, back]]);
    [fov] = key<[number]>(u, [[0, [68]], [0.5, [68]], [2.5, [42]], [6.8, [42]], [8.2, [68]]]);
    stir = 0.18 * ramp(u, 1.0, 1.6) * (1 - ramp(u, 4.6, 5.2));
  }
  const ds = bb;
  return (
    <ClassroomSet t={a || b ? c + u : c}>
      <Grimes t={c + u} eye={ramp(c, 45.7, 46.0)} tag={ramp(c, 4.4, 4.8) * (1 - ramp(c, 7.6, 8))} stir={stir} mumble={mumble} />
      <Person look={CAST.dev} pos={[2.6, 0, 3.15]} rotY={Math.PI} tag="DEV" tagOpacity={ramp(c, 12.6, 13) * (1 - ramp(c, 16, 16.4))}
        pose={{sit: true, headY: 1.15 * devOn, brow: 0.5 * devOn, smile: a && u > 18 ? 0.9 : 0.3, talk: talk(c + u, devTalk),
          armL: [-0.5 - devPoint * 1.0, devPoint * 0.55, 0.1, -0.8 + devPoint * 0.7], armR: [-0.5, 0, 0.1, -0.8]}} />
      <Person look={CAST.kai} pos={[-2.6, 0, -0.85]} rotY={Math.PI - kaiUp * 2.4} tag="KAI" tagOpacity={ramp(c, 26.2, 26.6) * (1 - ramp(c, 28.4, 28.8))}
        pose={{sit: true, headX: 1.0 - kaiUp * 1.05, lean: 0.4 * (1 - kaiUp), eyeL: 0.06 + ramp(c, 26.2, 26.5) * 0.94, eyeR: 0.06 + ramp(c, 26.2, 26.5) * 0.94,
          smile: 0.2 + kaiUp * 0.5, brow: kaiUp * 0.4, talk: talk(c, c > 29.2 && c < 32.2 ? 1 : 0) * (1 - shush * 0.7),
          armL: [-1.4 + kaiUp * 0.9, 0.3, 0.2, -1.2 + kaiUp * 0.6], armR: [-1.4 + kaiUp * 0.9 - shush * 1.1, 0.3 + shush * 0.6, 0.2, -1.2 + kaiUp * 0.6 - shush * 1.1]}} />
      {slipUp < 0.02 && <Slip pos={[0.05, 0.775, 2.45]} rot={[-Math.PI / 2, 0, 0.15]} s={0.9} />}
      {ball && <mesh position={ball} rotation={[u * 9, u * 7, 0]} castShadow><icosahedronGeometry args={[0.04, 0]} /><meshStandardMaterial color="#fbf8ee" roughness={1} flatShading /></mesh>}
      <mesh position={[1.5, 0.012, -2.9]} rotation={[0, 0.5, Math.PI / 2]}><cylinderGeometry args={[0.008, 0.008, 0.09, 6]} /><meshStandardMaterial color="#f2c230" /></mesh>
      <mesh position={[1.55, 0.012, -2.86]} rotation={[0, -0.9, Math.PI / 2]}><cylinderGeometry args={[0.008, 0.008, 0.08, 6]} /><meshStandardMaterial color="#f2c230" /></mesh>
      <Rig t={c + u} pos={[pos[0], pos[1] + dip + (c > 34.2 && c < 34.9 ? Math.sin(c * 90) * 0.004 : 0), pos[2]]} look={look} fov={fov} b={ds} L={L} R={R}>
        {slipUp > 0.02 && <Slip pos={[0.0, -0.42 + slipUp * 0.44, -0.46]} rot={[0.25 - (1 - slipUp) * 0.8, 0, 0.04]} />}
        {noteUp > 0.02 && <Note pos={[0.0, -0.42 + noteUp * 0.44, -0.46]} rot={[0.25 - (1 - noteUp) * 0.8, 0, -0.05]} />}
      </Rig>
    </ClassroomSet>
  );
};

// ================= EPISODE 2 — THE HALLWAY =================
export const ep2Class = (t: number) => {
  const d = t - 2.5;
  const pos = key<V3>(d, [[0, [1.55, 1.52, -2.75]], [7.4, [1.55, 1.52, -2.75]], [8.0, [1.8, 1.58, -2.9]], [10.4, [3.95, 1.6, -3.0]], [13.2, [4.05, 1.6, -3.0]], [15, [6.2, 1.6, -3.1]]]);
  const look = key<V3>(d, [[0, T_FACE], [5.6, T_FACE], [7.2, [4.9, 1.2, -3.0]], [13.2, [5.5, 1.4, -3.0]], [15, [10, 1.5, -3.1]]]);
  const [fov] = key<[number]>(d, [[0, [30]], [4.4, [32]], [5.6, [68]]]);
  const b = bob(d, [[7.6, 10.4, 0.62, 0.03], [13.4, 15, 0.5, 0.04]]);
  const R = key<HandP>(d, [[0, DOWN], [9.6, DOWN], [10.4, REACH], [11.0, REACH], [12.8, PULL], [13.4, DOWN]]);
  return (
    <ClassroomSet t={51 + d} door={ramp(d, 11.2, 13.0) * 1.35}>
      <Grimes t={d} eye={1 - ramp(d, 3.2, 4.0)} />
      <Person look={CAST.dev} pos={[2.6, 0, 3.15]} rotY={Math.PI} pose={{sit: true, armL: [-0.5, 0, 0.1, -0.8], armR: [-0.5, 0, 0.1, -0.8]}} />
      <Person look={CAST.kai} pos={[-2.6, 0, -0.85]} rotY={Math.PI - 2.4} pose={{sit: true, headX: -0.05, smile: 0.7, brow: 0.4, armL: [-0.5, 0.3, 0.2, -0.6], armR: [-0.5, 0.3, 0.2, -0.6]}} />
      <Rig t={d} pos={pos} look={look} fov={fov} b={b} L={DOWN} R={R} />
    </ClassroomSet>
  );
};

const JANITOR_X = -1.0;
// [old hall time, duration]: 0 = CCTV camera tracks you, 1 = locker bangs open, 2 = CCTV door is locked
export const EP2_INS: Ins = [[14.4, 11], [20.0, 10], [24.3, 13]];
export const ep2Hall = (t: number) => {
  const {o: e, i: ins, u} = remap(t - 17.5, EP2_INS);
  let pos = key<V3>(e, [[0, [0, 1.6, 1.0]], [5.0, [-0.3, 1.6, -5.8]], [10, [-0.3, 1.6, -6.3]], [14.5, [-0.2, 1.6, -7.5]], [19.5, [-0.2, 1.6, -12.0]],
    [24.5, [-0.2, 1.6, -15.6]], [25.2, [-0.2, 1.6, -15.3]], [37.5, [-0.2, 1.6, -15.9]]]);
  let look = key<V3>(e, [[0, [0, 1.5, -20]], [4.4, [-1.0, 1.4, -10]], [5.6, [-1.9, 1.25, -7.5]], [9.8, [-1.9, 1.2, -7.4]], [11.0, [-0.6, 2.85, -10.5]],
    [14.4, [-0.6, 2.9, -10.5]], [16.0, [-1.3, 3.0, -12.5]], [19.2, [-2.1, 2.9, -19.5]], [21.0, [-2.18, 2.5, -21]], [24.4, [-2.1, 2.2, -21]],
    [25.0, [-1.6, 1.7, -20.6]], [27.0, [JANITOR_X, 1.5, -20]], [34.8, [JANITOR_X, 1.6, -18.6]], [35.6, [2.8, 1.3, -14.5]], [36.6, [2.8, 1.3, -14.5]], [37.4, [JANITOR_X, 1.6, -18.5]]]);
  let [fov] = key<[number]>(e, [[0, [70]], [24.6, [70]], [24.9, [56]], [25.8, [64]]]);
  let b = bob(e, [[0.2, 5.0, 0.48, 0.045], [14.6, 24.4, 0.48, 0.04]]);
  let L = key<HandP>(e, [[0, walkL(e, 0, 0.48)], [5, walkL(e, 0, 0.48)], [5.6, DOWN], [24.6, DOWN], [24.9, SHOCK], [26.6, SHOCK], [27.4, HIDE], [37.5, HIDE]]);
  let R = key<HandP>(e, [[0, walkR(e, 0, 0.48)], [5, walkR(e, 0, 0.48)], [5.6, DOWN], [24.6, DOWN], [24.9, SHOCK], [26.6, SHOCK], [27.4, HIDE], [37.5, HIDE]]);
  let camYaw = 0, camScan = 0, lockerOpen = ins > 1 || (ins === -1 && e >= 20.0) ? 0.55 : 0, closetShake = 0, winShadow = 0, roll = 0;
  if (ins === 0) {
    // the CCTV camera swings round to find you
    camYaw = key<[number]>(u, [[0.4, [0]], [1.6, [0.68]], [3.0, [0.68]], [4.2, [0.4]], [5.4, [0.85]], [6.5, [0.62]], [7.8, [0]]])[0];
    camScan = ramp(u, 0.6, 1.4) * (1 - ramp(u, 6.8, 7.8));
    const y = 1.6 - 0.62 * ramp(u, 1.7, 2.4) * (1 - ramp(u, 8.3, 9.4));
    pos = [-0.2, y, -7.5];
    [fov] = key<[number]>(u, [[0, [70]], [0.8, [70]], [1.6, [55]], [2.4, [66]], [8.4, [66]], [10, [70]]]);
    L = key<HandP>(u, [[0, DOWN], [1.8, DOWN], [2.4, HIDE], [8.4, HIDE], [9.2, DOWN]]); R = L;
  } else if (ins === 1) {
    // a locker bangs open
    lockerOpen = Math.min(1, u / 0.18) * (1 + Math.sin(Math.max(0, u - 0.18) * 14) * 0.08 * Math.exp(-Math.max(0, u - 0.18) * 3)) * (1 - ramp(u, 4.5, 7.5) * 0.45);
    const back = look;
    look = key<V3>(u, [[0, back], [0.22, back], [0.6, [-1.75, 1.25, -14.3]], [7.4, [-1.75, 1.25, -14.3]], [9.6, back]]);
    [fov] = key<[number]>(u, [[0, [70]], [0.2, [70]], [0.5, [58]], [7.4, [62]], [9.6, [70]]]);
    pos = [pos[0], pos[1], pos[2] + 0.12 * ramp(u, 0.2, 0.5) * (1 - ramp(u, 6, 9))];
    roll = Math.sin(Math.max(0, u - 0.2) * 30) * 0.05 * Math.exp(-Math.max(0, u - 0.2) * 4) * (u > 0.2 ? 1 : 0);
    L = key<HandP>(u, [[0, DOWN], [0.2, DOWN], [0.4, SHOCK], [2.0, SHOCK], [2.8, DOWN]]); R = L;
  } else if (ins === 2) {
    // try the CCTV room door: locked, monitors glowing inside, someone moving
    const start = pos;
    pos = key<V3>(u, [[0, start], [3.0, [-1.3, 1.6, -20.0]], [5.2, [-1.3, 1.6, -20.0]], [6.0, [-1.05, 1.62, -20.2]], [10.2, [-1.05, 1.62, -20.2]], [11.0, [-1.2, 1.6, -19.6]], [12.8, start]]);
    const startLook = look;
    look = key<V3>(u, [[0, startLook], [2.4, [-2.2, 1.3, -20.9]], [5.2, [-2.2, 1.2, -20.95]], [6.0, [-2.3, 1.6, -20.95]], [10.2, [-2.3, 1.6, -20.95]], [11.2, [-2.2, 1.6, -21]], [12.8, startLook]]);
    [fov] = key<[number]>(u, [[0, [70]], [5.2, [70]], [6.2, [50]], [10.2, [50]], [11.2, [70]]]);
    b = bob(u, [[0.1, 3.0, 0.48, 0.04], [10.6, 12.8, 0.3, 0.04]]);
    closetShake = u > 3.6 && u < 5.0 ? Math.sin(u * 60) * 0.012 : 0;
    winShadow = ramp(u, 8.3, 8.7) * (1 - ramp(u, 9.4, 9.9));
    L = key<HandP>(u, [[0, walkL(u, 0, 0.48)], [3.0, DOWN], [10.4, DOWN], [10.8, SHOCK], [12.4, SHOCK], [12.8, DOWN]]);
    R = key<HandP>(u, [[0, walkR(u, 0, 0.48)], [3.0, DOWN], [3.5, REACH], [3.6, [REACH[0], REACH[1] + Math.sin(u * 50) * 0.01, REACH[2], REACH[3], REACH[4], REACH[5], REACH[6]]], [5.0, REACH], [5.4, DOWN], [10.4, DOWN], [10.8, SHOCK], [12.4, SHOCK], [12.8, DOWN]]);
  }
  const jx = key<[number]>(e, [[24.6, [-2.45]], [26.0, [JANITOR_X]]])[0];
  const jz = key<[number]>(e, [[24.6, [-21]], [26.0, [-20.2]], [31.5, [-20.2]], [37.5, [-18.3]]])[0];
  const jrot = key<[number]>(e, [[24.6, [Math.PI / 2]], [25.8, [Math.PI / 2]], [26.6, [Math.PI]], [31.4, [Math.PI]], [33.0, [0]]])[0];
  const mopping = e > 26.6 && e < 31.2;
  const walking = (e > 24.6 && e < 26.0) || e > 33.0;
  const tt = e + u + (ins > 0 ? 11 : 0);
  return (
    <CorridorSet t={tt} closet={ramp(e, 24.4, 25.0) + closetShake} camYaw={camYaw} camScan={camScan} lockerOpen={lockerOpen} winShadow={winShadow}>
      {e > 24.3 && <Person look={CAST.janitor} pos={[jx, 0, jz]} rotY={jrot} tag="JANITOR" tagOpacity={ramp(e, 25.0, 25.4) * (1 - ramp(e, 27.0, 27.4))}
        pose={{walk: (e / 0.7) * Math.PI, walkAmt: walking ? 1 : 0, brow: -0.4, smile: -0.3, headX: mopping ? 0.35 : 0,
          armR: [-0.55 + (mopping ? Math.sin(e * 4) * 0.35 : 0), 0.0, 0.15, -1.0], armL: [-0.45 + (mopping ? Math.sin(e * 4) * 0.35 : 0), 0.2, 0.1, -1.1]}} prop={Mop} />}
      {e > 24.3 && <Bucket x={jx + 0.35} z={jz + (jrot > 1 ? -0.95 : 0.95)} />}
      <Rig t={tt} pos={pos} look={look} fov={fov} b={b} L={L} R={R} roll={roll} />
    </CorridorSet>
  );
};

// ================= EPISODE 3 — THE TAPE =================
export const EP3H_INS: Ins = [[6.0, 7]];            // janitor lingers at the alcove
export const EP3C_INS: Ins = [[5.0, 10], [19.4, 11]]; // flip through cameras, transfer error
export const H3_LEN = 15.5 + 7, C3_LEN = 23.5 + 21;
export const ep3Hall = (t: number) => {
  const {o: h, i: ins, u} = remap(t - 2.5, EP3H_INS);
  const jz = key<[number]>(h, [[0, [-18.3]], [3.0, [-15.9]], [4.6, [-14.6]], [6.6, [-14.6]], [9.5, [-10.0]], [15.5, [-1.0]]])[0];
  const stopped = h > 4.6 && h < 6.6;
  const lookAt = ramp(h, 4.8, 5.2) * (1 - ramp(h, 6.2, 6.6));
  const pos = key<V3>(h, [[0, [-0.2, 1.6, -15.9]], [2.0, [2.75, 1.52, -14.5]], [9.5, [2.75, 1.52, -14.5]], [10.5, [1.2, 1.58, -14.6]], [12.0, [1.1, 1.6, -14.8]], [15.5, [-1.2, 1.6, -20.4]]]);
  const base = key<V3>(h, [[0, [JANITOR_X, 1.6, -18.3]], [2.0, [-2.2, 1.4, -14.8]], [9.5, [-2.2, 1.4, -14.8]], [10.5, [0, 1.5, -30]], [12.0, [-1.4, 1.4, -21]], [15.5, [-3, 1.4, -21]]]);
  const track = ramp(h, 2.2, 2.8) * (1 - ramp(h, 9.0, 9.6));
  const look: V3 = [base[0] + (JANITOR_X - base[0]) * track * 0.9, base[1] + (1.85 - base[1]) * track * 0.9, base[2] + (jz - base[2]) * track * 0.9];
  const b = bob(h, [[0.1, 2.0, 0.3, 0.04], [12.0, 15.4, 0.62, 0.035]]);
  const L = key<HandP>(h, [[0, HIDE], [1.5, DOWN], [2.4, HIDE], [9.4, HIDE], [10.2, DOWN]]);
  const breathe = h > 2.2 && h < 9.5 && ins < 0 ? Math.sin(h * 2.2) * 0.008 : 0;
  const fov = ins === 0 ? key<[number]>(u, [[0, [70]], [0.4, [70]], [3.5, [52]], [5.6, [52]], [6.9, [70]]])[0] : 70;
  const lean = ins === 0 ? ramp(u, 1.0, 2.0) * (1 - ramp(u, 5.0, 6.0)) : 0;
  return (
    <CorridorSet t={h + u} closet={1} lockerOpen={0.55}>
      {h < 15 && <Person look={CAST.janitor} pos={[JANITOR_X + lean * 0.15, 0, jz]} rotY={0}
        pose={{walk: (h / 0.7) * Math.PI, walkAmt: stopped ? 0 : 1, headY: lookAt * 1.3, headX: lean * 0.15, lean: lean * 0.12, brow: -0.5 - lookAt * 0.3 - lean * 0.3, smile: -0.3,
          eyeL: 1 - lean * 0.45, eyeR: 1 - lean * 0.45, armR: [-0.55, 0.0, 0.15, -1.0], armL: [-0.45, 0.2, 0.1, -1.1]}} prop={Mop} />}
      {h < 15 && <Bucket x={JANITOR_X + 0.35} z={jz + 0.95} />}
      <Rig t={h + u} pos={[pos[0], pos[1] + breathe, pos[2]]} look={look} fov={fov} b={b} L={L} R={L} roll={h > 9.6 && h < 11 ? -0.1 : 0} />
    </CorridorSet>
  );
};

export const ep3Closet = (t: number) => {
  const {o: k, i: ins, u} = remap(t - (2.5 + H3_LEN), EP3C_INS);
  const T = k + u + (ins === 1 ? 10 : 0);
  let screen: ScreenMode = k < 7.5 ? {mode: 'tape', t: 1100 + k} : k < 14 ? {mode: 'footage', p: (k - 7.5) / 5.5, t: k} : k < 17.5 ? {mode: 'zoom', t: k} : {mode: 'save', p: (k - 17.6) / 2.2, t: k};
  if (ins === 0) screen = u < 6.4 ? {mode: 'cams', p: u / 3.2, t: u} : {mode: 'tape', t: 1100 + k + u};
  if (ins === 1) screen = {mode: 'save', p: (19.4 - 17.6) / 2.2 + ramp(u, 7.4, 8.0) * 0.02, t: u, err: ramp(u, 1.0, 1.3) * (1 - ramp(u, 7.0, 7.3))};
  const pos = key<V3>(k, [[0, [0, 1.6, 1.3]], [3.0, [0, 1.58, 0.6]], [5.0, [0, 1.5, -0.35]], [13.5, [0, 1.47, -0.75]], [17.5, [0, 1.47, -0.8]], [20.0, [0, 1.5, -0.4]], [22.4, [0.9, 1.6, -0.6]], [23.5, [1.6, 1.6, -1.0]]]);
  const look = key<V3>(k, [[0, [-1.4, 1.3, 0.4]], [2.0, [-1.4, 1.2, -0.2]], [3.2, [0, 1.25, -1.5]], [13.5, [0, 1.27, -1.5]], [20.0, [0, 1.25, -1.5]],
    [20.8, [0.2, 1.5, 1.8]], [21.8, [0.2, 1.5, 1.8]], [22.4, [1.7, 1.3, -1.0]], [23.5, [4, 1.2, -1.0]]]);
  let [fov] = key<[number]>(k, [[0, [72]], [7.0, [66]], [13.8, [52]], [14.2, [47]], [17.4, [47]], [18.0, [60]], [20.6, [72]]]);
  if (ins === 1) fov = key<[number]>(u, [[0, [fov]], [1.2, [fov]], [3.0, [50]], [7.0, [50]], [8.0, [fov]]])[0];
  const b = bob(k, [[0.2, 4.8, 0.62, 0.03], [22.0, 23.5, 0.3, 0.04]]);
  const tp = (side: number, x: number): HandP => [0.11, -0.36 + Math.max(0, Math.sin(x * 15 + side)) * 0.02, -0.55, 0.15, 0.3, 0.1, 0.35];
  let L = key<HandP>(k, [[0, DOWN], [4.2, DOWN], [5.0, tp(0, k)], [7.0, tp(0, k)], [7.6, REST], [17.4, REST], [17.9, DOWN], [20.4, DOWN], [20.8, SHOCK], [22.0, SHOCK], [22.4, DOWN]]);
  let R = key<HandP>(k, [[0, DOWN], [4.2, DOWN], [5.0, tp(2, k)], [7.0, tp(2, k)], [7.6, REST], [17.4, REST], [17.9, TYPE], [19.8, TYPE], [20.4, HOLD], [22.0, HOLD], [22.4, DOWN]]);
  if (ins === 0) { L = tp(0, u * 0.6); R = tp(2, u * 0.6); }
  if (ins === 1) {
    const frantic = u > 0.6 && u < 6.8;
    L = frantic ? tp(0, u * 1.8) : DOWN;
    R = u > 6.8 && u < 7.4 ? [0.1, -0.38, -0.56, 0.1, 0.3, 0.1, 0.1] : frantic ? tp(2, u * 1.8) : TYPE;
  }
  return (
    <ClosetSet t={T} screen={screen} exit={ramp(k, 21.8, 22.6)}>
      <Rig t={T} pos={pos} look={look} fov={fov} b={b} L={L} R={R}>
        {k > 20.2 && k < 22.4 && <mesh position={[0.05, -0.2, -0.52]} rotation={[0.3, 0.2, 0]}><boxGeometry args={[0.03, 0.012, 0.07]} /><meshStandardMaterial color="#2a5ad8" metalness={0.5} /></mesh>}
      </Rig>
    </ClosetSet>
  );
};

export const Y_SH = 4.7; // extra seconds of chase before the gate
export const C3_START = 2.5 + H3_LEN, Y3_START = C3_START + C3_LEN, Y3_LEN = 14.5 + Y_SH;
export const ep3Yard = (t: number) => {
  const yn = t - Y3_START;
  const y = yn - Y_SH; // original timeline (gate moment at y≈6.5)
  const pos = key<V3>(yn, [[0, [0, 1.6, 14.4]], [0.8, [0, 1.62, 11.6]], [4.0, [0.1, 1.6, -1.0]], [8.2, [-0.1, 1.6, -17.0]], [9.6, [0, 1.6, -21.5]], [6.5 + Y_SH, [0, 1.62, -25.6]],
    [6.85 + Y_SH, [0, 1.55, -26.2]], [7.5 + Y_SH, [0, 1.62, -26.4]], [14.5 + Y_SH, [0, 1.66, -27.4]]]);
  const fwdLook: V3 = [0, 1.35, -32];
  const backLook: V3 = [0.6, 1.4, 20];
  const look = key<V3>(yn, [[0, fwdLook], [2.5, fwdLook], [3.0, backLook], [4.0, backLook], [4.5, fwdLook], [8.0, fwdLook], [8.5, backLook], [9.3, backLook], [9.8, fwdLook],
    [6.5 + Y_SH, [0, 1.4, -32]], [7.1 + Y_SH, [0.25, 1.85, -30.3]], [14.5 + Y_SH, [0.25, 1.95, -30.3]]]);
  const [fov] = key<[number]>(yn, [[0, [74]], [6.7 + Y_SH, [76]], [6.9 + Y_SH, [62]], [7.7 + Y_SH, [44]], [14.5 + Y_SH, [34]]]);
  const b = bob(yn, [[0.3, 6.5 + Y_SH, 0.3, 0.07]]);
  const jolt = y > 6.7 && y < 7.05 ? Math.sin((y - 6.7) * 60) * 0.02 * (1 - (y - 6.7) / 0.35) : 0;
  const lookingBack = (yn > 2.6 && yn < 4.4) || (yn > 8.1 && yn < 9.7);
  const L = key<HandP>(y, [[-Y_SH, DOWN], [0.5 - Y_SH, run(yn, 1)], [6.5, run(yn, 1)], [7.0, SHOCK], [14.5, SHOCK]]);
  const R = key<HandP>(y, [[-Y_SH, DOWN], [0.5 - Y_SH, run(yn, -1)], [6.5, run(yn, -1)], [7.0, SHOCK], [10.4, SHOCK], [11.0, HOLD], [14.5, HOLD]]);
  const step = ramp(y, 6.25, 6.8);
  const jzz = key<[number]>(yn, [[2.0, [15.2]], [2.4, [14.2]], [9.0, [-4.5]], [9.6, [-5.2]]])[0];
  const janRun = yn > 2.0 && yn < 9.5;
  return (
    <YardSet t={yn} exitDoor={ramp(yn, 0, 0.35) * (1 - ramp(yn, 1.0, 1.8)) + ramp(yn, 1.9, 2.15)}>
      {yn > 1.9 && yn < 12 && <Person look={CAST.janitor} pos={[0.3, 0, jzz]} rotY={Math.PI} tag="JANITOR" tagOpacity={ramp(yn, 2.6, 2.9) * (1 - ramp(yn, 4.0, 4.3))}
        pose={{walk: (yn / 0.36) * Math.PI, walkAmt: janRun ? 1.4 : 0, brow: -0.9, smile: -0.6, talk: talk(yn, (yn > 2.4 && yn < 4.2) || (yn > 8.1 && yn < 9.2) ? 1 : 0),
          armR: janRun ? undefined : [-1.6, 0.4, 0.3, -0.6], armL: janRun ? undefined : [0.2, 0, 0.1, -0.3]}} prop={janRun ? undefined : Mop} />}
      <Person look={CAST.principal} pos={[2.6 - step * 2.35, 0, -30.05]} rotY={-step * 0.15} tag="PRINCIPAL" tagOpacity={ramp(y, 7.1, 7.5)}
        pose={{walk: step * Math.PI * 2, walkAmt: step > 0 && step < 1 ? 1 : 0, brow: -0.8, smile: -0.5, headX: -0.08, talk: talk(y, y > 7.0 && y < 8.4 ? 1 : 0),
          armL: FOLD_L, armR: FOLD_R}} />
      <Rig t={yn} pos={[pos[0], pos[1] + jolt, pos[2]]} look={look} fov={fov} b={b} L={lookingBack ? DOWN : L} R={lookingBack ? DOWN : R}>
        {y > 10.8 && <mesh position={[0.06, -0.2, -0.5]} rotation={[0.3, 0.2, 0]}><boxGeometry args={[0.03, 0.012, 0.07]} /><meshStandardMaterial color="#2a5ad8" metalness={0.5} /></mesh>}
      </Rig>
    </YardSet>
  );
};

