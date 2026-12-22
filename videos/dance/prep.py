import json,numpy as np
T=json.load(open('track.json'))[:654]; N=len(T)
J=[0,7,8,11,12,13,14,15,16,19,20,23,24,25,26,27,28,31,32]
A=np.full((2,N,len(J),3),np.nan); hip=np.full((2,N,2),np.nan); size=np.full((2,N),np.nan)
for f,people in enumerate(T):
    cand=[]
    for p in people:
        im=np.array(p['img'])*[576,1024]; h=(im[23]+im[24])/2; s=(im[11]+im[12])/2
        cand.append((p,h,np.linalg.norm(s-h)))
    if len(cand)==2 and np.linalg.norm(cand[0][1]-cand[1][1])<25: cand=cand[:1]   # same person twice
    cand.sort(key=lambda c:c[0]['bright'])
    if len(cand)==2: ids=[0,1]
    elif len(cand)==1: ids=[1 if cand[0][0]['bright']>45 else 0]
    else: ids=[]
    for i,(p,h,sz) in zip(ids,cand):
        w=np.array(p['w'])[J]*[1,-1,-1]
        up=(w[3]+w[4])/2-(w[11]+w[12])/2; legs=(w[15]+w[16])/2
        if up[1]/np.linalg.norm(up)<0.6 or legs[1]>-0.4 or np.mean(np.array(p['img'])[[11,12,23,24],0].std())>9: continue
        A[i,f]=w; hip[i,f]=h/[576,1024]; size[i,f]=sz
def clean(a,med=3,sig=0.6):
    x=np.arange(N); ok=np.isfinite(a); v=np.interp(x,x[ok],a[ok])
    p=np.pad(v,med//2,mode='edge'); v=np.median(np.lib.stride_tricks.sliding_window_view(p,med),axis=1)
    k=np.exp(-0.5*(np.arange(-4,5)/sig)**2); k/=k.sum(); return np.convolve(np.pad(v,4,mode='edge'),k,'valid')
out=[]
for i in range(2):
    print('dancer',i,'seen',int(np.isfinite(size[i]).sum()),'/',N)
    W=np.stack([np.stack([clean(A[i,:,j,c]) for c in range(3)],1) for j in range(len(J))],1)
    hx=clean(hip[i,:,0],9,2.5); sz=clean(size[i],11,4); z=np.clip(5*(1-np.median(sz)/sz),-1.1,1.1)
    out.append(dict(j=np.round(W,3).tolist(), x=np.round((hx-.5)*1.5*(5-z)/5,3).tolist(), z=np.round(z,3).tolist()))

# fingers and faces
Fn=np.load('fine.npz'); Hs,F=Fn['H'],Fn['F']; x=np.arange(N)
for i in range(2):
    hs=[]
    for side in (0,1):
        h=Hs[i,:,side].reshape(N,63); ok=np.isfinite(h[:,0]); idx=x[ok]
        near=np.array([np.abs(idx-f).min() if len(idx) else 99 for f in x])
        v=np.stack([clean(h[:,c]) for c in range(63)],1)
        hs.append([None if near[f]>8 else np.round(v[f],3).tolist() for f in x])
    out[i]['h']=hs
    face=np.stack([clean(F[i,:,c],3,0.7) for c in range(5)],1)
    face[:,:2]=np.clip((face[:,:2]-np.percentile(face[:,:2],50))/0.4,0,1)
    out[i]['f']=np.round(face,2).tolist()
# one dancer passes in front of the other: keep the hidden one behind
def behind(back,front,a,b):
    zb,zf=np.array(out[back]['z']),np.array(out[front]['z'])
    w=np.clip(np.minimum(x-(a-10),(b+10)-x)/10,0,1)
    out[back]['z']=np.round(zb*(1-w)+np.minimum(zb,zf-0.5)*w,3).tolist()
behind(1,0,484,550)
w=np.clip((x-574)/10,0,1)
out[1]['z']=np.round(np.array(out[1]['z'])*(1-w)+np.minimum(out[1]['z'],-0.1)*w,3).tolist()
behind(0,1,584,N)
# Frames 596-653: dancer A is hidden behind B, so the tracker cannot see them. Keyed by hand from the source frames.
K=[596,602,608,615,630,638,645,653]
EL=[(.2,-.2),(.22,-.18),(.27,-.1),(.3,.0),(.3,.0),(.29,-.05),(.28,-.07),(.3,-.02)]
WR=[(.34,-.3),(.4,-.25),(.4,0),(.32,.27),(.36,.25),(.24,.19),(.27,.17),(.27,.24)]
jt=np.array(out[0]['j']); w=np.clip((x-590)/8,0,1)
stand={3:(.19,.5,0),4:(-.19,.5,0),11:(.1,0,0),12:(-.1,0,0),13:(.11,-.43,0),14:(-.11,-.43,0),15:(.12,-.85,0),16:(-.12,-.85,0),17:(.13,-.9,.12),18:(-.13,-.9,.12),0:(0,.72,.1),1:(.08,.71,0),2:(-.08,.71,0)}
for f in range(590,N):
    pose={k:np.array(v,float) for k,v in stand.items()}
    for side,sh,el,wr,ix in ((1,3,5,7,9),(-1,4,6,8,10)):
        e=[np.interp(f,K,[p[c] for p in EL]) for c in (0,1)]; h=[np.interp(f,K,[p[c] for p in WR]) for c in (0,1)]
        pose[el]=pose[sh]+[side*e[0],e[1],.04]; pose[wr]=pose[sh]+[side*h[0],h[1],.1]; pose[ix]=pose[wr]+(pose[wr]-pose[el])*0.3
    for k,v in pose.items(): jt[f,k]=jt[f,k]*(1-w[f])+v*w[f]
out[0]['j']=np.round(jt,3).tolist()
for side in (0,1):
    for f in range(594,N): out[0]['h'][side][f]=None
out[0]['y']=np.round(0.2*w,3).tolist(); out[0]['x']=np.round(np.array(out[0]['x'])*(1-w)+(np.array(out[1]['x'])+.02)*w,3).tolist()
json.dump(out,open('src/motion.json','w'),separators=(',',':'))
