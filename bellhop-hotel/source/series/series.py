"""Animated 3-part series. Draws one shot per process.
python series.py SHOT OUTDIR FACEDIR VOICEDIR W H SAMPLES [still SECONDS | first last]"""
import sys,os,math; HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.dirname(HERE); sys.path[:0]=[SRC,HERE]
import re,numpy as np,shots
SHOT,OUT,FDIR,VDIR=sys.argv[1:5]; W,H,SPP=map(int,sys.argv[5:8]); SPP=max(SPP,{'p2_run':2,'p3_all':2}.get(SHOT,1)); REST=sys.argv[8:]
E=None
for p in shots.PARTS:
    for e in shots.timeline(p):
        if e['shot']['name']==SHOT: E=e
        for c,a,b in e['shot']['fx'].get('cuts',()):
            if c==SHOT: E=dict(shot=dict(name=c,fps=e['shot']['fps'],fx={}),t0=e['t0']+a,len=b-a,lines=[],fx=[],beat=0)
FPS=E['shot']['fps']; LEN=E['len']; NF=round(LEN*FPS); TOWN=SHOT in('p1_town','p1_where','p1_afford','p1_leave','p1_car','p3_street','p3_window','p3_home','p3_door','p3_bags','p3_stop','p3_vote','p3_end'); NIGHT=SHOT.startswith('p3') or SHOT=='p1_car'
KEEP=(OUT,W,H,SPP); HQ=not SHOT.startswith('p1') # Part 1 keeps its first look, later parts use the sharper one
# ---------------- borrow the cast, the town and the lamps from characters.py
mode='town' if TOWN else 'hotel'; sys.argv=['x',mode,'x','1','1','1',FDIR]; src=open(SRC+'/characters.py').read(); __file__=SRC+'/characters.py'
cut=lambda a,b: src[src.index(a):src.index(b)]
exec(compile(src[:src.index("if mode=='cast':")],'characters','exec')); exec(compile(cut('def lights(room):',"if mode in('mirror'"),'lights','exec'))
if TOWN: exec(compile(cut("if mode in('town','home'):","    if mode=='home':"),'town','exec')); SKY,SKQ,SKW,CAR=e,q,w,k
OUT,W,H,SPP=KEEP; from mathutils import Matrix,Quaternion; import dances
sm=lambda x:(lambda u:u*u*(3-2*u))(min(max(x,0),1)); ramp=lambda t,a,b:sm((t-a)/(b-a)); S1=lambda x:math.sin(2*math.pi*x); PI=math.pi; B=-W_
# ---------------- voices -> mouths
SAY={}
for i,a,b in E['lines']:
    x=np.fromfile(f'{VDIR}/{i}.f32',np.float32); e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'))[::2000]; e=e/np.percentile(e,95) if len(e) else e; SAY.setdefault(shots.LINES[i]['who'],[]).append((a,b,e))
NARR={'00_0','06_1','06_2','12_0','12_3','12_5','14_0','14_3'}
if any(i in NARR for i,_,_ in E['lines']): SAY.pop('milo',None) if SHOT not in('p2_vote',) else SAY.update(milo=SAY['milo'][:1])
def loud(n,t):
    for a,b,e in SAY.get(n,()):
        k=int((t-a)*24+.5)
        if 0<=k<len(e): return float(e[k])
    return 0.
def talking(n,t): return max([ramp(t,a-.15,a+.1)*(1-ramp(t,b-.1,b+.25)) for a,b,_ in SAY.get(n,())] or [0])
def _vis(w): # rough mouth shape for every letter group
    o=[]; w=re.sub(r"[^a-z]","",w.lower())
    for g in re.findall(r'th|sh|ch|oo|ou|ow|ee|ea|ay|ai|ie|[a-z]',w): v={'th':4,'sh':3,'ch':3,'oo':3,'ou':2,'ow':2,'ee':4,'ea':4,'ay':4,'ai':2,'ie':4}.get(g) or dict(m=0,b=0,p=0,f=5,v=5,o=3,u=3,w=3,q=3,a=2,e=4,i=4,y=4,h=2).get(g,1); o.append(v)
    return o or [1]
VIS={}; ACC={}
for i,a,b in E['lines']:
    n=shots.LINES[i]['who']
    if n not in SAY: continue
    k=0
    for w,x,y in shots.LINES[i]['words']:
        o=_vis(w); d=max(y-x,.05)/len(o); VIS.setdefault(n,[]).extend((a+x+j*d,a+x+(j+1)*d,v) for j,v in enumerate(o))
        if len(re.sub('[^A-Za-z]','',w))>3 or w.isupper() and len(w)>1: ACC.setdefault(n,[]).append((a+x,1.7 if w.isupper() else .8,k%2)); k+=1
def viseme(n,t):
    for x,y,v in VIS.get(n,()):
        if x-.03<=t<y-.03: return v
    return 0
def accent(n,t): # (how hard he stresses a word now, which arm)
    p=0; s=0
    for a,w,k in ACC.get(n,()):
        u=t-a+.10
        if 0<u<.9: v=w*sm(u/.14)*(1-sm((u-.14)/.6)); p,s=max((p,s),(v,k))
    return p,s
