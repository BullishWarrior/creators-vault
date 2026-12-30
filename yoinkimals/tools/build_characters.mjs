import {hex,E,K,mir,sculpt,merge,mirrorX,sphere,tube,rotX,rotY,comp,write,field,noise} from './meshlib.mjs';
const OUT=new URL('../assets/gen/',import.meta.url).pathname,S=.39;
const W=[1,1,1],cream=hex(0xf6e3c0),dk=hex(0x4a2a1c),steel=hex(0xaab2bd),blk=hex(0x0b0a10),grn=hex(0x6fae3a),T={t:1};
const save=(n,m)=>console.log(n,...write(OUT+n+'.ymesh',m),'verts/tris');
/* Tinted vertices use t>0: final colour = player colour * t. */
function eye(c,r,iris,yaw,pitch=0,o={}){const ro=comp(rotY(yaw),rotX(Math.PI/2-pitch));return merge(sphere(c,r,hex(0xfffdf6),{g:1,seg:16,ring:10}),sphere(c,r*1.015,iris,{g:1,a1:o.big||.74,rot:ro,ring:4,seg:16}),sphere(c,r*1.03,blk,{g:1,a1:o.pup||.48,rot:ro,ring:3,seg:14}))}
function ringMesh(c,R,r,col){const p=[];for(let i=0;i<=20;i++){const a=i/20*Math.PI*2;p.push([c[0],c[1]+Math.cos(a)*R,c[2]+Math.sin(a)*R])}return tube(p,r,col,{g:.8,seg:7})}
/* ---- sloth body. origin = eye midpoint, so the VR camera sits exactly at 0,0,0. faces -Z in game: flip Z. ---- */
const EYE=[0,1.92,.42];
const face=m=>{for(let i=0;i<m.p.length;i+=3){m.p[i]*=-1;m.p[i+2]*=-1;m.n[i]*=-1;m.n[i+2]*=-1}return m};// rotate 180 about Y
const toM=(m,o=EYE,s=S)=>{for(let i=0;i<m.p.length;i+=3)for(let k=0;k<3;k++)m.p[i+k]=(m.p[i+k]-o[k])*s;return m};
const body=sculpt([E([0,.7,-.02],[.6,.7,.53],W,T),K([-.4,1.3,0],[.4,1.3,0],.24,.24,W,{...T,k:.22})],{decals:[E([0,.64,.44],[.38,.48,.3],cream,{soft:.05})],tris:1100,scale:1});
save('sloth_body',face(toM(merge(body,...[-1,1].flatMap(s=>[ringMesh([s*.57,1.32,.02],.2,.055,steel),sphere([s*.55,1.32,.02],[.05,.17,.17],hex(0x15141a),{seg:12,ring:6})])))));
const spring=[];for(let q=0;q<=60;q++){const t=q/60,w=t*Math.PI*10;spring.push([t*.2,-t*t*.1+Math.cos(w)*.036,Math.sin(w)*.036])}save('spring',tube(spring,.008,steel,{g:.8,seg:5}));
const Hd=[E([0,1.86,.14],[.68,.58,.53],W,T),E([0,1.74,.5],[.33,.25,.24],cream,{k:.12}),...mir([K([.55,1.66,.16],[.88,1.5,.14],.17,.055,W,T),K([.5,1.5,.18],[.72,1.28,.2],.15,.055,W,T)]),K([0,2.36,.1],[.12,2.78,.2],.15,.055,grn,{k:.06}),K([-.1,2.36,.1],[-.3,2.64,.18],.13,.055,grn,{k:.06}),K([.12,2.34,.08],[.38,2.56,.12],.12,.055,grn,{k:.06})];
const head=sculpt(Hd,{s:.02,tris:2300,decals:[E([0,1.86,.6],[.52,.42,.32],cream,{soft:.03}),...mir([E([.4,1.82,.54],[.22,.125,.3],dk,{soft:.03}),E([.55,1.7,.46],[.14,.1,.3],dk,{soft:.03})])]});
save('sloth_head',face(toM(merge(head,...[-1,1].map(s=>eye([s*.255,1.92,.565],.158,hex(0x7b4a24),s*.2)),sphere([0,1.85,.755],[.145,.09,.07],hex(0x23130f),{g:1})))));
save('sloth_lids',face(toM(merge(...[-1,1].map(s=>sphere([s*.255,1.92,.565],.17,hex(0x9a6a42),{a1:1.5,rot:comp(rotY(s*.2),rotX(.9)),ring:6,seg:14}))))));
/* mouth: flat at rest; UV2.x = how far each vertex drops when fully open */
function mouth(H,{x0=0,y=1.655,wd=.25,curve=.09,nu=20,nv=10,teeth=.085,tooth=.06,fang=0,depth=.3}){const F=field(H),sz=(X,Y)=>{let z=1.4;while(F(X,Y,z)>0&&z>0)z-=.01;return z+.018},m={p:[],n:[],c:[],u:[],v:[],i:[]};const cd=hex(0x3a0a14),ct=hex(0xf0647c),cw=hex(0xfffaf0);
 for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const u=i/nu*2-1,v=j/nv,X=x0+u*wd,top=y-curve*(1-u*u),drop=v*Math.pow(Math.max(0,1-u*u),.5),Y=top-drop*depth*.55;const ton=(u/.6)**2+((v-1)/.45)**2<1,isT=fang?(((i%4)<2)&&v<.28)||(((i%4)>1)&&v>.8):Math.abs(X)<teeth&&Math.abs(X)>.004&&v<.25;m.p.push(X,top,Math.max(sz(X,Y),sz(X,top)));m.n.push(0,0,1);m.c.push(...(isT?cw:ton?ct:cd),.3);m.u.push(0,0);m.v.push(-drop*depth*S,0)}
 for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+nu+1;m.i.push(a,b,a+1,b,b+1,a+1)}
 const lip=[];for(let i=0;i<=16;i++){const u=i/8-1,X=x0+u*wd,Y=y-curve*(1-u*u);lip.push([X,Y,sz(X,Y)+.004])}return merge(m,tube(lip,.015,hex(0x3a1714),{g:.3,seg:5}))}
