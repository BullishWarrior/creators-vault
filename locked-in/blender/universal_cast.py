"""LOCKED IN cast built on the Quaternius Universal Base Characters (CC0) - real bodies/faces, our clothes.
Clothes are made FROM the body mesh (duplicate the torso/arm skin, push it out along the normals), so they fit exactly and follow the rig.
Usage: python universal_cast.py <out.png> [percent] [lineup|solo NAME]
"""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(HERE, '..', 'models', 'universal')
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/uni.png'
PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
MODE = sys.argv[3] if len(sys.argv) > 3 else 'lineup'
SOLO = sys.argv[4] if len(sys.argv) > 4 else 'MAX'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rnd = random.Random(7)

def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)

def imp(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); return [o for o in bpy.data.objects if o not in before]

_pending = []
_mats = {}
def mat(hexc, rough=.6, metal=0, sheen=0, coat=0, emit=None):
    k = (hexc, rough, metal, sheen, coat, emit)
    if k in _mats: return _mats[k]
    m = bpy.data.materials.new(hexc); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(hexc); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = lin(emit); b.inputs['Emission Strength'].default_value = 2.5
    _mats[k] = m; return m

def tint(m, hexc, amount=1.0):
    """Multiply a material's base-colour texture by a colour."""
    nt = m.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); inp = bsdf.inputs['Base Color']
    if not inp.links: inp.default_value = lin(hexc); return
    src = inp.links[0].from_socket; mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = amount; mix.inputs[7].default_value = lin(hexc)
    nt.links.new(src, mix.inputs[6]); nt.links.new(mix.outputs[2], inp)

def set_skin_image(m, path):
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and 'Superhero' in n.image.name and 'Normal' not in n.image.name and 'Rough' not in n.image.name:
            n.image = bpy.data.images.load(path); return

def link(ob, like=None):
    (like.users_collection[0] if like else sc.collection).objects.link(ob); return ob

def dom_group(v, names, dl):
    if not v[dl]: return ''
    g = max(v[dl].items(), key=lambda kv: kv[1])[0]; return names.get(g, '')

def garment(body, arm, name, keep, zmin, off, m, zmax=9, face_cut=None, lapel=None, neck=None, wrist=None, keep_fn=None):
    """Duplicate part of the body skin (by dominant bone), push it out along the normals, give it a material. Keeps the armature modifier."""
    me = body.data.copy(); ob = body.copy(); ob.data = me; ob.name = name; link(ob, body)
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.verify(); names = {g.index: g.name for g in body.vertex_groups}
    def bad(v):
        if not dom_group(v, names, dl).startswith(keep) or v.co.z < zmin or v.co.z > zmax: return True
        if neck is not None and (abs(v.co.x) < .2 and v.co.z > neck - max(0.0, abs(v.co.x) - .075) * .5): return True      # smooth neckline sloping down over the trapezius
        if keep_fn is not None and not keep_fn(v.co): return True
        if wrist is not None and abs(v.co.x) > wrist: return True                                      # straight cuff line
        return False
    kill = [v for v in bm.verts if bad(v)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.0001)          # weld UV-seam duplicates so the cloth doesn't tear when pushed out
    bm.normal_update()
    if face_cut:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if face_cut(f)], context='FACES_ONLY' if False else 'FACES')
        bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    me.materials.clear(); me.materials.append(m)
    if lapel:
        me.materials.append(lapel[1])
        for f in bm.faces:
            if lapel[0](f): f.material_index = 1
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return ob

