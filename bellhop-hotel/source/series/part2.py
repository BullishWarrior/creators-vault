# Part 2, staged for the sharper look. Runs inside series.py. Times are seconds into the shot.
def WT(i,k): # when word k of line i is said
    a=next(x for j,x,_ in E['lines'] if j==i); return a+shots.LINES[i]['words'][k][1]
def spec(*a,**k): o=lamp(*a,**k); SPEC.append(o); return o
def candle(x,y,s=1.0):
    z=ztop(x,y); cyl(None,(x,y,z+.42*s),.17*s,.84*s,mat('f3e6c4',.5),bev=.04); cyl(None,(x,y,z+.05),.42*s,.1,mat('d9a63a',.3,0,.9)); f=ball(None,(x,y,z+1.02*s),(.15*s,.15*s,.38*s),mat('ffb347',.4,14)); l=lamp((x,y,z+1.25*s),95,(1,.55,.22),r=.12)
    def up(t,on=1): k=1+.10*S1(t*3.1)+.07*S1(t*7.3)+.05*S1(t*11.7); f.scale=(1-.1*S1(t*5.1),1,(k+.1*S1(t*2.3))*max(on,.001)); f.rotation_euler=(.10*S1(t*1.7),.12*S1(t*1.3+.2),0); f.hide_render=on<.05; l.data.energy=95*k*on
    return up
def gent(**k):
    r,u,h,H=person('gent','dfa57c','2b3350','1d2133','14090f',**k); box(u,(0,-.02,1.2),(.7,1.0,1.55),mat('f3ead9'),bev=.05); [cyl(u,(g*.14,-.56,1.72),.02,.3,mat('9c1230'),(0,PI/2,0),.15) for g in(-1,1)]; hair(h,mat('2c1a10',.6),.44,-.35,.05,[]); cyl(h,(0,.03,.62),.98,.09,mat('1a1c26')); cyl(h,(0,.03,1.0),.62,.75,mat('1a1c26')); cyl(h,(0,.03,.76),.635,.16,mat('9c1230')); return r,H
def lady(**k):
    r,u,h,H=person('lady','e8b088','7a3d8c','5c2c6b','2b1130',**k); box(r,(0,0,1.1),(2.5,1.7,1.95),mat('7a3d8c'),bev=.14,top=(.78,.62)); hair(h,mat('7a2f16',.55),.42,-.75,-.55,[(-.3,.56,.4,.24,.4),(.3,.56,.4,.24,-.4)]); cyl(h,(0,.03,.66),1.05,.08,mat('c23f58')); ball(h,(0,.03,.76),(1.3,1.3,.6),mat('c23f58')); return r,H
def boy(**k):
    r,u,h,H=person('boy','e8b088','c9d6d2','6b4a36','3b2415',**k); hair(h,mat('5a2d14',.6),.36,-.5,.02,[(-.2,.55,.4,.2,.3),(.2,.55,.36,.18,.4)]); obj(lathe(.74,.5,.2),mat('6b4a36'),h,(0,.02,.66)); box(u,(0,-.52,1.0),(.3,.06,1.6),mat('6b4a36'),bev=.03); return r,H
def meeting(guyat=None,mood='n',ex=.75):
    lobby(ex); lamp((-3,-42,8),620,(1,.82,.62),r=1.5); A=dict(milo=Act('milo',-7.2,-30.6,.25,mood),mom=Act('mom',-.8,-30.4,-.2,mood,arms=((.1,.1),(1.1,-.4))),theo=Act('theo',-10.4,-30.8,.3,mood),dad=Act('dad',2.8,-30.0,-.3,mood),poppy=Act('poppy',-4.2,-37.0,PI,mood,arms=((.1,.1),(1.0,-.05)),head=(-.2,0,0)))
    A['g']=Guy(*guyat,0) if guyat else None; return A
FAM=('milo','mom','theo','dad')
# ---------------- shots
@shot
def p2_hook():
    A=meeting((-4.6,-16.5),ex=.72); drop('BellPedestal',0,-22); lamp((-9,-11,11),150,(.55,.68,1),r=1); spec((-1,-9,11),130,(1,.72,.42),r=1.2)
    def up(t):
        for n in FAM: A[n].at(t,head=(.12,0,{'milo':.1,'mom':-.3,'theo':.35,'dad':-.5}[n]))
        A['poppy'].at(t,mood='s',head=(-.2,.05*S1(t*.6),.12*S1(t*.4)),arms=((.5+.9*ramp(t,.4,.9)-.5*ramp(t,2.2,2.8),.3),(1.0,-.05))); g=A['g']; g.pose(bellhop.idle(t*.12+.1)); g.neck(.16*ramp(t,1.6,3.0),ax='Y'); g.neck(-1.75*ramp(t,3.7,5.2))
        fly(t,[(0,(-4.2,-31.6,3.5),(-4.2,-37,3.25),34,(-4.2,-37,3.0),.45),(1.0,(-4.3,-30.6,3.6),(-4.2,-37,3.2),34,(-4.2,-37,3.0),.45),(3.9,(-9.6,-8.4,7.4),(-3.6,-22,5.6),25,(-4.6,-16.8,8.0),.55),(5.9,(-9.9,-9.6,7.8),(-4.0,-19,6.9),30,(-4.6,-16.8,8.0),.5)],.04)
    return up
