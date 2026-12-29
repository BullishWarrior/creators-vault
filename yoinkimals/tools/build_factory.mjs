// Builds the factory: geometry + colliders + baked vertex lighting. Units are metres. Room: x -13..13, z -9..9, y 0..7.
import {hex,E,K,mir,sculpt,merge,sphere,tube,write,empty,noise,rotX,rotY,comp} from './meshlib.mjs';
import fs from 'fs';import zlib from 'zlib';
const OUT=new URL('../assets/gen/',import.meta.url).pathname;
const C={cream:0xe9ddbd,teal:0x2f8f8c,red:0xd63a2f,yel:0xf2b51d,blue:0x2a6fd6,grn:0x3aa655,pink:0xf07aa8,org:0xee7a24,pur:0x7a4fc0,steel:0x8d979f,dark:0x2b2f36,rub:0x23262b,wood:0xa8763e,floor:0x8d8a84,white:0xf4efe2};
const RX=13,RZ=9,H=7;
let seed=11;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647,rr=(a,b)=>a+(b-a)*rnd();
const geo=[],col=[],occ=[],signs=[],lights=[],glow=[];
const push=(m,o={})=>{geo.push({m,...o});return m};
const M3=(rx=0,ry=0,rz=0)=>{const c=Math.cos,s=Math.sin,rZ=v=>[v[0]*c(rz)-v[1]*s(rz),v[0]*s(rz)+v[1]*c(rz),v[2]];return comp(rotY(ry),rotX(rx),rZ)};
/* bevelled, tessellated box with smooth corners: reads as moulded toy plastic */
function boxMesh(c,s,color,{rot=null,bev=.03,tess=.6,g=0,wear=1}={}){const m=empty(),R=rot||(v=>v),h=s.map(q=>q/2),b=Math.min(bev,...h.map(q=>q*.45));const cc=hex(color);
 for(let ax=0;ax<3;ax++)for(const sg of[-1,1]){const u=(ax+1)%3,v=(ax+2)%3,cu=[-h[u]],cv=[-h[v]];const st=(H,a)=>{const n=Math.max(1,Math.round((2*(H-b))/tess));for(let i=0;i<=n;i++)a.push(-(H-b)+2*(H-b)*i/n);a.push(H)};st(h[u],cu);st(h[v],cv);const base=m.p.length/3,nu=cu.length,nv=cv.length;
  for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const p=[0,0,0],n=[0,0,0];const eu=i==0?-1:i==nu-1?1:0,ev=j==0?-1:j==nv-1?1:0;p[u]=cu[i];p[v]=cv[j];p[ax]=sg*(h[ax]-(eu||ev?b*.45:0));if(eu)p[u]=eu*(h[u]-b*.0);n[ax]=sg;n[u]=eu*.75;n[v]=ev*.75;if(eu)p[u]-=eu*b*.45;if(ev)p[v]-=ev*b*.45;const l=Math.hypot(...n);m.p.push(...R(p).map((q,k)=>q+c[k]));m.n.push(...R(n.map(q=>q/l)));const e=eu||ev?1.12:1;m.c.push(...cc.map(q=>Math.min(1,q*e)),g);m.u.push(0,0);m.v.push(0,0)}
  for(let j=0;j<nv-1;j++)for(let i=0;i<nu-1;i++){const a=base+j*nu+i,q=a+nu;if(sg>0)m.i.push(a,a+1,q,q,a+1,q+1);else m.i.push(a,q,a+1,q,q+1,a+1)}}return m}
const euler=(o)=>[o.rx||0,o.ry||0,o.rz||0];
function box(c,s,color,o={}){const r=euler(o),R=M3(...r);if(o.vis!==false)push(boxMesh(c,s,color,{...o,rot:R}),o);if(o.coll!==false)col.push({t:'box',c,s,r,tag:o.tag||'',grab:!!o.grab,vel:o.vel||null});if(o.occ!==false)occ.push({c,h:s.map(q=>q/2),inv:v=>{const q=[[1,0,0],[0,1,0],[0,0,1]].map(e=>R(e));return q.map(e=>e[0]*v[0]+e[1]*v[1]+e[2]*v[2])}});}
function cylMesh(a,b,r,color,{seg=10,g=0,cap=true,rows=1,r2=r}={}){const cc=hex(color),pts=[],rad=[];for(let i=0;i<=rows;i++){pts.push(a.map((q,k)=>q+(b[k]-q)*i/rows));rad.push(r+(r2-r)*i/rows)}const m=tube(pts,rad,cc,{g,seg});if(cap){const d=b.map((q,k)=>q-a[k]),l=Math.hypot(...d);for(const[e,s,R]of[[a,-1,r],[b,1,r2]]){const n=d.map(q=>q/l*s),B=m.p.length/3,row=s<0?0:pts.length-1;m.p.push(...e);m.n.push(...n);m.c.push(...cc,g);m.u.push(0,0);m.v.push(0,0);for(let i=0;i<=seg;i++){const q=row*(seg+1)+i;m.p.push(m.p[q*3],m.p[q*3+1],m.p[q*3+2]);m.n.push(...n);m.c.push(...cc,g);m.u.push(0,0);m.v.push(0,0)}for(let i=0;i<seg;i++)s<0?m.i.push(B,B+2+i,B+1+i):m.i.push(B,B+1+i,B+2+i)}}return m}
function cyl(a,b,r,color,o={}){push(cylMesh(a,b,r,color,{rows:Math.max(1,Math.round(Math.hypot(...a.map((q,i)=>q-b[i]))/.8)),...o}),o);if(o.coll!==false)col.push({t:'cyl',a,b,rad:r,tag:o.tag||'',grab:!!o.grab})}
const ball=(c,r,color,o={})=>{push(sphere(c,r,hex(color),{g:.5,seg:10,ring:7,...o}),o);if(o.coll)col.push({t:'sph',c,rad:Array.isArray(r)?Math.max(...r):r,tag:o.tag||''})};
function sign(cell,c,w,h,ry,o={}){signs.push({cell,c,w,h,ry,rz:o.rz||0})}
const light=(p,c,i,r,grp=0)=>lights.push({p,c:hex(c).map(q=>q*i*(grp==1?1.2:1.3)),r,grp});

