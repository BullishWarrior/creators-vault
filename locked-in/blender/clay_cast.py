"""LOCKED IN cast v3: original stylised 'clay' characters, built 100% from code (no imported models).
Big sculpted heads with real face structure, expressive brows/lids/mouth, simple tailored suits.
Usage: python clay_cast.py <out.png> [percent] [lineup|solo NAME|lib]
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector, Matrix
V3 = Vector
from mathutils.bvhtree import BVHTree

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/clay.png'
PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
MODE = sys.argv[3] if len(sys.argv) > 3 else 'lineup'
SOLO = sys.argv[4] if len(sys.argv) > 4 else 'MAX'

def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
_m = {}
def mat(hexc, rough=.55, metal=0, sss=0, sheen=0, coat=0, emit=None):
    k = (hexc, rough, metal, sss, sheen, coat, emit)
    if k in _m: return _m[k]
    m = bpy.data.materials.new(hexc); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(hexc); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Coat Weight'].default_value = coat
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1.0, .35, .22)
        b.inputs['Subsurface Scale'].default_value = .02
    if emit: b.inputs['Emission Color'].default_value = lin(emit); b.inputs['Emission Strength'].default_value = 3
    _m[k] = m; return m

sc = bpy.context.scene
def clear():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
clear()

def to_obj(name, bm, m, smooth=True, parent=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); me.materials.append(m); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

def ellipsoid(name, c, s, m, parent=None, seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1)
    for v in bm.verts: v.co = Vector((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    return to_obj(name, bm, m, parent=parent)

def tube(name, pts, r, m, parent=None, res=6, cyc=False, taper=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (p[0], p[1], p[2], 1)
    sp.use_cyclic_u = cyc
    o = bpy.data.objects.new(name, cu); cu.materials.append(m); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def sstep(a, b, x):
    t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- head
TOON = True
HX, HY, HZ = (.118, .108, .104) if TOON else (.098, .108, .125)
def head_shape(P):
    """Unit-sphere head with sculpted face features (front = -Y)."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=112, v_segments=84, radius=1)
    jaw, chin, nose, brow, cheek = P['jaw'], P['chin'], P['nose'], P['brow'], P['cheek']
    for v in bm.verts:
        x, y, z = v.co
        fr = sstep(.05, -.45, y)
        def G(cx, cz, sx, sz, a): return a * fr * math.exp(-(((x - cx) ** 2) / (2 * sx * sx) + ((z - cz) ** 2) / (2 * sz * sz)))
        d = 0; tk = .22 if TOON else 1.0
        for s in (-1, 1):
            d += G(s * .30, .31, .24, .07, .055 * brow * tk) + G(s * .34, .12, .13, .10, -.075 * tk)
            d += G(s * .10, -.17, .06, .07, .05 * nose * tk) + G(s * .53, -.22, .21, .18, (.09 if TOON else .05) * cheek)
            d += G(s * .33, -.02, .15, .05, .02 * cheek * tk)
            d += G(s * .22, -.36, .06, .15, -.018 * tk)                        # nasolabial folds
        d += G(0, .27, .12, .07, .03 * brow * tk) + G(0, .05, .07, .20, .075 * tk) + G(0, -.17, .09, .08, .17 * nose * tk)
        d += G(0, -.46, .30, .035, -.05 * tk) + G(0, -.40, .17, .035, .03 * tk) + G(0, -.52, .16, .04, .04 * tk) + G(0, -.78, .21, .13, .09 * chin * (.5 if TOON else 1))
        p = Vector((x, y, z)) * (1 + d)
        # lower-face shaping: narrower jaw, longer chin
        if z < 0:
            t = (-z) ** 1.2; p.x *= 1 - jaw * t; p.y *= 1 - .08 * t
            p.z *= P.get('lower', 1.0)
        p.x *= HX; p.y *= HY; p.z *= HZ
        v.co = p
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

class Char: pass

