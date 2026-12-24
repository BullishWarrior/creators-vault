"""Bellhop dances: fly swat, get low, freestyle. SWAT: Hand/foot targets were timed off reference clips: one swat every 0.4 s, loop = 0.8 s.
Everything is solved with two-bone IK and returned as per-bone rotations relative to the parent."""
import math
from mathutils import Matrix, Vector, Quaternion
V=Vector
# phase 0 = hand arrives on the opposite shoulder. u = toward the OPPOSITE side of the body, y = negative is forward.
#  phase   wrist (u,y,z)        hand direction      palm normal       elbow pole
K=[(-.24,(.45,-.95,2.75),(.45,-.15,-.9),(.6,.7,.2),(-.6,-.1,-.6)),
   (-.15,(1.25,-1.15,3.7),(.95,-.1,-.3),(.1,1,.2),(-.4,-.5,-1)),
   (-.07,(1.25,-1.15,5.0),(.75,.1,.6),(.1,1,-.1),(-.5,-.7,-1)),
   (0,(.42,-1.1,5.9),(.95,.3,.05),(-.1,.9,-.5),(-.7,-.6,-.75)),
   (.07,(.35,-1.15,5.95),(.85,.15,-.5),(-.3,.9,-.4),(-1,-.6,-.15)),
   (.14,(.2,-1.25,5.65),(.35,.05,-.95),(0,1,0),(-1,-.5,.35)),
   (.22,(-.15,-1.25,4.8),(.05,0,-1),(.1,1,0),(-1,-.35,.4)),
   (.30,(-.7,-1.05,3.5),(-.1,-.05,-1),(.5,.8,0),(-1,.1,.2)),
   (.38,(-1.2,-.7,2.45),(0,-.1,-1),(.9,.4,0),(-.6,.8,0)),
   (.50,(-1.3,-.5,2.15),(.1,-.1,-1),(1,.2,0),(-.4,1,0)),
   (.63,(-1.15,-.55,2.2),(.15,-.1,-1),(1,.3,0),(-.5,.9,0))]
def cyc(ph,col):
    """periodic Catmull-Rom with uneven keys"""
    n=len(K); ph=(ph+.24)%1-.24
    i=max(j for j in range(n) if K[j][0]<=ph+1e-9)
    T=lambda j:K[j%n][0]+(j//n); P=lambda j:V(K[j%n][col])
    t0,t1=T(i),T(i+1); h=t1-t0; s=(ph-t0)/h
    m0=(P(i+1)-P(i-1))/(T(i+1)-T(i-1))*h; m1=(P(i+2)-P(i))/(T(i+2)-T(i))*h
    return P(i)*(2*s**3-3*s*s+1)+m0*(s**3-2*s*s+s)+P(i+1)*(3*s*s-2*s**3)+m1*(s**3-s*s)
def swing(a,b): return a.normalized().rotation_difference(b.normalized())
def ik(o,t,l1,l2,pole):
    d=t-o; L=min(max(d.length,abs(l1-l2)+.05),(l1+l2)*.995); d.normalize(); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-x*x,0)); p=pole-d*pole.dot(d); p.normalize(); e=o+d*x+p*h; return e,o+d*L
def frame(d,n): d=d.normalized(); n=(n-d*n.dot(d)).normalized(); return Matrix((d,n,d.cross(n))).transposed()
def twist_part(q,axis): 
    a=axis.normalized(); w=V((q.x,q.y,q.z)).dot(a); t=Quaternion((q.w,*(a*w))); 
    if t.magnitude<1e-6: return Quaternion()
    t.normalize(); return -t if t.w<0 else t

SIDES=(('L',1),('R',-1))
def swat_c(t):
    """controls of the fly swat, t = 0..1 (two beats). A control set is a flat dict of number tuples, so any two can be mixed"""
    c=math.cos; P=2*math.pi; A=c(P*(t-.02)); dip=.5-.5*c(2*P*(t+.06)); d={} # A=+1: left arm is swatting, -1: right arm
    d['hips']=(.52*A,.05,-.44-.3*dip); d['yaw']=(0,); d['room']=(0,)
    d['Hips']=(.05,-.10*A,-.12*A); d['Spine']=(.03+.06*dip,.15*A,-.08*A); d['Chest']=(.05+.06*dip,.19*A,-.13*A)
    d['Neck']=(.08,-.08*A,.06*A); d['Head']=(-.08+.10*abs(A),-.02*A,-.12*A); d['Jaw']=(.07+.13*dip,0,0); d['Hat']=(0,.07*c(P*(t-.1)),0)
    for s,g in SIDES:
        ph=t if s=='L' else t+.5; m=lambda v:(-g*v.x,v.y,v.z) # opposite side of L is -x
        for k,col in(('hp',1),('hd',2),('hn',3),('pole',4)): d[k+s]=m(cyc(ph,col))
        flick=max(0,c(P*(ph+.08)))**3; f=.5-.38*flick; h=.95-.7*flick # fingers open as the hand whips up
        d['curlA'+s]=(f,f,f,.2); d['curlB'+s]=(h,h,h,0)
        d['foot'+s]=(1.18,.12 if s=='L' else -.1,0,.42,0); d['turn'+s]=(0,); d['knee'+s]=(.55,)
        d['Tail'+s]=(.14+.1*dip,.16*c(P*(t-.12)),0)
    return d