# ---------------- actors
SC=dict(gent=1.0,lady=.96,boy=.7,milo=.88,poppy=.66,dad=1.0,mom=.96,theo=.88,vesper=1.12); IMG={}; ACT=[]
class Act:
    def __init__(s,n,x,y,yaw,mood='n',arms=((.05,.1),(.05,.1)),legs=(0,0),head=(0,0,0),lean=0,z=0,sway=1):
        s.n=n; s.fn=dict(gent='dad',lady='mom',boy='milo').get(n,n); FACE[n]=f'{s.fn}.{mood}.0.0'+('.0' if HQ else ''); old=set(C.objects); s.r,s.H=globals()[n](arms=arms,legs=legs,head=head,lean=lean); new=[o for o in C.objects if o not in old]
        em=[o for o in new if o.type=='EMPTY' and 'limb' in o]; f=lambda l,k=0:[o for o in em if o['limb']==l][k]
        s.up=f('Torso',1) if f('Torso',0)==s.r else f('Torso',0); s.hd=f('Head'); s.a=[f('RightArm'),f('LeftArm')]; s.l=[f('RightLeg'),f('LeftLeg')]; s.objs=new
        s.im=[n_ for o in new if o.type=='MESH' for m in o.data.materials for n_ in m.node_tree.nodes if n_.type=='TEX_IMAGE'][0]; s.B=dict(x=x,y=y,z=z,yaw=yaw,mood=mood,arms=arms,legs=legs,head=head,lean=lean,face=None,shut=0,sway=sway,lie=None); s.seed=sum(map(ord,n)); ACT.append(s); s.bun=next((c for c in s.H[1].children if c.type=='EMPTY'),None) if n=='poppy' else None; s.b0=tuple(s.bun.rotation_euler) if s.bun else None
    def at(s,t,**k):
        if HQ: return s.act(t,**k)
        q={**s.B,**k}; T=talking(s.n,t); e=loud(s.n,t); sw=q['sway']; ph=s.seed*.37; br=S1(t*.33+ph)
        s.r.scale=(SC[s.n],)*3
        if q['lie']: s.r.matrix_world=q['lie']@Matrix.Scale(SC[s.n],4)
        else: s.r.location=(q['x'],q['y'],q['z']); s.r.rotation_euler=(0,0,q['yaw'])
        h=q['head']; s.hd.rotation_euler=(h[0]+(.02*br+T*(.05*S1(t*1.9+ph)-.05*e))*sw,h[1]+.03*S1(t*.21+ph)*sw+T*.05*S1(t*1.1+ph),h[2]+.05*S1(t*.17+ph)*sw+T*.06*S1(t*.8+ph)); s.up.rotation_euler=(q['lean']+.012*br*sw+T*.02*S1(t*1.9+ph),0,T*.03*S1(t*.9)); s.up.location.z=2+.02*br*sw
        for i,g in enumerate((-1,1)):
            a=q['arms'][i]; f=T*sw*(.16+.10*g)*(1+S1(t*(.95+.1*i)+ph+.3*i)); s.a[i].rotation_euler=(-(a[0]+f+.02*br*sw),-g*(a[1]+.4*f)*.45,0); s.l[i].rotation_euler=(-q['legs'][i],0,0)
        m=0 if e<.22 else 1 if e<.62 else 2; bl=1 if q['shut'] or ((t*1.0+s.seed*.71)%2.9<.125 and not q['mood']=='c' and not(SHOT=='p1_dancing' and t>1.6)) else 0; k=q['face'] or f"{s.n}.{q['mood']}.{m}.{bl}"
        if k not in IMG: IMG[k]=bpy.data.images.load(f'{FDIR}/{k}.png'); IMG[k].alpha_mode='STRAIGHT'
        s.im.image=IMG[k]
    def act(s,t,**k): # the smoother acting: weight shifts, gestures on the stressed words, mouth shapes from the spelling, blinks and eye darts
        q={**s.B,**k}; T=talking(s.n,t); e=loud(s.n,t); sw=q['sway']; ph=s.seed*.37; br=S1(t*.33+ph); P,side=accent(s.n,t); tr=q.get('shiver',0)*(.012*S1(t*9.3+ph)+.008*S1(t*13.1))
        sq=q.get('sq',0); z=SC[s.n]; s.r.scale=(z*(1-.5*sq),z*(1-.5*sq),z*(1+sq))
        if q['lie']: s.r.matrix_world=q['lie']@Matrix.Scale(z,4)
        else: s.r.location=(q['x']+tr,q['y'],q['z']); s.r.rotation_euler=(q.get('pitch',0),q.get('roll',0)+.010*S1(t*.19+ph)*sw,q['yaw'])
        h=q['head']; s.hd.rotation_euler=(h[0]+(.02*br-.10*P+.05*T*S1(t*.7+ph))*sw,h[1]+(.035*S1(t*.21+ph)+T*.05*S1(t*.55+ph))*sw+tr*2,h[2]+(.05*S1(t*.17+ph)+T*.07*S1(t*.43+ph))*sw+tr); s.hd.scale=(1-.02*e*T,1-.02*e*T,1+.035*e*T)
        s.up.rotation_euler=(q['lean']+(.014*br+.045*P)*sw,q.get('tilt',0)+.018*S1(t*.23+ph)*sw,q.get('twist',0)+T*.05*S1(t*.5+ph)*sw); s.up.location.z=2+.025*br*sw
        for i,g in enumerate((-1,1)):
            a=q['arms'][i]; f=T*sw*(.10+.08*S1(t*(.6+.13*i)+ph+.3*i))+(.55 if side==i else .16)*P*sw; s.a[i].rotation_euler=(-(a[0]+f+.03*S1(t*.33+ph-.12)*sw+3*tr),-g*(a[1]+.05*S1(t*.33+ph-.2)*sw+.25*f)*.45,0); s.l[i].rotation_euler=(-q['legs'][i]-g*.02*S1(t*.19+ph)*sw,0,0)
        if s.bun: s.bun.rotation_euler=(s.b0[0]+.16*S1(t*.9)*sw+.5*P*sw,s.b0[1]+.10*S1(t*.7+.2)*sw,s.b0[2]+.12*S1(t*.55)*sw)
        md=q['mood']; m=viseme(s.n,t) if T>0 and e>.12 else 0
        if m==2 and e<.38: m=1
        c=(t+s.seed*.71)%3.1; b=0 if md=='t' and not q.get('blink') else 1 if q['shut'] or .042<=c<.125 else 2 if c<.167 else 0; gz=q.get('gz'); 
        if gz is None: u=t/1.25+s.seed*.13; n=int(u); r=(n*7919+s.seed*31)%100; gz=0 if T>.5 and r<78 or r<52 else 1+r%4
        if b==1: gz=0
        if md=='c': b=gz=0
        k=q['face'] or f'{s.fn}.{md}.{m}.{b}.{gz}'
        if k not in IMG: IMG[k]=bpy.data.images.load(f'{FDIR}/{k}.png'); IMG[k].alpha_mode='STRAIGHT'
        s.im.image=IMG[k]
    def run(s,t,rate=2.6,am=.95,**k): # legs and arms swing, body bounces
        p=S1(t*rate); s.at(t,legs=(am*p,-am*p),arms=k.pop('arms',((-am*p*1.1,.12),(am*p*1.1,.12))),z=abs(math.cos(2*PI*t*rate))*.22*am,lean=k.pop('lean',.13),**k)
    def walk(s,t,**k): s.run(t,1.5,.42,lean=0,**k)
    def boogie(s,t,b,**k): # his own happy version of a dance: swings, dips, kicks on the beat
        q=S1(b/2); d=abs(S1(b/2)); u=S1(b/4); s.at(t,arms=((1.35+1.15*q,.5+.35*u),(1.35-1.15*q,.5-.35*u)),legs=(.38*max(q,0),.38*max(-q,0)),z=.16*d,yaw=k.pop('yaw',s.B['yaw'])+.30*u,head=(.06*S1(b),.16*q,k.pop('hz',0)),lean=.05*S1(b),**k)
    def hide(s,h):
        for o in s.objs: o.hide_render=h
