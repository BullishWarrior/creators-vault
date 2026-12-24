"""Dance previews: the empty hallway is rendered once, then only the Bellhop and his shadow for every frame.
python dance_preview.py bg OUT.png | frames DIR CLIP first step   (then lay the frames over the background with ffmpeg)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,json; from lib import *; import bellhop,hotel
mode=sys.argv[1]; Y=33; bpy.ops.wm.open_mainfile(filepath=ROOT+'/source/hotel.blend'); addon_utils.enable('cycles'); sc=bpy.context.scene; CAM=((0,Y-17,4.3),(0,Y,4.9),41)
if mode!='bg':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for e in json.load(open(ROOT+'/export/layout.json'))['layout']:
    if 'light' in e and abs(e['x'])<8 and 12<e['y']<80:
        pw,c,o=hotel.LC[e['light']]; q=e['yaw']; lamp((e['x']+o[0]*math.cos(q)-o[1]*math.sin(q),e['y']+o[0]*math.sin(q)+o[1]*math.cos(q),e['z']+o[2]),pw,c)
lamp((2.5,Y-11,9.5),900,(1,.78,.55),r=1); lamp((-3,Y+5,9),700,(1,.2,.1),r=.6)
if mode!='bg': lamp((-3.5,Y-10,7),1300,(1,.8,.6),r=1.2)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background'].inputs; b[0].default_value=(1,.55,.32,1); b[1].default_value=0 if mode=='bg' else .06
if mode=='bg': cycles(48,(540,960),.7); shoot(sys.argv[2],*CAM)
else:
    out,clip,a,st=sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); os.makedirs(out,exist_ok=True); keep=bellhop.ANIM[clip]; bellhop.ANIM.clear(); keep=(keep[0],keep[1]*2,1); bellhop.ANIM[clip]=keep; sc.render.fps=60 # previews run at 60 fps
    arm,ob=bellhop.make(bpy.data.materials['Palette'],coll('G')); arm.location=(0,Y,0); arm.animation_data.action=bpy.data.actions[clip]
    bpy.ops.mesh.primitive_plane_add(size=16,location=(0,Y,.02)); bpy.context.object.is_shadow_catcher=True
    cycles(4,(432,768),.7); r=sc.render; r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,.1,.93; # only the part he moves in
    sc.render.use_persistent_data=True; sc.cycles.max_bounces=2; sc.render.film_transparent=True; sc.render.image_settings.color_mode='RGBA'; sc.render.threads_mode='FIXED'; sc.render.threads=2
    for f in range(a,keep[1],st): sc.frame_set(f); shoot(f'{out}/{f:03d}.png',*CAM)