def solve(d,BB):
    from mathutils import Euler
    H=lambda n:V(BB[n][1]); E=lambda n:V(BB[n][2]); e=lambda x,y,z:Euler((x,y,z)).to_quaternion(); p={}
    for n in('Spine','Chest','Neck','Head','Jaw','Hat','TailL','TailR'): p[n]=e(*d[n])
    Y=e(0,0,d['yaw'][0]); D=p['Hips']=Y@e(*d['Hips']); hips=p['_hips']=V(d['hips']); o=H('Hips')
    cq=D@p['Spine']@p['Chest'] # chest orientation; the shoulders ride on it
    for s,g in SIDES:
        sh,el,wr=H('UpperArm'+s),H('Forearm'+s),H('Hand'+s); l1,l2=(el-sh).length,(wr-el).length
        S0=o+hips+D@(H('Spine')-o); S1=S0+D@p['Spine']@(H('Chest')-H('Spine')); shw=S1+cq@(sh-H('Chest'))
        w=d['room'][0]; wv=lambda v:(cq@V(v)).lerp(Y@V(v),w) # room 0: hands ride on the chest, 1: hands stay upright in the room
        tgt=(shw+cq@(V(d['hp'+s])-sh)).lerp(Y@V(d['hp'+s])+hips,w); hdir=wv(d['hd'+s]).normalized(); hn=wv(d['hn'+s])
        tgt.z+=w*max(0,.3-min(0,hdir.z)*1.75-tgt.z) # never push fingers through the floor
        ci=cq.inverted(); e2,w2=ik(V((0,0,0)),ci@(tgt-shw),l1,l2,ci@wv(d['pole'+s]))
        U=swing(el-sh,e2); F0=swing(U@(wr-el),w2-e2)@U
        hd=E('Hand'+s)-wr; Hq=ci@(frame(hdir,hn)@frame(hd,V((-g,0,0))).transposed()).to_quaternion()
        tw=twist_part(F0.inverted()@Hq,wr-el); F=F0@Quaternion().slerp(tw,.55)
        p['UpperArm'+s]=U; p['Forearm'+s]=U.inverted()@F; p['Hand'+s]=F.inverted()@Hq
        for i in range(3): p[f'Finger{i}{s}A']=e(0,g*d['curlA'+s][i],0); p[f'Finger{i}{s}B']=e(0,g*d['curlB'+s][i],0)
        p[f'Thumb{s}A']=e(0,g*d['curlA'+s][3],0); p[f'Thumb{s}B']=e(0,g*d['curlB'+s][3],0)
        # legs: foot = (out, y, lift, toe-out, heel raise), turned about the centre by 'turn'
        fo,fy,lift,toe,heel=d['foot'+s]; T0=e(0,0,d['turn'+s][0]); fq=T0@e(0,0,g*toe); R=fq@e(heel,0,0)
        ball=T0@V((g*fo,fy,.4+lift))+fq@V((0,-.7,-.4)); foot=ball+R@V((0,.7,.4))
        hj=o+hips+D@(H('Thigh'+s)-o); kn,an=H('Shin'+s),H('Foot'+s); l1,l2=(kn-H('Thigh'+s)).length,(an-kn).length
        kd=e(0,0,(d['turn'+s][0]+d['yaw'][0])/2)@V((g*d['knee'+s][0],-1,0))
        k2,a2=ik(hj,foot,l1,l2,kd); T=swing(D@(kn-H('Thigh'+s)),k2-hj)@D; Sq=swing(T@(an-kn),a2-k2)@T
        p['Thigh'+s]=D.inverted()@T; p['Shin'+s]=T.inverted()@Sq; p['Foot'+s]=Sq.inverted()@R; p['_ankle'+s]=(a2-foot).length; p['_ball'+s]=ball
    return p
