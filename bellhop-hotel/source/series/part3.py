# Part 3, staged for the sharper look. Runs inside series.py after part2.py and uses its helpers.
def sparks(p,t0,n=14,c='ffc36a',v=6.5,sd=1): # little glowing bits that fly off a hard hit
    B=[]
    for i in range(n): a=i*2.399+sd; u=.35+.65*((i*7919+sd*31)%97)/97; B.append((ball(None,p,(.05+.03*u,)*3,mat(c,.4,16)),(math.cos(a)*v*u,math.sin(a)*v*u,(2.2+3.6*u)),.32+.4*u))
    def up(t):
        d=t-t0
        for o,w,l in B: q=min(max(d,0),l); o.location=(p[0]+w[0]*q,p[1]+w[1]*q,p[2]+w[2]*q-9*q*q); o.hide_render=not 0<d<l; o.scale=((.05+.04*(1-q/l)),)*3
    return up
def wave(p,t0,w=.05,sp=13,life=.8,c='ffcf6a'): # a ring of light running outwards
    r=ring(None,p,1,w,mat(c,.4,9))
    def up(t): d=t-t0; r.hide_render=not 0<d<life; k=1+max(d,0)*sp; r.scale=(k,k,1)
    return up
def zone(on): # switch the hotel lamps on and off by where they hang
    for o,b,v,L in fixtures(): b.default_value=v*max(on(o.location),.01)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name in ROOML: POW.setdefault(o.name,o.data.energy); o.data.energy=POW[o.name]*on(o.location)
def red(): # after the bell: dim lamps, red alarm light
    L0=[o for o in bpy.data.objects if o.type=='LIGHT']; [setattr(o.data,'energy',o.data.energy*.34) for o in L0]; lamp((0,-12,14),700,(1,.10,.05),r=1); lamp((-8,-40,12),330,(1,.35,.18),r=1)
def noparts(): [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('Part') and o.name[4:5].isdigit()]
def whole(s=1.25): # the finished bell on its pedestal
    noparts(); bpy.context.view_layer.update(); z0=max(ztop(.9,-22,6),3.2); P=[]
    for n,(oz,rs,hs) in zip(pieces(),BELL): o=prop(n,0,-22,z0+.02+oz*s,0,1); o.scale=(s*rs,s*rs,s*hs); P.append(o)
    return P,z0
def round_bell(mood='s',ex=.75):
    lights(lambda e:e['room']=='Lobby' or -8<e['x']<8 and 0<e['y']<70); EX[0]=ex; P,z0=whole(); d=Act('dad',3.75,-22.3,-.45,mood); m=Act('mom',-3.6,-17.6,.35,mood); k=Act('milo',.5,-16.4,.1,mood); p=Act('poppy',-3.9,-21.4,.3,mood,arms=((.1,.1),(1.0,-.05)),head=(-.2,0,0)); spec((-1,-29,10),330,(1,.80,.58),r=1); lamp((8,-26,8),190,(.45,.62,1),r=1); return d,m,k,p,P,z0
# ---------------- shots
@shot
def p3_hook(): # the five pieces slam together, then the lights at the end of the hall go out one by one
    lights(lambda e:e['room']=='Lobby' or -8<e['x']<8 and 0<e['y']<90); EX[0]=.7; noparts(); bpy.context.view_layer.update(); z0=max(ztop(.9,-22,6),3.2); P=[prop(n,0,-22,0,0,1.25) for n in pieces()]; T={0:.35,2:.80,1:1.25,3:1.70,4:2.35}; key=spec((3,-29,9.5),560,(1,.80,.52),r=.8); lamp((-7,-25,6),240,(.42,.60,1),r=.8); g=Guy(0,15,0); g.a.scale=(1,1,1); rim=lamp((0,20,8),0,(1,.10,.05),r=.8); S_=[sparks((0,-22,z0+BELL[i][0]*1.25+.1),x,10 if i!=4 else 22,sd=i+1) for i,x in T.items()]; W3=wave((0,-22,z0+.3),2.38); off=[(62,4.75),(40,5.12),(18,5.48),(-2,5.82)]; core=lamp((0,-23.6,5.4),0,(1,.72,.30),r=.3)
    def up(t):
        for i,o in enumerate(P):
            k=T[i]; u=min(max((t-k+.30)/.30,0),1); oz,rs,hs=BELL[i]; o.hide_render=t<k-.30; b=math.exp(-max(t-k,0)*9)*.12*abs(S1((t-k)*3.5))*(t>k); o.location=(0,-22,z0+.02+oz*1.25+(1-u*u)*5.5+b); o.scale=(1.25*rs,1.25*rs,1.25*hs); o.rotation_euler=(.35*(1-u),0,(1-u)*4)
        [f(t) for f in S_]; W3(t); hit=max([math.exp(-(t-k)*11) for k in T.values() if t>=k] or [0]); zone(lambda l:next((0 for y,k in off if l.y>y and t>k),1)); dk=ramp(t,4.7,5.9); key.data.energy=560*(1-.80*dk); core.data.energy=340*math.exp(-max(t-2.35,0)*3)*(t>2.35)
        g.hide(t<5.7); g.pose(bellhop.idle(.1)); g.neck(.42*ramp(t,6.0,6.6),ax='Y'); rim.data.energy=560*ramp(t,5.95,6.4)
        fly(t,[(0,(2.6,-28.6,4.6),(0,-22,4.1),38,(0,-23,4.6),.35),(2.9,(-.6,-29.4,5.6),(0,-22,4.5),38,(0,-23,4.8),.35),(4.4,(-.4,-29.2,6.4),(0,-20,5.0),38,(0,-23,4.8),.35),(6.2,(0,-26.6,7.9),(0,14,6.3),60,(0,15,8),.5),(7.2,(0,-25.6,7.9),(0,14,6.6),66,(0,15,8),.5)],.02,.07*hit)
    return up
