import React from 'react';
import {Composition} from 'remotion';
import {episodes} from './episodes';
import {EpisodeView, episodeFrames} from './Episode';

export const Root: React.FC = () => (
  <>
    {episodes.map((ep) => (
      <Composition key={ep.id} id={ep.id} component={() => <EpisodeView ep={ep} />}
        durationInFrames={episodeFrames(ep, 30)} fps={30} width={1080} height={1920} />
    ))}
  </>
);