/* ---------- shell ---------- */
function plane(o,u,v,nu,nv,f){const m=empty(),n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],l=Math.hypot(...n);for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++){const p=o.map((q,k)=>q+u[k]*i/nu+v[k]*j/nv);m.p.push(...p);m.n.push(...n.map(q=>q/l));m.c.push(...hex(f(p)),0);m.u.push(0,0);m.v.push(0,0)}for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+nu+1;m.i.push(a,a+1,b,b,a+1,b+1)}return m}
push(plane([-RX,0,RZ],[2*RX,0,0],[0,0,-2*RZ],58,40,()=>C.floor),{floor:1});
const band=(o,u,n)=>{push(plane(o,u,[0,1.55,0],n,4,()=>C.teal));push(plane([o[0],1.55,o[2]],u,[0,.12,0],n,1,()=>C.yel));push(plane([o[0],1.67,o[2]],u,[0,H-1.67,0],n,10,()=>C.cream))};
band([-RX,0,-RZ],[2*RX,0,0],46);band([RX,0,RZ],[-2*RX,0,0],46);band([-RX,0,RZ],[0,0,-1.72],3);band([-RX,0,5.12],[0,0,-14.12],25);
/* west wall has a mirror opening (z 5.12..7.28, y .2..2.35) with a small reflected room behind it */
push(plane([-RX,2.33,7.28],[0,0,-2.16],[0,H-2.33,0],4,9,()=>C.cream));push(plane([-RX,0,7.28],[0,0,-2.16],[0,.22,0],4,1,()=>C.teal));
push(plane([-RX,0,7.9],[0,0,-3.4],[-4,0,0],6,8,()=>C.floor));push(plane([-17,0,7.9],[0,0,-3.4],[0,1.55,0],6,3,()=>C.teal));push(plane([-17,1.55,7.9],[0,0,-3.4],[0,1.6,0],6,3,()=>C.cream));push(plane([-17,0,4.5],[4,0,0],[0,3.1,0],6,5,()=>C.cream));push(plane([-RX,0,7.9],[-4,0,0],[0,3.1,0],6,5,()=>C.cream));push(plane([-17,3.1,4.5],[4,0,0],[0,0,3.4],4,4,()=>0x4a5560));light([-14.6,2.8,6.2],0xffe0ac,4.5,6);band([RX,0,-RZ],[0,0,2*RZ],32);
push(plane([-RX,H,-RZ],[2*RX,0,0],[0,0,2*RZ],26,18,()=>0x4a5560));
for(const[c,s]of[[[0,-.5,0],[30,1,22]],[[0,H+.5,0],[30,1,22]],[[0,3.5,-RZ-.5],[30,9,1]],[[0,3.5,RZ+.5],[30,9,1]],[[-RX-.5,3.5,0],[1,9,22]],[[RX+.5,3.5,0],[1,9,22]]])col.push({t:'box',c,s,r:[0,0,0],tag:'shell',grab:false,vel:null});
/* painted floor: hazard borders, big worn arrows and coloured footprints-style dots */
const paint=(x,z,w,d,c)=>push(plane([x-w/2,.006,z+d/2],[w,0,0],[0,0,-d],Math.max(1,Math.round(w/.5)),Math.max(1,Math.round(d/.5)),()=>c),{floor:1});
for(let x=-7.6;x<7.7;x+=.8)for(const z of[-1.35,1.35])paint(x,z,.4,.16,C.yel);
paint(-10.3,6.2,3.4,3.4,0xc5483a);paint(-10.3,6.2,2.7,2.7,C.white);paint(-10.3,6.2,2.0,2.0,0xc5483a);
for(let i=0;i<7;i++)paint(-7.7+i*1.5,3.1,.6,.6,[C.red,C.yel,C.blue,C.grn][i%4]);
paint(-6,-4.55,8.6,.14,C.blue);paint(9.6,-4,.14,6,C.red);
/* columns (two-tone peeling paint), beams, trusses */
for(const x of[-6.5,0,6.5])for(const z of[-4.2,4.2]){box([x,.75,z],[.62,1.5,.62],C.red,{tag:'col'});box([x,1.58,z],[.7,.16,.7],C.yel,{coll:false});box([x,4.3,z],[.52,5.3,.52],C.cream,{tag:'col'});for(let k=0;k<4;k++)box([x,2.3+k*.55,z+.32],[.6,.09,.12],C.steel,{grab:true,tess:9})}
for(const z of[-4.2,4.2]){box([0,6.3,z],[26,.3,.22],C.org,{tess:1.2});box([0,5.75,z],[26,.14,.16],C.org,{tess:1.2});for(let x=-12.5;x<12.6;x+=1.25)box([x,6.02,z],[.08,.62,.08],C.org,{coll:false,rz:x%2.5?.6:-.6,occ:false,tess:9})}
for(const x of[-9.7,-3.2,3.2,9.7])box([x,6.6,0],[.22,.3,18],0x7f4a2a,{coll:false,tess:1.5});
/* ---------- A/D: main conveyor with the smiling Toy-Matic ---------- */
function belt(cx,cz,len,ax,dir,top=.82,w=1.15){const s=(a,b,c)=>ax=='x'?[a,b,c]:[c,b,a],p=(a,b,c)=>ax=='x'?[cx+a,b,cz+c]:[cx+c,b,cz+a];
 box(p(0,top-.06,0),s(len,.12,w-.16),C.rub,{tag:'belt',vel:ax=='x'?[dir*.7,0,0]:[0,0,dir*.7],vis:false});
 for(const q of[-1,1]){box(p(0,top-.06,q*w/2),s(len,.26,.1),C.blue,{grab:true,tess:.8});box(p(0,top+.13,q*w/2),s(len,.07,.07),C.yel,{grab:true,coll:false,tess:1.2})}
 box(p(0,top-.17,0),s(len,.04,w-.2),C.dark,{coll:false});for(let a=-len/2+.4;a<len/2;a+=1.6)for(const q of[-1,1])box(p(a,(top-.2)/2,q*(w/2-.08)),[.12,top-.2,.12],C.steel,{tess:.5});
 for(let a=-len/2+.2;a<len/2;a+=.5)push(cylMesh(p(a,top-.2,-w/2+.1),p(a,top-.2,w/2-.1),.055,C.steel,{seg:6,cap:false}));
 for(const e of[-1,1])cyl(p(e*len/2,top-.06,-w/2+.06),p(e*len/2,top-.06,w/2-.06),.09,C.steel,{coll:false})}
