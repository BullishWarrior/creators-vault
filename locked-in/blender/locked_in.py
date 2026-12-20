"""LOCKED IN - everything in Blender, one script, one .blend.
  * universal character builder: one rigged parametric body/head (armature + face shape keys) used for all four cast members
  * cel-shaded materials made of Blender nodes (4 hard light bands) + inverted-hull outlines, so it renders in Cycles
  * the studio set, pressure meters, padlock tokens, sentence board
  * keyframed animation (talking, blinks, reactions, meters, padlock unlock) and camera cuts
Usage:  python locked_in.py <out.blend> [still|clip] [outdir]
"""
import bpy, math, os, sys, random
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else 'locked_in.blend'
MODE = sys.argv[2] if len(sys.argv) > 2 else None
RDIR = sys.argv[3] if len(sys.argv) > 3 else '/tmp/locked_in_render'
FPS, SECONDS = 24, 12
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = FPS
LIGHT = Vector((-.4, -.8, .55)).normalized()

def rgb(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))     # sRGB hex -> linear

# ---------------- materials ----------------
_mats = {}
def toon(hexc, shade=True):
    key = (hexc, shade)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(hexc); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = nt.nodes.new; L = nt.links.new
    em = n('ShaderNodeEmission'); out = n('ShaderNodeOutputMaterial'); L(em.outputs[0], out.inputs[0])
    if not shade:
        em.inputs['Color'].default_value = (*rgb(hexc), 1)
    else:
        geo = n('ShaderNodeNewGeometry'); dot = n('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = LIGHT
        mr = n('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
        ramp = n('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
        for pos, v in ((.27, .54), (.46, .76), (.58, 1.0)): ramp.color_ramp.elements.new(pos)
        for e, v in zip(ramp.color_ramp.elements, (.38, .54, .76, 1.0)): e.color = (v, v, v, 1)
        mul = n('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
        mul.inputs[6].default_value = (*rgb(hexc), 1)
        L(geo.outputs['Normal'], dot.inputs[0]); L(dot.outputs['Value'], mr.inputs['Value']); L(mr.outputs[0], ramp.inputs['Fac'])
        L(ramp.outputs['Color'], mul.inputs[7]); L(mul.outputs[2], em.inputs['Color'])
    _mats[key] = m; return m
def outline_mat():
    m = bpy.data.materials.new('outline'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = nt.nodes.new
    g = n('ShaderNodeNewGeometry'); tr = n('ShaderNodeBsdfTransparent'); em = n('ShaderNodeEmission'); mx = n('ShaderNodeMixShader'); o = n('ShaderNodeOutputMaterial')
    em.inputs['Color'].default_value = (0, 0, 0, 1)
    nt.links.new(g.outputs['Backfacing'], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
BLACK = outline_mat()
def outline(o, t=.028):
    o.data.materials.append(BLACK)
    md = o.modifiers.new('outline', 'SOLIDIFY'); md.thickness = t; md.offset = 1; md.use_flip_normals = True; md.material_offset = len(o.data.materials) - 1

# ---------------- primitives ----------------
def prep(o, name, color, ol=True, shade=True, t=.028, smooth=True):
    o.name = name; bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(toon(color, shade))
    if smooth: bpy.ops.object.shade_smooth()
    if ol: outline(o, t)
    return o
def sphere(name, loc, sc_, color, ol=True, seg=32, ring=18, **k):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1, location=loc); o = bpy.context.active_object; o.scale = sc_
    return prep(o, name, color, ol, **k)
def limb(name, p1, p2, r, color, ol=True):
    a, b = Vector(p1), Vector(p2); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=d.length, location=(a + b) / 2); o = bpy.context.active_object
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); return prep(o, name, color, ol)
def box(name, loc, size, color, ol=True, shade=False):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.active_object; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    return prep(o, name, color, ol, shade=shade, smooth=False, t=.03)
def cyl(name, loc, r1, r2, h, color, ol=True, shade=False):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r1, radius2=r2, depth=h, location=loc); return prep(bpy.context.active_object, name, color, ol, shade=shade, smooth=False, t=.03)
def text(name, s, loc, size, color):
    bpy.ops.object.text_add(location=loc, rotation=(math.pi / 2, 0, 0)); o = bpy.context.active_object; o.data.body = s; o.data.size = size
    o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.extrude = .01; o.data.materials.append(toon(color, False)); o.name = name; return o
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; o.select_set(False); return o
def shape(o, name, fn):
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    k = o.shape_key_add(name=name); k.value = 0
    for i, v in enumerate(o.data.vertices): k.data[i].co = fn(v.co.copy())
    return k
def gauss(u, c, s): return math.exp(-((u - Vector(c).normalized()).length / s) ** 2)

# ---------------- the universal character ----------------
def build_character(P):
    """P: name, pos=(x,y,z) of the feet, L legs, T torso, W half-width, H head size, neck, wide, tall, lid, skin, top, top2, tie, pants, shoe,
       hair, hair_style, iris, brow, brow_tilt, glasses, mic, sleeves, arms (rest pose)"""
    x0, y0, z0 = P['pos']; L, T, W, H = P['L'], P['T'], P['W'], P['H']; neck = P.get('neck', .15)
    parts = []
    def reg(o, bone): parts.append((o, bone)); return o
    def S(n, loc, sc_, col, bone, **k): return reg(sphere(P['name'] + '_' + n, (loc[0] + x0, loc[1] + y0, loc[2] + z0), sc_, col, **k), bone)
    def Lb(n, a, b, r, col, bone, **k): return reg(limb(P['name'] + '_' + n, (a[0] + x0, a[1] + y0, a[2] + z0), (b[0] + x0, b[1] + y0, b[2] + z0), r, col, **k), bone)
    for s, n in ((-1, 'L'), (1, 'R')):
        Lb('leg' + n, (s * .16, 0, .2), (s * .17, 0, L), .1, P['pants'], 'root'); S('shoe' + n, (s * .17, -.1, .1), (.19, .32, .12), P['shoe'], 'root')
    S('torso', (0, 0, L + T / 2), (W * P.get('torso_w', 1), .3, T / 2 * 1.08), P['top'], 'spine')
    if P.get('top2'): S('inner', (0, -.27, L + T * .5), (.07, .03, T * .38), P['top2'], 'spine')
    if P.get('tie'): S('tie', (0, -.3, L + T * P.get('tie_z', .9)), P['tie'][0], P['tie'][1], 'spine')
    hz = L + T + neck + H * .95
    S('neck', (0, 0, L + T + neck / 2), (.11, .11, neck / 2 + .06), P['skin'], 'head')
    sh = {-1: (-W * .92, 0, L + T * .82), 1: (W * .92, 0, L + T * .82)}
    el = {-1: P['arms'][0], 1: P['arms'][1]}; ha = {-1: P['arms'][2], 1: P['arms'][3]}
    for s, n in ((-1, 'L'), (1, 'R')):
        Lb('uarm' + n, sh[s], el[s], .115, P['sleeve'], 'uarm' + n); S('elbow' + n, el[s], (.115,) * 3, P['sleeve'], 'uarm' + n)
        Lb('farm' + n, el[s], ha[s], .1, P['sleeve'], 'farm' + n); S('hand' + n, ha[s], (.105, .105, .115), P['skin'], 'farm' + n)
    if P.get('mic'):
        h = ha[1]; Lb('micstem', h, (h[0], h[1], h[2] + .3), .035, '#444444', 'farmR'); S('mic', (h[0], h[1], h[2] + .36), (.1,) * 3, '#b5b9c2', 'farmR')
    # head
    wide, tall = P['wide'], P['tall']; hc = Vector((x0, y0, z0 + hz))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1, location=hc); head = bpy.context.active_object
    for v in head.data.vertices:
        u = v.co.normalized(); d = 0.0
        for sx in (-1, 1):
            d -= .07 * gauss(u, (sx * .36, -.9, .18), .3) * (1 + P['lid'] * .6); d += .05 * gauss(u, (sx * .36, -.92, .4), .28)
            d += .035 * gauss(u, (sx * .62, -.7, -.15), .35) - P.get('hollow', 0) * .05 * gauss(u, (sx * .55, -.75, -.3), .3)
        d += .08 * gauss(u, (0, -1, -.08), .17) + .05 * gauss(u, (0, -.78, -.85), .3) * (1 + P.get('chin', 0))
        p = u * (1 + d); v.co = Vector((p.x * H * wide, p.y * H * .95, p.z * H * tall))
    reg(prep(head, P['name'] + '_head', P['skin']), 'head')
    ex = H * wide * .36
    for s, n in ((-1, 'L'), (1, 'R')):
        ez = hc.z + H * tall * .16; c = (hc.x + s * ex, hc.y - H * .86, ez); es = P.get('eye', 1.0)
        lidk = 1 - P['lid'] * .5
        w = sphere('w', c, (H * .17 * es, H * .13, H * .19 * es * lidk), '#ffffff', False, shade=False)
        ir = sphere('i', (c[0] + s * H * .01 * P.get('look', 0), c[1] - H * .115, c[2] - H * .01), (H * .1 * es, H * .05, H * .115 * es * lidk), P['iris'], False, shade=False)
        pu = sphere('p', (c[0] + s * H * .01 * P.get('look', 0), c[1] - H * .165, c[2] - H * .01), (H * .045 * es, H * .03, H * .055 * es * lidk), '#0b1a22', False, shade=False)
        e = join([w, ir, pu], P['name'] + '_eye' + n); shape(e, 'blink', lambda co: Vector((co.x, co.y, co.z * .08))); reg(e, 'head')
        tilt = P['brow_tilt'] * s * -1
        b = sphere(P['name'] + '_brow' + n, (hc.x + s * ex, hc.y - H * .93, ez + H * tall * .27), (H * .24 * P.get('brow_w', 1), H * .04, H * .05 * P.get('brow_t', 1)), P['brow'], False, 20, 10, shade=False)
        b.rotation_euler[1] = tilt; bpy.ops.object.transform_apply(rotation=True)
        shape(b, 'raise', lambda co: co + Vector((0, 0, H * .09))); reg(b, 'head')
        S('ear' + n, (s * H * wide * 1.02, 0, hz), (H * .09, H * .1, H * .22), P['skin'], 'head')
        if P['glasses']:
            bpy.ops.mesh.primitive_torus_add(location=(c[0], c[1] - H * .2, c[2]), major_radius=H * .26, minor_radius=H * .02); g_ = bpy.context.active_object
            g_.rotation_euler[0] = math.pi / 2; reg(prep(g_, P['name'] + '_glass' + n, '#111111', False, shade=False), 'head')
    mc = Vector((hc.x, hc.y - H * .985, hc.z - H * tall * .38))
    m = sphere(P['name'] + '_mouth', mc, (H * .2, H * .05, H * .05), '#7a1f2b', False, 24, 12, shade=False)
    shape(m, 'open', lambda co: Vector((co.x * .8, co.y, co.z * 5.5))); shape(m, 'smile', lambda co: Vector((co.x * 1.15, co.y, co.z + (abs(co.x) / (H * .2)) ** 2 * H * .06)))
    reg(m, 'head')
    hs = P['hair_style']
    if hs in ('puff', 'slick', 'bun'):
        S('hair', (0, H * .1, hz + H * tall * (.5 if hs == 'puff' else .48)), (H * wide * 1.05, H * .95, H * tall * .78), P['hair'], 'head')
    if hs == 'puff':
        random.seed(5)
        for i in range(6):
            a = -1 + i * .4; S('tuft', (math.sin(a) * H * .85, -H * .1, hz + H * (.85 + random.random() * .15)), (H * .22, H * .22, H * .3), P['hair'], 'head', seg=16, ring=10)
    if hs == 'bun':
        S('bun', (0, H * .75, hz + H * tall * .9), (H * .3, H * .3, H * .3), P['hair'], 'head'); S('ponytail', (0, H * 1.0, hz - H * .1), (H * .22, H * .22, H * .7), P['hair'], 'head')
    # rig
    bpy.ops.object.armature_add(location=(0, 0, 0)); arm = bpy.context.active_object; arm.name = P['name'] + '_rig'; arm.show_in_front = True
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
    for b_ in list(eb): eb.remove(b_)
    def bn(name, a, b, parent=None):
        x = eb.new(name); x.head = Vector(a) + Vector((x0, y0, z0)); x.tail = Vector(b) + Vector((x0, y0, z0))
        if parent: x.parent = eb[parent]
    bn('root', (0, 0, 0), (0, 0, L)); bn('spine', (0, 0, L), (0, 0, L + T), 'root'); bn('head', (0, 0, L + T), (0, 0, L + T + .5), 'spine')
    for s, n in ((-1, 'L'), (1, 'R')): bn('uarm' + n, sh[s], el[s], 'spine'); bn('farm' + n, el[s], ha[s], 'uarm' + n)
    bpy.ops.object.mode_set(mode='OBJECT')
    for o, bone in parts:
        vg = o.vertex_groups.new(name=bone); vg.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm; o.parent = arm
        o.modifiers.move(len(o.modifiers) - 1, 0)
    return dict(arm=arm, parts=parts, headTop=z0 + hz + H * tall, name=P['name'])

CAST = [
    dict(name='MAX', pos=(0, 2.6, 2.2), L=.9, T=.9, W=.45, H=.46, neck=.1, wide=1.05, tall=1.0, lid=.05, skin='#f2b27a', top='#e8a317', top2='#ff8a30', tie=((.17, .06, .07), '#d62839'),
         tie_z=.93, pants='#2b4c7e', shoe='#ffffff', sleeve='#e8a317', hair='#c9822a', hair_style='puff', iris='#2f6fb0', brow='#7a4a1a', brow_tilt=0, glasses=False, mic=True, torso_w=1.07,
         arms=[(-.66, -.08, .9 + .9 * .42), (.7, -.1, .9 + .9 * .5), (-.6, -.3, .9 + .9 * .08), (.56, -.4, .9 + .9 * .95)], host=True),
    dict(name='BIGRON', pos=(-2.2, .35, -.7), L=1.45, T=1.2, W=.5, H=.42, neck=.12, wide=.74, tall=1.38, lid=.55, skin='#e9a98a', top='#1b2a49', top2='#f4f4ee', tie=((.05, .04, .4), '#d62839'),
         tie_z=.52, pants='#141c33', shoe='#111111', sleeve='#1b2a49', hair='#cfcfd6', hair_style='slick', iris='#4c7a45', brow='#9a9aa6', brow_tilt=.28, glasses=False, mic=False, hollow=.5, look=.3,
         arms=[(-.5, -.5, 1.45 + 1.2 * .42), (.5, -.5, 1.45 + 1.2 * .42), (-.25, -.7, 1.45 + 1.2 * .5), (.25, -.7, 1.45 + 1.2 * .5)]),
    dict(name='DALE', pos=(0, .35, -.5), L=1.4, T=1.1, W=.34, H=.4, neck=.34, wide=.85, tall=1.35, lid=.4, skin='#f1c7a0', top='#fbfbf5', top2='#f2c230', tie=((.06, .04, .3), '#1f6f78'),
         tie_z=.66, pants='#5b6b7a', shoe='#3a2a20', sleeve='#fbfbf5', hair='#2f2118', hair_style='slick', iris='#5b7fa0', brow='#2f2118', brow_tilt=-.3, glasses=True, mic=False,
         arms=[(-.45, -.45, 1.4 + 1.1 * .4), (.45, -.45, 1.4 + 1.1 * .4), (-.25, -.65, 1.4 + 1.1 * .5), (.25, -.65, 1.4 + 1.1 * .5)]),
    dict(name='PRIYA', pos=(2.2, .35, -.3), L=1.3, T=1.0, W=.4, H=.42, neck=.12, wide=.95, tall=1.1, lid=.3, skin='#b9744a', top='#1d1d27', top2='#1f9fa8', tie=None,
         pants='#1d1d27', shoe='#111111', sleeve='#1d1d27', hair='#16100e', hair_style='bun', iris='#3a2412', brow='#16100e', brow_tilt=.18, brow_w=1.1, brow_t=1.5, glasses=False, mic=False,
         arms=[(-.45, -.5, 1.3 + 1.0 * .42), (.45, -.5, 1.3 + 1.0 * .42), (-.25, -.7, 1.3 + 1.0 * .5), (.25, -.7, 1.3 + 1.0 * .5)]),
]
chars = [build_character(P) for P in CAST]

# ---------------- set ----------------
box('floor', (0, 0, -.05), (22, 16, .1), '#e3d3a4', False); box('wall', (0, 7.2, 7), (40, .2, 14), '#1a7d8c', False); box('wallband', (0, 7.05, 1.6), (40, .1, 3.2), '#0f4c5c', False)
box('sign', (0, 6.9, 8.55), (5.2, .15, 1.8), '#000000', False); box('sign_screen', (0, 6.85, 8.55), (4.9, .1, 1.5), '#12356b', False)
text('sign_text', 'LOCKED IN', (0, 6.75, 8.55), .8, '#ffd23f')
tiles = []
for i in range(3):
    x = (i - 1) * 1.75; box('tile_frame%d' % i, (x, 6.9, 6.95), (1.62, .12, 1.0), '#000000', False)
    t_ = box('tile%d' % i, (x, 6.85, 6.95), (1.5, .1, .88), '#12356b', False); tx = text('tile_text%d' % i, '?', (x, 6.75, 6.95), .6, '#f4e9cd'); tiles.append((t_, tx))
for x in (-3.35, 3.35): box('lightbar', (x, 6.9, 4.9), (.2, .1, 8.2), '#ffd23f')
cyl('step', (0, 2.6, .125), 2.7, 2.8, .25, '#0f4c5c'); cyl('platform', (0, 2.6, 1.1), 2.1, 1.9, 2.2, '#e8a317')
for P in CAST[1:]:
    x, n = P['pos'][0], P['name']
    box('desk_' + n, (x, -.72, .47), (1.9, .9, .94), '#0f4c5c'); box('trim_' + n, (x, -.72, .97), (1.94, .94, .12), '#ff8a30')
    box('plaque_' + n, (x, -1.2, .5), (1.5, .04, .4), '#071a26', False); text('plaque_text_' + n, n + '  0', (x, -1.24, .5), .17, '#f4e9cd')
    cyl('buzzer_' + n, (x, -.75, 1.06), .15, .13, .08, '#ff3b3b')

# ---------------- pressure meters + padlocks ----------------
meters, locks = [], []
for c in chars[1:]:
    x = [p for p in CAST if p['name'] == c['name']][0]['pos'][0]; top = c['headTop']
    root = bpy.data.objects.new(c['name'] + '_meter', None); sc.collection.objects.link(root); root.location = (x - .72, -.6, top + .5)
    disc = cyl(c['name'] + '_dial', (0, 0, 0), .43, .43, .05, '#f4e9cd', True); disc.rotation_euler[0] = math.pi / 2; disc.parent = root; disc.location = (0, 0, 0)
    for k, col in enumerate(('#3ad1c4', '#ffd23f', '#ff4d6d')):
        a = math.radians(150 - k * 60); z = box(c['name'] + '_zone%d' % k, (math.cos(a) * .3, -.04, math.sin(a) * .3), (.14, .02, .07), col, False); z.rotation_euler[1] = -a; z.parent = root
    piv = bpy.data.objects.new(c['name'] + '_needle', None); sc.collection.objects.link(piv); piv.parent = root; piv.location = (0, -.05, 0)
    nd = box(c['name'] + '_needleblade', (0, -.06, .17), (.045, .02, .34), '#0b1a22', False); nd.parent = piv; nd.location = (0, 0, .17)
    meters.append(piv)
    pl = bpy.data.objects.new(c['name'] + '_lock', None); sc.collection.objects.link(pl); pl.location = (x + .78, -.6, top + .5)
    m_ = bpy.data.materials.new('lock_' + c['name']); m_.use_nodes = True; m_.node_tree.nodes.clear(); em = m_.node_tree.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*rgb('#ff3b3b'), 1)
    oo = m_.node_tree.nodes.new('ShaderNodeOutputMaterial'); m_.node_tree.links.new(em.outputs[0], oo.inputs[0])
    body = box(c['name'] + '_lockbody', (0, 0, 0), (.5, .16, .4), '#ff3b3b', True); body.data.materials[0] = m_; body.parent = pl
    bpy.ops.mesh.primitive_torus_add(major_radius=.14, minor_radius=.04, location=(0, 0, 0)); sh_ = bpy.context.active_object; sh_.rotation_euler[0] = math.pi / 2
    prep(sh_, c['name'] + '_shackle', '#c8ccd6', True, shade=False); sh_.parent = pl; sh_.location = (0.06, 0, .25)
    locks.append((pl, em, sh_))
