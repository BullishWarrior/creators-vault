// Shared mesh helpers: SDF sculpting for characters, box/cylinder kit for the factory, binary writer.
import {MeshoptSimplifier as MS} from 'meshoptimizer';
import fs from 'fs';
await MS.ready;
export const hex=h=>[(h>>16&255)/255,(h>>8&255)/255,(h&255)/255].map(c=>c<=.04045?c/12.92:((c+.055)/1.055)**2.4);
export const E=(c,r,col,o={})=>({e:1,c,r,col,k:.08,t:0,g:0,...o});
export const K=(a,b,ra,rb,col,o={})=>({a,b,ra,rb,col,k:.07,t:0,g:0,...o});
export const mir=p=>p.flatMap(q=>q.e?[q,{...q,c:[-q.c[0],q.c[1],q.c[2]]}]:[q,{...q,a:[-q.a[0],q.a[1],q.a[2]],b:[-q.b[0],q.b[1],q.b[2]]}]);
function dp(q,x,y,z){if(q.e){const X=x-q.c[0],Y=y-q.c[1],Z=z-q.c[2],[a,b,c]=q.r,k0=Math.sqrt(X*X/a/a+Y*Y/b/b+Z*Z/c/c),k1=Math.sqrt(X*X/a**4+Y*Y/b**4+Z*Z/c**4);return k1<1e-6?-Math.min(a,b,c):k0*(k0-1)/k1}
 const A=q.a,B=q.b,bx=B[0]-A[0],by=B[1]-A[1],bz=B[2]-A[2],px=x-A[0],py=y-A[1],pz=z-A[2],h=Math.max(0,Math.min(1,(px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz)));return Math.sqrt((px-bx*h)**2+(py-by*h)**2+(pz-bz*h)**2)-(q.ra+(q.rb-q.ra)*h)}