belt(-.2,0,15,'x',1);belt(8.35,2.2,5.4,'z',-1,.82);
/* Toy-Matic: the belt runs through its mouth */
{const x=.0;for(const s of[-1,1])box([x,1.3,s*1.12],[2.6,2.6,1.0],C.pink,{bev:.14,tag:'mach'});box([x,2.75,0],[2.8,1.55,3.4],C.pink,{bev:.24,tag:'mach'});box([x,3.62,0],[2.2,.24,2.6],C.pur,{bev:.08});
 for(const f of[-1,1]){const X=x+f*1.42;box([X-.03*f,1.96,0],[.12,.14,1.3],C.red,{coll:false,bev:.05});for(let i=0;i<5;i++)box([X,1.84,-.48+i*.24],[.1,.2,.17],C.white,{coll:false,bev:.03,rz:0,g:.3});for(const s of[-1,1]){ball([X-.05*f,2.85,s*.72],[.16,.42,.42],C.white,{g:1});ball([X+.06*f,2.8-.05*s,s*.66],[.1,.2,.2],0x101014,{g:1});box([X,3.36,s*.72],[.12,.1,.8],0x5a2050,{coll:false,rx:s*.28})}for(const s of[-1,1])ball([X-.02*f,2.3,s*1.25],[.06,.2,.2],0xff5a7a,{})}
 cyl([x-.6,3.7,-.6],[x-.6,H,-.6],.3,C.yel,{seg:14});cyl([x+.6,3.7,.6],[x+.6,5.1,.6],.22,C.teal,{seg:12});cyl([x+.6,5.1,.6],[x+.6,5.1,8.9],.22,C.teal,{seg:12,grab:true});for(let z=1.5;z<8.8;z+=1.8)cyl([x+.6,5.1,z],[x+.6,5.1,z+.12],.28,C.steel,{coll:false,seg:12});
 box([x+.4,1.25,1.75],[.9,.6,.3],C.steel,{rx:-.4});for(let i=0;i<6;i++)ball([x+.12+(i%3)*.27,1.38+((i/3)|0)*.2,1.93-((i/3)|0)*.085],.065,[C.red,C.grn,C.yel,C.blue,C.org,C.red][i],{g:1});}
