# Mr. Luggage: a stuffed suitcase with noodle arms, and the clip he stars in. Runs inside series.py after part3.py and uses its helpers.
LW,LD,LP=1.42,.82,4.5 # half width, half depth, how boxy
LH,TH=1.32,1.02 # height of the bottom half and of the lid
def _cols():
    T=set(2*PI*j/72 for j in range(72))
    for x in(.60,.84): u=math.acos((x/LW)**(LP/2)); T.update((u,PI-u,PI+u,2*PI-u))
    return sorted(T)
COLS=_cols()
def se(a,w,d): c,s=math.cos(a),math.sin(a); return(w*math.copysign(abs(c)**(2/LP),c),d*math.copysign(abs(s)**(2/LP),s))
def shell(par,h,flip,m,off=0,keep=None,c=.34,bulge=.09,solid=0): # one half of the case, open at the rim; keep(angle, height 0..1) picks faces
    P=[(max(LW,LD),0)]+[(c*(1-math.sin(i/7*PI/2)),c*(1-math.cos(i/7*PI/2))) for i in range(8)]+[(-bulge*math.sin(PI*i/9),c+(h-c)*i/9) for i in range(1,10)]; bm=bmesh.new(); V=[]
    for k,(d,z) in enumerate(P):
        w,e=(max(LW-d+off,0.001),max(LD-d+off,.001)) if k else (.001,.001); zz=z-off*(k<9)*(1-min(z/c,1)); zz=h-zz if flip else zz; V.append([bm.verts.new((*se(a,w,e),zz)) for a in COLS])
    n=len(COLS)
    for k in range(len(P)-1):
        for j in range(n):
            a=(COLS[j]+(COLS[(j+1)%n] if j<n-1 else 2*PI))/2
            if keep and not keep(a,(P[k][1]+P[k+1][1])/2/h): continue
            f=(V[k][j],V[k][(j+1)%n],V[k+1][(j+1)%n],V[k+1][j]); bm.faces.new(f[::-1] if flip else f)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj(bm,m,par)
    if solid: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=solid; s.offset=-1
    return o