def lieon(x,y,z,tilt=0): # on their back, head toward +x, face up; tilt sits them up
    return Matrix.Translation((x,y,z))@Matrix.Rotation(-tilt,4,'Y')@Matrix(((0,0,1,0),(1,0,0,0),(0,-1,0,0) if False else (0,-1,0,0),(0,0,0,1)))
class Guy:
    def __init__(s,x,y,yaw,scale=1): s.a=guy(x,y,yaw,bellhop.idle(0)); s.a.scale=(scale,)*3; s.kids=[o for o in bpy.data.objects if o.parent==s.a]
    def pose(s,p,x=None,y=None,yaw=None):
        bellhop.pose(s.a,p)
        if x is not None: s.a.location.x=x
        if y is not None: s.a.location.y=y
        if yaw is not None: s.a.rotation_euler[2]=yaw
    def dance(s,b,kind='mix',**k):
        f={'mix':routine,'swat':lambda q:dances.swat_c(q/2)}[kind]; s.pose(dances.fluid(kind+'_s',f,24,round(b*24)/24%24,bellhop.BB),**k)
    def neck(s,a,bone='Head',ax='Z'): # turn only the head, about a world axis
        bpy.context.view_layer.update(); pb=s.a.pose.bones[bone]; M=pb.matrix.copy(); t=Matrix.Translation(M.translation); pb.matrix=t@Matrix.Rotation(a,4,ax)@t.inverted()@M; bpy.context.view_layer.update()
    def hide(s,h):
        for o in s.kids: o.hide_render=h
def routine(b):
    if b<7.6: return dances.swat_c(b/2)
    X=dances.swat_c(b/2); Y=dances.low_c(max(b-8,0)); u=sm((b-7.6)/.8); return {k:tuple(x+(y-x)*u for x,y in zip(X[k],Y[k])) for k in X}
