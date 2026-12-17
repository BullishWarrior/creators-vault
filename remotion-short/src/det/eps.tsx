import React from 'react';
import {RoundedBox} from '@react-three/drei';
import {CamRig, key, ramp, bob, useCanvasTex, V3} from './util';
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
  return [0.16, -0.3 + Math.sin(ph) * 0.07, -0.52 + Math.sin(ph) * 0.06, 0.6, 0.15, 0.5, 0.95];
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
const Grimes: React.FC<{t: number; eye: number; tag?: number}> = ({t, eye, tag = 0}) => (
  <Person look={CAST.grimes} pos={[2.2, 0, -5.15]} tag="MR. GRIMES" tagOpacity={tag}
    pose={{sit: true, headX: 0.55 - eye * 0.25 + Math.sin(t * 1.6) * 0.03 * (1 - eye), eyeL: 0.06, eyeR: 0.06 + eye * 0.94, brow: eye * 0.6, smile: -0.2, lean: 0.12,
      armL: [-1.1, 0.25, 0.1, -0.9], armR: [-1.1, 0.25, 0.1, -0.9]}} />
);

// ================= EPISODE 1 — THE NAP =================
// 0-2.8 hook (yard), 2.8-4.3 "one hour earlier", 4.3-55.3 classroom, 55.3-62.1 vote
const yardHook = (t: number) => {
  const p = t / 2.8;
  return (
    <YardSet>
      <Person look={CAST.principal} pos={[0.25, 0, -30.05]} pose={{brow: -0.8, smile: -0.5, headX: -0.08, talk: talk(t, t > 0.4 && t < 1.6 ? 1 : 0),
        armL: [-1.25, -1.25, 0.15, -1.45], armR: [-1.15, -1.25, 0.15, -1.45]}} tag="PRINCIPAL" />
      <Rig t={t} pos={[0, 1.64, -26.4 - p * 0.8]} look={[0.25, 1.95, -30.3]} fov={46 - p * 8} L={SHOCK} R={SHOCK} />
    </YardSet>
  );
};

