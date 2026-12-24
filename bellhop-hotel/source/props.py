"""Every prop in the hotel kit. Each function draws one prop facing -Y, standing on z=0."""
import math, random
from mathutils import Matrix
from lib import Build
P={}
def prop(f): P[f.__name__]=f; return f
def legs(b,x,y,h,r=.14,c='darkwood'):
    for i in(-x,x):
        for j in(-y,y): b.cyl((i,j,0),(i,j,h),r*.65,r,c,8)
def knob(b,x,y,z,r=.11): b.ball((x,y,z),r,'brass',8,6)
@prop
def Door(b):
    b.box((0,0,0),(5.6,.35,9.7),'darkred',.05)
    for z,h in((.7,3.3),(4.7,4.3)):
        for x in(-1.3,1.3):
            for g in(-1,1): b.box((x,g*.2,z),(2,.12,h),'uniformdk',.05)
    for g in(-1,1): b.box((2.3,g*.2,3.9),(.4,.08,1.1),'brass',.03); b.ball((2.3,g*.42,4.4),.2,'brass',10,7); b.box((0,g*.21,7.9),(1.1,.08,.6),'brass',.03)
@prop
def DoorFrame(b):
    for x in(-3.05,3.05): b.box((x,0,0),(.5,1.5,10.3),'wood',.08); b.box((x,0,0),(.7,1.7,.9),'darkwood',.06)
    b.box((0,0,9.8),(6.6,1.5,.5),'wood',.08); b.box((0,0,10.3),(7.1,1.8,.35),'darkwood',.08)
@prop
def BoardedPlanks(b):
    for z,r in((1.6,.1),(4,-.14),(6.2,.07),(8,-.09)):
        b.box((0,0,z),(7,.22,.85),'lightwood',.04,(0,r,0))
        for x in(-3,3): b.ball((x,-.13,z+.42-x*math.sin(r)),.09,'darksteel',6,4)
@prop
def Bed(b):
    b.box((0,0,.35),(8,10.4,.8),'darkwood',.1); b.box((0,-.1,1.15),(7.6,9.9,1.2),'cream',.3); b.box((0,-1.6,1.45),(7.9,7,1.15),'darkred',.25); b.box((0,1.75,1.62),(7.95,.9,1.06),'cream',.15)
    b.box((0,5.2,0),(8.6,.5,5.4),'wood',.12); b.box((0,4.95,2.4),(7.4,.3,2.5),'darkred',.15); b.box((0,-5.2,0),(8.2,.4,2.5),'wood',.12)
    for x in(-4.2,4.2): b.cyl((x,5.2,0),(x,5.2,6),.28,.24,'darkwood',10); b.ball((x,5.2,6.2),.34,'brass'); b.cyl((x,-5.2,0),(x,-5.2,2.8),.26,.22,'darkwood',10); b.ball((x,-5.2,3),.3,'brass')
    for x in(-1.9,1.9): b.ball((x,3.7,2.55),(1.6,1,.5),'white',14,8)
@prop
def Nightstand(b):
    b.box((0,0,.5),(2.2,2,2.3),'wood',.08); b.box((0,0,2.8),(2.5,2.3,.2),'darkwood',.06); legs(b,.9,.8,.6)
    for z in(.7,1.75): b.box((0,-1.02,z),(1.9,.1,.9),'darkwood',.04); knob(b,0,-1.13,z+.45)
@prop
def Dresser(b):
    b.box((0,0,.5),(6.4,2.2,3.2),'wood',.08); b.box((0,0,3.7),(6.8,2.5,.25),'darkwood',.07); legs(b,2.9,.8,.6,.18)
    for x in(-1.55,1.55):
        for z in(.7,1.7,2.7): b.box((x,-1.13,z),(2.9,.1,.85),'darkwood',.04); [knob(b,x+q,-1.24,z+.42) for q in(-.8,.8)]
