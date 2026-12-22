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
def clean(a,med=5,sig=1.3):
    x=np.arange(N); ok=np.isfinite(a); v=np.interp(x,x[ok],a[ok])
    p=np.pad(v,med//2,mode='edge'); v=np.median(np.lib.stride_tricks.sliding_window_view(p,med),axis=1)
    k=np.exp(-0.5*(np.arange(-4,5)/sig)**2); k/=k.sum(); return np.convolve(np.pad(v,4,mode='edge'),k,'valid')
out=[]
for i in range(2):
    print('dancer',i,'seen',int(np.isfinite(size[i]).sum()),'/',N)
    W=np.stack([np.stack([clean(A[i,:,j,c]) for c in range(3)],1) for j in range(len(J))],1)
    hx=clean(hip[i,:,0],9,2.5); sz=clean(size[i],11,4); z=np.clip(5*(1-np.median(sz)/sz),-1.1,1.1)
    out.append(dict(j=np.round(W,3).tolist(), x=np.round((hx-.5)*1.5*(5-z)/5,3).tolist(), z=np.round(z,3).tolist()))
json.dump(out,open('src/motion.json','w'),separators=(',',':'))