@shot
def p2_dream():
    A=meeting(); [A[n].hide(True) for n in('theo','dad')]; lamp((-4,-30,9),150,(1,.85,.7),r=1); lamp((-8.5,-41,6),110,(.5,.68,1),r=.8); a,b,c=WT('10_2',4),WT('10_2',7),WT('10_2',10)
    def up(t):
        no=S1((t-.3)*1.5)*ramp(t,.35,.6)*(1-ramp(t,1.5,1.8)); u=obk(t,a-.15,a+.25)*(1-ramp(t,b+.55,b+.95)); d=ramp(t,c-.1,c+.15); w=S1((t-c)*1.6)
        A['poppy'].at(t,mood='s',head=(-.16,.10*w*d,.42*no),arms=((.3+2.45*u+.9*d*max(w,0),.5+.3*u),(1.0+1.35*u+.6*d*max(-w,0),-.05+.5*u)),z=.10*d*abs(w),twist=.18*w*d,roll=.05*w*d,gz=3 if a<t<b+.4 else None)
        A['milo'].at(t,x=-6.35,y=-32.9,yaw=.45,head=(.1,0,0)); A['mom'].at(t,x=-1.75,y=-33.1,yaw=-.45,head=(.18,0,0))
        fly(t,[(0,(-4.0,-28.2,4.3),(-4.15,-37,3.0),39,(-4.2,-37,3.0),.28),(4.6,(-4.1,-30.6,3.7),(-4.15,-37,3.0),41,(-4.2,-37,3.0),.28)],.03)
    return up
@shot
def p2_good():
    A=meeting(); a=A['theo']; [A[n].hide(True) for n in('poppy','dad','milo')]; lamp((-14,-37,6),90,(1,.75,.5),r=.8); lamp((-6.5,-27.5,8),130,(.5,.68,1),r=.8); k=WT('15_0',5)
    def up(t):
        u=obk(t,k-.35,k+.05); a.at(t,head=(-.02,.13*u,.12),arms=((.25+.95*u,.35+.6*u),(.25+.95*u,.35+.6*u)),z=.05*u,tilt=.05*u,gz=0 if t<k+.5 else 2); A['mom'].at(t,x=-7.6,y=-30.0,yaw=.15,head=(.1,0,-.15-.75*ramp(t,.9,1.3)),gz=1,arms=((.2+1.0*ramp(t,1.3,1.7),.1),(1.1,-.4)))
        fly(t,[(0,(-9.3,-38.4,4.1),(-9.5,-30.8,3.85),40,(-10.4,-31,4),.32),(2.2,(-9.5,-37.2,4.1),(-9.8,-30.8,3.9),40,(-10.4,-31,4),.32)],.03)
    return up
@shot
def p2_wearing():
    A=meeting((-1.7,-3)); m=A['milo']; [A[n].hide(True) for n in('poppy','dad','mom','theo')]; lamp((-10.5,-36,6),95,(1,.78,.55),r=.8); lamp((-3.8,-27,8),130,(.5,.68,1),r=.8); spec((-3,-13,12),230,(1,.55,.32),r=.8)
    def up(t):
        m.at(t,mood='s',head=(.10,0,.22),lean=.06+.05*ramp(t,.6,1.6),arms=((.2+.5*ramp(t,.7,1.1),.2),(.2+.4*ramp(t,.9,1.3),.2)),gz=4 if .8<t<2.0 else 0); u=min(t/2.9,1); A['g'].pose(bellhop.walk(t*.8),y=-3-10.5*u,x=-1.7-.5*u)
        fly(t,[(0,(-7.0,-37.6,3.7),(-6.6,-30.6,4.15),36,(-7.2,-31,4),1.1),(2.7,(-7.2,-36.6,3.5),(-6.5,-30.6,4.25),36,(-7.2,-31,4),1.3)],.025)
    return up
