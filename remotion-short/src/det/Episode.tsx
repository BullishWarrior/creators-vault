import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, interpolate, spring, Audio, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Classroom} from './Classroom';
import {Corridor} from './Corridor';
import {Yard} from './Yard';

export const FPS = 30;
export const TOTAL = 61;

type Shot = {from: number; to: number; C: React.FC<{t: number}>};
export const SHOTS: Shot[] = [{from: 0, to: 32.2, C: Classroom}, {from: 32.2, to: 46.1, C: Corridor}, {from: 46.1, to: 57, C: Yard}];

const SUBS: [number, number, string][] = [
  [0.3, 3.8, '*Detention.* Two hours.'],
  [4.2, 7.8, 'Mr. Grimes is *asleep.*'],
  [8.6, 12.0, 'Dev points at the *door.*'],
  [12.4, 16.5, "Don't. Make. A *sound.*"],
  [16.6, 19.9, 'Tiptoe. *Slowly.*'],
  [20.2, 23.5, 'His *eye* opens...'],
  [23.7, 27.0, '...still *asleep.*'],
  [27.2, 31.6, 'The door *creaks.*'],
  [32.2, 37.8, "Corridor's *clear.*"],
  [38.1, 40.8, '*JANITOR!*'],
  [41.0, 45.8, 'Hold your *breath.*'],
  [46.2, 52.5, '*RUN.*'],
  [53.0, 56.8, '"Going *somewhere?*"'],
];