export const ep1Class = (t: number) => {
  const c = t - 4.3;
  const pos = key<V3>(c, [[0, SEAT], [34.0, SEAT], [35.4, [0.05, 1.62, 3.05]], [36.6, [1.3, 1.6, 2.5]], [39.0, [1.3, 1.58, 0.2]],
    [42.8, [1.45, 1.56, -2.3]], [43.3, [1.47, 1.42, -2.35]], [44.6, [1.5, 1.55, -2.5]], [45.4, [1.55, 1.52, -2.75]]]);
  const look = key<V3>(c, [[0, [-3.2, 2.6, -6]], [3.2, [-3.2, 2.55, -6]], [4.4, [2.2, 1.05, -5.1]], [7.6, [2.1, 1.0, -5.1]],
    [8.6, [0, 0.7, 1.9]], [12.2, [0, 0.75, 1.8]], [13.0, [2.6, 1.2, 3.1]], [20.6, [2.6, 1.15, 3.1]], [21.6, [-3.2, 2.6, -6]], [24.6, [-3.2, 2.55, -6]],
    [25.8, [-2.6, 1.05, -0.85]], [32.2, [-2.6, 1.1, -0.85]], [33.0, [0, 0.72, 1.8]], [34.2, [0, 0.8, 1.6]], [35.4, [0.6, 1.3, 0]],
    [38, [1.4, 1.3, -4]], [42.6, [2.2, 1.0, -5]], [43.2, [1.5, 0, -2.9]], [43.9, [1.5, 0, -2.95]], [44.7, T_FACE]]);
  const [fov] = key<[number]>(c, [[0, [68]], [25.6, [68]], [26.6, [44]], [32.2, [44]], [33.0, [68]], [44.8, [68]], [45.6, [36]], [51, [30]]]);
  const b = bob(c, [[35.6, 42.8, 0.62, 0.035]]);
  const slipUp = ramp(c, 9.3, 10.0) * (1 - ramp(c, 12.3, 12.8));
  const L = key<HandP>(c, [[0, REST], [32.8, REST], [33.3, PRESS], [34.0, PRESS], [34.8, DOWN], [35.6, DOWN], [36.4, SNEAK], [42.8, SNEAK], [43.3, DOWN]]);
  const R = key<HandP>(c, [[0, REST], [8.8, REST], [9.4, [0.08, -0.36, -0.6, 0.1, 0.2, 0.1, 0.8]], [10.0, [0.11, -0.12, -0.5, -0.2, 0.2, 0.4, 0.75]], [12.3, [0.11, -0.12, -0.5, -0.2, 0.2, 0.4, 0.75]], [12.9, REST], [32.8, REST],
    [33.3, PRESS], [34.0, PRESS], [34.8, DOWN], [35.6, DOWN], [36.4, SNEAK], [42.8, SNEAK], [43.3, DOWN]]);
  const kaiUp = ramp(c, 25.6, 26.8);
  const shush = ramp(c, 28.6, 29.1) * (1 - ramp(c, 32.2, 32.7));
  const devOn = ramp(c, 12.5, 13.1) * (1 - ramp(c, 20.8, 21.4));
  const devPoint = ramp(c, 16.9, 17.5) * (1 - ramp(c, 20.4, 21));
  return (
    <ClassroomSet t={c}>
      <Grimes t={c} eye={ramp(c, 45.7, 46.0)} tag={ramp(c, 4.4, 4.8) * (1 - ramp(c, 7.6, 8))} />
      <Person look={CAST.dev} pos={[2.6, 0, 3.15]} rotY={Math.PI} tag="DEV" tagOpacity={ramp(c, 12.6, 13) * (1 - ramp(c, 16, 16.4))}
        pose={{sit: true, headY: 1.15 * devOn, brow: 0.5 * devOn, smile: 0.3, talk: talk(c, (c > 12.8 && c < 16.6) || (c > 16.9 && c < 20.6) ? 1 : 0),
          armL: [-0.5 - devPoint * 1.0, devPoint * 0.55, 0.1, -0.8 + devPoint * 0.7], armR: [-0.5, 0, 0.1, -0.8]}} />
      <Person look={CAST.kai} pos={[-2.6, 0, -0.85]} rotY={Math.PI - kaiUp * 2.4} tag="KAI" tagOpacity={ramp(c, 26.2, 26.6) * (1 - ramp(c, 28.4, 28.8))}
        pose={{sit: true, headX: 1.0 - kaiUp * 1.05, lean: 0.4 * (1 - kaiUp), eyeL: 0.06 + ramp(c, 26.2, 26.5) * 0.94, eyeR: 0.06 + ramp(c, 26.2, 26.5) * 0.94,
          smile: 0.2 + kaiUp * 0.5, brow: kaiUp * 0.4, talk: talk(c, c > 29.2 && c < 32.2 ? 1 : 0) * (1 - shush * 0.7),
          armL: [-1.4 + kaiUp * 0.9, 0.3, 0.2, -1.2 + kaiUp * 0.6], armR: [-1.4 + kaiUp * 0.9 - shush * 1.1, 0.3 + shush * 0.6, 0.2, -1.2 + kaiUp * 0.6 - shush * 1.1]}} />
      {slipUp < 0.02 && <Slip pos={[0.05, 0.775, 2.45]} rot={[-Math.PI / 2, 0, 0.15]} s={0.9} />}
      <mesh position={[1.5, 0.012, -2.9]} rotation={[0, 0.5, Math.PI / 2]}><cylinderGeometry args={[0.008, 0.008, 0.09, 6]} /><meshStandardMaterial color="#f2c230" /></mesh>
      <mesh position={[1.55, 0.012, -2.86]} rotation={[0, -0.9, Math.PI / 2]}><cylinderGeometry args={[0.008, 0.008, 0.08, 6]} /><meshStandardMaterial color="#f2c230" /></mesh>
      <Rig t={c} pos={[pos[0], pos[1] + (c > 34.2 && c < 34.9 ? Math.sin(c * 90) * 0.004 : 0), pos[2]]} look={look} fov={fov} b={b} L={L} R={R}>
        {slipUp > 0.02 && <Slip pos={[0.0, -0.42 + slipUp * 0.44, -0.46]} rot={[0.25 - (1 - slipUp) * 0.8, 0, 0.04]} />}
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
export const ep2Hall = (t: number) => {
  const e = t - 17.5;
  const pos = key<V3>(e, [[0, [0, 1.6, 1.0]], [5.0, [-0.3, 1.6, -5.8]], [10, [-0.3, 1.6, -6.3]], [14.5, [-0.2, 1.6, -7.5]], [19.5, [-0.2, 1.6, -12.0]],
    [24.5, [-0.2, 1.6, -15.6]], [25.2, [-0.2, 1.6, -15.3]], [37.5, [-0.2, 1.6, -15.9]]]);
  const look = key<V3>(e, [[0, [0, 1.5, -20]], [4.4, [-1.0, 1.4, -10]], [5.6, [-1.9, 1.25, -7.5]], [9.8, [-1.9, 1.2, -7.4]], [11.0, [-0.6, 2.85, -10.5]],
    [14.4, [-0.6, 2.9, -10.5]], [16.0, [-1.3, 3.0, -12.5]], [19.2, [-2.1, 2.9, -19.5]], [21.0, [-2.18, 2.5, -21]], [24.4, [-2.1, 2.2, -21]],
    [25.0, [-1.6, 1.7, -20.6]], [27.0, [JANITOR_X, 1.5, -20]], [34.8, [JANITOR_X, 1.6, -18.6]], [35.6, [2.8, 1.3, -14.5]], [36.6, [2.8, 1.3, -14.5]], [37.4, [JANITOR_X, 1.6, -18.5]]]);
  const [fov] = key<[number]>(e, [[0, [70]], [24.6, [70]], [24.9, [56]], [25.8, [64]]]);
  const b = bob(e, [[0.2, 5.0, 0.48, 0.045], [14.6, 24.4, 0.48, 0.04]]);
  const L = key<HandP>(e, [[0, walkL(e, 0, 0.48)], [5, walkL(e, 0, 0.48)], [5.6, DOWN], [24.6, DOWN], [24.9, SHOCK], [26.6, SHOCK], [27.4, HIDE], [37.5, HIDE]]);
  const R = key<HandP>(e, [[0, walkR(e, 0, 0.48)], [5, walkR(e, 0, 0.48)], [5.6, DOWN], [24.6, DOWN], [24.9, SHOCK], [26.6, SHOCK], [27.4, HIDE], [37.5, HIDE]]);
  const jx = key<[number]>(e, [[24.6, [-2.45]], [26.0, [JANITOR_X]]])[0];
  const jz = key<[number]>(e, [[24.6, [-21]], [26.0, [-20.2]], [31.5, [-20.2]], [37.5, [-18.3]]])[0];
  const jrot = key<[number]>(e, [[24.6, [Math.PI / 2]], [25.8, [Math.PI / 2]], [26.6, [Math.PI]], [31.4, [Math.PI]], [33.0, [0]]])[0];
  const mopping = e > 26.6 && e < 31.2;
  const walking = (e > 24.6 && e < 26.0) || e > 33.0;
  return (
    <CorridorSet t={e} closet={ramp(e, 24.4, 25.0)}>
      {e > 24.3 && <Person look={CAST.janitor} pos={[jx, 0, jz]} rotY={jrot} tag="JANITOR" tagOpacity={ramp(e, 25.0, 25.4) * (1 - ramp(e, 27.0, 27.4))}
        pose={{walk: (e / 0.7) * Math.PI, walkAmt: walking ? 1 : 0, brow: -0.4, smile: -0.3, headX: mopping ? 0.35 : 0,
          armR: [-0.55 + (mopping ? Math.sin(e * 4) * 0.35 : 0), 0.0, 0.15, -1.0], armL: [-0.45 + (mopping ? Math.sin(e * 4) * 0.35 : 0), 0.2, 0.1, -1.1]}} prop={Mop} />}
      {e > 24.3 && <Bucket x={jx + 0.35} z={jz + (jrot > 1 ? -0.95 : 0.95)} />}
      <Rig t={e} pos={pos} look={look} fov={fov} b={b} L={L} R={R} />
    </CorridorSet>
  );
};

// ================= EPISODE 3 — THE TAPE =================
export const ep3Hall = (t: number) => {
  const h = t - 2.5;
  const jz = key<[number]>(h, [[0, [-18.3]], [3.0, [-15.9]], [4.6, [-14.6]], [6.6, [-14.6]], [9.5, [-10.0]], [15.5, [-1.0]]])[0];
  const stopped = h > 4.6 && h < 6.6;
  const lookAt = ramp(h, 4.8, 5.2) * (1 - ramp(h, 6.2, 6.6));
  const pos = key<V3>(h, [[0, [-0.2, 1.6, -15.9]], [2.0, [2.75, 1.52, -14.5]], [9.5, [2.75, 1.52, -14.5]], [10.5, [1.2, 1.58, -14.6]], [12.0, [1.1, 1.6, -14.8]], [15.5, [-1.2, 1.6, -20.4]]]);
  const base = key<V3>(h, [[0, [JANITOR_X, 1.6, -18.3]], [2.0, [-2.2, 1.4, -14.8]], [9.5, [-2.2, 1.4, -14.8]], [10.5, [0, 1.5, -30]], [12.0, [-1.4, 1.4, -21]], [15.5, [-3, 1.4, -21]]]);
  const track = ramp(h, 2.2, 2.8) * (1 - ramp(h, 9.0, 9.6));
  const look: V3 = [base[0] + (JANITOR_X - base[0]) * track * 0.9, base[1] + (1.85 - base[1]) * track * 0.9, base[2] + (jz - base[2]) * track * 0.9];
  const b = bob(h, [[0.1, 2.0, 0.3, 0.04], [12.0, 15.4, 0.62, 0.035]]);
  const L = key<HandP>(h, [[0, HIDE], [1.5, DOWN], [2.4, HIDE], [9.4, HIDE], [10.2, DOWN]]);
  const breathe = h > 2.2 && h < 9.5 ? Math.sin(h * 2.2) * 0.008 : 0;
  return (
    <CorridorSet t={h} closet={1}>
      {h < 15 && <Person look={CAST.janitor} pos={[JANITOR_X, 0, jz]} rotY={0}
        pose={{walk: (h / 0.7) * Math.PI, walkAmt: stopped ? 0 : 1, headY: lookAt * 1.3, brow: -0.5 - lookAt * 0.3, smile: -0.3,
          armR: [-0.55, 0.0, 0.15, -1.0], armL: [-0.45, 0.2, 0.1, -1.1]}} prop={Mop} />}
      {h < 15 && <Bucket x={JANITOR_X + 0.35} z={jz + 0.95} />}
      <Rig t={h} pos={[pos[0], pos[1] + breathe, pos[2]]} look={look} fov={70} b={b} L={L} R={L} roll={h > 9.6 && h < 11 ? -0.1 : 0} />
    </CorridorSet>
  );
};

export const ep3Closet = (t: number) => {
  const k = t - 18;
  const screen: ScreenMode = k < 7.5 ? {mode: 'tape', t: 1100 + k} : k < 14 ? {mode: 'footage', p: (k - 7.5) / 5.5, t: k} : k < 17.5 ? {mode: 'zoom', t: k} : {mode: 'save', p: (k - 17.6) / 2.2, t: k};
  const pos = key<V3>(k, [[0, [0, 1.6, 1.3]], [3.0, [0, 1.58, 0.6]], [5.0, [0, 1.5, -0.35]], [13.5, [0, 1.47, -0.75]], [17.5, [0, 1.47, -0.8]], [20.0, [0, 1.5, -0.4]], [22.4, [0.9, 1.6, -0.6]], [23.5, [1.6, 1.6, -1.0]]]);
  const look = key<V3>(k, [[0, [-1.4, 1.3, 0.4]], [2.0, [-1.4, 1.2, -0.2]], [3.2, [0, 1.25, -1.5]], [13.5, [0, 1.27, -1.5]], [20.0, [0, 1.25, -1.5]],
    [20.8, [0.2, 1.5, 1.8]], [21.8, [0.2, 1.5, 1.8]], [22.4, [1.7, 1.3, -1.0]], [23.5, [4, 1.2, -1.0]]]);
  const [fov] = key<[number]>(k, [[0, [72]], [7.0, [66]], [13.8, [52]], [14.2, [47]], [17.4, [47]], [18.0, [60]], [20.6, [72]]]);
  const b = bob(k, [[0.2, 4.8, 0.62, 0.03], [22.0, 23.5, 0.3, 0.04]]);
  const tp = (side: number): HandP => [0.11, -0.36 + Math.max(0, Math.sin(k * 15 + side)) * 0.02, -0.55, 0.15, 0.3, 0.1, 0.35];
  const L = key<HandP>(k, [[0, DOWN], [4.2, DOWN], [5.0, tp(0)], [7.0, tp(0)], [7.6, REST], [17.4, REST], [17.9, DOWN], [20.4, DOWN], [20.8, SHOCK], [22.0, SHOCK], [22.4, DOWN]]);
  const R = key<HandP>(k, [[0, DOWN], [4.2, DOWN], [5.0, tp(2)], [7.0, tp(2)], [7.6, REST], [17.4, REST], [17.9, TYPE], [19.8, TYPE], [20.4, HOLD], [22.0, HOLD], [22.4, DOWN]]);
  return (
    <ClosetSet t={k} screen={screen} exit={ramp(k, 21.8, 22.6)}>
      <Rig t={k} pos={pos} look={look} fov={fov} b={b} L={L} R={R}>
        {k > 20.2 && k < 22.4 && <mesh position={[0.05, -0.2, -0.52]} rotation={[0.3, 0.2, 0]}><boxGeometry args={[0.03, 0.012, 0.07]} /><meshStandardMaterial color="#2a5ad8" metalness={0.5} /></mesh>}
      </Rig>
    </ClosetSet>
  );
};

export const ep3Yard = (t: number) => {
  const y = t - 41.5;
  const pos = key<V3>(y, [[0, [0, 1.6, -0.6]], [6.5, [0, 1.62, -25.6]], [6.85, [0, 1.55, -26.2]], [7.5, [0, 1.62, -26.4]], [14.5, [0, 1.66, -27.4]]]);
  const look = key<V3>(y, [[0, [0, 1.35, -32]], [6.5, [0, 1.4, -32]], [7.1, [0.25, 1.85, -30.3]], [14.5, [0.25, 1.95, -30.3]]]);
  const [fov] = key<[number]>(y, [[0, [74]], [6.7, [76]], [6.9, [62]], [7.7, [44]], [14.5, [34]]]);
  const b = bob(y, [[0.3, 6.5, 0.3, 0.07]]);
  const jolt = y > 6.7 && y < 7.05 ? Math.sin((y - 6.7) * 60) * 0.02 * (1 - (y - 6.7) / 0.35) : 0;
  const L = key<HandP>(y, [[0, DOWN], [0.5, run(y, 1)], [6.5, run(y, 1)], [7.0, SHOCK], [14.5, SHOCK]]);
  const R = key<HandP>(y, [[0, DOWN], [0.5, run(y, -1)], [6.5, run(y, -1)], [7.0, SHOCK], [10.4, SHOCK], [11.0, HOLD], [14.5, HOLD]]);
  const step = ramp(y, 6.25, 6.8);
  return (
    <YardSet>
      <Person look={CAST.principal} pos={[2.6 - step * 2.35, 0, -30.05]} rotY={-step * 0.15} tag="PRINCIPAL" tagOpacity={ramp(y, 7.1, 7.5)}
        pose={{walk: step * Math.PI * 2, walkAmt: step > 0 && step < 1 ? 1 : 0, brow: -0.8, smile: -0.5, headX: -0.08, talk: talk(y, y > 7.0 && y < 8.4 ? 1 : 0),
          armL: [-1.25, -1.25, 0.15, -1.45], armR: [-1.15, -1.25, 0.15, -1.45]}} />
      <Rig t={y} pos={[pos[0], pos[1] + jolt, pos[2]]} look={look} fov={fov} b={b} L={L} R={R}>
        {y > 10.8 && <mesh position={[0.06, -0.2, -0.5]} rotation={[0.3, 0.2, 0]}><boxGeometry args={[0.03, 0.012, 0.07]} /><meshStandardMaterial color="#2a5ad8" metalness={0.5} /></mesh>}
      </Rig>
    </YardSet>
  );
};

export {yardHook};
