# Builds the host "Max" in Blender: rigged body, carved head, face shape keys. Exports a GLB for the three.js scene.
# Run: python build_max.py   (needs `pip install bpy`)
import bpy, math, sys, os
from mathutils import Vector

OUT = sys.argv[-1] if sys.argv[-1].endswith('.glb') else os.path.join(os.path.dirname(__file__), '..', 'models', 'max.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)

L, T, W, H = .9, .9, .45, .46          # legs, torso, torso half-width, head size
SK, TEE, GOLD, NAVY = '#f2b27a', '#ff8a30', '#e8a317', '#2b4c7e'
_m = {}
def mat(hexc):
    if hexc in _m: return _m[hexc]
    m = bpy.data.materials.new(hexc); m.use_nodes = True
    c = tuple(int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))      # stored raw so three.js reads the same hex
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1)
    m.diffuse_color = (*c, 1); _m[hexc] = m; return m

parts = []   # (object, bone)
def finish(o, color, bone, smooth=True, reg=True):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(mat(color))
    if smooth: bpy.ops.object.shade_smooth()
    o.select_set(False)
    if reg: parts.append((o, bone))
    return o
def sphere(name, loc, sc, color, bone, seg=32, ring=18, reg=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = sc; return finish(o, color, bone, reg=reg)
def limb(name, p1, p2, r, color, bone):
    a, b = Vector(p1), Vector(p2); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return finish(o, color, bone)

# ---- body ----
for s, n in ((-1, 'L'), (1, 'R')):
    limb('leg' + n, (s * .16, 0, .2), (s * .17, 0, L), .11, NAVY, 'root')
    sphere('shoe' + n, (s * .17, -.1, .1), (.19, .33, .12), '#ffffff', 'root')
sphere('torso', (0, 0, L + T / 2), (W * 1.07, .31, T / 2 * 1.1), GOLD, 'spine')
sphere('tee', (0, -.27, L + T * .5), (.05, .03, T * .36), TEE, 'spine')
sphere('bowtie', (0, -.3, L + T * .93), (.17, .06, .07), '#d62839', 'spine')
sphere('neck', (0, 0, L + T + .04), (.12, .12, .15), SK, 'head')
# arms (rest pose: left relaxed, right bent holding the mic)
sh = {-1: (-W * .92, 0, L + T * .82), 1: (W * .92, 0, L + T * .82)}
el = {-1: (-.66, -.08, L + T * .42), 1: (.7, -.1, L + T * .5)}
ha = {-1: (-.6, -.3, L + T * .08), 1: (.56, -.4, L + T * .95)}
for s, n in ((-1, 'L'), (1, 'R')):
    limb('uarm' + n, sh[s], el[s], .12, GOLD, 'uarm' + n); sphere('elbow' + n, el[s], (.12, .12, .12), GOLD, 'uarm' + n)
    limb('farm' + n, el[s], ha[s], .105, GOLD, 'farm' + n); sphere('hand' + n, ha[s], (.11, .11, .12), SK, 'farm' + n)
limb('micstem', (ha[1][0], ha[1][1], ha[1][2]), (ha[1][0], ha[1][1], ha[1][2] + .3), .035, '#444444', 'farmR')
sphere('mic', (ha[1][0], ha[1][1], ha[1][2] + .36), (.1, .1, .1), '#b5b9c2', 'farmR')

# ---- head: dense sphere, carved with gaussian features ----
hc = Vector((0, 0, L + T + H * .95))
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1, location=hc)
head = bpy.context.active_object; head.name = 'head'
def g(u, c, s): return math.exp(-((u - Vector(c).normalized()).length / s) ** 2)
base = []
for v in head.data.vertices:
    u = v.co.normalized(); d = 0.0
    for sx in (-1, 1):
        d -= .07 * g(u, (sx * .36, -.9, .18), .3)      # eye sockets
        d += .05 * g(u, (sx * .36, -.92, .4), .28)      # brow ridge
        d += .03 * g(u, (sx * .62, -.7, -.15), .35)     # cheeks
    d += .09 * g(u, (0, -1, -.08), .17)                 # small simple nose
    d += .05 * g(u, (0, -.78, -.85), .3)                # chin
    p = u * (1 + d); v.co = Vector((p.x * H * 1.05, p.y * H * .95, p.z * H))
    base.append(v.co.copy())