@prop
def Wardrobe(b):
    b.box((0,0,.4),(5.6,3,8.6),'wood',.1); b.box((0,0,9),(6.1,3.4,.45),'darkwood',.12); b.box((0,0,0),(5.9,3.2,.5),'darkwood',.1)
    for x in(-1.35,1.35):
        b.box((x,-1.5,.7),(2.55,.14,8),'darkwood',.05)
        for i in range(13): b.box((x,-1.6,1.5+i*.5),(2,.16,.3),'lightwood',.02,(.5,0,0))
        b.cyl((x*.22,-1.75,4),(x*.22,-1.75,5.2),.07,.07,'brass',8)
@prop
def TableLamp(b):
    b.lathe([(.5,0),(.5,.12),(.2,.3),(.32,.7),(.12,1.1),(.08,1.4)],'brass',14); b.lathe([(.8,1.25),(.5,2.3)],'glow',16)
@prop
def Television(b):
    b.box((0,0,0),(3.4,2,.3),'black'); b.box((0,.1,.3),(3.6,2.1,2.7),'wood',.15); b.box((-.4,-.98,.6),(2.4,.12,2.1),'glass',.1)
    for z in(1.1,1.8): b.cyl((1.3,-.95,z),(1.3,-1.12,z),.18,.18,'brass',10)
    for x in(-.5,.5): b.cyl((x*.2,.2,3),(x*2,.3,4.5),.04,.03,'steel',6)
@prop
def Desk(b):
    b.box((0,0,2.9),(5.4,2.6,.25),'darkwood',.07); b.box((1.8,0,.3),(1.6,2.3,2.6),'wood'); b.box((-2.4,0,0),(.25,2.3,2.9),'wood',.05)
    for z in(.6,1.7): b.box((1.8,-1.18,z),(1.3,.1,.9),'darkwood',.04); knob(b,1.8,-1.3,z+.45)
    b.box((-.8,-.2,3.15),(1.3,.95,.05),'paper',.01,(0,0,.2)); b.cyl((.5,.3,3.15),(.5,.3,3.6),.16,.18,'black',10)
@prop
def Chair(b):
    legs(b,.85,.85,1.9,.13); b.box((0,0,1.8),(2.1,2.1,.35),'darkred',.12)
    for x in(-.9,.9): b.cyl((x,.95,1.9),(x,1.15,4.8),.12,.1,'darkwood',8)
    b.box((0,1.1,3.1),(1.7,.22,1.5),'darkred',.08,(-.07,0,0)); b.box((0,1.16,4.6),(2.1,.25,.35),'darkwood',.08)
@prop
def Armchair(b):
    legs(b,1.4,1.3,.5,.18); b.box((0,0,.45),(3.6,3.4,1.2),'teal',.2); b.box((0,-.25,1.5),(2.4,2.7,.6),'teal',.22); b.box((0,1.4,1.2),(3.4,.8,3.5),'teal',.3)
    for x in(-1.55,1.55): b.box((x,-.1,1.1),(.75,3.1,1.7),'teal',.25)
@prop
def Sofa(b):
    legs(b,3.6,1.3,.5,.18); b.box((0,0,.45),(8.2,3.4,1.2),'darkred',.2); b.box((0,1.4,1.2),(8,.8,3.2),'darkred',.3)
    for x in(-1.65,1.65): b.box((x,-.25,1.5),(3.2,2.7,.6),'red',.22)
    for x in(-3.8,3.8): b.box((x,-.1,1.1),(.8,3.2,1.7),'darkred',.25)
@prop
def CoffeeTable(b):
    b.lathe([(1.2,0),(1.2,.2),(.3,.5),(.3,1.5),(1,1.7)],'darkwood',16); b.lathe([(2.4,1.7),(2.5,1.8),(2.4,1.95)],'wood',24); b.box((.5,.3,1.95),(1.1,.8,.08),'paper',.01,(0,0,.4)); b.cyl((-.8,-.4,1.95),(-.8,-.4,2.4),.2,.24,'porcelain',10)
