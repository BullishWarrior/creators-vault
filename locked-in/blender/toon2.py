"""LOCKED IN cast v4 - brand-new soft-clay design (reference: chunky claymation look). Code only.
python toon2.py <out.png> [percent] [lineup|solo NAME|lib]
Character: huge squarish head, giant eyes with heavy lids, ball nose, stubby bean body, big mitten hands.
"""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/toon2.png'
PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
MODE = sys.argv[3] if len(sys.argv) > 3 else 'lineup'
SOLO = sys.argv[4] if len(sys.argv) > 4 else 'MAX'
sc = bpy.context.scene

def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
_m = {}
def mat(hexc, rough=.42, coat=.1, emit=None, metal=0):
    k = (hexc, rough, coat, emit, metal)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(hexc); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(hexc); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = lin(emit); b.inputs['Emission Strength'].default_value = 3
    _m[k] = m; return m

def clear():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
clear()

def to_obj(name, bm, m, parent=None, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); me.materials.append(m); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

def ell(name, c, s, m, parent=None, seg=24, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1)
    for v in bm.verts: v.co = V((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    o = to_obj(name, bm, m, parent); o.location = c; o.rotation_euler = rot; return o

def box_round(name, c, s, m, parent=None, n=2.8, seg=32, rot=(0, 0, 0)):
    """squarish rounded block (superellipsoid)."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1)
    for v in bm.verts:
        x, y, z = v.co; f = lambda a: math.copysign(abs(a) ** (2 / n), a)
        v.co = V((f(x) * s[0], f(y) * s[1], f(z) * s[2]))
    o = to_obj(name, bm, m, parent); o.location = c; o.rotation_euler = rot; return o

def tube(name, pts, r, m, parent=None, res=6):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (p[0], p[1], p[2], 1)
    o = bpy.data.objects.new(name, cu); cu.materials.append(m); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def sstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)

class Char: pass

HX, HY, HZ = .175, .145, .15          # head half-extents (big!)
def build_head(C, P, root):
    skin = mat(P['skin'], .42, .12)
    hp = empty(C.name + '_head', (0, 0, 1.28), root); C.hp = hp
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1)
    n = 2.5
    for v in bm.verts:
        x, y, z = v.co; f = lambda a: math.copysign(abs(a) ** (2 / n), a)
        x, y, z = f(x), f(y), f(z)
        low = sstep(0, -1, z)                       # lower face narrows toward the chin
        x *= 1 - P.get('chin_narrow', .22) * low ** 1.3; y *= 1 - .08 * low
        cheek = math.exp(-((z + .35) ** 2) / .08) * sstep(.2, -.7, y)  # soft cheek puff at the front
        x *= 1 + P.get('cheek', .06) * cheek
        v.co = V((x * HX * P.get('w', 1), y * HY, z * HZ * P.get('h', 1)))
    C.head = to_obj(C.name + '_head', bm, skin, hp)
    b2 = bmesh.new(); b2.from_mesh(C.head.data); C.bvh = BVHTree.FromBMesh(b2); b2.free()
    hw = HX * P.get('w', 1)
    for s in (-1, 1): ell(C.name + '_ear', (s * hw * .98, .01, -.02), (.026, .03, .045), skin, hp, 14)
    # eyes
    ex, ez, er = P.get('eye_x', .078), P.get('eye_z', .03), P.get('eye_r', .05)
    C.eyes, C.lids = [], []
    for s in (-1, 1):
        piv = empty(C.name + '_eye', (s * ex, -HY * .80, ez), hp); C.eyes.append(piv)
        ell('sclera', (0, 0, 0), (er * .95, er * .8, er * 1.12), mat('#fbf7ee', .2, .3), piv, 24)
        ell('iris', (0, -er * .62, 0), (er * .6, er * .22, er * .68), mat(P['iris'], .15, .6), piv, 20)
        ell('pupil', (0, -er * .73, 0), (er * .32, er * .12, er * .36), mat('#08060a', .1, .7), piv, 14)
        ell('glint', (er * .16, -er * .82, er * .2), (er * .1, er * .05, er * .1), mat('#ffffff', .1, 0, '#ffffff'), piv, 8)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=1)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.62], context='VERTS')
        for v in bm.verts: v.co = V((v.co.x * er * 1.0 * .95, v.co.y * er * 1.0 * .8, v.co.z * er * 1.12 * 1.0)) * 1.07
        C.lids.append(to_obj('lid', bm, skin, piv))
    C.brows = []; C.mouth = []; C.skin = skin
    # nose (ball)
    nr = P.get('nose', 1.0); h = C.bvh.ray_cast(V((0, -1, -.045)), V((0, 1, 0)), 2)
    ny = h[0].y if h[0] else -HY
    ell(C.name + '_nose', (0, ny - .006, -.045), (.028 * nr, .026 * nr, .024 * nr), mat(P.get('nose_c', P['skin']), .38, .15), hp, 18)

def surf(C, x, z, off=0.0):
    h = C.bvh.ray_cast(V((x, -1, z)), V((0, 1, 0)), 2)
    return V((h[0].x, h[0].y - off, h[0].z)) if h[0] else V((x, -HY, z))

def clr(C, key):
    for o in getattr(C, key, []):
        try: bpy.data.objects.remove(o)
        except Exception: pass
    setattr(C, key, [])

def expr(C, P, brow=0, tilt=0, lid=.7, smile=0, open=0, look=(0, 0), blink=0, asym=0):
    lid = lid * (1 - blink)
    for up in C.lids: up.rotation_euler = (math.radians(-100 * lid), 0, 0)
    for e in C.eyes: e.rotation_euler = (math.radians(-look[1] * 8), 0, math.radians(look[0] * 12))
    clr(C, 'brows'); clr(C, 'mouth')
    bc = mat(P['brow_c'], .6, 0)
    ex = P.get('eye_x', .078); ez = P.get('eye_z', .03); er = P.get('eye_r', .05)
    for s in (-1, 1):
        pts = []
        for i in range(8):
            t = i / 7; x = s * (ex - er * .85 + 2 * er * .85 * t * 1.15)
            z = ez + er * 1.28 + .016 * brow * 3 + tilt * (1 - t) * .028 * -1 + (asym * .02 if s > 0 else 0) + .008 * math.sin(math.pi * t)
            pts.append(surf(C, x, z, .006))
        C.brows.append(tube(C.name + '_brow', pts, P.get('brow_t', .0105), bc, C.hp, 6))
    # mouth
    mw = P.get('mouth_w', .06); zm = -.095 - open * .01; lipc = mat(P['lip'], .35, .1)
    up, lo = [], []
    for i in range(13):
        t = i / 12; x = (t * 2 - 1)
        corner = smile * .035 * x * x
        zu = zm + corner; zl = zm + corner - open * .075 * (1 - x * x) ** .7 - .004
        up.append(surf(C, x * mw, zu, .004)); lo.append(surf(C, x * mw, zl, .004))
    if open > .05:
        bm = bmesh.new(); vs = [(bm.verts.new(a + V((0, -.001, 0))), bm.verts.new(b + V((0, -.001, 0)))) for a, b in zip(up, lo)]
        for i in range(12): bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
        C.mouth.append(to_obj(C.name + '_mi', bm, mat('#3a0d14', .9, 0), C.hp, False))
        bm = bmesh.new(); vs = [(bm.verts.new(a + V((0, -.0015, 0))), bm.verts.new(a + (b - a) * .35 + V((0, -.0015, 0)))) for a, b in zip(up, lo)]
        for i in range(1, 11): bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
        C.mouth.append(to_obj(C.name + '_te', bm, mat('#f4efe2', .3, 0), C.hp, False))
    lw = .0085
    C.mouth.append(tube(C.name + '_lu', up, lw, lipc, C.hp, 6)); C.mouth.append(tube(C.name + '_ll', lo, lw * 1.15, lipc, C.hp, 6))

# ---------------------------------------------------------------- hair (chunky clay blobs)
def build_hair(C, P, hp):
    hm = mat(P['hair'], .32, .35); st = P['hair_style']; rr = random.Random(5)
    w = HX * P.get('w', 1)
    if st == 'flat':      # Big Ron: boxy buzz
        box_round('hair', (0, .015, HZ * .68), (w * 1.04, HY * 1.02, HZ * .52), hm, hp, 3.4)
    elif st == 'pomp':    # Max: glossy swoop
        ell('hair', (0, .05, HZ * .64), (w * 1.05, HY * .98, HZ * .56), hm, hp, 40)
        ell('pomp', (-.03, -HY * .5, HZ * 1.0), (w * .62, .09, HZ * .3), hm, hp, 28, (math.radians(-14), 0, math.radians(-10)))
        for s in (-1, 1): ell('burn', (s * w * .96, .03, HZ * .05), (.024, .05, .08), hm, hp, 12)
    elif st == 'curly':   # Dale: cloud of curls
        ell('hair', (0, .05, HZ * .62), (w * 1.03, HY * .98, HZ * .54), hm, hp, 28)
        for i in range(46):
            th = rr.uniform(0, math.tau); ph = rr.uniform(.12, 1.25)
            ell('curl', (math.cos(th) * math.sin(ph) * w * .95, .02 + math.sin(th) * math.sin(ph) * HY * .9, math.cos(ph) * HZ * .95 + HZ * .08), (.056, .056, .056), hm, hp, 10)
    elif st == 'bun':     # Priya: fringe + big bun
        ell('hair', (0, .05, HZ * .64), (w * 1.06, HY * .98, HZ * .56), hm, hp, 36)
        ell('fringe', (0, -HY * .72, HZ * .62), (w * .8, .05, HZ * .13), hm, hp, 28)
        ell('bun', (0, .05, HZ * 1.28), (.085, .085, .075), hm, hp, 24)
        for s in (-1, 1): ell('side', (s * w * .97, .02, HZ * .1), (.03, .06, .1), hm, hp, 12)

# ---------------------------------------------------------------- body
def build_body(C, P, root):
    cm = mat(P['suit'], .5, .08); sk = C.skin; pants = mat(P.get('pants', '#2b2f45'), .5, .05); shirt = mat(P.get('shirt', '#f6f1e6'), .5, 0)
    bw = P.get('bw', 1.0)
    ell(C.name + '_torso', (0, 0, .86), (.23 * bw, .17 * bw, .3), cm, root, 32)
    ell(C.name + '_chest', (0, -.02, 1.0), (.24 * bw, .16 * bw, .2), cm, root, 32)
    ell(C.name + '_neck', (0, 0, 1.13), (.07, .065, .07), sk, root, 18)
    # collar / shirt wedge + tie
    box_round(C.name + '_collar', (0, -.045, 1.12), (.085, .07, .035), shirt, root, 3)
    nw = P.get('neckwear')
    if nw == 'tie':
        ell(C.name + '_knot', (0, -.12, 1.09), (.03, .02, .026), mat(P['tie'], .4), root, 14)
        ell(C.name + '_tie', (0, -.165, .93), (.042, .018, .17), mat(P['tie'], .4), root, 18)
    elif nw == 'bow':
        for s in (-1, 1): ell(C.name + '_bow', (s * .055, -.115, 1.085), (.055, .022, .034), mat(P['tie'], .35), root, 16, (0, math.radians(s * 10), 0))
        ell(C.name + '_bk', (0, -.125, 1.085), (.02, .02, .02), mat(P['tie'], .35), root, 10)
    elif nw == 'hoodie':
        ell(C.name + '_pocket', (0, -.175, .74), (.15, .03, .06), mat(P['suit_dark'], .55), root, 20)
        for s in (-1, 1): tube(C.name + '_str', [V((s * .03, -.14, 1.08)), V((s * .035, -.165, .95)), V((s * .03, -.172, .85))], .008, mat('#f6f1e6', .5, 0), root, 5)
    for k in range(3 if nw in ('bow', None) else 0): ell(C.name + '_btn', (0, -.175 + .0, .98 - k * .09), (.013, .01, .013), mat('#fff3d0', .3, .4), root, 10)
    if nw is None and P.get('zip'):
        tube(C.name + '_zip', [V((0, -.168, 1.07)), V((0, -.176, .78))], .005, mat('#d9d4c4', .3, .6), root, 4)
    # legs + shoes
    for s in (-1, 1):
        ell(C.name + '_leg', (s * .1, 0, .44), (.075, .075, .26), pants, root, 16)
        ell(C.name + '_shoe', (s * .1, -.05, .14), (.09, .14, .08), mat(P.get('shoe', '#f6f1e6'), .35, .2), root, 18)
    # arms
    C.arm = {}
    for sd, s in (('L', 1), ('R', -1)):
        sh = empty(C.name + '_sh' + sd, (s * .25 * bw, 0, 1.0), root)
        ell('cap', (0, 0, 0), (.07, .07, .07), cm, sh, 16)
        ell('ua', (0, 0, -.1), (.058, .058, .13), cm, sh, 16)
        el = empty('el', (0, 0, -.23), sh); ell('elb', (0, 0, 0), (.052, .052, .052), cm, el, 12)
        ell('fa', (0, 0, -.1), (.05, .05, .12), cm, el, 16)
        ell('cuff', (0, 0, -.2), (.055, .055, .035), shirt, el, 14)
        wr = empty('wr', (0, 0, -.23), el)
        ell('palm', (0, 0, -.06), (.07, .048, .075), sk, wr, 18)
        for i, fx in enumerate((-.048, -.016, .016, .048)):
            ell('fin', (fx, -.004, -.15 + (.012 if i in (0, 3) else 0)), (.017, .02, .048), sk, wr, 10)
        th = empty('th', (-s * .06, -.012, -.04), wr); th.rotation_euler = (0, math.radians(s * 35), 0)
        ell('thumb', (0, 0, -.035), (.02, .022, .042), sk, th, 10)
        C.arm[sd] = (sh, el, wr)

def pose(C, ua=(8, 6), fa=20, wrist=0):
    for sd, s in (('L', 1), ('R', -1)):
        sh, el, wr = C.arm[sd]; a = ua[sd] if isinstance(ua, dict) else ua; f = fa[sd] if isinstance(fa, dict) else fa
        sh.rotation_euler = (math.radians(-a[0]), math.radians(-s * a[1]), 0); el.rotation_euler = (math.radians(-f), 0, 0); wr.rotation_euler = (math.radians(-wrist), 0, 0)

def make(name, P, loc=(0, 0, 0), yaw=0):
    C = Char(); C.name = name; C.P = P
    root = empty(name + '_root', loc); root.rotation_euler = (0, 0, math.radians(yaw)); C.root = root
    build_head(C, P, root); build_hair(C, P, C.hp); build_body(C, P, root); expr(C, P); return C

CAST = {
    'MAX': dict(skin='#e2a57e', iris='#3b8fbf', brow_c='#1d1512', lip='#c4635e', hair='#241a18', hair_style='pomp', suit='#2aa6a0', suit_dark='#1c7a76', tie='#f2b92a', neckwear='bow',
                pants='#2b3350', eye_r=.052, eye_x=.08, nose=1.0, chin_narrow=.2, mouth_w=.07, bw=.95),
    'BIGRON': dict(skin='#cb8d66', iris='#6b4a2c', brow_c='#6a6560', lip='#b0595a', hair='#9a9693', hair_style='flat', suit='#d8483b', suit_dark='#a63027', shirt='#f6f1e6', tie=None, neckwear='hoodie',
                   pants='#3a3f5a', eye_r=.044, eye_x=.085, nose=1.35, chin_narrow=.1, cheek=.12, mouth_w=.075, w=1.1, bw=1.3, brow_t=.014),
    'DALE': dict(skin='#f1c9a2', iris='#6a9a3a', brow_c='#6a4326', lip='#cc7a70', hair='#7a4b26', hair_style='curly', suit='#e6a93a', suit_dark='#b98322', tie='#3b7fd1', neckwear='tie',
                 pants='#4a3a5a', eye_r=.056, eye_x=.075, nose=1.7, chin_narrow=.28, mouth_w=.055, w=.92, h=1.05, bw=.85),
    'PRIYA': dict(skin='#ad7650', iris='#3a2616', brow_c='#140d0b', lip='#a64a55', hair='#120d0e', hair_style='bun', suit='#4cb26a', suit_dark='#2f8a4a', tie=None, neckwear=None, zip=True,
                  pants='#26263a', eye_r=.054, eye_x=.078, nose=.8, chin_narrow=.26, cheek=.1, mouth_w=.062, bw=.9, shoe='#f6f1e6'),
}

def stage(bg='#f0e4cc', strength=1.0):
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = lin(bg); w.node_tree.nodes['Background'].inputs[1].default_value = strength; sc.world = w
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'AgX'
def light(name, loc, tgt, e, size, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.size = size; d.color = col
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

if MODE != 'lib':
    stage()
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x * 14, v.co.y * .2 + 1.6, v.co.z * 8 + 2))
    to_obj('wall', bm, mat('#f2d9a8', .9, 0), None, False)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x * 14, v.co.y * 8, v.co.z * .1 - .05))
    to_obj('floor', bm, mat('#7fc4c0', .6, 0), None, False)
    EX = {'MAX': dict(brow=.5, lid=.8, smile=.9, open=.35), 'BIGRON': dict(brow=-.2, tilt=-.9, lid=.6, smile=-.5), 'DALE': dict(brow=1, tilt=.8, lid=1, open=.8, smile=-.3), 'PRIYA': dict(brow=.4, lid=.75, smile=.7, open=.2)}
    xs = {'MAX': -1.35, 'BIGRON': -.45, 'DALE': .45, 'PRIYA': 1.35}
    ch = {}
    for n in CAST:
        ch[n] = make(n, CAST[n], (xs[n], 0, 0)); expr(ch[n], CAST[n], **EX[n]); pose(ch[n])
    light('key', (2, -4, 4), (0, 0, 1), 900, 5, (1, .95, .85)); light('fill', (-3, -3, 2), (0, 0, 1), 300, 4, (.85, .92, 1))
    cd = bpy.data.cameras.new('c'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
    if MODE == 'solo':
        ox = xs[SOLO]; co.location = (ox + .35, -2.2, 1.25); tgt = (ox, 0, 1.15); cd.lens = 70; sc.render.resolution_x = 1080; sc.render.resolution_y = 1350
    else:
        co.location = (0, -6.4, 1.0); tgt = (0, 0, .95); cd.lens = 50; sc.render.resolution_x = 1800; sc.render.resolution_y = 800
    co.rotation_euler = (V(tgt) - V(co.location)).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_percentage = PCT
    sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('rendered', OUT)