@shot
def p2_red():
    A=meeting(); p=A['poppy']; [A[n].hide(True) for n in FAM]; lamp((-4,-30,8),150,(1,.85,.7),r=1); lamp((-8,-40.5,6),120,(.5,.68,1),r=.8); red=lamp((-3,-30.5,2.0),0,(1,.12,.06),r=.6); a,b=WT('10_3',3),WT('10_3',5)
    def up(t):
        u=ramp(t,a-.1,b+.35); p.at(t,mood='s' if t<a+.1 else 't',head=(-.10-.26*ramp(t,a,b),0,0),arms=((.05+1.65*obk(t,b-.30,b+.05),-.08),(1.0,-.05)),sway=1-.85*u,shiver=u,gz=3 if t>a else 0,z=0); red.data.energy=90*u; power(1-.35*u); red.data.energy=90*u
        d=8.2-5.0*u-.35*ramp(t,b+.3,LEN); fly(t,[(0,(-4.0,-37+d,3.0),(-4.2,-37,2.95),7.35*d,(-4.2,-37.4,3.0),.5)],.02) # the background rushes away while she stays the same size
    return up
@shot
def p2_behind():
    A=meeting((-4.0,-25.6),'t'); A['poppy'].hide(True); k=spec((-6.2,-32.0,11.5),230,(1,.72,.45),r=.7); lamp((-4,-20,9),260,(1,.25,.16),r=1.2); a=WT('09_1',2)
    def up(t):
        A['milo'].at(t,sway=.25,shiver=1,head=(-.04,0,-.55+.2*ramp(t,.1,.6)),gz=2,arms=((.3,.2),(.5,.0))); A['mom'].at(t,sway=.35,shiver=.8,head=(0,0,.30),gz=1,arms=((.55,.9),(.9,.6)))
        A['theo'].at(t,x=-10.9,sway=.25,shiver=1,head=(0,0,-.5),gz=2); A['dad'].at(t,x=3.0,sway=.25,shiver=.8,head=(0,0,.45),gz=1); g=A['g']; u=ramp(t,a,a+1.9); p=bellhop.idle(.3+t*.05); bellhop.add(p,Spine=(.34*u,0,0),Chest=(.24*u,0,0),Head=(-.42*u,0,0),UpperArmL=(-.75*u,.25*u,0),UpperArmR=(-.75*u,-.25*u,0),ForearmL=(-.5*u,0,0),ForearmR=(-.5*u,0,0),Jaw=(.10*u,0,0)); g.pose(p); g.neck(.62*ramp(t,1.1,2.3)-1.05*ramp(t,3.5,4.6),ax='Y')
        f=flick(t,(0,.55)); power(f); glow(f)
        fly(t,[(0,(-4.6,-44,3.4),(-3.9,-30,4.0),31,(-4,-31,4),.32),(1.0,(-4.5,-43.2,3.4),(-3.9,-28,4.7),31,(-4,-31,4),.32),(1.9,(-4.4,-42.2,3.3),(-3.95,-27,5.4),31,(-4,-26.4,8),.4),(5.3,(-4.2,-39.2,3.2),(-4.0,-27,6.1),31,(-4,-27.4,7.6),.45)],.03)
    return up
@shot
def p2_locked():
    lobby(1.1); d=Act('dad',-27.35,-9.0,B,'s'); lamp((-23.5,-14.5,7),520,(1,.80,.6),r=1); lamp((-25,-3.5,7),170,(.5,.68,1),r=.8); spec((-22,-10,10),110,(1,.75,.5)); dr=[o for o in bpy.data.objects if o.name=='Door_056'][0]; r0=dr.rotation_euler.z; a,b=WT('16_0',2),WT('16_0',6)
    def up(t):
        q=(1-ramp(t,a-.1,a+.15)*(1-ramp(t,b-.15,b))); s=S1(t*4.3)*q; bang=ramp(t,b-.12,b+.02)*(1-ramp(t,b+.25,b+.6)); d.at(t,arms=((1.5+.14*s+.7*bang,-.1),(1.5+.14*s+.7*bang,-.1)),lean=-.10+.15*s+.12*bang,head=(0,0,.95*ramp(t,a-.1,a+.25)*(1-ramp(t,b-.2,b))),yaw=B+.10+.42*ramp(t,a-.1,a+.3)*(1-ramp(t,b-.25,b)),sq=.03*s,mood='s' if t<b else 't')
        dr.rotation_euler.z=r0+.014*S1(t*8.6)*q+.012*bang*S1(t*13); fly(t,[(0,(-22.9,-18.0,4.6),(-27.8,-9.2,4.4),34,(-27,-9.3,4.6),.45),(LEN,(-24.0,-15.6,4.5),(-27.6,-9.2,4.6),34,(-27,-9.3,4.6),.45)],.04,.025*q+.06*bang)
    return up
def witch(ex=.72,a=-29.2,b=-25.3):
    lobby(ex); v=Act('vesper',-24.2,-27,W_,arms=((1.15,-.2),(.9,-.45))); c1=candle(-21.1,a); c2=candle(-21.5,b,.8); lamp((-26.6,-23.6,8.5),150,(.42,.60,1),r=.7); lamp((-19.5,-27.5,7.5),90,(1,.72,.45),r=.8)
    def c(t,on=1): c1(t,on); c2(t+3.3,on)
    return v,c
