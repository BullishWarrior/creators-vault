"""Animated 3-part series. Draws one shot per process.
python series.py SHOT OUTDIR FACEDIR VOICEDIR W H SAMPLES [still SECONDS | first last]"""
import sys,os,math; HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.dirname(HERE); sys.path[:0]=[SRC,HERE]
import numpy as np,shots
SHOT,OUT,FDIR,VDIR=sys.argv[1:5]; W,H,SPP=map(int,sys.argv[5:8]); REST=sys.argv[8:]
E=None
for p in shots.PARTS:
    for e in shots.timeline(p):
        if e['shot']['name']==SHOT: E=e
        for c,a,b in e['shot']['fx'].get('cuts',()):
            if c==SHOT: E=dict(shot=dict(name=c,fps=e['shot']['fps'],fx={}),t0=e['t0']+a,len=b-a,lines=[],fx=[],beat=0)
FPS=E['shot']['fps']; LEN=E['len']; NF=round(LEN*FPS); TOWN=SHOT in('p1_town','p1_where','p1_afford','p1_leave','p1_car','p3_home','p3_door','p3_bags','p3_stop','p3_vote','p3_end'); NIGHT=SHOT.startswith('p3') or SHOT=='p1_car'
KEEP=(OUT,W,H,SPP)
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
# ---------------- actors
SC=dict(milo=.88,poppy=.66,dad=1.0,mom=.96,theo=.88,vesper=1.12); IMG={}; ACT=[]
class Act:
    def __init__(s,n,x,y,yaw,mood='n',arms=((.05,.1),(.05,.1)),legs=(0,0),head=(0,0,0),lean=0,z=0,sway=1):
        s.n=n; FACE[n]=f'{n}.{mood}.0.0'; old=set(C.objects); s.r,s.H=globals()[n](arms=arms,legs=legs,head=head,lean=lean); new=[o for o in C.objects if o not in old]
        em=[o for o in new if o.type=='EMPTY' and 'limb' in o]; f=lambda l,k=0:[o for o in em if o['limb']==l][k]
        s.up=f('Torso',1) if f('Torso',0)==s.r else f('Torso',0); s.hd=f('Head'); s.a=[f('RightArm'),f('LeftArm')]; s.l=[f('RightLeg'),f('LeftLeg')]; s.objs=new
        s.im=[n_ for o in new if o.type=='MESH' for m in o.data.materials for n_ in m.node_tree.nodes if n_.type=='TEX_IMAGE'][0]; s.B=dict(x=x,y=y,z=z,yaw=yaw,mood=mood,arms=arms,legs=legs,head=head,lean=lean,face=None,shut=0,sway=sway,lie=None); s.seed=sum(map(ord,n)); ACT.append(s)
    def at(s,t,**k):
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
CAM=[None]
def cam(p,t,lens): 
    if CAM[0] is None: CAM[0]=camera(p,t,lens)
    c=CAM[0]; c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
EX=[.85]; R={}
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
# ================================================================ PART 2
def meeting(guyat=None,mood='n',ex=.75,**k):
    lobby(ex); lamp((-3,-42,8),650,(1,.82,.62),r=1.5); A=dict(milo=Act('milo',-7.2,-30.6,.25,mood),mom=Act('mom',-.8,-30.4,-.2,mood,arms=((.1,.1),(1.1,-.4))),theo=Act('theo',-10.4,-30.8,.3,mood),dad=Act('dad',2.8,-30.0,-.3,mood),poppy=Act('poppy',-4.2,-37.0,PI,mood,arms=((.1,.1),(1.0,-.05)),head=(-.2,0,0)))
    A['g']=Guy(*guyat,0) if guyat else None; return A
@shot
def p2_hook():
    A=meeting((-4.6,-16.5),ex=.7); drop('BellPedestal',0,-22); cam((-8.6,-9.2,8.6),(-1.9,-31,3.9),25); lamp((-7,-10,10),60,(.6,.7,1),r=1)
    def up(t): [A[n].at(t) for n in('milo','mom','theo','dad','poppy')]; g=A['g']; g.pose(bellhop.idle(t*.12+.1)); g.neck(.35*ramp(t,.8,2.6),ax='Y')
    return up