BEAT=lambda t:E.get('beat',0)+2*t
_lights=lights; ROOML=set()
def lights(f): old=set(bpy.data.objects); _lights(f); ROOML.update(o.name for o in bpy.data.objects if o not in old)
room=lambda *n:lights(lambda e:e['room'] in n)
def prop(n,x,y,z=0,yaw=0,s=1): o=bpy.data.objects.new(n,bpy.data.meshes[n]); C.objects.link(o); o.location=(x,y,z); o.rotation_euler=(0,0,yaw); o.scale=(s,)*3; return o
def drop(n,x,y,r=3): # take a prop of the hotel out of the way
    for o in bpy.data.objects:
        if o.name.startswith(n) and abs(o.location.x-x)<r and abs(o.location.y-y)<r: o.hide_render=True
def bags(*k):
    for x,y,s,c,yaw in k: case(None,(x,y,s[2]+.14),s,c,(0,0,yaw))
def hat(a): rr=mat('9c1a22'); cyl(a.hd,(0,0,.98),.52,.62,rr,r2=.47); cyl(a.hd,(0,0,.74),.535,.12,mat('d9a63a',.3,0,.9)); ball(a.hd,(0,0,1.32),(.18,.18,.18),mat('d9a63a',.3,0,.9))
POW={}
def power(f,sel=None):
    for o in bpy.data.objects:
        if o.type=='LIGHT' and (sel is None or o in sel): POW.setdefault(o.name,o.data.energy); o.data.energy=POW[o.name]*f
def flick(t,*ts): # 0 = dark
    for a,b in ts:
        if a<=t<b: return .04 if int((t-a)*14)%2==0 else .55
    return 1
CAM=[None]; FOC=[None]
def cam(p,t,lens,focus=None,f=.35): # focus = a point that stays sharp, f = how strong the blur is (smaller = more)
    if CAM[0] is None: CAM[0]=camera(p,t,lens)
    c=CAM[0]; c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
    if focus is not None: FOC[0]=focus; c.data.dof.focus_distance=(Vector(focus)-Vector(p)).length; c.data.dof.aperture_fstop=f
def fly(t,keys,hand=.03,shake=0): # keys = (time, place, look at, lens, focus point, blur); eased moves with a little hand-held life
    i=max([j for j,k in enumerate(keys) if k[0]<=t] or [0]); a=keys[i]; b=keys[min(i+1,len(keys)-1)]; u=sm((t-a[0])/(b[0]-a[0])) if b[0]>a[0] else 0; L=lambda x,y:tuple(p+(q-p)*u for p,q in zip(x,y)); fa,fb=a[4] or a[2],b[4] or b[2]
    h=[hand*(S1(t*f+p)+.5*S1(t*f*2.3+p*3)) for f,p in((.23,.1),(.19,.5),(.31,.8))]; k=[shake*(S1(t*f+p)+.6*S1(t*f*1.7+p*2)) for f,p in((6.1,.2),(7.3,.6),(8.7,.4))]; p=[x+y+z for x,y,z in zip(L(a[1],b[1]),h,k)]; q=[x+y*.4-z*1.5 for x,y,z in zip(L(a[2],b[2]),h,k)]
    cam(p,q,a[3]+(b[3]-a[3])*u,L(fa,fb),a[5]+(b[5]-a[5])*u)
def obk(t,a,b,s=1.4): u=min(max((t-a)/(b-a),0),1)-1; return u*u*((s+1)*u+s)+1 # overshoots a little, then settles
def ztop(x,y,z=9): h=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((x,y,z)),Vector((0,0,-1))); return h[1].z if h[0] else 0
FIX=[]
def fixtures(): # every lamp mesh gets its own glow, so a dead light is really dark
    if FIX: return FIX
    L=[o for o in bpy.data.objects if o.type=='LIGHT' and o.name in ROOML]
    for o in bpy.data.objects:
        if o.type=='MESH' and re.match(r'(CeilingLight|WallLamp|WallSconce|Sconce|Chandelier|FloorLamp|TableLamp|ExitSign|Lamp)',o.name) and o.material_slots:
            m=o.material_slots[0].material.copy(); o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']; FIX.append((o,b,b.default_value,[l for l in L if (l.location.xy-o.location.xy).length<2.2]))
    return FIX
def glow(f,sel=lambda o:True):
    for o,b,v,L in fixtures():
        if sel(o): b.default_value=v*f
EX=[.85]; R={}; LK={}; SPEC=[]
def shot(f): R[f.__name__]=f; return f
# ================================================================ PART 1
def bath(): room('Bath_101'); lamp((-66,30,12),260,(.75,1,.9),r=.5); EX[0]=.9
def mirror(appear):
    bath(); box(None,(-70.86,31.2,6.1),(.02,2.2,3),mat('f4f8f6',.02,0,1),bev=.001); p=Act('poppy',-68.6,30.7,B,arms=((.1,.1),(1.0,-.05)),head=(-.15,0,0)); g=Guy(-62.6,31.9,B); lamp((-66.8,31.6,6.2),70,(1,.75,.45),r=.3); cam((-64.4,30.9,5.6),(-71,31.25,5.2),30)
    def up(t): p.at(t,mood='s' if t>appear+.5 else 'n',head=(-.15,0,0),sway=.5); g.hide(t<appear); g.dance(BEAT(t),'swat'); power(flick(t,(appear-.35,appear+.12)) if appear else 1)
    return up