@shot
def p2_vesper():
    v,c=witch(); a=WT('11_1',5); k=WT('11_1',7)
    def up(t): power(.7); glow(.8); c(t); v.at(t,head=(.10,.05,.18-.22*ramp(t,a-.2,a+.4)),lean=.06+.10*ramp(t,.5,3),gz=1 if t<a-.2 else 0,arms=((1.15+.55*ramp(t,k-.1,k+.3),-.2),(.9,-.45))); fly(t,[(0,(-14.4,-30.6,5.6),(-24.0,-27.5,4.75),41,(-23.5,-27,5.2),.40),(5.2,(-16.4,-29.6,5.4),(-24.0,-27.4,4.9),43,(-23.5,-27,5.2),.40)],.03)
    return up
@shot
def p2_story():
    v,c=witch(a=-28.7); a=WT('11_2',15); b=WT('11_2',21)
    def up(t):
        power(.55); glow(.7); c(t); x=t>b-.35
        if not x: v.at(t,head=(.08,.10*ramp(t,a,a+.5),-.10),lean=.12,arms=((1.15+.75*ramp(t,a-.1,a+.3),-.2),(.9,-.45)))
        else: v.at(t,mood='t',head=(.17,.16*ramp(t,b-.3,b+.4),.02),lean=.16+.14*ramp(t,b-.3,b+.7),sway=.4)
        if t<3: fly(t,[(0,(-15.6,-26.0,6.6),(-24.0,-27,4.75),40,(-23.5,-27,5.2),.40),(3,(-16.4,-26.2,6.5),(-24.0,-27,4.8),40,(-23.5,-27,5.2),.40)],.03)
        elif not x: fly(t,[(6,(-16.4,-28.6,6.2),(-24.0,-27.1,4.8),42,(-23.5,-27,5.2),.40),(8.2,(-17.2,-28.4,6.1),(-24.0,-27.1,4.85),42,(-23.5,-27,5.2),.40)],.03)
        else: fly(t,[(b-.4,(-18.6,-27.5,4.7),(-24,-27.05,5.15),42,(-23.1,-27,5.3),.45),(LEN,(-19.7,-27.3,4.7),(-23.8,-27.0,5.25),42,(-22.9,-27,5.3),.45)],.015)
    return up
@shot
def p2_past(): # the good old days
    lobby(1.05); lamp((-8,-39,11),420,(1,.80,.52),r=1.4); spec((-13,-38,9),220,(1,.86,.6),r=1.0); g=Guy(-11,-44.6,PI); drop('BellPedestal',0,-22); P=[Act('gent',-14.6,-37.2,.15),Act('lady',-7.6,-37.4,-.25),Act('boy',-12.2,-36.0,.05)]; bags((-16.6,-39.6,(1.7,.6,1.25),'8c4a2a',.3),(-5.4,-39.8,(1.4,.55,1.05),'3f62c4',-.2),(-6.6,-40.6,(1.2,.5,.9),'c79a5c',.3))
    def up(t):
        g.dance(2*t+1,'swat')
        for i,p in enumerate(P): c=S1(t*2+.12*i); p.at(t,arms=((1.45+.05*c,-.55-.22*c),(1.45+.05*c,-.55-.22*c)),z=.08*abs(S1(t+.1*i)),head=(-.12,.05*S1(t+.2*i),0),yaw=p.B['yaw']+PI*0)
        fly(t,[(0,(-7.0,-29.6,4.6),(-11.4,-45,4.6),31,(-11,-44.4,5),.35),(3,(-10.2,-28.8,4.4),(-11.0,-45,4.7),33,(-11,-44.4,5),.35)],.03)
    return up
@shot
def p2_hungry():
    hall(.75); g=Guy(0,56,0); rl=[lamp((0,64,9),1100,(1,.32,.18),r=1.0),spec((-3.2,47,3.2),190,(1,.55,.3),r=.5)]
    def up(t):
        power(.22); glow(.35); rl[0].data.energy=1100; rl[1].data.energy=190; u=ramp(t,.15,1.1); p=bellhop.add(bellhop.idle(.1+t*.1),Spine=(.42-.22*u,0,0),Chest=(.38-.2*u,0,0),Neck=(.35-.3*u,0,0),Head=(.45-.62*u+.03*S1(t*8)*u,.06*S1(t*5),0),Jaw=(.62*ramp(t,.7,1.5),0,0),UpperArmL=(-.35*u,.3*u,0),UpperArmR=(-.35*u,-.3*u,0)); g.pose(p); fly(t,[(0,(.6,43.5,3.0),(0,56,5.8),33,(0,55,7),.5),(2,(.3,45.8,3.1),(0,56,6.4),33,(0,55,7),.5)],.03)
    return up