const Subtitle: React.FC<{text: string; len: number}> = ({text, len}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f, fps: FPS, config: {damping: 13, stiffness: 240}});
  const out = interpolate(f, [len - 4, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const parts = text.split(/(\*[^*]+\*)/g).filter(Boolean);
  return (
    <div style={{position: 'absolute', top: 1180, width: '100%', textAlign: 'center', padding: '0 70px', boxSizing: 'border-box',
      transform: `scale(${0.75 + 0.25 * s})`, opacity: Math.min(1, s * 1.4) * out, fontFamily: 'Inter, sans-serif', fontWeight: 900,
      fontSize: 86, lineHeight: 1.1, color: '#fff', WebkitTextStroke: '12px #000', paintOrder: 'stroke fill', letterSpacing: -1,
      filter: 'drop-shadow(0 6px 0 rgba(0,0,0,.55))'}}>
      {parts.map((w, i) => w.startsWith('*') ? <span key={i} style={{color: '#ffd23a'}}>{w.slice(1, -1)}</span> : <span key={i}>{w}</span>)}
    </div>
  );
};

const Hud: React.FC = () => {
  const f = useCurrentFrame();
  const left = Math.max(0, 7198 - Math.floor(f / FPS));
  const hh = String(Math.floor(left / 3600)).padStart(2, '0');
  const mm = String(Math.floor((left % 3600) / 60)).padStart(2, '0');
  const ss = String(left % 60).padStart(2, '0');
  const cs = String(99 - (Math.floor((f / FPS) * 100) % 100)).padStart(2, '0');
  return (
    <div style={{position: 'absolute', top: 190, width: '100%', textAlign: 'center', color: '#fff', fontFamily: 'Inter, sans-serif', textShadow: '0 3px 10px rgba(0,0,0,.6)'}}>
      <div style={{fontSize: 26, fontWeight: 800, letterSpacing: 6, opacity: 0.85}}>DETENTION ENDS IN</div>
      <div style={{fontSize: 96, fontWeight: 900, letterSpacing: 2, fontVariantNumeric: 'tabular-nums'}}>{hh}:{mm}:{ss}<span style={{fontSize: 44, opacity: 0.8}}>.{cs}</span></div>
    </div>
  );
};

const ShotView: React.FC<{shot: Shot}> = ({shot}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const t = shot.from + f / FPS;
  const C = shot.C;
  return (
    <AbsoluteFill style={{filter: 'contrast(1.06) saturate(1.12)'}}>
      <ThreeCanvas width={width} height={height} shadows={{type: THREE.PCFShadowMap}} gl={{antialias: true, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
        <C t={t} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

const Flash: React.FC<{at: number; color?: string; dur?: number}> = ({at, color = '#fff', dur = 0.5}) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const o = interpolate(t, [at - dur / 2, at, at + dur / 2], [0, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: color, opacity: o, pointerEvents: 'none'}} />;
};

// Whole story on one master timeline (seconds). Episodes are cut from it.
const MasterVisuals: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    {SHOTS.map((s, i) => (
      <Sequence key={i} from={Math.round(s.from * FPS)} durationInFrames={Math.round((s.to - s.from) * FPS)}><ShotView shot={s} /></Sequence>
    ))}
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,.5) 100%)'}} />
    <Sequence durationInFrames={57 * FPS}><Hud /></Sequence>
    {SUBS.map(([a, b, txt], i) => (
      <Sequence key={i} from={Math.round(a * FPS)} durationInFrames={Math.round((b - a) * FPS)}><Subtitle text={txt} len={Math.round((b - a) * FPS)} /></Sequence>
    ))}
    <Flash at={32.2} /><Flash at={46.1} dur={0.4} /><Flash at={52.85} color="#ffd23a" dur={0.3} />
  </AbsoluteFill>
);

// A still frame of the story at master time T (used for recaps and the vote card)
const Frozen: React.FC<{T: number; dim?: number; blur?: number; zoom?: number; gray?: boolean}> = ({T, dim = 0, blur = 0, zoom = 0.04, gray}) => {
  const f = useCurrentFrame();
  const {width, height, durationInFrames} = useVideoConfig();
  const shot = SHOTS.find((s) => T >= s.from && T < s.to)!;
  const C = shot.C;
  const z = 1 + zoom * (f / Math.max(1, durationInFrames));
  return (
    <AbsoluteFill style={{transform: `scale(${z})`, filter: `blur(${blur}px) brightness(${1 - dim}) ${gray ? 'grayscale(.7)' : ''} contrast(1.06) saturate(1.12)`}}>
      <ThreeCanvas width={width} height={height} shadows={{type: THREE.PCFShadowMap}} gl={{antialias: true, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
        <C t={T} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

const font = 'Inter, sans-serif';
const stroke = {WebkitTextStroke: '10px #000', paintOrder: 'stroke fill'} as const;

const OptionCard: React.FC<{letter: string; text: string; color: string; delay: number}> = ({letter, text, color, delay}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f - delay, fps: FPS, config: {damping: 11, stiffness: 180}});
  const pulse = 1 + Math.max(0, Math.sin((f - delay) / 7)) * 0.02;
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 28, margin: '0 70px', padding: '26px 34px', borderRadius: 36, background: 'rgba(0,0,0,.55)',
      border: `6px solid ${color}`, transform: `scale(${s * pulse}) translateY(${(1 - s) * 60}px)`, opacity: s}}>
      <div style={{width: 130, height: 130, borderRadius: 30, background: color, display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontSize: 100, fontWeight: 900, color: '#fff', ...stroke}}>{letter}</div>
      <div style={{fontSize: 78, fontWeight: 900, color: '#fff', lineHeight: 1.0, textAlign: 'left', ...stroke}}>{text}</div>
    </div>
  );
};

