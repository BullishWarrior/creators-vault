import React, {useMemo} from 'react';
import {registerRoot, Composition, AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import motion from './motion.json';

const V = (a) => new THREE.Vector3(...a);
const UP = new THREE.Vector3(0, 1, 0);
const INK = '#15101c', OUT = 0.009;
const ramp = (() => { const t = new THREE.DataTexture(new Uint8Array([105,105,105,255, 185,185,185,255, 255,255,255,255]), 3, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const Toon = ({c}) => <meshToonMaterial color={c} gradientMap={ramp}/>;
const Ink = () => <meshBasicMaterial color={INK} side={THREE.BackSide}/>;

// every part is drawn twice: the cel-shaded surface, then a slightly larger black back face as the outline
const Ball = ({p=[0,0,0], r, c, s=[1,1,1], line=true, rot}) => <group position={p} scale={s} rotation={rot}>
  <mesh castShadow><sphereGeometry args={[r, 28, 20]}/><Toon c={c}/></mesh>
  {line && <mesh scale={s.map(v => 1+OUT/(r*v))}><sphereGeometry args={[r, 28, 20]}/><Ink/></mesh>}
</group>;
const Bone = ({a, b, r1, r2, c, joint=true, stripe}) => {
  const d = b.clone().sub(a), len = d.length(); const q = new THREE.Quaternion().setFromUnitVectors(UP, d.normalize());
  const mid = a.clone().add(b).multiplyScalar(0.5);
  return <>
    <group position={mid} quaternion={q}>
      <mesh castShadow><cylinderGeometry args={[r2, r1, len, 20, 1, true]}/><Toon c={c}/></mesh>
      <mesh><cylinderGeometry args={[r2+OUT, r1+OUT, len, 20, 1, true]}/><Ink/></mesh>
      {stripe && <mesh position={[0, -len*0.36, 0]}><cylinderGeometry args={[r2*1.08, r2*1.14, len*0.14, 20, 1, true]}/><Toon c={stripe}/></mesh>}
    </group>
    {joint && <><Ball p={a} r={r1*0.99} c={c} line={false}/><Ball p={b} r={r2*0.99} c={c} line={false}/></>}
  </>;
};
const Lathe = ({pts, c, s=[1,1,1], p=[0,0,0]}) => {
  const g = useMemo(() => new THREE.LatheGeometry(pts.map(([r,y]) => new THREE.Vector2(r,y)), 36), [pts]);
  return <group position={p} scale={s}><mesh castShadow geometry={g}><Toon c={c}/></mesh><mesh geometry={g} scale={[1.07, 1.015, 1.09]}><Ink/></mesh></group>;
};

const HEAD = [[0,-0.135],[0.045,-0.128],[0.082,-0.095],[0.105,-0.04],[0.115,0.02],[0.112,0.075],[0.09,0.118],[0.05,0.14],[0,0.146]];
const TORSO_M = [[0.0,-0.03],[0.145,0.0],[0.14,0.14],[0.165,0.3],[0.2,0.42],[0.17,0.5],[0.07,0.545],[0,0.55]];
const TORSO_F = [[0.0,-0.03],[0.15,0.0],[0.115,0.14],[0.14,0.27],[0.16,0.36],[0.135,0.44],[0.06,0.49],[0,0.5]];

const CAST = [
  {name:'rex', skin:'#8d5a3b', top:'#9e2b3a', sleeve:'#eadfca', cuff:'#9e2b3a', pants:'#4b5238', shoe:'#eceae4', hair:'#1b1210', iris:'#4a2c17', lip:'#6e3b30',
   torso:TORSO_M, spine:0.5, sh:0.2, hw:0.095, upper:0.3, fore:0.27, thigh:0.44, shin:0.43, neck:0.09, head:1.02},
  {name:'nova', skin:'#b57a55', top:'#6a4bc4', sleeve:'#6a4bc4', cuff:'#f4c542', pants:'#e8dcc0', shoe:'#2f8f8a', hair:'#3a1f17', iris:'#2f6a4f', lip:'#a8434a',
   torso:TORSO_F, spine:0.44, sh:0.155, hw:0.078, upper:0.25, fore:0.23, thigh:0.37, shin:0.36, neck:0.08, head:0.98},
];

const Face = ({L, e}) => { const [bl, br, jaw, smile, puck] = e; const open = Math.max(0, jaw-0.04); return <group>
  {[-1,1].map(d => { const lid = 1 - 0.9*(d<0 ? br : bl); return <group key={d} position={[d*0.044, 0.012, 0.102]} rotation={[0, d*0.3, d*0.07]}>
    <group scale={[1, lid, 1]}>
    <Ball r={0.024} c="#fbf7f0" s={[1.15, 0.72, 0.45]} line={false}/>
    <Ball p={[-d*0.002, -0.001, 0.0095]} r={0.0115} c={L.iris} s={[1,1,0.4]} line={false}/>
    <Ball p={[-d*0.002, -0.001, 0.0135]} r={0.0058} c={INK} s={[1,1,0.4]} line={false}/>
    <mesh position={[0.004, 0.004, 0.0165]}><sphereGeometry args={[0.0025, 8, 8]}/><meshBasicMaterial color="#fff"/></mesh>
    <mesh position={[0, 0.0015, 0.012]} scale={[1, 0.62, 1]}><torusGeometry args={[0.027, 0.0036, 6, 24, Math.PI]}/><meshBasicMaterial color={INK}/></mesh>
    </group>
    <mesh position={[0, 0.037+open*0.02, 0.008]} rotation={[0,0,Math.PI/2 - d*0.12]}><capsuleGeometry args={[0.0048, 0.036, 4, 8]}/><meshBasicMaterial color={L.hair}/></mesh>
  </group>; })}
  <mesh position={[0, -0.022, 0.115]} rotation={[0.25,0,0]} scale={[1,1,0.8]}><coneGeometry args={[0.017, 0.055, 10]}/><Toon c={L.skin}/></mesh>
  {open>0.05 && <Ball p={[0, -0.074, 0.094]} r={0.02} c="#3d1216" s={[1.2-puck*0.4, Math.min(1.1, open*2.6), 0.4]} line={false}/>}
  <Ball p={[0, -0.064+smile*0.002, 0.096+puck*0.008]} r={0.027} c={L.lip} s={[1+smile*0.35-puck*0.4, 0.3+puck*0.2, 0.45]} line={false}/>
  <Ball p={[0, -0.078-open*0.05, 0.092+puck*0.008]} r={0.022} c={L.lip} s={[1+smile*0.3-puck*0.35, 0.34+puck*0.2, 0.45]} line={false}/>
  {smile>0.25 && [-1,1].map(d => <Ball key={'s'+d} p={[d*(0.028+smile*0.008), -0.066+smile*0.006, 0.095]} r={0.006} c={L.lip} line={false}/>)}
  {[-1,1].map(d => <Ball key={d} p={[d*0.114, 0.0, 0]} r={0.028} c={L.skin} s={[0.55,1,0.7]}/>)}
</group>; };

const Hair = ({name, c}) => <group>
  <group rotation={[-0.62, 0, 0]} position={[0, 0.02, -0.004]}>
    <mesh castShadow><sphereGeometry args={[0.126, 32, 20, 0, Math.PI*2, 0, 1.55]}/><meshToonMaterial color={c} gradientMap={ramp} side={THREE.DoubleSide}/></mesh>
  </group>
  {name==='rex' ? <><Lathe c={c} pts={[[0,0],[0.1,0],[0.104,0.085],[0.085,0.11],[0,0.115]]} p={[0, 0.09, -0.008]}/>
      {[-0.06,-0.02,0.02,0.06].map((x,i) => <Ball key={x} p={[x, 0.2+(i%2)*0.008, 0.03]} r={0.033} c={c}/>)}</>
    : <>{[-1,1].map(d => <Ball key={d} p={[d*0.098, 0.15, -0.02]} r={0.078} c={c}/>)}
      {[-1,1].map(d => <Ball key={'t'+d} p={[d*0.072, 0.098, 0.0]} r={0.022} c="#f4c542"/>)}
      {[-1,1].map(d => <mesh key={'r'+d} position={[d*0.118, -0.045, 0.01]}><torusGeometry args={[0.022, 0.004, 8, 24]}/><meshBasicMaterial color="#f4c542"/></mesh>)}</>}
</group>;

const CHAINS = [[0,1,2,3,4],[0,5,6,7,8],[0,9,10,11,12],[0,13,14,15,16],[0,17,18,19,20]];
const Hand = ({wrist, elbow, pts, side, L}) => {
  let j;
  if (pts) { j = Array.from({length:21}, (_, i) => V([pts[i*3], pts[i*3+1], pts[i*3+2]]).multiplyScalar(1.15).add(wrist)); }
  else { // not visible in the source: relaxed hand continuing the forearm
    const d = wrist.clone().sub(elbow).normalize(); const n = d.clone().cross(V([0,0,1])).normalize();
    j = [wrist]; [-2,-1,0,1,2].forEach(k => [0.035, 0.065, 0.085, 0.102].forEach(r => j.push(wrist.clone().addScaledVector(d, r*(k===-2?0.75:1)).addScaledVector(n, k*side*0.012*(0.4+r*8)))));
  }
  const rad = (i) => i===0 ? 0.03 : [0.017,0.013,0.011,0.009][(i-1)%4];
  return <>
    {CHAINS.map((ch, c) => ch.slice(1).map((v, k) => <Bone key={c+'-'+k} a={j[ch[k]]} b={j[v]} r1={k ? rad(ch[k]) : 0.019} r2={rad(v)} c={L.skin} joint={false}/>))}
    {j.map((p, i) => <Ball key={i} p={p} r={rad(i)} c={L.skin} line={i>0 && i%4===0}/>)}
    {[5,9,13].map(i => <Bone key={'p'+i} a={j[i]} b={j[i+4]} r1={0.017} r2={0.017} c={L.skin} joint={false}/>)}
  </>;
};

const Dancer = ({L, data, f}) => {
  const raw = data.j[f].map(V); // nose, ears, shoulders, elbows, wrists, index, hips, knees, ankles, toes
  const [nose, earL, earR, shL, shR, elL, elR, wrL, wrR, inL, inR, hipL, hipR, knL, knR, anL, anR, toeL, toeR] = raw;
  const dir = (a, b) => b.clone().sub(a).normalize();
  const go = (p, a, b, len) => p.clone().addScaledVector(dir(a, b), len);
  const hipMid = hipL.clone().add(hipR).multiplyScalar(0.5), shMid = shL.clone().add(shR).multiplyScalar(0.5);
  const up = dir(hipMid, shMid);
  const across = shL.clone().sub(shR); across.addScaledVector(up, -across.dot(up)).normalize();
  const fwd = across.clone().cross(up).normalize();
  const qT = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(across, up, fwd));

  const root = V([0,0,0]);
  const chest = root.clone().addScaledVector(up, L.spine*0.83);
  const shoulder = [1,-1].map(d => chest.clone().addScaledVector(across, d*L.sh));
  const elbow = [go(shoulder[0], shL, elL, L.upper), go(shoulder[1], shR, elR, L.upper)];
  const wrist = [go(elbow[0], elL, wrL, L.fore), go(elbow[1], elR, wrR, L.fore)];
  const hand = [go(wrist[0], wrL, inL, 0.045), go(wrist[1], wrR, inR, 0.045)];
  const hipAxis = dir(hipR, hipL);
  const hip = [1,-1].map(d => root.clone().addScaledVector(hipAxis, d*L.hw));
  const knee = [go(hip[0], hipL, knL, L.thigh), go(hip[1], hipR, knR, L.thigh)];
  const ankle = [go(knee[0], knL, anL, L.shin), go(knee[1], knR, anR, L.shin)];
  const feet = [[anL, toeL], [anR, toeR]].map(([a,t], i) => { const d = dir(a,t); d.y *= 0.35; return ankle[i].clone().addScaledVector(d.normalize(), 0.13); });
  const lift = 0.075 - Math.min(ankle[0].y, ankle[1].y, feet[0].y+0.02, feet[1].y+0.02);

  // head facing comes from the ears and nose
  const earMid = earL.clone().add(earR).multiplyScalar(0.5);
  const hx = dir(earR, earL); const hz = nose.clone().sub(earMid); hz.addScaledVector(hx, -hz.dot(hx)).normalize();
  const hy = hz.clone().cross(hx).normalize(); hy.y = Math.max(hy.y, 0.4); hy.normalize();
  hz.addScaledVector(hy, -hz.dot(hy)).normalize(); hx.copy(hy.clone().cross(hz));
  const qH = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(hx, hy, hz)).slerp(qT, 0.2);
  const neckBase = root.clone().addScaledVector(up, L.spine*0.98);
  const headPos = neckBase.clone().addScaledVector(up, L.neck+0.09);

  return <group position={[data.x[f], lift + (data.y ? data.y[f] : 0), data.z[f]]}>
    <group quaternion={qT}>
      <Lathe pts={L.torso} c={L.top} s={[1, 1, 0.68]}/>
      <mesh position={[0, 0.02, 0]} scale={[1,1,0.7]}><cylinderGeometry args={[0.15, 0.152, 0.05, 28, 1, true]}/><Toon c={L.cuff}/></mesh>
      {L.name==='rex' ? <mesh position={[0, L.spine*0.52, 0.121]}><boxGeometry args={[0.014, L.spine*0.72, 0.012]}/><meshBasicMaterial color={L.sleeve}/></mesh>
        : [-1,1].map(d => <mesh key={d} position={[d*0.035, L.spine*0.68, 0.11]}><capsuleGeometry args={[0.006, 0.13, 4, 8]}/><meshBasicMaterial color="#f4f1ea"/></mesh>)}
    </group>
    <Bone a={hip[0]} b={hip[1]} r1={0.078} r2={0.078} c={L.pants}/>
    {[0,1].map(i => <React.Fragment key={'leg'+i}>
      <Bone a={hip[i]} b={knee[i]} r1={0.084} r2={0.068} c={L.pants}/>
      <Bone a={knee[i]} b={ankle[i]} r1={0.074} r2={0.052} c={L.pants}/>
      <Bone a={ankle[i]} b={feet[i]} r1={0.066} r2={0.052} c={L.shoe}/>
    </React.Fragment>)}
    {[0,1].map(i => <React.Fragment key={'arm'+i}>
      <Bone a={shoulder[i]} b={elbow[i]} r1={0.07} r2={0.05} c={L.sleeve}/>
      <Bone a={elbow[i]} b={wrist[i]} r1={0.05} r2={0.036} c={L.sleeve} stripe={L.cuff}/>
      <Hand wrist={wrist[i]} elbow={elbow[i]} pts={data.h[i][f]} side={i?-1:1} L={L}/>
    </React.Fragment>)}
    <Bone a={neckBase} b={headPos} r1={0.048} r2={0.044} c={L.skin} joint={false}/>
    <group position={headPos} quaternion={qH} scale={L.head*1.06}>
      <Lathe pts={HEAD} c={L.skin} s={[0.98, 1, 1]}/><Face L={L} e={data.f[f]}/><Hair name={L.name} c={L.hair}/>
    </group>
  </group>;
};

const Block = ({p, s, c, line=true, rot}) => <group position={p} rotation={rot}>
  <mesh receiveShadow><boxGeometry args={s}/><Toon c={c}/></mesh>
  {line && <lineSegments><edgesGeometry args={[new THREE.BoxGeometry(...s)]}/><lineBasicMaterial color={INK}/></lineSegments>}
</group>;
const Room = ({f}) => <group>
  <Block p={[0, -0.05, -0.5]} s={[9, 0.1, 7]} c="#9a7258" line={false}/>
  <Block p={[0, 2, -2.3]} s={[9, 4.4, 0.1]} c="#c9b79a" line={false}/>
  <Block p={[0, 0.07, -2.22]} s={[9, 0.14, 0.04]} c="#e9ddc6"/>
  {/* door */}
  <Block p={[0.05, 1.0, -2.22]} s={[0.86, 2.0, 0.06]} c="#6f4632"/>
  {[[1.45,0.6],[0.55,0.62]].map(([y,h]) => <Block key={y} p={[0.05, y, -2.18]} s={[0.6, h, 0.02]} c="#835640"/>)}
  <Ball p={[0.36, 1.0, -2.14]} r={0.035} c="#e8c25a"/>
  {/* window */}
  <Block p={[-1.15, 1.55, -2.22]} s={[0.8, 0.95, 0.05]} c="#e9ddc6"/><Block p={[-1.15, 1.55, -2.18]} s={[0.68, 0.83, 0.02]} c="#8fc3df"/>
  <Block p={[-1.15, 1.55, -2.16]} s={[0.035, 0.83, 0.02]} c="#e9ddc6" line={false}/><Block p={[-1.15, 1.55, -2.16]} s={[0.68, 0.035, 0.02]} c="#e9ddc6" line={false}/>
  {/* poster and plant */}
  <Block p={[1.2, 1.65, -2.22]} s={[0.55, 0.75, 0.04]} c="#b3202f"/><Ball p={[1.2, 1.7, -2.19]} r={0.17} c="#f4c542" s={[1,1,0.1]}/>
  <Block p={[1.25, 0.18, -1.9]} s={[0.28, 0.36, 0.28]} c="#a4503a"/>
  {[[1.25,0.58,0.19],[1.12,0.46,0.13],[1.39,0.5,0.15]].map(([x,y,r]) => <Ball key={x} p={[x,y,-1.9]} r={r} c="#46744a"/>)}
  {/* ceiling fan */}
  <group position={[-0.75, 2.45, -1.2]} rotation={[0, f*0.09, 0]}>
    <Ball r={0.1} c="#5b4a44" s={[1,0.6,1]}/>
    {[0,1,2,3,4].map(i => <group key={i} rotation={[0, i*Math.PI*2/5, 0]}><Block p={[0.34, 0, 0]} s={[0.46, 0.02, 0.13]} c="#6f4632"/></group>)}
  </group>
</group>;

const Dance = () => {
  const frame = useCurrentFrame(); const {width, height} = useVideoConfig();
  const f = Math.min(frame, motion[0].x.length-1);
  return <AbsoluteFill style={{background:'#c9b79a'}}>
    <ThreeCanvas width={width} height={height} shadows="soft" flat camera={{fov:30, position:[0, 1.17, 5], near:0.1, far:30}} onCreated={({camera}) => camera.lookAt(0, 1.17, 0)}>
      <ambientLight intensity={1.25}/>
      <directionalLight position={[2.5, 4, 3.5]} intensity={2.0} color="#fff1da" castShadow shadow-mapSize={[2048,2048]} shadow-camera-left={-3} shadow-camera-right={3} shadow-camera-top={3} shadow-camera-bottom={-3} shadow-normalBias={0.02}/>
      <directionalLight position={[-3, 2, -1]} intensity={0.6} color="#9db4ff"/>
      <Room f={f}/>
      {CAST.map((L,i) => <Dancer key={L.name} L={L} data={motion[i]} f={f}/>)}
    </ThreeCanvas>
    {/* comic print texture: halftone dots and darkened corners */}
    <AbsoluteFill style={{backgroundImage:'radial-gradient(rgba(20,10,30,0.33) 1.6px, transparent 2px)', backgroundSize:'9px 9px', mixBlendMode:'multiply',
      maskImage:'radial-gradient(ellipse at 50% 55%, transparent 35%, black 90%)'}}/>
    <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 55%, transparent 52%, rgba(15,8,25,0.6) 100%)'}}/>
    <Audio src={staticFile('song.m4a')}/>
  </AbsoluteFill>;
};

registerRoot(() => <Composition id="dance" component={Dance} durationInFrames={motion[0].x.length} fps={30} width={1080} height={1920}/>);
