import React from 'react';
import {Composition} from 'remotion';
import {EpisodeComp, SERIES, FPS} from './det/Episode';

export const Root: React.FC = () => (
  <>
    {SERIES.map((e) => (
      <Composition key={e.n} id={`detention-ep${e.n}`} component={() => <EpisodeComp e={e} />} durationInFrames={Math.round(e.length * FPS)} fps={FPS} width={1080} height={1920} />
    ))}
  </>
);
