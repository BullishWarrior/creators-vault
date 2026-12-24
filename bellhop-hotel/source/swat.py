"""The 'swat the fly' dance. Hand/foot targets were timed off reference clips: one swat every 0.4 s, loop = 0.8 s.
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
def swat(t,BB):
    H=lambda n:V(BB[n][1]); E=lambda n:V(BB[n][2]); c=math.cos; pi2=2*math.pi; p={}
    A=c(pi2*(t-.02)); dip=.5-.5*c(2*pi2*(t+.06)) # A=+1: left arm is swatting, -1: right arm
    from mathutils import Euler
    e=lambda x,y,z:Euler((x,y,z)).to_quaternion()
    p['Hips']=e(.05,-.10*A,-.12*A); p['Spine']=e(.03+.06*dip,.15*A,-.08*A); p['Chest']=e(.05+.06*dip,.19*A,-.13*A)
    p['Neck']=e(.08,-.08*A,.06*A); p['Head']=e(-.08+.10*abs(A),-.02*A,-.12*A); p['Jaw']=e(.07+.13*dip,0,0); p['Hat']=e(0,.07*c(pi2*(t-.1)),0)
    hips=V((.52*A,.05,-.44-.3*dip)); p['_hips']=hips
    for s,g in(('L',1),('R',-1)):
        ph=t if s=='L' else t+.5; m=lambda v:V((-g*v.x,v.y,v.z)) # opposite side of L is -x
        sh,el,wr=H('UpperArm'+s),H('Forearm'+s),H('Hand'+s); l1,l2=(el-sh).length,(wr-el).length
        e2,w2=ik(sh,m(cyc(ph,1)),l1,l2,m(cyc(ph,4))); U=swing(el-sh,e2-sh); F0=swing(U@(wr-el),w2-e2)@U
        hd=E('Hand'+s)-wr; Hq=(frame(m(cyc(ph,2)),m(cyc(ph,3)))@frame(hd,V((-g,0,0))).transposed()).to_quaternion()
        tw=twist_part(F0.inverted()@Hq,wr-el); F=F0@Quaternion().slerp(tw,.55)
        p['UpperArm'+s]=U; p['Forearm'+s]=U.inverted()@F; p['Hand'+s]=F.inverted()@Hq
        flick=max(0,c(pi2*(ph+.08)))**3 # fingers open as the hand whips up
        for i in range(3): p[f'Finger{i}{s}A']=e(0,g*(.5-.38*flick),0); p[f'Finger{i}{s}B']=e(0,g*(.95-.7*flick),0)
        p[f'Thumb{s}A']=e(0,g*.2,0)
        # legs: planted wide, knees soft, weight moves over the swatting arm's leg
        D=p['Hips']; o=H('Hips'); hj=o+hips+D@(H('Thigh'+s)-o); foot=V((g*1.18,.12 if s=='L' else -.1,.4)); kn,an=H('Shin'+s),H('Foot'+s); l1,l2=(kn-H('Thigh'+s)).length,(an-kn).length
        k2,a2=ik(hj,foot,l1,l2,V((g*.55,-1,0))); T=swing(D@(kn-H('Thigh'+s)),k2-hj)@D; S=swing(T@(an-kn),a2-k2)@T
        p['Thigh'+s]=D.inverted()@T; p['Shin'+s]=T.inverted()@S; p['Foot'+s]=S.inverted()@e(0,0,g*.42); p['_ankle'+s]=(a2-foot).length
        p['Tail'+s]=e(.14+.1*dip,.16*c(pi2*(t-.12)),0)
    return p
