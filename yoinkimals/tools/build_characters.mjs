import {hex,E,K,mir,sculpt,merge,mirrorX,sphere,tube,rotX,rotY,comp,write,field,noise} from './meshlib.mjs';
const OUT=new URL('../assets/gen/',import.meta.url).pathname,S=.39;
const W=[1,1,1],cream=hex(0xfbe9c6),brown=hex(0x9c6a45),pink=hex(0xf4918c),dk=hex(0x4a2a1c),steel=hex(0xaab2bd),blk=hex(0x0b0a10),bead=hex(0x1c1016),white=hex(0xffffff),grn=hex(0x6fc23a),T={t:1},FLAT={f:.15};
const save=(n,m)=>console.log(n,...write(OUT+n+'.ymesh',m),'verts/tris');
/* Tinted vertices use t>0: final colour = player colour * t. */
const rotZ=a=>v=>[v[0]*Math.cos(a)-v[1]*Math.sin(a),v[0]*Math.sin(a)+v[1]*Math.cos(a),v[2]];
function ringMesh(c,R,r,col,{g=.8,t=0,n=20,seg=7}={}){const p=[];for(let i=0;i<=n;i++){const a=i/n*Math.PI*2;p.push([c[0],c[1]+Math.cos(a)*R,c[2]+Math.sin(a)*R])}return tube(p,r,col,{g,t,seg})}
/* z of the front surface of a shape at (x,y) */
const front=P=>{const F=field(P);return(x,y)=>{let z=1.4;while(F(x,y,z)>0&&z>-1)z-=.005;return z}};
/* short thread dashes around an ellipse lying on the front surface */
function stitches(P,cx,cy,rx,ry,n,col,{r=.011,len=.5,a0=0,a1=Math.PI*2,lift=.008,o={}}={}){const sf=front(P),out=[];for(let i=0;i<n;i++){const a=a0+(a1-a0)*(i+.5)/n,d=(a1-a0)/n*len/2;out.push(tube([a-d,a+d].map(q=>{const x=cx+Math.cos(q)*rx,y=cy+Math.sin(q)*ry;return[x,y,sf(x,y)+lift]}),r,col,{seg:3,...o}))}return merge(...out)}
/* a plain glossy bead with one bright glint: friendlier than a white eyeball with an iris */
const glint=(c,r)=>sphere(c,r,white,{g:.2,seg:8,ring:4});
/* ---- sloth body. origin = eye midpoint, so the VR camera sits exactly at 0,0,0. faces -Z in game: flip Z. ---- */
const EYE=[0,1.92,.42];
const face=m=>{for(let i=0;i<m.p.length;i+=3){m.p[i]*=-1;m.p[i+2]*=-1;m.n[i]*=-1;m.n[i+2]*=-1}return m};// rotate 180 about Y
const toM=(m,o=EYE,s=S)=>{for(let i=0;i<m.p.length;i+=3)for(let k=0;k<3;k++)m.p[i+k]=(m.p[i+k]-o[k])*s;return m};
/* pear body with stubby feet and a little tail, so it reads as a creature and not as a sack */
const Bd=[E([0,.74,-.02],[.53,.62,.47],W,T),K([-.4,1.3,0],[.4,1.3,0],.23,.23,W,{...T,k:.22}),...mir([E([.29,.16,.2],[.21,.16,.29],W,{t:.8,k:.07})]),K([0,.46,-.42],[0,.56,-.64],.13,.11,W,{t:.8,k:.05})];
const body=sculpt(Bd,{decals:[E([0,.68,.42],[.35,.42,.3],cream,{soft:.03,...FLAT}),...mir([E([.29,.13,.48],[.12,.09,.08],cream,{soft:.03,...FLAT})])],tris:1100,scale:1});
const sockets=[-1,1].flatMap(s=>[ringMesh([s*.57,1.32,.02],.18,.065,W,{g:0,t:.45,n:14,seg:6}),sphere([s*.55,1.32,.02],[.06,.15,.15],cream,{seg:10,ring:5})]);
save('sloth_body',face(toM(merge(body,...sockets,stitches(Bd,0,.68,.39,.46,12,dk)))));
const spring=[];for(let q=0;q<=60;q++){const t=q/60,w=t*Math.PI*10;spring.push([t*.2,-t*t*.1+Math.cos(w)*.036,Math.sin(w)*.036])}save('spring',tube(spring,.008,steel,{g:.8,seg:5}));
/* head: round, two soft cheek tufts, a flat heart-clean face patch and a leafy sprout */
const Hd=[E([0,1.86,.12],[.7,.6,.54],W,T),E([0,1.73,.5],[.29,.2,.22],cream,{k:.1,...FLAT}),...mir([K([.52,1.66,.14],[.77,1.55,.12],.19,.1,W,{...T,k:.09})]),K([0,2.38,.1],[.02,2.56,.1],.06,.045,grn,{k:.05})];
const stripe=s=>K([s*.23,1.95,.6],[s*.44,1.80,.5],.135,.075,brown,{soft:.025,...FLAT});
const head=sculpt(Hd,{s:.02,tris:2300,decals:[E([0,1.83,.55],[.57,.47,.38],W,{t:.45,soft:.02,...FLAT}),E([0,1.83,.57],[.52,.42,.38],cream,{soft:.02,...FLAT}),stripe(-1),stripe(1),...mir([E([.37,1.70,.56],[.1,.065,.16],pink,{soft:.06,...FLAT})])]});
const leaf=(c,len,wid,a)=>{const m=sphere([0,0,0],[len,.035,wid],grn,{seg:10,ring:6}),ro=comp(rotZ(a),rotX(.35));for(let i=0;i<m.p.length;i+=3){const p=ro([m.p[i],m.p[i+1],m.p[i+2]]),n=ro([m.n[i],m.n[i+1],m.n[i+2]]);for(let k=0;k<3;k++){m.p[i+k]=p[k]+c[k];m.n[i+k]=n[k]}}return m};
const eyes=[-1,1].flatMap(s=>[sphere([s*.235,1.915,.61],[.105,.13,.09],bead,{g:.9,seg:12,ring:8}),glint([s*.235+.035,1.962,.692],.032)]);
const SH=face(toM(merge(head,...eyes,leaf([.19,2.6,.1],.23,.13,.35),leaf([-.17,2.64,.1],.2,.11,-.6),leaf([.02,2.7,.06],.14,.09,1.5),
 sphere([0,1.80,.72],[.105,.07,.06],dk,{g:.7,seg:12,ring:7}),glint([.04,1.83,.775],.018),stitches(Hd,0,1.84,.56,.455,14,cream,{a0:.25,a1:Math.PI-.25,len:.45}))));