@shot
def p3_ring():
    d,m,k,p,P,z0=round_bell()
    def up(t):
        glow(.85); d.at(t,arms=((1.72+.10*ramp(t,.1,.7),-.55),(.3,.1)),head=(.06,0,-.30+.62*ramp(t,1.2,1.6)),gz=4 if t<1.0 else 0,shiver=.8,lean=.05); m.at(t,head=(0,0,.5),gz=1); k.at(t,head=(0,0,.45),gz=1); p.at(t,head=(-.2,0,.45),gz=3)
        fly(t,[(0,(-2.2,-32.4,5.0),(2.5,-22,4.3),34,(3.4,-22.8,4.6),.45),(3.1,(-.5,-30.8,5.2),(2.9,-22,4.5),36,(3.4,-22.8,4.6),.42)],.03)
    return up
@shot
def p3_all():
    d,m,k,p,P,z0=round_bell(); lamp((-7,-24,7),160,(1,.78,.55),r=.8); a=WT('17_0',8)
    def up(t):
        glow(.85); u=obk(t,a-.12,a+.22); m.at(t,yaw=.15,mood='s',head=(.02,0,.50*ramp(t,a-.5,a-.1)),arms=((.35+.3*u,.2),(.3+1.25*u,.15+.3*u)),lean=.05*u,gz=1 if t>a-.4 else 0); k.at(t,x=-.2,head=(0,0,-.35),gz=2); p.at(t,x=-5.6,y=-20.2,yaw=0,head=(-.35,0,.5)); d.at(t)
        fly(t,[(0,(-1.6,-27.4,5.0),(-3.2,-17.6,4.0),37,(-3.6,-18,4.2),.35),(4.1,(-2.2,-25.7,4.8),(-3.3,-17.6,4.2),39,(-3.6,-18,4.2),.35)],.03)
    return up
@shot
def p3_yeah(): # he already knows he is not coming
    d,m,k,p,P,z0=round_bell(); lamp((2.2,-27.5,7),150,(1,.80,.60),r=.6); b=WT('16_2',1)
    def up(t):
        power(.8); glow(.7); u=ramp(t,b-.1,b+.5); d.at(t,mood='s',head=(.03+.26*u,0,.42*(1-u)-.15*u),gz=1 if t<b-.2 else 4,shut=b+1.0<t<b+1.35,sway=.45,arms=((1.2-.3*u,-.45),(.3,.1)),lean=.03*u); m.at(t,head=(0,0,.55)); k.at(t); p.at(t)
        fly(t,[(0,(1.6,-29.2,4.9),(3.4,-22.3,4.65),43,(3.75,-22.9,4.7),.28),(2.9,(2.3,-27.9,4.7),(3.55,-22.3,4.7),46,(3.75,-22.9,4.7),.28)],.02)
    return up
@shot
def p3_bell():
    d,m,k,p,P,z0=round_bell(); H_=.50; r1=lamp((0,-10,12),0,(1,.07,.04),r=1); r2=lamp((-2,-31,10),0,(1,.12,.06),r=1); W3=[wave((0,-22,z0+1.0),H_,.05,13,.36),wave((0,-22,z0+.2),H_+.10,.03,14,.32)]; S_=sparks((0,-22,z0+2.3),H_,26,v=8); core=lamp((0,-23.4,z0+2.6),0,(1,.72,.30),r=.3)
    def up(t):
        u=ramp(t,.02,.32); hit=ramp(t,H_-.12,H_); q=max(t-H_,0); d.at(t,mood='t' if t>H_ else 's',arms=((1.75+1.2*u-1.55*hit,-.55+.3*u-.3*hit),(.3+.5*hit,.1)),lean=-.08*u+.24*hit*math.exp(-q*3),head=(-.1*u+.25*hit*math.exp(-q*3),0,0),z=-.12*hit*math.exp(-q*5)+.10*u*(1-hit))
        for a,s in((m,1),(k,.8),(p,.7)): a.at(t,mood='s' if t<H_ else 't',head=(-.1+.25*ramp(t,H_+.05,H_+.2)*(1-ramp(t,H_+.5,H_+.9)),0,.2*s),arms=((.2+1.7*ramp(t,H_+.05,H_+.25)*(1-ramp(t,1.2,1.5)),.5),(.2+1.7*ramp(t,H_+.05,H_+.25)*(1-ramp(t,1.2,1.5)),.5)),lean=-.12*ramp(t,H_+.05,H_+.2)*(1-ramp(t,1.1,1.5)))
        [w(t) for w in W3]; S_(t); f=1 if t<H_+.12 else flick(t,(H_+.12,1.45)); f=.10 if t>1.45 else f; power(f); glow(f); core.data.energy=900*math.exp(-q*4)*(t>H_); dk=ramp(t,1.40,1.6); r1.data.energy=1500*dk; r2.data.energy=1500*dk
        fly(t,[(0,(-1.6,-32.4,3.0),(1.7,-22,4.9),27,(1.5,-22.5,5),.6),(.46,(-1.3,-31.4,2.9),(1.7,-22,5.0),27,(1.5,-22.5,5),.6),(1.0,(-2.0,-33.4,3.4),(1.2,-20,5.2),25,(1.5,-22.5,5),.6),(2.2,(-1.6,-32.6,3.6),(.9,-19,5.3),25,(1.5,-22.5,5),.6)],.02,.16*math.exp(-q*3.2)*(t>H_))
    return up
@shot
def p3_come(): # he comes, and the lights die behind him
    lights(lambda e:20<e['y']<100 and -8<e['x']<8); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith(('LuggageCart','WetFloor'))]; EX[0]=.85; g=Guy(0,90,0); r=lamp((0,0,0),900,(1,.12,.06),r=.8); f=spec((0,0,0),520,(1,.62,.36),r=.5)
    def up(t):
        y=88-22.5*t; g.pose(bellhop.chase((t*2.1)%1),x=.5*S1(t*.9),y=y); zone(lambda l:1 if l.y<y+1.5 else 0); r.location=(0,y+7,8); f.location=(.8,y-6,4.2); r.data.energy=900; k=ramp(t,.8,1.9); f.data.energy=520*(1-.80*ramp(t,1.1,1.8)); r.data.energy=900*(1-.45*k)
        fly(t,[(0,(.5,39.6,2.6),(0,80,5.8),34,(0,70,6),.7),(1.9,(.2,37.6,2.2),(0,48,6.2),25,(0,46,6),.7)],.03,.03+.09*k)
    return up