export function field(P,sub=[]){return(x,y,z)=>{let d=1e3;for(const q of P){const e=dp(q,x,y,z),h=Math.max(q.k-Math.abs(d-e),0)/q.k;d=Math.min(d,e)-h*h*q.k*.25}for(const q of sub){const e=-dp(q,x,y,z),h=Math.max(.05-Math.abs(d-e),0)/.05;d=Math.max(d,e)+h*h*.0125}return d}}
const hs=(x,y,z)=>{const s=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return s-Math.floor(s)};
export function noise(x,y,z){const i=Math.floor(x),j=Math.floor(y),k=Math.floor(z),f=t=>t*t*(3-2*t),u=f(x-i),v=f(y-j),w=f(z-k),L=(a,b,t)=>a+(b-a)*t;return L(L(L(hs(i,j,k),hs(i+1,j,k),u),L(hs(i,j+1,k),hs(i+1,j+1,k),u),v),L(L(hs(i,j,k+1),hs(i+1,j,k+1),u),L(hs(i,j+1,k+1),hs(i+1,j+1,k+1),u),v),w)}
/* Sculpt: colour attribute = rgb albedo + gloss, uv = (tint amount, fur amount). `scale`/`origin` map model units to metres. */
export function sculpt(P,{decals=[],sub=[],s=.024,tris=1500,scale=1,origin=[0,0,0],paint}={}){
 const lo=[9,9,9],hi=[-9,-9,-9];for(const q of P)for(let i=0;i<3;i++){const L=q.e?[q.c[i]-q.r[i],q.c[i]+q.r[i]]:[Math.min(q.a[i]-q.ra,q.b[i]-q.rb),Math.max(q.a[i]+q.ra,q.b[i]+q.rb)];lo[i]=Math.min(lo[i],L[0]-.09);hi[i]=Math.max(hi[i],L[1]+.09)}
 const F=field(P,sub),[nx,ny,nz]=lo.map((l,i)=>Math.ceil((hi[i]-l)/s)+1),v=new Float32Array(nx*ny*nz),I=(i,j,k)=>i+nx*(j+ny*k);
 for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)v[I(i,j,k)]=F(lo[0]+i*s,lo[1]+j*s,lo[2]+k*s);
 const id=new Int32Array(nx*ny*nz).fill(-1),pos=[],idx=[],cr=[];for(let c=0;c<8;c++)for(let b=0;b<3;b++)if(!(c>>b&1))cr.push([c,c|1<<b]);
 for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){let X=0,Y=0,Z=0,m=0;for(const[a,b]of cr){const va=v[I(i+(a&1),j+(a>>1&1),k+(a>>2))],vb=v[I(i+(b&1),j+(b>>1&1),k+(b>>2))];if(va<0!=vb<0){const t=va/(va-vb);X+=(a&1)+t*((b&1)-(a&1));Y+=(a>>1&1)+t*((b>>1&1)-(a>>1&1));Z+=(a>>2)+t*((b>>2)-(a>>2));m++}}if(m){id[I(i,j,k)]=pos.length/3;pos.push(lo[0]+(i+X/m)*s,lo[1]+(j+Y/m)*s,lo[2]+(k+Z/m)*s)}}
 const quad=(a,b,c,d,f)=>f?idx.push(a,b,c,a,c,d):idx.push(a,c,b,a,d,c);
 for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const o=v[I(i,j,k)]<0;if(o!=v[I(i+1,j,k)]<0)quad(id[I(i,j-1,k-1)],id[I(i,j,k-1)],id[I(i,j,k)],id[I(i,j-1,k)],o);if(o!=v[I(i,j+1,k)]<0)quad(id[I(i-1,j,k-1)],id[I(i-1,j,k)],id[I(i,j,k)],id[I(i,j,k-1)],o);if(o!=v[I(i,j,k+1)]<0)quad(id[I(i-1,j-1,k)],id[I(i,j-1,k)],id[I(i,j,k)],id[I(i-1,j,k)],o)}
 const N=pos.length/3,A=new Float32Array(N*6),nor=new Float32Array(N*3);
 for(let q=0;q<N;q++){const x=pos[q*3],y=pos[q*3+1],z=pos[q*3+2],e=.004;let a=F(x+e,y,z)-F(x-e,y,z),b=F(x,y+e,z)-F(x,y-e,z),c=F(x,y,z+e)-F(x,y,z-e);const l=Math.hypot(a,b,c)||1;nor.set([a/l,b/l,c/l],q*3);
  let w=0,r=[0,0,0,0,0,0];for(const p of P){const g=Math.exp(-Math.max(-.2,dp(p,x,y,z))*60);w+=g;[...p.col,p.g,p.t,p.f??(p.g?0:1)].forEach((t,i)=>r[i]+=g*t)}r=r.map(t=>t/w);
  for(const D of decals){const m=Math.max(0,Math.min(1,.5-dp(D,x,y,z)/(D.soft||.03)));if(m>0){const T=[...D.col,D.g,D.t,D.f??(D.g?0:1)];r=r.map((t,i)=>t+(T[i]-t)*m)}}
  if(paint)r=paint(r,x,y,z,[a/l,b/l,c/l]);A.set(r,q*6)}
 const [o]=MS.simplifyWithAttributes(new Uint32Array(idx),new Float32Array(pos),3,A,6,[.9,.9,.9,.2,.9,.1],null,tris*3,.25);
 return finish(o,pos,nor,A,scale,origin)}
function finish(o,pos,nor,A,scale,origin){const map=new Map(),m={p:[],n:[],c:[],u:[],v:[],i:[]};for(const q of o){if(!map.has(q)){map.set(q,m.p.length/3);for(let t=0;t<3;t++){m.p.push((pos[q*3+t]-origin[t])*scale);m.n.push(nor[q*3+t])}m.c.push(A[q*6],A[q*6+1],A[q*6+2],A[q*6+3]);m.u.push(A[q*6+4],A[q*6+5]);m.v.push(0,0)}m.i.push(map.get(q))}return m}
export const empty=()=>({p:[],n:[],c:[],u:[],v:[],i:[]});
export function merge(...ms){const r=empty();for(const m of ms){const b=r.p.length/3;for(const k of 'pncuv')for(const x of m[k])r[k].push(x);for(const i of m.i)r.i.push(i+b)}return r}
export function mirrorX(m){const r=structuredClone(m);for(let i=0;i<r.p.length;i+=3){r.p[i]*=-1;r.n[i]*=-1}for(let i=0;i<r.i.length;i+=3)[r.i[i+1],r.i[i+2]]=[r.i[i+2],r.i[i+1]];return r}
export function sphere(c,r,col,{g=0,t=0,f=0,seg=14,ring=9,a0=0,a1=Math.PI,rot=null}={}){const R=Array.isArray(r)?r:[r,r,r],m=empty(),ro=rot||(v=>v);for(let j=0;j<=ring;j++)for(let i=0;i<=seg;i++){const th=a0+(a1-a0)*j/ring,ph=i/seg*Math.PI*2,n=[Math.sin(th)*Math.cos(ph),Math.cos(th),Math.sin(th)*Math.sin(ph)],p=ro(n.map((q,k)=>q*R[k]));let nn=ro(n.map((q,k)=>q/R[k]));const l=Math.hypot(...nn);m.p.push(...p.map((q,k)=>q+c[k]));m.n.push(...nn.map(q=>q/l));m.c.push(...col,g);m.u.push(t,f);m.v.push(0,0)}
 for(let j=0;j<ring;j++)for(let i=0;i<seg;i++){const a=j*(seg+1)+i,b=a+seg+1;m.i.push(a,a+1,b,b,a+1,b+1)}return m}