def jacket_mat(P, zv, vb):
    m = bpy.data.materials.new('jacket'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .7; b.inputs['Sheen Weight'].default_value = .4
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sp.inputs[0])
    def M(op, a=None, b_=None, clamp=False):
        n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    x, y, z = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    ax = M('ABSOLUTE', x); t = M('MULTIPLY', M('SUBTRACT', z, vb), 1 / (zv - vb), clamp=True)
    w = M('ADD', M('MULTIPLY', t, .078), .008)
    inz = M('MULTIPLY', M('GREATER_THAN', z, vb), M('LESS_THAN', z, zv + .03)); front = M('LESS_THAN', y, -.02)
    vmask = M('MULTIPLY', M('MULTIPLY', M('LESS_THAN', ax, w), inz), front)
    lmask = M('MULTIPLY', M('MULTIPLY', M('LESS_THAN', ax, M('ADD', w, .05)), inz), front)
    def rgb(h):
        n = N('ShaderNodeRGB'); n.outputs[0].default_value = lin(h); return n.outputs[0]
    def mix(f, a, c):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0]); L(a, n.inputs[6]); L(c, n.inputs[7]); return n.outputs[2]
    shirt = rgb(P['shirt'])
    if P['neckwear'] == 'bow':                                   # pleated bib
        st = M('LESS_THAN', M('FRACT', M('ADD', M('MULTIPLY', x, 52), .5)), .16)
        shirt = mix(st, shirt, rgb('#cfcabf'))
    col = mix(lmask, rgb(P['jacket']), rgb(P['lapel'])); col = mix(vmask, col, shirt)
    L(col, b.inputs['Base Color']); return m

def front_hit(ob, x, z, y0=-2):
    ok, loc, nrm, idx = ob.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))
    return loc if ok else None

def tube(name, pts, r, m, cyc=False, res=4):
    cd = bpy.data.curves.new(name, 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = r; cd.bevel_resolution = res; cd.use_fill_caps = True
    sp = cd.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = cyc
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ob = bpy.data.objects.new(name, cd); ob.data.materials.append(m); sc.collection.objects.link(ob); return ob

def ell(name, loc, s, m):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1)
    for v in bm.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) + Vector(loc)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); me.materials.append(m); sc.collection.objects.link(ob); _pending.append(ob); return ob

def bone_parent(ob, arm, bone):
    mw = ob.matrix_world.copy(); ob.parent = arm; ob.parent_type = 'BONE'; ob.parent_bone = bone
    ob.matrix_parent_inverse = (arm.matrix_world @ arm.data.bones[bone].matrix_local).inverted(); ob.matrix_world = mw

def rot_bone(arm, bone, axis, deg):
    pb = arm.pose.bones[bone]; h = pb.head.copy()
    R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h)
    pb.matrix = R @ pb.matrix; bpy.context.view_layer.update()

CAST = {
    'MAX':    dict(sex='Male', skin='#f4d2b8', hair_style='Hair_SimpleParted', hair='#3a2a20', brow='#2a1d16', jacket='#5a2a78', lapel='#1a0d26', shirt='#f4f1ea',
                   neckwear='bow', tie='#101010', glasses=None, stache=False, scale=(1, 1, 1), x=.85, pod='#7b2fbf'),
    'BIGRON': dict(sex='Male', skin='#f0c0a4', hair_style='Hair_Buzzed', hair='#b8b8c0', brow='#a0a0a8', jacket='#1d2d52', lapel='#16223c', shirt='#f4f4ee',
                   neckwear='tie', tie='#b3202f', glasses=None, stache=False, scale=(1.22, 1.12, .97), x=-2.55, pod='#d62839'),
    'DALE':   dict(sex='Male', skin='#f6d4bc', hair_style='Hair_SimpleParted', hair='#8a5a38', brow='#6a4630', jacket='#c8962c', lapel='#a07420', shirt='#fbfbf5',
                   neckwear='tie', tie='#1f6f78', glasses=None, stache=False, scale=(.84, .92, 1.1), x=-.85, pod='#f2c230'),
    'PRIYA':  dict(sex='Female', skin='#c58a62', hair_style='Hair_Buns', hair='#120d0b', brow='#16100e', jacket='#1b1b24', lapel='#1b1b24', shirt='#1f9fa8',
                   neckwear='none', tie=None, glasses=None, stache=False, scale=(.95, .95, .98), x=2.55, pod='#1f9fa8', female=True),
}

