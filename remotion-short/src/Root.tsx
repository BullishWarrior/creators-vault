import React from 'react';
import {Composition} from 'remotion';
import {DetentionEp1, FPS, TOTAL} from './det/Episode';

export const Root: React.FC = () => (
  <Composition id="detention-ep1" component={DetentionEp1} durationInFrames={TOTAL * FPS} fps={FPS} width={1080} height={1920} />
);