@prop
def Sconce(b):
    b.box((0,-.08,.2),(.6,.16,1.3),'brass',.05); b.tube([(0,-.1,.6),(0,-.6,.45),(0,-.85,.8)],.07,'brass',8); b.lathe([(.55,.8),(.34,1.75)],'glow',14,(0,-.85,0))
@prop
def CeilingLight(b): b.lathe([(1.2,-.12),(1.2,0)],'brass',20); b.lathe([(.15,-.75),(.8,-.55),(1.05,-.12)],'glow',18)
@prop
def Chandelier(b):
    b.cyl((0,0,-5),(0,0,0),.08,.08,'brass',8); b.lathe([(.1,-6.4),(.5,-6),(.3,-5.5),(.6,-5.1),(.12,-4.6)],'brass',14)
    for k in range(8):
        a=k*math.pi/4; x,y=math.cos(a),math.sin(a); b.tube([(x*.4,y*.4,-5.6),(x*1.8,y*1.8,-6.2),(x*3,y*3,-5.5)],.09,'brass',7); b.cyl((x*3,y*3,-5.5),(x*3,y*3,-5.35),.4,.45,'brass',10); b.cyl((x*3,y*3,-5.35),(x*3,y*3,-4.8),.14,.14,'cream',7); b.ball((x*3,y*3,-4.55),(.15,.15,.28),'glow',8,6)
    b.tube([(3*math.cos(a*math.pi/12),3*math.sin(a*math.pi/12),-5.6) for a in range(25)],.07,'brass',6)
def frame(b,w,h):
    b.box((0,-.1,0),(w,.2,h),'brass',.08); b.box((0,-.2,.3),(w-.6,.12,h-.6),'black',.02)
@prop
def PaintingBell(b):
    frame(b,3.4,4.4); b.box((0,-.24,.4),(2.6,.06,3.6),'teal',.01); b.lathe([(1,1.3),(.95,1.5),(.75,2.2),(.3,2.55),(0.02,2.6)],'brass',18,(0,-.24,0),Matrix.Diagonal((1,.12,1,1))); b.ball((0,-.27,2.75),(.16,.06,.16),'brass',8,6)
@prop
def PaintingEyes(b):
    frame(b,4.6,3.4); b.box((0,-.24,.4),(3.8,.06,2.6),'darkred',.01)
    for x in(-.75,.75): b.ball((x,-.27,1.9),(.42,.05,.55),'void',12,8); b.ball((x+.06,-.31,1.85),(.11,.04,.11),'glowwhite',8,6)
@prop
def PaintingHotel(b):
    frame(b,4.6,3.4); b.box((0,-.24,.4),(3.8,.06,2.6),'blue',.01); b.box((0,-.27,.45),(1.9,.05,1.8),'black',.01); b.ball((1.3,-.27,2.5),(.24,.04,.24),'cream',10,6)
    for i in range(3):
        for j in range(3): b.box((-.55+i*.55,-.3,.7+j*.5),(.2,.03,.26),'glow' if (i+j)%3==0 else 'grey',.005)
@prop
def Window(b):
    b.box((0,-.05,0),(8,.3,6),'glass',.02); 
    for x in(-4,-1.33,1.33,4): b.box((x,-.2,0),(.3,.3,6.2),'cream',.05)
    for z in(0,4,6): b.box((0,-.2,z),(8.4,.32,.3),'cream',.05)
    b.box((0,-.4,-.3),(9,.8,.3),'cream',.08)
    for g in(-1,1): 
        for k in range(4): b.cyl((g*(3.3+k*.45),-.55,-.9),(g*(3.3+k*.45),-.55,6.9),.3,.24,'darkred',8)
    b.cyl((-5.4,-.55,6.9),(5.4,-.55,6.9),.12,.12,'brass',8)
@prop
def Radiator(b):
    for i in range(9): b.box((-2+i*.5,0,.3),(.36,.7,2.5),'cream',.12)
    b.cyl((-2.4,0,.6),(2.4,0,.6),.1,.1,'cream',8)