save('sloth_head',SH);
/* closed, happy eyes: only shown for a blink */
save('sloth_lids',face(toM(merge(...[-1,1].flatMap(s=>[sphere([s*.235,1.915,.64],[.12,.145,.1],brown,{seg:10,ring:6}),tube([-1,-.35,.35,1].map(u=>[s*.235+u*.09,1.89+u*u*.045,.744-u*u*.03]),.017,dk,{seg:4})])))));
/* mouth: flat at rest; UV2.x = how far each vertex drops when fully open */
function mouth(H,{x0=0,y=1.655,wd=.25,curve=.09,nu=20,nv=10,teeth=.085,tooth=.06,fang=0,depth=.3}){const F=field(H),sz=(X,Y)=>{let z=1.4;while(F(X,Y,z)>0&&z>0)z-=.01;return z+.018},m={p:[],n:[],c:[],u:[],v:[],i:[]};const cd=hex(0x5a1526),ct=hex(0xff7a8c),cw=hex(0xfffaf0);
 for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const u=i/nu*2-1,v=j/nv,X=x0+u*wd,top=y-curve*(1-u*u),drop=v*Math.pow(Math.max(0,1-u*u),.5),Y=top-drop*depth*.55;const ton=(u/.6)**2+((v-1)/.45)**2<1,isT=fang?(((i%4)<2)&&v<.28)||(((i%4)>1)&&v>.8):Math.abs(X)<teeth&&Math.abs(X)>.004&&v<.25;m.p.push(X,top,Math.max(sz(X,Y),sz(X,top)));m.n.push(0,0,1);m.c.push(...(isT?cw:ton?ct:cd),.3);m.u.push(0,0);m.v.push(-drop*depth*S,0)}
 for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+nu+1;m.i.push(a,b,a+1,b,b+1,a+1)}
 const lip=[];for(let i=0;i<=16;i++){const u=i/8-1,X=x0+u*wd,Y=y-curve*(1-u*u);lip.push([X,Y,sz(X,Y)+.004])}return merge(m,tube(lip,.015,hex(0x3a1714),{g:.3,seg:5}))}