def rim(par,z,h,off,m): # a band around the seam
    bm=bmesh.new(); A=[[bm.verts.new((*se(a,LW+o,LD+o),z+y)) for a in COLS] for o,y in((off,-h/2),(off,h/2),(-.06,h/2),(-.06,-h/2))]; n=len(COLS)
    for k in range(4):
        for j in range(n): bm.faces.new((A[k][j],A[k][(j+1)%n],A[(k+1)%4][(j+1)%n],A[(k+1)%4][j]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return obj(bm,m,par)
ZP=[]
def zpath(u): # along the seam: 0 = back right corner, round the front, 1 = back left corner
    if not ZP:
        p=[Vector(se(2*PI-(PI*2-.9*PI*0)*0+a,LW+.06,LD+.06)) for a in [(.22*PI)-(1.44*PI)*i/400 for i in range(401)]]; d=[0]
        for a,b in zip(p,p[1:]): d.append(d[-1]+(b-a).length)
        ZP.extend((x/d[-1],q) for x,q in zip(d,p))
    i=max(1,next((i for i,(x,_) in enumerate(ZP) if x>=u),len(ZP)-1)); (x0,a),(x1,b)=ZP[i-1],ZP[i]; k=min(max((u-x0)/max(x1-x0,1e-9),0),1); q=a.lerp(b,k); d=(b-a).normalized(); return q.x,q.y,math.atan2(d.y,d.x)
def teeth(par,z,s,m,n=66):
    bm=bmesh.new()
    for i in range(n):
        x,y,a=zpath((i+(.5 if s>0 else 0))/n); q=bmesh.ops.create_cube(bm,size=1)['verts']; M=Matrix.Translation((x-.02*math.sin(-a),y-.02*math.cos(a),z+s*.055))@Matrix.Rotation(a,4,'Z')@Matrix.Diagonal((.050,.13,.13,1))
        for v in q: v.co=M@v.co
    return obj(bm,m,par,bev=.012)
def chainof(par,n,l,r,cols,last=None): # noodle limb hanging down -z, every joint can bend
    J=[]; p=par
    for i in range(n): e=emp(p,(0,0,0 if i==0 else -l)); cyl(e,(0,0,-l/2),r,l*1.04,cols[i%len(cols)],bev=.01,n=16); ball(e,(0,0,0),(2*r,)*3,cols[i%len(cols)]); J.append(e); p=e
    return J,emp(p,(0,0,-l))
class Lug:
    N,SG=5,.26; AN,AS=8,.25
    def __init__(s,x,y,yaw,k=1.0):
        old=set(C.objects); s.B=dict(x=x,y=y,yaw=yaw); s.k=k; blue=mat('3f9fd0',.55); lin=mat('7d1f2c',.9); cream=mat('f3e3bd',.5); br=mat('5b351c',.55); gold=mat('d9a63a',.28,0,.9); blk=mat('0b0a0c',.12); wh=mat('fbfaf4',.22)
        s.r=emp(None); s.tu=emp(s.r); s.bd=emp(s.tu); s.lo=emp(s.bd); s.lid=emp(s.bd,(0,LD,LH)); s.up=emp(s.lid,(0,-LD,0))
        shell(s.lo,LH,0,blue,solid=.05); shell(s.lo,LH,0,lin,off=-.07); shell(s.up,TH,1,blue,solid=.05); shell(s.up,TH,1,lin,off=-.07)
        cor=lambda a,z:z<.62 and any(abs((a-q+PI)%(2*PI)-PI)<.36 for q in(PI/4,3*PI/4,5*PI/4,7*PI/4)); st=lambda a,z:z>.10 and .60<abs(se(a,LW,LD)[0])<.84
        for p,h,f in((s.lo,LH,0),(s.up,TH,1)): shell(p,h,f,cream,.030,cor); shell(p,h,f,br,.040,st)
        rim(s.lo,LH-.05,.10,.035,br); rim(s.up,.05,.10,.035,br); teeth(s.lo,LH,-1,gold); teeth(s.up,0,1,gold)
        for g in(-1,1): box(s.lo,(g*.72,-LD-.13,LH*.52),(.34,.08,.30),gold,bev=.05); box(s.lo,(g*.72,-LD-.17,LH*.52),(.18,.06,.14),br,bev=.03)
        s.hn=emp(s.up,(0,0,TH)); [box(s.hn,(g*.46,0,.12),(.13,.17,.30),gold,bev=.05) for g in(-1,1)]; box(s.hn,(0,0,.29),(1.12,.21,.19),br,bev=.09)
        for x,z,r,c,c2 in((-.02,.42,.27,'e8c33a','d2442f'),(1.12,.50,.21,'e2574c','fff2dc')): cyl(s.lo,(x,-LD-.10,z+.12),r,.03,mat(c,.5),(PI/2,0,0),bev=.008); cyl(s.lo,(x,-LD-.115,z+.12),r*.6,.03,mat(c2,.5),(PI/2,0,0),bev=.008)
        box(s.lo,(-1.13,-LD-.10,.52),(.40,.03,.28),mat('fff2dc',.5),(0,.25,0),bev=.01); box(s.lo,(-1.13,-LD-.115,.55),(.28,.03,.06),mat('2f6fb0',.5),(0,.25,0),bev=.01)
        s.ey=[]; s.pu=[]; s.ld=[]; s.br=[] # googly eyes of two sizes, lids and brows
        for g,r in((-1,.47),(1,.40)):
            e=emp(s.up,(g*.43,-LD+.20,TH+.36)); ball(e,(0,0,0),(2*r,)*3,wh); p=emp(e); ball(p,(0,-r*.93,0),(r*.92,r*.30,r*.92),blk); ball(p,(r*.17,-r*1.075,r*.20),(r*.24,r*.08,r*.24),mat('ffffff',.3,2)); l=emp(e); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=r*1.07); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.01],context='VERTS'); obj(bm,blue,l); b=emp(e,(0,-r*.62,r*1.18)); box(b,(0,0,0),(r*1.5,.15,.15),br,bev=.06); s.ey.append(e); s.pu.append(p); s.ld.append(l); s.br.append(b)
        s.ton=emp(s.lo,(.28,-LD-.02,LH-.04)); tie=mat('c8202c',.6); [box(s.ton,(0,-.09,-.16-.28*i),(.30+.06*i,.06,.30),tie if i%2==0 else mat('f0b323',.6),bev=.02) for i in range(3)]; cyl(s.ton,(0,-.09,-1.02),.21,.30,tie,(PI,0,0),0.02,.02,4).scale=(1,.16,1)
        s.zp=emp(s.lo,(0,0,LH)); box(s.zp,(0,-.05,0),(.20,.14,.22),gold,bev=.04); s.zt=emp(s.zp,(0,-.10,-.03)); box(s.zt,(0,0,-.19),(.13,.05,.34),gold,bev=.03)
        cl=['e2574c','f0b323','f4efe2','6bbf73','d86fa8','3a5fc4']; r=np.random.default_rng(4); s.st=emp(s.lo) # clothes piled inside, some sticking out
        for i in range(26): q=box(s.st,(r.uniform(-.95,.95),r.uniform(-.42,.42),r.uniform(LH-.50,LH+.06)),(r.uniform(.6,.95),r.uniform(.4,.6),r.uniform(.14,.30)),mat(cl[i%6],.9),bev=.10); q.rotation_euler=(r.uniform(-.7,.7),r.uniform(-.7,.7),r.uniform(0,3))
        s.pk=[box(s.lo,(x,-LD-.10,LH-.16),(w,.05,.36),mat(c,.9),(.10,a,0),bev=.02) for x,w,c,a in((-.86,.30,'f4efe2',.2),(1.02,.24,'d86fa8',-.25))]
        W1,W2=mat('f7f2e6',.8),mat('d3342f',.8); s.L=[]; s.A=[]
        for g in(-1,1):
            h=emp(s.tu,(g*.62,0,0)); J,f=chainof(h,s.N,s.SG,.115,(W1,W2)); sh=emp(f); ball(sh,(0,-.20,-.02),(.52,.94,.44),mat('f0b323',.45)); ball(sh,(0,-.20,-.13),(.58,1.02,.20),mat('fbfaf4',.6)); [box(sh,(0,-.30-.13*i,.19-.04*i),(.30,.05,.05),mat('fbfaf4',.6),(.3,0,0),bev=.02) for i in range(2)]; s.L.append((h,J,sh))
            h=emp(s.lo,(g*(LW+.03),0,LH*.78)); J,f=chainof(h,s.AN,s.AS,.095,(blue,)); hd=emp(f); ball(hd,(0,0,-.16),(.44,.38,.46),wh); [ball(hd,(-.14+.14*i,-.02,-.42),(.15,.17,.34),wh) for i in range(3)]; ball(hd,(-g*.24,-.05,-.16),(.30,.16,.17),wh); s.A.append((h,J,hd))
        s.objs=[o for o in C.objects if o not in old]; s.leg=s.N*s.SG+.22
    def at(s,t,x=None,y=None,z=0,yaw=None,roll=0,pitch=0,open=0,arms=((.2,.35,.05,.05),)*2,legs=(0,0),bow=(.5,.5),sit=0,tuck=0,atuck=None,look=(0,0),lids=0,brow=0,zip=0,sq=0,hang=None,lift=(0,0),tongue=0,eyes=(1,1)):
        """arms = (forward, sideways, curl forward, curl sideways); legs = swing; bow = how bent; sit = 0 standing..1 on his bottom; tuck = limbs pulled in; hang = matrix of the hand that holds the handle"""
        B=s.B; k=s.k; s.r.scale=(k,)*3; s.r.rotation_euler=(0,0,B['yaw'] if yaw is None else yaw); s.r.location=(B['x'] if x is None else x,B['y'] if y is None else y,z)
        ch=lambda q:s.N*s.SG*(math.sin(q/2)/(q/2) if q>1e-3 else 1); up=(max(ch(bow[i]) for i in(0,1))+.22)*(1-sit)*(1-tuck); s.tu.location=(0,0,up); s.tu.rotation_euler=(pitch,roll,0); s.bd.scale=(1+.45*sq,1+.45*sq,1-sq); s.bd.location=(0,0,0)
        s.lid.rotation_euler=(-open,0,0); s.zp.location=(*zpath(1-zip if zip<=1 else 0)[:2],LH); s.zp.rotation_euler=(0,0,zpath(1-zip)[2]); s.zt.rotation_euler=(-.25*abs(S1(t*2.2)),.2*S1(t*1.7),0); s.st.hide_render=open<.02; [setattr(o,'hide_render',open<.02) for o in s.st.children]
        for i,g in enumerate((-1,1)):
            h,J,f=s.L[i]; q=bow[i]; h.location=(g*.62,-.42*sit,.24*sit); h.scale=(max(1-tuck,.001),)*3; h.rotation_euler=(legs[i]*(1-sit)+(-1.42+.05*S1(t*.8+i*.3))*sit,g*(q/2)*(1-.5*sit)+g*.20*sit*-1,0)
            for n,j in enumerate(J): j.rotation_euler=(0,-g*q/(s.N-1)*(1-.5*sit) if n else 0,0)
            f.rotation_euler=(-legs[i]*(1-sit)-.10*sit+lift[i],g*(q/2)*(1-.5*sit),-g*-.18)
            a=arms[i] if len(arms)>1 else arms[0]; u=tuck if atuck is None else atuck; h,J,f=s.A[i]; h.scale=(max(1-u,.001),)*3; h.rotation_euler=(-a[0],-g*a[1],0)
            for n,j in enumerate(J):
                if n: j.rotation_euler=(-a[2]-.035*S1(t*1.3+n*.13+i*.4),-g*a[3]-.03*S1(t*1.1+n*.17+i*.3),0)
            f.rotation_euler=(-.2,0,0)
            for ob,qq in((s.L[i],tuck),(s.A[i],u)):
                for o in ob[0].children_recursive: o.hide_render=qq>.985
            wob=.05*S1(t*3.1+i*.5); L_=lids if not hasattr(lids,'__len__') else lids[i]; s.ey[i].scale=(max(eyes[i],.001),)*3; s.ey[i].location.z=TH+.36-.60*(1-eyes[i]); [setattr(o,'hide_render',eyes[i]<.02 or o in s.pu[i].children and L_>.62) for o in s.ey[i].children_recursive]; s.pu[i].rotation_euler=(-look[1]+wob*.4,0,look[0]+wob*.4); s.ld[i].rotation_euler=(-1.45+3.0*L_,0,0); s.br[i].location.z=(.47,.40)[i]*(1.18+.30*max(brow,0)); s.br[i].rotation_euler=(0,g*.42*brow,0);
        s.ton.rotation_euler=(-.10-.5*tongue,.10*S1(t*1.4),0); s.ton.scale=(1,1,max(1-tuck,.001)); [setattr(o,'hide_render',tuck>.95) for o in s.ton.children]; [setattr(o,'hide_render',tuck>.95) for o in s.pk]
        if hang is not None: # the handle sits in somebody's hand and he swings below it
            s.tu.location=(0,0,0); p=hang; M=Matrix.Rotation(s.r.rotation_euler[2],4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(roll,4,'Y'); d=M@(Vector((0,0,LH+TH+.29))*k); s.r.location=Vector(p)-d
def sock(c,c2,k=1): # a soft L shape
    e=emp(None); a=mat(c,.9); b=mat(c2,.9); box(e,(0,0,.42),(.30,.15,.62),a,bev=.07); box(e,(0,-.20,.08),(.30,.62,.17),a,bev=.08).rotation_euler=(0,0,0); box(e,(0,0,.70),(.34,.19,.13),b,bev=.05); ball(e,(0,-.50,.08),(.30,.26,.18),b); [box(e,(0,0,.34+.15*i),(.315,.165,.05),b,bev=.02) for i in(0,1)]; e.scale=(k,)*3; return e
def boxers(k=1): # white underpants with red hearts
    e=emp(None); w=mat('f7f4ec',.9); r=mat('e0344a',.8); box(e,(0,0,.62),(1.22,.62,.16),r,bev=.05); box(e,(0,0,.38),(1.20,.60,.40),w,bev=.10); [box(e,(g*.33,0,.08),(.56,.60,.42),w,(0,-g*.10,0),bev=.10) for g in(-1,1)]
    for x,z in((-.36,.36),(.10,.42),(.42,.24),(-.18,.08),(.36,-.0)):
        for y in(-1,1): h=emp(e,(x,y*.315,z)); [ball(h,(g*.035,0,.02),(.10,.05,.10),r) for g in(-1,1)]; box(h,(0,0,-.012),(.085,.05,.085),r,(0,PI/4,0),bev=.01)
    e.scale=(k,)*3; return e
def duck(k=1): e=emp(None); y=mat('ffd21f',.35); ball(e,(0,.05,.26),(.52,.66,.46),y); ball(e,(0,-.20,.62),(.40,.40,.40),y); ball(e,(0,-.43,.58),(.20,.22,.09),mat('f2742a',.4)); [ball(e,(g*.12,-.35,.69),(.07,.05,.09),mat('111111',.2)) for g in(-1,1)]; ball(e,(0,.36,.40),(.18,.24,.16),y); e.scale=(k,)*3; return e
class Fly: # thrown things: up, down, one small bounce, then they lie there
    def __init__(s,o,p,q,t0,T,yaw=0,lie=PI/2,spin=2.0,h=3.0): s.o,s.p,s.q,s.t0,s.T,s.yaw,s.fl,s.sp,s.h=o,Vector(p),Vector(q),t0,T,yaw,lie,spin,h
    def at(s,t):
        u=(t-s.t0)/s.T; [setattr(o,'hide_render',u<0) for o in s.o.children_recursive]; v=min(max(u,0),1); L_=s.p.lerp(s.q,v); L_.z+=4*s.h*v*(1-v); w=min(max((u-1)/.28,0),1); L_.z+=4*.28*w*(1-w); s.o.location=L_; r=1-v; s.o.rotation_euler=(r*s.sp*2.2,s.fl+r*s.sp*2*PI,s.yaw+r*3)
def mess(p,t0,only=None): # what comes out of him
    r=np.random.default_rng(8); K=[('e2574c','f7f2e6'),('f0b323','3a5fc4'),('6bbf73','f7f2e6'),('f7f2e6','2b2b33'),('d86fa8','f0b323'),('3a5fc4','e2574c'),('f7f2e6','d3342f'),('7a4fc0','f0b323'),('e8803a','f7f2e6'),('2b2b33','6bbf73')]; o=[]
    for i,(a,b) in enumerate(K+K[:4]): an=i*2.4+.4; R_=r.uniform(2.2,4.3); o.append(Fly(sock(a,b,.95),p,(p[0]+R_*math.cos(an),p[1]+R_*math.sin(an)*.8,.16),t0+.015*i,r.uniform(.80,1.15),r.uniform(0,6),PI/2,r.uniform(1,2),r.uniform(2.2,4.6)))
    o.append(Fly(duck(1.0),p,(p[0]+1.7,p[1]+2.6,.0),t0+.02,1.0,PI-.5,0,2,3.6)); return o
@shot
def lg_sheet(): # to look at the model from all sides
    lift(1.0); drop('Column',-15,-38); lamp((-6,-27,9),700,(1,.9,.78),r=1); lamp((-14,-32,8),300,(.6,.75,1),r=1); A=[Lug(-2.2,-36,PI),Lug(-6.2,-36,PI-.7),Lug(-10.2,-36,PI)]; s_=[sock('e2574c','f7f2e6'),boxers(),duck()]
    for i,o in enumerate(s_): o.location=(-3.0-2.6*i,-32.6,.1); o.rotation_euler=(0,0,PI)
    def up(t): A[0].at(t,arms=((1.6,1.2,.1,.25),(.2,.9,.0,-.2)),tongue=.6); A[1].at(t,open=.9,arms=((.3,1.6,0,.1),)*2,look=(.2,.2),brow=1,bow=(1.4,1.4)); A[2].at(t,tuck=1,lids=1,zip=1); fly(t,[(0,(-6.2,-24.0,4.6),(-6.2,-36,1.9),30,(-6.2,-36,2),1.4)],0)
    return up

LX,LY=-8.0,-35.6; GX,GY=-3.6,-39.2; FB=11.0 # where the two of them dance; the beat on which the music dies
def duet(ex=.9):
    a,b=stage(ex); lamp((-7.5,-28,7),300,(1,.86,.70),r=1); return Lug(LX,LY,PI),Guy(GX,GY,PI-.12),a,b
def copycat(l,t,q,**k): # half a beat late, all noodle
    q=q-.35; s=S1(q/2); c=S1(q/2+.25); h=abs(S1(q/2)); l.at(t,roll=.20*s,z=.10*h,x=LX+.22*s,sq=.10*(1-h)-.04,yaw=PI+.22*c,legs=(.35*max(s,0),.35*max(-s,0)),bow=(.55+.9*max(-s,0),.55+.9*max(s,0)),arms=((1.5+1.1*s,.55,.02+.18*c,.15),(1.5-1.1*s,.55,.02-.18*c,.15)),look=(-.55*ramp(S1(t*.33),.0,.5),.15),open=.10+.16*h,tongue=.4*h,brow=.3,**k)
def onhat(o,g,k=1): # pants on the monster's head
    A=g.a; pb=A.pose.bones['Head']; M=A.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@Matrix.Translation((.10,-.18,8.28))@Matrix.Rotation(.22,4,'Y')@Matrix.Rotation(-.10,4,'X'); o.location=M.translation; o.rotation_euler=M.to_euler(); return M
@shot
def lg_dance():
    l,g,a,b=duet()
    def up(t):
        q=BEAT(t); g.dance(q,'swat'); copycat(l,t,q); c=.55+.45*max(S1(q/2),0); a.data.energy=5200*(1.35-c*.5); b.data.energy=6200*(.6+c*.6)
        fly(t,[(0,(-7.4,-25.0,3.2),(-6.4,-37,3.7),25.5,(LX,LY+.8,2.2),1.8),(LEN,(-6.7,-25.8,2.7),(-6.4,-37,3.7),25.5,(LX,LY+.8,2.2),1.8)],.03)
    return up
def burst(l,t,X): # jump, somersault, bottom first, everything out
    j=min(max((t-X+.62)/.62,0),1); d=max(t-X,0); w=math.exp(-d*6)*S1(d*3.2)*(d>0); sit=ramp(t,X-.22,X); pop=min(d/.10,1)
    l.at(t,x=LX,yaw=PI,z=(4*2.6*j*(1-j))*l.k,pitch=2*PI*sm(j/.92),roll=.10*w,sit=sit,sq=.42*math.exp(-d*9)*(d>0)-.10*4*j*(1-j)+.10*w,open=.25*(1-pop)+(1.02+.62*math.exp(-d*3.2)+.22*w)*pop,arms=((.6+2.0*(1-pop)+.6*math.exp(-d*3)*pop,1.5,.05,.10-.18*pop),)*2,look=(0,.1),brow=1,bow=(.9,.9),lift=(.15*w,-.15*w),tongue=1-pop,eyes=(1+.25*math.exp(-d*4)*pop,)*2)
@shot
def lg_fall():
    l,g,a,b=duet(); X=1.25; M_=mess((LX,LY,1.7),X); S_=sparks((LX,LY,1.6),X,18,v=6); bx=boxers(1.15); f=lamp((LX,LY+1.5,3.5),0,(1,.86,.6),r=.4)
    def up(t):
        q=min(BEAT(t),FB); g.dance(q,'swat')
        if t<X-.62: copycat(l,t,BEAT(t)*1.0+max(t-.15,0)*1.5)
        else: burst(l,t,X)
        [m.at(t) for m in M_]; S_(t); u=min(max((t-X)/.78,0),1); [setattr(o,'hide_render',t<X) for o in bx.children_recursive]; E1=onhat(bx,g); p=Vector((LX,LY,1.8)).lerp(E1.translation,u); p.z+=4*3.0*u*(1-u); bx.location=p; e=E1.to_euler(); bx.rotation_euler=(e.x+(1-u)*9,e.y+(1-u)*4,e.z); f.data.energy=500*math.exp(-max(t-X,0)*7)*(t>X)
        d=max(t-X,0); a.data.energy=5200; b.data.energy=6200-3000*ramp(t,X,X+.5); fly(t,[(0,(-6.6,-25.8,2.7),(-6.4,-37,3.7),25.5,(LX,LY+.6,2),1.6),(X,(-6.6,-25.6,2.8),(-6.4,-37,3.9),25.5,(LX,LY+.6,2),1.6),(LEN,(-6.3,-26.0,3.0),(-6.35,-37,4.0),25.5,(LX,LY+.6,2),1.8)],.02,.12*math.exp(-d*5)*(d>0))
    return up
@shot
def lg_freeze(): # not a sound. only his head moves
    l,g,a,b=duet(.7); a.data.energy=1500; bx=boxers(1.15); lamp((-7.5,-33.5,8.2),170,(1,.70,.45),r=.6); lamp((-.5,-42.5,9),260,(1,.12,.06),r=.7); [m.at(9) for m in mess((LX,LY,1.7),0)]; l.at(0,sit=1,open=1.02,arms=((.7,1.2,0,0),)*2,brow=1)
    def up(t):
        g.dance(FB,'swat'); n=ramp(t,.75,2.55); g.neck(.78*n); g.neck(-.26*ramp(t,2.62,2.76),ax='Y'); onhat(bx,g); b.data.energy=3200-1700*ramp(t,.4,2.6)
        fly(t,[(0,(-5.9,-29.8,5.4),(-3.9,-39,6.3),34,(-3.7,-38.2,7),.7),(LEN,(-5.7,-32.0,6.0),(-3.0,-39,7.0),36,(-3.7,-38.2,7.3),.7)],.012)
    return up
@shot
def lg_zip(): # nothing to see here. just a normal suitcase
    lift(.72); drop('Column',-15,-38); noparts(); drop('BellPedestal',0,-22); l=Lug(LX,LY,PI); lamp((-10.5,-29.5,6),330,(1,.80,.56),r=.8); lamp((-3,-33,8),200,(1,.30,.18),r=.8); k2=lamp((-5.5,-40,9),150,(.45,.62,1),r=.8); [m.at(9) for m in mess((LX,LY,1.7),0)]; X=1.0
    def up(t):
        z=ramp(t,X,X+1.35); c=ramp(t,.55,X+.05); e1=1-ramp(t,X+1.45,X+1.58); e2=1-ramp(t,X+1.62,X+1.75); pk=ramp(t,X+2.28,X+2.40)*(1-ramp(t,X+2.85,X+2.95)); tk=ramp(t,.95,1.30)
        l.at(t,sit=1-ramp(t,1.0,1.3),tuck=tk,atuck=ramp(t,X+1.36,X+1.58),open=1.02*(1-c)+.05*S1(t*3)*(1-c),arms=((.55+1.5*c*(1-z),1.0-.5*c,.02+.12*c,-.06),(.55+1.5*c*(1-z)+.2*S1(t*2.2)*z*(1-z)*4,1.0-.5*c,.02+.12*c,-.06)),look=(.62*(1-ramp(t,X+.1,X+.35))*ramp(t,.05,.3)+(-.55+1.1*z)*ramp(t,X+.1,X+.35)-.5*pk,.35*(1-c)+.1),brow=1,zip=z,sq=.06*math.exp(-max(t-X-.05,0)*7)*S1((t-X)*4)*(t>X)-.07*math.exp(-max(t-X-1.75,0)*8)*(t>X+1.75),eyes=(max(e1,.85*pk),e2),lids=(0,0))
        fly(t,[(0,(-8.9,-26.6,2.6),(LX,LY,1.9),36,(LX,LY+.9,2),1.1),(LEN,(-8.3,-28.4,2.1),(LX,LY,1.7),38,(LX,LY+.9,1.8),1.1)],.015)
    return up
def palm(g,s='R'): A=g.a; b=A.pose.bones['Hand'+s]; return A.matrix_world@b.matrix@b.bone.matrix_local.inverted()@Vector(((1 if s=='L' else -1)*1.42,-.22,1.42))
def pmix(a,b,u): return {k:tuple(a.get(k,(0,0,0))[i]*(1-u)+b.get(k,(0,0,0))[i]*u for i in range(3)) for k in {*a,*b}}
@shot
def lg_pick(): # a bellhop carries bags. that is the whole job
    lift(.70); drop('Column',-15,-38); noparts(); drop('BellPedestal',0,-22); l=Lug(LX,LY,PI); g=Guy(LX,-46,PI); bx=boxers(1.15); lamp((-11,-28.5,7),330,(1,.78,.54),r=.8); lamp((-5,-44,9),420,(1,.13,.07),r=.8); lamp((-3,-31,8),150,(.45,.62,1),r=.8); lamp((-4.2,-34.2,8.6),260,(1,.66,.42),r=.7); [m.at(9) for m in mess((LX,LY,1.7),0)]; H0=Vector((LX,LY,LH+TH+.29)); T0,T1,T2,T3=1.30,1.90,2.30,2.95
    def reach(a): return bellhop.add(bellhop.base(),Spine=(.42,0,0),Chest=(.30,-.10,0),Neck=(-.05,0,0),Head=(-.16,-.10,0),UpperArmL=(a,.03,0),ForearmL=(-.50,0,0),UpperArmR=(.35,-.16,0),ForearmR=(-.5,0,0),ThighL=(-.30,0,0),ThighR=(-.30,0,0),ShinL=(.55,0,0),ShinR=(.55,0,0),FootL=(-.25,0,0),FootR=(-.25,0,0),Jaw=(.18,0,0))
    C_=[]
    for k in range(25): a=-1.5+k*.07; g.pose(reach(a),x=0,y=0); v=palm(g,'L'); C_.append((abs(v.z-H0.z-.04),a,v.x,v.y))
    e_,a0,vx,vy=min(C_); PX,PY=LX-vx,LY-vy; print('REACH',round(e_,3),round(a0,2),round(PX,2),round(PY,2))
    up_=bellhop.add(bellhop.base(),UpperArmL=(-.30,.10,0),ForearmL=(-.95,0,0),Head=(.10,-.15,0),Jaw=(.22,0,0)); W1=lambda t:bellhop.walk((t*1.55+.0)%1)
    def up(t):
        w=min(t/T0,1); y=PY-7.6*(1-w)
        p=W1(min(t,T0)); b=ramp(t,T0-.12,T0+.30); d=ramp(t,T0+.05,T1); u=ramp(t,T2,T3)
        p=pmix(pmix(p,bellhop.base(),b),reach(a0),d); p=pmix(p,up_,u); g.pose(p,x=PX,y=y); g.neck(.05*S1(t*.6)); onhat(bx,g); P=palm(g,'L'); held=ramp(t,T1-.02,T1+.08); H=H0.lerp(P,held); sw=S1((t-T2)*1.0)*.09*ramp(t,T2,T2+.4)
        ex=ramp(t,.62,.72)*(1-ramp(t,1.26,1.34)); al=ramp(t,T1+.04,T1+.12); l.at(t,tuck=1,zip=1,eyes=(max(.9*ex,1.12*al),1.12*al),brow=1,look=(-.6*ex*(1-al)+.35*al*S1(t*.9),.25*al),hang=H,pitch=sw,roll=.06*sw,sq=-.05*math.exp(-max(t-T1,0)*6)*S1((t-T1)*3)*(t>T1))
        fly(t,[(0,(-8.9,-25.6,1.9),(LX+.4,LY,4.2),34,(LX,LY+.9,1.9),1.6),(1.9,(-8.9,-26.0,1.9),(LX+.5,LY,4.2),34,(LX,LY+.9,1.9),1.6),(LEN,(-9.2,-25.6,2.3),(LX+.6,LY,4.7),32,(LX,LY+.9,3.0),1.6)],.02,.05*max([math.exp(-(t-k)*9) for k in(.30,.62,.95,1.27) if t>=k] or [0]))
    return up
def dim(): lights(lambda e:30<e['y']<100 and -8<e['x']<8); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith(('LuggageCart','WetFloor'))]
@shot
def lg_carry():
    dim(); EX[0]=.85; g=Guy(.7,47,PI); l=Lug(0,0,0); bx=boxers(1.15); f=lamp((0,0,0),330,(1,.74,.5),r=.8); off=[(47,.75),(56,1.35),(66,1.95),(78,2.45)]
    def up(t):
        y=46.5+4.6*t; ph=(t*1.15)%1; p=bellhop.add(bellhop.walk(ph),ForearmL=(-1.0,0,0)); p['UpperArmL']=(-.22+.09*S1(ph),-.24,0); g.pose(p,y=y); g.neck(.35*S1(t*.3)); onhat(bx,g); P=palm(g,'L'); s=S1(t*1.15)
        l.at(t,yaw=.12*s,tuck=1,atuck=1-ramp(t,.25,.6),arms=((1.9+.25*S1(t*2.6),.55+.35*S1(t*2.6),.05,.12*S1(t*2.6-.15)),(.9,.75,.02,.05)),zip=1,brow=1,look=(.12*S1(t*.7),.12),hang=P,pitch=.12*s,roll=.08*S1(t*1.15+.2)); zone(lambda q:next((0 for yy,k in off if q.y<yy and t>k),1)); f.location=(-2.4,y-5.0,4.4); f.data.energy=330*(1-.75*ramp(t,2.2,2.9))
        fly(t,[(0,(.6,38.6,3.3),(0,50,4.9),30,(0,46,3.6),1.3),(LEN,(.4,41.6,3.1),(0,62,4.6),32,(0,60,4),1.3)],.03)
    return up