type Vote = {T: number; q: string; a: string; b: string};
const VoteCard: React.FC<{v: Vote; ep: number}> = ({v, ep}) => {
  const f = useCurrentFrame();
  const head = spring({frame: f, fps: FPS, config: {damping: 12}});
  const or = spring({frame: f - 22, fps: FPS, config: {damping: 9}});
  const foot = interpolate(f, [40, 52], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <Frozen T={v.T} dim={0.5} blur={7} zoom={0.08} />
      <AbsoluteFill style={{fontFamily: font, textAlign: 'center', paddingTop: 300}}>
        <div style={{color: '#ffd23a', fontSize: 44, fontWeight: 900, letterSpacing: 8, opacity: head}}>THE COMMENTS DECIDE</div>
        <div style={{color: '#fff', fontSize: 104, fontWeight: 900, lineHeight: 1.05, margin: '24px 60px 80px', transform: `scale(${0.8 + 0.2 * head})`, opacity: head, ...stroke}}>{v.q}</div>
        <OptionCard letter="A" text={v.a} color="#e8402e" delay={10} />
        <div style={{color: '#fff', fontSize: 70, fontWeight: 900, margin: '28px 0', transform: `scale(${or})`, ...stroke}}>OR</div>
        <OptionCard letter="B" text={v.b} color="#2e7de8" delay={30} />
        <div style={{marginTop: 90, opacity: foot, color: '#fff', fontSize: 52, fontWeight: 900, ...stroke}}>
          COMMENT <span style={{color: '#e8402e'}}>A</span> OR <span style={{color: '#2e7de8'}}>B</span>
        </div>
        <div style={{marginTop: 18, opacity: foot * 0.9, color: '#ddd', fontSize: 36, fontWeight: 700}}>Most votes decides Episode {ep + 1}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Recap: React.FC<{T: number; choice: string}> = ({T, choice}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f - 12, fps: FPS, config: {damping: 8, stiffness: 260}});
  return (
    <AbsoluteFill>
      <Frozen T={T} dim={0.35} gray zoom={0.05} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', fontFamily: font, textAlign: 'center'}}>
        <div style={{color: '#fff', fontSize: 54, fontWeight: 900, letterSpacing: 8, ...stroke}}>YOU CHOSE</div>
        <div style={{marginTop: 20, padding: '10px 50px', border: '12px solid #ffd23a', borderRadius: 30, color: '#ffd23a', fontSize: 150, fontWeight: 900,
          transform: `rotate(-6deg) scale(${2 - s})`, opacity: s, ...stroke}}>{choice}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const TitleChip: React.FC<{ep: number; title: string}> = ({ep, title}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8, 75, 90], [0, 1, 1, 0], {extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top: 340, width: '100%', display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: '#ffd23a', color: '#111', fontFamily: font, fontWeight: 900, fontSize: 40, padding: '12px 34px', borderRadius: 40, letterSpacing: 2}}>
        EPISODE {ep} · {title}
      </div>
    </div>
  );
};

export type Ep = {n: number; title: string; recap?: {T: number; choice: string}; from: number; to: number; vote: Vote};
const RECAP = 2.5, VOTE = 6.3;
export const epFrames = (e: Ep) => Math.round(((e.recap ? RECAP : 0) + (e.to - e.from) + VOTE) * FPS);

export const EpisodeComp: React.FC<{e: Ep}> = ({e}) => {
  const r = e.recap ? Math.round(RECAP * FPS) : 0;
  const body = Math.round((e.to - e.from) * FPS);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {e.recap && <Sequence durationInFrames={r}><Recap T={e.recap.T} choice={e.recap.choice} /><Audio src={staticFile('audio/recap.wav')} /></Sequence>}
      <Sequence from={r} durationInFrames={body}>
        <Sequence from={-Math.round(e.from * FPS)}><MasterVisuals /></Sequence>
        <Audio src={staticFile('audio/mix.wav')} trimBefore={Math.round(e.from * FPS)} durationInFrames={body} />
        <TitleChip ep={e.n} title={e.title} />
      </Sequence>
      <Sequence from={r + body}><VoteCard v={e.vote} ep={e.n} /><Audio src={staticFile('audio/vote.wav')} /></Sequence>
    </AbsoluteFill>
  );
};

export const SERIES: Ep[] = [
  {n: 1, title: 'THE NAP', from: 0, to: 22.4, vote: {T: 22.0, q: 'His eye is OPEN.', a: 'FREEZE', b: 'RUN FOR THE DOOR'}},
  {n: 2, title: 'THE HALLWAY', recap: {T: 22.0, choice: 'FREEZE'}, from: 23.4, to: 40.6, vote: {T: 40.3, q: 'The janitor is coming.', a: 'HIDE', b: 'ACT NORMAL'}},
  {n: 3, title: 'THE GATE', recap: {T: 40.3, choice: 'HIDE'}, from: 40.8, to: 56.6, vote: {T: 55.6, q: 'The principal caught you.', a: 'LIE', b: 'MAKE A RUN FOR IT'}},
];
