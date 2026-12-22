import React, {useMemo} from 'react';
import {useCurrentFrame, useVideoConfig, spring} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

const M = ({c, r=0.65, m=0, ...p}) => <meshStandardMaterial color={c} roughness={r} metalness={m} {...p}/>;
const Mesh = ({children, ...p}) => <mesh castShadow receiveShadow {...p}>{children}</mesh>;
const Ball = ({r=1, c, p, s, rough, ...o}) => <Mesh position={p} scale={s} {...o}><sphereGeometry args={[r, 40, 28]}/><M c={c} r={rough}/></Mesh>;
const Cap = ({r, len, c, p, rot, s}) => <Mesh position={p} rotation={rot} scale={s}><capsuleGeometry args={[r, len, 10, 24]}/><M c={c}/></Mesh>;
const Box = ({w, h, d, rad=0.15, c, p, rot, rough}) => {
  const g = useMemo(() => new RoundedBoxGeometry(w, h, d, 4, Math.min(rad, w/2.01, h/2.01, d/2.01)), [w,h,d,rad]);
  return <Mesh position={p} rotation={rot} geometry={g}><M c={c} r={rough}/></Mesh>;
};

const LOOK = {
  marcus:{skin:'#a96f4a', shirt:'#2f9e74', hair:'#2a1c17', pants:'#33406b'},
  dale:{skin:'#f0b890', shirt:'#d1443d', hair:'#a9773f', pants:'#3b3f4a'},
  fin:{skin:'#cc936a', shirt:'#4a5c88', hair:'#3f2c24', pants:'#2c3044'},
};
const HX=1.2, HY=1.13, HZ=1.09, HEAD=2.9;
const zAt = (x, y, out=0) => HZ*Math.sqrt(Math.max(0, 1-(x/HX)**2-((y-HEAD)/HY)**2)) + out;

const Arc = ({y, flip, w=0.34, tilt=0}) => <mesh position={[0, y, zAt(0,y,0.03)]} rotation={[flip?0.2:-0.2, 0, (flip?0:Math.PI)+tilt]}>
  <torusGeometry args={[w, 0.065, 10, 32, Math.PI]}/><M c="#3a1618"/></mesh>;