def build(name, P):
    objs = imp(os.path.join(U, 'body', f"Superhero_{P['sex']}_FullBody.gltf"))
    arm = next(o for o in objs if o.type == 'ARMATURE'); body = next(o for o in objs if o.type == 'MESH' and o.name.lower().startswith('superhero'))
    eyes = next(o for o in objs if o.type == 'MESH' and o.name.startswith('Eyes')); brows = next(o for o in objs if o.type == 'MESH' and o.name.startswith('Eyebrows'))
    for o in objs:
        if o.type == 'MESH' and o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
    # skin / brows / hair colour
    light = 'Female_Light_BaseColor.png' if P['sex'] == 'Female' else 'Male_Ligh.png'
    set_skin_image(body.data.materials[0], os.path.join(U, 'skin', 'T_Superhero_' + light))
    tint(body.data.materials[0], P['skin'], .3); tint(brows.data.materials[0], P['brow'])
    hobjs = imp(os.path.join(U, 'hair', P['hair_style'] + '.gltf'))
    for h in [o for o in hobjs if o.type == 'MESH']:
        h.parent = None; bone_parent(h, arm, 'Head')
        for sl in h.data.materials: tint(sl, P['hair'])
    for o in hobjs:
        if o.type != 'MESH' and o.parent is None and not o.children: bpy.data.objects.remove(o)
    # landmarks
    ev = [body.matrix_world @ v.co for v in eyes.data.vertices] if False else [v.co for v in eyes.data.vertices]
    eL = sum((v for v in ev if v.x > 0), Vector()) / max(1, sum(1 for v in ev if v.x > 0)); eR = sum((v for v in ev if v.x < 0), Vector()) / max(1, sum(1 for v in ev if v.x < 0))
    ez = (eL.z + eR.z) / 2; gap = abs(eL.x - eR.x)
    # ---- clothes from the skin ----
    zt = max(v.co.z for v in body.data.vertices if v.co.z < ez - .12)          # shoulder/neck-base height (top of the torso)
    zw = ez - .62                                                                 # jacket hem (hidden by the podium anyway)
    zv = zt - .02; vb = zv - .36
    wx = abs(arm.data.bones['hand_l'].head_local.x) - .005
    jm = jacket_mat(P, zv, vb)
    pants = garment(body, arm, name + '_pants', ('pelvis', 'thigh', 'calf', 'spine_01'), -1, .012, mat(P.get('pants', '#1a1a22'), .6), zmax=zw + .14); _pending.append(pants)
    shoes = garment(body, arm, name + '_shoes', ('foot', 'ball'), -1, .01, mat('#0c0c0c', .35, coat=.4)); _pending.append(shoes)
    jk = garment(body, arm, name + '_jacket', ('spine', 'clavicle', 'upperarm', 'lowerarm', 'pelvis'), zw, .017, jm, neck=zt + .004, wrist=wx)
    sh = jk
    # collar band + neckwear sit on the shirt front
    nk = front_hit(sh, 0, zv + .005)
    y0 = nk.y if nk else -.12
    if P['neckwear'] == 'bow':
        bw = mat(P['tie'], .3, sheen=.2)
        for s in (-1, 1): ell(name + '_bow', (s * .03, y0 - .012, zv + .0), (.032, .012, .017), bw)
        ell(name + '_knot', (0, y0 - .014, zv + .0), (.011, .01, .011), bw)
        for k in range(3):
            q = front_hit(sh, 0, zv - .07 - k * .07)
            if q: ell(name + '_stud', (0, q.y - .004, q.z), (.005, .003, .005), mat('#0c0c0c', .15, coat=1))
    elif P['neckwear'] == 'tie':
        tm = mat(P['tie'], .4, sheen=.3); ell(name + '_knot', (0, y0 - .012, zv - .01), (.017, .013, .016), tm)
        def tie_w(z):
            t = max(0.0, min(1.0, (zv - .03 - z) / .3)); return .02 + .016 * min(1, t / .8) - .02 * max(0, t - .8) / .2
        def tie_keep(c): return c.y < -.01 and zv - .335 < c.z < zv - .02 and abs(c.x) < tie_w(c.z)
        tb = garment(body, arm, name + '_tie', ('spine', 'clavicle'), zv - .34, .0215, tm, zmax=zv - .02, keep_fn=tie_keep); _pending.append(tb)
    for k in range(2):
        q = front_hit(jk, 0, zv - .42 - k * .1)
        if q: ell(name + '_btn', (0, q.y - .004, q.z), (.007, .004, .007), mat('#0c0c0c', .2, coat=1))
    # ---- face accessories ----
    gx = gap / 2; fz = ez
    fh = front_hit(body, eL.x, fz); face_y = fh.y if fh else -.1
    gy = face_y - .04
    if P['glasses']:
        fm = mat('#141414' if P['glasses'] == 'round' else '#5a3a1e', .25, metal=.6)
        for s in (-1, 1):
            c = Vector((s * gx, gy, fz)); r = gx * 1.0
            if P['glasses'] == 'round': pts = [c + Vector((r * math.cos(a), 0, r * math.sin(a))) for a in [j * math.pi / 16 for j in range(32)]]
            else: pts = [c + Vector((r * 1.1 * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), 0, r * .78 * math.copysign(abs(math.sin(a)) ** .5, math.sin(a)))) for a in [j * math.pi / 16 for j in range(32)]]
            ob = tube(name + '_rim', pts, .0026, fm, True); bone_parent(ob, arm, 'Head')
            sd = None
            side = ob  # temple to the ear
            tp = [c + Vector((s * r, 0, 0)), Vector((s * (gx + r * .95), gy + .06, fz + .004)), Vector((s * (gx + r * 1.25), gy + .15, fz - .002))]
            ob2 = tube(name + '_temple', tp, .0014, fm); bone_parent(ob2, arm, 'Head')
        ri = gx * .02; br = tube(name + '_bridge', [Vector((-ri, gy, fz + .004)), Vector((0, gy - .004, fz + .012)), Vector((ri, gy, fz + .004))], .0014, fm); bone_parent(br, arm, 'Head')
    if P['stache']:
        zs = []
        for i in range(60):
            z = fz - .02 - i * .0022; q = front_hit(body, 0, z); zs.append((z, q.y if q else 0))
        # nose tip = most forward point, then the upper-lip band below it
        nz = min(zs, key=lambda t: t[1])[0]; top = nz - .022; bot = nz - .05
        hm = mat('#1c140f', .5)
        for i in range(260):
            s = rnd.choice((-1, 1)); t = rnd.random() ** .8; x = s * (.004 + t * .026); z0 = top - (1 - t ** .6) * .004 + rnd.uniform(-.004, .004)
            pts = []
            for k in range(3):
                xx = x + s * k * .007 * (1 + t); zz = z0 - k * (.006 + .01 * t) - rnd.uniform(0, .003); q = front_hit(body, xx, zz)
                if not q: break
                pts.append(Vector((xx, q.y - .003 - k * .001, zz)))
            if len(pts) == 3: ob = tube(name + '_st', pts, .0011, hm, res=2); bone_parent(ob, arm, 'Head')
    for ob in _pending: bone_parent(ob, arm, 'spine_03')
    _pending.clear()
    # ---- pose: arms down and forward onto the podium ----
    for sgn, side in ((1, 'l'), (-1, 'r')):
        rot_bone(arm, f'upperarm_{side}', 'Y', 72 * sgn); rot_bone(arm, f'lowerarm_{side}', 'X', -75)
    # ---- stylise: big sculpted head, long neck, clay skin (reference look) ----
    hs = P.get('head', 1.28); hp = arm.pose.bones['Head']; hp.scale = (hs * P.get('hw', 1.0), hs * P.get('hh', 1.04), hs)
    npb = arm.pose.bones['neck_01']; npb.scale = (1.15, 1.3, 1.15)
    sk = body.data.materials[0].node_tree.nodes['Principled BSDF']
    sk.inputs['Roughness'].default_value = .62
    for k, v in (('Subsurface Weight', .35), ('Subsurface Radius', (1.0, .35, .2))):
        if k in sk.inputs: sk.inputs[k].default_value = v
    arm.scale = P['scale']; arm.location = (P['x'], P.get('y', 0), P.get('z', 0))
    if MODE not in ('solo', 'lib'):
        pm = mat('#1c1a26', .25, coat=.6); sx = .68
        for (cx, cy, cz, w, d, h, m_) in ((0, -.4, .52, sx * 2, .5, 1.04, pm), (0, -.4, 1.06, sx * 2 + .06, .56, .05, mat('#2a2738', .2, coat=.8)), (0, -.66, .5, sx * 1.8, .02, .06, mat(P['pod'], .4, emit=P['pod']))):
            bm_ = bmesh.new(); bmesh.ops.create_cube(bm_, size=1)
            for v in bm_.verts: v.co = Vector((v.co.x * w + P['x'] + cx, v.co.y * d + cy, v.co.z * h + cz))
            me_ = bpy.data.meshes.new('pod'); bm_.to_mesh(me_); bm_.free(); o_ = bpy.data.objects.new('pod', me_); me_.materials.append(m_); sc.collection.objects.link(o_)
    return dict(arm=arm, ez=ez, scale=P['scale'])