@shot
def p1_hook(): return mirror(0)
@shot
def p1_mirror(): return mirror(1.0)
@shot
def p1_neck():
    bath(); p=Act('poppy',-67.1,31.9,W_,'s',arms=((.1,.1),(1.0,-.05)),head=(-.2,0,0)); g=Guy(-62.4,32.4,W_); lamp((-69.8,33.4,5.2),26,(.8,1,.95),r=.4); cam((-69.9,30.9,3.4),(-62.6,32.3,6.3),24)
    def up(t): p.at(t,sway=.4); g.pose(bellhop.idle(.1)); a=ramp(t,.7,3.9); g.neck(math.radians(162)*a); g.hide(t>4.9); g.a.scale=(1-.6*ramp(t,4.72,4.9),)*2+(1+.7*ramp(t,4.72,4.9),); power(flick(t,(4.7,5.05)))
    return up
@shot
def p1_scream():
    bath(); p=Act('poppy',-68.0,32.6,W_,'s'); cam((-65.1,32.3,3.2),(-68,32.6,3.05),27); lamp((-65,33.5,5),90,(1,.85,.7))
    return lambda t:p.at(t,face='poppy.scream',arms=((2.5+.1*S1(t*9),.4),(2.5-.1*S1(t*9),.4)),head=(-.15,.05*S1(t*8),0))
@shot
def p1_run():
    lights(lambda e:-1<e['y']<13 and -72<e['x']<-20); p=Act('poppy',-60,6,W_,'s'); cam((-35,5.6,2.6),(-60,6,3.4),26); EX[0]=.9; lamp((-41,4,7),150,(1,.8,.6))
    return lambda t:p.run(t,3.4,1.0,x=-62+13.5*t,y=6+.4*S1(t*.8),face='poppy.scream' if t<.9 else None,arms=((2.6+.3*S1(t*3.4),.35),(2.6-.3*S1(t*3.4),.35)))
def bedroom(l=1.0): room('Room_101'); EX[0]=.95
def blanket(y): box(None,(-46.3,y,2.85),(4.4,3.2,1.25),mat('8c2a2c',.9),bev=.5); box(None,(-44.2,y,2.95),(.7,3.24,1.2),mat('e8dcc3',.9),bev=.3)
@shot
def p1_nights():
    bedroom(); p=Act('poppy',0,0,0); blanket(25); f=[w for w in shots.LINES['06_1']['words']]; t4=E['lines'][0][1]+f[-1][1]; cam((-52.4,24.0,7.4),(-43.6,25,3.7),36); lamp((-50,20,9),260,(.5,.65,1),r=1); B1=[(k,k+.35) for k in(.25,1.4,2.55)]
    def up(t): o=t>t4+.25; p.at(t,lie=lieon(-45.7,25,2.95,.06),lean=1.0*ramp(t,t4+.2,t4+.6),arms=((.35,.1),(1.0,-.2)),mood='s' if o else 'n',shut=not o,head=(.0,0,.18*S1(t*.2)),sway=.6); power(.6*flick(t,*B1))
    return up
@shot
def p1_daddy():
    bedroom(); d=Act('dad',-55.0,24.6,B-.1,'s'); p=Act('poppy',-60.5,24.8,W_+.1,'s'); LA=lamp((-51.5,28.5,8.5),330,(1,.82,.62),r=1); LB=lamp((-62,20.5,8),330,(1,.82,.62),r=1); b=E['lines'][1][1]
    def up(t):
        x=-64.5+6.2*ramp(t,-.3,.75); kw=dict(x=x,arms=((1.7,.1),(.75,.1)) if t>.6 else ((.8,.1),(1.2,.1)))
        if t<.7: p.run(t,**kw)
        else: p.at(t,head=(-.32,0,0),**kw)
        d.at(t,mood='s' if t<b else 'n',arms=((.0+1.2*ramp(t,b-.1,b+.5),.25),(.3+.8*ramp(t,b-.1,b+.5),.25)),head=(.30,0,0),lean=.05+.12*ramp(t,b-.1,b+.6))
        if t<b-.08: cam((-53.4,29.6,5.0),(-58.1,24.4,3.0),38); power(1,[LA]); power(.25,[LB])
        else: cam((-63.4,22.2,3.9),(-55.2,24.6,4.2),33); power(1,[LB]); power(.25,[LA])
    return up
@shot
def p1_dancing():
    bedroom(); p=Act('poppy',0,0,0,'s'); blanket(25); g=Guy(-43.8,20.4,B-.6); cam((-52.0,27.8,5.6),(-43.0,23.0,4.6),33); lamp((-48.5,22.5,8.5),45,(1,.7,.45),r=.3); lamp((-50,28,9),150,(1,.75,.5),r=1); k=E['lines'][0][2]
    def up(t): p.at(t,lie=lieon(-45.7,25,2.95,.06),lean=1.1,arms=((.35,.1),(1.0,-.2)),head=(-.12,0,0 if t<k+.3 else .55*ramp(t,k+.3,k+.7))); g.pose(bellhop.idle(.3)); on=t>k+.85; g.hide(not on); power(.8*(flick(t,(k+.55,k+1.1)) if t<k+1.1 else .8))
    return up