def pop(line_scared):
    A=meeting(); [A[n].hide(True) for n in('mom','milo','theo','dad')]; cam((-3.6,-29.6,4.0),(-4.25,-37,3.15),33); lamp((-4,-31,8),120,(1,.85,.7),r=1); return A['poppy']
@shot
def p2_dream():
    p=pop(0)
    return lambda t:p.at(t,mood='s',head=(-.2,.06,0),arms=((.4+1.9*ramp(t,2.0,2.5)*(1-ramp(t,3.6,4.2)),.3),(1.0,-.05)))
@shot
def p2_red():
    p=pop(0); k=[w for w in shots.LINES['10_3']['words']]; t0=E['lines'][0][1]; tl=t0+k[-1][1]
    return lambda t:p.at(t,mood='s',head=(-.2-.12*ramp(t,tl-.8,tl-.3),0,0),arms=((1.75*ramp(t,tl-.45,tl),-.1),(1.0,-.05)),sway=1-.8*ramp(t,tl-.8,tl))
def one(n,look,lens=33,mood='n',guyat=None,**k):
    A=meeting(guyat); a=A[n]; x,y=a.B['x'],a.B['y']; h=4.62*SC[n]; cam((x+.8,y-7.4,h+.15),(x,y,h-.35),lens)
    def up(t):
        for m in('milo','mom','theo','dad'): A[m].at(t,mood=mood)
        a.at(t,mood=mood,head=look,**k); A['poppy'].hide(True)
        if A['g']: A['g'].pose(bellhop.idle(.3+t*.08))
    return up
@shot
def p2_good(): return one('theo',(.1,.08,.15),arms=((.3,.3),(.3,.3)))
@shot
def p2_wearing(): return one('milo',(.12,0,.25),lens=31,mood='s',guyat=(-5.2,5.5))
@shot
def p2_behind():
    A=meeting((-4.0,-25.5),'s'); lamp((-4,-29,12),260,(1,.7,.45),r=.6); cam((-4.6,-46,4.6),(-3.9,-28,4.7),34); A['poppy'].hide(True)
    def up(t):
        A['milo'].at(t,sway=.2,head=(0,0,-.6+.25*ramp(t,.1,.8))); A['mom'].at(t,sway=.25,head=(0,0,.35),arms=((.5,.9),(.9,.6))); A['theo'].at(t,sway=.2,head=(0,0,-.5)); A['dad'].at(t,sway=.2,head=(0,0,.4)); g=A['g']; g.pose(bellhop.idle(.3)); g.neck(.55*S1(max(t-.8,0)*.16),ax='Y')
    return up
@shot
def p2_locked():
    lobby(.85); d=Act('dad',-27.4,-9.0,B,'s'); cam((-22.6,-18.8,5.2),(-27.8,-9,4.7),31); lamp((-23,-15,8),480,(1,.8,.6),r=1)
    def up(t): s=S1(t*4.2)*(1-.5*talking('dad',t)); d.at(t,arms=((1.5+.12*s,-.1),(1.5+.12*s,-.1)),lean=-.10+.13*s,head=(0,0,1.0*ramp(t,.35,.7)),yaw=B+.12+.45*ramp(t,.35,.7))
    return up
def witch(cx,cz,lens,dim=.6,dy=0):
    lobby(.7); v=Act('vesper',-24.2,-27,W_,arms=((1.15,-.2),(.9,-.45))); L_=lamp((-20.9,-28.8,6.6),130,(1,.62,.34),r=.35); cam((cx,-27.3+dy,cz),(-24.2,-27,4.55),lens); return v,L_,dim
def wup(v,L_,dim,f): 
    def up(t): power(dim); power(1+.12*S1(t*3.1)+.08*S1(t*7.3),[L_]); f(t)
    return up