def swat(t,BB): return solve(swat_c(t),BB)

# ---------------------------------------------------------------- keyed moves, times in beats (1 beat = 0.4 s = 12 frames)
def track(keys,b,per=None):
    """monotone cubic through (beat, tuple) keys: no overshoot, repeated values hold still"""
    n=len(keys)
    if per: b%=per; keys=[k for k in keys if k[0]<per]; keys=[(t-per,v) for t,v in keys[-2:]]+keys+[(t+per,v) for t,v in keys[:2]]; n=len(keys)
    if b<=keys[0][0]: return tuple(keys[0][1])
    if b>=keys[-1][0]: return tuple(keys[-1][1])
    i=max(j for j in range(n) if keys[j][0]<=b); out=[]; h=keys[i+1][0]-keys[i][0]; s=(b-keys[i][0])/h
    for c in range(len(keys[0][1])):
        sl=lambda j:(keys[j+1][1][c]-keys[j][1][c])/(keys[j+1][0]-keys[j][0])
        def m(j):
            if j<=0 or j>=n-1: return 0
            a,z=sl(j-1),sl(j); return 0 if a*z<=0 else 2*a*z/(a+z)
        out.append(keys[i][1][c]*(2*s**3-3*s*s+1)+m(i)*h*(s**3-2*s*s+s)+keys[i+1][1][c]*(3*s*s-2*s**3)+m(i+1)*h*(s**3-s*s))
    return tuple(out)
FIST=(.75,.8,.85,.5),(1.5,1.5,1.5,.5); SOFT=(.4,.45,.5,.2),(.6,.65,.7,0); OPEN=(.05,.05,.08,-.1),(.12,.12,.15,0); OKAY=(.95,.05,-.02,.75),(1.0,.1,.08,.55)
# hand shapes: position, finger direction, palm direction, elbow direction, curl. First number = outward from the body
HAND=dict(
 hang=((1.6,-.35,2.4),(.05,-.15,-1),(-1,.1,0),(.6,1,.1),SOFT), back=((2.1,.35,3.0),(.3,.1,-1),(-1,.2,0),(1,.8,.3),FIST),
 wave=((2.05,-1.5,6.0),(.15,-.1,1),(0,-1,0),(1,.2,-1),OPEN), out=((3.0,-1.0,4.7),(.35,-.5,-.8),(0,.5,-1),(.6,.7,.6),SOFT),
 front=((.55,-2.0,4.7),(-.75,-.5,-.45),(-.1,.4,-1),(1,.1,.15),SOFT), face=((.8,-2.4,6.1),(-.3,-.1,1),(-.3,-1,0),(1,-.1,-.7),OPEN),
 part=((2.0,-2.1,6.1),(.25,-.1,1),(0,-1,0),(1,.2,-.8),OPEN), sho=((2.0,-1.8,5.2),(.1,-.7,.3),(0,.1,-1),(1,.4,-.4),SOFT),
 elbow=((1.15,-1.6,5.3),(-.3,-.4,-.9),(-.1,1,-.2),(1,0,.6),SOFT), flare=((2.7,-1.1,4.6),(-.3,-.8,-.4),(-.6,.5,-.5),(1,.5,.8),FIST),
 fist=((1.75,-1.6,6.0),(-.1,-.1,1),(-1,.45,0),(.8,-.3,-1),FIST), brow=((1.35,-1.95,6.7),(-.75,.1,.5),(-.5,.5,-.8),(1,-.2,-.6),FIST),
 point=((.1,-1.8,2.9),(-.35,-.35,-1),(-.9,.2,0),(.8,-.3,.2),OPEN), scoopL=((-.5,-2.2,2.9),(-.6,-.7,-.3),(-.3,.2,1),(1,.2,0),OPEN), scoopR=((1.7,-1.7,2.7),(.2,-.8,-.5),(-.7,.1,.7),(.8,.8,.2),OPEN),
 fling=((2.6,-1.3,6.3),(.4,-.1,1),(0,-1,0),(.8,.3,-1),OPEN), lift=((1.3,-2.3,4.5),(-.1,-.8,.5),(-.3,-.5,.8),(1,.3,-.4),OPEN), clap=((.12,-2.3,4.9),(0,-.8,.6),(-1,0,0),(1,.1,-.6),OPEN), wide=((3.5,-1.1,6.0),(.95,-.3,.25),(0,-.35,-1),(.2,.6,-1),OPEN),
 sky=((3.2,-1.2,8.4),(.7,-.1,.75),(-.3,-1,0),(.3,.4,-1),OPEN), cross=((-1.7,-2.6,7.3),(-.75,-.1,.65),(.3,-.4,-.9),(.4,-1,-.2),OPEN), top=((2.3,-.9,9.2),(.1,-.1,1),(0,-1,0),(1,-.1,0),OPEN),
 okay=((2.5,-1.3,7.4),(.12,-.1,1),(0,-1,0),(1,.1,-.7),OKAY), okayhi=((2.35,-1.3,7.95),(-.05,-.1,1),(0,-1,0),(1,.1,-.6),OKAY),
 pumpU=((1.35,-2.1,6.1),(-.1,-.1,1),(-1,.5,0),(.9,-.2,-1),FIST), pumpD=((1.55,-1.9,4.3),(-.4,-.8,.3),(-.8,.4,.4),(1,.6,-.3),FIST),
 palmU=((2.75,-.9,3.5),(.75,-.6,.25),(0,-.3,-1),(.4,1,.1),OPEN), palmD=((2.2,-.9,2.5),(.6,-.6,-.35),(0,-.3,-1),(.4,1,.1),OPEN),
 rollU=((.35,-2.1,5.5),(-1,-.1,-.05),(0,.2,-1),(1,-.2,.25),SOFT), rollD=((.45,-1.9,4.6),(-1,-.1,-.05),(0,.2,-1),(1,-.1,.1),SOFT), spin=((.7,-1.6,4.6),(-.8,-.4,.1),(-.1,1,0),(1,.2,-.2),FIST))
