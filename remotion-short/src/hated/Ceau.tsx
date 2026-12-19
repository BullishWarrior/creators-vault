import React, {useMemo} from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Audio, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Person, Look} from '../det/Person';
import {Hand, HandP, DOWN} from '../det/Hands';
import {CamRig, useCanvasTex, key, ramp, V3} from '../det/util';
import {Board} from './Hated';
import {VIGS} from './Vignettes';
import {Toon} from './Toon';
import CHARS from './ceau_chars.json';
import DATA from './ceau_data.json';

const FPS = 30;
const font = 'Inter, Arial, sans-serif';
const TT = DATA.t;
export const CEAU_SCENE_LEN = TT.cut;
export const CEAU_VOTE_AT = TT.vote;
export const CEAU_VOTE_LEN = 7;
export const CEAU_LEN = CEAU_VOTE_AT + CEAU_VOTE_LEN;
// narration time -> the scene's own clock (original beats: shout 26.5, boo 30, guards 47.5, off 51, cut 51.7)
const MAP: [number, number][] = [[0, 0], [TT.shout, 26.5], [TT.boo, 30], [TT.guard, 47.5], [TT.off, 51], [TT.cut, 51.7]];
export const oMap = (t: number) => {
  if (t >= MAP[MAP.length - 1][0]) return MAP[MAP.length - 1][1] + (t - MAP[MAP.length - 1][0]);
  for (let i = 0; i < MAP.length - 1; i++) { const [a, x] = MAP[i], [b, y] = MAP[i + 1]; if (t < b) return x + ((t - a) / (b - a)) * (y - x); }
  return 0;
};

const seeded = (n: number) => { let s = n * 9301 + 49297; return () => ((s = (s * 9301 + 49297) % 233280) / 233280); };
const COATS = ['#4a4f58', '#5c4a3a', '#2f3a45', '#6a5a48', '#3b3b40', '#7a3a32', '#4c5a4a', '#8a7a62', '#2a2d34'];
const SKINS = ['#e9bf9a', '#d9a97c', '#f0cdaa', '#c99668', '#e2b48c'];
const HAIR = ['#2a1d14', '#4a3524', '#8a8a8a', '#171210', '#5c4a30'];