@prop
def LuggageCart(b):
    b.box((0,0,.7),(4.8,2.6,.3),'darkred',.1); b.box((0,0,.55),(5.1,2.9,.2),'brass',.06)
    for x in(-2.1,2.1):
        for y in(-1.1,1.1): b.cyl((x,y-.12,.3),(x,y+.12,.3),.3,.3,'black',12)
    for y in(-1.2,1.2): b.tube([(-2.3*math.cos(t*math.pi/12) if 0<t<12 else (-2.3 if t<=0 else 2.3),y,(.8+(t+2)*2.1 if t<0 else 5+1.8*math.sin(t*math.pi/12) if t<=12 else 5-(t-12)*2.1)) for t in range(-2,15)],.1,'brass',8)
    b.cyl((0,-1.2,6.8),(0,1.2,6.8),.1,.1,'brass',8); b.box((-.8,0,1),(2.2,1.3,1.6),'leather',.12); b.box((1.2,.1,1),(1.4,1.6,2.4),'teal',.12); b.box((-.8,0,2.6),(1.7,1.1,.8),'black',.1)
@prop
def Suitcase(b):
    b.box((0,0,.1),(2.8,1,2),'leather',.14); 
    for x in(-.85,.85): b.box((x,0,.08),(.22,1.06,2.05),'darkwood',.04); b.box((x,-.53,1.3),(.3,.08,.3),'brass',.02)
    b.tube([(-.4,0,2.1),(-.35,0,2.4),(.35,0,2.4),(.4,0,2.1)],.07,'darkwood',7)
@prop
def Plant(b):
    b.lathe([(.7,0),(1,1.5),(1.1,1.5),(1.1,1.75),(.85,1.75)],'terracotta',16); b.cyl((0,0,1.5),(0,0,1.65),.85,.85,'darkwood',14); rng=random.Random(4)
    for k in range(14):
        a=k*2.4; r=1.3+rng.random()*1.1; h=2.6+rng.random()*2.3; x,y=math.cos(a),math.sin(a); q=(-y*.22,x*.22)
        A=[(x*.1,y*.1,1.6),(x*r*.5-q[0],y*r*.5-q[1],h),(x*r*.5+q[0],y*r*.5+q[1],h),(x*r,y*r,h-.5)]; b.poly(A,[(0,1,2),(2,1,3)],'leaf'); b.poly([(p[0],p[1],p[2]-.02) for p in A],[(2,1,0),(3,1,2)],'leaf')
@prop
def Column(b): b.box((0,0,0),(3,3,1),'darkwood',.12); b.lathe([(1.3,1),(1.35,1.3),(1.05,1.6),(.95,17.6),(1.3,18.2),(1.3,18.6)],'cream',18); b.box((0,0,18.6),(3,3,1.4),'darkwood',.12); b.lathe([(1.14,1.6),(1.14,1.9)],'brass',18)
@prop
def ReceptionDesk(b):
    b.box((0,0,0),(16,3,3.9),'wood',.12); b.box((0,0,3.9),(16.8,3.8,.35),'darkwood',.12); b.box((0,-1.5,0),(16.2,.3,.6),'darkwood',.08)
    for i in range(6): b.box((-6.6+i*2.64,-1.52,.95),(2.2,.14,2.5),'darkwood',.06); b.box((-6.6+i*2.64,-1.6,1.2),(1.7,.08,2),'teal',.03)
    b.lathe([(.4,4.25),(.4,4.33),(.34,4.35),(.28,4.6),(.1,4.72),(.02,4.73)],'brass',14,(2,-.9,0)); b.ball((2,-.9,4.78),.06,'brass',8,5)
    b.box((-3,-.2,4.25),(2,1.4,.15),'leather',.03,(0,0,.1)); b.box((-3,-.2,4.4),(1.85,1.25,.06),'paper',.01,(0,0,.1))