@shot
def p2_vesper(): v,*r=witch(-14.6,5.8,39,.7); return wup(v,*r,lambda t:v.at(t,head=(.1,0,.05),lean=.06+.1*ramp(t,.5,3)))
@shot
def p2_story(): v,*r=witch(-16.9,5.8,38,.6,1.0); return wup(v,*r,lambda t:v.at(t,head=(.08,.06*S1(t*.1),-.1),lean=.12,arms=((1.15+.7*ramp(t,6,6.6)*(1-ramp(t,9,9.6)),-.2),(.9,-.45))))
@shot
def p2_past():
    lobby(1.0); lamp((-8,-40,10),330,(1,.85,.65),r=1.2); g=Guy(-11,-45.2,PI); drop('BellPedestal',0,-22); cam((-7.4,-31.5,5.6),(-11,-46,5.0),30); bags((-14.4,-44,(1.7,.6,1.25),'8c4a2a',.3))
    return lambda t:g.pose(bellhop.bow(min(max((t-.1)/1.7,0),1))) if t<1.8 else g.dance(2*t+1,'swat')
@shot
def p2_ifhe():
    lobby(.8); f=family('s',True); lamp((-22,-28,9),160,(1,.7,.45),r=1); cam((-20.4,-30.9,6.4),(-14.8,-30.3,3.0),33)
    def up(t): f[2].at(t,head=(-.1,0,.1)); [f[i].at(t) for i in(0,1,3,4)]
    return up
@shot
def p2_dinner(): v,*r=witch(-18.6,5.8,36,.45); return wup(v,*r,lambda t:v.at(t,head=(.14,.14*ramp(t,.2,1),0),lean=.12+.12*ramp(t,.1,2.5),arms=((1.0,-.2),(1.5,-.3))))
PARTN=['Part1_Base','Part2_Dome','Part3_Clapper','Part4_Spring','Part5_Button']
def pieces():
    ns=sorted(n.name for n in bpy.data.meshes if n.name.startswith('Part') and n.name[4:5].isdigit())[:5]; return ns
@shot
def p2_pieces():
    lobby(.6); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('Part') and o.name[4:5].isdigit()]; P=[prop(n,0,0,0,0,1.5) for n in pieces()]; lamp((1.5,-28,8.5),260,(1,.8,.5),r=.6); cam((0,-32.5,8.2),(0,-22,4.4),35)
    a0=E['lines'][0][1]+.6
    def up(t):
        power(.7)
        for i,o in enumerate(P): a=i*2*PI/5+t*.35; u=ramp(t,a0+i*.22,a0+i*.22+.35); o.location=(1.95*math.cos(a),-22+1.95*math.sin(a),4.1+.18*S1(t*.4+i*.2)); o.rotation_euler=(.25,0,t*1.2+i); o.scale=(max(u,.001)*1.15,)*3
    return up
def hall(ex=.75): [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('LuggageCart')]; lights(lambda e:30<e['y']<80 and -8<e['x']<8); lamp((0,48,11),420,(1,.7,.42),r=.8); EX[0]=ex
@shot
def p2_theo():
    hall(.8); a=Act('theo',.4,50,0); m=Act('milo',-2.6,53,0,'s'); torch(a.H[0],1); lamp((0,40,9),130,(1,.8,.6),r=1); so=lamp((0,0,0),60,(1,.95,.8)); cam((.2,34,4.6),(0,50,4.0),31)
    def up(t): y=51.5-1.9*t; a.walk(t,y=y,arms=((1.35,.0),(.4*S1(t*1.5),.12)),head=(0,.06*S1(t*.5),.35*S1(t*.25))); m.walk(t+.2,y=y+3.2,head=(0,0,.5*S1(t*.3)),mood='s'); so.location=(.0,y-3,4.4); cam((.2,y-12.5,4.6),(0,y,3.9),31)
    return up
@shot
def p2_selfie():
    hall(.8); a=Act('theo',1.15,44.5,0); g=Guy(-1.75,54,0); lk=lamp((.4,39.5,5.8),75,(.85,.92,1),r=.5); cam((.3,38,5.3),(.2,44.5,4.5),24)
    def up(t): a.at(t,arms=((1.72,-.12),(2.2+.3*S1(t*1.5),.5)),head=(-.05,.12*S1(t*.7),.08)); g.dance(BEAT(t),'mix'); s=(.09*S1(t*.7),.0,.07*S1(t*.9+.2)); cam((.3+s[0],39.9,4.9+s[2]),(-.25+s[0]*.4,44.5,4.35),21)
    return up