class Moves:
    """collects keys per body part; anything not mentioned keeps gliding between its neighbours"""
    def __init__(s,per=None): s.k={}; s.per=per
    def key(s,ch,b,v): s.k.setdefault(ch,{})[b]=tuple(v)
    def hand(s,side,*seq):
        for S in side:
            g=1 if S=='L' else -1
            for b,n in seq:
                pos,d,nm,pole,(ca,cb)=HAND[n]; f=lambda v:(g*v[0],v[1],v[2])
                for ch,v in(('hp',f(pos)),('hd',V(f(d)).normalized()),('hn',f(nm)),('pole',f(pole)),('curlA',ca),('curlB',cb)): s.key(ch+S,b,v)
    def foot(s,S,*seq):
        for b,v in seq: s.key('foot'+S,b,v)
    def many(s,ch,*seq):
        for b,v in seq: s.key(ch,b,v if hasattr(v,'__len__') else (v,))
    def at(s,b): return {c:track(sorted(k.items()),b,s.per) for c,k in s.k.items()}
def step(M,S,b0,b1,a,z,h=.35):
    """foot leaves a at b0 and lands on z at b1"""
    M.foot(S,(b0,a),((b0+b1)/2,((a[0]+z[0])/2,(a[1]+z[1])/2,h,(a[3]+z[3])/2,.25)),(b1,z))
