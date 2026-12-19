import json,subprocess,sys,numpy as np
from scipy.io import wavfile
SR=44100
base_p,out_p=sys.argv[1],sys.argv[2]
sr,x=wavfile.read(base_p); assert sr==SR
x=x.astype(np.float32)/32768.0
if x.ndim==1: x=np.stack([x,x],1)
D='audio/chars/'
# name, start(s), speaker, caption, colour, gain
L=[('ceau',6.0,'CEAUȘESCU','Comrades! Our golden age has only just begun!','#ff6b6b',1.0),
('load',11.7,'FOREMAN','Load it all. Nothing stays in Romania.','#ffd166',0.95),
('shop',19.2,'CLERK','No bread today. Coupon? Next!','#ffd166',1.0),
('cold',25.2,'NEIGHBOUR','Keep your coat on. The heating is not coming back tonight.','#8ecae6',1.0),
('nurse',29.3,'NURSE','Four hours of power a day. We operate by candlelight.','#b8f2e6',1.0),
('queue',33.6,'WOMAN IN QUEUE','Three hours in the snow. For one loaf.','#8ecae6',1.0),
('officer',39.2,'SECURITATE OFFICER','Tell me, little one. What does your father say at night?','#ff6b6b',1.0),
('clinic',47.0,'WOMAN','Please. The clinic is shut. Where else can I go?','#f4a6d7',1.0),
('orph',53.6,'NURSE','Too many children. Not enough beds.','#b8f2e6',1.0),
('shoot',61.4,'PROTESTER','They\'re shooting! Get down! Get down!','#8ecae6',1.1),
('cheer',65.3,'OFFICER','Smile. Cheer loud. The cameras are watching.','#ff6b6b',1.0)]
duck=np.ones(len(x),np.float32); caps=[]; lines=np.zeros_like(x)
for n,t0,sp,txt,col,g in L:
    raw=subprocess.run(['ffmpeg','-v','error','-i',D+n+'.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
    v=np.frombuffer(raw,np.float32).copy()
    # trim trailing silence
    nz=np.where(np.abs(v)>0.01)[0]; v=v[:nz[-1]+int(0.15*SR)] if len(nz) else v
    v/= (np.abs(v).max()+1e-6); v*=0.9*g
    a=int(t0*SR); b=min(len(x),a+len(v)); v=v[:b-a]
    # slight pan per speaker for separation
    pan=((sum(map(ord,sp))%5)-2)*0.12
    lines[a:b,0]+=v*(1-max(0,pan)); lines[a:b,1]+=v*(1+min(0,pan))
    env=np.ones(len(x),np.float32); r=int(0.12*SR)
    env[a-r:b+r]=0.42
    for i in range(r):
        env[a-r+i]=1-(1-0.42)*(i/r); 
        if b+r-1-i<len(env): env[b+r-1-i]=1-(1-0.42)*(i/r)
    duck=np.minimum(duck,env)
    caps.append([round(t0,2),round(t0+len(v)/SR,2),sp,txt,col])
y=x*duck[:,None]+lines
y/=max(1.0,np.abs(y).max()/0.97)
wavfile.write(out_p,SR,(y*32767).astype(np.int16))
json.dump(caps,open('src/hated/ceau_chars.json','w'),ensure_ascii=False)
print(caps)