@shot
def lg_end(): # quiet. then one sock comes back
    dim(); EX[0]=.85; k=lamp((-1.5,43,6.5),900,(1,.74,.48),r=.6); S0=.95; s1=Fly(sock('e2574c','f7f2e6',1.0),(.2,70,5.0),(-.25,46.6,.16),S0,.78,2.2,PI/2,2.5,1.6); lamp((0,72,8),700,(.4,.55,1),r=1)
    def up(t):
        zone(lambda q:.012); k.data.energy=900; s1.at(t); fly(t,[(0,(-.7,40.2,2.7),(0,60,3.4),32,(0,50,2),1.4),(1.6,(-.6,40.5,2.5),(0,60,2.9),33,(-.2,46.6,.3),1.4),(LEN,(-.4,42.0,2.0),(-.2,52,1.2),38,(-.2,46.6,.3),1.4)],.02,.03*math.exp(-max(t-S0-.78,0)*8)*(t>S0+.78))
    return up
@shot
def gary_hotel(): # Gary next to the Bellhop
    exec(compile(open(HERE+'/gary_model.py').read(),'gary','exec'),globals()); lift(1.15); drop('Column',-15,-38); lamp((-6,-27,9),900,(1,.93,.84),r=1); lamp((-13,-30,8),420,(1,.88,.74),r=1); lamp((0,-30,8),420,(.85,.9,1),r=1); g=Guy(-3.6,-38.5,PI-.1); G=Gary((-8.3,-36.8,0),(0,0,PI+.12),arms=((-1.9,.5,.5),(.5,.9,-.5)),legs=((0,0,0),(0,.0,0)),head=(0,.15,-.2),tilt=(0,.13,0))
    def up(t): g.dance(BEAT(t),'swat'); fly(t,[(0,(-6.3,-24.6,3.6),(-6.7,-37,3.9),23.5,(-6.2,-36.8,2),6)],0)
    return up
