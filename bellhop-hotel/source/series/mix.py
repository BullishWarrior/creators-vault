"""Cut the drawn shots together with voices, sounds, music, captions and cards.
python mix.py PART FRAMES CARDS FXDIR VOICEDIR OUT.mp4 [draft]      Parts 2 and 3 also use the moving graphics of ui.js, in CARDS/../ui"""
import sys,os,subprocess,json,re,tempfile,shutil; import numpy as np; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import shots
P=int(sys.argv[1]); FR,CARDS,FX,VD,OUT=map(os.path.abspath,sys.argv[2:7]); DRAFT='draft' in sys.argv; TL=shots.timeline(P); TOT=TL[-1]['t0']+TL[-1]['len']; SR=48000; N=int(TOT*SR); TMP=tempfile.mkdtemp(); W,H=(540,960) if DRAFT else (1080,1920); HQ=P>1; UI=os.path.join(os.path.dirname(CARDS),'ui')
def ff(*a): subprocess.run(['ffmpeg','-y','-v','error',*map(str,a)],check=True)
def dec(p,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
# ---------------------------------------------------------------- sound
rng=np.random.default_rng(3); VO=np.zeros((N,2),np.float32); SFX=VO.copy(); AMB=VO.copy(); MUS=VO.copy(); cache={}
def fx(n,af='anull'):
    if (n,af) not in cache: x=dec(f'{FX}/{n}.mp3',af); cache[n,af]=x*(.6/max(abs(x).max(),1e-6)) if n not in('hotel','night','town','dance','chase') else x
    return cache[n,af]
def put(B,x,t,v=1):
    a=int(round(t*SR)); s=max(0,-a); a=max(a,0); n=min(len(x)-s,N-a)
    if n>0: B[a:a+n]+=x[s:s+n]*v
def ir(sec): t=np.arange(int(sec*SR))/SR; h=rng.standard_normal((len(t),2))*np.exp(-6.5*t/sec)[:,None]; h[:int(.012*SR)]=0; F=np.fft.rfft(h,axis=0); q=np.fft.rfftfreq(len(h),1/SR); F*=(1/(1+(q/2600)**4)*(q**2/(q**2+250**2)))[:,None]; h=np.fft.irfft(F,len(h),axis=0); return h/np.sqrt((h**2).sum(0)) # soft room, no hiss
IR={'hotel':(ir(.55),.09),'hall':(ir(1.1),.15)}
def wet(x,k):
    h,w=IR[k]; n=len(x)+len(h); m=1<<int(np.ceil(np.log2(n))); return np.pad(x,((0,len(h)),(0,0)))+w*np.fft.irfft(np.fft.rfft(x,m,0)*np.fft.rfft(h,m,0),m,0)[:n].astype(np.float32)
def edge(x,a,b):
    n=len(x); a,b=int(a*SR),int(b*SR); x=x.copy()
    if a: x[:a]*=np.linspace(0,1,a)[:len(x[:a]),None]
    if b: x[-b:]*=np.linspace(1,0,b)[-len(x[-b:]):,None]
    return x
talk=np.zeros(N,np.float32); WETFX={'heavystep','rattle','jaw','lunge','drop','sprint','walk','crack','scream2','slam','shock','clunk','mash','tap','bite'}
for e in TL:
    n=e['shot']['name']; hall=n in('p2_theo','p2_selfie','p2_run','p2_kind','p2_face','p2_stop','p2_eat','p2_vote','p3_come')
    for i,a,b in e['lines']:
        x=np.fromfile(f'{VD}/{i}.f32',np.float32); x=np.stack([x,x],1); narr=i in('00_0','06_1','06_2','12_0','12_3','12_5','14_0','14_3')
        if not narr and e['shot']['amb']=='hotel': x=wet(x,'hall' if hall else 'hotel')
        put(VO,x,e['t0']+a); talk[int((e['t0']+a)*SR):int((e['t0']+b)*SR)]=1
    for f,t,v,k in e['fx']: # s = where to start inside the sound, d = how long, fi/fo = fades, pan = -1 left .. 1 right
        x=fx(f)
        if k:
            x=x[int(k.get('s',0)*SR):]; x=x[:int(k['d']*SR)] if 'd' in k else x; x=edge(x,min(k.get('fi',.004),len(x)/SR/2),min(k.get('fo',.12),len(x)/SR/2)); x=x*np.array([1-max(k.get('pan',0),0),1+min(k.get('pan',0),0)],np.float32)
        if f=='dance': x=x*1.0
        put(SFX,wet(x,'hall' if hall else 'hotel') if HQ and f in WETFX and e['shot']['amb']=='hotel' else x,e['t0']+t,min(v,1.4))
def loop(x,pos,n): i=(np.arange(n)+int(pos*SR))%len(x); return x[i]
def runs(key):
    out=[]
    for e in TL:
        k=key(e)
        if out and out[-1][0]==k: out[-1][2]=e['t0']+e['len']
        else: out.append([k,e['t0'],e['t0']+e['len']])
    return out
for k,a,b in runs(lambda e:e['shot']['amb']):
    if k: x=fx(k); x=x*(.017/np.sqrt((x**2).mean())); put(AMB,edge(loop(x,a*.7,int((b-a)*SR)),.4,.3),a)
VOL={'dance':.95,'chase':.75,'piano':1.0}
for e in TL:
    m=e['shot']['music']
    if not m: continue
    n_,v,lp=m; d=e['shot']['fx'].get('musicend',e['len']); af=f'lowpass=f={lp},lowpass=f={lp},volume=1.6' if lp else 'anull'; x=fx(n_,af); pos=e['mpos']+(.45 if n_=='dance' else 0); n=int(d*SR)
    if n_=='dance': y=loop(x,pos,n)
    else: y=np.zeros((n,2),np.float32); s=x[int(pos*SR):int(pos*SR)+n]; y[:len(s)]=s
    put(MUS,edge(y,.02,.05 if 'musicend' in e['shot']['fx'] or n_=='dance' else .25),e['t0'],v*VOL[n_])
k=int(.12*SR); c=np.cumsum(np.concatenate([np.zeros(k),talk,np.zeros(k)])); duck=(c[2*k:]-c[:-2*k])/(2*k); duck=np.clip(duck[:N]*1.4,0,1)[:,None]
MUS*=1-.68*duck; SFX*=1-.45*duck; A=VO+SFX+AMB*(1-.3*duck)+MUS
for e in TL: # a hard cut to black takes the room tone with it
    if e['shot']['fx'].get('black') and e['shot']['name']=='p3_end': pass
A=edge(A,0,.25)
def master(x,o,I=-14.5): # one steady volume change for the whole part, then a limiter that only touches stray peaks
    x.astype(np.float32).tofile(f'{TMP}/a.f32'); raw=['-f','f32le','-ar',SR,'-ac',2,'-i',f'{TMP}/a.f32']; g=0
    def lufs(af): t=subprocess.run(['ffmpeg','-hide_banner',*map(str,raw),'-af',af+'loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr; return json.loads(t[t.rindex('{'):t.rindex('}')+1])
    lim=lambda g:f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=disabled,aresample={SR},'
    J=lufs(''); g=I-float(J['input_i']); K=lufs(lim(g)); g+=I-float(K['input_i']); K=lufs(lim(g)); ff(*raw,'-af',lim(g)[:-1],'-ar',SR,'-c:a','pcm_s24le',o); y=abs(x).max(1)*10**(g/20)
    print('gain',round(g,1),'dB; final',K['input_i'],'LUFS, peak',K['input_tp'],'dB; limiter works on',round(100*(y>.8).mean(),3),'% of the time, up to',round(20*np.log10(max(y.max()/.8,1)),1),'dB'); return J
J=master(A,f'{TMP}/a.wav')
if 'audio' in sys.argv: shutil.copy(f'{TMP}/a.wav',OUT); master(VO,OUT.replace('.wav','_voices.wav'),-16)
rm=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1); print('levels dB voice',rm(VO[talk>0]),'music',rm(MUS[abs(MUS).sum(1)>0]) if abs(MUS).max()>0 else '-','sfx',rm(SFX),'amb',rm(AMB),'in',J['input_i'],'LUFS')
if 'audio' in sys.argv: shutil.rmtree(TMP); sys.exit()
# ---------------------------------------------------------------- captions
COL=dict(milo='23B3F0',poppy='8A7BFF',dad='7DDC8C',mom='D8E04A',theo='FFB45C',vesper='E88AD0'); ts=lambda t:'%d:%02d:%05.2f'%(t//3600,t//60%60,t%60) # BGR
ev=[]
def say(style,a,b,t): ev.append(f'Dialogue: 0,{ts(a)},{ts(b)},{style},,0,0,0,,{t}')
esc=lambda s:s.replace('{','').replace('}','')
def big(t,w,now): return '{\\fscx126\\fscy126}'+t+'{\\fscx100\\fscy100}' if HQ and len(re.sub('[^A-Za-z]','',w))>1 and w.upper()==w else t
for e in TL:
    v=e['shot']['fx'].get('vote')
    for i,a,b in e['lines']:
        L=shots.LINES[i]; ws=L['words']
        if v and v[1]==i: ws=ws[:v[2]]
        g=[]; cur=[]
        for w in ws:
            cur.append(w)
            if len(cur)>=4 or len(' '.join(x[0] for x in cur))>16 or re.search(r'[.!?]$',w[0]): g.append(cur); cur=[]
        if cur: g.append(cur)
        T0=e['t0']+a
        for q,c in enumerate(g):
            endg=min(c[-1][2]+.25,max(g[q+1][0][1]-.05,0) if q+1<len(g) else 9e9,e['t0']+e['len']-T0)
            for j,w in enumerate(c):
                s=w[1] if j else max(w[1]-.05,0); z=min(c[j+1][1],endg) if j+1<len(c) else endg
                if z-s<.02: continue
                pop='\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)' if j==0 else ''
                say('Cap',T0+s,T0+z,'{'+pop+'}'+' '.join(big(('{\\c&H%s&}%s{\\c&HFFFFFF&}'%(COL[L['who']],esc(x[0])) if x is w else esc(x[0])),x[0],x is w) for x in c))
    n=e['shot']['fx'].get('nights')
    if n:
        k=[*n,None]; w=[x for x in shots.LINES['06_1']['words']]; t4=e['lines'][0][1]+w[-1][1]; k[3]=t4
        for i,t in enumerate(k): say('Night',e['t0']+t,e['t0']+(k[i+1] if i<3 else e['len']),('{\\c&H3A3AFF&}' if i==3 else '')+'{\\fscx125\\fscy125\\t(0,140,\\fscx100\\fscy100)}'+f'NIGHT {i+1}')
    if e['shot']['fx'].get('rec'):
        m=int(e['len']*8)
        for i in range(m): say('Views',e['t0']+i/8,e['t0']+(i+1)/8,f'{int(1204*(1+i/m*2)**3.4):,} watching')
ass=f"""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,-1,0,1,8,3,2,90,90,500,1
Style: Night,Inter Display Black,150,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,-2,0,1,9,4,8,60,60,300,1
Style: Views,Inter ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,3,1,9,100,100,268,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(ev)+'\n'; open(f'{TMP}/c.ass','w').write(ass)
# ---------------------------------------------------------------- picture, shot by shot
def clip(q):
    k,e=q; s=e['shot']; f=s['fx']; n=round(e['len']*24); o=f'{TMP}/{k:02d}.mp4'; cd=f.get('card'); d=f'{TMP}/{k:02d}'; os.makedirs(d)
    cn='card%d'%cd[0] if cd else ''
    if cd is not None and HQ and os.path.isdir(f'{UI}/{cn}'):
        for i in range(n): os.symlink(f'{UI}/{cn}/{min(i,len(os.listdir(UI+"/"+cn))-1):04d}.png',f'{d}/{i:04d}.png')
        ff('-framerate',24,'-i',f'{d}/%04d.png','-frames:v',n,'-vf',f'scale={W}:{H},setsar=1','-c:v','libx264','-preset','veryfast','-crf',12,'-pix_fmt','yuv420p','-r',24,'-threads',2,o); return o
    if cd is not None: a,b=1.0,1.06; src=['-loop',1,'-framerate',24,'-i',f'{CARDS}/{s["name"] if cd[0] else "endcard"}.png']; pre=''
    else:
        a,b=f.get('push',(1,1.03)); m=round(e['len']*s['fps'])
        for i in range(n):
            t=i/24; j=min(int(t*s['fps']+1e-6),m-1); p=f'{FR}/{s["name"]}/{j:04d}.png'
            for c,x,y in f.get('cuts',()):
                if x<=t<y: p=f'{FR}/{c}/{min(int((t-x)*s["fps"]),round((y-x)*s["fps"])-1):04d}.png'
            if not os.path.exists(p): raise SystemExit('missing '+p)
            os.symlink(p,f'{d}/{i:04d}.png')
        src=['-framerate',24,'-i',f'{d}/%04d.png']; pre=f'scale={W}:{H}:flags=lanczos,unsharp=3:3:.35,'
        if HQ: # the camera really moves in these, so no zooming of the finished picture: it stays razor sharp
            pre=f'scale={W}:{H}:flags=lanczos,unsharp=3:3:.25,'
            for c,x,y in f.get('cuts',()):
                if c=='p2_past': pre+=f"colorchannelmixer=.98:.42:.10:0:.62:.62:.08:0:.30:.36:.22:enable='between(t,{x-.01},{y-.02})',noise=alls=14:allf=t:enable='between(t,{x-.01},{y-.02})',vignette=PI/6:enable='between(t,{x-.01},{y-.02})',"
            vf=pre+'eq=gamma=1.12:saturation=1.06:contrast=1.02'+(f",drawbox=c=black:t=fill:enable='gte(t,{f['black']})'" if f.get('black') else '')+',setsar=1'; ff(*src,'-frames:v',n,'-vf',vf,'-c:v','libx264','-preset','veryfast','-crf',12,'-pix_fmt','yuv420p','-r',24,'-threads',2,o); return o
    sh=f.get('shake',0)*9*W/1080; u=f'(on/{max(n-1,1)})'; z=f'({a}+({b-a:.4f})*{u})'+(f'*{1+.02*max(f.get("shake",0),0):.3f}' if sh else ''); dx=f'{sh:.2f}*(sin(on*2.3)+.6*sin(on*3.7+1))*(1-.6*{u})' if sh else '0'; dy=f'{sh:.2f}*(sin(on*2.9+2)+.6*sin(on*4.3))*(1-.6*{u})' if sh else '0'
    ix=f'(W/2*(1-1/({z})))'; iy=f'(H/2*(1-1/({z})))'; X0,X1,Y0,Y1=f'{ix}+{dx}',f'W-{ix}+{dx}',f'{iy}+{dy}',f'H-{iy}+{dy}'
    vf=pre+f"format=yuv444p,perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y1}':x3='{X1}':y3='{Y1}':sense=source:interpolation=cubic:eval=frame"+(',eq=gamma=1.16:saturation=1.10:contrast=1.03,vignette=PI/11' if cd is None else f',scale={W}:{H}')
    if f.get('black'): vf+=f",drawbox=c=black:t=fill:enable='gte(t,{f['black']})'"
    ff(*src,'-frames:v',n,'-vf',vf+',setsar=1','-c:v','libx264','-preset','veryfast','-crf',14,'-pix_fmt','yuv420p','-r',24,'-threads',2,o); return o
with ThreadPoolExecutor(3) as p: cl=list(p.map(clip,enumerate(TL)))
open(f'{TMP}/l.txt','w').write(''.join(f"file '{c}'\n" for c in cl)); inp=['-f','concat','-safe',0,'-i',f'{TMP}/l.txt','-i',f'{TMP}/a.wav']; g=f"[0:v]"; fc=''; ix=2; last='0:v'
def seq(name,t): # a moving graphic from ui.js that starts at t
    global fc,ix,last,inp
    n=len(os.listdir(f'{UI}/{name}')); inp+=['-framerate',24,'-i',f'{UI}/{name}/%04d.png']; fc+=f"[{ix}:v]scale={W}:{H},format=rgba,setpts=PTS+{t:.4f}/TB[o{ix}];[{last}][o{ix}]overlay=enable='between(t,{t-.01:.3f},{t+n/24-.02:.3f})':eof_action=pass[v{ix}];"; last=f'v{ix}'; ix+=1
fr=lambda t:round(t*24)/24
for e in TL:
    f=e['shot']['fx']
    if HQ and f.get('live'): seq(f"live{f['live']}",fr(e['t0']))
    if HQ and f.get('ended'): seq('ended',fr(e['t0']+f['ended']))
    if f.get('vote'): t=e['t0']+[a for i,a,_ in e['lines'] if i==f['vote'][1]][0]+shots.LINES[f['vote'][1]]['words'][f['vote'][2]][1]-.1; z=e['t0']+e['len']; im=f'{CARDS}/vote{P}.png'; fade=f'fade=in:st={t:.2f}:d=0.35:alpha=1,'
    elif f.get('rec'): t=e['t0']; z=t+e['len']; im=f'{CARDS}/rec.png'; fade=''
    else: continue
    if HQ and f.get('vote') and os.path.isdir(f'{UI}/vote{P}'): seq(f'vote{P}',fr(t)); continue
    inp+=['-loop',1,'-framerate',24,'-t',f'{TOT:.3f}','-i',im]; fc+=f"[{ix}:v]scale={W}:{H},format=rgba,{fade}null[o{ix}];[{last}][o{ix}]overlay=enable='between(t,{t:.3f},{z-.02:.3f})':eof_action=pass[v{ix}];"; last=f'v{ix}'; ix+=1
if os.path.exists(f'{CARDS}/text{P}.png'): inp+=['-loop',1,'-framerate',24,'-t',f'{TOT:.3f}','-i',f'{CARDS}/text{P}.png']; fc+=f"[{ix}:v]scale={W}:{H},format=rgba[o{ix}];[{last}][o{ix}]overlay=eof_action=pass[v{ix}];"; last=f'v{ix}'; ix+=1 # words that stay up the whole time
ff(*inp,'-filter_complex',fc+f"[{last}]ass={TMP}/c.ass[v]",'-map','[v]','-map','1:a','-c:v','libx264','-preset','veryfast' if DRAFT else 'medium','-crf',24 if DRAFT else 15,'-maxrate','24M','-bufsize','48M','-pix_fmt','yuv420p','-r',24,'-c:a','aac','-b:a','192k','-t',f'{TOT:.3f}','-movflags','+faststart',OUT); shutil.rmtree(TMP); print('wrote',OUT,round(TOT,1),'s')
