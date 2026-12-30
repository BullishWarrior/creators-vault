# Gary: a blocky Roblox-style guest with a dumb build. Sizes are in studs; he looks towards -y. Used by gary_sheet.py and by the shot gary_hotel.
import bpy,bmesh,math,random
from mathutils import Vector,Matrix
def gm(hexc,rough=.75):
    n='g_'+hexc+str(rough)
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; c=[int(hexc[i:i+2],16)/255 for i in(0,2,4)]; b.inputs['Base Color'].default_value=[*(x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4 for x in c),1]; b.inputs['Roughness'].default_value=rough; return m
def ge(par,loc=(0,0,0),rot=(0,0,0)): o=bpy.data.objects.new('g',None); bpy.context.scene.collection.objects.link(o); o.parent=par; o.location=loc; o.rotation_euler=rot; return o
def gmesh(par,bm,m,loc=(0,0,0),rot=(0,0,0),smooth=True):
    me=bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new('g',me); bpy.context.scene.collection.objects.link(o); o.parent=par; o.location=loc; o.rotation_euler=rot
    if smooth: me.shade_smooth()
    return o
def gbox(par,loc,size,m,bev=.06,rot=(0,0,0),seg=3):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v,'co',Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))) for v in bm.verts]
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,min(size)*.49),segments=seg,profile=.5,affect='EDGES')
    return gmesh(par,bm,m,loc,rot)