@shot
def p1_vote():
    room('Room_101'); [o.data.__setattr__('energy',o.data.energy*.16) for o in bpy.data.objects if o.type=='LIGHT']; drop('Door_',-65,28,1.5); drop('Bathtub',-64,37.8); m=Act('milo',-63.3,20.3,PI+.15,'s'); g=Guy(-65.7,36.2,0); L_=lamp((-65.2,29.6,3.2),620,(1,.78,.42),r=.12); lamp((-65,38,12),40,(1,.8,.5)); lamp((-61,13,9),260,(.5,.65,1),r=1); cam((-65.2,12.9,4.9),(-65.0,30,4.9),25); EX[0]=1.0
    for o in g.kids: o.visible_camera=False; o.visible_glossy=False
    def up(t): m.at(t,head=(0,0,.12+.6*ramp(t,3.2,3.7)*(1-ramp(t,4.6,5.0)))); g.dance(BEAT(t),'swat')
    return up
def town(ex=0):
    EX[0]=ex
    if not NIGHT: sun((math.radians(58),0,math.radians(-48)),3.6,(1,.72,.46))
    else: SKW.node_tree.nodes['Background'].inputs[1].default_value=.16; SKY[0].color=(.35,.12,.18,1); SKQ.color=(.12,.10,.26,1); SKY[1].color=(.02,.03,.10,1); sun((math.radians(50),0,math.radians(30)),.5,(.5,.6,1))
def movers():
    d=Act('dad',-1.0,-5.6,.25,'s',arms=((.3,.1),(.3,.1)),head=(0,0,-.35)); m=Act('mom',-4.2,-4.6,.15,'s',arms=((.2,.1),(1.15,-.3)),head=(0,.08,-.1)); k=Act('milo',-6.9,-6.4,.35,arms=((.1,.1),(.1,.1)),head=(.02,0,.3)); p=Act('poppy',-3.0,-8.4,.1,arms=((.1,.1),(1.0,-.05)),head=(-.1,0,.3))
    bags((1.3,-6.4,(1.7,.6,1.25),'8c4a2a',.3),(-8.7,-6.9,(1.4,.55,1.05),'3f62c4',-.2)); return d,m,k,p
@shot
def p1_town():
    town(); d,m,k,p=movers(); cam((-2.6,-22.5,4.0),(-2.1,0,4.3),36)
    def up(t): d.at(t,arms=((.4+.9*ramp(t,.3,.8)*(1-ramp(t,3.6,4.2)),.2),(.3,.1)),head=(.1,0,-.45+.3*S1(t*.12))); m.at(t); k.at(t,mood='s' if t>1.9 else 'n'); p.at(t)
    return up
@shot
def p1_where():
    town(); d,m,k,p=movers(); cam((-6.0,-14.2,4.3),(-6.6,-6,3.85),36)
    def up(t): k.at(t,mood='s',head=(-.12,0,.32),arms=((.5,.3),(.5,.3))); [a.at(t) for a in(d,m,p)]
    return up
@shot
def p1_afford():
    town(); d,m,k,p=movers(); cam((-1.6,-15,4.6),(-1.2,-5,4.7),33)
    def up(t): d.at(t,head=(.08,0,-.4+.3*ramp(t,2.6,3.1)),arms=((1.9*ramp(t,1.0,1.5)*(1-ramp(t,2.6,3.2)),.5),(.2,.1))); [a.at(t) for a in(m,k,p)]
    return up
@shot
def p1_leave():
    town(); a=Act('theo',1.2,-7.4,-.1); cam((2.3,-16.5,4.3),(3.0,-4,3.5),31); b=E['lines'][1][1]
    def up(t):
        if t<.45: a.run(t,3,.8,x=-3.8+4.9*sm(t/.5),mood='s',yaw=.9)
        else: u=ramp(t,b-.35,b); a.at(t,mood='s' if t<b-.2 else 'n',arms=((2.6-2.0*u,.7),(2.6-2.2*u,.7)) if t<b else ((.5,.2),(1.7*ramp(t,b+.8,b+1.2),.2)),head=(-.05,0,1.0*u*(1-ramp(t,b+1.5,b+1.9))),yaw=-.1+.35*u)
    return up
