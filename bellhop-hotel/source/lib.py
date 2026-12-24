"""Shared modelling helpers. 1 Blender unit = 1 Roblox stud. Props face -Y, origin on the floor."""
import bpy, bmesh, math, os, numpy as np, addon_utils
addon_utils.enable('cycles')
from mathutils import Matrix, Vector
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX=os.path.join(ROOT,'textures')
# name: rgb, roughness, metallic, style
PAL=[('wood',(74,38,20),.55,0,'grain'),('darkwood',(40,20,12),.5,0,'grain'),('lightwood',(134,86,46),.6,0,'grain'),('brass',(196,142,52),.28,1,'dirt'),
('red',(112,14,22),.85,0,'dirt'),('darkred',(62,8,14),.9,0,'dirt'),('cream',(206,192,160),.85,0,'dirt'),('white',(214,212,204),.5,0,'dirt'),
('black',(20,18,20),.6,0,'dirt'),('shoe',(12,11,13),.15,0,''),('steel',(140,146,150),.35,1,'dirt'),('darksteel',(58,62,66),.45,1,'dirt'),
('teal',(24,70,66),.8,0,'dirt'),('green',(44,82,40),.8,0,'dirt'),('leaf',(38,74,30),.7,0,''),('terracotta',(134,68,42),.85,0,'dirt'),
('glove',(172,158,130),.95,0,'heavy'),('uniform',(104,12,20),.92,0,'heavy'),('uniformdk',(52,6,11),.92,0,'heavy'),('trouser',(26,22,27),.9,0,'heavy'),
('oldbrass',(168,116,40),.32,1,'heavy'),('tooth',(222,208,160),.5,0,'heavy'),('void',(4,2,3),1,0,''),('rust',(112,58,30),.85,.3,'heavy'),
('glass',(16,26,38),.08,0,''),('glow',(255,206,128),.6,0,''),('glowred',(255,48,28),.6,0,''),('glowwhite',(236,244,255),.6,0,''),
('leather',(82,42,24),.45,0,'dirt'),('blue',(36,58,104),.7,0,'dirt'),('yellow',(206,154,34),.6,0,'dirt'),('skin',(150,120,90),.8,0,'dirt'),
('paper',(212,200,166),.95,0,'dirt'),('grey',(104,102,98),.9,0,'dirt'),('porcelain',(226,226,220),.15,0,'dirt'),('purple',(66,32,84),.8,0,'dirt')]
IDX={p[0]:i for i,p in enumerate(PAL)}; GL={'glow','glowred','glowwhite'}
N=8; C=128
def noise(rng,h,w,cells):
    out=np.zeros((h,w))
    for k,a in cells:
        g=rng.random((k+1,k+1)); g[-1]=g[0]; g[:,-1]=g[:,0]
        y=np.linspace(0,k,h,endpoint=False);x=np.linspace(0,k,w,endpoint=False)
        yi=y.astype(int);xi=x.astype(int);fy=(y-yi)[:,None];fx=(x-xi)[None];fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx)
        out+=a*((g[yi][:,xi]*(1-fx)+g[yi][:,xi+1]*fx)*(1-fy)+(g[yi+1][:,xi]*(1-fx)+g[yi+1][:,xi+1]*fx)*fy)
    return out/sum(a for _,a in cells)
def save(name,arr,data=False):
    h,w=arr.shape[:2]; im=bpy.data.images.new(name,w,h,alpha=False)
    if data: im.colorspace_settings.name='Non-Color'
    a=np.ones((h,w,4),np.float32); a[...,:3]=arr if arr.ndim==3 else arr[...,None]
    im.pixels.foreach_set(np.clip(a,0,1).ravel()); im.filepath_raw=os.path.join(TEX,name+'.png'); im.file_format='PNG'; im.save(); im.pack(); return im