@shot
def p2_run():
    lights(lambda e:30<e['y']<80 and -8<e['x']<8); EX[0]=.85; m=Act('milo',0,36,PI,'s'); lamp((1,42,8),170,(1,.75,.5),r=.8); cam((.5,43.4,4.4),(0,36,3.8),33)
    return lambda t:m.at(t,arms=((2.6+.35*S1(t*2.4),.6),(2.6-.35*S1(t*2.4),.6)),head=(-.08,.06*S1(t*3),0),lean=.12,z=.12*abs(S1(t*1.2)))
@shot
def p2_kind():
    hall(); a=Act('theo',2.6,44.5,PI+.25,arms=((.1,.1),(1.5,-.1))); g=Guy(-.9,54,0); cam((1.0,36.5,5.2),(.3,54,4.9),30)
    def up(t): a.at(t,yaw=PI+.25,head=(0,.12*S1(BEAT(t)/2),1.15*ramp(t,.2,.55)*(1-ramp(t,2.0,2.4))),z=.06*abs(S1(BEAT(t)/2))); g.dance(BEAT(t),'mix')
    return up
@shot
def p2_stop():
    hall(.75); g=Guy(0,52,0); lamp((1.5,46.5,5),70,(1,.6,.35),r=.4); cam((.3,43.6,5.0),(0,52,6.4),30); b0=round(BEAT(0)*24)/24
    def up(t): g.dance(b0+2*min(t,.17),'mix') if t<.2 else g.pose(bellhop.add(bellhop.idle(.1),Jaw=(.55*ramp(t,.6,1.3),0,0),Head=(.05*S1(t*9)*(t>.6),0,0))); g.neck(.5*(1-ramp(t,.25,.6)),ax='Y'); power(1-.45*ramp(t,.2,.9))
    return up
@shot
def p2_eat():
    hall(.75); g=Guy(0,52,0); lamp((.8,43,4),60,(1,.5,.3),r=.4); cam((0,41.5,5.3),(0,52,6.0),24)
    def up(t): u=min(t/.55,1)**2; g.pose(bellhop.catch(min(t/.55,1)),y=52-8.1*u); cam((0,41.5,5.3+.15*S1(t*7)),(0,52,6.0+.35*u),24); power(.8)
    return up
@shot
def p2_vote():
    lights(lambda e:58<e['y']<100 and -8<e['x']<8); [setattr(o.data,'energy',o.data.energy*.35) for o in bpy.data.objects if o.type=='LIGHT']; EX[0]=1.0; [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('LuggageCart')]; c=emp(None,(-.75,41.2,.62),(0,.42,.55)); box(c,(0,0,0),(1.5,.7,1.02),mat('1f2127',.4),bev=.1); cyl(c,(-.1,-.5,0),.36,.4,mat('3a3d46',.3),(PI/2,0,0)); cyl(c,(-.1,-.72,0),.25,.03,mat('5fb4ff',.1,.8),(PI/2,0,0)); box(c,(.35,0,.6),(.5,.4,.25),mat('3a3d46',.4),bev=.05); ring(None,(.75,41.0,.08),.62,.045,mat('1a1a1e'),(0,0,.4),(1.2,.8,1)); L_=lamp((-.3,40.1,1.5),12,(1,.08,.05),r=.1); lamp((-1.5,38.6,4),45,(1,.75,.5),r=.5); m=Act('milo',3.4,49.5,.12,'s'); lamp((1.4,44.5,6),190,(.6,.72,1),r=.8); cam((.2,36.6,1.7),(.35,48,3.0),26); r_=ball(c,(-.55,-.38,.33),(.17,.1,.17),mat('ff2015',.4,14)); a=E['lines'][1][1]
    def up(t): m.at(t,x=5.0-2.7*ramp(t,0,.8),head=(.05,0,-.35*ramp(t,.9,1.3)*(1-ramp(t,2.2,2.6))),arms=((.3,.1),(.9,.1))); on=(t%1)<.55; r_.hide_render=not on; power(1 if on else .02,[L_])
    return up
# ================================================================ PART 3
def stack(P,t,times,z0=3.25,sc_=1.25):
    for i,(o,k) in enumerate(zip(P,times)): u=min(max((t-k+.28)/.28,0),1); o.hide_render=t<k-.28; o.location=(0,-22,z0+(1-u*u)*4.5); o.scale=(sc_,)*3; o.rotation_euler=(0,0,(1-u)*3)