STAND={'L':(1.18,.12,0,.42,0),'R':(1.18,-.1,0,.42,0)}
def low_moves():
    """get low: fold, drop, knees open/shut on every beat, wide stance, hand to the floor, scoop, pop up. 16 beats"""
    M=Moves(16); X=M.many
    SQ=(.72,.25,0,.5,.75); FW=(.62,-1.5,0,.25,.1); WD={'L':(2.35,-.35,0,.62,0),'R':(2.2,.25,0,.75,0)}
    # knees: open on the half beat, shut on the beat
    for S in'LR':
        X('knee'+S,(0,.5),(.5,2.4),*[(b+h,v) for b in range(1,8) for h,v in((0,-.1),(.5,2.4))],(8.1,1.2),(8.6,1.5),(13.2,1.6),(14,.3),(14.6,2.0),(15.4,.55)); M.key('turn'+S,0,(0,))
    st={S:(1.0,.1,0,.42,0) for S in'LR'}
    for S in'LR': M.foot(S,(0,STAND[S])); step(M,S,.1,.5,STAND[S],SQ,.12)
    M.foot('L',(.95,SQ)); step(M,'L',.95,1.4,SQ,FW); M.foot('L',(2.0,FW)); step(M,'L',2.0,2.45,FW,SQ)
    M.foot('R',(2.7,SQ)); step(M,'R',2.7,3.2,SQ,FW); M.foot('R',(4.0,FW)); step(M,'R',4.0,4.45,FW,SQ)
    M.foot('L',(4.65,SQ)); step(M,'L',4.65,5.2,SQ,FW); M.foot('L',(6.0,FW)); step(M,'L',6.0,6.4,FW,SQ)
    M.foot('R',(6.6,SQ)); step(M,'R',6.6,7.0,SQ,FW); M.foot('R',(7.35,FW)); M.foot('L',(7.4,SQ))
    step(M,'R',7.4,7.95,FW,WD['R'],.6); step(M,'L',7.45,8.0,SQ,WD['L'],.6)
    for S in'LR':
        M.foot(S,(13.4,WD[S])); step(M,S,13.4,13.9,WD[S],(1.0,0,0,.4,0),.3); M.foot(S,(14.2,(1.0,0,0,.4,0))); step(M,S,14.2,14.6,(1.0,0,0,.4,0),(1.0,.1,0,.6,.5),.12); M.foot(S,(15.1,(1.0,.1,0,.6,.5))); step(M,S,15.1,15.6,(1.0,.1,0,.6,.5),STAND[S],.12); M.foot(S,(16,STAND[S]))
    X('hips',(0,(0,.5,-.45)),(.5,(0,.45,-1.55)),(1,(0,.3,-1.5)),*[(b+h,(x*(1 if h else .5),.15,z)) for b,x in((1,-.12),(2,0),(3,.12),(4,0),(5,-.12),(6,0)) for h,z in((.5,-1.85),(1,-1.6))],(7.4,(.05,.1,-1.3)),(7.75,(0,.05,-.75)),(8.3,(0,.25,-1.25)),(9.4,(-.1,.3,-1.5)),(10.3,(-.2,.35,-2.1)),(11.6,(-.25,.4,-2.25)),(12.6,(-.25,.4,-2.35)),(13.3,(0,.3,-1.4)),(14,(0,.1,-.55)),(14.6,(0,.2,-1.35)),(15.1,(0,.2,-1.3)))
    X('Hips',(0,(.35,0,0)),(.5,(.25,0,0)),(1,(.12,0,0)),(1.5,(.1,.06,.1)),(3.5,(.1,-.06,-.1)),(5.5,(.1,.05,.08)),(7.7,(.12,0,-.1)),(9,(.15,0,0)),(10.2,(.28,.05,-.12)),(12.8,(.3,.03,-.05)),(14,(.05,0,0)),(14.6,(.1,0,0)))
    X('Spine',(0,(.45,0,0)),(.5,(.3,0,0)),(1,(.1,0,0)),(1.5,(.1,-.08,.1)),(3.5,(.12,.1,-.1)),(5.5,(.12,0,0)),(7.2,(.1,-.12,-.1)),(8.3,(.08,-.05,-.05)),(10.2,(.25,.1,-.12)),(12.8,(.28,.05,0)),(14,(.02,0,0)),(14.6,(.08,0,0)))
    X('Chest',(0,(.5,0,0)),(.5,(.35,0,0)),(1,(.1,0,0)),(1.5,(.08,-.08,.15)),(3.5,(.12,.1,-.2)),(5.5,(.12,0,0)),(7.2,(.12,-.2,-.2)),(8.3,(.1,-.05,-.1)),(10.2,(.25,.1,-.2)),(12.8,(.28,.05,0)),(14,(0,0,0)),(14.6,(.08,0,0)))
    X('Neck',(0,(.3,0,0)),(.6,(.2,0,0)),(1.1,(-.05,0,0)),(9,(.1,0,0)),(10.2,(.15,0,0)),(13,(.15,0,0)),(14,(-.05,0,0)))
    X('Head',(0,(.25,0,0)),(.6,(.1,0,0)),(1.1,(-.3,0,0)),(1.5,(-.3,.14,.1)),(2.5,(-.25,-.1,0)),(3.5,(-.3,-.14,-.1)),(4.5,(-.25,.08,0)),(5.5,(-.3,-.05,.05)),(6.5,(-.28,.08,0)),(7.3,(-.25,.2,0)),(8.3,(-.2,.05,0)),(9.2,(-.05,-.05,0)),(10.2,(-.15,-.1,-.1)),(12,(-.2,.08,-.1)),(13,(-.35,0,0)),(14,(-.1,0,0)),(14.6,(-.2,.08,0)))
    X('Jaw',(0,(.05,0,0)),(1.4,(.2,0,0)),(4.5,(.1,0,0)),(7.7,(.35,0,0)),(9,(.08,0,0)),(13,(.1,0,0)),(14.1,(.5,0,0)),(15.2,(.45,0,0)))
    M.hand('R',(0,'hang'),(.5,'hang'),(1.0,'front'),(1.45,'wave'),(2.2,'wave'),(2.65,'hang'),(3.9,'hang'),(4.4,'front'),(5.0,'face'),(5.6,'face'),(6.0,'part'),(6.45,'sho'),(6.95,'hang'),(7.3,'back'),(8.0,'flare'),(8.5,'fist'),(9.6,'fist'),(10.0,'brow'),(11.4,'brow'),(11.75,'sho'),(12.15,'scoopR'),(12.8,'scoopR'))
    M.hand('L',(0,'hang'),(.5,'hang'),(1.0,'out'),(2.4,'out'),(3.0,'front'),(4.4,'front'),(5.0,'face'),(5.6,'face'),(6.0,'part'),(6.45,'sho'),(7.0,'elbow'),(7.3,'elbow'),(7.8,'flare'),(8.5,'fist'),(9.6,'fist'),(9.98,'rollD'),(10.45,'point'),(11.8,'point'),(12.6,'scoopL'),(12.75,'scoopL'),(13.15,'lift'))
    M.hand('LR',(13.5,'fling'),(14.0,'clap'),(14.55,'wide'),(15.1,'wide'),(15.7,'hang'))
    M.key('yaw',0,(0,)); M.key('room',0,(1,)); X('Hat',(0,(.1,0,0)),(8,(-.1,0,0)),(14,(-.12,0,0))); 
    for S in'LR': X('Tail'+S,(0,(.2,0,0)),(7.8,(.5,0,0)),(9,(.2,0,0)),(14,(.45,0,0)),(15,(.2,0,0)))
    return M
