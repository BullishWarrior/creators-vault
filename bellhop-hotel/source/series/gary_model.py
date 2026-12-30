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
def gload(n):
    import numpy as np,os; return np.load(os.path.join(globals().get('HERE') or os.path.dirname(os.path.abspath(__file__)),n))
class Gary:
    """rounded body from gary_body.py, head from gary_face.py. arm=(forward,sideways,elbow), leg=(forward,sideways,unused), radians; noleg takes his right leg away"""
    COL=dict(skin=SKIN,shirt=SHIRT,boxers=WHT,band=RED,white=WHT,stripe0='3a6fd0',stripe1='3a6fd0'); Z=None
    def __init__(s,loc=(0,0,0),rot=(0,0,0),arms=((0,.22,.10),(0,.22,.10)),legs=((0,0,0),(0,0,0)),head=(0,0,0),tilt=(0,0,0),noleg=False,shock=False):
        s.r=ge(None,loc,rot); T=s.t=ge(s.r,(0,0,.95),tilt); s.lim=[]; s.elb=[]
        for c in('skin','boxers','band'): s.piece(T,'torso_'+c)
        s.b=ge(T,(0,0,1.1)); s.piece(s.b,'belly_skin').location=(0,0,-1.1)
        q=s.piece(T,'torso_shirt'); s.prints(T,q)
        s.h=ge(T,(0,0,2.72),head); s.face(s.h)
        for i,g in enumerate((-1,1)):
            f,o,e=arms[i]; A=ge(T,(g*1.30,.05,2.16),(f,-g*o,0)); s.piece(A,'upper_skin',g); s.piece(A,'upper_shirt',g); [s.flower(A,*x) for x in(((g*.55,.0,-.30),(g,0,0),1.1,YEL),((g*.12,-.6,-.25),(0,-1,0),1.0,WHT),((g*.05,.6,-.28),(0,1,0),1.0,YEL))]; E_=ge(A,(0,0,-1.45),(e,0,0)); s.elb.append(E_); s.piece(E_,'fore_skin',-g); s.lim.append(A)
            f,o,e=legs[i]; L=ge(T,(g*.74,.05,.06),(f,-g*o,0)); s.lim.append(L)
            if not(noleg and g<0): s.leg(L,g)
    def jiggle(s,d): s.b.location=(d[0],d[1],1.1+d[2]); s.b.rotation_euler=(-d[2]*1.1+d[1]*.5,-d[0]*.8,0) # same rule as roblox/GaryBelly.client.lua
    @staticmethod
    def piece(par,n,g=1):
        if Gary.Z is None: Gary.Z=gload('gary_body.npz')
        k=n+('m' if g<0 else '')
        if k not in bpy.data.meshes:
            v=Gary.Z[n+'_v'].copy(); f=Gary.Z[n+'_f']
            if g<0: v[:,0]*=-1; f=f[:,::-1]
            me=bpy.data.meshes.new(k); me.from_pydata(v.tolist(),[],f.tolist()); me.update(); me.materials.append(gm(Gary.COL[n.split('_')[1]])); me.shade_smooth()
        o=bpy.data.objects.new(k,bpy.data.meshes[k]); bpy.context.scene.collection.objects.link(o); o.parent=par; m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=5; return o
    @staticmethod
    def stick(par,surf,p,n,size,m,up=.006): # a flat print that follows the surface
        ok,q,nn,_=surf.closest_point_on_mesh(Vector(p)); o=gball(par,q+nn*up,size,m); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(-nn).to_track_quat('Y','Z'); return q,nn
    @staticmethod
    def flower(par,p,n,k,c,surf=None):
        surf=surf or next(o for o in par.children if 'shirt' in o.name); ok,q,nn,_=surf.closest_point_on_mesh(Vector(p)); u=nn.cross(Vector((0,0,1))).normalized(); w=u.cross(nn)
        for i in range(5): a=i*2*math.pi/5+.3; Gary.stick(par,surf,q+(u*math.cos(a)+w*math.sin(a))*.125*k,nn,(.17*k,.03,.17*k),gm(c))
        Gary.stick(par,surf,q,nn,(.11*k,.05,.11*k),gm('f07c1e'))
    def prints(s,T,q):
        for p,k,c in(((-.72,-1.3,2.18),1.25,YEL),((.70,-1.3,2.12),1.2,WHT),((-1.05,-1.0,1.72),1.1,WHT),((1.12,-1.0,1.75),1.25,YEL),((-.8,1.2,2.1),1.3,YEL),((.75,1.2,2.2),1.2,WHT),((0,1.4,1.75),1.4,YEL),((-1.05,1.1,1.5),1.2,WHT),((1.1,1.1,1.5),1.3,YEL),((-1.7,.2,1.6),1.2,YEL),((1.7,.2,1.6),1.2,WHT)): s.flower(T,p,None,k,c,q)
        for z in(1.90,2.30): s.stick(T,q,(0,-1.6,z),None,(.12,.06,.12),gm('fff2cf'))
        bx=next(o for o in T.children if 'boxers' in o.name)
        for x,y in((-1.25,-.9),(-.62,-1.2),(.05,-1.3),(.66,-1.2),(1.28,-.9),(-.9,1.4),(-.3,1.6),(.35,1.6),(.95,1.4),(-1.8,.1),(1.8,.1)):
            z=-.12 if y<0 else .22; ok,c,nn,_=bx.closest_point_on_mesh(Vector((x,y,z))); u=nn.cross(Vector((0,0,1))).normalized(); w=u.cross(nn)
            for a,b,r in((-.055,.04,.15),(.055,.04,.15),(-.028,-.01,.13),(.028,-.01,.13),(0,-.055,.10),(0,-.09,.06)): s.stick(T,bx,c+u*a*1.25+w*b*1.25,None,(r*1.15,.03,r*1.15),gm(RED))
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
    def leg(L,g,e=0): [Gary.piece(L,n,g) for n in(('leg_skin',) if g>0 else ('sock_white','sock_skin','sock_stripe0','sock_stripe1'))]