def bell_():
    [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('Part') and o.name[4:5].isdigit()]; return [prop(n,0,-22,3.25,0,1.25) for n in pieces()]
@shot
def p3_hook():
    lobby(.7); P=bell_(); lamp((2,-28,9),230,(1,.8,.5),r=.6); cam((.0,-31.5,6.4),(0,-22,3.3),36); T=[.9,1.9,2.9,3.9,4.9]
    def up(t): stack(P,t,T); z=.12*max([math.exp(-(t-k)*16)*S1((t-k)*9) for k in T if t>=k] or [0]); cam((.9*S1(t*.05),-31.5,6.4+z),(0,-22,3.3+z),36); power(.8)
    return up
def around(mood='s',ex=.75):
    lobby(ex); P=bell_(); d=Act('dad',3.75,-22.3,-.45,mood); m=Act('mom',-3.6,-17.6,.35,mood); k=Act('milo',.7,-16.6,.1,mood); p=Act('poppy',-3.7,-21.6,.3,mood,arms=((.1,.1),(1.0,-.05)),head=(-.2,0,0)); lamp((0,-29,9),260,(1,.8,.6),r=1); return d,m,k,p,P
@shot
def p3_ring():
    d,m,k,p,P=around(); cam((1.5,-33.6,7.6),(1.4,-21,4.1),31)
    def up(t): d.at(t,arms=((1.75+.1*S1(t*.5),-.55),(.3,.1)),head=(.05,0,-.2+.45*S1(t*.2))); m.at(t,head=(0,0,.5)); k.at(t,head=(0,0,.4)); p.at(t,head=(-.2,0,.4))
    return up
@shot
def p3_all():
    d,m,k,p,P=around(); cam((-2.6,-25.6,5.6),(-3.6,-17.6,4.1),34)
    def up(t): m.at(t,yaw=.35,head=(0,0,.45),arms=((.5,.2),(1.4*ramp(t,1.9,2.3),.1))); d.at(t,head=(0,0,-.5)); k.at(t); p.at(t)
    return up
@shot
def p3_yeah():
    d,m,k,p,P=around(); cam((2.2,-29.3,5.0),(3.6,-22.3,4.5),37)
    def up(t): d.at(t,head=(.05+.22*ramp(t,.9,1.6),0,-.45*(1-ramp(t,.9,1.6))),shut=1.15<t<1.45,sway=.4); m.at(t); k.at(t); p.at(t)
    return up
@shot
def p3_bell():
    d,m,k,p,P=around(); L0=[o for o in bpy.data.objects if o.type=='LIGHT']; rd=lamp((0,-10,13),1,(1,.07,.04),r=1); r2=lamp((0,-32,11),1,(1,.1,.05),r=1); g=Guy(0,16,0); cam((1.6,-35.2,7.4),(1.7,-14,4.5),27)
    def up(t):
        u=ramp(t,.05,.35); hit=ramp(t,.40,.52); d.at(t,arms=((1.75+1.1*u-1.5*hit,-.55+.3*u-.3*hit),(.3,.1)),lean=.12*hit,head=(.15*hit,0,0)); [a.at(t,head=(-.1,0,.0)) for a in(m,k,p)]
        off=t>1.5; power((flick(t,(.62,1.5)) if t>.62 else 1) if not off else .05,L0); power(1100 if off else .1,[rd,r2]); g.hide(t<1.5); x=max(t-1.6,0); g.pose(bellhop.chase((x*1.7)%1),y=10-11.5*x)
    return up
def red():
    L0=[o for o in bpy.data.objects if o.type=='LIGHT']; [setattr(o.data,'energy',o.data.energy*.34) for o in L0]; lamp((0,-12,14),700,(1,.10,.05),r=1); lamp((-8,-40,12),330,(1,.35,.18),r=1); EX[0]=.8
