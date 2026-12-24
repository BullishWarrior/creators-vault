"""python dance_preview.py check OUT.png | frames DIR first step   -> renders of the Dance loop"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math; from lib import *; import bellhop
mode=sys.argv[1]
if mode=='check':
    bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); M=mat('P',*make_palette(),strength=9); C=coll('B'); arm,ob=bellhop.make(M,C); S=coll('S')
    worst=0
    for i in range(24):
        bellhop.setpose(arm,'Dance',i/24); p=bellhop.dance(i/24); worst=max(worst,p['_ankleL'],p['_ankleR']); dg=bpy.context.evaluated_depsgraph_get()
        if i%2==0:
            k=i//2
            for o in ob: link('s',bpy.data.meshes.new_from_object(o.evaluated_get(dg)),S,((k%6)*5.2,0,-(k//6)*10.6))
    print('foot slip',worst)
    for o in ob: o.hide_render=True
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.65,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
    lamp((0,-40,30),30000,(1,.9,.8),kind='AREA',target=(13,0,0),size=10); cycles(12,(1700,1120)); shoot(sys.argv[2],(13,-70,-.8),(13,0,-.8),50,33)
else:
    import json,hotel; out,a,st=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(out,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ROOT+'/source/hotel.blend'); addon_utils.enable('cycles'); Y=33
    for e in json.load(open(ROOT+'/export/layout.json'))['layout']:
        if 'light' in e and abs(e['x'])<8 and 12<e['y']<80:
            pw,c,o=hotel.LC[e['light']]; q=e['yaw']; lamp((e['x']+o[0]*math.cos(q)-o[1]*math.sin(q),e['y']+o[0]*math.sin(q)+o[1]*math.cos(q),e['z']+o[2]),pw,c)
    lamp((2.5,Y-11,9.5),900,(1,.78,.55),r=1); lamp((-3,Y+5,9),700,(1,.2,.1),r=.6)
    arm,ob=bellhop.make(bpy.data.materials['Palette'],coll('G')); arm.location=(0,Y,0); arm.animation_data.action=bpy.data.actions['Dance']; sc=bpy.context.scene
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
    sc.frame_set(0); q0=arm.pose.bones['HandL'].matrix.translation.copy(); sc.frame_set(6); print('moves',(arm.pose.bones['HandL'].matrix.translation-q0).length)
    cycles(14,(540,960),.7); sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.35; sc.render.use_persistent_data=True; sc.cycles.max_bounces=3
    for f in range(a,24,st): sc.frame_set(f); shoot(f'{out}/{f:03d}.png',(.0,Y-15,4.2),(0,Y,4.7),44)
