import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Person, Look} from '../det/Person';
import {CamRig, useCanvasTex} from '../det/util';

const seeded = (n: number) => { let s = n * 9301 + 49297; return () => ((s = (s * 9301 + 49297) % 233280) / 233280); };

const COATS = ['#4a4f58', '#5c4a3a', '#2f3a45', '#6a5a48', '#3b3b40', '#7a3a32', '#4c5a4a', '#8a7a62'];
const SKINS = ['#e9bf9a', '#d9a97c', '#f0cdaa', '#c99668', '#e2b48c'];
const HAIR = ['#2a1d14', '#4a3524', '#8a8a8a', '#171210', '#5c4a30'];

const Facade: React.FC<{w: number; h: number; color: string; seed: number}> = ({w, h, color, seed}) => {
  const tex = useCanvasTex(256, 256, (g) => {
    const r = seeded(seed);
    g.fillStyle = color; g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.05})`; g.fillRect(r() * 256, r() * 256, 6 + r() * 30, 4 + r() * 20); }
    for (let y = 14; y < 250; y += 32) for (let x = 12; x < 250; x += 32) {
      const lit = r() > 0.55;
      g.fillStyle = lit ? '#f1c76a' : '#2a303a'; g.fillRect(x, y, 18, 22);
      g.fillStyle = 'rgba(0,0,0,0.5)'; g.fillRect(x + 8, y, 2, 22);
    }
  }, [Math.max(1, Math.round(w / 8)), Math.max(1, Math.round(h / 8))]);
  return <mesh position={[0, h / 2, 0]}><boxGeometry args={[w, h, 6]} /><meshStandardMaterial map={tex} roughness={0.95} /></mesh>;
};

const Banner: React.FC<{x: number; y: number; z: number; h?: number}> = ({x, y, z, h = 5}) => (
  <group position={[x, y, z]}>
    <mesh><boxGeometry args={[2.2, h, 0.08]} /><meshStandardMaterial color="#b3202a" roughness={0.8} /></mesh>
    <mesh position={[0, h * 0.12, 0.05]}><boxGeometry args={[1.3, 0.35, 0.02]} /><meshStandardMaterial color="#f2d36b" /></mesh>
  </group>
);

export const BucharestScene: React.FC<{t: number}> = ({t}) => {
  const r = seeded(7);
  const crowd = Array.from({length: 90}, (_, i) => {
    const row = Math.floor(i / 10), col = i % 10;
    const x = (col - 4.5) * 2.1 + (r() - 0.5) * 1.3 + (row % 2 ? 0.8 : 0);
    const z = -3 - row * 2.3 + (r() - 0.5) * 1.1;
    const coat = COATS[Math.floor(r() * COATS.length)];
    const look: Look = {skin: SKINS[Math.floor(r() * SKINS.length)], top: coat, pants: '#2c2c34', shirt: '#d8d2c4', hair: (['short', 'cap', 'bun', 'bald', 'short'] as const)[Math.floor(r() * 5)], hairColor: HAIR[Math.floor(r() * HAIR.length)], height: 0.9 + r() * 0.2, build: 0.95 + r() * 0.2, mustache: r() > 0.7};
    return {x, z, look, jig: r() * 6, lean: (r() - 0.5) * 0.1};
  });
  return (
    <>
      <color attach="background" args={['#9aa0ad']} />
      <fog attach="fog" args={['#9aa0ad', 18, 110]} />
      <hemisphereLight args={['#cfd6e4', '#4a4540', 1.1]} />
      <directionalLight position={[-12, 22, 14]} intensity={2.2} color="#ffe2b8" castShadow />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -30]}><planeGeometry args={[160, 160]} /><meshStandardMaterial color="#6c6c72" roughness={1} /></mesh>
      {/* party headquarters with balcony */}
      <group position={[0, 0, -56]}>
        <Facade w={46} h={22} color="#b9b3a6" seed={3} />
        <mesh position={[0, 11.5, 3.6]}><boxGeometry args={[9, 0.5, 3.4]} /><meshStandardMaterial color="#9a948a" /></mesh>
        <mesh position={[0, 12.7, 5.2]}><boxGeometry args={[9, 2.2, 0.25]} /><meshStandardMaterial color="#8a857c" /></mesh>
        <Banner x={-14} y={14} z={3.2} h={9} /><Banner x={14} y={14} z={3.2} h={9} />
      </group>
      {/* apartment blocks on both sides */}
      {[-1, 1].map((s) => [0, 1, 2].map((k) => (
        <group key={`${s}${k}`} position={[s * (34 + k * 2), 0, -12 - k * 20]} rotation={[0, -s * 0.18, 0]}><Facade w={12} h={20 + k * 5} color={k % 2 ? '#a79f92' : '#8f9199'} seed={10 + k + (s > 0 ? 5 : 0)} /></group>
      )))}
      {/* the speaker on the balcony */}
      <Person look={{skin: '#e2b48c', top: '#2c2c32', pants: '#2c2c32', shirt: '#e8e4d8', hair: 'short', hairColor: '#4a4846', height: 0.9}} pos={[0, 11.75, -51.8]} rotY={0} pose={{talk: 0.5, armL: [-0.5, 0, 0.4, -0.9], armR: [-0.2, 0, 0.1, -0.3]}} />
      {crowd.map((c, i) => (
        <Person key={i} look={c.look} pos={[c.x, 0, c.z]} rotY={Math.PI + Math.sin(t + c.jig) * 0.04} pose={{lean: c.lean, armL: i % 7 === 0 ? [-2.6, 0, 0.25, -0.6] : undefined, headX: -0.18}} />
      ))}
      {/* foreground: two people next to you */}
      <Person look={{...crowd[3].look, top: '#5a3a30', hair: 'cap', height: 1.02}} pos={[-1.05, 0, 1.2]} rotY={Math.PI - 0.15} pose={{headX: -0.25}} />
      <Person look={{...crowd[8].look, top: '#3a4a5a', hair: 'bun', hairColor: '#2a1d14', height: 0.92}} pos={[1.15, 0, 0.9]} rotY={Math.PI + 0.2} pose={{headX: -0.25}} />
    </>
  );
};

export const PovStill: React.FC = () => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig(); const t = f / 30;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <ThreeCanvas width={width} height={height} shadows={{type: THREE.PCFShadowMap}} gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping}}>
        <CamRig t={t} pos={[0, 1.62, 2.6]} look={[0, 6.2, -50]} fov={68}><group /></CamRig>
        <BucharestScene t={t} />
      </ThreeCanvas>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,.55) 100%)'}} />
      <div style={{position: 'absolute', top: 110, left: 0, right: 0, textAlign: 'center', fontFamily: 'Arial Black, Arial, sans-serif', color: '#fff', textShadow: '0 4px 0 #000, 0 0 24px #000', opacity: interpolate(f, [0, 10], [0, 1], {extrapolateRight: 'clamp'})}}>
        <div style={{fontSize: 44, letterSpacing: 8, color: '#f0c030'}}>BUCHAREST, ROMANIA</div>
        <div style={{fontSize: 96, lineHeight: 1.05, fontWeight: 900}}>DECEMBER 21, 1989</div>
        <div style={{fontSize: 58, fontWeight: 900, marginTop: 24}}>You are a <span style={{color: '#f0c030'}}>factory worker.</span></div>
      </div>
    </AbsoluteFill>
  );
};