def gball(par,loc,size,m,rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=.5); [setattr(v,'co',Vector((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))) for v in bm.verts]; return gmesh(par,bm,m,loc,rot)
def gtube(par,pts,r,m):
    cu=bpy.data.curves.new('g','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; cu.use_fill_caps=True; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    cu.materials.append(m); o=bpy.data.objects.new('g',cu); bpy.context.scene.collection.objects.link(o); o.parent=par; return o
SKIN,HAIR,SHIRT,YEL,GRN,WHT,RED,BLK='f1c27d','5a3a1e','d8362f','ffd23b','2f9e55','f5f3ee','e0344a','101012'
def flower(par,loc,rot,k,c): # printed on the shirt, so almost flat
    e=ge(par,loc,rot)
    for i in range(5): a=i*2*math.pi/5; gball(e,(.11*k*math.cos(a),0,.11*k*math.sin(a)),(.15*k,.03,.15*k),gm(c))
    gball(e,(0,-.012,0),(.09*k,.03,.09*k),gm('f07c1e'))
def heart(par,loc,rot,k=1):
    e=ge(par,loc,rot); [gball(e,(g*.05*k,0,.03*k),(.135*k,.03,.135*k),gm(RED)) for g in(-1,1)]; gbox(e,(0,0,-.015*k),(.125*k,.028,.125*k),gm(RED),.008,(0,math.pi/4,0))
class Gary:
    """arm=(forward,sideways,elbow) and leg=(forward,sideways,knee) for each side, radians; noleg hides his right leg"""
    def __init__(s,loc=(0,0,0),rot=(0,0,0),arms=((0,.10,.08),(0,.10,.08)),legs=((0,0,0),(0,0,0)),head=(0,0,0),tilt=(0,0,0),noleg=False,shock=False):
        s.r=ge(None,loc,rot); s.t=ge(s.r,(0,0,.95),tilt); T=s.t; sk=gm(SKIN); sh=gm(SHIRT)
        gbox(T,(0,.05,.30),(3.35,2.05,.72),gm(WHT),.26); gbox(T,(0,.05,.66),(3.42,2.12,.16),gm(RED),.07) # boxers
        for x,z in((-1.15,.36),(-.42,.24),(.40,.36),(1.12,.22)): heart(T,(x,-.985,z),(0,0,0),1.5); heart(T,(x,1.085,z),(0,0,math.pi),1.5)
        gbox(T,(0,.05,1.55),(3.62,2.25,1.85),sk,.55,seg=6); gball(T,(0,-.72,1.18),(3.05,1.95,1.75),sk); gball(T,(0,-1.68,1.02),(.17,.10,.21),gm('a86f3a')) # belly and its button
        gbox(T,(0,.10,2.12),(3.78,2.42,1.16),sh,.42,seg=6); gbox(T,(0,.42,1.66),(3.74,1.72,.62),sh,.10) # a shirt that gave up halfway
        [gbox(T,(g*.23,-1.09,2.42),(.42,.10,.40),gm('b9251f'),.04,(.12,0,g*.0+g*.35)) for g in(-1,1)]; gball(T,(0,-1.13,2.02),(.13,.06,.13),gm(WHT)); gball(T,(0,-1.13,1.72),(.13,.06,.13),gm(WHT))
        F=[(-1.35,2.20,1.3,YEL),(-.72,1.90,1.0,WHT),(.78,2.28,1.15,WHT),(1.32,1.88,1.3,YEL)]
        for x,z,k,c in F: flower(T,(x,-1.115,z),(0,0,0),k,c); flower(T,(x,1.315,z),(0,0,math.pi),k,c)
        flower(T,(.1,1.315,1.75),(0,0,math.pi),1.3,YEL)
        for g in(-1,1): flower(T,(g*1.895,-.35,2.2),(0,0,g*math.pi/2),1.2,YEL); flower(T,(g*1.895,.5,1.8),(0,0,g*math.pi/2),1.0,WHT)
        s.h=ge(T,(0,.0,2.70),head); s.face(s.h) # sculpted in gary_face.py
        s.lim=[]
        for i,g in enumerate((-1,1)):
            f,o,e=arms[i]; A=ge(T,(g*2.10,.05,2.38),(f,-g*o,0)); gbox(A,(0,0,-.42),(.74,.78,1.06),sh,.09); flower(A,(0,-.395,-.45),(0,0,0),1.0,YEL); flower(A,(0,.395,-.45),(0,0,math.pi),1.0,YEL); flower(A,(g*.375,0,-.45),(0,0,g*math.pi/2),1.0,WHT); gbox(A,(0,0,-1.18),(.54,.54,.66),sk,.07); E_=ge(A,(0,0,-1.50),(e,0,0)); gbox(E_,(0,0,-.60),(.52,.52,1.24),sk,.07); gbox(E_,(0,0,-1.36),(.58,.58,.36),sk,.10)
            f,o,e=legs[i]; L=ge(T,(g*.82,.05,.06),(f,-g*o,0)); s.lim+=[A,L]
            if noleg and g<0: gbox(L,(0,0,.02),(.62,.62,.06),gm('c99a55'),.02); continue
            s.leg(L,g,e)
    @staticmethod
    def face(H,k=.92):
        import numpy as np,os; z=np.load(os.path.join(globals().get('HERE') or os.path.dirname(os.path.abspath(__file__)),'gary_head.npz')); e=ge(H,(0,0,.14)); e.scale=(k,)*3; me=bpy.data.meshes.new('head'); me.from_pydata(z['v'].tolist(),[],z['f'].tolist()); me.update(); me.materials.append(gm(SKIN)); me.shade_smooth(); o=bpy.data.objects.new('head',me); bpy.context.scene.collection.objects.link(o); o.parent=e; sm=o.modifiers.new('s','SMOOTH'); sm.factor=.5; sm.iterations=4
        wh,bk,hr=gm('fbfaf4',.25),gm(BLK,.2),gm(HAIR)
        for x,y,zz,r,lx,lz in((-.165,-.375,.665,.125,.42,-.25),(.165,-.375,.685,.140,.12,.10)): # each eye minds its own business
            gball(e,(x,y,zz),(2*r,)*3,wh); d=Vector((lx,-1,lz)).normalized(); q=gball(e,Vector((x,y,zz))+d*r*.90,(r*.72,r*.34,r*.72),bk); q.rotation_euler=(math.asin(d.z),0,math.atan2(d.x,-d.y)); gball(e,Vector((x+r*.10,y,zz+r*.18))+d*r*1.05,(r*.20,)*3,wh)
        m=gball(e,(0,-.33,.185),(.50,.28,.16),gm('4a0f14')); bm=bmesh.new(); bm.from_mesh(m.data); [setattr(v,'co',Vector((v.co.x,v.co.y,v.co.z+1.05*v.co.x**2))) for v in bm.verts]; bm.to_mesh(m.data); bm.free(); gball(e,(.03,-.43,.150),(.24,.16,.07),gm('e0707c'))
        gbox(e,(-.062,-.485,.205),(.105,.05,.125),gm('fff6d8',.35),.018,(.06,.05,0)); gbox(e,(.066,-.485,.212),(.098,.05,.108),gm('fff6d8',.35),.018,(.06,-.10,0))
        for g in(-1,1): # one brow higher than the other
            for i in range(7): u=i/6; gball(e,(g*(.06+.25*u),-.475+.075*u*u,.83+(g>0)*(.03+.05*u)+.035*math.sin(u*3)),(.075,.05,.062),hr,(0,g*.5,0))
        for x,a,l in((-.07,-.35,.26),(0,.06,.34),(.08,.45,.24)): # all the hair he has
            gtube(e,[(x+math.sin(a)*l*t+.05*math.sin(t*5)*t,.0,1.0+l*t) for t in[i/12 for i in range(13)]],.012,hr)
        gtube(e,[(.36+.05*t,-.36-.05*t,.25+.03*t*t) for t in(0,.5,1)],.005,hr)
    @staticmethod
    def leg(L,g,e=0):
        sk=gm(SKIN); gbox(L,(0,0,-.10),(.82,.86,.36),gm(WHT),.08); heart(L,(0,-.435,-.10),(0,0,0),1.2); K=ge(L,(0,0,-.32),(e,0,0)); gbox(K,(0,0,-.16),(.54,.54,.42),sk,.07)
        if g<0: gbox(K,(0,0,-.30),(.60,.60,.40),gm(WHT),.08); [gbox(K,(0,0,z),(.615,.615,.05),gm('3a6fd0'),.01) for z in(-.16,-.25)]; gbox(K,(0,-.20,-.52),(.62,1.04,.24),gm(WHT),.10); gball(K,(.10,-.70,-.47),(.20,.10,.16),sk) # sock with a hole
        else: gbox(K,(0,-.18,-.53),(.58,.96,.22),sk,.09); [gball(K,(-.20+.13*i+.0,-.68,-.55),(.14 if i else .19,.18,.16),sk) for i in range(4)]