@shot
def p3_chase():
    lobby(.8); red(); noparts(); drop('BellPedestal',0,-22); drop('Column',-15,-38); lamp((-9,-46,8),160,(1,.70,.45),r=1); f=lamp((0,0,0),190,(1,.72,.48),r=.8); g=Guy(0,0,0); gl=spec((0,0,0),900,(1,.40,.22),r=.6); rr=lamp((0,0,0),500,(1,.12,.06),r=1); A=[Act('milo',-9.0,-20.6,0,'t'),Act('mom',-10.6,-17.8,0,'t'),Act('poppy',-11.4,-21.0,0,'t',arms=((.1,.1),(1.0,-.05))),Act('dad',-7.4,-17.4,0,'t')]
    def up(t):
        for i,a in enumerate(A): y=a.B['y']-7.3*t; a.run(t+i*.17,2.8+.22*i,1.0,x=a.B['x']-.7*t,y=y,yaw=-.10,mood='t',head=(-.05,0,(.0,.35,.0,.95*ramp(t,.5,.8)*(1-ramp(t,1.5,1.8)))[i]),lean=.18)
        y=-11.4-7.7*t; x=-5.2-.75*t; g.pose(bellhop.chase((t*1.85)%1),x=x,y=y,yaw=-.15); gl.location=(x+1.5,y-6,6); rr.location=(x+2,y+5,9); L_=-18-7.3*t; f.location=(-6-.8*t,L_-8,6.5)
        fly(t,[(0,(-9.9,-31.6,2.3),(-8.0,-16,4.9),29,(-8.4,-17,4),1.1),(LEN,(-11.5,-48.9,2.4),(-9.7,-33,4.9),29,(-10.1,-34,4),1.1)],.03,.06)
    return up
def lift(ex=.8): # the lobby end with the elevator
    lobby(ex); red(); drop('Sconce',0,-49)
@shot
def p3_slow():
    lift(); g=Guy(-6.4,-34.6,0); lamp((-9.5,-40,9),210,(1,.65,.4),r=.8); spec((-3.5,-38,10),420,(1,.62,.38),r=.6); m=Act('milo',-12.2,-44.4,0,'s'); mo=Act('mom',-15.2,-43.2,.2,'s'); p=Act('poppy',-14.6,-46.0,.25,'s',arms=((.1,.1),(1.0,-.05))); lamp((-11,-48.6,7.6),170,(1,.78,.55),r=.6); lamp((-15.5,-40,8),120,(.42,.6,1),r=.8); a=WT('13_1',4); b=WT('13_1',8)
    def up(t):
        ms=1-ramp(t,a-.1,a+.1); m.at(t,mood='s' if t<b-.1 else 't',head=(-.08*ms,0,.05+1.35*ramp(t,a-.2,a+.1)*(1-ramp(t,b-.35,b-.05))),arms=((2.1+.32*S1(t*4.2)*ms,.25),(.7+.9*ramp(t,b-.2,b+.1),.35)),lean=.08*ms,gz=0 if t>b-.2 else None,shiver=1-ms); mo.at(t,head=(0,0,.75),gz=1,shiver=.5); p.at(t,head=(-.15,0,.6),gz=1,shiver=.7); g.dance(BEAT(t),'swat')
        fly(t,[(0,(-12.7,-49.0,4.7),(-11.9,-44,4.15),24,(-12.2,-45,4.2),.5),(a-.15,(-12.6,-49.0,4.7),(-11.6,-42,4.3),24,(-12.2,-45,4.2),.5),(a+.3,(-12.4,-48.9,4.7),(-9.4,-38,5.2),26,(-6.4,-34.6,7),.5),(b-.4,(-12.4,-48.8,4.7),(-9.4,-38,5.2),27,(-6.4,-34.6,7),.5),(b,(-12.5,-48.6,4.6),(-11.7,-43,4.25),27,(-12.2,-45,4.2),.5)],.02,.005)
    return up
@shot
def p3_dial(): # the brass floor dial crawls
    lobby(.8); red(); Z=10.4; y=-48.02; c=emp(None,(-11,y,Z)); cyl(c,(0,0,0),1.55,.25,mat('b98a3c',.35,0,.9),(PI/2,0,0)); cyl(c,(0,.15,0),1.32,.08,mat('e8dcc3',.6),(PI/2,0,0))
    for i in range(9): a=PI*(-.42+.84*i/8); box(c,(math.sin(a)*1.08,.21,math.cos(a)*1.08),(.07 if i%4 else .13,.04,.26 if i%4 else .36),mat('2b1c12'),(0,a,0),.01)
    n=emp(c,(0,.27,0)); box(n,(0,0,.46),(.10,.05,1.05),mat('c01818',.4),bev=.01); cyl(c,(0,.28,0),.17,.14,mat('b98a3c',.3,0,.9),(PI/2,0,0)); spec((-9.0,-41.5,12.5),150,(1,.80,.55),r=.6); lamp((-14,-43,8),90,(1,.25,.15),r=.6)
    def up(t): k=math.floor(t*4)/4; u=k+.25*obk(t-k,0,.10); n.rotation_euler=(0,.95-.34*u+.02*S1(t*11)*math.exp(-(t-k)*14),0); fly(t,[(0,(-12.6,-42.0,8.6),(-10.6,-49,10.3),40,(-11,-48,10.4),.35),(1.2,(-12.2,-42.9,8.9),(-10.65,-49,10.35),42,(-11,-48,10.4),.35)],.02,.012)
    return up