tm = bpy.data.objects.new('timer', None); sc.collection.objects.link(tm); tm.location = (1.0, 2.6, CAST[0]['pos'][2] + 3.0)
cyl('timer_face', (1.0, 2.5, CAST[0]['pos'][2] + 3.1), .35, .35, .05, '#ffffff', True).rotation_euler[0] = math.pi / 2

# ---------------- cameras ----------------
def mkcam(name, loc, tgt, fov):
    cd = bpy.data.cameras.new(name); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(fov); co = bpy.data.objects.new(name, cd); sc.collection.objects.link(co); co.location = loc
    te = bpy.data.objects.new(name + '_target', None); sc.collection.objects.link(te); te.location = tgt
    tc = co.constraints.new('TRACK_TO'); tc.target = te; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'; return co
cams = {'wide': mkcam('wide', (0, -17.5, 4.2), (0, 0, 4.2), 32), 'host': mkcam('host', (.9, -4.4, 5.2), (0, 2.6, 4.9), 30),
        'c0': mkcam('c0', (-2, -5.6, 2.8), (-2.2, 0, 2.85), 36), 'c1': mkcam('c1', (0, -5.8, 3.0), (0, 0, 3.2), 36), 'c2': mkcam('c2', (2, -5.6, 2.8), (2.2, 0, 2.85), 36)}

