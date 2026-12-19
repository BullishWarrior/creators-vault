import numpy as np, subprocess, json
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR=44100; LEN=58.1; N=int(LEN*SR)
rng=np.random.default_rng(7)
def lp(x,f,o=2): b,a=butter(o,f/(SR/2),'low'); return lfilter(b,a,x)
def hp(x,f,o=2): b,a=butter(o,f/(SR/2),'high'); return lfilter(b,a,x)
def bp(x,a_,b_): return hp(lp(x,b_),a_)
mix=np.zeros(N,np.float32); bed=np.zeros(N,np.float32)
def add(buf,x,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(x))
    if i<N and j>i: buf[i:j]+=x[:j-i]*g
def env(n,a=0.005,d=0.2):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def tone(f,dur,d=0.15,g=1.0,wave='sin'):
    t=np.arange(int(dur*SR))/SR; ph=2*np.pi*np.cumsum(f*np.ones_like(t))/SR if np.isscalar(f) else 2*np.pi*np.cumsum(f)/SR
    w=np.sin(ph) if wave=='sin' else np.sign(np.sin(ph))*0.5+np.sin(ph)*0.3
    return (w*env(len(t),0.004,d)*g).astype(np.float32)
def noise(dur): return rng.standard_normal(int(dur*SR)).astype(np.float32)
def whoosh(dur=0.3,up=True):
    n=noise(dur); t=np.linspace(0,1,len(n)); e=np.sin(np.pi*t)**1.5
    y=bp(n,400,5000)*e; return (y*0.5).astype(np.float32)
def pop(): 
    t=np.arange(int(0.09*SR))/SR; f=500+900*t/0.09; return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.03)*0.6).astype(np.float32)
def impact(g=1.0):
    t=np.arange(int(0.9*SR))/SR; f=90*np.exp(-t*4)+35
    low=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.35)
    tink=sum(np.sin(2*np.pi*fr*t)*np.exp(-t/0.45)*0.18 for fr in (2093,2637,3136,3951,4699))
    return ((low*0.9+tink)*g).astype(np.float32)
# beach ambience
wave_n=lp(noise(LEN),700)*(0.5+0.5*np.sin(np.arange(N)/SR*1.3))*0.12
mix+=wave_n*np.where((np.arange(N)/SR<3.3)|((np.arange(N)/SR>48.5)&(np.arange(N)/SR<51.6)),1,0)
# bite + freeze
for k in range(3): add(mix,(hp(noise(0.09),1500)*env(int(0.09*SR),0.002,0.03)).astype(np.float32),3.05+k*0.05,0.7)
add(mix,impact(1.0),3.3)
t_w=np.arange(int(5.2*SR))/SR; f_w=1800+1800*t_w/5.2
whine=np.sin(2*np.pi*np.cumsum(f_w)/SR)*np.minimum(1,t_w/0.5)*np.minimum(1,(5.2-t_w)/0.6)*0.05
add(mix,whine.astype(np.float32),3.4)
# scene cuts
for t in (3.3,8.6,11.7,16.9,25.6,31.5,38.0,44.0,48.5,51.6): add(mix,whoosh(0.28),t-0.1,0.7)
# label pops
for t in (0.1,9.6,12.2,19.7,22.8,24.3,27.0,29.6,36.3,40.3,44.9,51.8): add(mix,pop(),t,0.8)
# clamp squeeze / snap
tt=np.arange(int(0.5*SR))/SR; add(mix,(np.sin(2*np.pi*np.cumsum(900-1300*tt)/SR)*np.exp(-tt/0.3)*0.4).astype(np.float32),22.75)
add(mix,(hp(noise(0.05),3000)*env(int(0.05*SR),0.001,0.02)*1.3).astype(np.float32),24.2)
add(mix,whoosh(0.35),24.2,0.9)
# nerve zaps
for k in range(8): 
    z=tone(110,0.18,0.08,0.5,'sq'); add(mix,hp(z,150),26.4+k*0.45,0.5)
    add(mix,tone(1500+200*k,0.1,0.05,0.25),26.4+k*0.45+0.05)
# pain bonk, ding
add(mix,impact(0.8),35.3); add(mix,tone(880,0.9,0.5,0.3)+tone(1320,0.9,0.4,0.2),42.4)
add(mix,tone(300,0.08,0.03,0.6),45.2)
# boing + final freeze
tb=np.arange(int(0.6*SR))/SR; add(mix,(np.sin(2*np.pi*np.cumsum(200+300*np.sin(tb*30))/SR)*np.exp(-tb/0.25)*0.4).astype(np.float32),50.9)
add(mix,impact(1.1),51.6); 
add(mix,(np.sin(2*np.pi*np.cumsum(2500+1200*np.arange(int(3*SR))/SR/3)/SR)*np.minimum(1,np.linspace(0,1,int(3*SR))*3)*np.linspace(1,0,int(3*SR))*0.04).astype(np.float32),52.0)
# music bed 8.6 -> 51
bpm=104; beat=60/bpm; notes=[55,55,65.4,49,55,55,73.4,65.4]
t0=8.6; i=0
while t0<51:
    f=notes[i%8]; add(bed,(tone(f*2,beat*0.9,0.18,0.6)+tone(f*4,beat*0.9,0.1,0.15)).astype(np.float32),t0,0.7)
    if i%2==1: add(bed,(tone([220,261.6,329.6,392][(i//2)%4],0.3,0.1,0.22)).astype(np.float32),t0+beat/2,0.6)
    if i%4==0: add(bed,(lp(noise(0.12),900)*env(int(0.12*SR),0.002,0.05)*0.8).astype(np.float32),t0,0.7)
    t0+=beat/2*2/2; i+=1
# voice
raw=subprocess.run(['ffmpeg','-v','error','-i','audio/bf/voice.mp3','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout
v=np.frombuffer(raw,np.float32).copy(); v/=np.abs(v).max(); v*=0.95
vv=np.zeros(N,np.float32); vv[:min(N,len(v))]=v[:N]
venv=np.abs(vv); venv=lp(venv,6,1); venv=np.clip(venv*6,0,1)
bedd=bed*(1-0.65*venv)
out=vv+mix*(1-0.45*venv)+bedd*0.9
out/=max(1,np.abs(out).max()/0.95)
st=np.stack([out,out],1)
wavfile.write('public/audio/bf.wav',SR,(st*32767).astype(np.int16))
print('ok',len(out)/SR)
