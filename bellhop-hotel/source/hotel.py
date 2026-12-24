"""Builds the whole hotel: shell from a floor plan, props placed by rule, layout + validation, exports.
usage: python hotel.py build | python hotel.py shot NAME"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,random,json,collections; from lib import *; import props
S=2 # grid cell, studs
# ---------------------------------------------------------------- floor plan: name,(x0,y0,x1,y1),height,wall,floor
R=[]
def room(n,x0,y0,x1,y1,wall,floor,h=14): R.append((n,(x0,y0,x1,y1),h,wall,floor))
for n,r in dict(South=(-84,0,84,12),North=(-84,96,84,108),West=(-84,12,-72,96),East=(72,12,84,96),Middle=(-6,12,6,96)).items(): room('Hall_'+n,*r,'hall','hall')
BED=[] # name, rect, door side, mirrored
for i,(x0,x1,side) in enumerate([(-72,-40,'W'),(-40,-6,'E'),(6,40,'W'),(40,72,'E')]):
    for j in range(3): BED.append((f'Room_{101+j*4+i}',(x0,12+28*j,x1,40+28*j),side,j%2==1))
def frame_of(rect,side,mir):
    x0,y0,x1,y1=rect
    def f(a,b):
        t=(y1-a) if mir else (y0+a); return ((x0+b) if side=='W' else (x1-b),t)
    return f
def lrect(f,a0,b0,a1,b1): p,q=f(a0,b0),f(a1,b1); return(min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1]))
for n,r,s,m in BED:
    room(n,*r,'bedroom','bedroom'); room(n.replace('Room','Bath'),*lrect(frame_of(r,s,m),16,0,28,12),'tile','tile')
room('Lobby',-30,-50,30,0,'hall','lobby',20); room('Office',-62,-32,-30,0,'bedroom','wood'); room('Storage',30,-32,62,0,'service','concrete')
room('Restaurant',-34,108,34,152,'hall','lobby',20); room('Kitchen',34,108,66,140,'tile','tile'); room('Laundry',-66,108,-34,140,'tile','tile')
room('BoilerRoom',-116,40,-84,68,'service','concrete'); room('SecretRoom',84,40,108,68,'secret','bedroom')
room('ElevatorA',-16,-60,-6,-50,'lift','wood'); room('ElevatorB',6,-60,16,-50,'lift','wood')
# doors: axis of the wall line ('x' = wall at constant x), line, start, end, height, kind
D=[]
def door(ax,line,a,b,h=10,kind='Door',n=''): D.append((ax,line,min(a,b),max(a,b),h,kind,n))
for n,r,s,m in BED:
    f=frame_of(r,s,m); p,q=f(4,0),f(10,0); door('x',p[0],p[1],q[1],n=n)
    p,q=f(16,4),f(16,10); door('y',p[1],p[0],q[0],n=n.replace('Room','Bath'))
for x,y in((-40,60),(40,60)): door('x',x,y,y+6,n='Connecting')
door('y',0,-8,8,12,'Arch'); door('y',108,-8,8,12,'Arch')
door('y',0,-50,-44,n='Office'); door('x',-30,-12,-6,n='Office'); door('y',0,44,50,n='Storage'); door('x',30,-12,-6,n='Storage')
door('x',34,120,126,n='Kitchen'); door('y',108,54,60,n='Kitchen'); door('x',-34,120,126,n='Laundry'); door('y',108,-60,-54,n='Laundry')
door('x',-84,50,56,n='BoilerRoom'); door('x',84,50,56,n='SecretRoom'); door('y',-50,-14,-8,kind='Lift',n='ElevatorA'); door('y',-50,8,14,kind='Lift',n='ElevatorB')
G={}; INFO={r[0]:r for r in R}
for n,(x0,y0,x1,y1),*_ in R:
    for x in range(x0,x1,S):
        for y in range(y0,y1,S): G[x,y]=n
def zone(n): return 'Halls' if n and n.startswith('Hall_') else n
def opening(ax,line,t):
    for d in D:
        if d[0]==ax and d[1]==line and d[2]<=t<d[3]: return d
def runs():
    """wall runs: (axis,line,side,t0,t1,region,opening)"""
    E=collections.defaultdict(dict)
    for (x,y),n in G.items():
        for ax,line,side,t,o in(('x',x,1,y,(x-S,y)),('x',x+S,-1,y,(x+S,y)),('y',y,1,x,(x,y-S)),('y',y+S,-1,x,(x,y+S))):
            if zone(G.get(o))!=zone(n): E[ax,line,side,zone(n)][t]=(n,opening(ax,line,t))
    out=[]
    for (ax,line,side,z),c in E.items():
        ts=sorted(c); s=p=ts[0]
        for t in ts[1:]+[None]:
            if t is None or t!=p+S or c[t][1]!=c[p][1]: out.append((ax,line,side,s,p+S,c[s][0],c[s][1])); s=t
            p=t
    return out
# ---------------------------------------------------------------- textures
def tex_set():
    rng=np.random.default_rng(11); T={}
    def wall(n,base,stripe,lower,rail,h=1024,w=512,motif=None,dirt=.35,panel=True):
        a=np.zeros((h,w,3)); yy,xx=np.mgrid[0:h,0:w]; z=yy/h*14; a[:]=np.array(base)/255
        if stripe is not None: a[((xx//64)%2==0)]=np.array(stripe)/255; a[(xx%64<4)]=np.array(rail)/255
        if motif:
            u=(xx%128-64)/64;v=((yy+((xx//128)%2)*64)%128-64)/64; m=np.abs(np.hypot(u,v*.75)-.42-.13*np.cos(4*np.arctan2(v,u)))<.055; a[m]=np.array(motif)/255; a[np.hypot(u,v)<.12]=np.array(motif)/255
        lo=z<4.2
        if panel:
            a[lo]=np.array(lower)/255; g=(np.sin(xx*.06+6*noise(rng,h,w,[(3,1),(8,.5)]))*.06+.97)[...,None]; a=np.where(lo[...,None],a*g,a)
            px=(xx%256)/256; f=lo&(z>.95)&(z<3.6)&(px>.1)&(px<.9); a[f]*=.82
            for e in((px>.1)&(px<.115),(z<1.02)): a[f&e]*=.5
            for e in((px>.885)&(px<.9),(z>3.52)): a[f&e]*=1.7
        a*=(1-dirt*.5+dirt*(noise(rng,h,w,[(3,1),(8,.8),(30,.5)])-.15))[...,None]*1.15
        a*=(1-.4*np.exp(-z/.9)-.35*np.exp(-(14-z)/1.2))[...,None]; T['wall_'+n]=save('wall_'+n,a)
    wall('hall',(30,84,78),(38,100,92),(84,42,22),(176,128,54)); wall('bedroom',(122,62,46),(134,72,52),(88,48,28),(140,86,52),motif=(166,102,62)); wall('secret',(74,22,84),(88,28,98),(30,16,30),(196,142,52),motif=(196,142,52))
    wall('service',(118,112,102),None,(0,0,0),(0,0,0),panel=False,dirt=.8); wall('lift',(120,82,36),(140,98,44),(74,38,20),(190,140,60))
    yy,xx=np.mgrid[0:1024,0:512]; a=np.ones((1024,512,3))*np.array((176,196,186))/255; z=yy/1024*14; a[z<6]=np.array((92,134,124))/255; a[(xx%64<4)|(yy%73<4)]=np.array((70,76,70))/255; a*=(.7+.4*noise(rng,1024,512,[(3,1),(9,.8),(30,.4)]))[...,None]; T['wall_tile']=save('wall_tile',a)
    S0=512; yy,xx=np.mgrid[0:S0,0:S0]; u=(xx-256)/256; v=(yy-256)/256; nz=noise(rng,S0,S0,[(4,1),(16,.7),(64,.7)])[...,None]
    def fl(n,a): T['floor_'+n]=save('floor_'+n,a*(.8+.45*nz))
    def carpet(c0,c1,c2):
        a=np.ones((S0,S0,3))*np.array(c0)/255; d=np.abs(u)+np.abs(v); a[np.abs(d-.8)<.05]=np.array(c1)/255; a[np.abs(d-.6)<.02]=np.array(c1)/255; r=np.hypot(u,v); th=np.arctan2(v,u); a[r<.3+.1*np.cos(8*th)]=np.array(c2)/255; a[r<.12]=np.array(c1)/255
        q=np.abs(np.abs(u)-1)+np.abs(np.abs(v)-1); a[q<.22]=np.array(c2)/255; a[q<.1]=np.array(c1)/255; return a
    fl('hall',carpet((116,16,26),(206,152,62),(30,72,70))); fl('bedroom',carpet((58,46,70),(120,92,84),(92,38,46)))
    k=((xx//256+yy//256)%2)[...,None]; a=np.where(k,np.array((196,182,154)),np.array((44,30,32)))/255; a=a*(.9+.25*noise(rng,S0,S0,[(5,1),(11,1),(22,1)])[...,None]); a[(xx%256<3)|(yy%256<3)]=.12; fl('lobby',a)
    k=((xx//128+yy//128)%2)[...,None]; a=np.where(k,np.array((186,194,186)),np.array((116,140,134)))/255; a[(xx%128<4)|(yy%128<4)]=.2; fl('tile',a)
    a=np.ones((S0,S0,3))*np.array((112,64,34))/255; a*=(.75+.4*rng.random((8,1,1)).repeat(64,0)); a[(yy%64<3)]=.05; fl('wood',a)
    fl('concrete',np.ones((S0,S0,3))*.42); fl('ceiling',np.ones((S0,S0,3))*np.array((186,172,144))/255*.8); return T
# ---------------------------------------------------------------- shell meshes
def quadbox(name,m,lo,hi,uvf):
    bm=bmesh.new(); uv=bm.loops.layers.uv.new('UVMap'); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=[lo[i] if v.co[i]<0 else hi[i] for i in range(3)]
    bm.normal_update()
    for f in bm.faces:
        for l in f.loops: l[uv].uv=uvf(l.vert.co,f.normal)
    me=bpy.data.meshes.new(name); 
    c=[(lo[i]+hi[i])/2 for i in range(3)]; bmesh.ops.translate(bm,verts=bm.verts,vec=[-q for q in c]); bm.to_mesh(me); bm.free(); me.materials.append(m); return me,c
def shell(MT,P,C):
    T=.5; k=0
    for ax,l,side,a,b,n,op in runs():
        _,_,H,w,_=INFO[n]; z0=0
        if op: z0=op[4]
        lo,hi=sorted((l,l+side*T)); 
        L,U=((lo,a,z0),(hi,b,H)) if ax=='x' else ((a,lo,z0),(b,hi,H))
        def uvf(co,nr,ax=ax,H=H): t=co.y if ax=='x' else co.x; return(t/8+(co.x if ax=='x' else co.y)*.02,co.z/H)
        me,c=quadbox(f'Wall_{k:03d}',MT['wall_'+w],L,U,uvf); link(f'Wall_{k:03d}_{n}',me,C['Walls'],c)
        if w in('hall','bedroom','secret','lift'):
            q=Build(); ln=b-a
            strips=[(H-.55,.55,.5),(H-.85,.3,.28)]+([] if op else [(0,.8,.22),(4.2*H/14-.1,.32,.3)])
            for z,h,dep in strips:
                o=l+side*(T+dep/2)
                q.box((o,(a+b)/2,z) if ax=='x' else ((a+b)/2,o,z),(dep,ln,h) if ax=='x' else (ln,dep,h),'wood' if z<H-1 else 'darkwood',.05)
            link(f'Trim_{k:03d}',q.mesh('Trim',MT['pal']),C['Trims'])
        k+=1
    for n,(x0,y0,x1,y1),H,w,f in R:
        fr=(x0,y0,x1,y1); t={'hall':12,'bedroom':8,'lobby':12,'tile':8,'wood':10,'concrete':16}[f]
        rects=[fr]
        if n.startswith('Room_'): # do not overlap the bathroom slab
            bx=INFO[n.replace('Room','Bath')][1]; ys=(y0,bx[1]) if bx[1]>y0 else (bx[3],y1); xs=(bx[2],x1) if bx[0]==x0 else (x0,bx[0]); rects=[(x0,ys[0],x1,ys[1]),(xs[0],bx[1],xs[1],bx[3])]
        for i,(a,b,c,d) in enumerate(rects):
            me,ct=quadbox('F',MT['floor_'+f],(a,b,-1),(c,d,0),lambda co,nr:((co.x-6)/t,co.y/t+.5)); link(f'Floor_{n}_{i}',me,C['Floors'],ct)
            me,ct=quadbox('C',MT['floor_ceiling'],(a,b,H),(c,d,H+1),lambda co,nr:(co.x/16,co.y/16)); link(f'Ceiling_{n}_{i}',me,C['Ceilings'],ct)
    # pilasters hide outside corners
    done=set()
    for x in range(-120,121,2):
        for y in range(-62,155,2):
            q=[zone(G.get(p)) for p in((x-2,y-2),(x,y-2),(x-2,y),(x,y))]
            if any(q.count(z)==3 for z in set(q) if z): 
                H=max(INFO[G[p]][2] for p in((x-2,y-2),(x,y-2),(x-2,y),(x,y)) if p in G); q=Build(); q.box((0,0,0),(1.5,1.5,H),'wood',.12); q.box((0,0,0),(1.9,1.9,1),'darkwood',.1); q.box((0,0,H-1.2),(1.9,1.9,1.2),'darkwood',.1); link(f'Pilaster_{x}_{y}',q.mesh('Pilaster',MT['pal']),C['Trims'],(x,y,0))
# ---------------------------------------------------------------- prop placement
LAY=[]; DIM={}
def yaw(d): return math.atan2(d[0],-d[1])
def put(n,x,y,d=(0,-1),z=0,room='',**tag): LAY.append(dict(prop=n,x=round(x,3),y=round(y,3),z=round(z,3),yaw=round(yaw(d),4),room=room,**tag))
def wallput(n,x,y,d,z=0,room='',gap=.55,**t):
    b=DIM[n][1][1]+gap; put(n,x+d[0]*b,y+d[1]*b,d,z,room,**t)
def furnish():
    rng=random.Random(5); arts=['PaintingBell','PaintingEyes','PaintingHotel']
    parts={'Room_103':'Part1_Base','Room_110':'Part3_Clapper','Laundry':'Part4_Spring','Kitchen':'Part5_Button','BoilerRoom':'Part2_Dome'}
    for ax,l,a,b,h,kind,n in D:
        m=(a+b)/2; p,d=((l,m),(1,0)) if ax=='x' else ((m,l),(0,-1))
        if kind=='Door':
            put('DoorFrame',*p,d,room=n)
            if n=='SecretRoom': put('Door',*p,d,room=n,locked=1); put('BoardedPlanks',l-1.05,m,(-1,0),1,n)
            elif n in('Room_106',): put('Door',*p,d,room=n,locked=1); put('BoardedPlanks',l-1.05 if l<0 else l+1.05,m,(1,0),.9,n)
            else: put('Door',*p,d,room=n)
        if kind=='Lift': put('ElevatorFrame',m,l+.8,(0,1),room=n); put('ElevatorDoors',m,l-.3,(0,1),room=n,broken=int(n[-1]=='B'))
    for i,(n,r,s,m) in enumerate(BED):
        f=frame_of(r,s,m); W,Dp=28,abs(r[2]-r[0]); o=f(0,0)
        def dr(a,b): p=f(a,b); return(p[0]-o[0],p[1]-o[1])
        into,out,rt,lf=dr(0,1),dr(0,-1),dr(1,0),dr(-1,0); conn=(r[1]==40)
        def w(nm,a,b,d,z=0,**k): wallput(nm,*f(a,b),d,z,n,**k)
        w('Bed',13,Dp,out,hide='under')
        for a in((7.2,18.8) if not conn else (18.8,)): w('Nightstand',a,Dp,out,search=1); p=f(a,Dp-1.8); put('TableLamp',*p,out,3,n,light='lamp')
        w('Wardrobe',0,17 if Dp==32 else 18,rt,hide='wardrobe'); v=i%3
        w('Dresser',W,19.5,lf,search=1); p=f(W-1.9,19.5); put('Television' if v!=1 else 'BrokenVase',*p,lf,3.95,n)
        if v==0: w('Armchair',24,Dp,out); 
        elif v==1: w('FloorLamp',25,Dp,out,light='lamp')
        else: w('Plant',25,Dp,out)
        w(arts[i%3],13,Dp,out,8.2); w(arts[(i+1)%3],W,26 if Dp>30 else 24,lf,6) ; put('CeilingLight',*f(13,18),out,14,n,light='ceiling')
        if v==2: put('Suitcase',*f(9,13),rt,0,n)
        p=f(8,Dp-8); B=n.replace('Room','Bath')
        wallput('Bathtub',*f(28,7.9),lf,0,B); wallput('SinkMirror',*f(19.2,0),into,0,B); wallput('Toilet',*f(24.5,0),into,0,B); put('CeilingLight',*f(22,6),out,14,B,light='bath')
        if n in parts: q=f(18.8,Dp-2.6); put(parts[n],*q,out,3,n,pickup=1) if 0 else put(parts[n],*f(W-1.9,17),lf,3.95,n,pickup=1)
    put('SodaCan',*[*frame_of(BED[4][1],'W',True)(26.1,22)],(0,-1),3.95,BED[4][0],pickup=1)
    # halls: sconces, lights, art, clutter
    def clear(ax,l,t,r=4.6): return all(not(d[0]==ax and d[1]==l and d[2]-r<t<d[3]+r) for d in D)
    for ax,l,sd,a,b in(('y',0,1,-84,84),('y',12,-1,-84,84),('y',96,1,-84,84),('y',108,-1,-84,84),('x',-84,1,0,108),('x',-72,-1,12,96),('x',84,-1,0,108),('x',72,1,12,96),('x',-6,1,12,96),('x',6,-1,12,96)):
        k=0; t=a+5
        while t<b-4:
            x,y=(l,t) if ax=='x' else (t,l); d=(sd,0) if ax=='x' else (0,sd); c=(x+d[0],y+d[1]); 
            solid=zone(G.get((math.floor((x-d[0])/2)*2,math.floor((y-d[1])/2)*2)))!='Halls'
            if clear(ax,l,t,3) and solid and not(abs(l)==84 and (t<13 or t>95)):
                if k%2==0: wallput('Sconce',x,y,d,6.6,'Halls',light='sconce')
                elif clear(ax,l,t,3.4): wallput(rng.choice(arts),x,y,d,5.6,'Halls')
            k+=1; t+=7
    for x in(-72,-48,-24,24,48,72): put('CeilingLight',x,6,(0,-1),14,'Halls',light='hall'); put('CeilingLight',x,102,(0,-1),14,'Halls',light='hall')
    for y in(26,54,82): [put('CeilingLight',x,y,(0,-1),14,'Halls',light='hall') for x in(-78,0,78)]
    for x in(-84,84):
        d=(1 if x<0 else -1,0)
        for y in(6,102): wallput('Window',x,y,d,4.6,'Halls'); wallput('Radiator',x,y,d,0,'Halls')
    for nm,x,y,d in(('LuggageCart',-3.6,48,(1,0)),('Suitcase',-81.8,86,(1,0)),('Plant',3.2,92,(0,-1)),('LuggageCart',62,3,(0,1)),('LaundryCart',-40,105.4,(0,-1)),('Crate',-81.6,34,(1,0)),('Plant',-81,72,(0,-1)),('Armchair',81.4,76,(-1,0)),('BrokenVase',30,98.6,(0,1)),('Suitcase',-28,2,(0,1)),('Chair',81,26,(-1,0)),('Plant',26,9,(0,-1))): put(nm,x,y,d,0,'Halls')
    for x in(-9.5,9.5): pass
    put('ExitSign',0,1.2,(0,1),14,'Halls',light='exit'); put('ExitSign',0,94,(0,1),14,'Halls',light='exit'); put('VendingMachine',14,9.6,(0,-1),0,'Halls',light='vending')
    # lobby
    L='Lobby'; put('BellPedestal',0,-22,(0,1),0,L,goal=1); [put('Column',x,y,(0,-1),0,L) for x in(-15,15) for y in(-10,-38)]
    put('ReceptionDesk',-20,-27,(1,0),0,L); wallput('KeyRack',-30,-27,(1,0),4.6,L); wallput('Safe',-30,-36.5,(1,0),0,L,search=1); wallput('Workbench',30,-27,(-1,0),0,L)
    put('Sofa',17,-19,(-1,0),0,L); put('CoffeeTable',11.8,-19,(0,-1),0,L); put('Armchair',11.8,-25,(0,1),0,L); wallput('Plant',27,-50,(0,1),0,L); wallput('Plant',-27,-50,(0,1),0,L); wallput('LuggageCart',21,-50,(0,1),0,L); wallput('VendingMachine',27,0,(0,-1),0,L,light='vending'); wallput('Sofa',-20,0,(0,-1),0,L)
    for y in(-14,-34): put('Chandelier',0,y,(0,-1),20,L,light='chandelier')
    for x,y,d in((-30,-18,(1,0)),(-30,-42,(1,0)),(30,-18,(-1,0)),(30,-42,(-1,0)),(-20,-50,(0,1)),(20,-50,(0,1)),(0,-50,(0,1)),(-14,0,(0,-1)),(14,0,(0,-1))): wallput('Sconce',x,y,d,8.6,L,light='sconce')
    wallput('PaintingEyes',30,-34.5,(-1,0),8.6,L); wallput('PaintingHotel',-20,0,(0,-1),9,L)
    for x in(-11,11): put('CeilingLight',x,-55,(0,-1),14,'Elevator',light='lift')
    # office / storage
    o='Office'; put('Desk',-46,-18,(0,-1),0,o,search=1); put('Chair',-46,-15,(0,-1),0,o); wallput('Wardrobe',-62,-24,(1,0),0,o,hide='wardrobe'); wallput('MetalShelf',-52,-32,(0,1),0,o); wallput('MetalShelf',-41,-32,(0,1),0,o); wallput('Armchair',-59,0,(0,-1),0,o); wallput('PaintingHotel',-62,-13,(1,0),6,o); put('TableLamp',-44.2,-17.6,(0,-1),3.15,o,light='lamp'); put('FlashCamera',-47.7,-18,(0,-1),3.15,o,pickup=1); wallput('KeyRack',-30,-23,(-1,0),4.5,o); put('CeilingLight',-46,-16,(0,-1),14,o,light='ceiling')
    o='Storage'; [put('Crate',x,y,(0,-1),z,o) for x,y,z in((58,-28,0),(54.6,-28.4,0),(57,-28.2,3),(59,-4,0))]; wallput('MetalShelf',62,-14,(-1,0),0,o); wallput('MetalShelf',62,-21,(-1,0),0,o); wallput('Wardrobe',36,-32,(0,1),0,o,hide='wardrobe'); put('LuggageCart',45,-26,(0,1),0,o); put('Suitcase',50,-17,(1,0),0,o,search=1); put('Suitcase',38,-19,(0,1),0,o,search=1); put('Flashlight',49,-22,(0,-1),0,o,pickup=1); put('CeilingLight',46,-16,(0,-1),14,o,light='ceiling')
    # restaurant
    o='Restaurant'
    for x in(-20,0,20):
        for y in(121,137):
            if x==0 and y==121: continue
            put('DiningTable',x,y,(0,-1),0,o)
            for dx,dy in((4.6,0),(-4.6,0),(0,4.6)): put('Chair',x+dx,y+dy,(-dx/4.6,-dy/4.6),0,o)
    wallput('BuffetTable',0,152,(0,-1),0,o); wallput('Plant',-30,152,(0,-1),0,o); wallput('Plant',30,152,(0,-1),0,o)
    for x in(-18,18): wallput('Window',x,152,(0,-1),6,o)
    for x,y in((-14,130),(14,130)): put('Chandelier',x,y,(0,-1),20,o,light='chandelier')
    for x,y,d in((-34,114,(1,0)),(-34,138,(1,0)),(34,114,(-1,0)),(34,138,(-1,0)),(-20,108,(0,1)),(20,108,(0,1))): wallput('Sconce',x,y,d,8.6,o,light='sconce')
    o='Kitchen'; [wallput('KitchenCounter',x,140,(0,-1),0,o) for x in(43,60)]; wallput('Stove',51.5,140,(0,-1),0,o); wallput('Fridge',66,134,(-1,0),0,o,hide='fridge'); wallput('MetalShelf',66,126,(-1,0),0,o); put('KitchenCounter',50,127,(0,-1),0,o); put(parts['Kitchen'],52,127,(0,-1),3.35,o,pickup=1); put('Crate',63.5,111,(0,1),0,o); wallput('Fridge',38,108,(0,1),0,o); [put('CeilingLight',x,124,(0,-1),14,o,light='ceiling') for x in(43,58)]
    o='Laundry'; [wallput('WashingMachine',-64+i*4.2,140,(0,-1),0,o) for i in range(5)]; wallput('MetalShelf',-66,126,(1,0),0,o); put('LaundryCart',-50,122,(1,0),0,o,hide='cart'); put('LaundryCart',-44,132,(0,-1),0,o,hide='cart'); wallput('Wardrobe',-42,108,(0,1),0,o,hide='wardrobe'); put(parts['Laundry'],-55.6,138,(0,-1),4.5,o,pickup=1); wallput('Pipes',-50,140,(0,-1),0,o); [put('CeilingLight',x,124,(0,-1),14,o,light='ceiling') for x in(-57,-43)]
    o='BoilerRoom'; put('Boiler',-110,61,(0,-1),0,o,light='boiler'); put('Boiler',-101,61,(0,-1),0,o); wallput('Pipes',-100,40,(0,1),0,o); wallput('Workbench',-108,40,(0,1),0,o); put(parts['BoilerRoom'],-107.5,42.2,(0,-1),3.35,o,pickup=1); put('Crate',-88,43,(0,-1),0,o); put('Crate',-88.2,65,(0,-1),0,o); wallput('MetalShelf',-97,40,(0,1),0,o); put('CeilingLight',-100,52,(0,-1),14,o,light='ceiling')
    o='SecretRoom'; wallput('Bed',108,54,(-1,0),0,o); [wallput('PaintingBell',x,68,(0,-1),6,o) for x in(90,96,102)]; [wallput('PaintingEyes',x,40,(0,1),6,o) for x in(90,96,102)]; wallput('FloorLamp',106,42,(-1,0),0,o,light='lamp'); put('RoomKey',106,60.9,(0,-1),.05,o,pickup=1); wallput('Dresser',96,68,(0,-1),0,o,search=1); put('Chandelier',95,54,(0,-1),14,o,light='chandelier')
def bbox(e):
    lo,hi=DIM[e['prop']]; c,s=math.cos(e['yaw']),math.sin(e['yaw']); q=[(x*c-y*s+e['x'],x*s+y*c+e['y']) for x in(lo[0],hi[0]) for y in(lo[1],hi[1])]
    return min(p[0] for p in q),min(p[1] for p in q),max(p[0] for p in q),max(p[1] for p in q),e['z']+lo[2],e['z']+hi[2]
def validate():
    bad=[]; solid=[]; NOBLOCK={'Door','DoorFrame','ElevatorDoors','ElevatorFrame','BrokenVase','TableLamp'}
    for e in LAY:
        b=bbox(e); 
        if e['prop'] in NOBLOCK or e.get('pickup') or b[4]>6.5: continue
        solid.append((e,b))
        z={zone(G.get((math.floor(x/2)*2,math.floor(y/2)*2))) for x in(b[0]+.05,b[2]-.05) for y in(b[1]+.05,b[3]-.05)}
        if len(z)>1 and e['prop']!='BoardedPlanks': bad.append(('through wall',e['prop'],e['room'],z))
    for i,(e,b) in enumerate(solid):
        for g,c in solid[i+1:]:
            if min(b[2],c[2])-max(b[0],c[0])>.15 and min(b[3],c[3])-max(b[1],c[1])>.15 and min(b[5],c[5])-max(b[4],c[4])>.15: bad.append(('overlap',e['prop'],g['prop'],e['room']))
        if e['prop']=='BoardedPlanks': continue
        for ax,l,a,q,h,k,n in D:
            r=(l-4,a+.3,l+4,q-.3) if ax=='x' else (a+.3,l-4,q-.3,l+4)
            if b[0]<r[2] and b[2]>r[0] and b[1]<r[3] and b[3]>r[1] and b[4]<9: bad.append(('blocks door',e['prop'],n))
    # flood fill, 1 stud cells, for the 4-stud-wide Bellhop
    for rad,who in((1,'player'),(1.75,'bellhop')):
        def free(x,y):
            for dx in(-rad,rad):
                for dy in(-rad,rad):
                    n=G.get((math.floor((x+dx)/2)*2,math.floor((y+dy)/2)*2))
                    if not n: return False
            return not any(b[0]-rad<x<b[2]+rad and b[1]-rad<y<b[3]+rad for _,b in solid if b[4]<9)
        def cell(x,y): return zone(G.get((math.floor(x/2)*2,math.floor(y/2)*2)))
        blk=[(a,l,s,t0,t1) for a,l,s,t0,t1,n,op in runs() if not op]
        def wall(x,y): return any((abs(x-l)<rad+.5 and t0-rad<y<t1+rad) if a=='x' else (abs(y-l)<rad+.5 and t0-rad<x<t1+rad) for a,l,s,t0,t1 in blk)
        seen={(0.5,-30.5)}; Q=[(0.5,-30.5)]; ok={}
        while Q:
            x,y=Q.pop()
            for p in((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if p in seen or p in ok: continue
                if free(*p) and not wall(*p): seen.add(p); Q.append(p)
                else: ok[p]=0
        got={cell(*p) for p in seen}; miss={zone(r[0]) for r in R}-got; print(who,'reaches',len(got),'zones, misses',sorted(miss))
        if who=='player': reach=seen
    for e in LAY:
        if e.get('search') or e.get('pickup') or e.get('hide') or e.get('goal'):
            b=bbox(e); g=min(math.hypot(max(b[0]-x,0,x-b[2]),max(b[1]-y,0,y-b[3])) for x,y in reach)
            if g>4.5: bad.append(('cannot reach',e['prop'],e['room'],round(g,1)))
    for b in bad: print('!!',*b)
    print('issues',len(bad),'| props',len(LAY)); return bad
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); pal=make_palette(); MT={'pal':mat('Palette',*pal,strength=5)}
    for k,im in tex_set().items(): MT[k]=mat(k,im,r=.35 if k in('floor_lobby','wall_tile','floor_tile') else .85)
    root=coll('HOTEL'); C={k:coll(k,root) for k in('Walls','Trims','Floors','Ceilings','Props')}; shell(MT,None,C)
    ME={}
    for n,f in props.P.items():
        b=Build(); f(b); me=ME[n]=b.mesh(n,MT['pal']); vs=[v.co for v in me.vertices]; DIM[n]=([min(v[i] for v in vs) for i in range(3)],[max(v[i] for v in vs) for i in range(3)])
    furnish(); bad=validate()
    for i,e in enumerate(LAY): 
        o=link(f"{e['prop']}_{i:03d}",ME[e['prop']],C['Props'],(e['x'],e['y'],e['z']),e['yaw'])
    st=sum(tris(o.data) for o in root.all_objects); print('objects',len(root.all_objects),'tris',st,'shell',sum(tris(o.data) for k in('Walls','Trims','Floors','Ceilings') for o in C[k].objects))
    json.dump(dict(layout=LAY,dims=DIM),open(ROOT+'/export/layout.json','w'),indent=0)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/source/hotel.blend',compress=True); return bad
LC=dict(sconce=(260,(1,.6,.28),(0,-1.6,1.2)),lamp=(200,(1,.62,.3),(0,-.9,2.2)),ceiling=(380,(1,.72,.45),(0,0,-1.6)),hall=(230,(1,.62,.32),(0,0,-1.6)),bath=(260,(.75,1,.9),(0,0,-1.6)),exit=(110,(1,.08,.04),(0,-1,-2)),vending=(200,(1,.7,.4),(0,-2.6,7)),chandelier=(1500,(1,.66,.34),(0,0,-7.4)),lift=(450,(1,.85,.6),(0,0,-1.6)),boiler=(700,(1,.16,.05),(0,-4,3)))
SH=dict(topdown=((0,46,430),(0,46,0),0,250),hall=((-60,6,5.4),(20,5.6,5.6),20,0),lobby=((7,-46,6.5),(-7,-14,6),18,0),bedroom=((-68.5,20,7),(-44,28,4),16,0),restaurant=((-30,111,9),(10,140,4),17,0),boiler=((-87,53,7),(-112,55,5),17,0),junction=((1.5,21,4.6),(-.5,60,6),24,0))
def guest(clip,t,pos,yaw):
    import bellhop
    M=bpy.data.materials['Palette']; C=coll('G'); arm,ob=bellhop.make(M,C); bellhop.setpose(arm,clip,t); arm.location=pos; arm.rotation_euler.z=yaw; return arm
GUEST=dict(hall=('Chase',.28,(-38,5.6,0),-math.pi/2),lobby=('Idle',.62,(-6,-28,0),.6),junction=('Dance',.12,(0,38,0),0),bedroom=('Walk',.2,(-60,31,0),-.9),boiler=('Idle',.62,(-101,50,0),1.3))
def shot(n,res=(1280,720),samples=28):
    bpy.ops.wm.open_mainfile(filepath=ROOT+'/source/hotel.blend'); lay=json.load(open(ROOT+'/export/layout.json'))['layout']; pos,tg,lens,orth=SH[n]
    for e in lay:
        if 'light' in e:
            if orth or math.hypot(e['x']-pos[0],e['y']-pos[1])>75: continue
            p,c,o=LC[e['light']]; a=e['yaw']; lamp((e['x']+o[0]*math.cos(a)-o[1]*math.sin(a),e['y']+o[0]*math.sin(a)+o[1]*math.cos(a),e['z']+o[2]),p,c)
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
    if n in GUEST: guest(*GUEST[n])
    if orth:
        bpy.data.collections['Ceilings'].hide_render=True; res=(1500,1440); 
        for o in bpy.data.collections['Props'].objects: 
            if o.name.startswith(('CeilingLight','Chandelier')): o.hide_render=True
        lamp((0,46,300),1.6,(1,.95,.88),kind='SUN',target=(12,60,0))
    cycles(samples,res,.6); bpy.context.scene.render.threads_mode='FIXED'; bpy.context.scene.render.threads=4; shoot(f'{ROOT}/previews/{n}.png',pos,tg if not orth else (pos[0],pos[1]+1e-4,0),lens or 50,orth or None)
if __name__=='__main__':
    if sys.argv[1]=='build': build()
    else: shot(sys.argv[2])
