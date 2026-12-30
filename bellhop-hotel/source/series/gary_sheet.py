# python gary_sheet.py OUT.png   Gary from the front, the side, the back, and after the Bellhop hit him
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bpy,math; bpy.ops.wm.read_factory_settings(use_empty=True); from gary_model import *
sc=bpy.context.scene; W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.42,.66,.95,1); W.node_tree.nodes['Background'].inputs[1].default_value=.85
m=bpy.data.materials.new('floor'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; t=n.nodes.new('ShaderNodeTexChecker'); t.inputs['Scale'].default_value=.25; t.inputs[1].default_value=(.155,.165,.18,1); t.inputs[2].default_value=(.185,.195,.21,1); c=n.nodes.new('ShaderNodeTexCoord'); n.links.new(c.outputs['Object'],t.inputs[0]); n.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8
bm=bmesh.new(); bmesh.ops.create_grid(bm,size=200); gmesh(None,bm,m)
Gary((-10.2,0,0)); Gary((-4.2,0,0),(0,0,-math.pi/2)); Gary((1.6,0,0),(0,0,math.pi))
Gary((10.6,.3,1.22),(-math.pi/2+.10,.0,math.pi/2-.35),arms=((-2.5,.35,.3),(-.5,1.25,-.5)),legs=((0,0,0),(-.35,.35,-.3)),head=(-.55,.0,.5),noleg=True,shock=True); L=ge(None,(12.4,-2.7,.42),(math.pi/2,0,2.3)); Gary.leg(L,-1)
s=bpy.data.lights.new('s','SUN'); s.energy=3.4; s.angle=.03; so=bpy.data.objects.new('s',s); sc.collection.objects.link(so); so.rotation_euler=(.75,.12,.55)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); FACE=len(sys.argv)>2 # a second word: draw the face close up
co.location=(0,-34,6.2); co.rotation_euler=(Vector((0,0,2.1))-co.location).to_track_quat('-Z','Y').to_euler(); cd.lens=44; sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.resolution_x,sc.render.resolution_y=1920,800; sc.view_settings.view_transform='Standard'; 
if FACE:
    [setattr(o,'hide_render',True) for o in sc.objects if o.type in('MESH','CURVE') and o.data.name!='g' and 0]; G=[Gary((60+i*5.0,0,0),(0,0,a)) for i,a in enumerate((0,-.75,-math.pi/2))]; co.location=(64.6,-15,4.6); co.rotation_euler=(Vector((64.6,0,4.12))-co.location).to_track_quat('-Z','Y').to_euler(); cd.type='ORTHO'; cd.ortho_scale=6.2
    for g_,x in zip(G,(62.5,64.6,66.7)): g_.r.location=(x,0,0); [o.__setattr__('hide_render',True) for l in g_.lim for o in[l,*l.children_recursive]]
sc.render.filepath=os.path.abspath(sys.argv[1]); bpy.ops.render.render(write_still=True)
