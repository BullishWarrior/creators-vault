# python gary_export.py OUT.glb   all of Gary for Roblox: one mesh per limb and colour, named Gary_<Limb>_<Colour>, light enough to import
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); from gary_model import *
G=Gary(arms=((0,.22,.10),)*2); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
L={G.h:'Head',G.b:'Belly',G.lim[0]:'RightUpperArm',G.lim[2]:'LeftUpperArm',G.elb[0]:'RightLowerArm',G.elb[1]:'LeftLowerArm',G.lim[1]:'RightLeg',G.lim[3]:'LeftLeg',G.t:'Torso'}
C={SKIN:'Skin','fbfaf4':'Eyes',BLK:'Pupils',HAIR:'Hair','4a0f14':'Mouth','e0707c':'Tongue','fff6d8':'Teeth',SHIRT:'Shirt',WHT:'White',RED:'Red',YEL:'Yellow','f07c1e':'Orange','3a6fd0':'Blue','fff2cf':'Buttons'}
B={'Skin':5000,'Shirt':3500,'White':3500,'Red':2500}; Q={}; piv={n:o.matrix_world.translation.copy() for o,n in L.items()}
for o in [o for o in bpy.context.scene.objects if o.type in('MESH','CURVE')]:
    q=o
    while q not in L: q=q.parent
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); me.transform(Matrix.Translation(-piv[L[q]])); k=o.data.materials[0].name; Q.setdefault((L[q],next(v for h,v in C.items() if h in k),k),[]).append(me)
for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
tot=0; hi=0
for (l,c,k),ms in sorted(Q.items(),key=lambda e:e[0][:2]):
    bm=bmesh.new(); [bm.from_mesh(m) for m in ms]; me=bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(bpy.data.materials[k]); [setattr(f,'material_index',0) for f in me.polygons]; o=bpy.data.objects.new(f'Gary_{l}_{c}',me); bpy.context.scene.collection.objects.link(o); o.location=piv[l]; me.calc_loop_triangles(); n=len(me.loop_triangles); lim=6000 if (l,c)==('Head','Skin') else B.get(c,1600)
    if n>lim: d=o.modifiers.new('d','DECIMATE'); d.ratio=lim/n
    me.shade_smooth(); r=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); r.calc_loop_triangles(); m=len(r.loop_triangles); tot+=m; hi=max(hi,m); print('PART',o.name,m)
print('PART total',tot,'biggest',hi); [print('PART joint',n,[round(x,2) for x in p]) for n,p in piv.items()]
bpy.ops.export_scene.gltf(filepath=os.path.abspath(sys.argv[1]),export_apply=True)
