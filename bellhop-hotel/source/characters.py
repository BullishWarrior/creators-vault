"""Story cast, Roblox R6 proportions (2 arm studs, 5 studs tall at scale 1), facing -Y.
python characters.py cast|town|hotel|mirror|neck|behind|theo|home OUT.png W H SAMPLES FACEDIR
python characters.py export - 0 0 0 FACEDIR   writes export/Cast.glb and roblox/story/CastLayout.lua"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,json,bmesh; from mathutils import Vector; from lib import *; import bellhop,hotel
mode,OUT,W,H,SPP,FD=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]),sys.argv[6]
if mode in('hotel','mirror','neck','behind','theo'): bpy.ops.wm.open_mainfile(filepath=ROOT+'/source/hotel.blend')
else:
    bpy.ops.wm.open_mainfile(filepath=ROOT+'/source/bellhop.blend')
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
addon_utils.enable('cycles'); sc=bpy.context.scene; C=bpy.data.collections.new('cast'); sc.collection.children.link(C); MT={}
def mat(c,rough=.7,emit=0,metal=0):
    k=(c,rough,emit,metal)
    if k in MT: return MT[k]
    v=[((int(c[i:i+2],16)/255+.055)/1.055)**2.4 if int(c[i:i+2],16)>10 else int(c[i:i+2],16)/255/12.92 for i in(0,2,4)]
    m=bpy.data.materials.new(c); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF'].inputs; q['Base Color'].default_value=(*v,1); q['Roughness'].default_value=rough; q['Metallic'].default_value=metal
    if emit: q['Emission Color'].default_value=(*v,1); q['Emission Strength'].default_value=emit
    MT[k]=m; return m
def facemat(skin,img):
    m=mat(skin).copy(); t=m.node_tree; N,L=t.nodes,t.links; B=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); cb=N.new('ShaderNodeCombineXYZ'); L.new(tc.outputs['Object'],sp.inputs[0])
    for i,(s,o) in enumerate(((0,cb.inputs[0]),(2,cb.inputs[1]))):
        a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=1/1.5; a.inputs[2].default_value=.5-.03*(s==2); L.new(sp.outputs[s],a.inputs[0]); L.new(a.outputs[0],o)
    im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(f'{FD}/{img}.png'); im.extension='CLIP'; L.new(cb.outputs[0],im.inputs[0])
    f=N.new('ShaderNodeMath'); f.operation='LESS_THAN'; f.inputs[1].default_value=0; L.new(sp.outputs[1],f.inputs[0]); g=N.new('ShaderNodeMath'); g.operation='MULTIPLY'; L.new(f.outputs[0],g.inputs[0]); L.new(im.outputs[1],g.inputs[1])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(g.outputs[0],x.inputs[0]); x.inputs[6].default_value=B.inputs['Base Color'].default_value; L.new(im.outputs[0],x.inputs[7]); L.new(x.outputs[2],B.inputs['Base Color']); return m
def obj(bm,m,par=None,loc=(0,0,0),rot=(0,0,0),bev=0,smooth=True):
    me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('p',me); C.objects.link(o); me.materials.append(m); o.parent=par; o.location=loc; o.rotation_euler=rot
    for p in me.polygons: p.use_smooth=smooth
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'; b.harden_normals=True
    return o
def box(par,loc,size,m,rot=(0,0,0),bev=.07,top=(1,1)):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: s=top if v.co.z>0 else(1,1); v.co=Vector((v.co.x*size[0]*s[0],v.co.y*size[1]*s[1],v.co.z*size[2]))
    return obj(bm,m,par,loc,rot,min(bev,min(size)*.45))
def ball(par,loc,size,m,rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=.5)
    for v in bm.verts: v.co=Vector([v.co[i]*size[i] for i in range(3)])
    return obj(bm,m,par,loc,rot)
def cyl(par,loc,r,h,m,rot=(0,0,0),r2=None,bev=.03,n=28):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h); return obj(bm,m,par,loc,rot,bev)
def ring(par,loc,R,r,m,rot=(0,0,0),sc3=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=32,minor_segments=10); o=bpy.context.object
    for c in o.users_collection: c.objects.unlink(o)
    C.objects.link(o); o.data.materials.append(m); o.parent=par; o.location=loc; o.rotation_euler=rot; o.scale=sc3
    for p in o.data.polygons: p.use_smooth=True
    return o
def lathe(r,h,c,n=48,k=9,keep=None):
    """rounded cylinder; keep(angle from the front 0..pi, z) drops the faces a hair cap must not cover"""
    P=[(0,-h/2)]+[(r-c+c*math.sin(i/k*math.pi/2),-h/2+c-c*math.cos(i/k*math.pi/2)) for i in range(k+1)]+[(r,-h/2+c+(h-2*c)*i/12) for i in range(1,12)]+[(r-c+c*math.cos(i/k*math.pi/2),h/2-c+c*math.sin(i/k*math.pi/2)) for i in range(k+1)]+[(0,h/2)]
    bm=bmesh.new(); V=[[bm.verts.new((a*math.sin(2*math.pi*j/n),-a*math.cos(2*math.pi*j/n),z)) for j in range(n)] for a,z in P]
    for i in range(len(P)-1):
        for j in range(n):
            q=[V[i][j],V[i][(j+1)%n],V[i+1][(j+1)%n],V[i+1][j]]; ce=sum((v.co for v in q),Vector())/4; an=abs(math.atan2(ce.x,-ce.y))
            if keep is None or keep(an,ce.z,ce.x): bm.faces.new(q)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); return bm
def emp(par,loc=(0,0,0),rot=(0,0,0)):
    e=bpy.data.objects.new('e',None); C.objects.link(e); e.parent=par; e.location=loc; e.rotation_euler=rot; return e
def hair(hd,m,line,back=-.45,side=-.1,tufts=(),r=.70):
    o=obj(lathe(r,1.42,.36,64,9,lambda a,z,x:z>(line+.05*math.sin(x*14) if a<1.0 else side if a<1.75 else back)),m,hd,(0,.03,.04)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.09; s.offset=-.3
    for x,z,l,w,t in tufts: # locks over the forehead
        cyl(hd,(x,-math.sqrt(max(.03,.70**2-x*x))-.0,z-l/2),.03,l,m,(-.10,t,0),w,.02,12).scale=(1,.55,1)
FACE={}
def person(name,skin,shirt,pants,shoe,sleeve=1.35,arms=((0,0),(0,0)),legs=(0,0),head=(0,0,0),lean=0,skirt=None):
    """arms = (swing forward, lift sideways) for his right arm (-x) and left arm (+x)"""
    root=emp(None); sk=mat(skin); up=emp(root,(0,0,2),(lean,0,0)); up['limb']='Torso'; root['limb']='Torso'; box(up,(0,0,1),(1.96,.98,2),mat(shirt),bev=.12)
    hd=emp(up,(0,0,2.62),head); hd['limb']='Head'; obj(lathe(.625,1.25,.27),facemat(skin,FACE.get(name,name)),hd); cyl(up,(0,0,2.02),.3,.2,sk); H=[]
    for i,g in enumerate((-1,1)):
        s,l=arms[i]; a=emp(up,(g*1.0,0,1.72),(-s,-g*l*.45,0)); a['limb']=('Right','Left')[i]+'Arm'; x=g*.5
        box(a,(x,0,-.72),(.92,.92,2),sk,bev=.13); box(a,(x,0,.30-sleeve/2),(.98,.98,sleeve),mat(shirt),bev=.12); H.append(emp(a,(x,0,-1.62)))
        g2=emp(root,(g*.5,0,2),(-legs[i],0,0)); g2['limb']=('Right','Left')[i]+'Leg'; box(g2,(0,0,-.86),(.96,.96,1.75),mat(pants),bev=.1); box(g2,(0,-.07,-1.79),(1.0,1.14,.42),mat(shoe),bev=.12); box(g2,(0,-.07,-1.95),(1.03,1.18,.12),mat('efe9dc'),bev=.04)
    return root,up,hd,H
def case(par,loc,size,c,rot=(0,0,0)):
    e=emp(par,loc,rot); w,d,h=size; box(e,(0,0,-h/2-.12),size,mat(c,.5),bev=.1); st=mat('3b2415',.5); g=mat('c9973a',.3,0,.9)
    for x in(-w*.3,w*.3): box(e,(x,0,-h/2-.12),(.14,d+.05,h+.04),st,bev=.03); box(e,(x,-d/2-.04,-.35),(.2,.05,.16),g,bev=.02)
    ring(e,(0,0,-.1),.24,.05,st,(math.pi/2,0,0),(1,1,.8)); return e
def torch(h,on): 
    e=emp(h,(0,-.1,-.15),(math.pi*.93,0,0)); cyl(e,(0,0,.35),.16,.9,mat('22252b',.4)); cyl(e,(0,0,.95),.16,.32,mat('f2b41c',.4),r2=.28); cyl(e,(0,0,1.12),.24,.03,mat('fff2c4',.3,6 if on else 1.5)); return e
# ---------------- the cast
def milo(**k):
    r,u,h,H=person('milo','e8b088','f0b323','2f4a78','d43d33',**k); y,dk=mat('f0b323'),mat('c98d10'); br=mat('5a2d14',.6)
    box(u,(0,-.5,.5),(1.15,.12,.62),dk,bev=.05); ring(u,(0,.08,2.02),.56,.17,y,(.12,0,0),(1,.95,1)); [cyl(u,(x,-.55,1.55),.035,.55,mat('fff6e0')) for x in(-.2,.2)]
    box(u,(0,.78,1.05),(1.5,.6,1.7),mat('2e8f86'),bev=.2); box(u,(0,1.12,.7),(1.05,.25,.75),mat('236f69'),bev=.1); [box(u,(x,-.02,1.1),(.2,1.1,1.86),mat('236f69'),bev=.05) for x in(-.66,.66)]
    hair(h,br,.36,-.5,.02,[(-.42,.52,.42,.17,.3),(-.12,.55,.42,.2,.35),(.2,.55,.36,.18,.45),(.45,.52,.32,.15,.2)]); [cyl(h,(x,yy,.82),.17,.36,br,(a,b,0),.02,.02,12) for x,yy,a,b in((-.2,0,.2,-.5),(.1,.1,-.3,.3),(.3,-.1,.2,.6),(-.05,-.2,.5,0))]; return r,H
def poppy(**k):
    r,u,h,H=person('poppy','e8b088','f5efe4','d9566f','8a4fc0',sleeve=.75,**k); p=mat('d9566f'); br=mat('5a2d14',.6)
    box(u,(0,0,.45),(2.03,1.05,1.0),p,bev=.1); box(u,(0,-.03,1.2),(1.2,1.04,.7),p,bev=.08); [box(u,(x,0,1.75),(.24,1.07,.65),p,bev=.05) for x in(-.55,.55)]; [cyl(u,(x,-.56,1.45),.09,.06,mat('ffd23e',.3),(math.pi/2,0,0)) for x in(-.55,.55)]; box(u,(0,-.55,1.1),(.6,.08,.42),mat('c23f58'),bev=.04)
    hair(h,br,.30,-.3,-.05,[(-.4,.45,.34,.19,.1),(-.14,.47,.34,.2,0),(.14,.47,.34,.2,0),(.4,.45,.34,.19,-.1)])
    for g in(-1,1): ring(h,(g*.74,.1,.35),.13,.07,mat('ffd23e'),(0,math.pi/2,0)); ball(h,(g*.98,.12,.12),(.46,.46,.85),br,(0,-g*.35,0))
    e=emp(H[1],(0,-.45,-.05),(math.pi/2+.3,0,.2)); w=mat('d8cfc2',.95); ball(e,(0,0,0),(.55,.45,.65),w); ball(e,(0,-.03,.48),(.5,.45,.45),w); [ball(e,(x,0,.88),(.15,.12,.55),w,(0,x*1.5,0)) for x in(-.12,.12)]; [ball(e,(x,-.26,.52),(.08,.05,.09),mat('111111',.2)) for x in(-.1,.1)]; ball(e,(0,-.26,.43),(.08,.06,.05),mat('d9566f')); [ball(e,(x,-.1,-.3),(.2,.3,.2),w) for x in(-.16,.16)]; [ball(e,(x,-.08,.1),(.16,.16,.35),w,(0,x*2,0)) for x in(-.3,.3)]; return r,H
def dad(**k):
    r,u,h,H=person('dad','dfa57c','2f7a4d','8a6b45','4a2b18',**k); w=mat('f3ead9')
    for z in(.45,1.2): box(u,(0,0,z),(1.99,1.01,.16),w,bev=.03)
    box(u,(0,0,1.88),(.95,1.02,.28),w,bev=.05); [box(u,(g*.2,-.53,1.84),(.36,.06,.22),w,(0,g*.5,0),.03) for g in(-1,1)]; cyl(u,(0,-.53,1.55),.05,.05,w,(math.pi/2,0,0))
    hair(h,mat('2c1a10',.6),.44,-.35,.05,[(-.36,.56,.24,.2,.7),(-.05,.58,.24,.22,.9),(.28,.56,.2,.18,1.0)]); return r,H
def mom(**k):
    r,u,h,H=person('mom','e8b088','2a9d9b','e8dcc3','b0452f',**k); hr=mat('7a2f16',.55); box(u,(0,-.02,1.0),(.8,1.0,1.98),mat('fff4e3'),bev=.05); [box(u,(g*.46,-.5,1.0),(.16,.1,1.98),mat('1f7f7d'),bev=.03) for g in(-1,1)]; ring(u,(0,-.02,2.0),.46,.05,mat('e9b93a',.3,0,.9),(.35,0,0))
    hair(h,hr,.42,-.7,-.55,[(-.44,.55,.5,.2,.35),(-.22,.58,.38,.2,.6),(.34,.57,.48,.24,-.45),(.1,.6,.3,.2,-.6)]); ball(h,(0,.28,.86),(.72,.68,.6),hr); ring(h,(0,.22,.68),.26,.07,mat('ffd23e')); [ball(h,(g*.7,-.06,-.28),(.12,.12,.16),mat('e9b93a',.3,0,.9)) for g in(-1,1)]
    return r,H
def theo(**k):
    r,u,h,H=person('theo','7a4a2c','3f62c4','39404d','f2f2f2',**k); rd=mat('c93b34'); box(u,(0,-.02,1.0),(.9,1.0,1.97),mat('e9e9ee'),bev=.05); [box(u,(g*.5,-.5,1.0),(.14,.1,1.97),mat('e8e8ee'),bev=.03) for g in(-1,1)]
    hair(h,mat('171010',.8),.32,-.35,-.05,[]); obj(lathe(.76,.85,.34),rd,h,(0,.03,.62)); ring(h,(0,.03,.30),.72,.13,mat('a32a25')); ball(h,(0,.03,1.12),(.36,.36,.34),mat('f3ead9',.95))
    ring(u,(0,-.12,1.62),.62,.05,mat('1a1a1e'),(1.0,0,0),(1,1.15,1)); box(u,(0,-.72,1.05),(.72,.36,.5),mat('1f2127',.4),bev=.06); cyl(u,(0,-.96,1.05),.18,.2,mat('3a3d46',.3),(math.pi/2,0,0)); cyl(u,(0,-1.07,1.05),.12,.03,mat('5fb4ff',.1,.8),(math.pi/2,0,0)); return r,H
def vesper(**k):
    r,u,h,H=person('vesper','d9c6bb','4a1d4f','2b1130','14090f',**k); p,g,gy=mat('4a1d4f'),mat('d9a63a',.3,0,.9),mat('b9b6bf',.5); bl=mat('1a0b1e')
    box(r,(0,0,1.1),(2.7,1.75,1.95),mat('3c1541'),bev=.14,top=(.76,.62)); box(r,(0,0,.24),(2.76,1.8,.16),g,bev=.04); box(u,(0,0,.1),(2.04,1.06,.24),bl,bev=.05); box(u,(0,-.53,.1),(.36,.08,.3),g,bev=.04)
    ring(u,(0,0,2.02),.46,.12,mat('f0e6d8')); ball(u,(0,-.55,1.72),(.3,.16,.36),mat('9c1230',.15)); ring(u,(0,-.55,1.72),.17,.035,g,(math.pi/2,0,0),(1,1.2,1)); [cyl(u,(0,-.53,z),.06,.06,g,(math.pi/2,0,0)) for z in(.5,.85,1.2)]
    [box(u,(x*1.02,0,1.85),(.75,1.12,.36),p,bev=.15) for x in(-1.2,1.2)]
    hair(h,gy,.40,-.6,-.3,[(-.36,.56,.5,.26,.75),(.36,.56,.5,.26,-.75)]); ball(h,(0,.1,.92),(.95,.9,.75),gy); ball(h,(0,.12,1.34),(.55,.52,.42),gy); cyl(h,(0,-.02,.98),.03,1.5,g,(0,math.pi/2-.35,0)); [ball(h,(x*.72,-.02,.98+x*.26),(.13,.13,.13),mat('9c1230',.15)) for x in(-1,1)]
    e=emp(H[0],(0,-.62,.1),(0,0,0)); ring(e,(0,0,-.1),.18,.035,g,(math.pi/2,0,0)); cyl(e,(0,0,-.62),.045,.75,g); box(e,(.12,0,-.9),(.2,.06,.1),g,bev=.01); box(e,(.12,0,-.74),(.16,.06,.09),g,bev=.01); box(e,(-.34,0,-.5),(.4,.09,.62),mat('9c1230',.4),(0,.25,0),.04); return r,H
def put(ch,x,y,yaw,s): r=ch[0]; r.location=(x,y,0); r.rotation_euler=(0,0,yaw); r.scale=(s,)*3; return ch
def carry(ch,i,size,c,fwd=0): # a suitcase hangs straight down whatever the arm does
    s=ch[0].scale[0]; bpy.context.view_layer.update(); p=ch[1][i].matrix_world@Vector((0,0,-.1)); e=case(None,p,size,c,(0,0,ch[0].rotation_euler[2]+math.pi/2)); return e
def guy(x,y,yaw,p):
    bellhop.ANIM.clear(); a,o=bellhop.make(bpy.data.materials['Palette'],coll('G')); bellhop.pose(a,p); a.location=(x,y,0); a.rotation_euler=(0,0,yaw); return a
def camera(p,t,lens):
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera=c; c.data.lens=lens; c.data.clip_start=.05; c.data.clip_end=900; c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); return c
def sun(rot,e,c,ang=.05):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=c; l.angle=ang; o=bpy.data.objects.new('s',l); o.rotation_euler=rot; sc.collection.objects.link(o)
def world(c,s): w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background'].inputs; b[0].default_value=(*c,1); b[1].default_value=s; return w
if mode=='cast':
    world((.75,.80,1),.45); fl=mat('c8a27a',.9); bm=bmesh.new(); V=[[bm.verts.new((x,y,z)) for x in(-60,60)] for y,z in[(-40,0),(6,0)]+[(6+8*math.sin(i/12*math.pi/2),8-8*math.cos(i/12*math.pi/2)) for i in range(1,13)]+[(14,50)]]
    for i in range(len(V)-1): bm.faces.new((V[i][0],V[i][1],V[i+1][1],V[i+1][0]))
    obj(bm,mat('3f7f6a',.95))
    put(milo(arms=((2.5,.25),(0,.12)),legs=(.12,-.1),head=(0,.08,0)),-6.6,0,.12,.88); put(poppy(arms=((.2,.35),(1.0,-.05)),head=(0,-.1,0)),-3.9,-.5,.08,.66)
    d=put(dad(arms=((0,.12),(.1,.10)),legs=(-.05,.05)),-.95,.2,.04,1.0); carry(d,0,(1.7,.6,1.25),'8c4a2a'); put(mom(arms=((.1,.12),(1.1,-.45)),head=(0,.08,.1)),2.25,.1,-.02,.96)
    torch(put(theo(arms=((1.25,.05),(.1,.12)),legs=(.1,-.12),head=(0,-.07,0)),5.2,-.2,-.08,.88)[1][0],1); put(vesper(arms=((1.15,-.2),(.9,-.45)),head=(0,.05,.12)),8.9,.5,-.16,1.12)
    lamp((-9,-14,13),2600,(1,.88,.74),r=3); lamp((13,-12,8),1300,(.72,.82,1),r=4); lamp((0,7,12),900,(1,.8,.6),r=3); camera((1.1,-27,4.2),(1.1,0,2.95),46); ex=.95
if mode in('town','home'):
    w=world((1,.55,.32),.55); t=w.node_tree; N,L=t.nodes,t.links; tc=N.new('ShaderNodeTexCoord'); s=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeValToRGB'); L.new(tc.outputs['Generated'],s.inputs[0]); L.new(s.outputs[2],r.inputs[0]); L.new(r.outputs[0],N['Background'].inputs[0]); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(1,.42,.14,1); e[1].position=.45; e[1].color=(.12,.25,.62,1); q=e.new(.16); q.color=(.95,.42,.36,1); N['Background'].inputs[1].default_value=.75
    box(None,(0,60,-.6),(400,260,1),mat('5c9a48',.95),bev=.01); box(None,(0,-6,-.1),(400,15,.12),mat('4a4d55',.9),bev=.01); [box(None,(x,-10,-.03),(3,.35,.05),mat('f3e9c8'),bev=.01) for x in range(-60,60,7)]; box(None,(0,4.4,-.02),(400,5.6,.3),mat('c9c0b0',.9),bev=.05)
    def house(x,y,w,h,c,rf,dr):
        box(None,(x,y,h/2),(w,10,h),mat(c,.85),bev=.05); bm=bmesh.new(); a=w/2+.9; V=[bm.verts.new(p) for p in((x-a,y-6,h),(x+a,y-6,h),(x,y-6,h+w*.42),(x-a,y+6,h),(x+a,y+6,h),(x,y+6,h+w*.42))]; [bm.faces.new([V[i] for i in f]) for f in((0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1))]; obj(bm,mat(rf,.8),smooth=False)
        wt=mat('fbf5e8'); box(None,(x,y-5.1,2.6),(2.7,.3,5.2),wt,bev=.05); box(None,(x,y-5.25,2.5),(2.1,.3,4.8),mat(dr,.5),bev=.05); ball(None,(x+.7,y-5.5,2.4),(.25,.25,.25),mat('d9a63a',.3,0,.9)); box(None,(x,y-6,.3),(3.6,2,.5),mat('b9b0a2'),bev=.05)
        for X,Z in((-w*.32,3.3),(w*.32,3.3),(-w*.32,h-2.2),(w*.32,h-2.2),(0,h-2.2)): box(None,(x+X,y-5.05,Z),(2.5,.25,2.5),wt,bev=.04); box(None,(x+X,y-5.12,Z),(2.05,.25,2.05),mat('ffcf7a',.3,1.6),bev=.02); box(None,(x+X,y-5.2,Z),(.14,.25,2.1),wt,bev=.01); box(None,(x+X,y-5.2,Z),(2.1,.25,.14),wt,bev=.01)
        box(None,(x+w*.28,y+1,h+w*.35),(1.5,1.5,4),mat('9c5a44'),bev=.05)
    for x,w_,h_,c,rf,dr in((-37,13,10.5,'e7c7a0','6b3f36','3f6f8c'),(-19,14,11,'8fb8c9','4a4f63','c9533f'),(0,14,11.5,'f2d79a','a8483a','2f7a5a'),(19,14,10.5,'d99a8c','5a4252','f0b323'),(37,13,11.5,'a9c79a','6b4a36','8a4fc0')): house(x,21,w_,h_,c,rf,dr)
    for x,y in((-28,17),(-9.6,14),(9.6,14.5),(28.4,17),(-46,14),(46,14)): cyl(None,(x,y,2.4),.55,5,mat('6b4528')); [ball(None,(x+a,y+b,6.2+c),(s,s,s*.9),mat('4f8f3a' if c<1 else '64a848',.95)) for a,b,c,s in((0,0,0,5),(1.5,-.5,-.5,3.4),(-1.6,.2,-.3,3.6),(.2,0,2,3.6))]
    for x in(-14.2,14.4): cyl(None,(x,2.4,4.5),.14,9,mat('2b2e36',.4)); ball(None,(x,2.4,9.2),(1,1,1.1),mat('ffe2a0',.3,5))
    # the car, packed for the move
    k=emp(None,(6.6,-2.6,0),(0,0,.0)); r_=mat('c8402f',.25); box(k,(0,0,1.7),(10.4,4.6,1.7),r_,bev=.35); box(k,(.7,0,3.35),(6.8,4.2,1.9),r_,bev=.3,top=(.82,.88)); gl=mat('243746',.08)
    for x,w_ in((-1.05,2.5),(1.95,2.7)): box(k,(x,-2.0,3.35),(w_,.2,1.25),gl,(-.13,0,0),.08)
    [(cyl(k,(x,y,.95),.98,.7,mat('1d1e22',.8),(math.pi/2,0,0),bev=.1),cyl(k,(x,y-.3,.95),.5,.2,mat('c9ccd2',.25,0,.9),(math.pi/2,0,0))) for x in(-3.2,3.2) for y in(-2.05,2.05)]
    box(k,(0,-2.33,1.75),(10.2,.08,.18),mat('f3ead9',.3),bev=.02); [box(k,(-5.2,y,1.9),(.15,.9,.5),mat('fff0c0',.2,2),bev=.05) for y in(-1.5,1.5)]; box(k,(.45,-2.36,2.25),(.6,.1,.14),mat('c9ccd2',.25,0,.9),bev=.03)
    for x,y,s,c in((-1.2,0,(2.2,3,1.5),'8c5a30'),(1.2,-.3,(2.2,2.4,1.1),'2e8f86'),(3,0,(1.2,2.8,1.7),'c79a5c'),(1.1,-.2,(1.7,2,.8),'d9a63a')): box(k,(x,y,4.4+s[2]/2+(1.1 if c=='d9a63a' else 0)),s,mat(c,.7),bev=.1)
    for x in(-1.2,1.2,3): box(k,(x,0,4.95),(.12,3.6,1.55),mat('2b1c12'),bev=.02)
    if mode=='home':
        FACE.update(dad='dad_creepy',poppy='poppy_scared',milo='milo_scared',mom='mom_scared'); [bpy.data.objects.remove(o) for o in list(C.objects) if o.type=='MESH' and abs(o.location.x)<1.2 and 14.5<o.location.y<16.8 and o.location.z<3 and o.location.z>1]; box(None,(0,15.92,2.6),(2.6,.05,5),mat('140c0a',.9),bev=.01); box(None,(-2.2,15.2,2.6),(.15,2.2,4.9),mat('2f7a5a',.5),bev=.03)
        dd=dad(arms=((1.2,-.5),(1.6,.5)),head=(0,.3,0)); put(dd,0,14.1,0,1.0); hd=[o for o in C.objects if o.get('limb')=='Head'][-1]; rr=mat('9c1a22'); cyl(hd,(0,0,.98),.52,.62,rr,r2=.47); cyl(hd,(0,0,.74),.535,.12,mat('d9a63a',.3,0,.9)); ball(hd,(0,0,1.32),(.18,.18,.18),mat('d9a63a',.3,0,.9))
        put(poppy(arms=((1.3,.1),(1.0,-.05))),.6,8.6,math.pi,.66); put(milo(head=(0,0,.4)),-3.4,6.6,math.pi-.3,.88); put(mom(arms=((.2,.2),(1.3,-.2)),head=(0,0,-.5)),3.9,6.2,math.pi+.35,.96)
        lamp((0,12.2,8.5),240,(1,.62,.3),r=.3); lamp((0,10,1.2),60,(1,.35,.2),r=.4); w.node_tree.nodes['Background'].inputs[1].default_value=.16; e[0].color=(.35,.12,.18,1); q.color=(.12,.10,.26,1); e[1].color=(.02,.03,.10,1)
    if mode=='town': d=put(dad(arms=((0,.12),(1.9,.55)),legs=(.1,-.1),head=(0,0,-.35)),-1.0,-5.6,.25,1.0); carry(d,0,(1.7,.6,1.25),'8c4a2a'); put(mom(arms=((.2,.1),(1.15,-.3)),head=(0,.08,-.3)),-4.0,-4.4,.15,.96)
    if mode=='town': m=put(milo(arms=((-.25,.1),(.35,.1)),legs=(.4,-.4),head=(.02,0,-.25)),-6.6,-6.2,.35,.88); carry(m,0,(1.4,.55,1.05),'3f62c4'); put(poppy(arms=((2.7,.3),(1.0,-.05)),legs=(.1,-.1),head=(-.05,.1,0)),-2.55,-7.6,.1,.66)
    if mode=='town': put(theo(arms=((2.8,.25),(.1,.1)),head=(0,.1,.3)),-10.6,-3.6,.45,.88)
    if mode=='town': sun((math.radians(58),0,math.radians(-48)),3.6,(1,.72,.46)); camera((-2.8,-25,3.9),(-1.2,0,4.6),32); ex=.0
    else: sun((math.radians(50),0,math.radians(30)),.5,(.5,.6,1)); camera((-.9,-3.5,4.4),(.1,14,4.3),36); ex=.6
if mode=='hotel':
    for e in json.load(open(ROOT+'/export/layout.json'))['layout']:
        if 'light' in e and -1<e['y']<13 and e['x']<34:
            p,c,o=hotel.LC[e['light']]; q=e['yaw']; lamp((e['x']+o[0]*math.cos(q)-o[1]*math.sin(q),e['y']+o[0]*math.sin(q)+o[1]*math.cos(q),e['z']+o[2]),p*1.25,c)
    world((1,.55,.32),.05); B=-math.pi/2 # they walk toward -x, the way the camera looks back at them
    d=put(dad(arms=((0,.10),(.2,.1)),legs=(.35,-.35),head=(0,0,.35)),-45.6,8.15,B,1.0); carry(d,0,(1.7,.6,1.25),'8c4a2a'); put(mom(arms=((.1,.1),(1.1,-.4)),legs=(-.25,.25),head=(0,0,-.35)),-46.2,2.6,B,.96)
    m=put(milo(arms=((-.3,.1),(.35,.1)),legs=(-.4,.4),head=(0,0,.15)),-49.6,6.35,B,.88); put(poppy(arms=((.1,.2),(1.0,-.05)),legs=(.3,-.3),head=(-.1,0,-.4)),-50.6,4.3,B,.66); put(vesper(arms=((1.15,-.2),(.9,-.45)),head=(0,.0,.1)),-43.6,10.0,B+.15,1.12); torch(put(theo(arms=((1.35,0),(.1,.12)),legs=(.35,-.35),head=(0,.0,-.3)),-50.2,9.3,B,.88)[1][0],1)
    guy(-38.5,4.9,B,bellhop.idle(.0) if hasattr(bellhop,'idle') else bellhop.chase(0)); lamp((-57,5,9),420,(1,.82,.62),r=1.5); lamp((-42.5,4.9,10.5),260,(1,.6,.35),r=.6); camera((-61.5,6.0,5.0),(-46,6.05,4.25),29); ex=.7
def lights(room):
    for e in json.load(open(ROOT+'/export/layout.json'))['layout']:
        if 'light' in e and room(e):
            p,c,o=hotel.LC[e['light']]; q=e['yaw']; lamp((e['x']+o[0]*math.cos(q)-o[1]*math.sin(q),e['y']+o[0]*math.sin(q)+o[1]*math.cos(q),e['z']+o[2]),p*1.25,c)
    world((1,.55,.32),.05)
W_=math.pi/2 # yaw that faces +x; -W_ faces -x
if mode in('mirror','neck'):
    lights(lambda e:e['room'] in('Bath_101',)); import dances; lamp((-66,30,12),160,(.75,1,.9),r=.5)
    if mode=='mirror':
        FACE['poppy']='poppy_scared'; box(None,(-70.86,31.2,6.1),(.02,2.2,3),mat('f4f8f6',.02,0,1),bev=.001); put(poppy(arms=((.1,.1),(1.0,-.05)),head=(-.15,0,0)),-68.6,30.7,-W_,.66); guy(-62.6,31.9,-W_,dances.swat(.12,bellhop.BB)); camera((-64.4,30.9,5.6),(-71,31.25,5.2),30); ex=.9
    else:
        FACE['poppy']='poppy_scared'; put(poppy(arms=((.1,.1),(1.0,-.05)),head=(-.2,0,0)),-68.0,32.6,W_,.66); p=bellhop.idle(.1); a=guy(-62.4,32.4,W_,p); pb=a.pose.bones['Head']; from mathutils import Matrix; M=pb.matrix.copy(); t=Matrix.Translation(M.translation); pb.matrix=t@Matrix.Rotation(math.radians(155),4,'Z')@t.inverted()@M; camera((-69.9,30.9,3.4),(-62.6,32.3,6.3),24); ex=.9
if mode=='behind':
    lights(lambda e:e['room'] in('Lobby',)); lamp((-3,-42,9),500,(1,.82,.62),r=1.5); FACE.update(milo='milo_scared',mom='mom_scared'); Y=math.pi*0
    put(poppy(arms=((1.5,.1),(1.0,-.05)),head=(0,0,.0)),-4,-31.5,0,.66); put(milo(head=(0,0,-.5)),-7.2,-30.6,.25,.88); put(mom(arms=((.1,.1),(1.1,-.4)),head=(0,0,.5)),-.8,-30.4,-.2,.96); put(theo(arms=((.1,.1),(.1,.1)),head=(0,0,.15)),-10.4,-30.8,.3,.88); d=put(dad(head=(0,0,.2)),2.6,-30.0,-.3,1.0)
    guy(-4.0,-25.5,0,bellhop.idle(.3)); lamp((-4,-29,12),260,(1,.7,.45),r=.6); camera((-4.6,-46,4.6),(-3.9,-28,4.7),34); ex=.75
if mode=='theo':
    lights(lambda e:30<e['y']<80 and -8<e['x']<8); import dances; put(theo(arms=((.1,.1),(1.5,-.1)),head=(0,0,0)),2.7,44.5,math.pi+.25,.88); guy(-.9,55,0,dances.swat(.12,bellhop.BB)); FACE['milo']='milo_scared'; lamp((0,48,11),420,(1,.7,.42),r=.8); camera((1.0,36.5,5.2),(.3,54,4.9),30); ex=.75
if mode=='export':
    import numpy as np; root_=ROOT+'/export/Cast.glb'; out=[]; L={}; X=0
    def to_mesh(o):
        dg=bpy.context.evaluated_depsgraph_get(); n=bpy.data.objects.new('x',bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)); C.objects.link(n); n.matrix_world=o.matrix_world.copy(); return n
    def limb(o):
        while o: 
            if 'limb' in o: return o['limb'],o
            o=o.parent
    for name,fn,sc_ in(('Milo',milo,.88),('Poppy',poppy,.66),('Dad',dad,1.0),('Mom',mom,.96),('Theo',theo,.88),('Vesper',vesper,1.12)):
        k=name.lower(); A=np.zeros((1024,1024,4),np.float32); A[...,3]=1; sw={}; J={}; G={}
        for var in('',) if name=='Vesper' else('','_scared'):
            FACE[k]=k+var; before=set(C.objects); r,H=fn(); r.scale=(sc_,)*3; bpy.context.view_layer.update(); new=[o for o in C.objects if o not in before]
            for o in new:
                if o.type!='MESH': continue
                l,e=limb(o)
                if var: 
                    if l!='Head': continue
                    l='HeadScared'
                J[l]=e.matrix_world.translation.copy(); n=to_mesh(o); me=n.data; m=o.data.materials[0]; col=tuple(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value)[:3]; isface=any(x.type=='TEX_IMAGE' for x in m.node_tree.nodes)
                if len(me.polygons)>500 and not isface: d=n.modifiers.new('d','DECIMATE'); d.ratio=max(.3,300/len(me.polygons)); n2=to_mesh(n); bpy.data.objects.remove(n); n=n2; me=n.data
                i=sw.setdefault(col,len(sw)); u0,v0=(i%16+.5)/16,1-(i//16+.5)/16
                while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
                uv=me.uv_layers.new(name='UVMap').data; q=(0 if not var else .5)
                for p in me.polygons:
                    f=isface and all(me.vertices[v].co.y<-.02 for v in p.vertices) and abs(p.normal.z)<.9
                    for li in p.loop_indices:
                        c=me.vertices[me.loops[li].vertex_index].co; uv[li].uv=(q+.5*min(max(c.x/1.5+.5,.01),.99),.5*min(max(c.z/1.5+.47,.01),.99)) if f else (u0,v0)
                if isface: # face picture over skin, bottom half of the sheet
                    im=bpy.data.images.load(f'{FD}/{k}{var}.png',check_existing=False); im.scale(512,512); B=np.array(im.pixels[:],np.float32).reshape(512,512,4); sk=np.array([12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055 for c in col]); x0=0 if not var else 512; A[0:512,x0:x0+512,:3]=B[...,:3]*B[...,3:]+sk*(1-B[...,3:])
                G.setdefault(l,[]).append(n)
            for o in new: bpy.data.objects.remove(o)
        assert len(sw)<=128
        for col,i in sw.items(): x,y=i%16*64,1024-(i//16+1)*64; A[y:y+64,x:x+64,:3]=[12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055 for c in col]
        im=bpy.data.images.new(name+'_sheet',1024,1024); im.pixels=A.ravel(); im.pack(); m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; b=m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75; D={}; tot=0
        for l,obs in G.items():
            bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]
            if len(obs)>1: bpy.ops.object.join()
            o=bpy.context.object; me=o.data; me.transform(o.matrix_world); o.matrix_world.identity(); me.materials.clear(); me.materials.append(m); [setattr(p,'material_index',0) for p in me.polygons]
            lo,hi=[[f(v.co[i] for v in me.vertices) for i in range(3)] for f in(min,max)]; ce=[(a+b)/2 for a,b in zip(lo,hi)]; me.transform(__import__('mathutils').Matrix.Translation([-c for c in ce])); o.location=(X,0,0); X+=5; o.name=me.name=f'{name}_{l}'; out.append(o); j=J[l]; tr=sum(len(p.vertices)-2 for p in me.polygons); tot+=tr; assert tr<20000,(l,tr)
            D[l]=[round(v,3) for v in(ce[0],ce[2],-ce[1],j[0],j[2],-j[1])]
        L[name]=(sc_,D); print('CAST',name,sorted(D),'tris',tot,'colours',len(sw))
    for n,x in(('Marker_A',0),('Marker_B',40)): o=box(None,(x,0,-10.5),(1,1,1),mat('ff0000'),bev=0); o.name=o.data.name=n; out.append(o)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in out]; bpy.ops.export_scene.gltf(filepath=root_,export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_apply=True)
    open(ROOT+'/roblox/story/CastLayout.lua','w').write('-- Generated by source/characters.py export. Per limb: centre x,y,z then joint x,y,z in studs from the feet, facing +Z.\nreturn {\n'+''.join('\t%s = { scale = %g, limbs = {%s } },\n'%(n,s_,','.join(' %s = {%s}'%(l,','.join('%g'%v for v in d)) for l,d in D.items())) for n,(s_,D) in L.items())+'}\n'); sys.exit()
cycles(SPP,(W,H),ex); sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