// ---------- scenery ----------
const Facade: React.FC<{w: number; h: number; color: string; seed: number; win?: number}> = ({w, h, color, seed, win = 14}) => {
  const tex = useCanvasTex(512, 512, (g) => {
    const r = seeded(seed);
    g.fillStyle = color; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 600; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.06})`; g.fillRect(r() * 512, r() * 512, 6 + r() * 50, 4 + r() * 30); }
    for (let y = 0; y < 512; y += 512 / 4) { g.fillStyle = 'rgba(0,0,0,0.22)'; g.fillRect(0, y, 512, 6); }
    for (let y = 24; y < 500; y += 128) for (let x = 20; x < 500; x += 128) {
      const lit = r() > 0.6;
      g.fillStyle = '#141820'; g.fillRect(x - 5, y - 5, 86, 100);
      g.fillStyle = lit ? '#f4cd78' : '#323a48'; g.fillRect(x, y, 76, 90);
      if (!lit) { g.fillStyle = 'rgba(255,255,255,0.09)'; g.fillRect(x, y, 76, 28); }
      g.fillStyle = '#141820'; g.fillRect(x + 36, y, 5, 90); g.fillRect(x, y + 42, 76, 5);
    }
  }, [Math.max(1, Math.round(w / win)), Math.max(1, Math.round(h / win))]);
  return <mesh position={[0, h / 2, 0]}><boxGeometry args={[w, h, 6]} /><meshStandardMaterial map={tex} roughness={0.95} /></mesh>;
};

const Banner: React.FC<{x: number; y: number; z: number; h?: number}> = ({x, y, z, h = 5}) => (
  <group position={[x, y, z]}>
    <mesh><boxGeometry args={[2.4, h, 0.08]} /><meshStandardMaterial color="#a81c26" roughness={0.8} /></mesh>
    <mesh position={[0, h * 0.18, 0.05]}><boxGeometry args={[1.5, 0.4, 0.02]} /><meshStandardMaterial color="#f2d36b" /></mesh>
    <mesh position={[0, -h * 0.1, 0.05]}><circleGeometry args={[0.55, 24]} /><meshStandardMaterial color="#f2d36b" /></mesh>
  </group>
);

const FarCrowd: React.FC<{t: number}> = ({t}) => {
  const N = 260;
  const {bodies, heads} = useMemo(() => {
    const r = seeded(21);
    const b = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.22, 0.85, 4, 8), new THREE.MeshStandardMaterial({roughness: 0.9}), N);
    const h = new THREE.InstancedMesh(new THREE.SphereGeometry(0.2, 10, 8), new THREE.MeshStandardMaterial({roughness: 0.7}), N);
    const m = new THREE.Matrix4(); const c = new THREE.Color();
    for (let i = 0; i < N; i++) {
      const x = (r() - 0.5) * 46, z = -17 - r() * 11, s = 0.9 + r() * 0.2;
      m.compose(new THREE.Vector3(x, 0.95 * s, z), new THREE.Quaternion(), new THREE.Vector3(s, s, s)); b.setMatrixAt(i, m);
      c.set(COATS[Math.floor(r() * COATS.length)]); b.setColorAt(i, c);
      m.compose(new THREE.Vector3(x, 1.88 * s, z), new THREE.Quaternion(), new THREE.Vector3(s, s, s)); h.setMatrixAt(i, m);
      c.set(SKINS[Math.floor(r() * SKINS.length)]); h.setColorAt(i, c);
    }
    return {bodies: b, heads: h};
  }, []);
  return <><primitive object={bodies} /><primitive object={heads} /></>;
};

// ---------- the scene ----------
// cheer 0-26 · shout 26.5 · boo 29+ · guards 47 · pulled off 50
export const T_SHOUT = 26.5, T_BOO = 30, T_GUARD = 47.5, T_OFF = 51;

const NEAR = (() => {
  const r = seeded(7);
  return Array.from({length: 42}, (_, i) => {
    const row = Math.floor(i / 7), col = i % 7;
    let x = (col - 3) * 2.3 + (r() - 0.5) * 1.2 + (row % 2 ? 1 : 0);
    if (row < 2 && Math.abs(x) < 1.6) x += x < 0 ? -1.8 : 1.8;
    const z = -4.6 - row * 2.2 + (r() - 0.5) * 0.9;
    const look: Look = {skin: SKINS[Math.floor(r() * SKINS.length)], top: COATS[Math.floor(r() * COATS.length)], pants: '#2a2a32', shirt: '#d8d2c4',
      hair: (['short', 'cap', 'bun', 'bald', 'short', 'cap'] as const)[Math.floor(r() * 6)], hairColor: HAIR[Math.floor(r() * HAIR.length)], height: 0.9 + r() * 0.2, build: 0.95 + r() * 0.2, mustache: r() > 0.7};
    return {x, z, look, jig: r() * 6, lean: (r() - 0.5) * 0.1, boo: r() > 0.35};
  });
})();

export const Bucharest: React.FC<{t: number; o: number}> = ({t, o}) => {
  const cheer = o < T_SHOUT;
  const turn = ramp(o, T_SHOUT, T_SHOUT + 0.9) * (1 - ramp(o, T_BOO + 1, T_BOO + 3));
  const speakerY = 6.25;
  const off = ramp(o, T_OFF, T_OFF + 1.6);
  const talking = o > 8 && o < T_OFF + 0.5;
  const guard = ramp(o, T_GUARD, T_GUARD + 2.5);
  return (
    <>
      <color attach="background" args={['#a7adb9']} />
      <fog attach="fog" args={['#a7adb9', 20, 120]} />
      <hemisphereLight args={['#d6dcea', '#4a4540', 1.15]} />
      <directionalLight position={[-12, 24, 16]} intensity={2.0} color="#ffe6c4" />
      <pointLight position={[0, 9, -22]} intensity={160} distance={26} color="#ffe2b0" />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -30]}><planeGeometry args={[180, 180]} /><meshStandardMaterial color="#686870" roughness={1} /></mesh>
      {/* the building with the balcony */}
      <group position={[0, 0, -33]}>
        <Facade w={36} h={21} color="#c4bdb0" seed={3} win={12} />
        <mesh position={[0, 5.9, 3.7]}><boxGeometry args={[11, 0.5, 3.2]} /><meshStandardMaterial color="#a39d92" /></mesh>
        <mesh position={[0, 6.55, 5.2]}><boxGeometry args={[11, 0.55, 0.2]} /><meshStandardMaterial color="#8d887e" /></mesh>
        {[-5, 5].map((x) => <mesh key={x} position={[x, 6.5, 4.2]}><boxGeometry args={[0.35, 0.8, 0.35]} /><meshStandardMaterial color="#8d887e" /></mesh>)}
        <mesh position={[0, 7.3, 2.95]}><boxGeometry args={[4, 3.2, 0.1]} /><meshStandardMaterial color="#0f1218" /></mesh>
        <Banner x={-13} y={13} z={3.1} h={10} /><Banner x={13} y={13} z={3.1} h={10} />
        <Banner x={-8} y={9} z={3.1} h={5} /><Banner x={8} y={9} z={3.1} h={5} />
      </group>
      {[-1, 1].map((s) => [0, 1, 2].map((k) => (
        <group key={`${s}${k}`} position={[s * (30 + k * 3), 0, -6 - k * 18]} rotation={[0, -s * 0.2, 0]}><Facade w={13} h={19 + k * 6} color={k % 2 ? '#a79f92' : '#8f9199'} seed={10 + k + (s > 0 ? 5 : 0)} /></group>
      )))}
      {/* the speaker */}
      <Person look={{skin: '#e2b48c', top: '#26262c', pants: '#26262c', shirt: '#e8e4d8', hair: 'short', hairColor: '#6a6866', height: 1.4}}
        pos={[0, speakerY, -28.9 - off * 2.2]} rotY={0}
        pose={{talk: talking ? 0.35 + 0.3 * Math.abs(Math.sin(t * 7)) : 0, brow: o > T_BOO ? 0.8 : 0, headY: o > T_BOO ? Math.sin(t * 2.2) * 0.25 : 0,
          armL: o > T_BOO && o < T_OFF ? [-0.6, 0, 0.9, -1.1] : [-0.5, 0, 0.35, -0.8], armR: o > T_BOO && o < T_OFF ? [-0.3, 0, 0.7, -0.5] : [-0.2, 0, 0.1, -0.3]}} />
      {[-1, 1].map((s) => (
        <Person key={s} look={{skin: '#d9a97c', top: '#15161a', pants: '#15161a', shirt: '#d8d2c4', hair: 'short', hairColor: '#171210', height: 1.35, build: 1.1}}
          pos={[s * (4.2 - 3.0 * guard), speakerY, -29.3 - off * 2.4]} rotY={-s * 0.5 * guard} pose={{walk: t * 6, walkAmt: guard > 0.05 && guard < 0.98 ? 0.6 : 0}} />
      ))}
      <FarCrowd t={t} />
      {NEAR.map((c, i) => {
        const raise = cheer ? Math.sin(t * 3 + c.jig) > 0.55 : (c.boo && Math.sin(t * 2.4 + c.jig) > -0.2);
        const mouth = cheer ? (i % 3 === 0 ? 0.3 * Math.abs(Math.sin(t * 9 + c.jig)) : 0) : (c.boo && o > T_BOO ? 0.5 * Math.abs(Math.sin(t * 11 + c.jig)) : 0);
        return (
          <Person key={i} look={c.look} pos={[c.x, 0, c.z]} rotY={Math.PI + Math.sin(t + c.jig) * 0.04 + turn * 0.9 * (c.x < 6 ? 1 : 0.2)}
            pose={{lean: c.lean, headX: -0.14, brow: !cheer && o > T_BOO ? 0.7 : 0, talk: mouth, armL: raise ? [-2.7, 0, 0.3, -0.5] : undefined, armR: raise && i % 2 ? [-2.6, 0, 0.3, -0.5] : undefined}} />
        );
      })}
      {/* the person who shouts first */}
      <Person look={{skin: '#e0b48e', top: '#4a5a3a', pants: '#2a2a32', shirt: '#d8d2c4', hair: 'cap', hairColor: '#2a1d14', height: 1.02}} pos={[-5.2, 0, -8.5]} rotY={Math.PI - 0.5}
        pose={{talk: o > T_SHOUT && o < T_SHOUT + 2.5 ? 0.9 : 0, brow: 0.9, armL: o > T_SHOUT ? [-2.9, 0, 0.35, -0.2] : undefined, armR: o > T_SHOUT ? [-2.9, 0, 0.35, -0.2] : undefined}} />
    </>
  );
};

// ---------- your hands + flag ----------
const Flag: React.FC<{wave: number}> = ({wave}) => (
  <group position={[0.19, -0.3, -0.62]} rotation={[0.1, 0, -0.1]}>
    <mesh position={[0, 0.2, 0]}><cylinderGeometry args={[0.012, 0.012, 0.6, 8]} /><meshStandardMaterial color="#6a5030" /></mesh>
    <group position={[0.12, 0.38, 0]} rotation={[0, wave, 0]}>
      {['#1f3f9a', '#f2c81b', '#c8202a'].map((c, i) => <mesh key={c} position={[(i - 1) * 0.11, 0, 0]}><boxGeometry args={[0.11, 0.2, 0.006]} /><meshStandardMaterial color={c} /></mesh>)}
    </group>
  </group>
);

const YourHands: React.FC<{t: number; o: number}> = ({t, o}) => {
  const clapT = (t * 1.15) % 1;
  const clap = o > 6 && o < T_SHOUT - 1 ? Math.abs(Math.sin(clapT * Math.PI)) : 0;
  const fist = ramp(o, T_BOO - 1, T_BOO + 1);
  const rest: HandP = [0.22, -0.46, -0.6, 0.15, 0, 0, 0.85];
  const left: HandP = fist > 0.01
    ? [0.2, -0.48 + 0.1 * fist, -0.62, 0.3, 0.1, 0, 0.3 + 0.7 * fist]
    : clap > 0 ? [0.34 - 0.2 * clap, -0.4, -0.55, 0.1, -0.1 * clap, 0.2, 0.05] : DOWN;
  return (
    <>
      <Hand side={-1} p={left} skin="#d9a97c" sleeve="#4a4f58" />
      <Hand side={1} p={fist > 0.5 ? [0.2, -0.5, -0.62, 0.35, 0, 0, 1] : rest} skin="#d9a97c" sleeve="#4a4f58" />
      {fist < 0.5 && <Flag wave={Math.sin(t * 3) * 0.25} />}
    </>
  );
};

const cam = (t: number, raw: number): {pos: V3; look: V3; fov: number; roll: number} => {
  const pos = key<V3>(t, [[0, [0, 1.6, 3.2]], [8, [0, 1.62, 1.6]], [24, [0, 1.62, -2.2]], [26, [0.2, 1.62, -2.2]], [29, [0.2, 1.62, -2.2]], [60, [0.2, 1.6, -2.6]]]);
  const look = key<V3>(t, [[0, [0, 1.1, -9]], [4.6, [0.6, 3.8, -22]], [7, [0, 6.9, -29]], [26, [0, 7.1, -29]], [27.2, [-5.2, 2.0, -8.5]], [30, [-5.2, 2.0, -8.5]],
    [31.6, [0, 7.1, -29]], [47, [0, 7.1, -29]], [51, [0, 7.4, -31]], [60, [0, 7.4, -31]]]);
  const fov = key<[number]>(t, [[0, [70]], [8, [62]], [26, [50]], [27.2, [52]], [31, [48]], [47, [40]], [51, [38]], [60, [42]]])[0];
  const shake = t > T_BOO ? Math.sin(raw * 19) * 0.006 * ramp(t, T_BOO, T_BOO + 3) : 0;
  return {pos: [pos[0] + shake, pos[1] + shake * 0.6, pos[2]], look, fov, roll: t > T_BOO && t < T_OFF ? Math.sin(raw * 0.9) * 0.012 : 0};
};

// ---------- subtitles & cards ----------
const Subtitle: React.FC<{text: string; len: number}> = ({text, len}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f, fps: FPS, config: {damping: 13, stiffness: 240}});
  const out = interpolate(f, [len - 4, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const parts = text.split(/(\*[^*]+\*)/g).filter(Boolean);
  return (
    <div style={{position: 'absolute', top: 1280, width: '100%', textAlign: 'center', padding: '0 70px', boxSizing: 'border-box', opacity: Math.min(1, s * 1.4) * out, transform: `scale(${0.75 + 0.25 * s})`}}>
      <div style={{fontFamily: font, fontWeight: 900, fontSize: 80, lineHeight: 1.1, color: '#fff', WebkitTextStroke: '12px #000', paintOrder: 'stroke fill', letterSpacing: -1, filter: 'drop-shadow(0 6px 0 rgba(0,0,0,.55))'}}>
        {parts.map((w, i) => w.startsWith('*') ? <span key={i} style={{color: '#ffd23a'}}>{w.slice(1, -1)}</span> : <span key={i}>{w}</span>)}
      </div>
    </div>
  );
};

export type SubT = [number, number, string];
export const CEAU_SUBS = DATA.subs as unknown as SubT[];

const Cards: React.FC<{f: number}> = ({f}) => {
  const t = f / FPS;
  const a = interpolate(f, [0, 8], [0, 1], {extrapolateRight: 'clamp'}) * interpolate(t, [4.4, 5.2], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <>
      <div style={{position: 'absolute', top: 120, left: 0, right: 0, textAlign: 'center', fontFamily: font, fontWeight: 900, color: '#fff', textShadow: '0 4px 0 #000, 0 0 24px #000', opacity: a}}>
        <div style={{fontSize: 44, letterSpacing: 8, color: '#f0c030'}}>BUCHAREST, ROMANIA</div>
        <div style={{fontSize: 100, lineHeight: 1.05}}>DEC 21, 1989</div>
        <div style={{fontSize: 60, marginTop: 20}}>You are a <span style={{color: '#f0c030'}}>factory worker.</span></div>
      </div>
    </>
  );
};

type Info = {key: string; label: string; big: string; sub?: string; src?: string; bigSize?: number};
const INFO: Info[] = [
  {key: 'years', label: 'RULER OF ROMANIA', big: '24 YEARS', sub: 'Nicolae Ceaușescu · 1965–1989'},
  {key: 'debt', label: 'FOREIGN DEBT', big: 'PAY IT ALL IN 10 YEARS', sub: 'His 1981 target. The price was you.', src: 'SOURCE: GLOBALSECURITY · CIA ANALYSIS', bigSize: 70},
  {key: 'ration', label: 'RATIONED · FOOD EXPORTED FOR CASH', big: 'BREAD · MILK · OIL · SUGAR · MEAT', bigSize: 54, src: 'SOURCE: CHRISTIAN SCIENCE MONITOR · GLOBALSECURITY'},
  {key: 'heat', label: 'FREEZING WINTERS', big: '4 HOURS', sub: 'of electricity a day for hospitals', src: 'ONE HISTORIAN’S ACCOUNT'},
  {key: 'living', label: 'LIVING STANDARDS BY 1983', big: '−19% TO −40%', sub: 'estimated fall', src: 'IMF FIGURES, AS CITED ON WIKIPEDIA'},
  {key: 'sec', label: 'THE SECURITATE', big: '400,000+ INFORMERS', sub: 'plus ~14,000 agents · children recruited too', src: 'SOURCE: WILSON CENTER · ARCHIVE ESTIMATES'},
  {key: 'decree', label: 'DECREE 770', big: 'ABORTION BANNED', sub: 'Highest maternal deaths in Europe · up to 170,000 kids in orphanages', src: 'ESTIMATES VARY BY SOURCE', bigSize: 70},
  {key: 'tim', label: 'DEC 17 · TIMIȘOARA', big: 'SECURITATE OPENS FIRE', sub: 'on protesters', src: 'SOURCE: GLOBALSECURITY · RFE/RL', bigSize: 66},
  {key: 'today', label: 'DEC 21 · TODAY', big: 'BUSED IN TO CHEER', sub: 'a scripted show of support', src: 'SOURCE: RFE/RL · CHNM ARCHIVE', bigSize: 70},
];
const InfoCards: React.FC<{t: number}> = ({t}) => {
  const cards = DATA.t.cards as unknown as Record<string, [number, number]>;
  const c = INFO.find((i) => t >= cards[i.key][0] && t < cards[i.key][1]);
  if (!c) return null;
  const [a, b] = cards[c.key];
  const inn = interpolate(t, [a, a + 0.35], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const out = interpolate(t, [b - 0.25, b], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const o = Math.min(inn, out);
  return (
    <div style={{position: 'absolute', top: 330, left: 60, right: 60, opacity: o, transform: `translateY(${(1 - inn) * -40}px)`, background: 'rgba(12,9,18,.82)', border: '6px solid #f0c030', borderRadius: 30, padding: '26px 34px', fontFamily: font, boxShadow: '0 12px 0 rgba(0,0,0,.5)'}}>
      <div style={{fontSize: 34, fontWeight: 900, letterSpacing: 4, color: '#f0c030'}}>{c.label}</div>
      <div style={{fontSize: c.bigSize ?? 96, fontWeight: 900, color: '#fff', lineHeight: 1.05, marginTop: 6}}>{c.big}</div>
      {c.sub && <div style={{fontSize: 40, fontWeight: 700, color: '#e8e0f0', marginTop: 10, lineHeight: 1.15}}>{c.sub}</div>}
      {c.src && <div style={{fontSize: 24, fontWeight: 700, letterSpacing: 2, color: '#9a90a8', marginTop: 12}}>{c.src}</div>}
    </div>
  );
};

const AfterCards: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const L = (a: number) => a - TT.cut;
  const line = (at: number, big: string, small: string, color = '#fff') => {
    const o = interpolate(t, [at, at + 0.4], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return <div style={{opacity: o, transform: `translateY(${(1 - o) * 30}px)`, marginBottom: 44}}>
      <div style={{fontSize: 36, letterSpacing: 6, color: '#f0c030', fontWeight: 900}}>{small}</div>
      <div style={{fontSize: 80, fontWeight: 900, color, lineHeight: 1.05}}>{big}</div>
    </div>;
  };
  return (
    <AbsoluteFill style={{background: '#08060c', justifyContent: 'flex-start', alignItems: 'center', fontFamily: font, textAlign: 'center', padding: '250px 70px 0'}}>
      <div>
        {line(L(TT.runs), 'He runs.', 'DECEMBER 22')}
        {line(L(TT.caught), 'Caught.', 'DAYS LATER')}
        {line(L(TT.exec), 'Executed.', 'CHRISTMAS DAY, 1989', '#d3302c')}
        {line(L(TT.inst), '1,100+ dead', 'ROMANIAN REVOLUTION INSTITUTE COUNT')}
        {line(L(TT.decree), 'Decree 770 cancelled', 'THE NEW LEADERS’ FIRST ACT')}
      </div>
    </AbsoluteFill>
  );
};

const Reveal: React.FC = () => {
  const f = useCurrentFrame();
  const pulse = 0.6 + 0.4 * Math.abs(Math.sin(f / 7));
  return (
    <AbsoluteFill>
      <Board ranks={[5, 4]} guess={3} />
      <div style={{position: 'absolute', bottom: 150, width: '100%', textAlign: 'center', fontFamily: font, fontWeight: 900, fontSize: 70, color: '#17101c', opacity: pulse}}>WHO IS <span style={{color: '#c3262e'}}>#3</span>? GUESS 👇</div>
    </AbsoluteFill>
  );
};

const CharCaption: React.FC<{t: number}> = ({t}) => {
  const c = (CHARS as unknown as [number, number, string, string, string][]).find(([a, b]) => t >= a && t < b + 0.2);
  if (!c) return null;
  const k = Math.min(1, (t - c[0]) / 0.15);
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 1010, opacity: k, transform: `translateY(${(1 - k) * 16}px)`}}>
      <div style={{display: 'inline-block', background: 'rgba(10,10,16,.88)', border: `4px solid ${c[4]}`, borderRadius: 18, padding: '14px 24px', boxShadow: '0 6px 0 #000'}}>
        <div style={{fontFamily: 'Arial Black, Arial, sans-serif', fontSize: 26, letterSpacing: 3, color: c[4], marginBottom: 4}}>{c[2]}</div>
        <div style={{fontFamily: 'Arial, sans-serif', fontWeight: 800, fontSize: 44, color: '#fff', lineHeight: 1.12}}>“{c[3]}”</div>
      </div>
    </div>
  );
};

export const CeauEp: React.FC<{audio?: string}> = ({audio}) => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig(); const t = f / FPS;
  const o = oMap(t);
  const c = cam(o, t);
  const sceneF = Math.round(CEAU_SCENE_LEN * FPS);
  let vig: (typeof VIGS)[string][number] | null = null; let vu = 0; let dip = 0;
  for (const [k, w] of Object.entries(TT.cards as Record<string, number[]>)) {
    if (t >= w[0] && t < w[1] && VIGS[k]) {
      const n = VIGS[k].length; const idx = Math.min(n - 1, Math.floor(((t - w[0]) / (w[1] - w[0])) * n));
      const a = w[0] + (idx * (w[1] - w[0])) / n, b = w[0] + ((idx + 1) * (w[1] - w[0])) / n;
      vig = VIGS[k][idx]; vu = t - a; dip = Math.max(0, 1 - Math.min(t - a, b - t) / 0.25);
    }
  }
  const vc = vig ? vig.cam(vu) : null;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {audio && <Audio src={staticFile(audio)} />}
      <Sequence from={0} durationInFrames={sceneF}>
        <AbsoluteFill style={{filter: 'saturate(0.82) contrast(1.05)'}}>
          <ThreeCanvas width={width} height={height} shadows={false} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0}}>
            <Toon>
            {vig ? (
              <CamRig t={t} pos={vc!.pos} look={vc!.look} fov={vc!.fov} roll={0}>{vig.hands?.(vu)}</CamRig>
            ) : (
              <CamRig t={t} pos={c.pos} look={c.look} fov={c.fov} roll={c.roll}><YourHands t={t} o={o} /></CamRig>
            )}
            {vig ? <vig.Scene u={vu} at={t} /> : <Bucharest t={t} o={o} />}
            </Toon>
          </ThreeCanvas>
        </AbsoluteFill>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,.6) 100%)'}} />
        {dip > 0 && <AbsoluteFill style={{background: '#000', opacity: dip}} />}
        <Cards f={f} />
        <InfoCards t={t} />
        <CharCaption t={t} />
        {CEAU_SUBS.filter(([a]) => a < CEAU_SCENE_LEN).map(([a, b, txt], i) => <Sequence key={i} from={Math.round(a * FPS)} durationInFrames={Math.max(3, Math.round((b - a) * FPS))}><Subtitle text={txt} len={Math.max(3, Math.round((b - a) * FPS))} /></Sequence>)}
      </Sequence>
      <Sequence from={sceneF} durationInFrames={Math.round((CEAU_VOTE_AT - CEAU_SCENE_LEN) * FPS)}><AfterCards /></Sequence>
      {CEAU_SUBS.filter(([a]) => a >= CEAU_SCENE_LEN).map(([a, b, txt], i) => <Sequence key={`s${i}`} from={Math.round(a * FPS)} durationInFrames={Math.max(3, Math.round((b - a) * FPS))}><Subtitle text={txt} len={Math.max(3, Math.round((b - a) * FPS))} /></Sequence>)}
      <Sequence from={Math.round(CEAU_VOTE_AT * FPS)} durationInFrames={Math.round(CEAU_VOTE_LEN * FPS)}><Reveal /></Sequence>
    </AbsoluteFill>
  );
};
