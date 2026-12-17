import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, interpolate, spring} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {SceneIsland, SceneCell, SceneClimb, SceneBoat} from './worlds';

export type Beat = {world: 'island' | 'cell' | 'climb' | 'boat'; seconds: number; line: string};
export type Episode = {id: string; beats: Beat[]};
const worlds = {island: SceneIsland, cell: SceneCell, climb: SceneClimb, boat: SceneBoat};

// *word* = highlighted yellow
const Subtitle: React.FC<{text: string}> = ({text}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 11, stiffness: 220}});
  const parts = text.split(/(\*[^*]+\*)/g).filter(Boolean);
  return (
    <div style={{position: 'absolute', bottom: 330, width: '100%', textAlign: 'center', padding: '0 50px', boxSizing: 'border-box',
      transform: `scale(${0.7 + 0.3 * s})`, opacity: Math.min(1, s * 1.5), fontFamily: 'Inter, sans-serif', fontWeight: 900, fontSize: 92,
      color: '#fff', WebkitTextStroke: '10px #000', paintOrder: 'stroke fill', textShadow: '0 6px 0 rgba(0,0,0,.6)'}}>
      {parts.map((w, i) => w.startsWith('*') ? <span key={i} style={{color: '#ffd23a'}}>{w.slice(1, -1)}</span> : <span key={i}>{w}</span>)}
    </div>
  );
};

const Beat3D: React.FC<{beat: Beat; frames: number}> = ({beat, frames}) => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const World = worlds[beat.world];
  const fade = interpolate(frame, [0, 5, frames - 5, frames], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{opacity: fade}}>
        <ThreeCanvas width={width} height={height} shadows camera={{fov: 70, near: 0.1, far: 600}} gl={{antialias: true}}>
          <World t={frame / fps} p={frame / frames} />
        </ThreeCanvas>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.45) 100%)'}} />
      </AbsoluteFill>
      <Subtitle text={beat.line} />
    </AbsoluteFill>
  );
};

export const totalFrames = (ep: Episode, fps: number) => ep.beats.reduce((a, b) => a + b.seconds * fps, 0);

export const StoryEpisode: React.FC<{ep: Episode}> = ({ep}) => {
  const {fps} = useVideoConfig();
  let at = 0;
  return (
    <AbsoluteFill>
      {ep.beats.map((b, i) => {
        const f = b.seconds * fps;
        const el = <Sequence key={i} from={at} durationInFrames={f}><Beat3D beat={b} frames={f} /></Sequence>;
        at += f;
        return el;
      })}
    </AbsoluteFill>
  );
};