save('sloth_mouth',face(toM(mouth(Hd,{y:1.665,wd:.15,curve:.06,teeth:0,depth:.24}))));
save('sloth_talk',merge(SH,face(toM(mouth(Hd,{y:1.665,wd:.15,curve:.06,teeth:0,depth:.24})))));
/* ---- arms: each segment runs along -Z from its joint. metres/S units ---- */
const L=.77;
const seg=(P,o={})=>{const m=sculpt(P,{s:.022,...o});for(let i=0;i<m.p.length;i++)m.p[i]*=S;return m};
save('arm_upper',merge(seg([K([0,0,-.06],[0,0,-L+.03],.145,.185,W,T)],{tris:420}),(()=>{const m=merge(ringMesh([0,0,0],.15,.06,W,{g:0,t:.45,n:16,seg:6}),sphere([0,0,0],[.07,.13,.13],cream,{seg:10,ring:6}));for(let i=0;i<m.p.length;i+=3){for(const a of [m.p,m.n]){const x=a[i];a[i]=a[i+2];a[i+2]=-x}for(let k=0;k<3;k++)m.p[i+k]*=S}return m})()));
/* plump sleeve with one soft round cuff: nothing at the wrist that can be mistaken for an extra finger */
const cuffRing=(()=>{const p=[];for(let i=0;i<=16;i++){const a=i/16*Math.PI*2;p.push([Math.cos(a)*.185*S,Math.sin(a)*.185*S,(-L+.07)*S])}return tube(p,.058*S,cream,{seg:5})})();
save('arm_fore',merge(seg([K([0,0,0],[0,0,-L+.06],.175,.2,W,T)],{tris:450}),cuffRing));
const HC={t:.9},pad=hex(0xffdcae);
function hand(closed){const P=[E([0,0,-.1],[.18,.12,.18],W,HC)],D=[E([0,-.12,-.12],[.1,.07,.11],pad,{soft:.02,...FLAT})];const f=(pts,r)=>{for(let i=0;i<pts.length-1;i++)P.push(K(pts[i],pts[i+1],r,r-.002,W,{...HC,k:.03}));const e=pts.at(-1);D.push(E([e[0],e[1]-.065,e[2]],[.062,.05,.075],pad,{soft:.015,...FLAT}))};
 if(closed){f([[.09,.02,-.2],[.11,.03,-.4],[.1,-.13,-.45],[.09,-.2,-.32]],.083);f([[-.09,.02,-.2],[-.1,.03,-.41],[-.09,-.13,-.46],[-.08,-.2,-.33]],.083);f([[-.13,-.03,-.08],[-.2,-.13,-.2],[-.08,-.2,-.24]],.076)}
 else{f([[.09,0,-.2],[.16,.02,-.42],[.18,-.03,-.6]],.083);f([[-.08,0,-.2],[-.1,.02,-.43],[-.1,-.03,-.62]],.083);f([[-.13,-.02,-.05],[-.29,-.03,-.17],[-.35,-.05,-.31]],.08)}
 return seg(P,{s:.018,tris:760,decals:D})}
