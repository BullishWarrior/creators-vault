"""The sharper look used from Part 2 on: surface detail, motion blur, focus, haze, bloom. Imported by series.py after the shot is set up."""
import bpy,math
from mathutils import Vector
def nodes(m): t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); return t.nodes,t.links,b
def src(L,s): return s.links[0].from_socket if s.is_linked else None
def noise(N,L,co,scale,detail=2,rough=.5,stretch=None):
    if stretch: mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L.new(co,mp.inputs[0]); co=mp.outputs[0]
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; L.new(co,n.inputs['Vector']); return n.outputs[0]
def rng(N,L,x,a,b,lo=.3,hi=.7): r=N.new('ShaderNodeMapRange'); L.new(x,r.inputs[0]); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; r.inputs[3].default_value=a; r.inputs[4].default_value=b; return r.outputs[0]
def mul(N,L,b,f): # multiply the base colour by a grey factor
    i=b.inputs['Base Color']; s=src(L,i); x=N.new('ShaderNodeVectorMath'); x.operation='SCALE'
    if s: L.new(s,x.inputs[0])
    else: x.inputs[0].default_value=i.default_value[:3]
    L.new(f,x.inputs['Scale']); L.new(x.outputs[0],i)
def bump(N,L,b,h,st,d=.02): u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=d; L.new(h,u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
def rough(L,b,x): L.new(x,b.inputs['Roughness'])
def room_materials():
    for m in bpy.data.materials:
        if not m.use_nodes or not(m.name.startswith(('floor_','wall_')) or m.name=='Palette'): continue
        N,L,b=nodes(m); g=N.new('ShaderNodeNewGeometry').outputs['Position']; n=m.name
        for t in N:
            if t.type=='TEX_IMAGE': t.interpolation='Cubic'
        if n=='floor_lobby': # polished marble: veins, cloudy shine, worn spots
            v=noise(N,L,g,.55,4,.6); w=N.new('ShaderNodeMath'); w.operation='SUBTRACT'; w.inputs[1].default_value=.5; L.new(v,w.inputs[0]); a=N.new('ShaderNodeMath'); a.operation='ABSOLUTE'; L.new(w.outputs[0],a.inputs[0]); mul(N,L,b,rng(N,L,a.outputs[0],.60,1.08,0,.045)); rough(L,b,rng(N,L,noise(N,L,g,1.3,3,.6),.10,.34)); b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.08
        elif n in('floor_hall','floor_bedroom'): h=noise(N,L,g,26,2,.7); mul(N,L,b,rng(N,L,h,.66,1.22)); bump(N,L,b,h,.5,.05); b.inputs['Sheen Weight'].default_value=.25
        elif n in('floor_wood',): h=noise(N,L,g,5,3,.6,(1,9,1)); mul(N,L,b,rng(N,L,h,.7,1.15)); bump(N,L,b,h,.25); rough(L,b,rng(N,L,h,.22,.5))
        elif n=='floor_ceiling': h=noise(N,L,g,3.2,4,.65); bump(N,L,b,h,.10,.08)
        elif n in('wall_tile','floor_tile'): rough(L,b,rng(N,L,noise(N,L,g,2,2),.10,.32))
        elif n.startswith('wall_'): # paper: fine grain, satin stripes, dirt near the ceiling and the floor
            h=noise(N,L,g,14,3,.7,(1,1,.35)); s=N.new('ShaderNodeSeparateXYZ'); L.new(g,s.inputs[0]); d=rng(N,L,s.outputs[2],1,.55,9.5,14); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; L.new(rng(N,L,h,.82,1.12),k.inputs[0]); L.new(d,k.inputs[1]); mul(N,L,b,k.outputs[0]); bump(N,L,b,h,.18); rough(L,b,rng(N,L,noise(N,L,g,1.1,3),.42,.8))
        elif n=='Palette': o=N.new('ShaderNodeTexCoord').outputs['Object']; h=noise(N,L,o,9,4,.68,(1,1,.4)); mul(N,L,b,rng(N,L,h,.74,1.18)); bump(N,L,b,h,.22,.03)
def cast_materials(MT,faces=()):
    HAIR={'5a2d14','2c1a10','7a2f16','171010','b9b6bf'}; SKIN={'e8b088','dfa57c','7a4a2c','d9c6bb'}; done=set()
    for m in list(bpy.data.materials):
        k=m.name.split('.')[0]
        if len(k)!=6 or m in done or not m.use_nodes: continue
        try: int(k,16)
        except ValueError: continue
        done.add(m); N,L,b=nodes(m); I=b.inputs
        if I['Emission Strength'].default_value>0 and I['Emission Color'].default_value[0]+I['Emission Color'].default_value[1]>0 and not I['Emission Strength'].default_value==1: continue
        if I['Metallic'].default_value>.5: continue
        o=N.new('ShaderNodeTexCoord').outputs['Object']
        if k in SKIN: I['Roughness'].default_value=.48; I['Specular IOR Level'].default_value=.45; I['Sheen Weight'].default_value=.12; mul(N,L,b,rng(N,L,noise(N,L,o,1.6,2),.94,1.05))
        elif k in HAIR: h=noise(N,L,o,7,3,.6,(3.2,3.2,.35)); mul(N,L,b,rng(N,L,h,.62,1.45)); bump(N,L,b,h,.55,.05); I['Roughness'].default_value=.38
        elif I['Roughness'].default_value>=.6: # cloth: knit bump, soft worn colour
            f=noise(N,L,o,46,1,.6); h=noise(N,L,o,3.2,3,.6); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(rng(N,L,f,.86,1.12),q.inputs[0]); L.new(rng(N,L,h,.86,1.10),q.inputs[1]); mul(N,L,b,q.outputs[0]); bump(N,L,b,f,.42,.02); I['Sheen Weight'].default_value=.18; I['Roughness'].default_value=.82
def bake(UP,NF,FPS):
    """Turn the per-frame acting into keyframes so Cycles can blur real movement. Frame i of the shot = scene frame i+1."""
    sc=bpy.context.scene; ob=[o for o in bpy.data.objects if o.type in('EMPTY','MESH','CAMERA','LIGHT','ARMATURE','FONT')]; arm=[o for o in ob if o.type=='ARMATURE']; cam=sc.camera
    P={}
    def near(r,p): # an angle set can be written in two ways (and with extra full turns): take the one closest to the previous frame, so nothing spins between frames
        T=2*math.pi; f=lambda q:[x-T*round((x-y)/T) for x,y in zip(q,p)]
        return tuple(min((f(r),f((r[0]+math.pi,math.pi-r[1],r[2]+math.pi))),key=lambda q:sum(abs(x-y) for x,y in zip(q,p))))
    def rec(key,v):
        L=P.setdefault(key,[])
        if L and len(v)==3 and isinstance(v[1],tuple): p=L[-1][1]; r=v[1]; v=(v[0],near(r,p) if len(r)==3 else tuple(-x for x in r) if sum(x*y for x,y in zip(r,p))<0 else r,v[2])
        L.append(v)
    for i in range(-1,NF+1):
        UP(min(max(i,0),NF-1)/FPS if i in(-1,NF) else i/FPS)
        for o in ob: rec((o,None),(tuple(o.location),tuple(o.rotation_euler),tuple(o.scale)))
        for a in arm:
            for b in a.pose.bones: rec((a,b.name),(tuple(b.location),tuple(b.rotation_quaternion) if b.rotation_mode=='QUATERNION' else tuple(b.rotation_euler),tuple(b.scale)))
        d=cam.data; rec((d,None),(d.lens,d.dof.focus_distance,d.dof.aperture_fstop))
    n=0
    def curve(id_,path,idx,vals,force=False):
        nonlocal n
        if not force and max(vals)-min(vals)<1e-6: return
        c=id_.keyframe_insert(path,index=idx,frame=0); f=ad(id_,path,idx); f.keyframe_points.clear(); f.keyframe_points.add(len(vals)); f.keyframe_points.foreach_set('co',[v for i,x in enumerate(vals) for v in(i,x)]); f.keyframe_points.foreach_set('interpolation',[1]*len(vals)); f.update(); n+=1
    def ad(id_,path,idx):
        a=id_.animation_data
        for l in a.action.layers:
            for s in l.strips:
                for cb in s.channelbags:
                    if cb.slot==a.action_slot:
                        f=cb.fcurves.find(path,index=idx)
                        if f: return f
    for (o,b),v in P.items():
        if isinstance(o,bpy.types.Camera):
            for i,p in enumerate(('lens','dof.focus_distance','dof.aperture_fstop')): curve(o,p,max(-1,-1) if False else -1,[x[i] for x in v])
            continue
        q=o.pose.bones[b] if b else o; pre=f'pose.bones["{b}"].' if b else ''; rp='rotation_quaternion' if b and q.rotation_mode=='QUATERNION' else 'rotation_euler'; r=[list(x[1]) for x in v]
        for i in range(1,len(r)): # no spinning the long way round
            if len(r[i])==4:
                if sum(x*y for x,y in zip(r[i],r[i-1]))<0: r[i]=[-x for x in r[i]]
            else: r[i]=list(near(r[i],r[i-1]))
        for c,(p,k) in enumerate((('location',3),(rp,len(r[0])),('scale',3))):
            mv=c==1 and any(max(y[j] for y in r)-min(y[j] for y in r)>=1e-6 for j in range(k)) # an angle is stored whole or not at all: half of it would mix two ways of writing it
            for j in range(k): curve(o,pre+p,j,[x[c][j] if c!=1 else y[j] for x,y in zip(v,r)],mv)
    sc.frame_start=1; sc.frame_end=NF; return n
def comp(haze=(.045,.036,.030),amount=.22,near=14,far=70,bloom=.35):
    sc=bpy.context.scene; vl=sc.view_layers[0]; vl.use_pass_mist=True; ms=sc.world.mist_settings; ms.start=near; ms.depth=far-near; ms.falloff='LINEAR'
    t=bpy.data.node_groups.new('post','CompositorNodeTree'); N,L=t.nodes,t.links; t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); out=N.new('NodeGroupOutput'); rl=N.new('CompositorNodeRLayers'); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; ml=N.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=amount
    L.new(rl.outputs['Mist'],ml.inputs[0]); L.new(ml.outputs[0],mx.inputs[0]); L.new(rl.outputs['Image'],mx.inputs[6]); mx.inputs[7].default_value=(*haze,1); g=N.new('CompositorNodeGlare'); g.inputs['Type'].default_value='Bloom'
    for k,v in dict(Threshold=1.0,Strength=bloom,Size=.55,Smoothness=.3).items(): g.inputs[k].default_value=v
    if 'Quality' in g.inputs: g.inputs['Quality'].default_value='Medium'
    L.new(mx.outputs[2],g.inputs['Image']); L.new(g.outputs['Image'],out.inputs[0]); sc.compositing_node_group=t; sc.render.use_compositing=True; sc.render.compositor_device='CPU'; print('comp',sc.render.compositor_device); return mx,g