# ---------------- animation ----------------
sc.frame_start, sc.frame_end = 1, FPS * SECONDS
fr = lambda t: int(t * FPS) + 1
def pose(c, bone, t, x=0, y=0, z=0):
    pb = c['arm'].pose.bones[bone]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (x, y, z); pb.keyframe_insert('rotation_euler', frame=fr(t))
def key(c, part, name, t, v):
    for o, _ in c['parts']:
        if o.name.endswith(part) and o.data.shape_keys and name in o.data.shape_keys.key_blocks:
            kb = o.data.shape_keys.key_blocks[name]; kb.value = v; kb.keyframe_insert('value', frame=fr(t))
rnd = random.Random(3)
for ci, c in enumerate(chars):
    for t in [i * .5 for i in range(int(SECONDS / .5) + 1)]:
        pose(c, 'head', t, math.sin(t * 1.3 + ci) * .04, 0, math.sin(t * .8 + ci * 2) * .09)
        pose(c, 'spine', t, 0, 0, math.sin(t * 1.1 + ci) * .015)
    b = 1.2
    while b < SECONDS:
        for part in ('eyeL', 'eyeR'): key(c, part, 'blink', b - .06, 0); key(c, part, 'blink', b, 1); key(c, part, 'blink', b + .1, 0)
        b += 2.6 + rnd.random() * 1.6
