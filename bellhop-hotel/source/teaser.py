"""Vertical teaser: first-person run, look back, he charges, stops dead and dances.  30 fps, 405 frames.
python teaser.py bg OUT.png | full DIR first last step | guy DIR first last step   (guy = Bellhop only, laid over bg)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,json; from mathutils import Vector,Euler,Quaternion; from lib import *; import bellhop,hotel,dances
mode=sys.argv[1]; END,TURN0,SET,STOP=405,112,146,186 # camera is still from SET on, he stops at STOP
bpy.ops.wm.open_mainfile(filepath=ROOT+'/source/hotel.blend'); addon_utils.enable('cycles'); sc=bpy.context.scene; sc.render.fps=30
if mode=='guy':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for e in json.load(open(ROOT+'/export/layout.json'))['layout']:
    if 'light' in e and -1<e['y']<13 and e['x']<34:
        p,c,o=hotel.LC[e['light']]; q=e['yaw']; lamp((e['x']+o[0]*math.cos(q)-o[1]*math.sin(q),e['y']+o[0]*math.sin(q)+o[1]*math.cos(q),e['z']+o[2]),p*1.25,c)
L=lamp((-75.5,2.6,8.5),560,(1,.82,.62),r=1.1); [setattr(o,'visible_camera',False) for o in bpy.data.objects if o.type=='LIGHT' and abs(o.location.x+75.5)<.01]; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background'].inputs; b[0].default_value=(1,.55,.32,1); b[1].default_value=.05
sm=lambda x:(lambda u:u*u*(3-2*u))(min(max(x,0),1)); X1=-76.2; CY=8.5; GX,GY=X1+6.0,6.2 # where the player ends up, where he stops
# ---- player camera
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=17.2; cam.data.clip_start=.05; cam.data.clip_end=500; cam.rotation_mode='QUATERNION'
def camkey(f): # lens above = 92 degrees tall, measured from the reference clip
    run=1-sm((f-TURN0+4)/16); x=2+(X1-2)*min(1,(lambda u:u if u<.94 else .94+.06*math.sin(min((u-.94)/.06*math.pi/2,math.pi/2)))(f/TURN0)); st=f/9.5*math.pi # one step every 9.5 frames
    bob=abs(math.sin(st))*.16*run; sway=math.sin(st)*.12*run; u=sm((f-TURN0)/(SET-TURN0)); y=6+(CY-6)*sm((f-50)/62)+sway*.5
    yaw=math.pi+(math.pi-math.radians(25))*u+.035*math.sin(f/23)*run; pitch=-.022+.012*math.sin(2*st)*run
    d=Vector((math.cos(yaw)*math.cos(pitch),math.sin(yaw)*math.cos(pitch),math.sin(pitch))); cam.location=(x,y,5.0+bob); cam.rotation_quaternion=d.to_track_quat('-Z','Y')@Quaternion((0,0,1),sway*.12)
    for ch in('location','rotation_quaternion'): cam.keyframe_insert(ch,frame=f)
    return run,st
hands=[]
if mode=='full':
    def m(n,c):
        a=bpy.data.materials.new(n); a.use_nodes=True; q=a.node_tree.nodes['Principled BSDF'].inputs; q['Base Color'].default_value=(*c,1); q['Roughness'].default_value=.75; return a
    glove,slv=m('glove',(.05,.27,.72)),m('sleeve',(.025,.10,.32))
    def blob(par,parts,mt,voxel,faces):
        """melt capsules (from, to, radius, radius) into one soft low-poly shape"""
        import bmesh; bm=bmesh.new()
        for a,b,r0,r1 in parts:
            a,b=Vector((a[0],-a[1],a[2])),Vector((b[0],-b[1],b[2]))
            for k in range(9): bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r0+(r1-r0)*k/8,matrix=__import__('mathutils').Matrix.Translation(a.lerp(b,k/8)))
        me=bpy.data.meshes.new('h'); bm.to_mesh(me); o=bpy.data.objects.new('h',me); sc.collection.objects.link(o); o.parent=par; me.materials.append(mt)
        v=o.modifiers.new('r','REMESH'); v.mode='VOXEL'; v.voxel_size=voxel; v=o.modifiers.new('s','SMOOTH'); v.iterations=5; v=o.modifiers.new('d','DECIMATE'); v.ratio=faces
    for g in(1,-1): # g=1 right hand; local z = up the arm, fingers curl away from the camera
        h=bpy.data.objects.new('hand',None); sc.collection.objects.link(h); h.parent=cam; hands.append((g,h)); F=[]
        for x,l in((-.19,.92),(0,1.0),(.19,.9)): F+=[((x*.85,0,.12),(x,-.02,.40*l),.135,.125),((x,-.02,.40*l),(x*.92,-.22,.56*l),.125,.115),((x*.92,-.22,.56*l),(x*.85,-.40,.50*l),.115,.095)]
        blob(h,[((-.12,0,-.12),(.12,0,-.12),.2,.2),((-.13,0,.08),(.13,0,.08),.18,.18),((0,0,-.45),(0,0,-.1),.19,.21),((-g*.2,-.03,-.1),(-g*.38,-.12,.12),.13,.115),((-g*.38,-.12,.12),(-g*.36,-.24,.30),.115,.095)]+F,glove,.035,.30)
        blob(h,[((0,0,-2.2),(0,0,-.5),.36,.29),((0,0,-.5),(0,0,-.42),.31,.31)],slv,.05,.25)
# ---- Bellhop
if mode!='bg':
    bellhop.ANIM.clear(); arm,ob=bellhop.make(bpy.data.materials['Palette'],coll('G'))
    def routine(b): # swats for 6 beats, then the low part
        if b<7.6: return dances.swat_c(b/2)
        A=dances.swat_c(b/2); B=dances.low_c(max(b-8,0)); u=sm((b-7.6)/.8); return {k:tuple(x+(y-x)*u for x,y in zip(A[k],B[k])) for k in A}
    def grab(p): bellhop.pose(arm,p); return {b.name:b.rotation_quaternion.copy() for b in arm.pose.bones},arm.pose.bones['Hips'].location.copy()
    prev={}; arm.location=(60,6,0); arm.keyframe_insert('location',frame=TURN0-2); arm.keyframe_insert('location',frame=TURN0-1)
    for f in range(TURN0,END+1):
        u=min(1,(f-TURN0)/(STOP-TURN0)); arm.location=(-8+(GX+8)*(u if u<.95 else .95+.05*math.sin((u-.95)/.05*math.pi/2)),6.6-.5*u+.35*math.sin(f/9)*(1-u),0); arm.rotation_euler=(0,0,-math.pi/2+(math.atan2(GY-CY,GX-X1))*sm((u-.6)/.4)); wd=sm((f-STOP+3)/8)
        Q={}
        if wd<1: qa,la=grab(bellhop.chase((f%18)/18))
        if wd>0: qb,lb=grab(dances.fluid('teaser',routine,24,2+max(f-STOP,0)/12,bellhop.BB))
        if wd<=0: Q,l=qa,la
        elif wd>=1: Q,l=qb,lb
        else: Q={k:qa[k].slerp(qb[k] if qa[k].dot(qb[k])>=0 else -qb[k],wd) for k in qa}; l=la.lerp(lb,wd)
        for pb in arm.pose.bones:
            q=Q[pb.name]; 
            if pb.name in prev and prev[pb.name].dot(q)<0: q=-q
            prev[pb.name]=q; pb.rotation_quaternion=q; pb.keyframe_insert('rotation_quaternion',frame=f)
        arm.pose.bones['Hips'].location=l; arm.pose.bones['Hips'].keyframe_insert('location',frame=f); arm.keyframe_insert('location',frame=f); arm.keyframe_insert('rotation_euler',frame=f)
for f in range(-1,SET+2):
    run,st=camkey(f)
    for g,h in hands: # arms pump opposite to each other, then drop out of view after the turn
        up=sm((math.sin(st)*g+.25)/1.0)*run; h.location=(g*(.78-.26*up),-2.85+1.7*up,-1.72); h.rotation_euler=(-math.pi/2-.2-.4*up,0,g*(.12+.26*up)); h.keyframe_insert('location',frame=f); h.keyframe_insert('rotation_euler',frame=f)
R=sc.render; res=(540,960)
if mode=='bg': cycles(64,res,1.0); sc.frame_set(SET+1); R.filepath=sys.argv[2]; bpy.ops.render.render(write_still=True)
else:
    out,a,z,st=sys.argv[2],*map(int,sys.argv[3:6]); os.makedirs(out,exist_ok=True); cycles(6 if mode=='full' else 5,res,1.0); R.threads_mode='FIXED'; R.threads=int(os.environ.get('THREADS','2')); R.use_persistent_data=True; sc.cycles.max_bounces=3; R.use_motion_blur=True; R.motion_blur_shutter=.35
    if mode=='guy': bpy.ops.mesh.primitive_plane_add(size=18,location=(GX,6,.02)); bpy.context.object.is_shadow_catcher=True; R.film_transparent=True; R.image_settings.color_mode='RGBA'
    for f in range(a,z,st): sc.frame_set(f); R.filepath=f'{out}/{f:03d}.png'; bpy.ops.render.render(write_still=True)