@shot
def p3_chase():
    lobby(); red(); drop('BellPedestal',0,-22); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('Part')]; lamp((-9,-45,8),130,(1,.75,.5),r=1); g=Guy(0,0,0); lamp((-3,-30,10),260,(1,.6,.4),r=.8); A=[Act('dad',-6,-24,-.2,'s'),Act('mom',-10,-26,-.1,'s'),Act('milo',-7.8,-29,-.1,'s'),Act('poppy',-11.6,-29.5,0,'s')]; cam((-10,-49.0,4.4),(-6.5,-24,4.6),25); V=[8.3,8.0,7.4,7.0]
    def up(t):
        for i,a in enumerate(A): a.run(t+i*.17,2.7+.25*i,1.0,x=a.B['x']-(.9 if i<1 else .4)*t,y=a.B['y']+3-V[i]*t,yaw=-.15,mood='s')
        g.pose(bellhop.chase((t*1.75)%1),x=1.4-2.3*t,y=-9-10.0*t,yaw=-.2)
    return up
@shot
def p3_slow():
    lobby(); red(); g=Guy(-6.2,-33.5,0); lamp((-7.5,-39,9),300,(1,.65,.4),r=.8); m=Act('milo',-11.9,-44.6,0,'s'); mo=Act('mom',-14.6,-43.6,.2,'s'); p=Act('poppy',-14.0,-46.2,.2,'s'); lamp((-10,-49,8),130,(1,.75,.5),r=1); drop('Sconce',0,-49); cam((-12.4,-50.0+.5,4.5),(-10.5,-40,4.3),25); b=E['lines'][0][1]
    def up(t): m.at(t,head=(-.05,0,.15+.9*ramp(t,1.5,1.75)*(1-ramp(t,2.3,2.6))),arms=((2.2+.3*S1(t*2.1),.4),(.7+.5*ramp(t,1.4,1.7),.3)),lean=.05); mo.at(t,head=(0,0,.7)); p.at(t,head=(-.15,0,.6)); g.dance(2*t+4,'swat')
    return up
@shot
def p3_wont():
    lobby(); red(); d=Act('dad',-7.4,-42,PI,'s'); lamp((-6,-35,8),150,(1,.7,.45),r=1); cam((-6.6,-34.2,4.9),(-7.6,-42,4.6),36)
    def up(t): u=ramp(t,2.3,2.8); d.at(t,mood='s' if t<2.5 else 'n',head=(.16*(1-u),0,.4*(1-u)),arms=((.2+.6*u,.1+.3*u),(.2+.6*u,.1+.3*u)),sway=.6)
    return up
@shot
def p3_what():
    lobby(); red(); m=Act('mom',-11.0,-46,PI-.2,'s'); p=Act('poppy',-13.6,-46.6,PI-.3,'s'); lamp((-9,-38,8),150,(1,.7,.45),r=1); cam((-9.4,-38.6,4.8),(-11.2,-46,4.2),35)
    def up(t): m.at(t,arms=((1.7+.3*S1(t*2),.3),(1.7-.3*S1(t*2),.3)),lean=.1,head=(0,0,-.25)); p.at(t)
    return up
@shot
def p3_go():
    lobby(); red(); drop('BellPedestal',0,-22); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('Part')]; d=Act('dad',-8.9,-37,W_-.35,'n'); g=Guy(-2.9,-37.6,B+.35); lamp((-6,-28,9),900,(1,.72,.45),r=1); cam((-5.9,-25.4,5.2),(-5.9,-38,4.6),27); k=E['lines'][0]
    def up(t): v=k[1]<t<k[2]; d.boogie(t,BEAT(t),yaw=W_-.5+PI*0-(.0 if not v else 0),hz=(1.2 if v else 0),mood='n'); g.dance(BEAT(t),'swat')
    return up