export const Person = ({kind='marcus', mood='neutral', talk=false, turn=0, pose}) => {
  const f = useCurrentFrame(); const L = LOOK[kind];
  const o = kind==='dale' ? 41 : kind==='fin' ? 77 : 0;
  const bob = Math.sin((f+o)/17)*0.05;
  const blink = (f+o) % 110 > 104;
  const open = talk ? 0.06 + Math.abs(Math.sin(f/3.1))*0.2 : 0;
  const brow = mood==='sad' ? 0.3 : mood==='smug' ? -0.22 : 0;
  const browY = 3.42 + (mood==='shock' ? 0.14 : 0);
  return <group rotation={[0, turn + Math.sin((f+o)/50)*0.05, 0]}>
    {!pose && [-0.42, 0.42].map(x => <group key={x}>
      <Cap r={0.29} len={0.85} c={L.pants} p={[x, -1.0, 0]}/>
      <Box w={0.72} h={0.36} d={1.05} rad={0.18} c="#1d2433" p={[x, -1.78, 0.2]}/>
    </group>)}
    {pose && pose.legs.map(([side, fwd, knee], i) => { const d = i ? 1 : -1; return <group key={i} position={[d*0.45+pose.x*0.6, -0.55+pose.y, 0]} rotation={[-fwd, 0, d*side]}>
      <Cap r={0.3} len={0.4} c={L.pants} p={[0, -0.3, 0]}/>
      <group position={[0, -0.65, 0]} rotation={[knee, 0, 0]}><Cap r={0.27} len={0.4} c={L.pants} p={[0, -0.3, 0]}/><Box w={0.7} h={0.36} d={1.05} rad={0.18} c="#1d2433" p={[0, -0.72, 0.2]}/></group>
    </group>; })}
    <group position={pose ? [pose.x, pose.y, 0] : [0, bob, 0]} rotation={[0, 0, pose ? pose.lean : 0]}>
      {pose && pose.arms.map(([side, fwd, elbow], i) => { const d = i ? 1 : -1; return <group key={i} position={[d*1.05, 1.05, 0]} rotation={[-fwd, 0, d*side]}>
        <Cap r={0.25} len={0.55} c={L.shirt} p={[0, -0.4, 0]}/>
        <group position={[0, -0.8, 0]} rotation={[-elbow, 0, 0]}><Cap r={0.22} len={0.45} c={L.shirt} p={[0, -0.33, 0]}/><Ball r={0.28} c={L.skin} p={[0, -0.82, 0]}/></group>
      </group>; })}
      <Cap r={0.88} len={0.75} c={L.shirt} p={[0, 0.42, 0]} s={[1.12, 1, 0.8]}/>
      {!pose && [-1, 1].map(d => <group key={d}>
        <Cap r={0.24} len={1.2} c={L.shirt} p={[d*1.2, 0.35, 0]} rot={[0, 0, d*0.2]}/>
        <Ball r={0.27} c={L.skin} p={[d*1.38, -0.55, 0.03]}/>
      </group>)}
      {kind==='marcus' && <>
        <Mesh position={[0, 1.6, 0]} rotation={[Math.PI/2+0.15, 0, 0]}><torusGeometry args={[0.55, 0.16, 14, 40]}/><M c="#247c5a"/></Mesh>
        {[-0.2, 0.2].map(x => <Cap key={x} r={0.035} len={0.5} c="#eef5f1" p={[x, 1.02, 0.74]}/>)}
      </>}
      {kind==='dale' && <><Box w={0.3} h={0.22} d={0.14} c="#ffc53d" p={[0, 1.4, 0.72]}/><Box w={0.36} h={1.15} d={0.1} rad={0.05} c="#ffc53d" p={[0, 0.72, 0.73]}/></>}
      {kind==='fin' && <><Box w={0.55} h={0.75} d={0.1} rad={0.05} c="#ffffff" p={[0, 1.05, 0.68]}/>
        {[-1,1].map(d => <Box key={d} w={0.14} h={0.85} d={0.1} rad={0.04} c="#354469" p={[d*0.32, 1.0, 0.73]} rot={[0,0,d*0.3]}/>)}</>}
      <Ball c={L.skin} p={[0, HEAD, 0]} s={[HX, HY, HZ]} rough={0.55}/>
      {[-1, 1].map(d => <Ball key={d} r={0.26} c={L.skin} p={[d*1.19, 2.85, 0]} s={[0.7, 1, 0.7]}/>)}
      <group position={[0, HEAD, 0]} rotation={[kind==='dale'?-0.42:-0.55, 0, 0]} scale={[HX*1.05, HY*1.06, HZ*1.06]}>
        <Mesh><sphereGeometry args={[1, 40, 24, 0, Math.PI*2, 0, 1.42]}/><M c={L.hair} r={0.85} side={THREE.DoubleSide}/></Mesh>
      </group>
      {kind==='marcus' && [[-0.6,3.9,0.45],[0,4.04,0.5],[0.6,3.9,0.45],[-0.3,3.98,-0.1],[0.35,3.98,-0.1]].map((p,i) => <Ball key={i} r={0.4} c={L.hair} p={p} rough={0.9}/>)}
      {kind==='dale' && <><Ball r={0.55} c={L.hair} p={[0.15, 3.98, 0.45]} s={[1.5, 0.75, 1]}/><Ball r={0.3} c={L.hair} p={[0.85, 3.88, 0.6]}/></>}
      {kind==='fin' && <Ball r={0.46} c={L.hair} p={[0, 4.1, -0.3]}/>}
      {[-0.43, 0.43].map(x => { const y=3.02, z=zAt(x,y); return blink
        ? <Box key={x} w={0.4} h={0.07} d={0.08} rad={0.03} c="#1d2433" p={[x, y, z+0.03]}/>
        : <group key={x} position={[x, y, z-0.06]}>
          <Ball r={mood==='shock'?0.3:0.25} c="#ffffff" p={[0,0,0]} s={[1,1.12,0.6]} rough={0.3}/>
          <Ball r={mood==='shock'?0.11:0.14} c="#1d2433" p={[x<0?0.03:-0.03, -0.01, 0.15]} s={[1,1.1,0.6]} rough={0.2}/>
          <mesh position={[x<0?0.09:0.03, 0.07, 0.25]}><sphereGeometry args={[0.04, 10, 10]}/><meshBasicMaterial color="#fff"/></mesh>
        </group>; })}
      {[-1,1].map(d => <Cap key={d} r={0.065} len={0.34} c={L.hair} p={[d*0.45, browY, zAt(0.45,browY,0.05)]} rot={[0, d*0.35, Math.PI/2 - d*brow]}/>)}
      <Ball r={0.15} c={L.skin} p={[0, 2.66, zAt(0,2.66,0.02)]}/>
      {[-0.72,0.72].map(x => <Ball key={x} r={0.17} c="#e0776a" p={[x, 2.52, zAt(x,2.52,-0.07)]} s={[1.2,0.7,0.5]} rough={1}/>)}
      {kind==='fin' && <group position={[0, 3.02, zAt(0.43,3.02,0.3)]}>
        {[-0.44,0.44].map(x => <mesh key={x} position={[x,0,0]}><torusGeometry args={[0.35, 0.045, 10, 36]}/><M c="#1d2433" m={0.4}/></mesh>)}
        <Box w={0.18} h={0.06} d={0.05} rad={0.02} c="#1d2433" p={[0,0.05,0]}/></group>}
      {kind==='dale' && [-1,1].map(d => <Cap key={d} r={0.11} len={0.32} c={L.hair} p={[d*0.24, 2.42, zAt(0.24,2.42,0.06)]} rot={[0,0,Math.PI/2-d*0.25]}/>)}
      {talk || mood==='shock' ? <Ball r={0.22} c="#4a1a1e" p={[0, 2.16, zAt(0,2.16,-0.06)]} s={[1, talk?0.3+open*4:1.2, 0.5]}/>
        : mood==='happy' ? <Arc y={2.28}/> : mood==='sad' ? <Arc y={2.02} flip w={0.28}/> : mood==='smug' ? <Arc y={2.26} w={0.3} tilt={0.3}/>
        : <Cap r={0.055} len={0.36} c="#3a1618" p={[0, 2.18, zAt(0,2.18,0.02)]} rot={[0,0,Math.PI/2]}/>}
    </group>
  </group>;
};