@shot
def p2_always(): # only his shadow, dancing on the wallpaper
    lobby(1.0); g=Guy(-4.7,-43.2,0); [drop(n,-5,-44,7) for n in('Armchair','Sofa','Plant','CoffeeTable','SideTable','TableLamp','FloorLamp','BellPedestal')]; L_=spec((-6.0,-32.0,1.6),9000,(1,.60,.28),r=.04)
    for o in g.kids: o.visible_camera=False; o.visible_glossy=False
    def up(t): power(.03); L_.data.energy=9000; glow(.15); g.dance(2*t,'swat'); fly(t,[(0,(-2.4,-30.0,4.6),(-4.0,-49,6.2),32,None,.35),(2,(-2.9,-31.6,4.6),(-4.0,-49,6.4),32,None,.35)],.04)
    return up
@shot
def p2_ifhe():
    lobby(.8); f=family('s',True); lamp((-20.5,-27.5,7),420,(1,.72,.48),r=1); lamp((-10.5,-33.5,7),150,(.5,.68,1),r=.8); k=WT('12_2',4)
    def up(t):
        f[2].at(t,mood='s' if t<k else 't',head=(-.12,.05,.05),lean=.05+.10*ramp(t,.2,1.0),arms=((.3,.2),(.3,.2)),gz=0); f[4].at(t,x=-12.9,y=-32.3,head=(-.05,0,.25+.3*ramp(t,1.2,1.6)),gz=2); f[1].at(t,x=-13.2,y=-28.4,head=(0,0,-.35),gz=1); f[0].at(t); f[3].at(t)
        fly(t,[(0,(-20.2,-31.6,5.9),(-15,-30.5,3.75),38,(-15.4,-30.4,4),.35),(2.4,(-19.3,-31.4,5.7),(-15,-30.5,3.85),40,(-15.4,-30.4,4),.35)],.03)
    return up
@shot
def p2_dinner():
    v,c=witch(.75,-28.05,-26.2); d=WT('11_3',3); s=WT('11_3',11); under=lamp((-20.6,-27,3.4),45,(1,.42,.16),r=.4)
    def up(t):
        off=1-ramp(t,s+.12,s+.26); power((.45-.15*ramp(t,d,d+.6))*(.35+.65*off)); glow(.6*off+.05); c(t,off); under.data.energy=45*off+3; v.at(t,mood='n' if t<d-.1 else 't',head=(.14,.18*ramp(t,.2,1)-.32*ramp(t,d+1,d+1.8),0),lean=.12+.16*ramp(t,d-.3,d+.5),arms=((1.0,-.2),(1.5+.5*ramp(t,d+1.0,d+1.4),-.3)),blink=1)
        fly(t,[(0,(-16.4,-27.5,5.9),(-24.0,-27,4.8),39,(-23.3,-27,5.3),.42),(4.9,(-17.8,-27.2,5.5),(-23.9,-27,4.95),39,(-23.0,-27,5.3),.42)],.03)
    return up
BELL=[(0,1,1),(.42,1,1),(.12,1,1),(1.58,.62,.34),(1.70,1,1)] # how high each piece sits in the finished bell, its width and height
def pieces():
    ns=sorted(n.name for n in bpy.data.meshes if n.name.startswith('Part') and n.name[4:5].isdigit())[:5]; return ns
@shot
def p2_pieces():
    lobby(.65); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('Part') and o.name[4:5].isdigit()]; P=[prop(n,0,0,0,0,1.5) for n in pieces()]; key=spec((2.2,-28,9),620,(1,.80,.5),r=.8); lamp((-4,-17,7),330,(.45,.62,1),r=.8); core=lamp((0,-22,5.0),0,(1,.72,.30),r=.35); w=lambda k:WT('11_4',k); a0,tg,rg,el=.45,w(9),w(10),w(13); RG=ring(None,(0,-22,4.2),1,.035,mat('ffcf6a',.4,9)); bpy.context.view_layer.update(); z0=max(ztop(.9,-22,6),3.2)
    def up(t):
        for i,o in enumerate(P):
            a=i*2*PI/5+t*.55+1.2*ramp(t,tg-.5,tg+.3); u=obk(t,a0+i*.20,a0+i*.20+.38); j=ramp(t,tg-.05+i*.07,tg+.28+i*.07); R0=2.05*(1-j); o.location=(R0*math.cos(a),-22+R0*math.sin(a),(4.35+.18*S1(t*.4+i*.2))*(1-j)+(z0+.02)*j+.9*math.sin(PI*j)); o.rotation_euler=(.25*(1-j),0,(t*1.2+i)*(1-j)); s=max(u,.001)*(1.15+.10*j); oz,rs,hs=BELL[i]; o.location.z+=oz*1.25*j; o.scale=(s*(1+(rs-1)*j),s*(1+(rs-1)*j),s*(1+(hs-1)*j))
        q=ramp(t,tg+.2,tg+.6); d=t-rg; core.data.energy=260*q*(1+.8*math.exp(-max(d,0)*3)*(d>0)); RG.hide_render=not 0<d<.7; k=1+max(d,0)*11; RG.scale=(k,k,1); power(.6); core.data.energy=260*q*(1+1.6*math.exp(-max(d,0)*3)*(d>0)); glow(.6)
        th=-.45+.22*t; r1=11.2-1.5*ramp(t,0,tg); fly(t,[(0,(r1*math.sin(th),-22-r1*math.cos(th),8.2-.8*ramp(t,tg-.6,tg+.6)),(0,-22,4.4),36+5*ramp(t,tg-.6,tg+.8),(0,-22.6,4.4),.35)],.03,.07*math.exp(-max(d,0)*4)*(d>0))
    return up
