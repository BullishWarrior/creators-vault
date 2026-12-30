# python gary_walk.py OUTDIR FROM TO   70 frames of Gary walking, a perfect loop; the belly hangs on a spring and is only moved by his own body
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv,A=[sys.argv[0],'/dev/null'],sys.argv[1:]; import bpy,math
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'gary_sheet.py')).read(); src=src[:src.index("Gary((-10.2")]+src[src.index("s=bpy.data.lights.new"):src.index("sc.render.engine=")]; exec(src.replace("__file__","sys.argv[0]"))
G=Gary(); S1=lambda x:math.sin(2*math.pi*x); F,ST,V=24,12/7,96/35 # frames a second, full steps a second, studs a second
def pose(t):
    q=t*ST; s=S1(q); G.r.location=(.12*s,-V*t,0); G.t.location=(0,0,.95+.16*abs(S1(q+.0))-.03); G.t.rotation_euler=(.03,.13*s,.10*S1(q+.25)); hop=[max(0,S1(q)),max(0,-S1(q))]
    for i,g in enumerate((-1,1)):
        c=S1(q+.25)*(1 if g<0 else -1); A_,L=G.lim[2*i],G.lim[2*i+1]; L.rotation_euler=(.55*c,-.13*s,0); A_.rotation_euler=(-.50*S1(q+.18)*(1 if g<0 else -1),-g*(.30+.10*abs(s)),0); G.elb[i].rotation_euler=(.25+.25*S1(q+.05)*(1 if g<0 else -1),0,0)
    G.h.rotation_euler=(.05*S1(2*q+.1),-.16*S1(q-.06),0)
K,C,H,LIM=260,6.5,1/240,(.20,.16,.24); P=None; vel=Vector(); tv=Vector(); last=None; OFF={}
for n in range(-2*240,int(3*240)): # let it swing for a while first, then remember every frame
    t=n*H; pose(t); bpy.context.view_layer.update(); M=G.t.matrix_world; T=M@Vector((0,-.6,1.0))
    if P is None: P=T.copy(); last=T.copy()
    tv=(T-last)/H; last=T.copy(); vel+=((T-P)*K-(vel-tv)*C)*H; P+=vel*H
    if n>=0 and n%10==0: d=M.to_3x3().inverted()@(P-T); OFF[n//10]=[l*math.tanh(x/l) for x,l in zip(d,LIM)]
print('SWING',[(round(min(o[i] for o in OFF.values()),2),round(max(o[i] for o in OFF.values()),2)) for i in range(3)])
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=720,900; sc.view_settings.view_transform='Standard'; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.use_persistent_data=True; cd.lens=50
for f in range(int(A[1]),int(A[2])):
    pose(f/F); G.jiggle(OFF[f]); y=-V*f/F; co.location=(6.2,y-13.5,3.4); co.rotation_euler=(Vector((0,y,2.15))-co.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{os.path.abspath(A[0])}/{f:04d}.png'; bpy.ops.render.render(write_still=True)
