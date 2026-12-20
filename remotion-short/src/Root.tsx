import React from 'react';
import {Composition} from 'remotion';
import {LastHours, PhoneChat, Collapse, Archival, Cutout, Brain3am, DollarSecond, Landlord} from './clips/Clips';
import {FlatAwake} from './clips/Flat';
import {MayaTest} from './bf/MayaTest';
import {CastTest} from './lol/CastTest';
import {LaughEpidemic, LAUGH_LEN} from './lol/Laugh';
import {JewelDay1, JEWEL_LEN} from './jewel/Jewel';
import {BartIntro} from './lol/BartIntro';
import {BrainFreeze, BF_LEN} from './bf/BrainFreeze';
import {CeauEp, CEAU_LEN} from './hated/Ceau';
import {PovStill} from './hated/World';
import {CastSheet} from './hated/Cast';
import {Board, Reveal} from './hated/Hated';
import {DennisProof} from './jd/Proof';
import {Pfp} from './jd/Pfp';
import {JewelDirectorDay1, JD1_LEN} from './jd/Day1';
import {JewelDirectorDay2, JD2_FRAMES} from './jd/Day2';
import {JewelDirectorDay3, JD3_FRAMES} from './jd/Day3';
import {JewelDirectorDay4, JD4_FRAMES} from './jd/Day4';
import {JewelDirectorDay5, JD5_FRAMES} from './jd/Day5';
import {TimmyProof} from './timmy/Proof';
import {TimmyEp1, TIMMY1_FRAMES} from './timmy/Ep1';
import {EpisodeComp, SERIES, FPS} from './det/Episode';

export const Root: React.FC = () => (
  <>
    {SERIES.map((e) => (
      <Composition key={e.n} id={`detention-ep${e.n}`} component={() => <EpisodeComp e={e} />} durationInFrames={Math.round(e.length * FPS)} fps={FPS} width={1080} height={1920} />
    ))}
    <Composition id="hated-ceausescu" component={() => <CeauEp />} durationInFrames={Math.round(CEAU_LEN * 30)} fps={30} width={1080} height={1920} />
    <Composition id="clip-lasthours" component={LastHours} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="clip-phone" component={PhoneChat} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="clip-collapse" component={Collapse} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="clip-archival" component={Archival} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="clip-cutout" component={Cutout} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="clip-brain" component={Brain3am} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="clip-dollar" component={DollarSecond} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="clip-landlord" component={Landlord} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="brainfreeze" component={BrainFreeze} durationInFrames={Math.round(BF_LEN * 30)} fps={30} width={1080} height={1920} />
    <Composition id="maya-test" component={MayaTest} durationInFrames={180} fps={30} width={1080} height={1920} />
    <Composition id="cast-test" component={CastTest} durationInFrames={60} fps={30} width={1080} height={1920} />
    <Composition id="laugh" component={LaughEpidemic} durationInFrames={Math.round(LAUGH_LEN * 30)} fps={30} width={1080} height={1920} />
    <Composition id="bart-intro" component={BartIntro} durationInFrames={180} fps={30} width={1080} height={1920} />
    <Composition id="jewel-day1" component={JewelDay1} durationInFrames={Math.round(JEWEL_LEN * 30)} fps={30} width={1080} height={1920} />
    <Composition id="clip-flat" component={FlatAwake} durationInFrames={180} fps={30} width={1080} height={1920} />
    <Composition id="hated-pov" component={PovStill} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="hated-cast" component={CastSheet} durationInFrames={30} fps={30} width={2400} height={1350} />
    <Composition id="hated-board0" component={() => <Board reveal={0} />} durationInFrames={90} fps={30} width={1080} height={1920} />
    <Composition id="hated-board1" component={() => <Board reveal={1} />} durationInFrames={90} fps={30} width={1080} height={1920} />
    <Composition id="hated-reveal" component={Reveal} durationInFrames={150} fps={30} width={1080} height={1920} />
    <Composition id="jd-pfp" component={Pfp} durationInFrames={1} fps={30} width={1080} height={1080} />
    {[0, 1, 2, 3, 4].map((v) => <Composition key={'tp' + v} id={`timmy-proof${v}`} component={() => <TimmyProof v={v} />} durationInFrames={1} fps={30} width={1080} height={1920} />)}
    <Composition id="timmy-ep1" component={TimmyEp1} durationInFrames={TIMMY1_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="jewel-director-day5" component={JewelDirectorDay5} durationInFrames={JD5_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="jewel-director-day4" component={JewelDirectorDay4} durationInFrames={JD4_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="jewel-director-day3" component={JewelDirectorDay3} durationInFrames={JD3_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="jewel-director-day2" component={JewelDirectorDay2} durationInFrames={JD2_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="jewel-director-day1" component={JewelDirectorDay1} durationInFrames={Math.round(JD1_LEN * 30)} fps={30} width={1080} height={1920} />
    {[0, 1, 2, 3, 4, 5].map((v) => <Composition key={'dp' + v} id={`jd-proof${v}`} component={() => <DennisProof v={v} />} durationInFrames={1} fps={30} width={1080} height={1920} />)}
  </>
);