/* second machine: stamping press by belt 2 */
box([8.35,1.0,5.6],[1.9,2.0,1.4],C.grn,{bev:.1});box([8.35,2.4,5.6],[1.5,.9,1.1],C.yel,{bev:.12});cyl([8.35,2.8,5.6],[8.35,4.2,5.6],.16,C.steel,{seg:10});ball([8.35,1.35,4.88],[.5,.42,.1],0x161418,{});
/* overhead claw rail */
box([-3.4,4.75,0],[.18,.2,11],C.yel,{grab:true});for(const z of[-2.2,2.6]){cyl([-3.4,4.65,z],[-3.4,3.2,z],.025,C.dark,{coll:false,seg:5});ball([-3.4,3.1,z],.17,C.red,{});for(let k=0;k<3;k++){const a=k*2.09;push(tube([[-3.4,3.02,z],[-3.4+Math.cos(a)*.24,2.86,z+Math.sin(a)*.24],[-3.4+Math.cos(a)*.1,2.62,z+Math.sin(a)*.1]],.028,hex(C.steel),{g:.6}))}}
/* ---------- B: toy bins you can climb into ---------- */
const toy=(x,y,z,k=(rnd()*6)|0)=>{const c=[C.red,C.yel,C.blue,C.grn,C.pink,C.org][(rnd()*6)|0],r=rr(.11,.2);if(k<2)ball([x,y+r*.8,z],r,c);else if(k<4)push(boxMesh([x,y+r*.7,z],[r*1.5,r*1.5,r*1.5],c,{rot:M3(rr(-.4,.4),rr(0,3),rr(-.4,.4)),bev:.04,tess:9}));else{ball([x,y+r*.6,z],r*.9,c,{seg:8,ring:6});ball([x+r*.2,y+r*1.7,z+r*.3],r*.6,c,{seg:8,ring:6});for(const s of[-1,1])ball([x+s*r*.45,y+r*2.2,z+r*.25],r*.22,c,{seg:6,ring:4})}};
const hides=[];
[[-9.6,C.red],[-7.0,C.yel],[-4.4,C.blue],[-1.8,C.grn]].forEach(([x,c],i)=>{const z=-7.35,w=2.1,d=1.9,h=1.25;box([x,.06,z],[w,.12,d],c);box([x,h/2,z-d/2],[w,h,.1],c,{grab:true});box([x-w/2,h/2,z],[.1,h,d],c,{grab:true});box([x+w/2,h/2,z],[.1,h,d],c,{grab:true});
 if(i==1||i==2){box([x-w/4-.22,h/2,z+d/2],[w/2-.42,h,.1],c,{grab:true});box([x+w/4+.22,h/2,z+d/2],[w/2-.42,h,.1],c,{grab:true});box([x,.17,z+d/2],[1.0,.34,.1],c)}else box([x,h/2,z+d/2],[w,h,.1],c,{grab:true});
 for(const s of[-1,1])box([x,h+.02,z+s*d/2],[w+.14,.1,.18],C.white,{coll:false});for(const s of[-1,1])box([x+s*w/2,h+.02,z],[.18,.1,d+.1],C.white,{coll:false});
 for(let k=0;k<15;k++)toy(x+rr(-.85,.85),.1+rr(0,.12)+(Math.abs(k-7)<3?.1:0),z+rr(-.75,-.1));sign(7,[x,.72,z+d/2+.06],.9,.45,0);hides.push([x,.9,z+.2])});
box([-9.4,1.0,-6.0],[2.0,.07,1.7],C.red,{rx:1.05,grab:true});box([-3.1,.55,-5.9],[1.9,.07,1.0],C.blue,{rx:.0,rz:.5});for(let k=0;k<26;k++)toy(rr(-11.5,-.6),0,rr(-5.9,-4.9));
/* ---------- C: vents: crawlable duct along the north wall, plus overhead ducting ---------- */
{const z=-8.35,x0=1.2,x1=8.6,y=.06,w=1.15,h=1.12,len=x1-x0,cx=(x0+x1)/2,g=0x9aa5ab;box([cx,.03,z],[len,.06,w],g,{tess:.5});box([cx,h,z],[len,.06,w],g,{tess:.5,grab:true});box([cx,h/2,z+w/2],[len,h,.06],g,{tess:.5});box([cx,h/2,z-w/2],[len,h,.06],g,{tess:.5});for(let x=x0;x<=x1+.01;x+=1.85)for(const[c,s]of[[[x,h+.04,z],[.1,.1,w+.12]],[[x,h/2,z+w/2+.03],[.1,h+.1,.1]]])box(c,s,C.steel,{coll:false,tess:9});light([4.9,.8,z],0x66ffd0,1.3,2.6);light([1.9,.8,z],0x66ffd0,.5,1.6);ball([4.9,1.04,z],[.12,.05,.12],0xb8ffe6,{glow:1});hides.push([4.9,.6,z]);
 box([x0-.35,.5,z+.95],[1.0,1.0,.05],C.steel,{rx:-.28,ry:.5,tess:9});for(let i=0;i<6;i++)box([x0-.33,.18+i*.13,z+1.0],[.9,.03,.06],C.dark,{coll:false,ry:.5,rx:-.28,occ:false,tess:9});
 cyl([-12.2,5.6,-7.9],[12.4,5.6,-7.9],.42,g,{seg:14,tag:'duct'});for(let x=-11;x<12;x+=2.3)cyl([x,5.6,-7.9],[x+.1,5.6,-7.9],.48,C.steel,{coll:false,seg:14});for(const x of[-8,3]){cyl([x,5.6,-7.9],[x,4.5,-7.9],.3,g,{seg:12,r2:.42});}
 cyl([RX-.02,4.6,-1],[RX-.3,4.6,-1],1.0,C.dark,{seg:20});}
