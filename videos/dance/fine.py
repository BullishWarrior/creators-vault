import json,subprocess,glob,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
W,H,N=576,1024,654
src=glob.glob('/root/.claude/uploads/2cca9460-ec1a-5168-9158-b084654cc8de/2db6520d-*.mp4')[0]
raw=subprocess.run(['ffmpeg','-loglevel','error','-i',src,'-vf',f'scale={W}:{H},fps=30','-frames:v',str(N),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
hands=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path='hand_landmarker.task'),num_hands=2,min_hand_detection_confidence=0.2,min_hand_presence_confidence=0.2))
face=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face_landmarker.task'),output_face_blendshapes=True,min_face_detection_confidence=0.2,min_face_presence_confidence=0.2))
def crop(f,cx,cy,half):
    x0,y0=int(cx-half),int(cy-half); s=int(2*half)
    c=np.zeros((s,s,3),np.uint8); xa,ya,xb,yb=max(x0,0),max(y0,0),min(x0+s,W),min(y0+s,H)
    if xb<=xa or yb<=ya: return None,0
    c[ya-y0:yb-y0,xa-x0:xb-x0]=f[ya:yb,xa:xb]
    k=384/s; idx=(np.arange(384)/k).astype(int).clip(0,s-1)
    return mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(c[idx][:,idx])),k
T=json.load(open('track.json'))[:N]
H_=np.full((2,N,2,21,3),np.nan); F=np.full((2,N,5),np.nan)
for f,people in enumerate(T):
    cand=[]
    for p in people:
        im=np.array(p['img'])*[W,H]; h=(im[23]+im[24])/2; cand.append((p,im,h))
    if len(cand)==2 and np.linalg.norm(cand[0][2]-cand[1][2])<25: cand=cand[:1]
    cand.sort(key=lambda c:c[0]['bright'])
    ids=[0,1] if len(cand)==2 else [1 if cand[0][0]['bright']>45 else 0] if cand else []
    for i,(p,im,h) in zip(ids,cand):
        torso=np.linalg.norm((im[11]+im[12])/2-h)
        for s,(el,wr) in enumerate([(13,15),(14,16)]):
            c=im[wr]+(im[wr]-im[el])*0.3
            img,k=crop(fr[f],c[0],c[1],max(torso*0.42,36))
            if img is None: continue
            r=hands.detect(img)
            if r.hand_landmarks:
                wx=[np.hypot(l[0].x-.35-0*l[0].x, l[0].y-.5) for l in r.hand_landmarks]
                wp=((im[wr]-c)*k/384)+0.5
                d=[np.hypot(l[0].x-wp[0],l[0].y-wp[1]) for l in r.hand_landmarks]; j=int(np.argmin(d))
                if d[j]<0.3:
                    w=np.array([[q.x,q.y,q.z] for q in r.hand_world_landmarks[j]])*[1,-1,-1]; H_[i,f,s]=w-w[0]
        head=(im[7]+im[8])/2
        img,k=crop(fr[f],head[0],head[1],max(torso*0.45,34))
        if img is None: continue
        r=face.detect(img)
        if r.face_blendshapes:
            b={c.category_name:c.score for c in r.face_blendshapes[0]}
            F[i,f]=[b['eyeBlinkLeft'],b['eyeBlinkRight'],b['jawOpen'],(b['mouthSmileLeft']+b['mouthSmileRight'])/2,b['mouthPucker']]
np.savez('fine.npz',H=H_,F=F)
for i in range(2): print('dancer',i,'hands',[int(np.isfinite(H_[i,:,s,0,0]).sum()) for s in (0,1)],'faces',int(np.isfinite(F[i,:,0]).sum()))