if MODE != 'lib':
    built = {}
    if MODE == 'solo': names = [SOLO]
    else: names = ['BIGRON', 'DALE', 'MAX', 'PRIYA']
    for n in names: built[n] = build(n, CAST[n])
    if MODE == 'solo': built[SOLO]['arm'].location = (0, 0, 0)

    # ---------- studio ----------
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.045, .04, .07, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; sc.world = w
    wall = bpy.data.objects.new('wall', bpy.data.meshes.new('wall')); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=14); bm.to_mesh(wall.data); bm.free()
    wall.rotation_euler[0] = math.pi / 2; wall.location = (0, 2.2, 1.5); wall.data.materials.append(mat('#1a1626', .8)); sc.collection.objects.link(wall)
    for i in range(-6, 7):
        bar = ell('bar', (i * .9, 2.0, 1.6), (.02, .02, 1.2), mat('#7b2fbf' if i % 2 else '#e8a317', .5, emit='#7b2fbf' if i % 2 else '#e8a317'));
    def area(loc, tgt, e, size, col=(1, 1, 1)):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
        t = bpy.data.objects.new('t', None); sc.collection.objects.link(t); t.location = tgt; c = o.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    area((-3, -4, 4), (0, 0, 1.4), 900, 5, (1, .94, .86)); area((4, -3, 2.5), (0, 0, 1.3), 300, 5, (.85, .9, 1)); area((0, 3, 3.5), (0, 0, 1.5), 500, 4, (1, .85, 1))
    cd = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co
    if MODE == 'solo':
        cd.lens = 85; ez = built[SOLO]['ez'] * built[SOLO]['scale'][2]; co.location = (-.35, -2.2, ez - .08); tg = Vector((0, 0, ez - .22))
    else:
        cd.lens = 40; co.location = (0, -8.0, 1.5); tg = Vector((0, 0, 1.15))
    t = bpy.data.objects.new('t', None); sc.collection.objects.link(t); t.location = tg
    k = co.constraints.new('TRACK_TO'); k.target = t; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = (1080, 1350) if MODE == 'solo' else (1920, 1080); sc.render.resolution_percentage = PCT
    sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('rendered', OUT)