const Car = ({color='#3b6fd8', turn=-0.45}) => {
  const [body, glass] = useMemo(() => {
    const shape = (pts) => { const s = new THREE.Shape(); pts.forEach(([x,y],i) => s[i?'lineTo':'moveTo'](x/100, -y/100)); return s; };
    const ex = (pts, depth, bevel) => { const g = new THREE.ExtrudeGeometry(shape(pts), {depth, bevelEnabled:true, bevelSize:bevel, bevelThickness:bevel, bevelSegments:4}); g.translate(0,0,-depth/2); return g; };
    return [ex([[-265,35],[-258,-30],[-160,-50],[-95,-130],[-60,-145],[95,-145],[130,-128],[190,-52],[262,-35],[280,5],[275,35]], 1.9, 0.16),
      [ex([[-128,-56],[-78,-122],[-8,-122],[-8,-56]], 2.28, 0.03), ex([[18,-56],[18,-122],[92,-122],[145,-56]], 2.28, 0.03)]];
  }, []);
  return <group rotation={[0, turn, 0]}>
    <Mesh geometry={body}><M c={color} r={0.25} m={0.25}/></Mesh>
    {glass.map((g,i) => <Mesh key={i} geometry={g}><M c="#cdeaff" r={0.1} m={0.5}/></Mesh>)}
    {[-1.6, 1.65].map(x => [-1.12, 1.12].map(z => <group key={x+' '+z} position={[x, -0.45, z]}>
      <Mesh rotation={[Math.PI/2,0,0]}><cylinderGeometry args={[0.58, 0.58, 0.42, 36]}/><M c="#1d2433" r={0.8}/></Mesh>
      <Mesh rotation={[Math.PI/2,0,0]}><cylinderGeometry args={[0.28, 0.28, 0.48, 24]}/><M c="#d5dbe6" r={0.25} m={0.7}/></Mesh></group>))}
    {[-0.6, 0.6].map(z => <group key={z}><Ball r={0.17} c="#fff3b0" p={[2.78, 0.02, z]}/><Ball r={0.14} c="#d1443d" p={[-2.72, 0.05, z]}/></group>)}
  </group>;
};

