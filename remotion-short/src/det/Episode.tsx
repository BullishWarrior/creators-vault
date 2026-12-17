import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, interpolate, spring, Audio, staticFile} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {yardHook, ep1Class, ep2Class, ep2Hall, ep3Hall, ep3Closet, ep3Yard} from './eps';

export const FPS = 30;
type Render = (t: number) => React.ReactNode;
type Shot = {from: number; to: number; r: Render};
type Vote = {T: number; r: Render; q: string; a: string; b: string};
export type Ep = {
  n: number; title: string; length: number; shots: Shot[]; subs: [number, number, string][];
  hud: [number, number, number]; // [from, to, seconds-left at "from"]
  recap?: {choice: string; T: number; r: Render}; vote: Vote; flashes?: [number, string?][]; earlier?: [number, number];
};

const font = 'Inter, sans-serif';
const stroke = {WebkitTextStroke: '10px #000', paintOrder: 'stroke fill'} as const;

const Canvas3D: React.FC<{children: React.ReactNode}> = ({children}) => {
  const {width, height} = useVideoConfig();
  return (
    <ThreeCanvas width={width} height={height} shadows={{type: THREE.PCFShadowMap}} gl={{antialias: true, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05}}>
      {children}
    </ThreeCanvas>
  );
};

const ShotView: React.FC<{shot: Shot}> = ({shot}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{filter: 'contrast(1.06) saturate(1.12)'}}><Canvas3D>{shot.r(shot.from + f / FPS)}</Canvas3D></AbsoluteFill>;
};

const Frozen: React.FC<{r: Render; T: number; dim?: number; blur?: number; gray?: boolean; zoom?: number}> = ({r, T, dim = 0, blur = 0, gray, zoom = 0.05}) => {
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return (
    <AbsoluteFill style={{transform: `scale(${1 + zoom * f / durationInFrames})`, filter: `blur(${blur}px) brightness(${1 - dim}) ${gray ? 'grayscale(.7)' : ''} contrast(1.06) saturate(1.12)`}}>
      <Canvas3D>{r(T)}</Canvas3D>
    </AbsoluteFill>
  );
};

// "NAME|text with *highlight*"
const Subtitle: React.FC<{text: string; len: number}> = ({text, len}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f, fps: FPS, config: {damping: 13, stiffness: 240}});
  const out = interpolate(f, [len - 4, len], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const [who, body] = text.includes('|') ? text.split('|') : ['', text];
  const parts = body.split(/(\*[^*]+\*)/g).filter(Boolean);
  return (
    <div style={{position: 'absolute', top: 1150, width: '100%', textAlign: 'center', padding: '0 70px', boxSizing: 'border-box', opacity: Math.min(1, s * 1.4) * out, transform: `scale(${0.75 + 0.25 * s})`}}>
      {who && <div style={{display: 'inline-block', background: '#1fa88a', color: '#fff', fontFamily: font, fontWeight: 900, fontSize: 40, padding: '6px 26px', borderRadius: 30, marginBottom: 14}}>{who}</div>}
      <div style={{fontFamily: font, fontWeight: 900, fontSize: who ? 74 : 86, lineHeight: 1.1, color: '#fff', WebkitTextStroke: '12px #000', paintOrder: 'stroke fill', letterSpacing: -1, filter: 'drop-shadow(0 6px 0 rgba(0,0,0,.55))'}}>
        {parts.map((w, i) => w.startsWith('*') ? <span key={i} style={{color: '#ffd23a'}}>{w.slice(1, -1)}</span> : <span key={i}>{w}</span>)}
      </div>
    </div>
  );
};

