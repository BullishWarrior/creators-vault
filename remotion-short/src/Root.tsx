import React from 'react';
import {Composition} from 'remotion';
import {StoryEpisode, totalFrames, Episode} from './story/Story';

const ep1: Episode = {
  id: 'story-ep1',
  beats: [
    {world: 'island', seconds: 4, line: '*Roca* Negra.'},
    {world: 'cell', seconds: 5, line: 'Hang the *blanket.*'},
    {world: 'climb', seconds: 5, line: 'I hate *heights.*'},
    {world: 'boat', seconds: 5, line: 'The *rocks...*'},
  ],
};

export const Root: React.FC = () => (
  <Composition id={ep1.id} component={() => <StoryEpisode ep={ep1} />} durationInFrames={totalFrames(ep1, 30)} fps={30} width={1080} height={1920} />
);