@shot
def p1_car():
    town(.75); hx=[]; W0=-41.0
    box(None,(W0,-1.0,3.2),(.35,.35,6.4),mat('4a2f1c'),bev=.05); box(None,(W0,-1.2,5.6),(7.4,.3,2.6),mat('2a1512',.6),bev=.08); cu=bpy.data.curves.new('t','FONT'); cu.body='HOTEL'; cu.size=2.1; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.05; tx=bpy.data.objects.new('t',cu); C.objects.link(tx); tx.location=(W0,-1.42,5.6); tx.rotation_euler=(PI/2,0,0); cu.materials.append(mat('ff3b30',.4,7)); lamp((W0,-3,5.6),160,(1,.2,.15))
    h=lamp((0,0,0),0,(1,.9,.7)); s=bpy.data.lights.new('hl','SPOT'); s.energy=2600; s.color=(1,.88,.65); s.spot_size=1.1; so=bpy.data.objects.new('hl',s); sc.collection.objects.link(so); lk=lamp((0,0,0),90,(1,.75,.5)); cam((-10,-22,5),(-14,0,3.5),30)
    def up(t): x=-6-13.5*t; CAR.location=(x,-4.4+.03*S1(t*5),.05*abs(S1(t*4))); so.location=(x-5.6,-4.4,2); so.rotation_euler=Vector((-1,.12,-.10)).to_track_quat('-Z','Y').to_euler(); lk.location=(x,-9,7); X=x-1.6-1.2*t; cam((X+2.5,-26,5.6),(X,0,5.9),27)
    return up
def lobby(ex=.75): room('Lobby'); EX[0]=ex
def desk(): lamp((-17,-27,9),170,(1,.72,.45),r=.8)
@shot
def p1_vesper():
    lobby(); desk(); v=Act('vesper',-24.2,-27,W_,arms=((1.15,-.2),(.9,-.45)),head=(0,.05,.12)); cam((-13.2,-28.0,5.9),(-24,-27,5.0),33); pa=Act('poppy',-16.6,-29.0,B,arms=((.1,.1),(1.0,-.05)),head=(-.25,0,0)); lamp((-19.5,-25,8),120,(1,.75,.5),r=.5)
    def up(t): v.at(t,head=(.05,.05+.1*S1(t*.15),.1),lean=.05+.12*ramp(t,.6,2.2)); pa.at(t)
    return up
def family(mood='n',theo=False):
    d=Act('dad',-13.4,-24.0,B+.1,mood); m=Act('mom',-13.6,-27.4,B,mood,arms=((.1,.1),(1.1,-.4))); k=Act('milo',-15.0,-30.4,B-.1,mood); p=Act('poppy',-16.0,-25.8,B,mood,arms=((.1,.1),(1.0,-.05)),head=(-.2,0,0)); t=Act('theo',-12.4,-30.6,B-.1,mood) if theo else None; return d,m,k,p,t
@shot
def p1_where2():
    lobby(.8); desk(); f=family(); lamp((-22,-27,9),150,(1,.8,.6),r=1); cam((-21.0,-27.8,7.4),(-13.5,-27.0,3.3),29); bags((-15.2,-22.2,(1.7,.6,1.25),'8c4a2a',.3))
    def up(t): f[0].at(t,head=(0,0,.5*S1(t*.22))); f[1].at(t,head=(-.05,0,.75*S1(t*.38+.1)),mood='s'); f[2].at(t,head=(-.2,0,-.5)); f[3].at(t)
    return up
@shot
def p1_resting():
    lobby(.7); v=Act('vesper',-24.2,-27,W_,arms=((1.15,-.2),(.9,-.45))); lamp((-19.5,-27,4.9),70,(1,.55,.3),r=.4); cam((-18.2,-27.3,5.5),(-24.2,-27,5.45),35)
    def up(t): power(.95-.35*ramp(t,.2,1.4)); v.at(t,head=(.12,.16*ramp(t,.3,1.6),0),lean=.05+.10*ramp(t,.2,2))
    return up
@shot
def p1_surprise():
    lobby(.8); desk(); f=family(); th=Act('theo',-14.9,-29.0,B); lamp((-20,-28,6.2),170,(1,.8,.6),r=1); cam((-21.0,-28.4,7.4),(-14,-28.0,2.9),26); b=E['lines'][1][1]
    def up(t):
        j=min(t/.38,1); th.at(t,z=-3.2+3.2*sm(j)+1.3*math.sin(PI*min(max(t/.55,0),1)),arms=((2.7-.2*S1(t*1.4),.6),(2.7+.2*S1(t*1.4),.6)) if t<b else ((.4,.4),(.4,.4)),mood='n' if t<b+.3 else 's',head=(0,.08*S1(t*.9),0 if t<b else -.5*ramp(t,b,b+.3)))
        jmp=.45*math.sin(PI*min(max((t-.2)/.35,0),1)); f[0].at(t,z=jmp,mood='s',head=(0,0,-.5)); f[1].at(t,z=jmp,mood='s',head=(.1,0,-.7*ramp(t,.4,.7)),arms=((.1,.1),(1.1,-.4)) if t<b else ((1.9+.3*S1(t*1.6),.3),(1.9-.3*S1(t*1.6),.3))); f[2].at(t,z=jmp,mood='s' if t<1.2 else 'n',x=-15.2,y=-31.6,head=(0,0,.4)); f[3].at(t,z=jmp,x=-17.4,y=-25.6,head=(-.1,0,-.5))
    return up
