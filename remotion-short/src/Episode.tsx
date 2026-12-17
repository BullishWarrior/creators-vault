import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, interpolate, spring} from 'remotion';
import {SceneView} from './scenes';
import type {Episode as Ep, Scene} from './episodes';

const Caption: React.FC<{text: string; red: boolean; from: number; len: number}> = ({text, red, from, len}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: frame - from, fps, config: {damping: 12, stiffness: 200}});
  const out = interpolate(frame, [from + len - 4, from + len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  if (frame < from || frame >= from + len) return null;
  return (
    <div style={{position: 'absolute', bottom: 360, width: '100%', textAlign: 'center', transform: `scale(${0.8 + 0.2 * s})`, opacity: out * s,
      fontFamily: 'Impact, Arial Black, DejaVu Sans, sans-serif', fontWeight: 900, fontSize: 76, letterSpacing: 2, color: red ? '#ff2a2a' : '#fff',
      textShadow: '0 0 18px rgba(255,255,255,.7), 0 4px 0 #000, 0 0 6px #000', WebkitTextStroke: '3px #000', paintOrder: 'stroke fill', padding: '0 40px', boxSizing: 'border-box'}}>
      {text}
    </div>
  );
};

const SceneBlock: React.FC<{scene: Scene; frames: number}> = ({scene, frames}) => {
  const per = Math.floor(frames / scene.lines.length);
  return (
    <AbsoluteFill>
      <SceneView kind={scene.kind} frames={frames} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 45%, rgba(0,0,0,.85) 100%)'}} />
      {scene.lines.map((l, i) => <Caption key={i} text={l} red={!!scene.red?.includes(i)} from={i * per} len={per} />)}
    </AbsoluteFill>
  );
};

const TitleCard: React.FC<{ep: Ep}> = ({ep}) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 8, 40, 54], [0, 1, 1, 0], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000', justifyContent: 'center', alignItems: 'center', opacity: o, fontFamily: 'Impact, Arial Black, DejaVu Sans, sans-serif', fontWeight: 900, textAlign: 'center'}}>
      <div style={{color: '#ff2a2a', fontSize: 40, letterSpacing: 8}}>HORRORLORE</div>
      <div style={{color: '#fff', fontSize: 110, marginTop: 20}}>{ep.title}</div>
      <div style={{color: '#aaa', fontSize: 34, letterSpacing: 6, marginTop: 20}}>{ep.subtitle}</div>
    </AbsoluteFill>
  );
};

export const TITLE_FRAMES = 54;
export const episodeFrames = (ep: Ep, fps: number) => TITLE_FRAMES + ep.scenes.reduce((a, s) => a + s.seconds * fps, 0);

export const EpisodeView: React.FC<{ep: Ep}> = ({ep}) => {
  const {fps} = useVideoConfig();
  let at = TITLE_FRAMES;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence durationInFrames={TITLE_FRAMES}><TitleCard ep={ep} /></Sequence>
      {ep.scenes.map((s, i) => {
        const f = s.seconds * fps;
        const el = <Sequence key={i} from={at} durationInFrames={f}><SceneBlock scene={s} frames={f} /></Sequence>;
        at += f;
        return el;
      })}
    </AbsoluteFill>
  );
};