const Hud: React.FC<{left0: number}> = ({left0}) => {
  const f = useCurrentFrame();
  const left = Math.max(0, left0 - Math.floor(f / FPS));
  const p2 = (n: number) => String(n).padStart(2, '0');
  const cs = p2(99 - (Math.floor((f / FPS) * 100) % 100));
  return (
    <div style={{position: 'absolute', top: 190, width: '100%', textAlign: 'center', color: '#fff', fontFamily: font, textShadow: '0 3px 10px rgba(0,0,0,.6)'}}>
      <div style={{fontSize: 26, fontWeight: 800, letterSpacing: 6, opacity: 0.85}}>DETENTION ENDS IN</div>
      <div style={{fontSize: 96, fontWeight: 900, letterSpacing: 2}}>{p2(Math.floor(left / 3600))}:{p2(Math.floor((left % 3600) / 60))}:{p2(left % 60)}<span style={{fontSize: 44, opacity: 0.8}}>.{cs}</span></div>
    </div>
  );
};

const Flash: React.FC<{color?: string}> = ({color = '#fff'}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: color, opacity: interpolate(f, [0, 6, 14], [0, 1, 0], {extrapolateRight: 'clamp'})}} />;
};

const Earlier: React.FC = () => {
  const f = useCurrentFrame();
  const s = spring({frame: f, fps: FPS, config: {damping: 12}});
  return (
    <AbsoluteFill style={{background: '#000', justifyContent: 'center', alignItems: 'center', fontFamily: font}}>
      <div style={{color: '#fff', fontSize: 110, fontWeight: 900, transform: `scale(${0.8 + 0.2 * s})`, opacity: s, letterSpacing: 4}}>ONE HOUR</div>
      <div style={{color: '#ffd23a', fontSize: 110, fontWeight: 900, transform: `scale(${0.8 + 0.2 * s})`, opacity: s, letterSpacing: 4}}>EARLIER</div>
    </AbsoluteFill>
  );
};

const TitleChip: React.FC<{ep: number; title: string}> = ({ep, title}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8, 80, 95], [0, 1, 1, 0], {extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top: 340, width: '100%', display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{background: '#ffd23a', color: '#111', fontFamily: font, fontWeight: 900, fontSize: 40, padding: '12px 34px', borderRadius: 40, letterSpacing: 2}}>EPISODE {ep} · {title}</div>
    </div>
  );
};

const OptionCard: React.FC<{letter: string; text: string; color: string; delay: number}> = ({letter, text, color, delay}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f - delay, fps: FPS, config: {damping: 11, stiffness: 180}});
  const pulse = 1 + Math.max(0, Math.sin((f - delay) / 7)) * 0.02;
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 28, margin: '0 70px', padding: '26px 34px', borderRadius: 36, background: 'rgba(0,0,0,.55)',
      border: `6px solid ${color}`, transform: `scale(${s * pulse}) translateY(${(1 - s) * 60}px)`, opacity: s}}>
      <div style={{minWidth: 130, height: 130, borderRadius: 30, background: color, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 100, fontWeight: 900, color: '#fff', ...stroke}}>{letter}</div>
      <div style={{fontSize: 74, fontWeight: 900, color: '#fff', lineHeight: 1.0, textAlign: 'left', ...stroke}}>{text}</div>
    </div>
  );
};