@prop
def KeyRack(b):
    b.box((0,-.2,0),(9,.4,5),'darkwood',.1); 
    for i in range(8):
        for j in range(4):
            b.box((-3.85+i*1.1,-.42,.35+j*1.15),(.95,.1,1),'wood',.03)
            if (i*3+j*5)%4: b.cyl((-3.85+i*1.1,-.55,.65+j*1.15),(-3.85+i*1.1,-.55,1.05+j*1.15),.05,.05,'brass',6); b.ball((-3.85+i*1.1,-.55,.6+j*1.15),(.15,.05,.15),'brass',8,5)
@prop
def Safe(b):
    b.box((0,0,.2),(2.8,2.6,3),'darksteel',.12); b.box((0,-1.3,.45),(2.3,.15,2.5),'steel',.06); b.cyl((0,-1.35,1.8),(0,-1.55,1.8),.42,.38,'brass',14); b.cyl((.8,-1.35,1.3),(.8,-1.7,1.3),.08,.08,'steel',8); legs(b,1.1,1,.25,.2,'black')
@prop
def ElevatorDoors(b):
    for x in(-1.5,1.5):
        b.box((x,0,0),(2.95,.3,9.8),'brass',.04)
        for z in(.6,3.7,6.8): b.box((x,-.17,z),(2.2,.08,2.6),'oldbrass',.04)
@prop
def ElevatorFrame(b):
    for x in(-3.4,3.4): b.box((x,0,0),(1.1,1.6,10.6),'darkwood',.1); b.box((x,-.75,0),(.5,.2,10.6),'brass',.04)
    b.box((0,0,9.9),(7.9,1.6,1.9),'darkwood',.1); b.cyl((0,-.7,10.4),(0,-.95,10.4),.05,.05,'brass',8)
    b.lathe([(1.25,0),(1.25,.12)],'brass',24,(0,-.8,10.4),Matrix.Rotation(math.pi/2,4,'X')@Matrix.Diagonal((1,1,1,1))); b.box((.3,-1,10.5),(.12,.08,.9),'black',.01,(0,.5,0))
    b.box((3.45,-.9,4),(.55,.15,1.2),'steel',.03); b.ball((3.45,-1,4.8),.13,'glowred',8,5); b.ball((3.45,-1,4.4),.13,'brass',8,5)
@prop
def BellPedestal(b):
    b.lathe([(3,0),(3,.5),(2.6,.7),(2.2,1),(1.9,2.6),(2.3,2.9),(2.4,3.2)],'darkwood',24); b.lathe([(2.05,1.5),(2.12,1.6),(2.05,1.7)],'brass',24)
    for k in range(5): a=k*2*math.pi/5; b.cyl((1.7*math.cos(a),1.7*math.sin(a),3.2),(1.7*math.cos(a),1.7*math.sin(a),3.28),.3,.3,'brass',10)
@prop
def Workbench(b):
    b.box((0,0,3),(8,3,.35),'lightwood',.08); legs(b,3.6,1.1,3,.3,'wood'); b.box((0,0,.9),(7.2,2.4,.2),'wood',.05); b.box((0,1.35,3.35),(8,.2,3),'wood',.05)
    for x,h in((-2.8,1.6),(-1.9,1.2),(-1,1.7)): b.cyl((x,1.2,4),(x,1.2,4+h),.1,.1,'darksteel',7); b.box((x,1.15,3.8),(.5,.2,.35),'steel',.04)
    b.box((2.6,-.3,3.35),(1.1,1.4,.8),'darksteel',.1); b.box((-2,-.4,3.35),(1.7,.9,.9),'red',.08); b.cyl((1,.4,3.35),(1,.4,4),.3,.3,'rust',10)