@shot
def p3_wont(): # his shadow dances on the wallpaper while Dad makes up his mind
    lobby(1.0); noparts(); [drop(n,-5,-44,7) for n in('Armchair','Sofa','Plant','CoffeeTable','SideTable','TableLamp','FloorLamp','BellPedestal')]; L_=spot((-6.0,-32.0,1.6),(-5.0,-46,5.4),9000,(1,.58,.27),.86); L_.data.shadow_soft_size=.04; L_.data.spot_blend=.35; SPEC.append(L_); g=Guy(-4.7,-43.2,0); d=Act('dad',.4,-40.6,PI-.05,'s'); k1=spot((4.6,-33.0,8.5),(.4,-40.6,4.0),1300,(1,.80,.58),.42); SPEC.append(k1); rm=lamp((4.0,-45.0,8),130,(1,.16,.08),r=.7); a=WT('16_3',8)
    for o in g.kids: o.visible_camera=False; o.visible_glossy=False
    def up(t):
        power(.07); glow(.3); L_.data.energy=9000; k1.data.energy=1500; rm.data.energy=130
        u=ramp(t,a-.25,a+.35); d.at(t,mood='s' if t<a else 'n',head=(.18*(1-u)-.05*u,0,.55*(1-u)),arms=((.2+.75*u-.5*ramp(t,a+.7,a+1.1),.1+.3*u),(.2+.75*u-.5*ramp(t,a+.7,a+1.1),.1+.3*u)),sway=.6,lean=-.05*u,gz=1 if t<a-.3 else 0,shut=a-.30<t<a-.08,z=.04*u); g.dance(BEAT(t),'swat')
        fly(t,[(0,(1.2,-29.0,4.9),(-1.9,-43,5.6),31,(.4,-40.2,4.7),1.4),(4.3,(.6,-31.0,4.7),(-1.5,-43,5.3),33,(.4,-40.2,4.7),1.4)],.02)
    return up
@shot
def p3_what():
    lift(); m=Act('mom',-11.4,-45.6,PI-.2,'t'); p=Act('poppy',-13.8,-46.2,PI-.3,'s',arms=((.1,.1),(1.0,-.05))); k=Act('milo',-9.2,-47.2,PI-.1,'s'); lamp((-9,-38.5,8),300,(1,.72,.48),r=.8); lamp((-15,-41,6),110,(.42,.6,1),r=.7); a=WT('17_1',3)
    def up(t):
        u=obk(t,a-.15,a+.1); m.at(t,mood='s' if t<a-.1 else 't',arms=((1.2+.75*u,.3),(1.2+.75*u,.3)),lean=.06+.16*u,head=(-.04,0,-.18),y=-45.6+.8*u,gz=0,shiver=.6); p.at(t,head=(-.2,0,.3),gz=1); k.at(t,head=(0,0,.2),gz=0)
        fly(t,[(0,(-9.6,-37.6,4.7),(-11.5,-46,4.2),36,(-11.4,-45,4.4),.4),(1.7,(-10.1,-39.0,4.7),(-11.5,-46,4.3),38,(-11.4,-44.6,4.4),.4)],.02,.007)
    return up
def stage(ex=.85): # the dance-off: two coloured beams from above
    lift(ex); drop('Column',-15,-38); noparts(); drop('BellPedestal',0,-22); a=spot((-12.5,-33.0,13.2),(-9.2,-37.6,2),5200,(1,.80,.50),.62); b=spot((1.5,-34.0,13.2),(-3.0,-37.6,3),6200,(1,.22,.14),.70); SPEC.extend([a,b]); lamp((-6,-30,8),330,(1,.72,.46),r=1); lamp((-6,-46,9),200,(.40,.58,1),r=1); return a,b
@shot
def p3_go():
    a,b=stage(); room('Elevator'); drop('ElevatorDoors',-11,-50.3); lamp((-11,-54,10),120,(1,.85,.62),r=.6); d=Act('dad',-8.6,-37.4,W_+.55,'n'); g=Guy(-3.4,-37.8,B-.45); F_=[Act('mom',-12.6,-43.5,0,'s'),Act('poppy',-14.4,-44.6,0,'s',arms=((.1,.1),(1.0,-.05))),Act('milo',-10.8,-44.8,0,'s')]; k=E['lines'][0]; go=WT('16_4',7)
    def up(t):
        v=k[1]+.75<t<k[2]+.1; q=BEAT(t); d.boogie(t,q,yaw=W_+.55,hz=-.9*ramp(t,.75,1.0)*(1-ramp(t,2.35,2.7)),mood='n'); g.dance(q,'swat')
        for i,f in enumerate(F_): u=max(t-go-.12*i,0); (f.run if u>0 else f.at)(*((t+i*.2,2.8,min(u*3,1)) if u>0 else (t,)),x=f.B['x']+(-11-f.B['x'])*ramp(u,0,1.0)*(.8 if i!=2 else .2),y=f.B['y']-6.6*min(u,1.45),yaw=PI*(1-ramp(u,0,.2)),mood='s')
        th=-.42+.80*ramp(t,0,LEN); r=15.0-2.0*ramp(t,0,LEN); fly(t,[(0,(-6+r*math.sin(th),-37.6+r*math.cos(th),4.3+.5*S1(t*.12)),(-6.0,-38,4.9),28.5,(-6,-37.4,5),.8)],.03)
        c=.55+.45*max(S1(q/2),0); a.data.energy=5200*(1.35-c*.5); b.data.energy=6200*(.6+c*.6)
    return up
@shot
def p3_go2(): # over his shoulder: step for step
    a,b=stage(); d=Act('dad',-9.4,-37.6,W_,'n'); g=Guy(-3.2,-37.4,B); lamp((-5.5,-34,5),150,(1,.80,.55),r=.5)
    def up(t):
        q=BEAT(t); d.boogie(t,q,yaw=W_,mood='n' if t<1.3 else 's'); g.dance(q,'mix'); c=.55+.45*max(S1(q/2),0); a.data.energy=5200*(1.35-c*.5); b.data.energy=6200*(.6+c*.6)
        fly(t,[(0,(2.4,-29.6,5.6),(-6.6,-37.8,4.9),31,(-9.4,-37.6,4.4),.9),(LEN,(-.6,-28.0,3.0),(-6.5,-37.6,5.2),30,(-9.0,-37.6,4.4),.9)],.03,.02)
    return up