const Floor = ({y, c}) => <mesh position={[0, y, -16]} rotation={[-Math.PI/2, 0, 0]} receiveShadow><planeGeometry args={[120, 50]}/><M c={c} r={0.95}/></mesh>;
const Backdrop = ({c}) => <mesh position={[0, 8, -40]}><planeGeometry args={[120, 70]}/><meshBasicMaterial color={c} toneMapped={false}/></mesh>;
const Tree = ({p}) => <group position={p}><Cap r={0.25} len={1.6} c="#8a5a3b" p={[0,1,0]}/><Ball r={1.4} c="#6fbf73" p={[0,3,0]}/><Ball r={1} c="#83cf7f" p={[0.9,2.4,0.4]}/></group>;

const LotSet = ({y}) => <group>
  <Backdrop c="#bfe3ff"/><Floor y={y} c="#a7b0c0"/>
  <group position={[0, y, -24]}>
    <Box w={20} h={8} d={3} c="#f3e9d8" p={[-4, 4, 0]}/><Box w={21} h={1} d={3.4} c="#d1443d" p={[-4, 8.4, 0]}/>
    {[-11,-6.5,-2,2.5].map(x => <Box key={x} w={3.8} h={4.6} d={0.2} c="#8fc7ea" p={[x, 2.8, 1.55]} rough={0.15}/>)}
    <Tree p={[10, 0, 2]}/><Tree p={[14.5, 0, -1]}/><Tree p={[-18, 0, 1]}/>
  </group>
  <group position={[0, y, -14]}>{[-12, 12].map(x => <Cap key={x} r={0.12} len={9} c="#6b7280" p={[x,4.6,0]}/>)}
    {Array.from({length:19}).map((_,i) => <Mesh key={i} position={[-11.4+i*1.27, 8.6 - Math.sin(i/18*Math.PI)*0.7, 0]} rotation={[Math.PI,0,0]}><coneGeometry args={[0.35, 0.8, 4]}/><M c={i%2?'#e5484d':'#ffc53d'}/></Mesh>)}</group>
  <mesh position={[13, 6.5, -38]}><sphereGeometry args={[1.8, 32, 32]}/><meshBasicMaterial color="#ffd66b" toneMapped={false}/></mesh>
</group>;

