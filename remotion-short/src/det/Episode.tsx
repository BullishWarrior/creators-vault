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
      <ThreeCanvas width={width} height={height} shadows={{type: THREE.PCFSoftShadowMap}} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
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

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const s = spring({frame: f - 6, fps: FPS, config: {damping: 10}});
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, #3a1018 0%, #000 70%)', justifyContent: 'center', alignItems: 'center', fontFamily: 'Inter, sans-serif', textAlign: 'center'}}>
      <div style={{color: '#ffd23a', fontSize: 64, fontWeight: 900, letterSpacing: 10}}>DETENTION ESCAPE</div>
      <div style={{color: '#fff', fontSize: 230, fontWeight: 900, transform: `scale(${s})`, WebkitTextStroke: '10px #000', paintOrder: 'stroke fill'}}>PART 2</div>
      <div style={{color: '#ddd', fontSize: 46, fontWeight: 700, marginTop: 30, opacity: s}}>Follow so you don't miss it</div>
    </AbsoluteFill>
  );
};

export const DetentionEp1: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <Audio src={staticFile('audio/mix.wav')} />
    {SHOTS.map((s, i) => (
      <Sequence key={i} from={Math.round(s.from * FPS)} durationInFrames={Math.round((s.to - s.from) * FPS)}><ShotView shot={s} /></Sequence>
    ))}
    <Sequence from={57 * FPS}><EndCard /></Sequence>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,.5) 100%)'}} />
    <Sequence durationInFrames={57 * FPS}><Hud /></Sequence>
    {SUBS.map(([a, b, txt], i) => (
      <Sequence key={i} from={Math.round(a * FPS)} durationInFrames={Math.round((b - a) * FPS)}><Subtitle text={txt} len={Math.round((b - a) * FPS)} /></Sequence>
    ))}
    <Flash at={32.2} /><Flash at={46.1} dur={0.4} /><Flash at={52.85} color="#ffd23a" dur={0.3} />
  </AbsoluteFill>
);