def groove_moves():
    """beats 4-24 of the freestyle: sky reach, spin, OK sign, fist pumps, palm kicks, elbow rolls"""
    M=Moves(); X=M.many; P=2*math.pi
    for S in'LR': M.foot(S,(3,STAND[S]),(8,STAND[S])); X('Tail'+S,(3,(.15,0,0)),(9,(.45,0,0)),(12,(.15,0,0))); X('knee'+S,(3,.55),(8,.5),(12,.35),(15.9,.5),(24,.5))
    # sky reach (4-8)
    M.hand('L',(3.4,'hang'),(3.9,'hang'),(4.6,'cross'),(5.2,'cross'),(5.75,'top'),(6.2,'top'),(6.8,'cross'),(7.3,'cross'),(7.9,'spin'),(11.2,'spin'))
    M.hand('R',(3.4,'hang'),(3.9,'hang'),(4.5,'sky'),(6.4,'sky'),(6.9,'back'),(7.4,'back'),(7.9,'spin'),(11.2,'spin'),(11.8,'hang'),(15.6,'hang'))
    X('hips',(3.4,(0,.05,-.5)),(4,(.2,.05,-.75)),(4.6,(.35,.1,-.35)),(5.2,(.35,.1,-.5)),(5.8,(.2,.1,-.3)),(6.8,(.4,.1,-.4)),(7.4,(.35,.1,-.55)),(8.1,(0,.05,-.75)),(9,(0,0,-.35)),(10.5,(0,0,-.35)),(11.3,(0,.05,-.7)),(12,(0,.02,-.3)),*[(12+b/2,(.06*(-1)**b,.05,-.28 if b%2==0 else -.62)) for b in range(1,8)],*[(16+b/2,((.22 if b//2%2==0 else -.22),.05,-.45 if b%2==0 else -.85)) for b in range(0,8)],
      *[(20+b/2,((-.4 if b//2%2==0 else .4) if b%2 else 0,.05,-.45 if b%2 else -.7)) for b in range(0,8)],(24,(0,.3,-.6)),(25,(0,.4,-.6)))
    X('Hips',(3.4,(.05,0,0)),(4.6,(-.02,.04,-.18)),(7.4,(-.02,.04,-.18)),(8.1,(.08,0,.1)),(9,(.04,0,0)),(12,(.03,0,0)),*[(16+b,(.06,.05*(-1)**b,-.12*(-1)**b)) for b in range(4)],*[(20.5+b,(.06,-.08*(-1)**b,.08*(-1)**b)) for b in range(4)],(24.2,(.1,0,0)))
    X('Spine',(3.4,(.05,0,0)),(4.6,(-.08,.08,-.15)),(5.8,(-.1,.02,-.05)),(6.9,(-.08,.08,-.15)),(8.1,(.1,0,.1)),(9,(.05,0,0)),(12.5,(.03,-.05,0)),(16,(.08,0,0)),(23.8,(.08,0,0)))
    X('Chest',(3.4,(.05,0,0)),(4.6,(-.08,.12,-.4)),(5.8,(-.1,.0,-.2)),(6.9,(-.08,.12,-.4)),(8.1,(.1,0,.25)),(9,(.05,0,-.1)),(11,(.05,0,0)),(12.5,(.02,-.08,.1)),(15.6,(.02,-.08,.1)),*[(16+b,(.08,.06*(-1)**b,-.2*(-1)**b)) for b in range(4)],*[(20.5+b,(.08,.08*(-1)**b,0)) for b in range(4)],(24.2,(.1,0,0)))
    X('Neck',(3.4,(.05,0,0)),(4.6,(-.1,0,-.1)),(7.4,(-.1,0,-.1)),(8.2,(.08,0,0)),(23.8,(.06,0,0)))
    X('Head',(3.4,(-.1,0,0)),(4.6,(-.3,.1,-.4)),(5.8,(-.35,-.05,-.2)),(6.9,(-.3,.1,-.4)),(8.0,(-.05,0,-.5)),(9,(-.05,0,-.4)),(10.6,(-.05,0,-.4)),(11.3,(-.1,0,0)),*[(12+b/2,(-.1 if b%2 else 0,.16 if b%4<2 else -.02,.08)) for b in range(1,8)],*[(16+b,(-.08,-.1*(-1)**b,-.08*(-1)**b)) for b in range(4)],*[(20.5+b,(-.02,.12*(-1)**b,.15*(-1)**b)) for b in range(4)],(24.2,(-.1,0,0)))
    X('Jaw',(3.4,(.08,0,0)),(4.6,(.35,0,0)),(7.4,(.3,0,0)),(8.2,(.08,0,0)),(12,(.12,0,0)),(13,(.3,0,0)),(15.6,(.25,0,0)),(16.5,(.1,0,0)),(23.8,(.18,0,0)))
    X('Hat',(3.4,(0,0,0)),(5,(-.08,0,0)),(9.5,(0,.15,0)),(12,(0,0,0))); X('room',(3,0),(3.9,1))
    # spin over his right shoulder (8-12): the feet really step round, one at a time
    X('yaw',(3,0),(8.1,.15),(8.8,-P*.25),(9.8,-P*.68),(10.7,-P*.98),(11.2,-P))
    N=(.6,0,0,.25,0); step(M,'R',8.05,8.5,STAND['R'],N,.3); M.foot('L',(8.45,STAND['L'])); step(M,'L',8.45,9.15,STAND['L'],N,.45); step(M,'R',9.15,9.75,N,(.6,0,.001,.25,0),.4); step(M,'L',9.75,10.35,(.6,.001,0,.25,0),(.601,0,0,.25,0),.4); step(M,'R',10.35,10.9,(.6,.001,0,.25,0),(.601,0,0,.25,0),.35)
    X('turnL',(3,0),(8.45,0),(9.15,-P*.42),(9.75,-P*.42),(10.35,-P)); X('turnR',(3,0),(8.05,0),(8.5,-P*.2),(9.15,-P*.2),(9.75,-P*.72),(10.35,-P*.72),(10.9,-P))
    CL=(.52,0,0,.2,0); step(M,'L',11.1,11.5,(.601,0,0,.25,0),CL,.15); step(M,'R',11.4,11.8,(.601,0,0,.25,0),CL,.15)
    # OK sign, feet together, bouncing (12-16)
    M.hand('L',(11.9,'okay'),(12.5,'okayhi'),(13,'okay'),(13.5,'okayhi'),(14,'okay'),(14.5,'okayhi'),(15,'okay'),(15.45,'okayhi'))
    for S in'LR': M.foot(S,(15.6,CL)); step(M,S,*((15.6,16.0) if S=='L' else (15.8,16.2)),CL,STAND[S],.25)
    # fist pumps (16-20)
    for b in range(8): M.hand('L' if b%2 else 'R',(16.1+b/2,'pumpU')); M.hand('R' if b%2 else 'L',(16.1+b/2,'pumpD'))
    # palms down with back kicks (20-22), elbow rolls with back kicks (22-24)
    M.hand('LR',(20.1,'palmD'),(20.5,'palmU'),(21,'palmD'),(21.5,'palmU'),(21.95,'palmD'))
    for b in range(4): M.hand('L' if b%2 else 'R',(22.4+b*.45,'rollU')); M.hand('R' if b%2 else 'L',(22.4+b*.45,'rollD'))
    M.hand('LR',(24.4,'hang'),(25,'hang'))
    for b,S in enumerate('LRLR'):
        a=STAND[S]; M.foot(S,(20.05+b,a),(20.5+b,(1.9,1.25,1.15,.75,.9)),(20.98+b,a))
    for S in'LR': M.foot(S,(25,STAND[S]))
    return M
_C={}
def _get(n,f): 
    if n not in _C: _C[n]=f()
    return _C[n]
def low_c(b): return _get('low',low_moves).at(b)
def freestyle_c(b):
    """40 beats: swat 0-4, groove 4-24, low 24-40. Neighbouring parts are cross-faded around the joins"""
    b%=40; s=lambda x:(lambda u:u*u*(3-2*u))(min(max(x,0),1)); sw=lambda x:swat_c(x/2); gr=lambda x:_get('gr',groove_moves).at(x)
    def mix(A,B,w):
        if w<=0: return A
        if w>=1: return B
        return {k:tuple(x+(y-x)*w for x,y in zip(A[k],B[k])) for k in A}
    if b<.4: return mix(low_c(b+16),sw(b),s((b+.4)/.8))
    if b<4.4: return mix(sw(b),gr(b),s((b-3.6)/.8)) if b>3.6 else sw(b)
    if b<23.6: return gr(b)
    if b<24.4:
        A=gr(b); B=dict(low_c(max(b-24,0) if b>=24 else 0)); 
        for k in('yaw','turnL','turnR'): B[k]=(B[k][0]-2*math.pi,)
        return mix(A,B,s((b-23.6)/.8))
    if b<39.6: return low_c(b-24)
    return mix(low_c(b-24),sw(b-40),s((b-39.6)/.8))
# ---------------------------------------------------------------- flow: (softness, delay) in beats for every body part.
# The hips lead and everything further out arrives later, so nothing starts or stops on the same frame. Feet stay exact so they never slide.
FLOW=dict(hips=(.10,0),Hips=(.14,0),Spine=(.15,.03),Chest=(.16,.07),Neck=(.17,.11),Head=(.18,.14),Jaw=(.12,.05),Hat=(.16,.26),yaw=(.12,0),turn=(0,0),foot=(0,0),knee=(.13,0),
    hp=(.07,.05),hd=(.10,.10),hn=(.14,.09),pole=(.17,.03),curlA=(.12,.13),curlB=(.13,.18),Tail=(.18,.2),room=(.1,.05))
def flow(f,b):
    memo={}; out={}; W=[(k/2,math.exp(-k*k/8)) for k in range(-5,6)]; tot=sum(w for _,w in W); P2=2*math.pi
    def g(x):
        x=round(x,5)
        if x not in memo: memo[x]=f(x)
        return memo[x]
    c0=g(b)
    for ch,v in c0.items():
        sg,lag=FLOW[ch if ch in FLOW else ch[:-1]]
        if not sg: out[ch]=v; continue
        turn=ch=='yaw'; acc=[0]*len(v)
        for k,w in W:
            q=g(b-lag+k*sg)[ch]
            for j,x in enumerate(q): acc[j]+=w/tot*(x+P2*round((v[j]-x)/P2) if turn else x)
        out[ch]=tuple(acc)
    # never fully still: a small bounce on the beat keeps the holds alive
    s=math.sin(P2*b); c=math.cos(P2*b); z=lambda ch,*d:out.__setitem__(ch,tuple(a+x for a,x in zip(out[ch],d)))
    z('hips',.05*math.sin(P2*b/2),0,-.05*(1-c)/2); z('Chest',.022*s,0,.02*math.sin(P2*b/2)); z('Head',.03*math.sin(P2*(b-.15)),.025*math.sin(P2*(b/2-.1)),0)
    for S_,g_ in SIDES: z('hp'+S_,g_*.05*math.sin(P2*(b/2-.1)),0,.06*math.sin(P2*(b-.12)))
    return out
_S={}
def fluid(name,f,beats,b,BB):
    """solve on a 60 fps grid, then soften the arm joints themselves so an elbow or wrist can never snap round in one frame"""
    n=beats*24; k=round(b*24); assert abs(b*24-k)<1e-3,'60 fps grid only'
    def g(i):
        i%=n
        if (name,i) not in _S: _S[name,i]=solve(flow(f,i/24),BB)
        return _S[name,i]
    p=dict(g(k)); W=[(j,math.exp(-j*j/(2*3.2**2))) for j in range(-8,9)]
    for s in'LR':
        for bn in('UpperArm','Forearm','Hand'):
            c=p[bn+s]; a=Quaternion((0,0,0,0))
            for j,w in W:
                q=g(k+j)[bn+s]; a+=q*(w if q.dot(c)>=0 else -w)
            p[bn+s]=a.normalized()
    return p
def low(t,BB): return fluid('low',low_c,16,t*16,BB)
def freestyle(t,BB): return fluid('free',freestyle_c,40,t*40,BB)
