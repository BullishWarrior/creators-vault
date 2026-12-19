import React from 'react';
import {Composition} from 'remotion';
import {CeauEp, CEAU_LEN} from './hated/Ceau';
import {PovStill} from './hated/World';
import {CastSheet} from './hated/Cast';
import {Board, Reveal} from './hated/Hated';
import {EpisodeComp, SERIES, FPS} from './det/Episode';

export const Root: React.FC = () => (
  <>
    {SERIES.map((e) => (
      <Composition key={e.n} id={`detention-ep${e.n}`} component={() => <EpisodeComp e={e} />} durationInFrames={Math.round(e.length * FPS)} fps={FPS} width={1080} height={1920} />
    ))}
    <Composition id="hated-ceausescu" component={() => <CeauEp />} durationInFrames={Math.round(CEAU_LEN * 30)} fps={30} width={1080} height={1920} />
    <Composition id="hated-pov" component={PovStill} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="hated-cast" component={CastSheet} durationInFrames={30} fps={30} width={2400} height={1350} />
    <Composition id="hated-board0" component={() => <Board reveal={0} />} durationInFrames={90} fps={30} width={1080} height={1920} />
    <Composition id="hated-board1" component={() => <Board reveal={1} />} durationInFrames={90} fps={30} width={1080} height={1920} />
    <Composition id="hated-reveal" component={Reveal} durationInFrames={150} fps={30} width={1080} height={1920} />
  </>
);