@shot
def p3_lift():
    lobby(); red(); room('Elevator'); lamp((-6,-30,11),420,(1,.72,.45),r=1); LB=[o for o in bpy.data.objects if o.type=='LIGHT']; drop('ElevatorDoors',-11,-50.3); drop('BellPedestal',0,-22); IN=lamp((-11,-56,11),70,(1,.85,.65),r=.6); br=mat('b98a3c',.35,0,.9); ob=mat('6b4a1c',.5,0,.8); D=[]
    for s_ in(-1,1):
        q=emp(None,(0,0,0)); box(q,(0,0,4.95),(2.98,.3,9.8),br,bev=.04); [box(q,(0,-.17,z+1.3),(2.2,.1,2.6),ob,bev=.03) for z in(.6,3.7,6.8)]; D.append(q)
    d=Act('dad',-13.6,-38.6,W_,'n'); g=Guy(-8.0,-38.8,B); mo=Act('mom',-13.6,-53.6,PI-.15,'s'); mi=Act('milo',-8.5,-53.8,PI+.15,'s'); p=Act('poppy',-11.0,-54.6,PI,'s',arms=((.1,.1),(1.0,-.05))); cam((-11.0,-58.7,5.2),(-11.0,-45,4.3),20); k=E['lines'][0]
    def up(t):
        u=ramp(t,1.0,3.9); [setattr(q,'location',(-11+s_*(1.5+2.9*(1-u)),-50.5,0)) for q,s_ in zip(D,(-1,1))]; d.boogie(t,BEAT(t),yaw=W_-.4); g.dance(BEAT(t),'swat'); p.at(t,head=(-.1,0,1.25*ramp(t,.5,.9)*(1-ramp(t,k[2],k[2]+.5)))); mo.at(t,head=(.25*ramp(t,3.4,4.4),0,-.3)); mi.at(t,head=(.2*ramp(t,3.8,4.6),0,.2)); hide=t>4.0; d.hide(hide); g.hide(hide); power(.25+.75*(1-ramp(t,3.7,4.2)) if t<4.15 or t>4.35 else .05,[IN])
    return up
def door():
    [bpy.data.objects.remove(o) for o in list(C.objects) if o.type=='MESH' and abs(o.location.x)<1.2 and 14.5<o.location.y<16.8 and 1<o.location.z<3]; box(None,(0,15.92,2.6),(2.6,.05,5),mat('140c0a',.9),bev=.01); box(None,(-2.2,15.2,2.6),(.15,2.2,4.9),mat('2f7a5a',.5),bev=.03); return lamp((0,12.6,8.2),120,(1,.55,.25),r=.3),lamp((0,10.6,1.0),95,(1,.30,.16),r=.4)
def doordad(**k): d=Act('dad',0,14.1,0,'c',arms=((.1,.05),(.1,.05)),**k); hat(d); return d
def trio(): return Act('poppy',.6,8.6,PI,'s',arms=((.1,.1),(1.0,-.05))),Act('milo',-3.4,6.6,PI-.3,'s'),Act('mom',3.9,6.2,PI+.35,'s')
@shot
def p3_home():
    town(.7); p,k,m=Act('poppy',.4,3.2,PI,'n',arms=((.1,.1),(1.0,-.05))),Act('milo',-2.4,2.6,PI,'n'),Act('mom',2.9,2.2,PI,'n'); lamp((0,10.5,8),300,(1,.75,.45),r=.8); cam((.2,14.0,4.4),(.25,2.5,2.9),31); b=E['lines'][1][1]
    def up(t):
        w=1-ramp(t,.9,1.3)
        for i,a in enumerate((p,k,m)): (a.walk if w>.3 else a.at)(t+i*.1,y=a.B['y']-2.4*(1-ramp(t,-.5,1.3)),mood='s' if t>b else 'n',**({'head':(0,0,(-.25,-.35,.1)[i])} if w<=.3 else {}))
    return up
@shot
def p3_door():
    town(.6); L_=door(); d=doordad(); p,k,m=trio(); p.B['x']=1.5; cam((-.9,-3.5,4.4),(.1,14,4.3),36); op=box(None,(0,15.0,2.55),(2.5,.14,4.95),mat('2f7a5a',.5),bev=.03)
    def up(t): u=ramp(t,.05,.7); op.location=(-1.25+1.25*math.cos(1.6*u),14.3-1.25*math.sin(1.6*u)*.0,2.55); op.hide_render=u>.02 and True; d.hide(t<.1); d.at(t); p.run(t,2.4,.6*ramp(t,.9,1.1)+.001,y=6.2+2.8*ramp(t,.9,2.1),arms=((2.2*ramp(t,.8,1.1),.3),(1.6,.1)),lean=.05); k.at(t); m.at(t,arms=((.3,.2),(1.7*ramp(t,1.6,2.0),.1))); power(ramp(t,.02,.35)+.05,list(L_))
    return up