def build_head(C, P, parent):
    sk = mat(P['skin'], .45, coat=.12) if TOON else mat(P['skin'], .55, sss=.3)
    hb = head_shape(P); C.head = to_obj(C.name + '_head', hb, sk, parent=parent)
    me = C.head.data; bm = bmesh.new(); bm.from_mesh(me); bvh = BVHTree.FromBMesh(bm); bm.free(); C.bvh = bvh
    # ears
    for s in (-1, 1):
        ellipsoid(C.name + '_ear', (s * HX * .98, .004, 0), (.016, .024, .034) if TOON else (.014, .02, .036), sk, parent)
    # eyes: sclera, iris, pupil, lids
    C.lids = []; C.eyes = []
    ex, ey, ez = (.36 * HX, -.80 * HY, .16 * HZ) if TOON else (.34 * HX, -.80 * HY, .13 * HZ); r = .031 if TOON else .0215
    for s in (-1, 1):
        piv = empty(C.name + '_eye', (s * ex, ey, ez), parent); C.eyes.append(piv)
        ellipsoid('sclera', (0, 0, 0), (r, r, r), mat('#f2eee6', .25), piv, 20)
        ellipsoid('iris', (0, -r * .90, 0), (r * (.66 if TOON else .58), r * .16, r * (.66 if TOON else .58)), mat(P['iris'], .2, coat=.5), piv, 20)
        ellipsoid('pupil', (0, -r * .99, 0), (r * (.38 if TOON else .29), r * .08, r * (.38 if TOON else .29)), mat('#050505', .1), piv, 14)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=1)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.60], context='VERTS')
        for v in bm.verts: v.co *= r * 1.10
        up = to_obj('lid_up', bm, sk, parent=piv); C.lids.append(up)
        if not TOON:
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=1)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -.50 or v.co.y > .2], context='VERTS')
            for v in bm.verts: v.co *= r * 1.10
            to_obj('lid_lo', bm, sk, parent=piv)
    C.brows = []; C.mouth = []; C.hp = parent
    if TOON:
        h = C.bvh.ray_cast(V3((0, -1, -.05 * HZ)), V3((0, 1, 0)), 2)
        ny = (h[0].y if h[0] is not None else -HY) - .004
        ellipsoid(C.name + '_nose', (0, ny, -.05 * HZ), (.021 * P.get('nose', 1) ** .5, .02, .017), sk, parent, 16)
    return sk

def surf(C, ux, uz, off=0.0):
    """Point on the head surface at unit-ish coords (ux*HX, ., uz*HZ), projected along +Y from the front."""
    o = Vector((ux * HX, -1, uz * HZ)); h = C.bvh.ray_cast(o, Vector((0, 1, 0)), 2)
    if h[0] is None: return Vector((ux * HX, -HY, uz * HZ))
    return Vector((h[0].x, h[0].y - off, h[0].z))

def clear_children(C, key):
    for o in getattr(C, key, []):
        try: bpy.data.objects.remove(o)
        except Exception: pass
    setattr(C, key, [])

