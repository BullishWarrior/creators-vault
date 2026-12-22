# Identify each detected person by how much of the whole torso is blue (dancer B wears blue).
import json,glob,subprocess,numpy as np
W,H=576,1024
src=glob.glob('/root/.claude/uploads/2cca9460-ec1a-5168-9158-b084654cc8de/2db6520d-*.mp4')[0]
raw=subprocess.run(['ffmpeg','-loglevel','error','-i',src,'-vf',f'scale={W}:{H},fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3).astype(int)
T=json.load(open('track.json'))
vals=[]
for f,people in zip(fr,T):
    for p in people:
        im=np.array(p['img'])[[11,12,23,24]]*[W,H]
        x0,y0=im.min(0); x1,y1=im.max(0); mx=(x1-x0)*0.2; my=(y1-y0)*0.12
        c=f[max(int(y0+my),0):max(int(y1-my),1),max(int(x0+mx),0):max(int(x1-mx),1)]
        frac=float(((c[...,2]-c[...,0])>55).mean()) if c.size else 0.0
        p['bright']=frac*200; vals.append(frac)
json.dump(T,open('track.json','w'))
print(np.histogram(vals,bins=10,range=(0,1))[0])
