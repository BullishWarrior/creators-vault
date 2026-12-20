# Builds the Locked In gameshow set in Blender (flat emission colours + inverted-hull outlines) and imports the cast.
# Characters: drop the Quaternius "Universal Base Characters" glTF files in locked-in/models/universal/ (any *.glb / *.gltf).
# If none are found it uses locked-in/models/max.glb for the host and leaves the contestant seats empty.
# Run: python build_set.py [out.blend] [render.png]
import bpy, math, os, sys, glob
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.join(HERE, '..', 'models')
OUT_BLEND = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'models', 'locked_in_set.blend')
OUT_PNG = sys.argv[2] if len(sys.argv) > 2 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def hexrgb(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))   # sRGB hex -> linear
_m = {}
def flat(h):
    if h in _m: return _m[h]
    m = bpy.data.materials.new(h); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*hexrgb(h), 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); _m[h] = m; return m
def outline_mat():
    m = bpy.data.materials.new('outline'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    g = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0, 0, 0, 1); mx = nt.nodes.new('ShaderNodeMixShader'); o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(g.outputs['Backfacing'], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
black = outline_mat()   # shows only the far side of the flipped shell, which is the outline
def outline(o, t=.03):
    o.data.materials.append(black)
    md = o.modifiers.new('outline', 'SOLIDIFY'); md.thickness = t; md.offset = 1; md.use_flip_normals = True; md.material_offset = len(o.data.materials) - 1
def put(o, name, color, ol=True, t=.03):
    o.name = name; o.data.materials.append(flat(color))
    if ol: outline(o, t)
    return o
def box(name, loc, size, color, ol=True):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True); return put(o, name, color, ol)
def cyl(name, loc, r1, r2, h, color, ol=True):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1, radius2=r2, depth=h, location=loc); return put(bpy.context.active_object, name, color, ol)
def text(name, s, loc, size, color):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2, 0, 0)); o = bpy.context.active_object; o.data.body = s; o.data.size = size
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = .01; o.data.materials.append(flat(color)); o.name = name; return o

# Blender: x right, y depth (front of set = -y toward the camera), z up. Three.js scene maps (x, y, z) -> (x, z, -y).
# floor, wall
box('floor', (0, 0, -.05), (22, 16, .1), '#e3d3a4', False)
box('wall', (0, 7.2, 7), (40, .2, 14), '#1a7d8c', False)
box('wallband', (0, 7.05, 1.6), (40, .1, 3.2), '#0f4c5c', False)
# LED sign + sentence board
box('sign', (0, 6.9, 8.55), (5.2, .15, 1.8), '#000000', False); box('sign_screen', (0, 6.85, 8.55), (4.9, .1, 1.5), '#12356b', False)
text('sign_text', 'LOCKED IN', (0, 6.75, 8.55), .8, '#ffd23f')
for i, w in enumerate(('?', '?', '?')):
    x = (i - 1) * 1.75; box('tile_frame%d' % i, (x, 6.9, 6.95), (1.62, .12, 1.0), '#000000', False); box('tile%d' % i, (x, 6.85, 6.95), (1.5, .1, .88), '#12356b', False)
    text('tile_text%d' % i, w, (x, 6.75, 6.95), .6, '#f4e9cd')
for x in (-3.35, 3.35): box('lightbar', (x, 6.9, 4.9), (.2, .1, 8.2), '#ffd23f')
# host platform + podium step
cyl('step', (0, 2.6, .125), 2.7, 2.8, .25, '#0f4c5c'); cyl('platform', (0, 2.6, 1.1), 2.1, 1.9, 2.2, '#e8a317')
cyl('ring', (0, 2.6, .01), 2.78, 2.78, .02, '#ff8a30', False)
# contestant desks
SEATS = [(-2.2, 'BIG RON'), (0, 'DALE'), (2.2, 'PRIYA')]
for x, n in SEATS:
    box('desk_' + n, (x, -.72, .47), (1.9, .9, .94), '#0f4c5c'); box('trim_' + n, (x, -.72, .97), (1.94, .94, .12), '#ff8a30')
    box('plaque_' + n, (x, -1.2, .5), (1.5, .04, .4), '#071a26', False); text('plaque_text_' + n, n + '  0', (x, -1.24, .5), .17, '#f4e9cd')
    cyl('buzzer_' + n, (x, -.75, 1.06), .15, .13, .08, '#ff3b3b')

# ---- cast ----
def import_glb(path, name, loc, rot_z=0, scale=1):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]; root = [o for o in new if o.parent is None]
    for r in root: r.location = loc; r.rotation_euler[2] = rot_z; r.scale = (scale,) * 3; r.name = name
    return new
pack = sorted(glob.glob(os.path.join(MODELS, 'universal', '*.glb')) + glob.glob(os.path.join(MODELS, 'universal', '*.gltf')))
print('universal characters found:', len(pack))
if pack:   # one file per seat; host takes the first, then Big Ron, Dale, Priya
    spots = [('MAX_host', (0, 2.6, 2.2)), ('BIGRON', (-2.2, .35, 0)), ('DALE', (0, .35, 0)), ('PRIYA', (2.2, .35, 0))]
    for (n, loc), p in zip(spots, pack): import_glb(p, n, loc)
else:
    import_glb(os.path.join(MODELS, 'max.glb'), 'MAX_host', (0, 2.6, 2.2))

# ---- camera + render ----
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
cam_d = bpy.data.cameras.new('wide'); cam_d.angle = math.radians(32) if False else cam_d.angle
cam = bpy.data.objects.new('cam_wide', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -17.5, 4.2); cam.rotation_euler = (math.pi / 2, 0, 0)
cam_d.sensor_fit = 'VERTICAL'; cam_d.lens_unit = 'FOV'; cam_d.angle = math.radians(32)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .9, .9, 1)   # soft ambient light for the imported characters
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND); print('saved', OUT_BLEND)
if OUT_PNG:
    sc.render.resolution_percentage = 50; sc.render.filepath = OUT_PNG; bpy.ops.render.render(write_still=True); print('rendered', OUT_PNG)