def expr(C, P, brow=0, tilt=0, lid=.75, smile=0, open=0, look=(0, 0), brow_asym=0, blink=0):
    """Rebuild face parts for a given expression. brow: raise (-1..1), tilt: + sad (inner up) / - angry (inner down),
    lid: eye openness 0..1, smile: -1..1, open: mouth open 0..1."""
    lid = lid * (1 - blink)
    for s, up in zip((-1, 1), (C.lids[0], C.lids[1])):
        up.rotation_euler = (math.radians(-95 * lid), 0, 0)
    for e in C.eyes: e.rotation_euler = (math.radians(-look[1] * 12), 0, math.radians(look[0] * 15))
    clear_children(C, 'brows'); clear_children(C, 'mouth')
    bm_ = mat(P['brow_c'], .7)
    for s in (-1, 1):
        pts = []
        for i in range(9):
            t = i / 8; ux = s * (.12 + (.30 if TOON else .42) * t); uz = (.43 if TOON else .335) + .075 * brow + (tilt * (1 - t) * .08) * 1.0 + .03 * math.sin(math.pi * t) * (1 + .3 * brow)
            uz += brow_asym * (.05 if s > 0 else 0)
            p = surf(C, ux, uz, .004); pts.append(p)
        C.brows.append(tube(C.name + '_brow', pts, P.get('brow_t', .0065) * (1.9 if TOON else 1), bm_, C.hp, 5))
    # mouth
    w = P.get('mouth_w', .2) * (.75 if TOON else 1); zm = (-.50 if TOON else -.455) - open * .02
    lipm = mat(P['lip'], .35, sss=.1); up = []; lo = []
    for i in range(13):
        t = i / 12; x = (t * 2 - 1); ux = x * w
        corner = smile * .065 * (x ** 2) - (.02 * smile if smile < 0 else 0) * (1 - x * x) * 0
        zu = zm + corner + .012 * (1 - x * x) * (1 if smile > -.3 else 0)
        zl = zm + corner - open * .16 * (1 - x * x) ** .8 - .006 * (1 - x * x)
        up.append(surf(C, ux, zu, .0035)); lo.append(surf(C, ux, zl, .0035))
    if open > .05:
        bm = bmesh.new(); vs = []
        for a, b in zip(up, lo): vs.append((bm.verts.new(a + Vector((0, -.0008, 0))), bm.verts.new(b + Vector((0, -.0008, 0)))))
        for i in range(12):
            bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
        C.mouth.append(to_obj(C.name + '_mouthin', bm, mat('#2a0a0e', .9), False, C.hp))
        bm = bmesh.new(); vs = []
        for a, b in zip(up, lo):
            tb = a + (b - a) * .38; vs.append((bm.verts.new(a + Vector((0, -.0012, 0))), bm.verts.new(tb + Vector((0, -.0012, 0)))))
        for i in range(1, 11): bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
        C.mouth.append(to_obj(C.name + '_teeth', bm, mat('#efe9dc', .3), False, C.hp))
    lw = .0075 if TOON else .0042
    C.mouth.append(tube(C.name + '_lipU', up, lw, lipm, C.hp, 5)); C.mouth.append(tube(C.name + '_lipL', lo, lw * 1.1, lipm, C.hp, 5))

# ---------------------------------------------------------------- hair
def build_hair(C, P, parent):
    style = P['hair_style']; hm = mat(P['hair'], .5, sheen=.1)
    if style == 'bald': return
    bm = bmesh.new(); bm.from_mesh(C.head.data)
    def keep(v):
        x, y, z = v.co.x / HX, v.co.y / HY, v.co.z / HZ
        ln = {'slick': .30, 'buzz': .34, 'part': .30, 'buns': .26}.get(style, .3)
        thr = ln - .55 * max(0, abs(x) - .55) - (.65 * max(0, y) if style != 'buns' else .45 * max(0, y))
        return z > thr + (.04 if style != 'buzz' else 0) and not (y < -.3 and z < .5 and style == 'buns' and False)
    bad = [f for f in bm.faces if not all(keep(v) for v in f.verts)]
    bmesh.ops.delete(bm, geom=bad, context='FACES')
    for _ in range(120):
        bd = [v for v in bm.verts if any(e.is_boundary for e in v.link_edges)]
        bmesh.ops.smooth_vert(bm, verts=bd, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.verts.ensure_lookup_table(); bm.normal_update()
    th = {'buzz': .012, 'slick': .022, 'part': .024, 'buns': .02}[style]
    for v in bm.verts:
        n = v.normal.copy(); x, y, z = v.co.x / HX, v.co.y / HY, v.co.z / HZ
        extra = 0
        if style == 'part': extra = .03 * math.exp(-(((x + .2) ** 2) / .12 + ((y + .35) ** 2) / .12)) + .01 * math.exp(-((x - .35) ** 2) / .08)
        if style == 'slick': extra = .016 * max(0, -y) * max(0, z - .5) + .012 * max(0, y) * max(0, z)
        if style == 'buns': extra = .005
        v.co += n * (th + extra)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    ho = to_obj(C.name + '_hair', bm, hm, parent=parent)
    mod = ho.modifiers.new('s', 'SOLIDIFY'); mod.thickness = .004; mod.offset = -1
    if style == 'buns':
        for s in (-1, 1): ellipsoid(C.name + '_bun', (s * .072, .035, .092), (.042, .042, .042), hm, parent)

# ---------------------------------------------------------------- body
def superellipse(a, b, n=40, p=2.6):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t)
        pts.append((a * math.copysign(abs(c) ** (2 / p), c), b * math.copysign(abs(s) ** (2 / p), s)))
    return pts