finish(head, SK, 'head')

# ---- face parts ----
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; o.select_set(False); return o
def shape(o, name, fn):
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    k = o.shape_key_add(name=name)
    for vi, v in enumerate(o.data.vertices): k.data[vi].co = fn(v.co.copy())
ex = H * .36 * 1.05
for s_, n in ((-1, 'L'), (1, 'R')):
    c = (s_ * ex, -H * .86, hc.z + H * .16)
    w = sphere('w', c, (H * .17, H * .13, H * .19), '#ffffff', 'head', reg=False)
    i_ = sphere('i', (c[0], c[1] - H * .115, c[2]), (H * .1, H * .05, H * .115), '#2f6fb0', 'head', reg=False)
    p_ = sphere('p', (c[0], c[1] - H * .165, c[2]), (H * .045, H * .03, H * .055), '#0b1a22', 'head', reg=False)
    e = join([w, i_, p_], 'eye' + n)
    e.location = c if False else e.location
    ctr = Vector(c)
    shape(e, 'blink', lambda co: Vector((co.x, co.y, co.z * .08)))   # local coords: origin is the eye centre
    parts.append((e, 'head'))
    b = sphere('brow' + n, (s_ * ex, -H * .93, hc.z + H * .42), (H * .24, H * .035, H * .05), '#7a4a1a', 'head', 20, 10)
    bz = b.location.z
    shape(b, 'raise', lambda co: co + Vector((0, 0, H * .09)))
    sphere('ear' + n, (s_ * H * 1.03, 0, hc.z), (H * .09, H * .1, H * .22), SK, 'head')
m = sphere('mouth', (0, -H * .985, hc.z - H * .38), (H * .2, H * .05, H * .05), '#7a1f2b', 'head', 24, 12)
mc = Vector((0, -H * .985, hc.z - H * .38))
shape(m, 'open', lambda co: Vector((co.x * .8, co.y, co.z * 5.5)))
shape(m, 'smile', lambda co: Vector((co.x * 1.15, co.y, co.z + (abs(co.x) / (H * .2)) ** 2 * H * .06)))
sphere('hair', (0, H * .1, hc.z + H * .5), (H * 1.08, H * .95, H * .78), '#c9822a', 'head')
import random; random.seed(5)
for i_ in range(6):
    a = -1 + i_ * .4
    sphere('tuft', (math.sin(a) * H * .85, -H * .1, hc.z + H * (.85 + random.random() * .15)), (H * .22, H * .22, H * .3), '#c9822a', 'head', 16, 10)

# ---- armature ----
bpy.ops.object.armature_add(location=(0, 0, 0)); arm = bpy.context.active_object; arm.name = 'rig'
bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
for b in list(eb): eb.remove(b)
def bone(name, a, b, parent=None):
    x = eb.new(name); x.head = a; x.tail = b
    if parent: x.parent = eb[parent]
    return x
bone('root', (0, 0, 0), (0, 0, L)); bone('spine', (0, 0, L), (0, 0, L + T), 'root'); bone('head', (0, 0, L + T), (0, 0, L + T + .5), 'spine')
for s_, n in ((-1, 'L'), (1, 'R')):
    bone('uarm' + n, sh[s_], el[s_], 'spine'); bone('farm' + n, el[s_], ha[s_], 'uarm' + n)
bpy.ops.object.mode_set(mode='OBJECT')
for o, bn in parts:
    vg = o.vertex_groups.new(name=bn); vg.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm; o.parent = arm
bpy.ops.object.select_all(action='SELECT')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_skins=True, export_morph=True, export_apply=False, export_yup=True, export_animations=False)
print('exported', OUT, os.path.getsize(OUT))