export const rotX=a=>v=>[v[0],v[1]*Math.cos(a)-v[2]*Math.sin(a),v[1]*Math.sin(a)+v[2]*Math.cos(a)];
export const rotY=a=>v=>[v[0]*Math.cos(a)+v[2]*Math.sin(a),v[1],-v[0]*Math.sin(a)+v[2]*Math.cos(a)];
export const comp=(...f)=>v=>f.reduceRight((q,g)=>g(q),v);
export function tube(pts,r,col,{g=0,t=0,f=0,seg=6}={}){const m=empty(),n=pts.length;let up=[0,1,0];for(let j=0;j<n;j++){const a=pts[Math.max(0,j-1)],b=pts[Math.min(n-1,j+1)];let d=b.map((q,k)=>q-a[k]),l=Math.hypot(...d);d=d.map(q=>q/l);if(Math.abs(d[0]*up[0]+d[1]*up[1]+d[2]*up[2])>.95)up=[1,0,0.01];let x=[up[1]*d[2]-up[2]*d[1],up[2]*d[0]-up[0]*d[2],up[0]*d[1]-up[1]*d[0]];l=Math.hypot(...x);x=x.map(q=>q/l);const y=[d[1]*x[2]-d[2]*x[1],d[2]*x[0]-d[0]*x[2],d[0]*x[1]-d[1]*x[0]];up=y;const rr=Array.isArray(r)?r[j]:r;for(let i=0;i<=seg;i++){const a=i/seg*Math.PI*2,nn=x.map((q,k)=>q*Math.cos(a)+y[k]*Math.sin(a));m.p.push(...nn.map((q,k)=>pts[j][k]+q*rr));m.n.push(...nn);m.c.push(...col,g);m.u.push(t,f);m.v.push(0,0)}}
 for(let j=0;j<n-1;j++)for(let i=0;i<seg;i++){const a=j*(seg+1)+i,b=a+seg+1;m.i.push(a,a+1,b,b,a+1,b+1)}return m}
/* .ymesh: magic, vertex count, index count, then pos3 nor3 col4 uv2 uv2b (float32) and indices (int32). Colours stored as sqrt so 8 bits hold dark tones. Godot wants clockwise winding, so flip. */
export function write(file,m){const n=m.p.length/3,b=Buffer.alloc(12+n*56+m.i.length*4);let o=0;b.writeInt32LE(0x4b59,0);b.writeInt32LE(n,4);b.writeInt32LE(m.i.length,8);o=12;const w=(a,f=q=>q)=>{for(let i=0;i<a.length;i++){b.writeFloatLE(f(a[i],i),o);o+=4}};w(m.p);w(m.n);w(m.c,(q,i)=>i%4==3?q:Math.sqrt(Math.max(0,Math.min(1,q))));w(m.u);w(m.v);for(let i=0;i<m.i.length;i+=3){b.writeInt32LE(m.i[i],o);b.writeInt32LE(m.i[i+2],o+4);b.writeInt32LE(m.i[i+1],o+8);o+=12}fs.writeFileSync(file,b);return [n,m.i.length/3]}