def hall(ex=.75): [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('LuggageCart')]; lights(lambda e:30<e['y']<80 and -8<e['x']<8); lamp((0,48,11),360,(1,.7,.42),r=.8); EX[0]=ex
def spot(p,to,e,c=(1,.95,.8),size=.9): l=bpy.data.lights.new('sp','SPOT'); l.energy=e; l.color=c; l.spot_size=size; l.spot_blend=.5; l.shadow_soft_size=.12; o=bpy.data.objects.new('sp',l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler(); return o
@shot
def p2_theo():
    hall(.85); a=Act('theo',.7,50,0); m=Act('milo',-2.1,53,0,'s'); torch(a.H[0],1); so=spot((0,0,0),(0,-1,0),2600); lamp((0,66,8),260,(.45,.62,1),r=1); f=lamp((0,0,0),75,(1,.85,.65),r=.8); P=[prop(n,0,0,0,0,.52) for n in pieces()[1:3]]; k=WT('12_3',7)
    for o,(x,z) in zip(P,((-.30,.0),(.25,.05))): o.parent=m.H[1]; o.location=(x,-.55,z); o.scale=(.62,)*3
    def up(t):
        y=54-2.3*t; w=S1(t*.33); a.walk(t,y=y,arms=((1.32+.06*S1(t*1.5),.05+.25*w),(.4*S1(t*1.5)+.7*ramp(t,k,k+.4),.12)),head=(-.02,.06*S1(t*.5),.35*w+.55*ramp(t,k,k+.4)),gz=2 if t>k else None); m.walk(t+.2,y=y+2.6,arms=((.3*S1(t*1.5),.1),(1.25,-.25)),head=(.12*ramp(t,.4,.9)*(1-ramp(t,2.2,2.6)),0,.35*S1(t*.3)-.2),mood='n' if t<k else 's',gz=4 if .5<t<2.2 else None)
        bpy.context.view_layer.update(); h=a.H[0].matrix_world.translation; so.location=(h.x,h.y-.9,h.z+.1); d=Vector((1.6*w,-9,-1.6+.5*S1(t*.7))); so.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); f.location=(.6,y-6,5.2); fly(t,[(0,(.5+.25*w,y-11.4+1.9*ramp(t,0,4.4),3.6),(-.55,y+.6,3.75),36,(.2,y,4),.40)],.05)
    return up
@shot
def p2_selfie():
    hall(.85); a=Act('theo',1.15,44.5,0); g=Guy(-2.0,55.5,0); spec((.4,39.6,6.0),85,(.85,.92,1),r=.5); lamp((0,64,9),260,(1,.35,.22),r=1); SPEC.append(lamp((-3,50,10),90,(1,.72,.42)))
    def up(t):
        b=BEAT(t); s=(.10*S1(t*.7),0,.08*S1(t*.9+.2)); u=t/LEN; a.at(t,arms=((1.22,-.18),(2.2+.4*max(S1(b/2),0),.5)),head=(-.05,.13*S1(t*.7),.08),z=.05*abs(S1(b/2)),gz=0 if t%1.9<1.5 else 1,mood='n'); g.dance(b,'mix',y=55.5-3.4*u); p=(.35+s[0],39.7,4.75+s[2]); fly(t,[(0,p,(-.30+s[0]*.4,44.5,4.25),21,(1.0,44.2,4.2),1.4)],.03)
    return up
