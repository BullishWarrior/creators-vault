import React, {useEffect, useState} from 'react';
import {registerRoot, Composition, Still, Sequence, AbsoluteFill, Audio, staticFile, useCurrentFrame, delayRender, continueRender} from 'remotion';
import '@fontsource/nunito/800.css';
import '@fontsource/nunito/900.css';
import timings from '../timings.json';
import * as S from './scenes.jsx';
import {World} from './three.jsx';
import {STAGE} from './stage.js';
import {C, Card, T} from './kit.jsx';

const FPS = 30, GAP = 0.5;
const MAP = {hook:S.Hook, arrive:S.Arrive, question:S.Question, office:S.OfficeScene, addons:S.Addons, rate:S.Rate, term:S.Term, yoyo:S.Yoyo, math:S.Math_, underwater:S.Underwater, better:S.Better, words:S.Words, already:S.Already, outro:S.Outro};
const frames = (s) => Math.ceil((s.dur + GAP)*FPS);
const total = timings.reduce((a,s) => a + frames(s), 0);

const useFonts = () => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => { Promise.all(['800','900'].map(w => document.fonts.load(`${w} 40px Nunito`))).then(() => continueRender(h)); }, [h]);
};
const Svg = ({children}) => <svg viewBox="0 0 1920 1080" width="100%" height="100%">{children}</svg>;
const Scene = ({data}) => {
  const f = useCurrentFrame(); const S_ = MAP[data.id];
  const c = (i) => { if (data.s[i] === undefined) throw new Error(`no cue ${i} in ${data.id}`); return data.s[i]; };
  const zoom = 1 + 0.025*(f/frames(data));
  return <AbsoluteFill style={{opacity: Math.min(1, f/8), transform:`scale(${zoom})`}}>
    <AbsoluteFill><World {...STAGE[data.id](c, f/FPS)}/></AbsoluteFill>
    <AbsoluteFill><Svg><S_ c={c}/></Svg></AbsoluteFill><Audio src={staticFile(`vo/${data.id}.mp3`)}/>
  </AbsoluteFill>;
};
const Video = () => { useFonts(); let at = 0; return <AbsoluteFill style={{background:C.ink}}>
  {timings.map(s => { const from = at; at += frames(s); return <Sequence key={s.id} from={from} durationInFrames={frames(s)}><Scene data={s}/></Sequence>; })}
</AbsoluteFill>; };
const Thumb = () => { useFonts(); return <AbsoluteFill>
  <AbsoluteFill><World env="lot" actors={[{type:'car', x:1400, y:850, s:1.4}, {type:'person', kind:'marcus', x:420, y:800, s:1.4, mood:'shock', turn:0.25}]}/></AbsoluteFill>
  <AbsoluteFill><Svg><g transform="translate(1270 260)"><Card w={1080} h={400} fill={C.ink}/><T y={-55} size={150} w={900} fill="#fff">$19K CAR</T><T y={130} size={170} w={900} fill={C.yellow}>PAID $31K</T></g></Svg></AbsoluteFill>
</AbsoluteFill>; };

registerRoot(() => <>
  <Composition id="video" component={Video} durationInFrames={total} fps={FPS} width={1920} height={1080}/>
  <Still id="thumb" component={Thumb} width={1280} height={720}/>
</>);