def loft(name, secs, m, parent=None, n=40):
    bm = bmesh.new(); rings = []
    for (z, a, b, cy) in secs:
        rings.append([bm.verts.new((x, y + cy, z)) for (x, y) in superellipse(a, b, n)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    for r in (rings[0], rings[-1]):
        try: bm.faces.new(r[::-1] if r is rings[0] else r)
        except Exception: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return to_obj(name, bm, m, parent=parent)

def patch(C, name, outline, m, off, parent, cuts=3):
    """Flat polygon outline in (x,z), subdivided and projected onto the torso front."""
    bm = bmesh.new(); vs = [bm.verts.new((x, 0, z)) for x, z in outline]; f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f])
    for _ in range(cuts): bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts:
        h = C.tbvh.ray_cast(Vector((v.co.x, -1, v.co.z)), Vector((0, 1, 0)), 2)
        v.co.y = (h[0].y - off) if h[0] is not None else -.12
    return to_obj(name, bm, m, parent=parent)

def build_body(C, P, root):
    S = P['body']  # (shoulder half-width, chest depth, belly)
    sw, dep, belly = S; jm = mat(P['suit'], .62, sheen=.2); sk = mat(P['skin'], .55, sss=.3)
    zs = 1.43
    secs = [(.92, sw * .78, dep * .82 + belly * .1, 0), (1.08, sw * .74 + belly, dep * .95 + belly * .6, 0), (1.22, sw * .88 + belly * .4, dep + belly * .3, 0),
            (1.33, sw * 1.0, dep * 1.0, 0), (1.39, sw * 1.02, dep * .92, 0), (1.44, sw * .8, dep * .78, 0), (1.48, sw * .42, dep * .62, 0), (1.505, sw * .22, dep * .45, 0)]
    C.torso = loft(C.name + '_jacket', secs, jm, root)
    bm = bmesh.new(); bm.from_mesh(C.torso.data); C.tbvh = BVHTree.FromBMesh(bm); bm.free()
    # neck + collar
    nk = loft(C.name + '_neck', [(1.46, .062, .06, 0), (1.56, .056, .058, -.002), (1.64, .058, .06, -.003)], sk, root, 24)
    shirt = mat(P.get('shirt', '#f2f0ea'), .5)
    loft(C.name + '_collar', [(1.485, .066, .068, 0), (1.545, .062, .064, 0)], shirt, root, 28)
    # V of shirt + lapels
    top = 1.50; bot = 1.14
    if not TOON: patch(C, C.name + '_shirt', [(-.075, top), (.075, top), (.014, bot), (-.014, bot)], shirt, .004, root)
    for s in (() if TOON else (-1, 1)):
        patch(C, C.name + '_lapel', [(s * .075, top), (s * .165, 1.43), (s * .085, 1.22), (s * .014, bot), (s * .06, 1.36)], mat(P.get('lapel', P['suit']), .5, sheen=.2), .011, root)
    nw = P.get('neckwear')
    if nw == 'tie':
        tm = mat(P['tie'], .4, sheen=.5)
        patch(C, C.name + '_tie', [(-.016, 1.485), (.016, 1.485), (.034, 1.42), (.026, 1.18), (0, 1.14), (-.026, 1.18), (-.034, 1.42)], tm, .016, root)
        ellipsoid(C.name + '_knot', (0, C.tbvh.ray_cast(Vector((0, -1, 1.475)), Vector((0, 1, 0)), 2)[0].y - .017, 1.475), (.022, .015, .02), tm, root)
    elif nw == 'bow':
        bw = mat(P['tie'], .3, sheen=.4); y0 = C.tbvh.ray_cast(Vector((0, -1, 1.48)), Vector((0, 1, 0)), 2)[0].y - .016
        for s in (-1, 1): ellipsoid(C.name + '_bow', (s * .04, y0, 1.48), (.04, .016, .026), bw, root)
        ellipsoid(C.name + '_bk', (0, y0 - .004, 1.48), (.014, .014, .014), bw, root)
    for k in range(0 if TOON else 3):
        z = 1.08 - k * .07; h = C.tbvh.ray_cast(Vector((.0, -1, z)), Vector((0, 1, 0)), 2)
        if h[0] is not None and nw is not None: ellipsoid(C.name + '_btn', (.0, h[0].y - .006, z - .03), (.011, .006, .011), mat('#14110f', .3, coat=.8), root)
    # arms: pivot empties
    C.arm = {}
    for sd, s in (('L', 1), ('R', -1)):
        sh = empty(C.name + '_sh' + sd, (s * (sw * 1.0 + .012), 0, 1.385), root)
        ellipsoid('cap', (0, 0, 0), (.046, .046, .05), jm, sh)
        ru = P.get('arm_r', .05)
        ua = loft('ua', [(0, ru * 1.1, ru * 1.1, 0), (-.15, ru, ru, 0), (-.30, ru * .86, ru * .86, 0)], jm, sh, 20)
        el = empty('el', (0, 0, -.30), sh); ellipsoid('elb', (0, 0, 0), (ru * .88, ru * .88, ru * .88), jm, el)
        fa = loft('fa', [(0, ru * .86, ru * .86, 0), (-.14, ru * .78, ru * .78, 0), (-.27, ru * .68, ru * .68, 0)], jm, el, 20)
        loft('cuff', [(-.235, ru * .78, ru * .78, 0), (-.285, ru * .76, ru * .76, 0)], shirt, el, 20)
        wr = empty('wr', (0, 0, -.285), el)
        ellipsoid('palm', (0, 0, -.05), (.05, .03, .06), sk, wr, 16)
        for i, fx in enumerate((-.032, -.011, .011, .032)):
            ellipsoid('fin', (fx, 0, -.12 + (0 if i not in (0, 3) else .01)), (.0125, .0135, .045), sk, wr, 8)
        th = empty('th', (-s * .03, -.004, -.03), wr); th.rotation_euler = (0, math.radians(s * 28), 0)
        ellipsoid('thumb', (0, -.004, -.026), (.0105, .0105, .028), sk, th, 8)
        C.arm[sd] = (sh, el, wr)
    return