@shot
def p2_run():
    lights(lambda e:-4<e['y']<62 and -8<e['x']<8); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith(('LuggageCart','WetFloor'))]; EX[0]=.9; m=Act('milo',0,8,PI,'t'); f=lamp((0,0,0),150,(1,.78,.55),r=.8); r=lamp((0,0,0),180,(1,.22,.12),r=.8); sp=[0]; k=WT('13_0',6)
    def up(t):
        y=7+31*(t/LEN)**.92; m.run(t,3.1,1.0,x=.25*S1(t*.7),y=y,lean=.20,mood='t',head=(-.16,.05*S1(t*3.1),0),arms=((2.7+.35*S1(t*3.1),.5),(2.7-.35*S1(t*3.1),.5)) if t>k-.2 else None or ((-1.0*S1(t*3.1),.15),(1.0*S1(t*3.1),.15)),face='milo.scream' if t>k+.05 else None); f.location=(1.2,y+5,6.4); r.location=(0,y-6,6); d=8.0-3.6*ramp(t,0,LEN); fly(t,[(0,(.5+.2*S1(t*1.3),y+d,3.1),(0,y,3.75),29,(0,y+.6,4),.6)],.03,.03)
    return up
@shot
def p2_kind():
    hall(.85); a=Act('theo',2.35,44.6,PI+.2,arms=((.1,.1),(1.5,-.1))); g=Guy(-.7,52.5,0); L_=spec((-.6,48.0,13.0),420,(1,.80,.5),r=.5); lamp((0,64,9),300,(1,.35,.22),r=1); lamp((4.2,41.5,7),50,(.5,.68,1),r=.7)
    def up(t):
        b=BEAT(t); power(.7); L_.data.energy=420; a.at(t,head=(0,.14*S1(b/2),1.10*ramp(t,.1,.45)*(1-ramp(t,1.7,2.1))),z=.10*abs(S1(b/2)),roll=.03*S1(b/4),arms=((.35+.35*max(S1(b/2),0),.2),(1.5,-.1)),gz=0); g.dance(b,'mix',y=52.5-1.2*t/LEN); fly(t,[(0,(3.6,37.4,4.6),(.3,52,4.9),31,(0,51,6),.45),(LEN,(-.6,37.9,4.0),(.1,52,5.2),32,(0,51,6),.5)],.03)
    return up
@shot
def p2_face(): # the music dies and so does the smile
    lights(lambda e:20<e['y']<62 and -8<e['x']<8); EX[0]=.95; a=Act('theo',1.6,44.6,PI); k=spec((-.6,49.8,7.4),170,(1,.80,.55),r=.7); r=lamp((3.8,41.2,6.5),130,(1,.25,.14),r=.6); lamp((-3,41.5,6),70,(.45,.62,1),r=.7)
    def up(t):
        u=ramp(t,.55,1.25); md='n' if t<.34 else 's' if t<.75 else 't'; a.at(t,mood=md,head=(.02-.34*u,.10*S1(t*1+.1)*(1-ramp(t,.05,.3)),0),z=.05*abs(S1(t))*(1-ramp(t,.0,.25)),arms=((.4,.2),(1.5-.9*ramp(t,.7,1.3),-.1)),sway=1-.8*ramp(t,.2,.5),shiver=u,gz=0 if t<.6 else 3,shut=.26<t<.36); k.data.energy=170*(1-.72*u); power(1-.5*u); k.data.energy=170*(1-.72*u); glow(1-.4*u); fly(t,[(.2,(1.2,50.2,3.7),(1.6,44.6,4.0),40,(1.6,45.3,4.1),.45),(1.7,(1.35,48.9,3.4),(1.6,44.6,4.15),40,(1.6,45.3,4.1),.45)],.02)
    return up
@shot
def p2_stop():
    hall(.8); g=Guy(0,53,0); sp=spec((1.8,46.5,4.2),105,(1,.60,.35),r=.5); r=lamp((0,62,7),0,(1,.16,.08),r=.8); b0=round(BEAT(0)*24)/24
    def up(t):
        if t<.10: g.dance(b0,'mix')
        else: u=ramp(t,.75,1.5); g.pose(bellhop.add(bellhop.idle(.1),Jaw=(.62*u,0,0),Head=(-.10*u+.04*S1(t*9)*u,0,0),UpperArmL=(-.3*u,.35*u,0),UpperArmR=(-.3*u,-.35*u,0),Spine=(.12*u,0,0)))
        g.neck(.62*(1-ramp(t,.55,.68)),ax='Y'); n=[.55,.85,1.15,1.45]
        def on(y): return 1 if t<n[0 if y>80 else 1 if y>50 else 2 if y>40 else 3] else 0
        for o,b,v,L in fixtures(): b.default_value=v*max(on(o.location.y),.01)
        for o in bpy.data.objects:
            if o.type=='LIGHT' and o.name in ROOML: POW.setdefault(o.name,o.data.energy); o.data.energy=POW[o.name]*on(o.location.y)
        dk=ramp(t,.5,1.5); r.data.energy=420*dk; sp.data.energy=105*(1-.45*dk); fly(t,[(0,(.4,42.0,3.7),(0,53,6.2),33,(0,52,8),.6),(LEN,(.1,43.9,3.3),(0,53,6.9),36,(0,52,8),.6)],.03,.02*dk)
    return up
