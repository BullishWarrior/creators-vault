import React from 'react';
import {Composition} from 'remotion';
import {EpisodeComp, SERIES, epFrames, FPS} from './det/Episode';

export const Root: React.FC = () => (
  <>
    {SERIES.map((e) => (
      <Composition key={e.n} id={`detention-ep${e.n}`} component={() => <EpisodeComp e={e} />} durationInFrames={epFrames(e)} fps={FPS} width={1080} height={1920} />
    ))}
  </>
);