/* ---------- E: climbing ---------- */
{const x=-12.35;for(const z of[-4.4,-2.1,.2,2.5])for(const dx of[-.4,.4])box([x+dx,2.1,z],[.1,4.2,.1],C.blue,{grab:true,tess:.8});for(const y of[.9,2.0,3.1,4.1])box([x,y,-.95],[1.0,.09,7.1],C.org,{grab:true,tess:.7});
 for(const y of[.95,2.05,3.15])for(let z=-4;z<2.3;z+=rr(.6,1.15)){const s=rr(.3,.55);if(rnd()<.6)push(boxMesh([x+rr(-.12,.1),y+s/2,z],[s,s,s],[C.red,C.yel,C.pink,C.grn,C.wood][(rnd()*5)|0],{rot:M3(0,rr(-.4,.4),0),bev:.03,tess:9}));else toy(x+rr(-.1,.2),y,z)}
 const bl=(p,s,c,ry=0)=>box(p,[s,s,s],c,{bev:.1,ry,grab:true});bl([-11.6,.6,3.75],1.2,C.grn,.1);bl([-10.4,.45,3.55],.9,C.yel,-.2);
 /* mezzanine */
 const my=2.75;box([10.6,my,6.9],[4.7,.16,4.1],C.teal,{grab:true});for(const[a,b]of[[8.45,5.05],[12.7,5.05],[8.45,8.7]])box([a,my/2,b],[.2,my,.2],C.yel,{grab:true});
 for(const y of[my+.5,my+.95]){cyl([8.3,y,4.95],[11.3,y,4.95],.035,C.yel,{grab:true,seg:6});cyl([8.3,y,6.3],[8.3,y,8.95],.035,C.yel,{grab:true,seg:6})}for(const p of[[8.3,4.95],[9.8,4.95],[11.3,4.95],[8.3,6.3],[8.3,7.6]])cyl([p[0],my,p[1]],[p[0],my+.98,p[1]],.04,C.yel,{grab:true,seg:6});
 for(const xx of[11.75,12.45])cyl([xx,0,4.72],[xx,my+1,4.72],.045,C.red,{grab:true,seg:7});for(let y=.35;y<my+.9;y+=.38)cyl([11.75,y,4.72],[12.45,y,4.72],.035,C.white,{grab:true,seg:6});
 bl([5.9,.55,7.7],1.1,C.red,.15);bl([5.5,1.45,7.9],.75,C.blue,-.3);bl([7.0,.4,7.0],.8,C.pur,.5);bl([7.25,1.2,8.1],.7,C.org,.2);box([7.2,.42,8.15],[.9,.84,.9],C.grn,{bev:.1,grab:true});
 /* pipes across the south wall, hand height upward */
 [[2.2,C.red],[2.9,C.yel],[3.6,C.blue]].forEach(([y,c],i)=>{cyl([-6.8,y,8.72-i*.02],[4.8,y,8.72],.09,c,{grab:true,seg:8});for(let x=-6;x<5;x+=2.7)box([x,y,8.86],[.14,.3,.26],C.steel,{coll:false,tess:9})});
 cyl([-2.2,4.4,8.6],[-2.2,.0,8.6],.13,C.grn,{seg:10,grab:true});ball([-2.2,1.3,8.42],[.2,.2,.05],C.red,{});}
/* crates + drums */
box([-4.6,.4,6.3],[.8,.8,.8],C.wood,{ry:.3,bev:.03,grab:true});box([-3.6,.4,6.8],[.8,.8,.8],C.wood,{ry:-.2,bev:.03,grab:true});box([-4.1,1.15,6.6],[.7,.7,.7],C.wood,{ry:.7,bev:.03,grab:true});for(const[x,z,c]of[[2.6,6.6,C.org],[3.4,6.9,C.blue],[2.9,-4.6,C.yel]]){cyl([x,0,z],[x,1.0,z],.32,c,{seg:14});for(const y of[.32,.68])cyl([x,y,z],[x,y+.05,z],.345,C.steel,{coll:false,seg:14})}
/* giant abandoned toy sloth, slumped, one arm missing */
{const s=1.25,o=[-8.9,0,8.0];const g=hex(0xd9a441),cr=hex(0xe8dcc0),dk=hex(0x4a2a1c);const m=sculpt([E([0,.62,0],[.62,.62,.55],g),E([.12,1.62,.12],[.68,.58,.53],g),E([.14,1.5,.47],[.33,.25,.24],cr,{k:.12}),K([-.5,1.1,0],[-.95,.5,.25],.2,.2,g),K([-.95,.5,.25],[-.8,.12,.75],.2,.2,g),K([.12,2.1,.1],[.2,2.5,.2],.15,.05,hex(0x6f8a3a)),K([0,2.1,.1],[-.2,2.4,.18],.13,.05,hex(0x6f8a3a))],{s:.032,tris:2600,paint:(r,x,y,z)=>{const n=noise(x*4,y*4,z*4);return r.map((q,i)=>i<3?q*(.55+.6*n):q)},decals:[E([.12,1.62,.57],[.52,.42,.32],cr),...mir([E([.42,1.58,.52],[.22,.125,.3],dk)]).map(q=>({...q,c:[q.c[0]+.12,q.c[1],q.c[2]]})),E([0,.6,.42],[.4,.42,.3],cr)]});
 const all=merge(m,...[-1,1].map(q=>sphere([.12+q*.26,1.68,.6],.13,hex(0x0b0a10),{g:1})),...[-1,1].flatMap(q=>[0,1].map(k=>tube([[.12+q*.26-.07,1.68+(k?.07:-.07),.74],[.12+q*.26+.07,1.68+(k?-.07:.07),.74]],.018,hex(0xe9dcc0)))),sphere([.13,1.6,.72],[.14,.09,.07],hex(0x23130f),{g:1}),tube([[-.1,1.36,.66],[.12,1.4,.7],[.36,1.34,.65]],.016,hex(0x3a1714)),tube([[.6,1.1,0],[.75,1.0,.05],[.72,.86,.12],[.86,.8,.1],[.82,.66,.18]],.03,hex(0xb8bcc4),{g:.8}));const a=2.75,R=rotY(a);for(let i=0;i<all.p.length;i+=3){const p=R([all.p[i]*s,all.p[i+1]*s,all.p[i+2]*s]),n=R([all.n[i],all.n[i+1],all.n[i+2]]);for(let k=0;k<3;k++){all.p[i+k]=p[k]+o[k];all.n[i+k]=n[k]}}push(all);col.push({t:'box',c:[o[0],1.2,o[2]],s:[1.4,2.4,1.2],r:[0,a,0],tag:'giant',grab:true});}