save('sloth_mouth',face(toM(mouth(Hd,{}))));
/* ---- arms: each segment runs along -Z from its joint. metres/S units ---- */
const L=.77;
const seg=(P,o={})=>{const m=sculpt(P,{s:.022,...o});for(let i=0;i<m.p.length;i++)m.p[i]*=S;return m};
save('arm_upper',merge(seg([K([0,0,-.06],[0,0,-L],.17,.2,W,T),K([0,-.1,-L+.08],[0,-.33,-L+.02],.12,.05,W,T)],{tris:420}),(()=>{const m=merge(ringMesh([0,0,0],.17,.05,steel),sphere([0,0,0],.15,steel,{g:.8,seg:12,ring:8}));for(let i=0;i<m.p.length;i+=3){for(const a of [m.p,m.n]){const x=a[i];a[i]=a[i+2];a[i+2]=-x}for(let k=0;k<3;k++)m.p[i+k]*=S}return m})()));
const cuff=[[-.17,-.02],[-.06,-.15],[.1,-.14],[.18,0],[.09,.14],[-.09,.14]];
save('arm_fore',seg([K([0,0,0],[0,0,-L+.05],.2,.235,W,T),...cuff.map(([x,y])=>K([x*.9,y*.9,-L+.02],[x*1.45,y*1.45,-L-.16],.1,.05,W,T))],{tris:620}));
const HC={t:.42},nail=hex(0xf0e4c8);
function hand(closed){const P=[E([0,0,-.1],[.18,.12,.18],W,HC)];const f=(pts,r)=>{for(let i=0;i<pts.length-1;i++)P.push(K(pts[i],pts[i+1],r-i*.008,r-i*.008-.006,W,{...HC,k:.05}));const a=pts.at(-2),b=pts.at(-1),d=b.map((q,k)=>q-a[k]),l=Math.hypot(...d);P.push(K(b.map((q,k)=>q+d[k]/l*.03),b.map((q,k)=>q+d[k]/l*.075),.055,.035,nail,{k:.03,g:.5}))};
 if(closed){f([[.09,.02,-.2],[.11,.03,-.4],[.1,-.13,-.45],[.09,-.2,-.32]],.088);f([[-.09,.02,-.2],[-.1,.03,-.41],[-.09,-.13,-.46],[-.08,-.2,-.33]],.088);f([[-.13,-.03,-.08],[-.2,-.13,-.2],[-.08,-.2,-.24]],.076)}
 else{f([[.09,0,-.2],[.16,.02,-.42],[.18,-.03,-.6]],.088);f([[-.08,0,-.2],[-.1,.02,-.43],[-.1,-.03,-.62]],.088);f([[-.13,-.02,-.05],[-.29,-.03,-.17],[-.35,-.05,-.31]],.078)}
 return seg(P,{s:.018,tris:760,decals:[E([0,-.12,-.13],[.095,.06,.1],W,{t:.8,soft:.03})]})}