@prop
def VendingMachine(b):
    b.box((0,0,.2),(4.2,3,8.6),'darkred',.15); b.box((-.5,-1.5,2.8),(2.7,.12,5),'glass',.05); b.box((0,-1.52,8),(3.8,.1,.6),'glow',.03)
    for j in range(4):
        for i in range(4): b.cyl((-1.45+i*.63,-1.68,3+j*1.2),(-1.45+i*.63,-1.68,3.7+j*1.2),.2,.2,['teal','yellow','red','cream'][(i+j)%4],8)
    b.box((1.5,-1.55,3.6),(.75,.14,2.6),'darksteel',.04); b.box((-.4,-1.55,.9),(2.4,.14,1.1),'black',.04)
@prop
def DiningTable(b):
    b.lathe([(1.6,0),(1.6,.2),(.35,.5),(.35,2.7)],'darkwood',16); b.lathe([(3.15,1.7),(3.05,2.75),(2.95,2.95)],'cream',24); b.cyl((0,0,2.95),(0,0,3.9),.1,.08,'brass',8); b.cyl((0,0,3.9),(0,0,4.6),.12,.12,'cream',8)
    for k in range(4): a=k*math.pi/2; b.lathe([(.35,2.95),(.6,3.05)],'porcelain',12,(1.9*math.cos(a),1.9*math.sin(a),0))
@prop
def BuffetTable(b):
    b.box((0,0,0),(12,3.2,3),'cream',.12); b.box((0,0,3),(12.4,3.5,.2),'darkwood',.06)
    for x in(-4,0,4): b.lathe([(1.2,0),(1.2,.3),(1.1,.9),(.6,1.4),(.02,1.55)],'steel',16,(x,0,3.2)); b.ball((x,0,4.85),.15,'brass',8,6)
@prop
def KitchenCounter(b):
    b.box((0,0,.4),(8,2.8,2.7),'steel',.06); b.box((0,0,3.1),(8.3,3.1,.25),'steel',.05); b.box((0,.2,0),(7.8,2.4,.4),'black',.03)
    for x in(-2.7,0,2.7): b.box((x,-1.42,.6),(2.4,.1,2.3),'darksteel',.04); b.cyl((x-.7,-1.6,2.6),(x+.7,-1.6,2.6),.06,.06,'steel',6)
    b.box((-2.4,0,3.35),(1.8,1.2,.12),'lightwood',.03); b.box((-2.2,-.1,3.47),(1.4,.25,.05),'steel',.01,(0,0,.5))
@prop
def Stove(b):
    b.box((0,0,.2),(5,3,3.1),'darksteel',.08); b.box((0,-1.5,.6),(4.2,.14,1.9),'black',.05); b.cyl((-1.8,-1.75,2.3),(1.8,-1.75,2.3),.08,.08,'steel',7); b.box((0,1.35,3.3),(5,.25,1.3),'darksteel',.05)
    for x in(-1.2,1.2):
        for y in(-.7,.7): b.lathe([(.55,3.3),(.55,3.42),(.4,3.42)],'black',12,(x,y,0))
    b.lathe([(.7,0),(.75,1),(.65,1)],'steel',14,(1.2,.6,3.42))
@prop
def Fridge(b): b.box((0,0,.3),(4.4,3.2,8.4),'steel',.12); b.box((0,-1.6,.5),(4.1,.14,4.6),'steel',.05); b.box((0,-1.6,5.3),(4.1,.14,3.2),'steel',.05); [b.cyl((-1.6,-1.85,z),(-1.6,-1.85,z+1.6),.09,.09,'darksteel',7) for z in(2.8,5.7)]
@prop
def MetalShelf(b):
    legs(b,2.8,1,8,.12,'darksteel')
    for z in(.8,3,5.2,7.4): b.box((0,0,z),(6,2.2,.14),'steel',.03)
    for x,z,c,s in((-1.8,.94,'leather',1.5),(.9,.94,'grey',1.7),(-.8,3.14,'paper',1.4),(1.7,3.14,'red',1.1),(-1.7,5.34,'white',1.2),(.6,5.34,'lightwood',1.5)): b.box((x,0,z),(s,1.6,s*.9),c,.06)