/* mirror alcove frame on the west wall near spawn (game draws the reflected sloth) */
for(const[c,s]of[[[-12.9,2.42,6.2],[.2,.18,2.5]],[[-12.9,.12,6.2],[.2,.24,2.5]],[[-12.9,1.25,5.05],[.2,2.4,.2]],[[-12.9,1.25,7.35],[.2,2.4,.2]]])box(c,s,C.yel,{bev:.05});for(let i=0;i<9;i++)ball([-12.78,2.42,5.15+i*.263],.05,0xfff0b0,{glow:1});
/* ---------- F: monster territory, north-east ---------- */
box([11.9,.5,-7.9],[1.7,1.0,1.5],C.rub,{ry:.2});box([12.2,1.3,-8.0],[1.1,.8,1.0],0x4a2330,{ry:-.3});box([10.3,.35,-8.1],[1.0,.7,.9],0x6b3a2a,{ry:.5});cyl([9.6,.28,-6.6],[10.7,.32,-6.1],.28,0x5a5f66,{seg:12});
for(let k=0;k<34;k++){const x=rr(8.7,12.5),z=rr(-8.2,-2.6);toy(x,-.03,z)}for(let k=0;k<16;k++){const x=rr(8.6,12.6),z=rr(-8.4,-3),c=[C.red,C.blue,C.yel,C.pink][(rnd()*4)|0],a=rr(0,6.28);push(tube([[x,.07,z],[x+Math.cos(a)*.2,.1,z+Math.sin(a)*.2],[x+Math.cos(a+.6)*.42,.07,z+Math.sin(a+.6)*.42]],[.07,.075,.06],hex(c).map(q=>q*.7),{seg:7}))}
for(let k=0;k<9;k++){const x=rr(8.4,12.4),z=rr(-8,-2.8),l=rr(1.2,3.2);push(tube(Array.from({length:7},(_,i)=>[x+Math.sin(i*1.3+k)*.12*i/3,7-l*i/6,z+Math.cos(i+k)*.1*i/3]),.02,hex([C.red,C.dark,C.yel][k%3]),{seg:5}))}
for(let k=0;k<5;k++)for(let j=0;j<4;j++){const z=-7.6+k*1.15,y=1.2+(k%2)*.5;push(tube([[12.985,y+1.0,z+j*.13],[12.975,y+.4,z+j*.13+.1],[12.985,y-.1,z+j*.13+.3]],[.004,.022,.004],hex(0x1b1410),{seg:4}))}
box([7.6,1.5,-7.55],[.12,.0001,.12],C.red,{coll:false,vis:false,occ:false});
/* warning beacon posts */
for(const[x,z]of[[7.7,-2.3],[7.7,-6.6]]){cyl([x,0,z],[x,2.1,z],.06,C.yel,{seg:7,grab:true});ball([x,2.2,z],[.13,.16,.13],0xff3020,{glow:2});light([x,2.35,z],0xff2a18,3.2,6,1)}
light([11.2,3.6,-5.6],0xff2414,5.5,7.5,1);ball([11.2,3.9,-5.6],[.2,.12,.2],0xff3020,{glow:2});cyl([11.2,4.0,-5.6],[11.2,7,-5.6],.02,C.dark,{coll:false,seg:4});
/* ---------- lamps ---------- */
const lamp=(x,z,c,i,grp=0,y=5.0)=>{cyl([x,y+.3,z],[x,7,z],.02,C.dark,{coll:false,seg:4});push(cylMesh([x,y+.34,z],[x,y,z],.1,C.teal,{r2:.46,seg:14,cap:false}));push(cylMesh([x,y,z],[x,y+.33,z],.45,C.white,{r2:.09,seg:14,cap:false}));ball([x,y+.04,z],[.17,.12,.17],c,{glow:grp==2?3:1});light([x,y-.1,z],c,i,9.5,grp)};
lamp(-10.2,5.6,0xffd9a0,7.5);lamp(-9.8,-1.8,0x9fe8ff,5.5);lamp(-5.4,-6.4,0xffcf8a,6.5);lamp(-4.6,2.4,0xffe0ac,6.5);lamp(2.9,2.4,0xffd090,6.0);lamp(3.6,-3.2,0x8fe0ff,6.5,2);lamp(3.2,6.9,0x9fe8ff,5.0);lamp(10.6,7.4,0xffc67a,5.5,0,5.4);lamp(8.6,.6,0x9fe8ff,4.0,2);
light([0,2.0,0],0xff7a40,2.0,2.6);light([-12.4,2.0,6.2],0xffe6a8,1.6,3);
/* signs: atlas cell, centre, size, yaw */
sign(0,[-10.4,3.5,8.985],2.6,2.6,Math.PI);sign(1,[-12.985,3.9,3.5],1.9,1.9,Math.PI/2);sign(1,[-7.0,1.95,8.98],1.75,1.75,Math.PI);sign(2,[-5.0,1.95,8.98],1.75,1.75,Math.PI);sign(4,[-10.8,3.3,-8.985],1.9,1.9,0);sign(5,[8.0,2.9,-8.985],1.8,1.8,0);sign(5,[12.985,3.4,-3.2],1.7,1.7,-Math.PI/2);sign(6,[1.2,3.4,8.985],2.2,2.2,Math.PI);sign(3,[1.0,2.2,-8.985],1.2,1.2,0);sign(3,[1.325,2.35,0],.0001,.0001,0);sign(0,[-4.4,3.6,-8.985],2.4,2.4,0,{rz:.06});sign(4,[12.985,4.4,3.4],1.8,1.8,-Math.PI/2,{rz:-.08});
/* ---------- bake ---------- */
const all=geo.filter(g=>!g.glow).map(g=>g.m),glows=geo.filter(g=>g.glow);
for(const o of occ){o.ax=[[1,0,0],[0,1,0],[0,0,1]].map(e=>[0,0,0]);const e=[[1,0,0],[0,1,0],[0,0,1]].map(v=>o.inv(v));o.m=e;o.rad=Math.hypot(...o.h)}
function hit(p,d,L,list){for(const o of list){const qx=p[0]-o.c[0],qy=p[1]-o.c[1],qz=p[2]-o.c[2];const m=o.m;let t0=.0,t1=L,ok=true;for(let k=0;k<3;k++){const a=qx*m[0][k]+qy*m[1][k]+qz*m[2][k],b=d[0]*m[0][k]+d[1]*m[1][k]+d[2]*m[2][k];if(Math.abs(b)<1e-7){if(Math.abs(a)>o.h[k]){ok=false;break}}else{let u=(-o.h[k]-a)/b,v=(o.h[k]-a)/b;if(u>v)[u,v]=[v,u];if(u>t0)t0=u;if(v<t1)t1=v;if(t0>t1){ok=false;break}}}if(ok&&t1>.03)return true}return false}
for(const l of lights)l.occ=occ.filter(o=>Math.hypot(...o.c.map((q,i)=>q-l.p[i]))<l.r+o.rad);
const dirs=[];for(let i=0;i<14;i++){const y=1-(i+.5)/14,a=i*2.399,r=Math.sqrt(1-y*y);dirs.push([Math.cos(a)*r,y,Math.sin(a)*r])}
const amb=n=>{const t=n[1]*.5+.5;return[.15+.12*t,.20+.17*t,.25+.19*t]};
function shade(p,n){const q=p.map((v,i)=>v+n[i]*.04),near=occ.filter(o=>Math.abs(o.c[0]-p[0])<o.rad+1.3&&Math.abs(o.c[1]-p[1])<o.rad+1.3&&Math.abs(o.c[2]-p[2])<o.rad+1.3);let a=0,w=0;for(const d0 of dirs){let d=d0;const dt=d[0]*n[0]+d[1]*n[1]+d[2]*n[2];if(dt<0)d=d.map((v,i)=>v-2*dt*n[i]);const c=Math.abs(dt)+.05;w+=c;if(q[1]+d[1]*1.2<0||!hit(q,d,1.2,near)&&q[1]+d[1]*1.2>=0)a+=q[1]+d[1]*1.2<0?c*.35:c}const ao=.25+.75*a/w,L=amb(n).map(v=>v*ao),g=[0,0];
 for(const l of lights){const d=l.p.map((v,i)=>v-q[i]),D=Math.hypot(...d);if(D>l.r)continue;const u=d.map(v=>v/D);let nl=(u[0]*n[0]+u[1]*n[1]+u[2]*n[2]+.25)/1.25;if(nl<=0)continue;if(hit(q,u,D-.25,l.occ))nl*=l.grp?.14:.24;const f=nl*(1-(D/l.r)**2)**2/(1+D*D*.28);if(l.grp==1)g[0]+=f*l.c[0];else if(l.grp==2)g[1]+=f*l.c[1];else for(let k=0;k<3;k++)L[k]+=l.c[k]*f*(.5+.5*ao)}return[L,g,ao]}