@shot
def p1_painting():
    lobby(.95); p=Act('poppy',23.0,-33.9,B-.5); lamp((22,-37,9),130,(1,.8,.6),r=.8); cam((17.2,-32.6,3.1),(29.4,-34.4,5.6),28); ls=[box(None,(29.05,-34.5+x,8.6+1.9),(.06,1.0,1.2),mat('5a1418',.9),bev=.01) for x in(-.75,.75)]; k=E['lines'][0][2]; lamp((26,-34.5,9.5),40,(1,.8,.6))
    def up(t):
        p.at(t,mood='s' if t>k-.4 else 'n',arms=((2.35*ramp(t,.6,1.0),-.5),(1.0,-.05)),yaw=B-.5+PI*.0,head=(-.1,0,0))
        for o in ls: o.hide_render=not(1.0<t<1.18 or k+.35<t<k+.62)
    return up
exec(compile(open(HERE+'/part2.py').read(),'part2','exec'))
exec(compile(open(HERE+'/part3.py').read(),'part3','exec'))
exec(compile(open(HERE+'/luggage.py').read(),'luggage','exec'))
# ================================================================ PART 3
def stack(P,t,times,z0=3.25,sc_=1.25):
    for i,(o,k) in enumerate(zip(P,times)): u=min(max((t-k+.28)/.28,0),1); o.hide_render=t<k-.28; o.location=(0,-22,z0+(1-u*u)*4.5); o.scale=(sc_,)*3; o.rotation_euler=(0,0,(1-u)*3)
def bell_():
    [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('Part') and o.name[4:5].isdigit()]; return [prop(n,0,-22,3.25,0,1.25) for n in pieces()]
# ================================================================ draw
UP=R[SHOT]()
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False; o.visible_glossy=(o.name in ROOML or o in SPEC) if HQ else SHOT not in('p1_hook','p1_mirror')
cycles(SPP,(W,H),EX[0]+(0 if TOWN else .45)); r_=sc.render; cy=sc.cycles; cy.max_bounces=3 if HQ else 2; cy.diffuse_bounces=int(os.environ.get('DB',1)); cy.glossy_bounces=2; cy.caustics_reflective=cy.caustics_refractive=False; cy.use_light_tree=False; cy.denoising_quality='FAST'; cy.denoising_prefilter='FAST'; r_.use_persistent_data=True; r_.threads_mode='FIXED'; r_.threads=int(os.environ.get('THREADS','2')); sc.render.image_settings.file_format='PNG'; os.makedirs(OUT,exist_ok=True)
import time
def snap(baked=False): # every world matrix of the shot, as acted (before the bake) or as it will be rendered (after it)
    R=[]
    for i in range(0,NF,3):
        if baked: sc.frame_set(i+1); UP(i/FPS); sc.frame_set(i+1); bpy.context.view_layer.update()
        else: UP(i/FPS); bpy.context.view_layer.update()
        R.append({(o.name,b.name if b else ''):(o.matrix_world@b.matrix if b else o.matrix_world).copy() for o in bpy.data.objects if o.type in('CAMERA','MESH','ARMATURE','LIGHT') for b in ([None]+(list(o.pose.bones) if o.type=='ARMATURE' else []))})
    return R
if HQ:
    import look; look.room_materials(); look.cast_materials(MT); look.comp(**LK); UP(0); d_=sc.camera.data.dof; d_.use_dof=FOC[0] is not None; r_.use_motion_blur=not os.environ.get('NOMB'); r_.motion_blur_shutter=.35; sc.render.fps=FPS; t0=time.time(); CHK=snap() if os.environ.get('CHECK') else None; print('BAKED',look.bake(UP,NF,FPS),'curves',round(time.time()-t0,1),'s')
if HQ and CHK: # CHECK=1: compare the two and stop
    bad={}
    for i,(x,y) in enumerate(zip(CHK,snap(True))):
        for k in x:
            d=max(abs(p-q) for u,v in zip(x[k],y[k]) for p,q in zip(u,v))
            if d>.02: bad.setdefault(k,[0,0,i*3]); bad[k][0]+=1; bad[k][1]=max(bad[k][1],round(d,2))
    print('CHECK',SHOT,'OK' if not bad else f'{len(bad)} WRONG '+str(sorted(bad.items(),key=lambda e:-e[1][1])[:6])); sys.exit()
def draw(t,f):
    if HQ: sc.frame_set(int(round(t*FPS))+1)
    UP(t); bpy.context.view_layer.update(); r_.filepath=f; bpy.ops.render.render(write_still=True)
if REST and REST[0]=='still':
    for i,t in enumerate(float(v) for v in REST[1].split(',')): draw(int(min(max(t if t>=0 else LEN+t,0),LEN-.01)*FPS)/FPS,f'{OUT}/{SHOT}_{i}.png')
else:
    a,b=(int(v) for v in REST[:2]) if REST else (0,NF); t0=time.time(); n=0; skip=[(x,y) for _,x,y in E['shot']['fx'].get('cuts',())]
    for i in range(a,min(b,NF)):
        f=f'{OUT}/{SHOT}/{i:04d}.png'; t=i/FPS
        if os.path.exists(f) or any(x+.05<=t<y-.1 for x,y in skip): continue
        draw(t,f+'.tmp.png'); os.replace(f+'.tmp.png',f); n+=1
    print('DONE',SHOT,n,'frames',round((time.time()-t0)/max(n,1),2),'s each')