const VoteCard: React.FC<{v: Vote; ep: number}> = ({v, ep}) => {
  const f = useCurrentFrame();
  const head = spring({frame: f, fps: FPS, config: {damping: 12}});
  const or = spring({frame: f - 22, fps: FPS, config: {damping: 9}});
  const foot = interpolate(f, [40, 52], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <Frozen r={v.r} T={v.T} dim={0.5} blur={7} zoom={0.08} />
      <AbsoluteFill style={{fontFamily: font, textAlign: 'center', paddingTop: 300}}>
        <div style={{color: '#ffd23a', fontSize: 44, fontWeight: 900, letterSpacing: 8, opacity: head}}>THE COMMENTS DECIDE</div>
        <div style={{color: '#fff', fontSize: 100, fontWeight: 900, lineHeight: 1.05, margin: '24px 60px 80px', transform: `scale(${0.8 + 0.2 * head})`, opacity: head, ...stroke}}>{v.q}</div>
        <OptionCard letter="A" text={v.a} color="#e8402e" delay={10} />
        <div style={{color: '#fff', fontSize: 70, fontWeight: 900, margin: '28px 0', transform: `scale(${or})`, ...stroke}}>OR</div>
        <OptionCard letter="B" text={v.b} color="#2e7de8" delay={30} />
        <div style={{marginTop: 90, opacity: foot, color: '#fff', fontSize: 52, fontWeight: 900, ...stroke}}>COMMENT <span style={{color: '#e8402e'}}>A</span> OR <span style={{color: '#2e7de8'}}>B</span></div>
        <div style={{marginTop: 18, opacity: foot * 0.9, color: '#ddd', fontSize: 36, fontWeight: 700}}>Most votes decides Episode {ep + 1}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Recap: React.FC<{r: Render; T: number; choice: string}> = ({r, T, choice}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f - 12, fps: FPS, config: {damping: 8, stiffness: 260}});
  return (
    <AbsoluteFill>
      <Frozen r={r} T={T} dim={0.35} gray />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', fontFamily: font, textAlign: 'center'}}>
        <div style={{color: '#fff', fontSize: 54, fontWeight: 900, letterSpacing: 8, ...stroke}}>YOU CHOSE</div>
        <div style={{marginTop: 20, padding: '10px 50px', border: '12px solid #ffd23a', borderRadius: 30, color: '#ffd23a', fontSize: 140, fontWeight: 900, transform: `rotate(-6deg) scale(${2 - s})`, opacity: s, ...stroke}}>{choice}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const F = (s: number) => Math.round(s * FPS);
export const VOTE_LEN = 6.8;

export const EpisodeComp: React.FC<{e: Ep}> = ({e}) => {
  const voteAt = e.length - VOTE_LEN;
  const storyStart = e.recap ? 2.5 : e.earlier ? e.earlier[1] : 0;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Audio src={staticFile(`audio/ep${e.n}.wav`)} />
      {e.recap && <Sequence durationInFrames={F(2.5)}><Recap r={e.recap.r} T={e.recap.T} choice={e.recap.choice} /></Sequence>}
      {e.shots.map((s, i) => <Sequence key={i} from={F(s.from)} durationInFrames={F(s.to) - F(s.from)}><ShotView shot={s} /></Sequence>)}
      {e.earlier && <Sequence from={F(e.earlier[0])} durationInFrames={F(e.earlier[1] - e.earlier[0])}><Earlier /></Sequence>}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 58%, rgba(0,0,0,.5) 100%)'}} />
      <Sequence from={F(e.hud[0])} durationInFrames={F(e.hud[1] - e.hud[0])}><Hud left0={e.hud[2]} /></Sequence>
      <Sequence from={F(storyStart)} durationInFrames={F(3.2)}><TitleChip ep={e.n} title={e.title} /></Sequence>
      {e.subs.map(([a, b, txt], i) => <Sequence key={i} from={F(a)} durationInFrames={F(b) - F(a)}><Subtitle text={txt} len={F(b) - F(a)} /></Sequence>)}
      {(e.flashes ?? []).map(([at, c], i) => <Sequence key={i} from={F(at) - 6} durationInFrames={15}><Flash color={c} /></Sequence>)}
      <Sequence from={F(voteAt)}><VoteCard v={e.vote} ep={e.n} /></Sequence>
    </AbsoluteFill>
  );
};