def make_palette():
    rng=np.random.default_rng(3); S=N*C; col=np.zeros((S,S,3));ro=np.ones((S,S));me=np.zeros((S,S));em=np.zeros((S,S,3))
    for i,(n,c,r,m,st) in enumerate(PAL):
        y,x=divmod(i,N); s=np.s_[y*C:(y+1)*C,x*C:(x+1)*C]; v=np.linspace(1.05,1.4,C)[:,None]*np.ones((C,C))
        nz=noise(rng,C,C,[(4,1),(9,.7),(24,.4)])
        if st=='dirt': v=v*(.8+.35*nz)
        if st=='heavy':
            sm=noise(rng,C,C,[(3,1),(7,1),(17,.6),(40,.4)]); v=v*(.42+.6*np.clip((sm-.32)*3.2,0,1))*(.85+.3*nz)
        if st=='grain': v=v*(.72+.5*noise(rng,C,8,[(6,1)]).repeat(C//8,1)*.5+.25*np.sin(np.linspace(0,60,C)[None]+5*nz)*.3)
        base=np.array(c)/255
        if n in GL: v=np.ones((C,C)); em[s]=base
        col[s]=base*v[...,None]; ro[s]=np.clip(r+(.5-nz)*.2,.05,1); me[s]=m
    return [save('palette_color',col),save('palette_rough',ro,True),save('palette_metal',me,True),save('palette_emit',em)]
def mat(name,color,rough=None,metal=None,emit=None,strength=6,r=.9,tex=True):
    m=bpy.data.materials.new(name); m.cycles.emission_sampling='NONE'; m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    def link(img,sock):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.links.new(t.outputs[0],b.inputs[sock])
    link(color,'Base Color'); b.inputs['Roughness'].default_value=r
    if rough: link(rough,'Roughness')
    if metal: link(metal,'Metallic')
    if emit: link(emit,'Emission Color'); b.inputs['Emission Strength'].default_value=strength
    return m
class Build:
    """Collects primitives into one single-material mesh."""
    def __init__(s): s.bm=bmesh.new(); s.uv=s.bm.loops.layers.uv.new('UVMap'); s.dl=s.bm.verts.layers.deform.new()
    def _merge(s,t,color,M=None,smooth=False,w=None,flip=None):
        if M is not None: t.transform(M)
        t.normal_update(); vs=list(t.verts)
        lo=Vector([min(v.co[i] for v in vs) for i in range(3)]);hi=Vector([max(v.co[i] for v in vs) for i in range(3)]);d=[max(hi[i]-lo[i],1e-5) for i in range(3)]
        i=IDX[color]; cy,cx=divmod(i,N); mp={}
        for v in vs:
            nv=s.bm.verts.new(v.co); mp[v]=nv
            if w: 
                for g,x in (w(v.co) if callable(w) else w).items():
                    if x>0: nv[s.dl][g]=x
        for f in t.faces:
            try: nf=s.bm.faces.new([mp[v] for v in f.verts])
            except ValueError: continue
            nf.smooth=smooth; a=max(range(3),key=lambda k:abs(f.normal[k]))
            for l in nf.loops:
                q=[(l.vert.co[k]-lo[k])/d[k] for k in range(3)]
                u,v={0:(q[1],q[2]),1:(q[0],q[2]),2:(q[0],q[1])}[a]
                l[s.uv].uv=((cx+.06+.88*u)/N,(cy+.06+.88*v)/N)
        t.free(); return s
    def box(s,c,size,color,bev=.06,rot=(0,0,0),**k):
        """size, centre x/y, and z of the BOTTOM in c."""
        t=bmesh.new(); bmesh.ops.create_cube(t,size=1); bmesh.ops.scale(t,verts=t.verts,vec=size)
        bev=min(bev,min(size)*.3)
        if bev>.012: bmesh.ops.bevel(t,geom=t.edges[:],offset=bev,segments=1,affect='EDGES')
        R=Matrix.LocRotScale(None,__import__('mathutils').Euler(rot),None).to_4x4()
        return s._merge(t,color,Matrix.Translation((c[0],c[1],c[2]+size[2]/2))@R,**k)
    def cyl(s,a,b,r1,r2,color,n=14,**k):
        a,b=Vector(a),Vector(b);d=b-a;t=bmesh.new(); bmesh.ops.create_cone(t,cap_ends=True,segments=n,radius1=r1,radius2=max(r2,1e-4),depth=d.length)
        k.setdefault('smooth',True)
        return s._merge(t,color,Matrix.Translation((a+b)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),**k)
    def ball(s,c,r,color,u=14,v=9,**k):
        r=(r,r,r) if not hasattr(r,'__len__') else r
        t=bmesh.new(); bmesh.ops.create_uvsphere(t,u_segments=u,v_segments=v,radius=1); k.setdefault('smooth',True)
        return s._merge(t,color,Matrix.Translation(c)@Matrix.Diagonal((*r,1)),**k)
    def lathe(s,prof,color,n=20,c=(0,0,0),M=None,**k):
        """prof = [(radius,z)...] revolved round Z."""
        t=bmesh.new(); rings=[[t.verts.new((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for i in range(n)] for r,z in prof]
        for A,B in zip(rings,rings[1:]):
            for i in range(n): t.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
        for R,rev in((rings[0],1),(rings[-1],0)):
            try:t.faces.new(R[::-1] if rev else R)
            except ValueError:pass
        bmesh.ops.remove_doubles(t,verts=t.verts,dist=1e-4); k.setdefault('smooth',True)
        return s._merge(t,color,Matrix.Translation(c)@(M or Matrix()),**k)
    def tube(s,pts,rad,color,n=10,ends=True,**k):
        """Tube through pts; rad is a number or one per point."""
        P=[Vector(p) for p in pts]; R=rad if hasattr(rad,'__len__') else [rad]*len(P); t=bmesh.new(); rings=[]; up=None
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
            if up is None: up=d.orthogonal().normalized()
            up=(up-d*up.dot(d)).normalized(); q=d.cross(up)
            rings.append([t.verts.new(p+(up*math.cos(2*math.pi*j/n)+q*math.sin(2*math.pi*j/n))*R[i]) for j in range(n)])
        for A,B in zip(rings,rings[1:]):
            for j in range(n): t.faces.new((A[j],A[(j+1)%n],B[(j+1)%n],B[j]))
        if ends: t.faces.new(rings[0][::-1]); t.faces.new(rings[-1])
        k.setdefault('smooth',True); return s._merge(t,color,None,**k)
    def poly(s,verts,faces,color,**k):
        t=bmesh.new(); V=[t.verts.new(v) for v in verts]
        for f in faces: t.faces.new([V[i] for i in f])
        return s._merge(t,color,None,**k)
    def mesh(s,name,m):
        me=bpy.data.meshes.new(name); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free(); me.materials.append(m); me.set_sharp_from_angle(angle=math.radians(38)); return me
def tris(me): return sum(len(p.vertices)-2 for p in me.polygons)
def link(name,me,coll,loc=(0,0,0),yaw=0):
    o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler.z=yaw; coll.objects.link(o); return o
def coll(name,parent=None):
    c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); return c
def cycles(samples=48,res=(1280,720),expo=0):
    import addon_utils; addon_utils.enable('cycles'); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True
    s.cycles.max_bounces=5; s.cycles.device='CPU'; s.cycles.sample_clamp_indirect=4; s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=expo
def shoot(path,pos,target,lens=24,ortho=None):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); o.location=pos
    o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.clip_end=2000
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    s.camera=o; s.render.filepath=path; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o)
def lamp(pos,power,color=(1,.62,.3),r=.4,kind='POINT',target=None,size=3):
    l=bpy.data.lights.new('L',kind); l.energy=power; l.color=color
    if kind=='AREA': l.size=size
    else: l.shadow_soft_size=r
    o=bpy.data.objects.new('L',l); o.location=pos; bpy.context.scene.collection.objects.link(o)
    if target is not None: o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return o