@prop
def WashingMachine(b):
    b.box((0,0,.1),(3.6,3.4,4.4),'white',.12); b.lathe([(1.25,0),(1.25,.18),(1,.22)],'steel',20,(0,-1.7,2),Matrix.Rotation(math.pi/2,4,'X')); b.ball((0,-1.85,2),(.95,.16,.95),'glass',14,8); b.box((0,-1.72,3.7),(3.3,.08,.6),'darksteel',.02); b.ball((1.2,-1.8,4),.18,'brass',8,6)
@prop
def LaundryCart(b):
    b.box((0,0,.7),(4,2.6,2.9),'cream',.25); b.box((0,0,3.5),(4.3,2.9,.18),'steel',.05); b.ball((.3,0,3.6),(1.6,1,.75),'white',12,8)
    for x in(-1.7,1.7):
        for y in(-1,1): b.cyl((x,y-.1,.35),(x,y+.1,.35),.33,.33,'black',10); b.cyl((x,y,.35),(x,y,.9),.07,.07,'steel',6)
@prop
def Boiler(b):
    b.lathe([(2.4,.6),(2.6,1),(2.6,7),(2.2,8.2),(1,8.8),(.6,8.8)],'rust',20)
    for z in(1.6,4,6.4): b.lathe([(2.68,z),(2.72,z+.2),(2.68,z+.4)],'darksteel',20)
    legs(b,1.6,1.6,.9,.3,'darksteel'); b.cyl((0,-2.4,2.8),(0,-2.8,2.8),.85,.8,'darksteel',16); b.box((0,-2.85,2.6),(1,.1,.4),'glowred',.02)
    for x in(-.8,.8): b.cyl((x,-2.4,5.4),(x,-2.75,5.4),.4,.4,'cream',12)
    b.tube([(0,0,8.7),(0,0,10.5),(0,2,11),(0,3.4,11)],.45,'rust',10)
@prop
def Pipes(b):
    for z,r,c in((11.6,.4,'rust'),(12.6,.25,'steel'),(10.8,.2,'darksteel')):
        b.cyl((-7,-.6,z),(7,-.6,z),r,r,c,10); [b.cyl((x-.15,-.6,z),(x+.15,-.6,z),r*1.35,r*1.35,'darksteel',10) for x in(-5,0,5)]
@prop
def Bathtub(b):
    b.lathe([(.8,.7),(1.25,1),(1.45,2.5),(1.6,2.6),(1.3,2.5),(1.1,1.3),(.6,1.1)],'porcelain',20,(0,0,0),Matrix.Diagonal((2.2,1.05,1,1))); [b.ball((x,y,.4),(.25,.2,.45),'brass',8,6) for x in(-2,2) for y in(-.7,.7)]; b.tube([(3,0,2.4),(3,0,3.6),(2.5,0,3.7),(2.4,0,3.3)],.1,'brass',8)
@prop
def Toilet(b): b.lathe([(.6,0),(.45,.7),(.8,1.6),(.95,1.75),(.7,1.8)],'porcelain',16,(0,-.3,0),Matrix.Diagonal((1,1.25,1,1))); b.box((0,1.1,1.5),(1.9,.8,1.9),'porcelain',.15); b.lathe([(.95,1.78),(.9,1.95)],'darkwood',16,(0,-.3,0),Matrix.Diagonal((1,1.25,1,1)))
@prop
def SinkMirror(b):
    b.lathe([(.55,0),(.3,.4),(.3,2.4),(1.2,2.8),(1.3,3.1),(1,3.1),(.5,2.8)],'porcelain',16,(0,-1,0)); b.tube([(0,-.4,3),(0,-.4,3.6),(0,-1,3.6)],.08,'brass',7); b.box((0,-.1,4.4),(2.6,.18,3.4),'brass',.06); b.box((0,-.2,4.6),(2.2,.08,3),'steel',.02)