/* finger id per vertex in uv2.y: 1 outer finger, 2 inner finger, 3 thumb. The shader curls each one. */
const fingers=m=>{const S=.39,F=[[[.09,0,-.2],[.2,-.03,-.75]],[[-.08,0,-.2],[-.1,-.03,-.77]],[[-.13,-.02,-.05],[-.4,-.05,-.4]]];for(let i=0;i<m.p.length/3;i++){const p=[0,1,2].map(k=>m.p[i*3+k]/S);let b=9,id=0;F.forEach(([a,c],q)=>{const d=c.map((v,k)=>v-a[k]),t=Math.max(0,Math.min(1,p.reduce((s,v,k)=>s+(v-a[k])*d[k],0)/d.reduce((s,v)=>s+v*v,0))),l=Math.hypot(...p.map((v,k)=>v-a[k]-d[k]*t));if(l<b){b=l;id=q+1}});m.v[i*2+1]=id}return m};
{const m=fingers(hand(0));save('hand_open_r',m);save('hand_open_l',mirrorX(m))}
/* ---- monster ---- built in sloth units, scaled 2.2x. Origin = shoulder centre. A giant worn-out plush: patched, lumpy, silly-mean. */
const MS=.9,fur=hex(0x5d5472),fd=hex(0x352d49),pale=hex(0xddd0b4),plum=hex(0x3a1030),bone=hex(0xf1e4b8),thread=hex(0xf0e2c0),mdk=hex(0x241a2c),MO=[0,1.32,0];
const rot=(r,x,y,z,n)=>{if(r[3]>.2||r[5]<.5)return r;const a=noise(x*3.1+9,y*3.1,z*3.1);let c=r.slice(0,3).map(q=>q*(.82+.36*a));if(n[1]<-.3)c=c.map(q=>q*.75);return[...c,r[3],r[4],r[5]]};
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const mats=(n,fn,r=.11)=>Array.from({length:n},(_,i)=>{const[a,b]=fn(i,rnd);return K(a,b,r,.035,rnd()>.5?fur:fd,{k:.06})});
const mpatch=(c,r,col)=>E(c,r,col,{soft:.015,f:.4});
const Mb=[E([0,.62,-.04],[.62,.78,.52],fur),K([-.5,1.32,-.02],[.5,1.32,-.02],.33,.33,fur,{k:.25}),E([0,1.2,-.35],[.5,.45,.35],fur,{k:.2}),...mats(13,(i,r)=>{const a=i/13*6.283+r()*.3,y=.05+r()*.35;return[[Math.cos(a)*.5,y+.25,Math.sin(a)*.42],[Math.cos(a)*.74,y-.2-r()*.14,Math.sin(a)*.62]]}),...mats(6,(i,r)=>[[-.42+i*.17,1.45,-.4],[-.52+i*.21,1.66+r()*.18,-.66-r()*.16]])];
const mbody=sculpt(Mb,{sub:[E([0,.86,.56],[.25,.27,.26],plum,{f:0})],tris:3300,paint:rot,decals:[E([0,.86,.4],[.28,.3,.34],plum,{soft:.02,f:0}),mpatch([-.36,.34,.42],[.17,.17,.2],hex(0x5f8f8a)),mpatch([.45,1.3,.2],[.17,.14,.22],hex(0xb9854a)),mpatch([.3,.9,-.52],[.2,.22,.2],hex(0x8a4a66))]});
const xst=(P,x,y,w,col,r=.014)=>{const sf=front(P);return merge(...[1,-1].map(d=>tube([[x-w,y-w*d,sf(x-w,y-w*d)+.012],[x+w,y+w*d,sf(x+w,y+w*d)+.012]],r,col,{seg:3})))};
const fluff=(c,r)=>sphere(c,r,hex(0xfff6e0),{f:1,seg:8,ring:6});
save('monster_body',face(toM(merge(mbody,stitches(Mb,0,.86,.3,.32,14,thread,{r:.018,lift:.014,len:.55}),...[0,1,2].map(i=>xst(Mb,.02,.42-i*.13,.04,thread)),fluff([-.56,1.45,.13],[.11,.09,.1]),fluff([-.65,1.4,.1],.075),fluff([.3,.3,.45],[.1,.08,.08]),...[-1,1].map(s=>ringMesh([s*.62,1.32,0],.27,.075,hex(0x8a5a3c),{g:.2}))),MO,MS)));
/* chest plate: a bolted tin hatch with a red heart stamped on it, so players know what is behind */
const plate=sculpt([E([0,.86,.45],[.3,.32,.14],hex(0x7b8798),{g:.5})],{tris:110,s:.03});
const Zp=(x,y)=>.45+.14*Math.sqrt(Math.max(0,1-(x/.3)**2-((y-.86)/.32)**2));
const emblem=(()=>{const red=hex(0xff2440),m={p:[],n:[],c:[],u:[],v:[],i:[]},pts=[];for(let i=0;i<18;i++){const t=i/18*Math.PI*2,x=.0105*16*Math.sin(t)**3,y=.0105*(13*Math.cos(t)-5*Math.cos(2*t)-2*Math.cos(3*t)-Math.cos(4*t));pts.push([x,.875+y])}
 for(const[x,y] of [[0,.875],...pts]){m.p.push(x,y,.61-(x*x+(y-.875)**2)*.5);m.n.push(0,0,1);m.c.push(...red,.35);m.u.push(0,0);m.v.push(0,0)}for(let i=0;i<18;i++)m.i.push(0,1+(i+1)%18,1+i);return m})();