def pose(C, ua=(0, 0), fa=0, sd=None, wrist=0):
    """ua=(forward, out) degrees for shoulder, fa = elbow bend (forward). Applies to both arms, mirrored."""
    for sd_, s in (('L', 1), ('R', -1)):
        sh, el, wr = C.arm[sd_]
        a = ua[sd_] if isinstance(ua, dict) else ua
        f = fa[sd_] if isinstance(fa, dict) else fa
        sh.rotation_euler = (math.radians(-a[0]), math.radians(-s * a[1]), 0)
        el.rotation_euler = (math.radians(-f), 0, 0)
        wr.rotation_euler = (math.radians(-wrist), 0, 0)

def make(name, P, loc=(0, 0, 0), yaw=0, scale=(1, 1, 1)):
    C = Char(); C.name = name; C.P = P
    root = empty(name + '_root', loc); root.rotation_euler = (0, 0, math.radians(yaw)); root.scale = scale; C.root = root
    build_body(C, P, root) if False else None
    hs = P.get('hs', 1.55 if TOON else 1.22); hp = empty(name + '_head', (0, -.004, 1.585 + P.get('neck', 0) + (hs - 1) * .11), root); hp.scale = (hs, hs, hs); C.hp = hp
    build_head(C, P, hp); build_hair(C, P, hp)
    # body needs shirt mat etc.; built after head so neck can use skin
    build_body(C, P, root)
    expr(C, P); return C