def cab(): # the elevator from inside, with doors that move
    drop('ElevatorDoors',-11,-50.3); br=mat('b98a3c',.35,0,.9); ob=mat('6b4a1c',.5,0,.8); D=[]
    for s_ in(-1,1):
        q=emp(None,(0,0,0)); box(q,(0,0,4.95),(2.98,.3,9.8),br,bev=.04); [box(q,(0,g*.17,z+1.3),(2.2,.1,2.6),ob,bev=.03) for z in(.6,3.7,6.8) for g in(-1,1)]; D.append(q)
    return lambda u:[setattr(q,'location',(-11+s_*(1.5+2.9*(1-u)),-50.5,0)) for q,s_ in zip(D,(-1,1))]
@shot
def p3_lift(): # the doors close on him
    lift(); noparts(); drop('BellPedestal',0,-22); room('Elevator'); a=spot((-16,-35,13),(-12.8,-39.6,2),4200,(1,.80,.50),.6); b=spot((-4,-34,13),(-8.6,-39.4,3),5200,(1,.22,.14),.7); SPEC.extend([a,b]); lamp((-10,-31,9),330,(1,.72,.46),r=1); IN=lamp((-11,-55.5,11),110,(1,.85,.65),r=.6); D=cab(); d=Act('dad',-12.4,-40.2,W_-.4,'n'); g=Guy(-8.4,-38.6,B); mo=Act('mom',-13.7,-54.0,PI-.12,'s'); mi=Act('milo',-8.4,-54.2,PI+.12,'s'); p=Act('poppy',-11.0,-54.8,PI,'s',arms=((.1,.1),(1.0,-.05))); k=E['lines'][0]
    def up(t):
        q=BEAT(t); D(.16*ramp(t,.95,1.3)+.60*ramp(t,1.4,2.9)+.24*ramp(t,3.05,LEN-.10)); lk=ramp(t,2.35,2.7); g.dance(q,'swat')
        if t<2.35: d.boogie(t,q,yaw=W_-.4,mood='n')
        else: d.at(t,x=-12.4+1.15*lk,yaw=(W_-.4)*(1-lk),mood='n',arms=((.3,.2),(2.45*lk+.25*S1(t*1.7)*lk,.25)),head=(.02,.10*lk,0),gz=0,sway=.5) # he stops, looks at them, waves
        p.at(t,head=(-.18,0,.95*ramp(t,.4,.8)*(1-ramp(t,2.3,2.7))),gz=2 if t<2.3 else 0); mo.at(t,head=(.28*ramp(t,1.6,2.4),0,-.30),shiver=.6); mi.at(t,head=(.05,0,.15),shiver=.5); IN.data.energy=110
        fly(t,[(0,(-11.0,-59.0,5.3),(-11.0,-45,4.3),21,(-11,-54.6,3.4),.5),(1.9,(-11.0,-58.7,5.2),(-11.0,-45,4.4),22,(-11,-54.6,3.4),.5),(3.0,(-11.0,-57.2,5.0),(-11.1,-45,4.5),31,(-11.3,-40.4,4.6),.45),(LEN,(-11.0,-56.4,5.0),(-11.1,-45,4.5),35,(-11.3,-40.4,4.6),.45)],.02)
    return up
@shot
def p3_after(): # closed. the music stops. then the bite
    room('Elevator'); EX[0]=.85; D=cab(); D(1); IN=lamp((-11,-53.4,9.6),165,(1,.84,.62),r=.6); fk=lamp((-11,-52.0,6.6),70,(1,.80,.60),r=.5); sw=lamp((-11,-51.8,0),0,(1,.72,.42),r=.3); bl=lamp((-15,-52.6,4),60,(.42,.6,1),r=.5); mo=Act('mom',-13.0,-56.0,PI-.18,'s'); mi=Act('milo',-8.9,-56.2,PI+.18,'s'); p=Act('poppy',-11.0,-55.2,PI,'s',arms=((.1,.1),(1.0,-.05))); X=.62
    def up(t):
        j=ramp(t,X,X+.07)*(1-ramp(t,X+.35,X+.8)); f=1 if t<X else flick(t,(X,X+.45)); power(f*.8); glow(f); sw.data.energy=260*max(1-abs(((t*1.1)%1)-.5)*4,0)*(t>X+.4); sw.location.z=14-14*((t*1.1)%1)
        p.at(t,mood='s',head=(-.30+.42*ramp(t,X+.5,X+1.1),0,.0),shiver=.5+j,arms=((.1+1.3*ramp(t,X+.1,X+.5),-.30),(1.0+.3*ramp(t,X+.1,X+.5),-.25)),gz=3 if t<X+.4 else 4,z=.05*j); mo.at(t,mood='s' if t<X or t>X+.5 else 't',head=(.05+.28*ramp(t,X+.5,X+1.2),0,.10-.25*ramp(t,X+.5,X+1.0)),arms=((.3+1.9*ramp(t,X+.02,X+.25)*(1-ramp(t,X+.9,X+1.4)),-.35),(.5+.7*ramp(t,X+.8,X+1.4),.35)),shiver=.4+j,z=.05*j); mi.at(t,mood='s' if t<X or t>X+.5 else 't',head=(.02+.34*ramp(t,X+.6,X+1.2),0,.10),arms=((.2,.1),(.2,.1)),shiver=.4+j,z=.05*j,shut=t>X+1.45)
        fly(t,[(0,(-11.0,-50.75,4.6),(-11.0,-56,3.6),17,(-11,-55.8,3.6),1.0),(LEN,(-11.0,-51.2,4.3),(-11.0,-56,3.35),18.5,(-11,-55.8,3.4),1.0)],.012,.10*j+.006)
    return up