const OfficeSet = ({y, desk}) => <group>
  <Backdrop c="#efe6d4"/><Floor y={y} c="#c29a74"/>
  <group position={[0, y, -18]}>
    <Box w={60} h={18} d={0.5} c="#e9e0cd" p={[0, 9, -1]}/>
    <Box w={6.4} h={5} d={0.3} c="#ffffff" p={[-9.5, 7.5, -0.6]}/><Box w={5.8} h={4.4} d={0.1} c="#bfe3ff" p={[-9.5, 7.5, -0.4]}/>
    <Box w={0.2} h={4.4} d={0.2} c="#ffffff" p={[-9.5, 7.5, -0.3]}/><Box w={5.8} h={0.2} d={0.2} c="#ffffff" p={[-9.5, 7.5, -0.3]}/>
    {[[7,8.6,'#3b6fd8'],[10.5,7.4,'#e5484d']].map(([x,h,c]) => <group key={x}><Box w={2.8} h={2.2} d={0.2} c="#6f4e37" p={[x,h,-0.6]}/><Box w={2.3} h={1.7} d={0.1} c={c} p={[x,h,-0.45]}/></group>)}
    <Box w={1.6} h={1.4} d={1.6} rad={0.3} c="#c2643f" p={[13.5, 0.7, 2]}/>{[[13.5,2.6,2,1.1],[12.9,2,2.4,0.7],[14.2,2.2,2.2,0.8]].map(([x,h,z,r],i) => <Ball key={i} r={r} c="#4f9d69" p={[x,h,z]}/>)}
  </group>
  {desk && <group position={[1.3, y, -3]}><Box w={9.5} h={0.4} d={2.6} c="#8b5e3c" p={[0, 2.2, 0]}/><Box w={9} h={2} d={2.2} c="#a9744c" p={[0, 1, 0]}/>
    <Box w={2} h={1.3} d={0.15} c="#1d2433" p={[2.4, 3.3, 0]} rot={[0,-0.4,0]}/><Box w={1.4} h={0.08} d={1} c="#ffffff" p={[-1.5, 2.45, 0.3]}/></group>}
</group>;

const shade = (hex, k) => '#' + new THREE.Color(hex).multiplyScalar(k).getHexString();
const FlatSet = ({y, c}) => <group>
  <Backdrop c={c}/><Floor y={y} c={shade(c, 0.72)}/>
  <group position={[0, y, -22]}>{[[-15,7,3],[-9,3,2],[14,6,3.4],[8,2.4,1.6]].map(([x,h,w],i) => <Box key={i} w={w} h={h} d={w} rad={0.8} c={shade(c, 0.85)} p={[x, h/2, -i]}/>)}</group>
</group>;

// Converts the 2D layout (pixels, y down) to the 3D stage and puts every actor on one floor.
const D = 30;
const place = (actors) => {
  const foot = (a) => (540 - (a.y + (a.type==='car' ? 103 : 196)*(a.s||1)))/100;
  const floor = Math.min(-3.6, ...actors.map(foot));
  return {floor, list: actors.map(a => { const k = floor/Math.min(foot(a), -1);
    return {...a, pos:[(a.x-960)/100*k, (540-a.y)/100*k, D*(1-k)], k:k*(a.s||1)}; })};
};

const Actor = ({a}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const pop = a.since === undefined ? 1 : spring({frame: f - Math.round(a.since*fps), fps, config:{damping:14, mass:0.7}});
  return <group position={a.pos} scale={a.k*(0.85+0.15*pop)}>
    {a.type==='car' ? <Car color={a.color} turn={a.turn}/> : <Person {...a} turn={a.turn ?? (a.x<900 ? 0.32 : a.x>1020 ? -0.32 : 0)}/>}
  </group>;
};

export const World = ({env, actors, desk}) => {
  const {width, height} = useVideoConfig(); const {floor, list} = place(actors);
  return <ThreeCanvas width={width} height={height} shadows="soft" flat camera={{fov: 2*Math.atan(5.4/D)*180/Math.PI, position:[0,0,D], near:1, far:120}}>
    <hemisphereLight args={['#ffffff', '#8d7f9e', 1.7]}/>
    <directionalLight position={[8, 14, 18]} intensity={1.7} castShadow shadow-mapSize={[2048,2048]} shadow-camera-left={-22} shadow-camera-right={22} shadow-camera-top={16} shadow-camera-bottom={-16} shadow-camera-far={80} shadow-bias={-0.0004} shadow-normalBias={0.04} shadow-radius={5}/>
    <directionalLight position={[-12, 5, 4]} intensity={0.5} color="#cfe0ff"/>
    {env==='lot' ? <LotSet y={floor}/> : env==='office' ? <OfficeSet y={floor} desk={desk}/> : <FlatSet y={floor} c={env}/>}
    {list.map((a,i) => <Actor key={a.id || a.type+(a.kind||'')+i} a={a}/>)}
  </ThreeCanvas>;
};