export const SERIES: Ep[] = [
  {
    n: 1, title: 'THE NAP', length: 62.1, earlier: [2.8, 4.3], hud: [4.3, 55.3, 7199],
    shots: [{from: 0, to: 2.8, r: yardHook}, {from: 4.3, to: 55.3, r: ep1Class}],
    subs: [
      [0.3, 2.7, '"Going *somewhere?*"'],
      [4.5, 8.2, '*Detention.* Two hours.'], [8.5, 12.2, 'Mr. Grimes is *asleep.*'],
      [12.7, 16.7, 'For something I *didn\'t do.*'],
      [17.1, 20.9, 'DEV|"The janitor\'s CCTV saw who *really* did it."'],
      [21.2, 24.9, 'DEV|"But the footage gets *wiped at 5.*"'],
      [25.5, 29.1, 'Two hours in here. We\'ll be *too late.*'],
      [29.9, 32.7, '*Kai* is awake...'], [33.0, 36.5, 'KAI|"Go. I won\'t *tell.*"'],
      [37.1, 41.2, 'Don\'t. Make. A *sound.*'], [41.5, 47.0, 'Tiptoe. *Slowly.*'],
      [47.3, 49.0, '*CRACK.*'], [49.9, 55.2, 'His *eye* opens...'],
    ],
    flashes: [[2.8], [47.3, '#ffd23a']],
    vote: {T: 54.9, r: ep1Class, q: 'His eye is OPEN.', a: 'FREEZE', b: 'RUN FOR THE DOOR'},
  },
  {
    n: 2, title: 'THE HALLWAY', length: 61.8, hud: [2.5, 55.0, 7148],
    recap: {choice: 'FREEZE', T: 54.9, r: ep1Class},
    shots: [{from: 2.5, to: 17.5, r: ep2Class}, {from: 17.5, to: 55.0, r: ep2Hall}],
    subs: [
      [2.7, 6.4, 'Don\'t. *Move.*'], [6.6, 9.0, '...he\'s still *asleep.*'], [9.3, 12.9, 'The door. *Now.*'], [13.3, 17.3, 'The door *creaks...*'],
      [17.7, 22.3, 'Corridor\'s *clear.*'], [22.7, 27.3, 'The trophy case I "*broke*."'], [27.7, 31.9, 'A *camera*... pointing right at it.'],
      [32.2, 36.9, 'Its cable runs to the *janitor\'s* room.'], [37.2, 41.9, 'The *CCTV room.* Right there.'],
      [42.2, 44.5, '*JANITOR!*'], [44.7, 48.5, 'He hasn\'t *seen* me... yet.'], [48.7, 52.3, '*Footsteps.* Coming this way.'], [52.6, 54.9, 'Hide... or *bluff?*'],
    ],
    flashes: [[17.5]],
    vote: {T: 54.6, r: ep2Hall, q: 'The janitor is coming.', a: 'HIDE', b: 'ACT NORMAL'},
  },
  {
    n: 3, title: 'THE TAPE', length: 62.8, hud: [2.5, 56.0, 7095],
    recap: {choice: 'HIDE', T: 54.6, r: ep2Hall},
    shots: [{from: 2.5, to: 18.0, r: ep3Hall}, {from: 18.0, to: 41.5, r: ep3Closet}, {from: 41.5, to: 56.0, r: ep3Yard}],
    subs: [
      [2.7, 4.6, 'Into the *alcove.*'], [4.8, 7.2, 'Hold your *breath.*'], [7.4, 9.1, 'He *stopped.*'], [9.3, 12.0, '...and *keeps walking.*'],
      [12.2, 14.5, 'He left the door *open.*'], [14.7, 17.9, 'The *CCTV room.*'],
      [18.2, 21.0, 'Monitors... *everywhere.*'], [21.2, 24.9, 'CAM 3. *Trophy case.*'], [25.2, 28.4, 'Lunchtime. *12:41.*'], [28.5, 31.8, 'Someone *smashes* it...'],
      [32.1, 35.4, '*KAI?!*'], [35.6, 38.4, 'Save it. *NOW.*'], [38.6, 40.0, 'Footsteps. He\'s *back!*'], [40.1, 41.4, 'The *exit!*'],
      [41.8, 44.8, '*RUN.*'], [45.0, 47.9, 'The gate. *Almost there...*'], [48.6, 51.9, '"Going *somewhere?*"'], [52.1, 55.9, 'The *proof* is in my hand.'],
    ],
    flashes: [[18.0], [41.5], [48.3, '#ffd23a']],
    vote: {T: 55.1, r: ep3Yard, q: 'The principal caught you.', a: 'SHOW HER THE TAPE', b: 'RUN FOR IT'},
  },
];