CAST = {
    'MAX': dict(skin='#e0a883', iris='#4a7f9a', brow_c='#1c1612', lip='#b86a62', hair='#1a1614', hair_style='slick', suit='#5a2a78', lapel='#2b1440', tie='#0d0d10', neckwear='bow',
                jaw=.18, chin=1.3, nose=1.1, brow=1.1, cheek=.9, body=(.2, .11, .0), neck=-.02, arm_r=.062, mouth_w=.2),
    'BIGRON': dict(skin='#d89a78', iris='#5b4636', brow_c='#6e6a68', lip='#a85a55', hair='#8a8683', hair_style='buzz', suit='#1d2d52', lapel='#111b33', tie='#b3202f', neckwear='tie',
                   jaw=-.05, chin=1.6, nose=1.2, brow=1.6, cheek=1.3, body=(.26, .14, .05), neck=-.025, mouth_w=.23, brow_t=.009, arm_r=.075),
    'DALE': dict(skin='#e8bf9a', iris='#6a8f4a', brow_c='#6a4328', lip='#c0766c', hair='#5a3418', hair_style='part', suit='#c8962c', lapel='#8f6a1a', tie='#1f6f78', neckwear='tie',
                 jaw=.3, chin=.8, nose=1.5, brow=.9, cheek=.6, body=(.18, .1, .0), neck=-.015, mouth_w=.17, arm_r=.058),
    'PRIYA': dict(skin='#b9784f', iris='#3b2a1c', brow_c='#120d0b', lip='#9c4a4e', hair='#100c0c', hair_style='buns', suit='#1c1c22', lapel='#2c2c36', shirt='#1f9fa8', tie=None, neckwear=None,
                  jaw=.3, chin=.7, nose=.9, brow=.7, cheek=1.0, body=(.18, .1, .0), neck=-.02, mouth_w=.19, arm_r=.058),
}

# ---------------------------------------------------------------- render helpers
def stage(bg='#17121f', strength=.12):
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = lin(bg); w.node_tree.nodes['Background'].inputs[1].default_value = strength
    sc.world = w
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 28; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'
    sc.view_settings.view_transform = 'AgX'

def light(name, loc, tgt, e, size, col=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.size = size; d.color = col
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y'); o.rotation_euler = q.to_euler(); return o

def cam(loc, tgt, lens, w, h):
    cd = bpy.data.cameras.new('c'); cd.lens = lens; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
    co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = PCT

if MODE != 'lib':
    stage('#cfd9ec', .9)
    EX = {'MAX': dict(brow=.4, lid=.8, smile=.5, open=.25), 'BIGRON': dict(brow=-.2, tilt=-.8, lid=.6, smile=-.5),
          'DALE': dict(brow=.9, tilt=.7, lid=1.0, open=.7, smile=-.2), 'PRIYA': dict(brow=.3, lid=.8, smile=.4, open=.1)}
    xs = {'MAX': -1.5, 'BIGRON': -.5, 'DALE': .5, 'PRIYA': 1.5}
    chars = {}
    for n in CAST:
        chars[n] = make(n, CAST[n], loc=(xs[n], 0, 0)); expr(chars[n], CAST[n], **EX[n]); pose(chars[n], ua=(8, 6), fa=20)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * 14, v.co.y * .2 + 1.6, v.co.z * 8 + 2))
    to_obj('wall', bm, mat('#e8d9b8', .8), False)
    light('key', (1.5, -3, 3), (0, 0, 1.5), 700, 4); light('rim', (-3, 2, 2.5), (0, 0, 1.5), 300, 2, (1, .8, .7)); light('rim2', (3, 2, 2.5), (0, 0, 1.5), 300, 2, (.8, .9, 1))
    if MODE == 'solo':
        tg = chars[SOLO]; ox = xs[SOLO]
        cam((ox + .2, -1.9, 1.62), (ox, 0, 1.55), 85, 1080, 1350)
    else:
        cam((0, -6.2, 1.45), (0, 0, 1.4), 50, 1600, 700)
    sc.render.filepath = OUT; bpy.ops.render.render(write_still=True); print('rendered', OUT)