host = chars[0]
for t0, t1 in ((.2, 3.6), (4.2, 5.8), (9.6, 11.6)):
    t = t0
    while t < t1: key(host, 'mouth', 'open', t, 0); key(host, 'mouth', 'open', t + .09, .5 + rnd.random() * .5); t += .22
    key(host, 'mouth', 'open', t1, 0)
for c in chars: key(c, 'mouth', 'smile', 0, .5 if c is host else .15)
for c in chars: key(c, 'mouth', 'open', 0, 0)
# reaction: round reveal at 8.0 s. Big Ron and Priya correct, Dale wrong
correct = [True, False, True]
for i, c in enumerate(chars[1:]):
    t = 8.0
    if correct[i]:
        pose(c, 'uarmL', t - .01, 0, 0, 0); pose(c, 'uarmL', t + .4, 0, 0, -2.2); pose(c, 'uarmR', t - .01, 0, 0, 0); pose(c, 'uarmR', t + .4, 0, 0, 2.2)
        pose(c, 'uarmL', t + 1.6, 0, 0, -2.0); pose(c, 'uarmR', t + 1.6, 0, 0, 2.0); pose(c, 'uarmL', t + 2.4, 0, 0, 0); pose(c, 'uarmR', t + 2.4, 0, 0, 0)
        key(c, 'mouth', 'smile', t - .01, .15); key(c, 'mouth', 'smile', t + .4, 1)
    else:
        for k in range(8): pose(c, 'head', t + k * .08, 0, 0, (.12 if k % 2 else -.12)); key(c, 'mouth', 'open', t + k * .08, .6)
        key(c, 'mouth', 'open', t + .8, 0)
    meters[i].rotation_mode = 'XYZ'; meters[i].rotation_euler = (0, math.pi / 2, 0); meters[i].keyframe_insert('rotation_euler', frame=1)
    for t_, a in ((3.5, math.pi / 2), (8.0, math.pi / 2 - [.88, .62, .42][i] * math.pi), (9.2, math.pi / 2 - .12 * math.pi)):
        meters[i].rotation_euler = (0, a, 0); meters[i].keyframe_insert('rotation_euler', frame=fr(t_))
    pl, em, shk = locks[i]; col = em.inputs[0]
    col.default_value = (*rgb('#ff3b3b'), 1); col.keyframe_insert('default_value', frame=fr(8.0) - 1)
    col.default_value = (*rgb('#2ecc71' if correct[i] else '#ff3b3b'), 1); col.keyframe_insert('default_value', frame=fr(8.2))
    shk.rotation_euler = (math.pi / 2, 0, 0); shk.keyframe_insert('rotation_euler', frame=fr(8.0))
    shk.rotation_euler = (math.pi / 2, 0, -1.1 if correct[i] else 0); shk.keyframe_insert('rotation_euler', frame=fr(8.5))
# camera cuts via timeline markers
for t, n in ((0, 'host'), (4, 'wide'), (6, 'c0'), (6.8, 'c1'), (7.5, 'c2'), (8.0, 'wide'), (10.5, 'host')):
    mk = sc.timeline_markers.new(n + '_%d' % int(t * 10), frame=fr(t)); mk.camera = cams[n]
sc.camera = cams['host']

# ---------------- render settings ----------------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 25
sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (*rgb('#1a7d8c'), 1)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('saved', OUT)
os.makedirs(RDIR, exist_ok=True)
if MODE == 'still':
    for f, n in ((fr(1.5), 'host'), (fr(5), 'wide'), (fr(6.1), 'c0'), (fr(9), 'wide2')):
        sc.frame_set(f); sc.render.filepath = os.path.join(RDIR, n + '.png'); bpy.ops.render.render(write_still=True)
    print('stills done')
if MODE == 'clip':
    sc.render.filepath = os.path.join(RDIR, 'f_'); bpy.ops.render.render(animation=True); print('clip done')
