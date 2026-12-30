# python gary_body.py   sculpts Gary's rounded body and writes gary_body.npz (needs scikit-image). Every piece has its joint at 0,0,0; he looks towards -y; studs
import numpy as np,os; from skimage.measure import marching_cubes
OUT={}
def grid(lo,hi,d):
    global X,Y,Z,LO,DD; LO,DD=lo,d; X,Y,Z=np.meshgrid(*[np.arange(a,b,d) for a,b in zip(lo,hi)],indexing='ij')
def el(c,r): q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2); return (q-1)*min(r)*(.5+.5*np.mean(r)/min(r))
def cap(a,b,r,r2=None):
    a,b=np.array(a,float),np.array(b,float); v=b-a; h=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1]+(Z-a[2])*v[2])/(v@v),0,1); return np.sqrt((X-a[0]-h*v[0])**2+(Y-a[1]-h*v[1])**2+(Z-a[2]-h*v[2])**2)-(r+(0 if r2 is None else (r2-r)*h))
def U(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k/4
def D(a,b,k): return -U(-a,b,k)
def I(a,b,k): return -U(-a,-b,k)
def put(n,f): v,t,_,_=marching_cubes(np.pad(f,1,constant_values=1.0),0,spacing=(DD,)*3); OUT[n+'_v']=(v+np.array(LO)-DD).astype('f4'); OUT[n+'_f']=t.astype('i4'); print(n,len(t),v.min(0)+LO,v.max(0)+LO)
grid((-2.4,-2.6,-.75),(2.4,1.9,3.05),.03)
c=U(el((0,.10,1.12),(1.66,1.16,1.10)),el((0,.08,2.02),(1.22,.92,.78)),.55) # egg and chest
for g in(-1,1): c=U(c,el((g*.60,.66,.42),(.78,.74,.62)),.25); c=U(c,el((g*.52,-.70,1.93),(.54,.40,.38)),.10); c=U(c,el((g*1.28,.12,.72),(.52,.80,.34)),.10); c=U(c,el((g*.95,.05,2.22),(.55,.50,.42)),.25)
c=U(c,cap((0,0,2.3),(0,0,2.80),.50),.35); put('torso_skin',c)
be=U(el((0,-.52,1.08),(1.60,1.26,.96)),el((0,-.80,.70),(1.42,1.22,.78)),.30); b=U(c,be,.10) # the belly is its own piece, so it can wobble
be=D(be,el((0,-2.04,.86),(.11,.20,.15)),.08); put('belly_skin',I(be,Z-1.42+.10*np.abs(X),.55))
hem=1.62+.10*np.sin(X*3.1)-.42*np.clip(Y+.3,0,1.2)-.10*np.abs(X); sh=I(U(b,el((0,-.62,1.12),(1.62,1.34,1.02)),.1)-.075,hem-Z,.06); sh=I(sh,-cap((0,-1.1,3.05),(0,-1.15,2.42),.44,.05),.05); sh=I(sh,-cap((0,-.05,2.62),(0,0,3.2),.56),.05) # collar
for z,w in((2.10,.075),): sh=I(sh,-el((0,-1.45,z),(w,.9,.115)),.02) # buttons under pressure
put('torso_shirt',sh)
top=.34+.30*np.clip((Y+.2)/1.4,0,1); bx=I(c-.075,Z-top,.05)
for g in(-1,1): bx=U(bx,I(cap((g*.72,.05,.20),(g*.80,.02,-.46),.56,.60),-(Z+.42),.04),.12)
bx=I(bx,Z-top,.05); put('torso_boxers',bx); put('torso_band',I(I(c-.115,Z-top-.10,.05),top-.09-Z,.05))
def arm():
    grid((-.8,-.8,-1.9),(.8,.8,.7),.022)
    a=U(cap((0,0,0),(0,0,-1.45),.30,.24),el((0,.16,-.88),(.26,.34,.40)),.15); a=D(a,cap((-.4,-.22,-1.20),(.4,-.22,-1.20),.012),.05); put('upper_skin',a)
    s=U(el((0,0,-.10),(.54,.56,.50)),cap((0,0,-.1),(0,0,-.75),.43,.50),.2); put('upper_shirt',I(s,-(Z+.62+.04*np.sin(X*9)),.05))
    grid((-.7,-1.0,-2.0),(.7,.8,.45),.02)
    f=U(cap((0,0,0),(0,0,-.95),.25,.20),el((0,.02,-.42),(.34,.35,.42)),.15); f=U(f,el((0,0,-1.20),(.25,.38,.31)),.10); f=D(f,cap((-.4,0,-.93),(.4,0,-.93),.015),.04)
    for i,(y,l) in enumerate(((-.25,.30),(-.085,.36),(.085,.33),(.24,.24))): f=U(f,cap((0,y,-1.36),(.03,y*1.25,-1.38-l),.105,.115),.05)
    put('fore_skin',U(f,cap((.05,-.28,-1.12),(.12,-.60,-1.34),.12,.13),.07))
def leg():
    grid((-.8,-1.15,-1.25),(.8,.7,.35),.02)
    l=U(cap((0,0,0),(0,0,-.70),.36,.27),el((0,.10,-.50),(.31,.34,.22)),.10); foot=U(l,el((0,-.20,-.86),(.36,.55,.20)),.12); bare=foot
    for i,(x,r) in enumerate(((-.21,.135),(-.03,.105),(.11,.095),(.235,.085))): bare=U(bare,el((x,-.70+.05*i,-.90),(r,r*1.25,r)),.03)
    fl=-1.01-Z; bare=I(bare,fl,.05); put('leg_skin',bare)
    so=U(l,el((0,-.24,-.85),(.40,.62,.22)),.12)-.03; so=I(so,-el((-.12,-.86,-.80),(.13,.16,.13)),.03); so=I(so,fl,.05); put('sock_white',I(so,Z+.42,.04)); [put(f'sock_stripe{i}',I(I(so-.012,Z-z,.01),z-.06-Z,.01)) for i,z in enumerate((-.47,-.59))]
    put('sock_skin',U(I(l,-(Z+.60),.02),el((-.12,-.80,-.83),(.12,.15,.12)),.01))
arm(); leg(); np.savez_compressed(os.path.dirname(os.path.abspath(__file__))+'/gary_body.npz',**OUT)