function bake(m,floor){for(let i=0;i<m.p.length/3;i++){const p=[m.p[i*3],m.p[i*3+1],m.p[i*3+2]],n=[m.n[i*3],m.n[i*3+1],m.n[i*3+2]];const[L,g,ao]=shade(p,n);let gr=1;if(p[1]<2.2)gr-=.35*(1-p[1]/2.2)*noise(p[0]*1.7,p[1]*2.5,p[2]*1.7);gr*=.78+.4*noise(p[0]*.6+3,p[1]*.6,p[2]*.6+9);const alb=[0,1,2].map(k=>m.c[i*4+k]*gr*[1,.97,.9][k]);
  for(let k=0;k<3;k++)m.c[i*4+k]=Math.min(1,alb[k]*L[k]*.5);const lum=(alb[0]*.3+alb[1]*.55+alb[2]*.15);m.v[i*2]=Math.min(1,g[0]*(alb[0]*.75+lum*.25)*.5);m.v[i*2+1]=Math.min(1,g[1]*lum*.5);
  const a=n.map(Math.abs);const[u,v]=a[1]>a[0]&&a[1]>a[2]?[p[0],p[2]]:a[0]>a[2]?[p[2],p[1]]:[p[0],p[1]];m.u[i*2]=u/2.6;m.u[i*2+1]=-v/2.6}return m}
