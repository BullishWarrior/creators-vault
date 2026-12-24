"""The Bellhop: skinned mesh, skeleton, animations. python bellhop.py build | shot NAME"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,random,json; from lib import *; from mathutils import Euler,Quaternion
pi=math.pi; BONES=[('Root',(0,0,0),(0,0,.6),None),('Hips',(0,0,3.9),(0,0,4.4),'Root'),('Spine',(0,0,4.4),(0,0,5.3),'Hips'),('Chest',(0,0,5.3),(0,0,6.5),'Spine'),('Neck',(0,-.05,6.5),(0,-.2,7.05),'Chest'),('Head',(0,-.2,7.05),(0,-.2,8.3),'Neck'),('Jaw',(0,.75,7.75),(0,-1.2,7.35),'Head'),('Hat',(.2,-.15,8.45),(.25,-.15,9.1),'Head')]
for s,g in(('L',1),('R',-1)):
    BONES+=[('UpperArm'+s,(g*.85,0,6.3),(g*1.25,.12,4.25),'Chest'),('Forearm'+s,(g*1.25,.12,4.25),(g*1.4,-.05,2.2),'UpperArm'+s),('Hand'+s,(g*1.4,-.05,2.2),(g*1.42,-.08,1.55),'Forearm'+s)]
    for i in range(3):
        y=(i-1)*.27; BONES+=[(f'Finger{i}{s}A',(g*1.44,y-.08,1.6),(g*1.5,y*1.35-.1,1.05),'Hand'+s),(f'Finger{i}{s}B',(g*1.5,y*1.35-.1,1.05),(g*1.44,y*1.5-.12,.42),f'Finger{i}{s}A')]
    BONES+=[(f'Thumb{s}A',(g*1.36,-.32,1.95),(g*1.26,-.68,1.5),'Hand'+s),(f'Thumb{s}B',(g*1.26,-.68,1.5),(g*1.24,-.78,1.05),f'Thumb{s}A')]
    BONES+=[('Thigh'+s,(g*.36,0,3.9),(g*.44,-.08,2.1),'Hips'),('Shin'+s,(g*.44,-.08,2.1),(g*.46,.1,.4),'Thigh'+s),('Foot'+s,(g*.46,.1,.4),(g*.5,-.95,.12),'Shin'+s),('Tail'+s,(g*.4,.5,4.1),(g*.5,.75,2.6),'Hips')]
IDB={b[0]:i for i,b in enumerate(BONES)}; BB={b[0]:b for b in BONES}
def chain(names,w=.3):
    """smooth weights along a chain of bones"""
    J=[Vector(BB[n][1]) for n in names]+[Vector(BB[names[-1]][2])]
    def f(p):
        best=min(range(len(names)),key=lambda i:(p-(J[i]+(J[i+1]-J[i])*max(0,min(1,(p-J[i]).dot(J[i+1]-J[i])/(J[i+1]-J[i]).length_squared)))).length); d={IDB[names[best]]:1.0}
        for j,o in((best,best-1),(best+1,best+1)):
            if 0<=o<len(names):
                ax=(J[best+1]-J[best]).normalized(); q=abs((p-J[j]).dot(ax))
                if q<w: x=.5*(1-q/w); d={IDB[names[best]]:1-x,IDB[names[o]]:x}
        return d
    return f
def rig(n): return {IDB[n]:1.0}
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def limb(b,pts,rad,color,w,seg=9,wr=.035,seed=0,n=12):
    rng=random.Random(seed); P=[];Rr=[]
    for k in range(len(pts)-1):
        for i in range(seg+(k==len(pts)-2)):
            t=i/seg; P.append(lerp(pts[k],pts[k+1],t)); near=min(t if k else 1,(1-t) if k<len(pts)-2 else 1); Rr.append(rad[k]+(rad[k+1]-rad[k])*t+wr*.45*(1 if i%2 else -1)*(1.6 if near<.35 else .6)*rng.uniform(.6,1.2))
    b.tube(P,Rr,color,n,w=w)
def rags(b,c,r,z,color,w,n=11,l=.5,seed=1,sy=1):
    rng=random.Random(seed)
    for i in range(n):
        a=2*pi*i/n; a2=2*pi*(i+1)/n; h=l*rng.uniform(.35,1); m=(a+a2)/2+rng.uniform(-.1,.1); p=lambda q,k,zz:(c[0]+math.cos(q)*r*k,c[1]+math.sin(q)*r*k*sy,zz)
        V=[p(a,1,z),p(a2,1,z),p(m,1.12,z-h)]; b.poly(V,[(0,2,1)],color,w=w); b.poly([(x*.999+c[0]*.001,y*.999+c[1]*.001,q) for x,y,q in V],[(0,1,2)],color,w=w)
HZ=7.05; HY=-.2
def rad(z): return 1.16*math.sqrt(max(0,1-(max(z-.12,0)/1.42)**2))+.2*max(0,1-z/.22)**1.5
def split(a): a=abs((a+pi)%(2*pi)-pi); return .40+.40*min(1,a/1.45)**2
def on(a,z,k=1.0): r=rad(z)*k; return(math.sin(a)*r,HY-math.cos(a)*r,HZ+z)
def body(b):
    # coat
    prof=[(.62,3.75),(.66,4.0),(.6,4.35),(.58,4.7),(.66,5.2),(.78,5.7),(.86,6.1),(.78,6.42),(.42,6.6),(.3,6.66)]
    b.lathe(prof,'uniform',22,(0,0,0),Matrix.Diagonal((1.05,.72,1,1)),w=chain(['Hips','Spine','Chest'],.4))
    b.lathe([(.69,4.28),(.7,4.36),(.69,4.5)],'oldbrass',22,(0,0,0),Matrix.Diagonal((1.05,.74,1,1)),w=rig('Hips')); b.box((0,-.53,4.24),(.34,.08,.32),'oldbrass',.03,w=rig('Hips'))
    rags(b,(0,0),.68,3.85,'uniformdk',rig('Hips'),16,.75,3,.72)
    for i in range(5):
        z=4.72+i*.34; y=-(.42+.04*i)-.03; wt=chain(['Hips','Spine','Chest'],.4)
        if i!=2: b.ball((-.27,y,z),.075,'oldbrass',8,6,w=wt)
        if i!=4: b.ball((.27,y,z),.075,'oldbrass',8,6,w=wt)
        if i not in(2,): b.box((0,y-.01,z-.025),(.5,.03,.05),'oldbrass',.005,w=wt)
    b.lathe([(.4,6.55),(.46,6.68),(.44,6.86),(.36,6.88)],'uniformdk',16,w=rig('Chest')); b.lathe([(.47,6.6),(.48,6.65),(.47,6.7)],'oldbrass',16,w=rig('Chest'))
    limb(b,[(0,0,6.5),(0,-.2,7.2)],[.17,.14],'trouser',rig('Neck'),6,.03)
    for s,g in(('L',1),('R',-1)):
        A,B,Cc,D=(BB['UpperArm'+s][1],BB['Forearm'+s][1],BB['Hand'+s][1],BB['Hand'+s][2]); aw=chain(['UpperArm'+s,'Forearm'+s])
        limb(b,[A,B,lerp(B,Cc,.9)],[.27,.21,.2],'uniform',aw,11,.03,g+5); rags(b,(g*1.38,-.02),.2,2.5,'uniform',rig('Forearm'+s),8,.45,g+9)
        limb(b,[lerp(B,Cc,.8),Cc],[.12,.1],'trouser',rig('Forearm'+s),4,.01)
        b.ball((g*.88,0,6.36),(.38,.4,.17),'oldbrass',14,8,w=rig('UpperArm'+s))
        for k in range(8):
            if (k+g)%4==0: continue
            a=k*pi/4; x,y=g*.88+math.cos(a)*.34,math.sin(a)*.35; b.cyl((x,y,5.98),(x,y,6.32),.035,.03,'oldbrass',5,w=rig('UpperArm'+s))
        b.lathe([(.2,2.08),(.25,2.16),(.24,2.32),(.17,2.36)],'glove',12,(g*1.4,-.05,0),w=rig('Hand'+s)); b.ball((g*1.42,-.07,1.86),(.23,.42,.38),'glove',14,9,w=rig('Hand'+s))
        for i in range(3):
            y=(i-1)*.27; n=[f'Finger{i}{s}A',f'Finger{i}{s}B']; limb(b,[(g*1.43,y-.08,1.75),BB[n[1]][1],BB[n[1]][2]],[.15,.135,.075],'glove',chain(n,.14),4,.008,i,9)
        n=[f'Thumb{s}A',f'Thumb{s}B']; limb(b,[BB[n[0]][1],BB[n[1]][1],BB[n[1]][2]],[.16,.135,.08],'glove',chain(n,.14),4,.008,7,9)
        T,K,F=BB['Thigh'+s][1],BB['Shin'+s][1],BB['Foot'+s][1]; limb(b,[(T[0],0,4.15),K,lerp(K,F,.86)],[.33,.22,.2],'trouser',chain(['Thigh'+s,'Shin'+s]),10,.028,g+20); rags(b,(g*.455,.07),.2,.72,'trouser',rig('Shin'+s),8,.34,g+30)
        b.tube([(T[0]+g*.33,0,3.9),(K[0]+g*.225,-.08,2.1)],.035,'oldbrass',5,w=rig('Thigh'+s))
        b.cyl((F[0],.1,.2),(F[0],.1,.6),.17,.14,'shoe',10,w=rig('Foot'+s)); b.ball((F[0]+g*.02,-.33,.2),(.27,.72,.22),'shoe',16,9,w=rig('Foot'+s)); b.box((F[0]+g*.02,-.33,0),(.46,1.3,.1),'black',.04,w=rig('Foot'+s)); b.ball((F[0]+g*.05,-1,.32),(.13,.16,.15),'shoe',8,6,w=rig('Foot'+s))
        V=[(g*.1,.52,4.2),(g*.62,.36,4.2),(g*.78,.72,2.9),(g*.62,.9,2.35),(g*.5,.82,2.75),(g*.33,.98,2.2),(g*.16,.78,2.8)]; fc=[(0,1,2,3,4,5,6)] if g<0 else [(6,5,4,3,2,1,0)]
        b.poly(V,fc,'uniformdk',w=rig('Tail'+s)); b.poly([(x,y-.04,z) for x,y,z in V],[f[::-1] for f in fc],'uniform',w=rig('Tail'+s))
    # bell head: skull + hinged jaw, split along the grin
    N1=40
    def patch(lo,hi,bone,rows,k=1.0,color='oldbrass',inv=False):
        V=[];F=[]
        for j in range(rows+1):
            for i in range(N1):
                a=2*pi*i/N1; z=lo(a)+(hi(a)-lo(a))*(j/rows)**(.8 if rows>5 else 1); V.append(on(a,z,k))
        for j in range(rows):
            for i in range(N1): q=(j*N1+i,j*N1+(i+1)%N1,(j+1)*N1+(i+1)%N1,(j+1)*N1+i); F.append(q[::-1] if inv else q)
        b.poly(V,F,color,smooth=True,w=rig(bone))
    top=1.535
    patch(split,lambda a:top,'Head',9); patch(split,lambda a:top,'Head',6,.95,'void',True)
    patch(lambda a:0,split,'Jaw',5); patch(lambda a:0,split,'Jaw',4,.94,'void',True)
    b.lathe([(1.34,-.02),(1.4,-.1),(1.3,-.2),(.4,-.16),(.3,-.1)],'darkwood',32,(0,HY,HZ),w=rig('Jaw')); b.lathe([(.9,-.05),(.9,.0)],'void',20,(0,HY,HZ),w=rig('Jaw'))
    # lips
    for bone,dz in(('Head',.02),('Jaw',-.02)): b.tube([on(-1.42+2.84*i/28,split(-1.42+2.84*i/28)+dz,1.01) for i in range(29)],.032,'rust',6,w=rig(bone))
    rng=random.Random(2)
    for i in range(17):
        a=-1.32+2.64*i/16; w2=.078
        for bone,up in(('Head',0),('Jaw',1)):
            aa=a+(.08 if up else 0); 
            if (bone,i) in(('Head',5),('Jaw',11)) or aa>1.36: continue
            l=rng.uniform(.17,.3)*(1.25 if abs(a)<.6 else .85); z=split(aa); d=l if up else -l; tip=on(aa+rng.uniform(-.03,.03),max(z+d,.02),.99 if up else 1.03); A,B=on(aa-w2,z,1.02 if not up else .99),on(aa+w2,z,1.02 if not up else .99); back=on(aa,z,.88)
            b.poly([A,B,tip,back],[(0,1,2),(1,3,2),(3,0,2)] if not up else [(1,0,2),(3,1,2),(0,3,2)],'tooth',w=rig(bone))
    b.cyl((0,HY+.1,HZ+.45),(0,HY+.1,HZ+1.45),.05,.05,'steel',7,w=rig('Head')); b.ball((0,HY+.05,HZ+.42),.24,'oldbrass',12,8,w=rig('Head'))
    for g in(-1,1):
        p=on(g*.42,1.02,.93); b.ball(p,(.27,.2,.33),'void',14,9,w=rig('Head')); b.tube([(p[0]+math.cos(t*pi/9)*.27,p[1]-.13+abs(math.cos(t*pi/9))*.05*0+math.sin(t*pi/9)*.09+ (.05 if g*math.cos(t*pi/9)>0 else 0),p[2]+math.sin(t*pi/9)*.34) for t in range(19)],.045,'rust',6,w=rig('Head'))
    for pts in(((.95,1.35),(.8,1.15),(.98,1.02),(.86,.86)),((-.12,1.44),(-.05,1.3),(-.16,1.2),(-.08,1.08)),((-1.5,1.2),(-1.3,1.05),(-1.42,.95))): b.tube([on(a,z,1.004) for a,z in pts],[.012]+[.024]*(len(pts)-2)+[.006],'void',5,w=rig('Head'))
    H=Matrix.Translation((.2,-.18,8.5))@Euler((.05,.24,0)).to_matrix().to_4x4()
    for pr,c in(([(.47,0),(.52,.5),(.48,.55),(.1,.57)],'uniform'),([(.49,0),(.51,.06),(.5,.13)],'oldbrass'),([(.1,.56),(.1,.64)],'oldbrass')): b.lathe(pr,c,20,(0,0,0),H,w=rig('Hat'))
    b.ball(H@Vector((0,0,.7)),.1,'oldbrass',8,6,w=rig('Hat'))
def eyes(b):
    for g in(-1,1): p=on(g*.42,1.02,.93); b.ball((p[0],p[1]-.2,p[2]-.02),(.085,.05,.1),'glowwhite',10,7,w=rig('Head'))
# ---------------------------------------------------------------- animation: global-axis rotations in radians per bone
def S(x): return math.sin(2*pi*x)
def base():
    p={'Spine':(.12,0,0),'Chest':(.16,0,0),'Neck':(.2,0,0),'Head':(-.38,0,0)}
    for s,g in(('L',1),('R',-1)):
        p['UpperArm'+s]=(-.12,-g*.1,0); p['Forearm'+s]=(-.22,0,0)
        for i in range(3): p[f'Finger{i}{s}A']=(0,g*.18,0); p[f'Finger{i}{s}B']=(0,g*.32,0)
        p['Thigh'+s]=(-.12,-g*.04,0); p['Shin'+s]=(.22,0,0); p['Foot'+s]=(-.1,0,0)
    return p
def add(p,**k):
    for n,v in k.items(): o=p.get(n,(0,0,0)); p[n]=tuple(o[i]+v[i] for i in range(3))
    return p
def idle(t):
    p=base(); tw=max(0,1-abs((t-.62)/.05)); return add(p,Chest=(.04*S(t),0,0),Head=(.03*S(t+.2),.16+.05*S(t)+.45*tw,0),Jaw=(.05+.04*S(t),0,0),UpperArmL=(.03*S(t),0,0),UpperArmR=(.03*S(t+.1),0,0),ForearmL=(-.05*S(t),0,0),Finger0LB=(0,.2*S(2*t),0),Finger1LB=(0,.2*S(2*t+.2),0),Finger2LB=(0,.2*S(2*t+.4),0),TailL=(.05*S(t),0,0),TailR=(.05*S(t+.3),0,0))
def gait(t,leg,knee,arm,lean,bob):
    p=base(); add(p,Spine=(lean,0,.08*S(t)),Chest=(lean*.6,0,-.16*S(t)),Head=(-lean*1.5,.1*S(t),0),Hips=(0,.05*S(t),0),Jaw=(.08+.06*S(2*t),0,0))
    for s,o in(('L',0),('R',.5)): 
        q=t+o; add(p,**{'Thigh'+s:(-leg*S(q),0,0),'Shin'+s:(knee*max(0,S(q+.2)),0,0),'Foot'+s:(leg*.45*S(q)-.3*max(0,S(q+.2)),0,0),'UpperArm'+s:(arm*S(q),0,0),'Forearm'+s:(-.15-.25*max(0,-S(q)),0,0),'Tail'+s:(.15+.2*S(2*t+.1),0,0)})
    return p
def walk(t): return add(gait(t,.42,.55,.3,.05,0),Head=(0,.22*S(t+.1),0))
def chase(t):
    p=gait(t,.85,1.35,.12,.24,0)
    for s,g in(('L',1),('R',-1)): 
        add(p,**{'UpperArm'+s:(-1.55+.18*S(t+(g>0)*.5),-g*.22,0),'Forearm'+s:(-.05,0,0)}); 
        for i in range(3): p[f'Finger{i}{s}A']=(-.25,-g*.1,(i-1)*0); p[f'Finger{i}{s}B']=(-.55,0,0)
    return add(p,Jaw=(.34+.14*S(2*t),0,0),Head=(-.12,.12*S(2*t),0))
def dance(t):
    p=base(); q=2*t; sw=S(q); hit=abs(S(q)); second=t>=.5
    add(p,Hips=(0,.17*sw,.22*sw),Spine=(-.05,-.16*sw,0),Chest=(-.08,-.18*sw,-.2*sw),Neck=(0,.12*sw,0),Head=(.22*S(2*q),.3*sw,0),Jaw=(.12+.16*hit,0,0),Hat=(0,-.12*sw,0))
    for s,g in(('L',1),('R',-1)):
        up=max(0,g*sw); dn=max(0,-g*sw)
        add(p,**{'Thigh'+s:(-.95*up-.12*hit,-g*(.16+.2*up),0),'Shin'+s:(1.45*up+.2*hit,0,0),'Foot'+s:(-.45*up,0,0),'Tail'+s:(.1,.4*sw,0)})
        if (s=='L')^second: add(p,**{'UpperArm'+s:(-.35,-g*(2.35+.25*sw),0),'Forearm'+s:(-.1,-g*(.5+.45*S(q+.12)),0)})
        else: add(p,**{'UpperArm'+s:(.35,-g*.75,0),'Forearm'+s:(-.55,g*1.55,0)})
    return p
def catch(t):
    k=min(1,t/.3); k=k*k*(3-2*k); sh=math.sin(t*90)*.05*(t>.3); p=base(); add(p,Spine=(.3*k,0,0),Chest=(.3*k,0,0),Neck=(.15*k,0,0),Head=(-.55*k,sh*1.5,sh),Jaw=(.62*k,0,0))
    for s,g in(('L',1),('R',-1)):
        add(p,**{'UpperArm'+s:(-1.75*k,-g*.55*k,0),'Forearm'+s:(-.25*k,g*.3*k,0),'Thigh'+s:(-.35*k*g,0,0),'Shin'+s:(.25*k,0,0)})
        for i in range(3): p[f'Finger{i}{s}A']=(-.1*k,-g*.25*k,0); p[f'Finger{i}{s}B']=(-.75*k,0,0)
    return p
def bow(t):
    k=S(min(t,1)/2); k=max(0,k)**.6; p=base(); return add(p,Spine=(.55*k,0,0),Chest=(.35*k,0,0),Neck=(.1*k,0,0),Head=(.15*k,0,0),UpperArmL=(-.55*k,.45*k,0),ForearmL=(-1.2*k,1.0*k,0),UpperArmR=(.5*k,.9*k,0),ThighL=(-.35*k,0,0),ThighR=(.2*k,0,0),ShinR=(.15*k,0,0),FootR=(-.3*k,0,0),Jaw=(.1,0,0))
ANIM=dict(Idle=(idle,72,1),Walk=(walk,36,1),Chase=(chase,18,1),Dance=(dance,64,1),Catch=(catch,30,0),Bow=(bow,60,0))
def pose(arm,p):
    for pb in arm.pose.bones:
        R=Euler(p.get(pb.name,(0,0,0))).to_matrix(); r=pb.bone.matrix_local.to_3x3(); pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(r.inverted()@R@r).to_quaternion(); pb.location=(0,0,0)
    bpy.context.view_layer.update(); lo=9
    for s in 'LR':
        f=arm.pose.bones['Foot'+s]; M=f.matrix@f.bone.matrix_local.inverted(); g=1 if s=='L' else -1
        lo=min(lo,*(( M@Vector((g*.48,y,0))).z for y in(.3,-.98)))
    h=arm.pose.bones['Hips']; h.location=h.bone.matrix_local.to_3x3().inverted()@Vector((0,0,-lo)); bpy.context.view_layer.update()
def make(M,C):
    a=bpy.data.armatures.new('BellhopRig'); arm=bpy.data.objects.new('BellhopRig',a); C.objects.link(arm); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
    for n,h,t,p in BONES:
        e=a.edit_bones.new(n); e.head=h; e.tail=t
        if p: e.parent=a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); out=[]
    for n,f in(('Bellhop_Body',body),('Neon_BellhopEyes',eyes)):
        b=Build(); f(b); me=b.mesh(n,M); o=link(n,me,C); [o.vertex_groups.new(name=x[0]) for x in BONES]; o.parent=arm; m=o.modifiers.new('Rig','ARMATURE'); m.object=arm; out.append(o); print(n,'tris',tris(me),'height',max(v.co.z for v in me.vertices)); print(' unweighted verts',sum(not v.groups for v in me.vertices),'max influences',max(len(v.groups) for v in me.vertices))
    arm.animation_data_create()
    for n,(f,N1,loop) in ANIM.items():
        act=bpy.data.actions.new(n); act.use_fake_user=True; arm.animation_data.action=act; prev={}
        for fr in range(0,N1+1,2 if N1>20 else 1):
            pose(arm,f(fr/N1 if not loop or fr<N1 else 0))
            for pb in arm.pose.bones:
                q=pb.rotation_quaternion
                if pb.name in prev and prev[pb.name].dot(q)<0: q.negate()
                prev[pb.name]=q.copy(); pb.keyframe_insert('rotation_quaternion',frame=fr)
            arm.pose.bones['Hips'].keyframe_insert('location',frame=fr)
    arm.animation_data.action=None; pose(arm,{}); arm.pose.bones['Hips'].location=(0,0,0); return arm,out
def setpose(arm,n,t): arm.animation_data.action=None; pose(arm,ANIM[n][0](t))
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); sc=bpy.context.scene; sc.render.fps=30; M=mat('BellhopPalette',*make_palette(),strength=9); C=coll('BELLHOP'); arm,obs=make(M,C)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/source/bellhop.blend',compress=True)
    kw=dict(use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,path_mode='COPY',embed_textures=True,mesh_smooth_type='FACE',bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0)
    bpy.ops.object.select_all(action='SELECT'); E=ROOT+'/export/bellhop/'; os.makedirs(E,exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=E+'Bellhop.fbx',bake_anim=False,**kw)
    for n,(f,N1,l) in ANIM.items(): 
        arm.animation_data.action=bpy.data.actions[n]; sc.frame_start,sc.frame_end=0,N1; sc.frame_set(0); bpy.ops.export_scene.fbx(filepath=f'{E}Anim_{n}.fbx',bake_anim=True,**kw)
def sheet():
    bpy.ops.wm.open_mainfile(filepath=ROOT+'/source/bellhop.blend'); arm=bpy.data.objects['BellhopRig']; dg=None; sc=bpy.context.scene; C=coll('sheet')
    L=[('Idle',0,0),('Idle',0,pi*.8),('Walk',.2,.5),('Chase',.28,.45),('Dance',.12,0),('Dance',.62,-.3),('Catch',.6,.35),('Bow',.5,.6)]
    for i,(n,t,y) in enumerate(L):
        setpose(arm,n,t); dg=bpy.context.evaluated_depsgraph_get()
        for o in list(arm.children): me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); link('s',me,C,(i*6.2,0,0),y)
    for o in list(arm.children): o.hide_render=True
    b=Build(); b.box((19,0,-.3),(300,300,.3),'grey'); link('g',b.mesh('g',bpy.data.materials['BellhopPalette']),C)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.5,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
    lamp((0,-25,28),16000,(1,.88,.7),kind='AREA',target=(19,0,4),size=8); lamp((42,14,16),9000,(1,.25,.15),kind='AREA',target=(19,0,5),size=8)
    cycles(40,(2000,620)); shoot(ROOT+'/previews/bellhop_poses.png',(21.7,-52,7.5),(21.7,0,4.7),37)
if __name__=='__main__': build() if sys.argv[1]=='build' else sheet()