const rivets=[[-1,1],[1,1],[-1,-1],[1,-1]].map(([x,y])=>sphere([x*.17,.86+y*.19,Zp(x*.17,.86+y*.19)],.035,hex(0xd9dde3),{g:.8,seg:5,ring:3}));
save('monster_plate',face(toM(merge(plate,emblem,...rivets),MO,MS)));
/* head: pale face, sleepy-sloth stripes, one huge loose eye, one sewn-on button, grumpy brows */
const MH=[E([0,1.95,.12],[.72,.6,.55],fur),E([0,1.74,.52],[.44,.3,.29],pale,{k:.12,f:.2}),...mats(12,(i,r)=>{const a=-.5+i/11*(Math.PI+1),x=Math.cos(a),y=-Math.sin(a)*.8+.2;return[[x*.55,1.93+y*.45,.02],[x*(.86+r()*.14),1.9+y*.6-.12,-.02+r()*.14]]},.14),K([0,2.4,.05],[.1,2.7,-.08],.09,.05,hex(0x6d8434),{k:.05}),...[[.24,2.66,-.08],[-.04,2.78,-.1]].map(c=>E(c,[.16,.07,.1],hex(0x87a43e),{k:.04})),K([-.09,2.13,.66],[-.44,2.27,.54],.05,.04,mdk,{k:.02}),K([.09,2.13,.66],[.44,2.27,.54],.05,.04,mdk,{k:.02})];
const mh=sculpt(MH,{s:.024,tris:3250,paint:rot,decals:[E([0,1.93,.6],[.56,.45,.34],pale,{soft:.03,f:.2}),...mir([K([.25,2.02,.62],[.5,1.86,.5],.17,.09,mdk,{soft:.03,f:.2})]),mpatch([.3,2.4,.3],[.17,.12,.2],hex(0x5f8f8a))]});
const button=[sphere([-.27,2.0,.66],[.165,.165,.06],hex(0x1f6f78),{g:.8,seg:12,ring:6}),(()=>{const p=[];for(let i=0;i<=14;i++){const a=i/14*Math.PI*2;p.push([-.27+Math.cos(a)*.165,2+Math.sin(a)*.165,.685])}return tube(p,.026,hex(0x34a4a8),{g:.6,seg:5})})(),...[1,-1].map(d=>tube([[-.34,2-.07*d,.735],[-.2,2+.07*d,.735]],.022,thread,{seg:4}))];
{const e=toM(merge(sphere([.27,2.01,.625],.186,hex(0xffd21e),{seg:14,ring:9}),sphere([.25,2.0,.79],[.055,.062,.035],blk,{seg:10,ring:5})),MO,MS);save('monster_eye',face(e))}
save('monster_head',face(toM(merge(mh,sphere([.27,2.01,.62],.18,hex(0xffd21e),{g:.5,seg:14,ring:9}),sphere([.25,2.0,.79],[.055,.062,.03],blk,{g:.9,seg:10,ring:5}),glint([.29,2.06,.815],.026),...button,sphere([0,1.86,.81],[.14,.095,.08],mdk,{g:.7,seg:10,ring:7}),glint([.05,1.9,.882],.022),stitches(MH,0,1.93,.6,.49,13,thread,{a0:3.6,a1:5.8,r:.014,len:.45})),MO,MS)));
/* a few big blunt felt teeth instead of a row of little human-looking ones */
const MD=.46,MY=1.66,MW=.36,MC=.07,mm=mouth(MH,{y:MY,wd:MW,curve:MC,nu:22,nv:8,teeth:0,depth:MD});for(let i=0;i<mm.v.length;i+=2)mm.v[i]*=MS/S;
const msf=front(MH),tooth=(u,len,low)=>{const x=u*MW,y=MY-MC*(1-u*u),d=Math.sqrt(1-u*u)*(low?1:0),z=Math.max(msf(x,y),msf(x,y-d*MD*.7))+.035,m=tube([[x,y+(low?-.02:.02),z],[x,y+(low?len:-len),z+.02]],[.062,.012],bone,{g:.3,seg:5});for(let i=0;i<m.v.length;i+=2)m.v[i]=-d*MD*MS;return m};
save('monster_mouth',face(toM(merge(mm,tooth(-.62,.13),tooth(-.2,.09),tooth(.55,.15),tooth(-.4,.14,1),tooth(.14,.1,1),tooth(.74,.08,1)),MO,MS)));
const MA=.95/MS;const mseg=(P,o)=>{const m=sculpt(P,{s:.03,paint:rot,...o});for(let i=0;i<m.p.length;i++)m.p[i]*=MS;return m};
const drape=(z0,z1,n,R)=>mats(n,(i,r)=>{const z=z0+(z1-z0)*i/n,a=r()*3.14+3.14;return[[Math.cos(a)*R*.6,Math.sin(a)*R*.6,-z],[Math.cos(a)*R*1.3,Math.sin(a)*R*1.8,-z-.14]]},.09);
save('monster_upper',mseg([K([0,0,0],[0,0,-MA],.23,.2,fur),...drape(.3,MA,5,.2)],{tris:800,decals:[mpatch([0,.2,-.55],[.13,.12,.16],hex(0x8a4a66))]}));
save('monster_fore',mseg([K([0,0,0],[0,0,-MA+.08],.21,.28,fur),...drape(.2,MA,7,.24)],{tris:1000,decals:[mpatch([0,.26,-.6],[.14,.13,.17],hex(0x5f8f8a))]}));
{const P=[E([0,0,-.12],[.25,.15,.26],fd)];const claw=(p)=>{for(let i=0;i<p.length-2;i++)P.push(K(p[i],p[i+1],.105-.01*i,.095-.01*i,fd,{k:.05}));P.push(K(p.at(-2),p.at(-1),.075,.03,bone,{k:.03,g:.5}))};claw([[.13,0,-.25],[.21,.09,-.5],[.25,-.02,-.72],[.27,-.22,-.95]]);claw([[-.1,0,-.25],[-.12,.1,-.53],[-.13,-.02,-.76],[-.13,-.22,-.99]]);claw([[-.18,-.02,-.08],[-.4,0,-.25],[-.5,-.12,-.4],[-.52,-.27,-.55]]);const m=mseg(P,{tris:1100,s:.022});save('monster_hand_r',m);save('monster_hand_l',mirrorX(m))}
/* rotten hand for corrupted loose arms: sloth-size hand with claws */
{const P=[E([0,0,-.1],[.18,.12,.18],hex(0x2e211c))];const c=p=>{for(let i=0;i<p.length-2;i++)P.push(K(p[i],p[i+1],.08,.07,hex(0x2e211c),{k:.05}));P.push(K(p.at(-2),p.at(-1),.055,.01,bone,{k:.03,g:.5}))};c([[.09,0,-.2],[.16,.06,-.42],[.2,-.14,-.72]]);c([[-.08,0,-.2],[-.1,.06,-.43],[-.1,-.14,-.74]]);c([[-.13,-.02,-.05],[-.29,0,-.17],[-.36,-.12,-.4]]);const m=seg(P,{tris:600,paint:rot});fingers(m);save('hand_rot_r',m);save('hand_rot_l',mirrorX(m))}
const Hrt=sculpt([K([.09,.08,0],[0,-.17,0],.13,.03,hex(0xff2a3c),{g:1}),K([-.09,.08,0],[0,-.17,0],.13,.03,hex(0xff2a3c),{g:1}),K([.03,.15,0],[.09,.27,-.02],.045,.03,hex(0xb01030),{g:1}),K([-.05,.15,0],[-.08,.25,.02],.04,.025,hex(0x3050c0),{g:1})],{tris:500,s:.014});save('heart',Hrt);