@shot
def p3_bags():
    town(.45); L_=door(); d=doordad(); cam((-.2,7.2,4.3),(0,14.1,4.55),34); lamp((0,9.5,3.2),16,(1,.5,.3),r=.4)
    def up(t): d.at(t,head=(.03,.34*ramp(t,.5,2.4),0),arms=((1.35*ramp(t,1.6,2.4),-.1),(1.35*ramp(t,1.6,2.4),-.1)),sway=.25)
    return up
@shot
def p3_stop():
    town(.7); k=Act('milo',-2.4,5.2,PI-.1,'s'); m=Act('mom',1.4,3.9,PI,'s'); lamp((0,11.5,7),260,(1,.7,.42),r=.8); cam((-1.6,12.4,4.3),(-2.2,5,3.8),35)
    def up(t): k.at(t,head=(.04,0,.05-.7*ramp(t,1.7,2.1)*(1-ramp(t,2.9,3.2))),arms=((.7,.2),(.4,.1)),lean=-.03); m.at(t,head=(0,0,.3))
    return up
@shot
def p3_vote():
    town(.6); L_=door(); d=doordad(); p,k,m=trio(); cam((-.9,-3.5,4.4),(.1,14,4.3),36); 
    def up(t):
        b=BEAT(t); u=ramp(t,.6,2.0); q=S1(b/4); d.at(t,arms=((1.3+1.1*u*S1(b/2),-.5+.7*u),(1.6-1.1*u*S1(b/2),.5)),head=(0,.3+.15*u*q,0),z=.10*u*abs(S1(b/2)),yaw=.22*u*q,legs=(.25*u*max(S1(b/2),0),.25*u*max(-S1(b/2),0)))
        p.at(t,y=8.2-.7*ramp(t,1,2)); k.at(t,head=(0,0,.4-.9*ramp(t,2.2,2.7)*(1-ramp(t,4,4.4)))); m.at(t,head=(0,0,-.5),arms=((.2,.2),(1.3,-.2)))
    return up
@shot
def p3_end():
    town(.65); L_=door(); d=doordad(); cam((0,8.6,4.7),(0,14.1,4.7),34); lamp((0,10,2.6),22,(1,.35,.2),r=.4)
    def up(t): u=ramp(t,.1,1.15); d.at(t,face='dad.c.%d.0'%(0 if t<.7 else 2),head=(.05,2.5*u,0),sway=0); cam((0,8.6+1.1*u,4.7),(0,14.1,4.7),34); power(1-.3*u)
    return up
# ================================================================ draw
UP=R[SHOT]()
for o in bpy.data.objects:
    if o.type=='LIGHT': o.visible_camera=False; o.visible_glossy=SHOT not in('p1_hook','p1_mirror','p2_vesper','p2_story','p2_dinner')
cycles(SPP,(W,H),EX[0]+(0 if TOWN else .45)); r_=sc.render; cy=sc.cycles; cy.max_bounces=2; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.caustics_reflective=cy.caustics_refractive=False; cy.use_light_tree=False; cy.denoising_quality='FAST'; cy.denoising_prefilter='FAST'; r_.use_persistent_data=True; r_.threads_mode='FIXED'; r_.threads=int(os.environ.get('THREADS','2')); sc.render.image_settings.file_format='PNG'; os.makedirs(OUT,exist_ok=True)
import time
def draw(t,f): UP(t); bpy.context.view_layer.update(); r_.filepath=f; bpy.ops.render.render(write_still=True)
if REST and REST[0]=='still':
    for i,t in enumerate(float(v) for v in REST[1].split(',')): draw(min(max(t if t>=0 else LEN+t,0),LEN-.01),f'{OUT}/{SHOT}_{i}.png')
else:
    a,b=(int(v) for v in REST[:2]) if REST else (0,NF); t0=time.time(); n=0; skip=[(x,y) for _,x,y in E['shot']['fx'].get('cuts',())]
    for i in range(a,min(b,NF)):
        f=f'{OUT}/{SHOT}/{i:04d}.png'; t=i/FPS
        if os.path.exists(f) or any(x+.05<=t<y-.1 for x,y in skip): continue
        draw(t,f+'.tmp.png'); os.replace(f+'.tmp.png',f); n+=1
    print('DONE',SHOT,n,'frames',round((time.time()-t0)/max(n,1),2),'s each')