/* finger id per vertex in uv2.y: 1 outer finger, 2 inner finger, 3 thumb. The shader curls each one. */
const fingers=m=>{const S=.39,F=[[[.09,0,-.2],[.2,-.03,-.75]],[[-.08,0,-.2],[-.1,-.03,-.77]],[[-.13,-.02,-.05],[-.4,-.05,-.4]]];for(let i=0;i<m.p.length/3;i++){const p=[0,1,2].map(k=>m.p[i*3+k]/S);let b=9,id=0;F.forEach(([a,c],q)=>{const d=c.map((v,k)=>v-a[k]),t=Math.max(0,Math.min(1,p.reduce((s,v,k)=>s+(v-a[k])*d[k],0)/d.reduce((s,v)=>s+v*v,0))),l=Math.hypot(...p.map((v,k)=>v-a[k]-d[k]*t));if(l<b){b=l;id=q+1}});m.v[i*2+1]=id}return m};
{const m=fingers(hand(0));save('hand_open_r',m);save('hand_open_l',mirrorX(m))}
/* ---- monster ---- built in sloth units, scaled 2.2x. Origin = shoulder centre. */
const MS=.9,fur=hex(0x6d6a63),fd=hex(0x3b3530),flesh=hex(0x7a1420),bone=hex(0xd9cda8),MO=[0,1.32,0];
const rot=(r,x,y,z,n)=>{const a=noise(x*3.1+9,y*3.1,z*3.1),b=noise(x*9,y*4,z*9),d=noise(x*2+40,y*2,z*2+7);if(r[3]>.2)return r;let c=r.slice(0,3).map((q,i)=>q*(.55+.8*a)*(.7+.6*b));if(d>.66)c=c.map((q,i)=>q*.5+[.09,.05,.015][i]);if(n[1]<-.3)c=c.map(q=>q*.6);return[...c,r[3],r[4],r[5]]};
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const mats=(n,fn,r=.09)=>Array.from({length:n},(_,i)=>{const[a,b]=fn(i,rnd);return K(a,b,r,.018,rnd()>.5?fur:fd,{k:.06})});
const mbody=sculpt([E([0,.62,-.04],[.62,.78,.52],fur),K([-.5,1.32,-.02],[.5,1.32,-.02],.33,.33,fur,{k:.25}),E([0,1.2,-.35],[.5,.45,.35],fur,{k:.2}),...mats(16,(i,r)=>{const a=i/16*6.283+r()*.3,y=.05+r()*.5;return[[Math.cos(a)*.5,y+.25,Math.sin(a)*.42],[Math.cos(a)*.72,y-.2-r()*.18,Math.sin(a)*.62]]}),...mats(8,(i,r)=>[[-.45+i*.13,1.45,-.4],[-.55+i*.16,1.62+r()*.22,-.62-r()*.2]])],{sub:[E([0,.86,.56],[.25,.27,.26],flesh)],tris:3600,paint:rot,decals:[E([0,.86,.4],[.27,.29,.34],flesh,{g:.35,soft:.04}),E([0,.2,.5],[.3,.28,.3],hex(0x94876c),{soft:.08}),E([-.38,.55,.42],[.1,.2,.2],flesh,{soft:.03})]});
const ribs=[];for(const s of[-1,1])for(const y of[.72,.86,1.0])ribs.push(tube([[s*.25,y,.42],[s*.2,y+.01,.54],[s*.07,y-.02,.57]],[.026,.024,.012],bone,{g:.3,seg:6}));
const st=[];for(let i=0;i<7;i++){const y=.62-i*.09;st.push(tube([[-.07+.02*(i%2),y,.52-.012*i],[.07,y+.03,.52-.012*i]],.012,blk,{seg:4}))}
save('monster_body',face(toM(merge(mbody,...ribs,...st,...[-1,1].map(s=>ringMesh([s*.62,1.32,0],.27,.06,hex(0x6b4a38)))),MO,MS)));
save('monster_plate',face(toM(sculpt([E([0,.86,.45],[.3,.32,.16],fd)],{tris:260,paint:rot,s:.03}),MO,MS)));
const MH=[E([0,1.95,.12],[.7,.6,.55],fur),E([0,1.76,.52],[.42,.32,.3],hex(0x9a8d72),{k:.14}),...mats(18,(i,r)=>{const a=i/18*Math.PI*2,x=Math.cos(a),y=Math.sin(a);return[[x*.55,1.93+y*.45,.02],[x*(.86+r()*.14),1.9+y*.6-.18,-.05+r()*.2]]},.12),K([0,2.4,.05],[.1,2.72,-.1],.13,.03,hex(0x47502a),{k:.06}),K([-.1,2.4,.05],[-.36,2.58,.0],.11,.03,hex(0x47502a),{k:.06})];
const mh=sculpt(MH,{s:.024,tris:3400,paint:rot,sub:[E([-.29,2.0,.62],[.16,.15,.2],blk)],decals:[E([0,1.93,.62],[.55,.45,.32],hex(0x9a8d72),{soft:.08}),...mir([E([.38,1.9,.56],[.27,.16,.3],hex(0x1d1512),{soft:.06})]),E([-.29,2.0,.52],[.17,.16,.24],hex(0x120507),{g:.25,soft:.02})]});
const wires=[[0xc03028,.0],[0x2f6fd0,.05],[0xd8b52a,-.05]].map(([c,d],i)=>tube([[-.29+d,2.0,.5],[-.3+d,1.98-i*.02,.68],[-.33+d*1.5,1.86-i*.05,.72],[-.31+d*2,1.72-i*.06,.7]],.014,hex(c),{g:.4,seg:5}));
save('monster_head',face(toM(merge(mh,eye([.27,2.0,.55],.2,hex(0xe8b400),.15,0,{big:.62,pup:.22}),sphere([0,1.88,.8],[.15,.1,.08],blk,{g:.8}),...wires),MO,MS)));
const mm=mouth(MH,{y:1.7,wd:.4,curve:.06,nu:28,fang:1,depth:.52});for(let i=0;i<mm.v.length;i+=2)mm.v[i]*=MS/S;save('monster_mouth',face(toM(mm,MO,MS)));
const MA=.95/MS;const mseg=(P,o)=>{const m=sculpt(P,{s:.03,paint:rot,...o});for(let i=0;i<m.p.length;i++)m.p[i]*=MS;return m};
const drape=(z0,z1,n,R)=>mats(n,(i,r)=>{const z=z0+(z1-z0)*i/n,a=r()*3.14+3.14;return[[Math.cos(a)*R*.6,Math.sin(a)*R*.6,-z],[Math.cos(a)*R*1.4,Math.sin(a)*R*2.0,-z-.14]]},.08);
save('monster_upper',mseg([K([0,0,0],[0,0,-MA],.23,.2,fur),...drape(.2,MA,8,.2)],{tris:800}));
save('monster_fore',mseg([K([0,0,0],[0,0,-MA+.08],.21,.27,fur),...drape(.1,MA,11,.24)],{tris:1000}));
{const P=[E([0,0,-.12],[.25,.15,.26],hex(0x2e211c))];const claw=(p)=>{for(let i=0;i<p.length-2;i++)P.push(K(p[i],p[i+1],.1-.012*i,.09-.012*i,hex(0x2e211c),{k:.05}));P.push(K(p.at(-2),p.at(-1),.072,.012,bone,{k:.03,g:.5}))};claw([[.13,0,-.25],[.21,.09,-.5],[.25,-.02,-.72],[.27,-.24,-1.0]]);claw([[-.1,0,-.25],[-.12,.1,-.53],[-.13,-.02,-.76],[-.13,-.24,-1.05]]);claw([[-.18,-.02,-.08],[-.4,0,-.25],[-.5,-.12,-.4],[-.52,-.3,-.58]]);const m=mseg(P,{tris:1100,s:.022});save('monster_hand_r',m);save('monster_hand_l',mirrorX(m))}
/* rotten hand for corrupted loose arms: sloth-size hand with claws */
{const P=[E([0,0,-.1],[.18,.12,.18],hex(0x2e211c))];const c=p=>{for(let i=0;i<p.length-2;i++)P.push(K(p[i],p[i+1],.08,.07,hex(0x2e211c),{k:.05}));P.push(K(p.at(-2),p.at(-1),.055,.01,bone,{k:.03,g:.5}))};c([[.09,0,-.2],[.16,.06,-.42],[.2,-.14,-.72]]);c([[-.08,0,-.2],[-.1,.06,-.43],[-.1,-.14,-.74]]);c([[-.13,-.02,-.05],[-.29,0,-.17],[-.36,-.12,-.4]]);const m=seg(P,{tris:600,paint:rot});fingers(m);save('hand_rot_r',m);save('hand_rot_l',mirrorX(m))}
const Hrt=sculpt([K([.09,.08,0],[0,-.17,0],.13,.03,hex(0xff2a3c),{g:1}),K([-.09,.08,0],[0,-.17,0],.13,.03,hex(0xff2a3c),{g:1}),K([.03,.15,0],[.09,.27,-.02],.045,.03,hex(0xb01030),{g:1}),K([-.05,.15,0],[-.08,.25,.02],.04,.025,hex(0x3050c0),{g:1})],{tris:500,s:.014});save('heart',Hrt);