@shot
def p2_eat():
    hall(.8); g=Guy(0,53,0); sp=spec((0,43.4,2.6),170,(1,.45,.25),r=.4); r=lamp((0,62,7),420,(1,.16,.08),r=.8)
    def up(t):
        power(0); glow(.02); r.data.energy=420; u=min(t/.72,1)**1.35; c=sm((t-.42)/.28); A_=bellhop.chase(t*2.5); C_=bellhop.catch(.3); p={k:tuple(x+(y-x)*c for x,y in zip(A_.get(k,(0,0,0)),C_.get(k,(0,0,0)))) for k in set(A_)|set(C_)}; p['Jaw']=(.45+.45*c,0,0); [p.__setitem__(k,A_[k]) for k in A_ if 'Arm' in k or 'Hand' in k]; bellhop.add(p,UpperArmL=(0,0,.12+.55*c),UpperArmR=(0,0,-.12-.55*c)); r.data.energy=700; g.pose(p,y=53-8.0*u); sp.data.energy=170+200*c; fly(t,[(0,(.1,41.6,3.9),(0,53,6.0),25,(0,45.5,7),1.2),(.72,(0,41.2,3.7),(0,46.5,6.8),22,(0,45.5,7),1.2)],.02,.04+.05*c)
    return up
@shot
def p2_vote():
    lights(lambda e:58<e['y']<100 and -8<e['x']<8); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('LuggageCart')]; EX[0]=1.0; c=emp(None,(-.75,41.2,.62),(0,.42,.55)); box(c,(0,0,0),(1.5,.7,1.02),mat('1f2127',.4),bev=.1); cyl(c,(-.1,-.5,0),.36,.4,mat('3a3d46',.3),(PI/2,0,0)); cyl(c,(-.1,-.72,0),.25,.03,mat('5fb4ff',.1,.8),(PI/2,0,0)); box(c,(.35,0,.6),(.5,.4,.25),mat('3a3d46',.4),bev=.05); ring(None,(.75,41.0,.08),.62,.045,mat('1a1a1e'),(0,0,.4),(1.2,.8,1))
    ht=emp(None,(1.35,42.6,.36),(.42,.30,.7)); rd=mat('c93b34'); obj(lathe(.76,.85,.34),rd,ht); ring(ht,(0,0,-.32),.72,.13,mat('a32a25')); ball(ht,(0,0,.5),(.36,.36,.34),mat('f3ead9',.95)) # Theo's hat is all that is left
    L_=lamp((-.3,40.1,1.5),14,(1,.08,.05),r=.1); lamp((-1.5,38.6,4),50,(1,.75,.5),r=.5); m=Act('milo',3.4,49.5,.12,'s'); lamp((.2,43.0,6.0),900,(1,.82,.62),r=.8); lamp((1.4,44.5,6.4),350,(.55,.68,1),r=.8); lamp((5,54,8),420,(1,.45,.25),r=.8); r_=ball(c,(-.55,-.38,.33),(.17,.1,.17),mat('ff2015',.4,14)); g=Guy(-1.2,69,0); back=spec((-1.2,63.5,10.5),420,(1,.45,.25),r=.7); a=E['lines'][1][1]; q=WT('12_5',14)
    def up(t):
        x=t-a; m.at(t,x=5.4-3.0*ramp(t,0,.9),y=50.5-1.6*ramp(t,.2,1.2),legs=(.4*S1(t*1.6)*(1-ramp(t,.9,1.1)),-.4*S1(t*1.6)*(1-ramp(t,.9,1.1))),head=(.10,0,-.35*ramp(t,.9,1.3)*(1-ramp(t,2.2,2.6))-.30*ramp(t,a+2.7,a+3.1)*(1-ramp(t,a+4.2,a+4.6))),arms=((.3+.8*ramp(t,a+2.6,a+3.0)*(1-ramp(t,a+4.2,a+4.6)),.1),(.9,.1)),gz=4 if t>1.4 else None,mood='s' if t<q else 't',shiver=.6)
        on=(t%1)<.55; r_.hide_render=not on; w=t>q-.1; f=0 if not w else flick(t,(q-.1,q+.5)); power(.30); glow(.45,lambda o:o.location.y<60 or o.location.y>78); glow(.02 if not w else f,lambda o:60<=o.location.y<=78); L_.data.energy=14 if on else .3; back.data.energy=420*f; g.hide(not w); g.dance(2*t,'swat')
        fly(t,[(0,(-.1,36.0,1.55),(.6,48,2.9),27,(1.8,48.9,3.8),.8),(a,(.1,36.6,1.6),(.4,48,3.0),27,(1.8,48.9,3.8),.8),(LEN,(.3,37.6,1.7),(.2,48,3.5),27,(1.8,49.5,4),.9)],.025)
    return up