all.forEach(m=>bake(m));
/* split into 8 chunks so off-screen parts are culled */
const chunks=Array.from({length:8},()=>[]);for(const m of all){if(m.i.length>4500){chunks[7].push(m);continue}let x=0,z=0;for(let i=0;i<m.p.length;i+=3){x+=m.p[i];z+=m.p[i+2]}x/=m.p.length/3;z/=m.p.length/3;chunks[(x<-4.3?0:x<4.3?1:2)+(z<0?0:3)].push(m)}
let T=0;chunks.forEach((c,i)=>{if(!c.length)return;const[v,t]=write(OUT+`factory_${i}.ymesh`,merge(...c));T+=t;console.log('chunk',i,v,t)});console.log('factory tris',T);
/* glows: rgb = colour, uv2.x = 0 steady, 1 red flicker, 2 white flicker */
write(OUT+'factory_glow.ymesh',merge(...glows.map(g=>{const m=structuredClone(g.m);for(let i=0;i<m.v.length;i+=2)m.v[i]=g.glow-1;return m})));
/* signs baked with lighting */
const sm=[];for(const s of signs){if(s.w<.01)continue;const R=rotY(s.ry),m=empty(),n=R([0,0,1]),cr=Math.cos(s.rz),sr=Math.sin(s.rz);for(let j=0;j<=4;j++)for(let i=0;i<=4;i++){const x=(i/4-.5)*s.w,y=(j/4-.5)*s.h,p=R([x*cr-y*sr,x*sr+y*cr,.012]).map((q,k)=>q+s.c[k]);const[L,g]=shade(p,n);m.p.push(...p);m.n.push(...n);m.c.push(...L.map(q=>Math.min(1,q*.5)),0);const hh=s.cell==7?.5:1;m.u.push((s.cell%4+.01+i/4*.98)/4,((s.cell/4|0)+.01+(1-j/4)*.98*hh)/2);m.v.push(Math.min(1,g[0]*.4),Math.min(1,g[1]*.4))}for(let j=0;j<4;j++)for(let i=0;i<4;i++){const a=j*5+i,b=a+5;m.i.push(a,a+1,b,b,a+1,b+1)}sm.push(m)}write(OUT+'factory_signs.ymesh',merge(...sm));
/* light probes for characters: 27x4x19 grid */
const pr=[],NX=27,NY=4,NZ=19;for(let y=0;y<NY;y++)for(let z=0;z<NZ;z++)for(let x=0;x<NX;x++){const p=[-13+x,.4+y*1.5,-9+z];const[L,g]=shade(p,[0,1,0]),[L2,g2]=shade(p,[0,0,1]),[L3,g3]=shade(p,[0,0,-1]);pr.push(...L.map((q,k)=>+((q+L2[k]+L3[k])/3).toFixed(3)),+((g[0]+g2[0]+g3[0])/3).toFixed(3),+((g[1]+g2[1]+g3[1])/3).toFixed(3))}
const belts=[{a:[-7.5,.82,0],b:[7.1,.82,0],w:.97},{a:[8.35,.82,4.8],b:[8.35,.82,-.4],w:.97}];
fs.writeFileSync(OUT+'factory.json',JSON.stringify({col,hides,belts,probe:{n:[NX,NY,NZ],o:[-13,.4,-9],s:[1,1.5,1],d:pr}}));console.log('colliders',col.length,'lights',lights.length);
/* tiling grime texture: R = dirt multiplier, G = paint chips, B = fur streaks */
{const N=512,px=Buffer.alloc((N*3+1)*N);const tn=(x,y,f,s)=>{const X=x/N*f,Y=y/N*f,i=Math.floor(X),j=Math.floor(Y),h=(a,b)=>{const q=Math.sin(((a%f+f)%f)*127.1+((b%f+f)%f)*311.7+s*74.7)*43758.5453;return q-Math.floor(q)},u=(t=>t*t*(3-2*t))(X-i),v=(t=>t*t*(3-2*t))(Y-j);return(h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v};
 const an=(x,y,fx,fy,s)=>{const X=x/N*fx,Y=y/N*fy,i=Math.floor(X),j=Math.floor(Y),h=(a,b)=>{const q=Math.sin(((a%fx+fx)%fx)*127.1+((b%fy+fy)%fy)*311.7+s*74.7)*43758.5453;return q-Math.floor(q)},u=X-i,v=(t=>t*t*(3-2*t))(Y-j);return(h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v};
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const f=.4*tn(x,y,6,1)+.25*tn(x,y,13,2)+.2*tn(x,y,37,3)+.15*tn(x,y,110,4);const drip=an(x,y,60,4,9);const chip=.55*tn(x,y,9,5)+.3*tn(x,y,28,6)+.15*tn(x,y,90,7);const fur=.6*an(x+6*Math.sin(y/N*18.85),y,64,14,11)+.4*an(x,y,128,32,12);const o=y*(N*3+1)+1+x*3;px[o]=Math.min(255,(.62+.5*f+.12*(drip-.5))*215);px[o+1]=Math.max(0,Math.min(255,(chip-.665)*2600));px[o+2]=Math.min(255,(.45+.6*fur)*255)}
 const crcT=[...Array(256)].map((_,n)=>{let c=n;for(let k=0;k<8;k++)c=c&1?0xedb88320^(c>>>1):c>>>1;return c>>>0}),crc=b=>{let c=~0>>>0;for(const q of b)c=crcT[(c^q)&255]^(c>>>8);return(~c)>>>0},ch=(t,d)=>{const b=Buffer.concat([Buffer.from(t),d]),l=Buffer.alloc(4),e=Buffer.alloc(4);l.writeUInt32BE(d.length);e.writeUInt32BE(crc(b));return Buffer.concat([l,b,e])};const ih=Buffer.alloc(13);ih.writeUInt32BE(N,0);ih.writeUInt32BE(N,4);ih[8]=8;ih[9]=2;fs.writeFileSync(OUT+'grime.pngx',Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),ch('IHDR',ih),ch('IDAT',zlib.deflateSync(px)),ch('IEND',Buffer.alloc(0))]))}