@prop
def Crate(b):
    b.box((0,0,0),(3,3,3),'lightwood',.03)
    for g in(-1,1):
        for z in(0,2.6): b.box((0,g*1.52,z),(3.1,.14,.4),'wood',.03); b.box((g*1.52,0,z),(.14,3.1,.4),'wood',.03)
        for x in(-1.35,1.35): b.box((x,g*1.52,.4),(.4,.14,2.2),'wood',.03)
@prop
def ExitSign(b): b.box((0,0,-1.6),(3.4,.35,1.3),'black',.05); [b.box((0,g*.19,-1.45),(3,.04,1),'glowred',.01) for g in(-1,1)]; [b.cyl((x,0,-.4),(x,0,0),.05,.05,'steel',6) for x in(-1.2,1.2)]
@prop
def FloorLamp(b): b.lathe([(1,0),(1,.15),(.12,.35),(.09,5.6)],'brass',14); b.lathe([(1.1,5.2),(.65,6.7)],'glow',16)
@prop
def BrokenVase(b):
    b.lathe([(.3,0),(.65,.5),(.6,.9)],'blue',12); rng=random.Random(8)
    for k in range(9): a=k*.7; r=.9+rng.random()*1.2; x,y=r*math.cos(a),r*math.sin(a); b.poly([(x,y,.03),(x+.35,y+.05,.05),(x+.12,y+.3,.16)],[(0,1,2)],'blue'); b.poly([(x,y,.02),(x+.35,y+.05,.04),(x+.12,y+.3,.15)],[(2,1,0)],'blue')
# --- things the player picks up
@prop
def Part1_Base(b): b.lathe([(1.5,0),(1.55,.15),(1.4,.3),(1.2,.32)],'darkwood',24); b.lathe([(1.25,.3),(1.2,.45)],'brass',24)
@prop
def Part2_Dome(b): b.lathe([(1.2,0),(1.25,.08),(1.15,.5),(.85,.95),(.4,1.2),(.15,1.25)],'brass',24)
@prop
def Part3_Clapper(b): b.cyl((0,0,.35),(0,0,1.5),.07,.07,'steel',8); b.ball((0,0,.35),.35,'brass'); b.lathe([(.2,1.35),(.2,1.5)],'steel',10)
@prop
def Part4_Spring(b): b.tube([(.35*math.cos(t*.6),.35*math.sin(t*.6),.08+t*.022) for t in range(64)],.07,'steel',6)
@prop
def Part5_Button(b): b.lathe([(.22,0),(.22,.4),(.5,.45),(.5,.6),(.3,.75),(.02,.8)],'brass',16)
@prop
def RoomKey(b): b.lathe([(.32,0),(.32,.08),(.2,.08),(.2,0),(.32,0)],'brass',14); b.box((.75,0,0),(.95,.1,.08),'brass',.02); [b.box((x,-.15,0),(.1,.25,.08),'brass',.02) for x in(.95,1.15)]; b.box((-.75,0,0),(.8,.5,.08),'darkred',.03)
@prop
def Flashlight(b): b.cyl((-.8,0,.2),(.5,0,.2),.16,.16,'black',12); b.cyl((.5,0,.2),(.85,0,.2),.17,.3,'darksteel',14); b.cyl((.85,0,.2),(.88,0,.2),.26,.26,'glowwhite',14); b.box((0,0,.34),(.25,.12,.06),'red',.01)
@prop
def FlashCamera(b): b.box((0,0,0),(1.2,.5,.8),'black',.06); b.cyl((0,-.25,.38),(0,-.55,.38),.28,.25,'darksteel',14); b.cyl((0,-.55,.38),(0,-.57,.38),.18,.18,'glass',12); b.box((.35,-.1,.8),(.4,.35,.35),'steel',.04); b.box((.35,-.29,.86),(.32,.04,.24),'glowwhite',.01)
@prop
def SodaCan(b): b.lathe([(.18,0),(.22,.06),(.22,.68),(.18,.75)],'red',12); b.lathe([(.225,.25),(.225,.5)],'cream',12)