# ---------------- the town at night
def tuft(n=900):
    V=[];Fc=[]; r=np.random.default_rng(5)
    for _ in range(n):
        x,y=r.uniform(-26,26),r.choice([r.uniform(7.6,15.5),r.uniform(-24,-14.2)]); 
        if abs(x)<1.9 and y>0: continue
        for _ in range(4): a=r.uniform(0,6.28); h=r.uniform(.22,.55); dx,dy=r.uniform(-.14,.14,2); k=len(V); w=.045; V+=[(x+dx-w*math.cos(a),y+dy-w*math.sin(a),-.1),(x+dx+w*math.cos(a),y+dy+w*math.sin(a),-.1),(x+dx+r.uniform(-.14,.14),y+dy+r.uniform(-.14,.14),h)]; Fc.append((k,k+1,k+2))
    m=bpy.data.meshes.new('tuft'); m.from_pydata(V,[],Fc); o=bpy.data.objects.new('tuft',m); C.objects.link(o); m.materials.append(mat('4a7f3c',.9)); return o
WIN={}
def night(ex=.7,lit=True,mb=-8.4): # moon, stars, street lamps, dark houses on both sides, one lit window at home
    town(ex); [setattr(o.data,'energy',.16) for o in C.objects if o.type=='LIGHT' and o.data.type=='SUN']; SKW.node_tree.nodes['Background'].inputs[1].default_value=.085; LK.update(haze=(.020,.026,.050),amount=.34,near=16,far=95,bloom=.45); old=set(C.objects)
    for x,y,w_,h_,c,rf,dr in((-36,21,14,10.5,'8fb8c9','4a4f63','c9533f'),(-18,21,13,11,'d99a8c','5a4252','3f6f8c'),(0,21,14,10.5,'a9c79a','6b4a36','f0b323'),(18,21,13,11.5,'e7c7a0','6b3f36','8a4fc0'),(36,21,14,11,'f2d79a','a8483a','2f7a5a')): house(x,y,w_,h_,c,rf,dr)
    bpy.context.view_layer.update(); M=Matrix.Translation((0,-14,0))@Matrix.Rotation(PI,4,'Z')
    for o in [o for o in C.objects if o not in old]: o.matrix_world=M@o.matrix_world
    dk=mat('1b2436',.12); on=mat('ff9a3c',.4,1.5); bpy.context.view_layer.update(); WIN.clear(); WIN['far']=[]
    for o in C.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('ffcf7a'):
            p=o.matrix_world.translation; home=abs(p.x)<7 and p.y>0; h=(int(abs(p.x)*7)+int(p.z*3)+(3 if p.y<0 else 0))%5
            if home and 3<p.x<6 and p.z<5: o.data.materials[0]=on; WIN['home']=o
            elif not home and h==0: q=on.copy(); o.data.materials[0]=q; WIN['far'].append((o,next(n for n in q.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']))
            else: o.data.materials[0]=dk
    ball(None,(-58,150,82),(13,13,13),mat('e9eefc',.9,1.7)); st=mat('dfe8ff',.5,7); V=[];Fc=[]; r=np.random.default_rng(2) # moon and stars
    for _ in range(420): a=r.uniform(0,2*PI); e=r.uniform(.10,1.2); R_=230; c=Vector((R_*math.cos(a)*math.cos(e),R_*math.sin(a)*math.cos(e),R_*math.sin(e))); u=c.cross(Vector((0,0,1))).normalized(); v=c.cross(u).normalized(); s=r.uniform(.16,.55); k=len(V); V+=[tuple(c+u*s),tuple(c+v*s),tuple(c-u*s),tuple(c-v*s)]; Fc.append((k,k+1,k+2,k+3))
    m=bpy.data.meshes.new('stars'); m.from_pydata(V,[],Fc); o=bpy.data.objects.new('stars',m); C.objects.link(o); m.materials.append(st)
    tuft(); stn=mat('8d8a86',.9); wh=mat('d9d4c8',.7); [box(None,(.12*S1(i*.37),7.6+i*1.25,.02),(2.3,1.0,.14),stn,(0,0,.06*S1(i*.61)),.05) for i in range(6)]
    for g in(-1,1):
        [box(None,(g*(2.1+i*.62),7.3,.95),(.34,.12,1.75),wh,bev=.05) for i in range(16)]; [box(None,(g*7.0,7.38,z),(10.2,.08,.16),wh,bev=.02) for z in(.55,1.3)]
    box(None,(mb,6.6,1.1),(.2,.2,2.2),mat('6b4528'),bev=.03); box(None,(mb,6.55,2.4),(.75,1.15,.7),mat('b5342b',.4),bev=.18)
    L_=[lamp((x,2.0,8.6),420,(1,.72,.40),r=.4) for x in(-14.2,14.4)]; hm=lamp((4.5,13.6,3.0),42,(1,.52,.20),r=.5); return L_,hm
def porch(op=1): # the open front door with warm light behind him
    [bpy.data.objects.remove(o) for o in list(C.objects) if o.type=='MESH' and abs(o.location.x)<1.2 and 14.5<o.location.y<16.8 and 1<o.location.z<3 and o.name!='tuft' and max(o.dimensions)<6]; pn=mat('ff6a1c',.6,1.5).copy(); b=next(n for n in pn.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']; box(None,(0,15.95,2.6),(2.5,.05,5),pn,bev=.01); dk=box(None,(0,15.905,2.6),(2.5,.03,5),mat('020202',.95),bev=.005); dr=emp(None,(-1.25,15.55,0)); box(dr,(1.22,0,2.55),(2.4,.14,4.9),mat('2f7a5a',.5),bev=.03); ball(dr,(2.1,-.16,2.4),(.22,.22,.22),mat('d9a63a',.3,0,.9)); a=lamp((0,15.0,4.6),150,(1,.52,.22),r=.35); f=lamp((0,12.4,1.2),70,(1,.38,.18),r=.5)
    def up(u,k=1): dk.hide_render=k>0; dr.rotation_euler=(0,0,1.75*u); b.default_value=.85*u*k+.01; a.data.energy=95*u*k; f.data.energy=34*u*k
    return up
def dad2(**k): d=Act('dad',0,14.0,0,'c',arms=((.1,.05),(.1,.05)),**k); old=set(C.objects); hat(d); d.objs=list(d.objs)+[o for o in C.objects if o not in old]; return d
def three(): return Act('poppy',.7,8.3,PI,'s',arms=((.1,.1),(1.0,-.05))),Act('milo',-2.9,5.4,PI-.3,'s'),Act('mom',3.4,4.9,PI+.35,'s')
@shot
def p3_street():
    night(.75); p,k,m=Act('poppy',-2.2,-4.4,PI,'n',arms=((.1,.1),(1.0,-.05))),Act('milo',-4.7,-5.2,PI,'n'),Act('mom',-.2,-5.6,PI,'n'); lamp((-3,-13,9),230,(.50,.62,1),r=1.5)
    def up(t):
        for i,a in enumerate((p,k,m)): a.walk(t+i*.23,y=a.B['y']+1.7*t,head=((-.1,.05,0)[i],0,(.0,-.2,.25)[i]))
        fly(t,[(0,(4.5,-22.5,13.5),(.2,10,5.2),25,(0,2,4),1.4),(2.4,(-2.6,-16.0,4.4),(.0,14,5.0),27,(0,2,4),1.2)],.03)
    return up
@shot
def p3_home():
    LB,hm=night(.8); p,k,m=Act('poppy',.4,1.8,PI,'n',arms=((.1,.1),(1.0,-.05))),Act('milo',-2.0,1.2,PI,'n'),Act('mom',2.7,.8,PI,'n'); lamp((2.4,10.5,6.5),430,(1,.70,.40),r=.8); lamp((-6,7,7),170,(.50,.64,1),r=1); lamp((0,-7,9),260,(.45,.58,1),r=1); a,b=WT('14_1',2),WT('17_2',0)
    def up(t):
        w=1-ramp(t,b-.5,b-.1); s=t>b-.1
        for i,c in enumerate((p,k,m)): y=c.B['y']+1.25*min(t,b-.2); hd=(0,0,(-.25,-.35,.12)[i]) if s else ((0,-.02,0)[i],0,(.1,.35*ramp(t,a-.2,a+.2)*(1-ramp(t,b-.7,b-.3)),-.25*ramp(t,.6,1.2)*(1-ramp(t,b-.7,b-.3)))[i]); (c.walk if w>.3 else c.at)(t+i*.23,y=y,mood='s' if s and (i==2 or t>b+.8) else 'n',head=hd,**({} if w>.3 else dict(gz=0,arms=(((.1,.1),(1.0,-.05)) if i==0 else ((.2,.1),(1.35*ramp(t,b+.4,b+.7),.1)) if i==2 else ((.1,.1),(.1,.1))))))
        fly(t,[(0,(.4,12.4,3.7),(.2,1,3.15),29,(.2,2.2,3.5),.5),(b-.2,(.5,13.8,3.7),(.2,4,3.15),30,(.2,5,3.5),.5),(b+.5,(1.5,13.0,3.9),(1.9,4,3.6),32,(2.6,4.2,4.0),.5),(LEN,(1.8,12.2,4.0),(2.0,4,3.7),33,(2.6,4.2,4.0),.5)],.03)
    return up
@shot
def p3_window(): # somebody small-hatted sways behind the curtain
    LB,hm=night(.75); W0=WIN['home'].matrix_world.translation; k=mat('0b0503',.95); c=emp(None,(W0.x,W0.y-.14,2.36)); F_=emp(c,(0,0,0)); box(F_,(0,0,.36),(.66,.02,.74),k,bev=.0); hd=emp(F_,(0,0,.74)); box(hd,(0,0,.22),(.42,.02,.42),k,bev=.0); box(hd,(0,0,.52),(.32,.02,.24),k,bev=.0); A_=[emp(F_,(g*.36,0,.66)) for g in(-1,1)]; [box(a,(0,0,-.24),(.17,.02,.56),k,bev=.0) for a in A_]
    for g in(-1,1): [box(None,(W0.x+g*(.96-.13*i),W0.y-.165-.01*(i%2),3.3),(.15,.02,2.05),mat('8c2a2c',.9),bev=.012) for i in range(3)]
    lamp((W0.x-3,W0.y-6,5.6),40,(.5,.62,1),r=.6)
    def up(t):
        q=2*t+.3; s=1-ramp(t,.78,.88); F_.location=(.10*S1(q/2)*s,0,.05*abs(S1(q/2))*s); F_.rotation_euler=(0,.10*S1(q/2)*s,0); hd.rotation_euler=(0,.14*S1(q/2)*s+.62*ramp(t,.92,1.2),0); A_[0].rotation_euler=(0,(1.9+.6*S1(q/2))*s,0); A_[1].rotation_euler=(0,-(1.9-.6*S1(q/2))*s,0)
        fly(t,[(0,(3.0,8.3,2.7),(W0.x,16,3.35),50,(W0.x,15.7,3.3),.6),(1.35,(3.5,9.4,2.9),(W0.x,16,3.35),56,(W0.x,15.7,3.3),.6)],.015)
    return up
@shot
def p3_door():
    night(.7); P_=porch(); d=dad2(); p,k,m=three(); p.B['x']=1.9; lamp((-5,-1,7),200,(.48,.62,1),r=1); a=WT('18_1',0)
    def up(t):
        P_(ramp(t,.02,.42),0 if .46<t<.60 else 1); d.hide(t<.60); # an empty doorway, the light blinks, and there he is
        d.at(t,sway=.2); r=ramp(t,a-.1,a+.15); p.run(t,2.6,.75*r+.001,y=6.9+3.0*ramp(t,a,a+1.3),arms=((.2+2.1*r,.35),(1.0+1.1*r,.3)),lean=.06*r,mood='n' if t>a-.2 else 's'); k.at(t,arms=((.2,.1),(.3+1.0*ramp(t,a+.5,a+.8),.1)),head=(0,0,-.2)); m.at(t,arms=((.3,.2),(1.7*ramp(t,a+.45,a+.75),.1)),lean=.08*ramp(t,a+.45,a+.75))
        fly(t,[(0,(-.4,-4.6,3.2),(.1,14,4.0),32,(0,13.8,4),1.1),(LEN,(-.5,-1.6,3.5),(.2,14,4.2),36,(0,13.8,4),1.1)],.03)
    return up
@shot
def p3_bags():
    night(.62); P_=porch(); d=dad2(); lamp((1.6,9.4,2.0),34,(1,.42,.20),r=.4); lamp((-3.6,10.4,6.4),46,(.48,.64,1),r=.6); a,b=WT('16_5',2),WT('16_5',6)
    def up(t):
        P_(1,.8); q=ramp(t,b+.35,b+.45); d.at(t,head=(.04,.22*ramp(t,.4,1.8)+.34*q,-.05*q),arms=((1.35*ramp(t,a-.1,a+.6),-.1),(1.35*ramp(t,a-.1,a+.6),-.1)),sway=.22,lean=.05*ramp(t,a,b))
        fly(t,[(0,(-.9,6.6,3.9),(-.05,14,4.35),40,(0,13.4,4.6),.4),(LEN,(-.25,8.5,4.2),(.05,14,4.6),45,(0,13.4,4.7),.4)],.015)
    return up
@shot
def p3_stop(): # every light in the street gives up when he says it
    LB,hm=night(.8); k=Act('milo',-2.2,5.2,PI-.1,'s'); m=Act('mom',1.6,3.2,PI,'s'); lamp((-.4,11.0,5.6),230,(1,.62,.34),r=.7); lamp((-6.5,7.5,6),120,(.48,.64,1),r=.7); a=WT('14_2',8)
    lm=[o for o in C.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('ffe2a0')]; bs=[]
    for i,o in enumerate(lm): q=o.data.materials[0].copy(); o.data.materials[0]=q; bs.append(next(n for n in q.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'])
    def up(t):
        K=[a-.05+.13*i for i in range(4)]; k.at(t,mood='s' if t<a else 't',head=(.03,0,.05-.75*ramp(t,1.6,2.0)*(1-ramp(t,a-.45,a-.1))),arms=((.7,.2),(.4,.1)),lean=-.03,gz=2 if 1.7<t<a-.4 else 0,shiver=.5); m.at(t,head=(0,0,.3),shiver=.4,gz=0)
        for i,b in enumerate(bs): b.default_value=5*(t<K[2+i%2]) +.01
        for i,(o,b) in enumerate(WIN['far']): b.default_value=2.6*(t<K[i%3])+.01
        for i,l in enumerate(LB): l.data.energy=420*(t<K[2+i%2])
        fly(t,[(0,(-1.0,13.6,4.0),(-1.7,5,3.7),36,(-2.2,5.8,4),.4),(LEN,(-1.8,11.6,3.9),(-2.0,5,3.85),39,(-2.2,5.8,4),.4)],.02)
    return up
@shot
def p3_vote():
    night(.72); P_=porch(); d=dad2(); p,k,m=three(); lamp((-4,-6,8),260,(.48,.62,1),r=1.2); lamp((7,-8,6),150,(1,.62,.36),r=.8); a=E['lines'][0][1]; c=WT('14_3',9)
    def up(t):
        q=BEAT(t); P_(1,.75+.25*max(S1(q/2),0)); u=ramp(t,.3,1.1); s=S1(q/2); d.at(t,arms=((1.35+1.1*u*s,-.2+.7*u),(1.35-1.1*u*s,-.2+.7*u)),head=(0,.16*s*u,.0),z=.16*u*abs(s),yaw=.30*u*S1(q/4),legs=(.36*u*max(s,0),.36*u*max(-s,0)),sway=.3)
        p.at(t,x=.9,y=9.0-1.1*ramp(t,1,2.2),head=(0,0,-.1)); k.at(t,x=-2.7,y=4.6,head=(0,0,-1.1*ramp(t,c-.3,c+.1)*(1-ramp(t,c+1.0,c+1.4))),shiver=.4); m.at(t,x=2.6,y=3.6,head=(0,0,-.7*ramp(t,c-.2,c+.2)*(1-ramp(t,c+.9,c+1.3))),arms=((.2,.2),(1.2,-.2)),shiver=.4)
        fly(t,[(0,(-1.2,-14.6,6.0),(1.7,12,1.6),27,(0,12,4),1.4),(LEN,(-.4,-10.6,5.4),(1.2,13,2.0),29,(0,12,4),1.4)],.03)
    return up
@shot
def p3_end(): # his head tips over, the lights go, only the eyes are left
    night(.6); P_=porch(); d=dad2(); A1=lamp((1.4,9.6,2.0),36,(1,.40,.20),r=.4); A2=lamp((-3.4,10.6,6.2),40,(.48,.64,1),r=.6); ey=[ball(d.hd,(g*.166,-.595,.0),(.15,.06,.19),mat('eaf4ff',.4,18)) for g in(-1,1)]; X=1.30
    def up(t):
        f=1 if t<X-.35 else flick(t,(X-.35,X)); f=0 if t>=X else f; power(max(f,.006)); P_(1 if f else 0,.8*f); A1.data.energy=36*f; A2.data.energy=40*f; u=ramp(t,.35,.55)*.35+ramp(t,.70,.85)*.35+ramp(t,1.0,1.12)*.40; d.at(t,face='dad.c.%d.0.0'%(0 if t<.55 else 2 if t<1.0 else 2),head=(.05,1.05*u,0),sway=0); [setattr(e,'hide_render',f>0) for e in ey]
        if WIN.get('home'): WIN['home'].hide_render=f==0
        fly(t,[(0,(0,7.8,4.4),(0,14,4.6),40,(0,13.4,4.7),.45),(X,(0,8.9,4.5),(0,14,4.7),42,(0,13.4,4.7),.45),(LEN,(0,9.8,4.5),(0,14,4.75),44,(0,13.4,4.7),.45)],.01,.03*ramp(t,.35,1.3)*(t<X))
    return up
