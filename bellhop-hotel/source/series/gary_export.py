# python gary_export.py OUT.glb   his head as a light mesh for Roblox: one object per colour
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); from gary_model import *
H=ge(None); Gary.face(H,.92); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); G={}
for o in [o for o in bpy.context.scene.objects if o.type in('MESH','CURVE')]:
    bm=bmesh.new(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); G.setdefault(o.data.materials[0].name,[]).append(me)
for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
N={SKIN:'Skin','fbfaf4':'Eyes',BLK:'Pupils',HAIR:'Hair','4a0f14':'Mouth','e0707c':'Tongue','fff6d8':'Teeth'}; tot=0
for k,l in G.items():
    bm=bmesh.new(); [bm.from_mesh(m) for m in l]; me=bpy.data.meshes.new('m'); bm.to_mesh(me); me.materials.clear(); me.materials.append(bpy.data.materials[k]); [setattr(f,'material_index',0) for f in me.polygons]; nm='Gary_'+next(v for h,v in N.items() if h in k); o=bpy.data.objects.new(nm,me); bpy.context.scene.collection.objects.link(o); me.calc_loop_triangles(); n=len(me.loop_triangles); lim=9000 if 'Skin' in nm else 2500
    if n>lim: d=o.modifiers.new('d','DECIMATE'); d.ratio=lim/n
    me.shade_smooth(); q=len(bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())).polygons); print('PART',nm,n,'->',q)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(sys.argv[1]),export_apply=True)
