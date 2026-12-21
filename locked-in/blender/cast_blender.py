"""LOCKED IN cast, Blender version: semi-realistic characters built entirely from code.

Every character comes from one parametric builder: a single sculpted head mesh (eyes and mouth are real
openings, the jaw hinges open), eyeballs with iris, pupil and glass cornea, hair / brows / mustache / lashes
as strand curves, skin with subsurface scattering and pore bump, and a waist-up body (torso, clothes that
hug it, arms and hands) standing at a game-show podium. Expressions are parameters (smile, open, wide, blink,
squint, brow raise / worry / anger, eye look, sweat).

Usage:
  python cast_blender.py <out.png> [percent] lineup                 whole cast at their podiums
  python cast_blender.py <out.png> [percent] sheet <NAME>           2x2 expression sheet for one character
  python cast_blender.py <out.png> [percent] still <NAME> <EXPR>    one close-up
"""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cast.png'
PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
MODE = sys.argv[3] if len(sys.argv) > 3 else 'lineup'
ARGS = sys.argv[4:]

def rgb(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))
def clamp(v, a=0.0, b=1.0): return a if v < a else b if v > b else v
def gx(u, c, sx, sy, sz):
    return math.exp(-(((u.x - c[0]) / sx) ** 2 + ((u.y - c[1]) / sy) ** 2 + ((u.z - c[2]) / sz) ** 2))
def gx4(u, c, sx, sy, sz):
    return math.exp(-((((u.x - c[0]) / sx) ** 2 + ((u.y - c[1]) / sy) ** 2 + ((u.z - c[2]) / sz) ** 2)) ** 2)
def face_dir(x, z):
    return Vector((x, -math.sqrt(max(.02, 1 - x * x - z * z)), z)).normalized()

# ------------------------------------------------------------------ scene helpers
_m = {}
def mat(hexc, rough=.5, metal=0.0, sss=0.0, trans=0.0, sheen=0.0, coat=0.0, tone=False, bump=0.0, emit=0.0):
    key = (hexc, rough, metal, sss, trans, sheen, coat, tone, bump, emit)
    if key in _m: return _m[key]
    m = bpy.data.materials.new(hexc); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = nt.nodes.get('Principled BSDF'); col = (*rgb(hexc), 1)
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1, .35, .2); b.inputs['Subsurface Scale'].default_value = .025
    if trans: b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = 1.38
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if coat: b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = emit
    if tone:                                        # per-vertex colour painted by the builder (redness, bags, stubble, lips)
        at = N('ShaderNodeAttribute'); at.attribute_name = 'tone'
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[6].default_value = col
        L(at.outputs['Color'], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    if bump:                                        # pores / fabric grain
        tc = N('ShaderNodeTexCoord'); tx = N('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = 900; tx.inputs['Detail'].default_value = 3
        L(tc.outputs['Object'], tx.inputs['Vector'])
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .0015
        L(tx.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    _m[key] = m; return m

def link(name, data, m=None, smooth=True, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(o); o.location = loc
    if m is not None: data.materials.append(m)
    if smooth and hasattr(data, 'polygons'):
        for p in data.polygons: p.use_smooth = True
    return o
def blob(name, loc, s, m, rot=None, seg=40, ring=28, fn=None):
    """Ellipsoid from bmesh. fn(v) can reshape the unit sphere before scaling."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1)
    R = rot if rot is not None else Matrix.Identity(3)
    for v in bm.verts:
        if fn: fn(v)
        v.co = R @ Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return link(name, me, m, loc=loc)
def box(name, loc, size, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(size) * .08, segments=3, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return link(name, me, m, loc=loc)
def strands(name, splines, r, m, cyclic=False, res=3):
    """Many curves in one object. Each spline: list of points, or (point, radius) pairs."""
    cd = bpy.data.curves.new(name, 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = r; cd.bevel_resolution = res; cd.use_fill_caps = True
    for pts in splines:
        sp = cd.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
        for bp, p in zip(sp.bezier_points, pts):
            if isinstance(p, tuple) and len(p) == 2 and not isinstance(p[0], (int, float)): bp.co, bp.radius = p[0], p[1]
            else: bp.co = p
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
    return link(name, cd, m, smooth=False)
def look_rot(d):                                     # rotation taking -Y (forward) onto direction d
    return Vector((0, -1, 0)).rotation_difference(d.normalized()).to_matrix()

# ------------------------------------------------------------------ characters & expressions
DEFAULT = dict(H=.5, WIDE=.6, TALL=1.14, EYE_A=.21, EYE_UP=.06, NOSE_TIP_Z=-.3, MW=.17, jowl=.0, nose=.2, chin=.1, lipsize=.09, jaw=.22,
               cheek=.04, bagd=.015, skin='#f0bf98', lip='#d98b86', iris='#7a5a32', bags=.05, stubble=.25, brow='#2a1d16', brow_t=1.9, arch=.12,
               glasses='round', frame='#1a1a1a', stache=True, hair='#2a1f1a', hair2='#4a3628', hair_style='slick', hairline=.36, neck=0.0, neckw=1.0,
               jacket='#4f2363', lapel='#2a1233', shirt='#f2efe8', neckwear='bow', tie='#151515', earrings=False, body=1.0, podium='#7b2fbf', label='MAX')
CAST = {
    'MAX':    dict(),
    'BIGRON': dict(H=.56, WIDE=.78, TALL=.98, EYE_A=.24, EYE_UP=.07, jowl=.04, nose=.14, chin=.07, jaw=.3, cheek=.05, bagd=.02, skin='#eeac8c', lip='#cf7f7c',
                   iris='#4f8a4a', bags=.2, stubble=.3, brow='#8e8e96', brow_t=1.35, arch=.1, glasses=None, stache=False, hair='#a9a9b2', hair2='#d0d0d8',
                   hairline=.68, jacket='#1b2a49', lapel='#16223c', shirt='#f4f4ee', neckwear='tie', tie='#b3202f', body=1.3, neckw=1.35, podium='#d62839', label='BIG RON'),
    'DALE':   dict(H=.48, WIDE=.6, TALL=1.16, EYE_A=.26, EYE_UP=.09, NOSE_TIP_Z=-.33, nose=.12, chin=.05, jaw=.1, bagd=.01, skin='#f6cfb0', lip='#dc9690',
                   iris='#4f8fc8', bags=.1, stubble=0.0, brow='#5a4632', brow_t=.85, arch=.45, glasses='rect', frame='#5a3a1e', stache=False, hair='#5a4632',
                   hair2='#7a6248', hairline=.42, neck=.06, neckw=.85, jacket='#b8862a', lapel='#a07420', shirt='#fbfbf5', neckwear='tie', tie='#1f6f78',
                   body=.85, podium='#f2c230', label='DALE'),
    'PRIYA':  dict(H=.48, WIDE=.64, TALL=1.0, EYE_A=.27, EYE_UP=.095, nose=.09, chin=.04, lipsize=.1, jaw=.05, jowl=0.0, bagd=.0, skin='#b8774e',
                   lip='#a85258', iris='#4a2e16', bags=.05, stubble=0.0, brow='#16100e', brow_t=1.15, arch=.55, glasses=None, stache=False, hair='#120d0b',
                   hair2='#2a201c', hair_style='bun', hairline=.55, jacket='#1b1b24', lapel='#1b1b24', shirt='#1f9fa8', neckwear='none', earrings=True,
                   body=.9, neckw=.85, podium='#1f9fa8', label='PRIYA'),
}
NEUTRAL = dict(smile=0.0, frown=0.0, open=0.0, wide=0.0, blink=0.0, squint=0.0, raise_=0.0, worry=0.0, angry=0.0, look=(0.0, 0.0), sweat=0)
EXPR = {
    'neutral': dict(),
    'happy':   dict(smile=1.0, open=.38, squint=.4, raise_=.3),
    'panic':   dict(frown=.35, open=.6, wide=.9, worry=1.0, raise_=.35, sweat=7),
    'angry':   dict(frown=.5, angry=1.0, squint=.45, open=.1, look=(0, -.1)),
    'smug':    dict(smile=.45, squint=.3, raise_=-.1, angry=.25, look=(.25, 0)),
    'worried': dict(frown=.25, worry=.8, wide=.3, look=(-.3, .1), sweat=3),
}

# ------------------------------------------------------------------ the builder
def build(P, E, at=(0, 0, 0), podium=True):
    P = {**DEFAULT, **P}; E = {**NEUTRAL, **E}; rnd = random.Random(hash(P['label']) & 0xffff)
    before = set(bpy.data.objects)
    H, WIDE, TALL, DEEP = P['H'], P['WIDE'], P['TALL'], .92
    HC = Vector((0, 0, 1.6))
    EYE_X, EYE_Z, NOSE, MOUTH, CHIN, MW = .34, .06, P['NOSE_TIP_Z'], -.56, -.84, P['MW']
    EA = P['EYE_A']; EU = P['EYE_UP'] * (1 + 1.2 * E['wide']) * (1 - E['blink']); EL = .058 * (1 - .45 * E['squint']) * (1 - .6 * E['blink']) * (1 + .4 * E['wide'])
    smp = max(0.0, E['smile'])
    def zc(x):                                          # mouth line: corners up with a smile, down with a frown
        q = min(1.0, (x / MW) ** 2); return MOUTH + (.085 * E['smile'] - .05 * E['frown']) * q
    def mouth_hh(x): return (.011 + .012 * max(0.0, E['smile']) * E['open']) * math.sqrt(clamp(1 - (x / MW) ** 2)) + .0015

    def disp(u):
        d = 0.0
        for s in (-1, 1):
            ex = s * EYE_X
            d -= .10 * gx(u, (ex, -.92, EYE_Z), .2, .5, .14)                                    # socket
            d += .06 * gx(u, (ex, -.92, EYE_Z + .09), .2, .5, .05)                               # upper lid mass
            d += .05 * gx(u, (s * (EYE_X - .02), -.92, EYE_Z + .27 + .04 * E['raise_']), .2, .5, .07)   # brow ridge
            d += P['bagd'] * gx(u, (ex + s * .01, -.92, EYE_Z - .1), .17, .5, .045)              # under-eye bag
            d += P['bagd'] * .6 * gx(u, (ex + s * .02, -.9, EYE_Z - .19), .19, .5, .05)
            d += (.02 + P['cheek']) * gx(u, (s * .58, -.76, -.08), .18, .5, .16)                  # cheekbone
            d += .05 * smp * gx(u, (s * .4, -.85, -.27), .14, .5, .12)                         # smile pushes the cheeks up
            d -= .03 * gx(u, (s * .5, -.78, -.4), .18, .5, .2)                                  # hollow under the cheekbone
            d += .045 * gx(u, (s * .12, -.97, NOSE - .02), .06, .5, .06)                        # nostril wing
            d -= (.025 + .03 * smp) * gx(u, (s * (.2 + .04 * smp), -.95, MOUTH + .1), .05, .5, .2)   # nasolabial groove
            d += P['jowl'] * gx(u, (s * .3, -.88, CHIN + .2), .15, .5, .15)
            d += .2 * gx(u, (s * .99, .02, -.06), .1, .07, .14)                                  # ear
            d += .06 * gx(u, (s * .99, .09, -.02), .1, .03, .15)                                 # ear rim (helix)
            d -= .05 * gx(u, (s * .99, .0, -.02), .05, .12, .14)                                # ear bowl
            d += .03 * gx(u, (s * .66, -.5, -.66), .16, .5, .12)                                # jaw angle
        d += P['nose'] * .3 * gx(u, (0, -1, (EYE_Z + .15 + NOSE) / 2), .06, .5, .26)            # nose bridge
        d += P['nose'] * gx(u, (0, -1, NOSE), .08, .5, .075)                                    # nose tip
        d -= .03 * gx(u, (0, -.98, EYE_Z + .2), .05, .5, .05)
        d -= .025 * E['angry'] * gx(u, (0, -.98, EYE_Z + .16), .09, .5, .06)                    # frown furrow
        d += .035 * gx(u, (0, -.98, MOUTH + .055), .2, .5, .045)                                # upper lip
        d += P['lipsize'] * gx(u, (0, -.97, MOUTH - .055), .2, .5, .05)                         # lower lip
        d -= .03 * gx(u, (0, -.96, MOUTH - .14), .18, .5, .035)                                 # fold under the lip
        d += P['chin'] * gx(u, (0, -.85, CHIN), .42, .5, .12)
        return d

    def jaw_w(u):                                        # how much a point rides on the hinged jaw
        if u.y > -.1 or u.z >= zc(u.x): return 0.0
        wx = clamp(1 - (abs(u.x) / .62) ** 2); lipf = clamp(1 - (u.x / MW) ** 2) ** .6
        k = clamp((zc(u.x) - u.z) / .14); return wx * (lipf * (1 - k) + k) * clamp((-u.y - .1) / .3)
    JAW_DZ = E['open'] * .14 * H * TALL

    def head_point(u, out=0.0):
        p = u * (1 + disp(u) + out)
        t_ = clamp((-.3 - u.z) / .6); jaw = (1 + P['jaw'] * t_ * t_) * (1 + .06 * clamp((u.z + .05) / .5))
        z = p.z if p.z < .25 else .25 + (p.z - .25) * .72
        w = Vector((p.x * H * WIDE * jaw, p.y * H * DEEP, z * H * TALL))
        j = jaw_w(u)
        if j: w.z -= JAW_DZ * j; w.y += .2 * JAW_DZ * j
        return HC + w

    def eye_edge(s, f, upper):
        t = 1 - f * f; z = EYE_Z - .02 * f + (EU * t ** .7 if upper else -EL * t)
        return s * (EYE_X + EA * f), z
    def in_eye(u, s):
        if u.y > -.3: return False
        dx = (u.x - s * EYE_X) / EA
        if abs(dx) >= 1: return False
        t = 1 - dx * dx; dz = u.z - EYE_Z + .02 * dx * s * s
        return -EL * t < dz < EU * t ** .7
    def in_mouth(u):
        return u.y < -.5 and abs(u.x) < MW and abs(u.z - zc(u.x)) < mouth_hh(u.x)

    # ---------------- head mesh ----------------
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=240, v_segments=260, radius=1); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if in_eye(v.co.normalized(), -1) or in_eye(v.co.normalized(), 1) or in_mouth(v.co.normalized())], context='VERTS')
    for v in bm.verts:                                   # snap the cut edges onto smooth curves (clean lids and lips)
        if not v.is_boundary: continue
        u = v.co.normalized()
        if u.z < (EYE_Z + MOUTH) / 2:
            x = clamp(u.x, -MW, MW); z = zc(x) + (mouth_hh(x) if u.z > zc(x) else -mouth_hh(x))
        else:
            s_ = 1 if u.x > 0 else -1; f = clamp((u.x - s_ * EYE_X) / (s_ * EA), -1, 1)
            x, z = eye_edge(s_, f, u.z > EYE_Z - .02 * f)
        v.co = face_dir(x, z)
    me = bpy.data.meshes.new('head'); bm.to_mesh(me); bm.free()
    tone = me.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT')
    lipr = [a / b for a, b in zip(rgb(P['lip']), rgb(P['skin']))]
    for v in me.vertices:
        u = v.co.normalized(); v.co = head_point(u)
        c = [1.0, 1.0, 1.0]
        def mul(f, w):
            for i in range(3): c[i] *= 1 - w * (1 - f[i])
        red = .5 * gx(u, (0, -1, NOSE), .1, .5, .09) + sum(.45 * gx(u, (s * .45, -.85, -.15), .18, .5, .14) + .5 * gx(u, (s * .99, .1, -.06), .12, .2, .22) for s in (-1, 1))
        mul((1.0, .86, .84), clamp(red))                                                          # warm flush: nose, cheeks, ears
        for s in (-1, 1):
            mul((.78, .7, .72), P['bags'] * gx(u, (s * (EYE_X + .02), -.92, EYE_Z - .1), .21, .5, .07))   # under-eye shadow
            mul((.86, .8, .8), .6 * gx(u, (s * EYE_X, -.92, EYE_Z + .1), .2, .5, .04))                 # lid crease
        beard = clamp(gx(u, (0, -.9, CHIN + .05), .45, .6, .22) + gx(u, (0, -.98, MOUTH + .07), .22, .5, .04) + sum(gx(u, (s * .6, -.6, -.55), .25, .5, .2) for s in (-1, 1)))
        mul((.72, .74, .8), P['stubble'] * beard * (1 if u.z < NOSE - .06 else 0))                # five-o'clock shadow
        top = (u.z - zc(u.x)) / .045; bot = (zc(u.x) - u.z) / .075; ex = (u.x / (MW * 1.08)) ** 2
        bow = .25 * math.exp(-(u.x / .05) ** 2)                                                   # cupid's bow notch
        lm = 0.0
        if u.y < -.5 and ex < 1:
            if u.z >= zc(u.x): lm = clamp((1 - ex - top - bow * (top > .5)) / .15)
            else: lm = clamp((1 - ex - bot * bot) / .15)
        for i in range(3): c[i] = c[i] * (1 - lm) + lipr[i] * lm
        tone.data[v.index].color = (*c, 1)
    head = link('head', me, mat(P['skin'], rough=.5, sss=.15, tone=True, bump=.03))

    # ---------------- mouth interior: cavity, teeth, tongue ----------------
    mc = head_point(face_dir(0, MOUTH), -.4)
    blob('mouth_cavity', mc + Vector((0, .03, -JAW_DZ * .5)), (H * WIDE * .24, H * .12, H * .08 + JAW_DZ * .6), mat('#8a3038', rough=.6))
    ut = head_point(face_dir(0, zc(0) + .018), -.085)
    tooth = mat('#f1ece0', rough=.25, sss=.1)
    blob('teeth_upper', ut + Vector((0, .02, 0)), (H * WIDE * .2, H * .06, H * .035), tooth, fn=lambda v: setattr(v.co, 'y', v.co.y + .35 * v.co.x ** 2))
    lt = head_point(face_dir(0, zc(0) - .02), -.17) + Vector((0, 0, -JAW_DZ))
    blob('teeth_lower', lt + Vector((0, .01, 0)), (H * WIDE * .17, H * .065, H * .03), tooth, fn=lambda v: setattr(v.co, 'y', v.co.y + .35 * v.co.x ** 2))
    blob('tongue', lt + Vector((0, .05, -.01)), (H * WIDE * .15, H * .12, H * .04), mat('#b2454d', rough=.35, sss=.2))

    # ---------------- eyes ----------------
    lx, lz = E['look']
    for s in (-1, 1):
        rim = head_point(face_dir(s * EYE_X, EYE_Z)); r = H * WIDE * EA * 1.25
        c = rim + Vector((0, r * .8, 0))
        blob('sclera', c, (r, r, r), mat('#efe9e1', rough=.2, sss=.15, coat=1.0), seg=48, ring=32)
        d = Vector((lx * .35 - s * .04, -1, lz * .3 - .08)).normalized(); R = look_rot(d)
        blob('iris', c + d * (r * .93), (r * .6, r * .06, r * .6), mat(P['iris'], rough=.3, emit=.15, coat=1.0), rot=R)
        blob('limbus', c + d * (r * .925), (r * .66, r * .055, r * .66), mat('#1c140e', rough=.4), rot=R)
        blob('pupil', c + d * (r * .955), (r * .26, r * .03, r * .26), mat('#050404', rough=.3), rot=R)
        blob('catchlight', c + d * r * 1.02 + R @ Vector((-r * .2, 0, r * .22)), (r * .09, r * .02, r * .09), mat('#ffffff', emit=6.0), rot=R)
        blob('catchlight2', c + d * r * 1.02 + R @ Vector((r * .18, 0, -r * .2)), (r * .04, r * .02, r * .04), mat('#ffffff', emit=3.0), rot=R)
        # lash line and lashes along the upper lid
        edge = [head_point(face_dir(*eye_edge(s, f, True)), .004) for f in (-1, -.6, -.2, .2, .6, .95)]
        strands('lashline', [edge], .0035, mat('#120c0a', rough=.6))
        ls = []
        for i in range(26):
            f = -.85 + 1.75 * i / 25; x, z = eye_edge(s, f, True); b = head_point(face_dir(x, z), .004)
            out = Vector((s * .25 * f, -1, .5)).normalized(); ls.append([b, b + out * .012, b + out * .02 + Vector((0, 0, .006))])
        strands('lashes', ls, .0012, mat('#120c0a', rough=.6))
        strands('lowerlid', [[head_point(face_dir(ex_, ez_), .002) for ex_, ez_ in (eye_edge(s, f, False) for f in (-.9, -.4, .1, .6, .95))]], .0018, mat('#b9837a', rough=.3))
        # eyebrows: individual hairs along an arc that moves with the expression
        bs = []
        for i in range(130):
            f = rnd.uniform(-1, 1); wi, wo = (1 - f) / 2, (1 + f) / 2
            x = s * (EYE_X + .03 + .17 * f - .025 * E['angry'] * wi)
            z = EYE_Z + .17 + P['arch'] * .06 * (1 - f * f) + .05 * E['raise_'] + .07 * E['worry'] * wi - .07 * E['angry'] * wi + .015 * E['angry'] * wo
            z += rnd.uniform(-1, 1) * .02 * P['brow_t'] * (1 - .5 * wo)
            ang = math.radians(25 + 40 * wi); L_ = rnd.uniform(.03, .05)
            dx, dz = s * math.cos(ang) * L_, math.sin(ang) * L_ * (1 if wi > .3 else .4)
            bs.append([head_point(face_dir(x, z), .012), head_point(face_dir(x + dx * .5, z + dz * .5), .02), head_point(face_dir(x + dx, z + dz * .6), .016)])
        strands('brow', bs, .0026 * P['brow_t'], mat(P['brow'], rough=.55))
        # nostrils
        blob('nostril', head_point(face_dir(s * .06, NOSE - .07), -.02), (H * .028, H * .026, H * .009), mat('#3a1a14', rough=.8))
        # glasses
        if P['glasses']:
            g = head_point(face_dir(s * EYE_X, EYE_Z - .02), .15); Rg = H * WIDE * .32; fm = mat(P['frame'], rough=.3, metal=.6 if P['glasses'] == 'round' else 0.0, coat=.5)
            if P['glasses'] == 'round':
                pts = [g + Vector((Rg * math.cos(a), 0, Rg * math.sin(a))) for a in [i * 2 * math.pi / 32 for i in range(32)]]; th = .0045
            else:
                pts = []
                for i in range(40):
                    a = i * 2 * math.pi / 40; cx, cz = math.cos(a), math.sin(a)
                    pts.append(g + Vector((Rg * 1.15 * math.copysign(abs(cx) ** .35, cx), 0, Rg * .78 * math.copysign(abs(cz) ** .35, cz))))
                th = .008
            strands('frame', [pts], th, fm, cyclic=True)
            blob('lens', g + Vector((0, .002, 0)), (Rg * (1.1 if P['glasses'] == 'rect' else .98), .002, Rg * (.75 if P['glasses'] == 'rect' else .98)),
                 mat('#ffffff', rough=0.0, trans=1.0), fn=(lambda v: (setattr(v.co, 'x', math.copysign(abs(v.co.x) ** .5, v.co.x)), setattr(v.co, 'z', math.copysign(abs(v.co.z) ** .5, v.co.z)))) if P['glasses'] == 'rect' else None)
            ex_ = Rg * (1.15 if P['glasses'] == 'rect' else 1)
            strands('temple', [[g + Vector((s * ex_, 0, .01)), head_point(face_dir(s * .9, EYE_Z + .02), .04), head_point(Vector((s * .97, .12, .02)).normalized(), .04)]], .004, fm)
    if P['glasses']:
        fm = mat(P['frame'], rough=.3, metal=.6 if P['glasses'] == 'round' else 0.0, coat=.5)
        strands('bridge', [[head_point(face_dir(-.14, EYE_Z + .02), .14), head_point(face_dir(0, EYE_Z + .07), .12), head_point(face_dir(.14, EYE_Z + .02), .14)]], .004, fm)

    # ---------------- mustache ----------------
    if P['stache']:
        ms = []
        for i in range(620):
            s = rnd.choice((-1, 1)); t = rnd.uniform(0, 1); x = s * (.01 + .3 * t)
            z = MOUTH + .025 * E['smile'] * t + .035 + .055 * (1 - t ** 1.5) * rnd.uniform(.4, 1)
            drop = .035 + .05 * t; b = head_point(face_dir(x, z), .02)
            j = rnd.uniform(-.012, .012)
            ms.append([b, head_point(face_dir(x + s * .03 + j, z - drop * .5), .03 + rnd.uniform(0, .01)), head_point(face_dir(x + s * .045 + 2 * j, z - drop * rnd.uniform(.8, 1.1)), .022)])
        strands('mustache', ms, .0019, mat(P['hair'], rough=.5), res=2)

    # ---------------- hair ----------------
    hl = P['hairline']
    def hairline(u):
        side = min(1.0, abs(u.x) / .9); return (hl - (hl - .05) * side ** 2) if u.y < 0 else -.15
    def vol(u): return .03 + .05 * clamp(u.z) ** 2
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=200, v_segments=150, radius=1); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.normalized().z < hairline(v.co.normalized()) or (abs(v.co.x) > .9 and -.35 < v.co.y < .3 and v.co.z < .3)], context='VERTS')
    hme = bpy.data.meshes.new('hair'); bm.to_mesh(hme); bm.free()
    for v in hme.vertices: v.co = head_point(v.co.normalized(), vol(v.co.normalized()))
    link('hair', hme, mat(P['hair'], rough=.38, coat=.2))
    def scalp_u(phi, el): return Vector((math.cos(el) * math.sin(phi), -math.cos(el) * math.cos(phi), math.sin(el)))
    def vol(u): return .03 + .05 * clamp(u.z) ** 2                  # more volume on top than at the sides
    PART = -.42                                                      # side part on the character's right
    hs = []
    for i in range(480):
        if P['hair_style'] == 'bun':                                 # pulled straight back toward the bun
            phi = rnd.uniform(-1.4, 1.4); el0 = rnd.uniform(-.1, 1.2); path = [(phi * (1 - .6 * k / 4), el0 + (1.45 - el0) * k / 4) for k in range(5)]
        else:                                                        # swept sideways away from the part, falling slightly down the side
            side = 1 if rnd.random() < .78 else -1; phi0 = PART + side * rnd.uniform(.0, .06); el0 = rnd.uniform(.25, 1.35)
            L_ = rnd.uniform(.5, 1.3) * (1.2 if side > 0 else .6)
            path = [(phi0 + side * L_ * k / 4, el0 - .18 * L_ * (k / 4) ** 1.6) for k in range(5)]
        pts = []
        for phi, el in path:
            u = scalp_u(phi, el)
            if u.z < hairline(u) + .01: break
            pts.append(head_point(u, vol(u) + .004 + .006 * rnd.random()))
        if len(pts) >= 3: hs.append(pts)
    # sculpted locks: far fewer, much fatter tapered clumps (matte, no shine) so the hair reads as solid shapes with grooves between them
    locks = []
    for i in range(46):
        if P['hair_style'] == 'bun':
            phi = -1.35 + 2.7 * i / 45 + rnd.uniform(-.03, .03); el0 = rnd.uniform(-.05, .5); path = [(phi * (1 - .6 * k / 4), el0 + (1.45 - el0) * k / 4) for k in range(5)]
        else:
            side = 1 if i % 4 else -1; phi0 = PART + side * (.05 + .06 * (i // 2 % 12)); el0 = rnd.uniform(.15, .9) if side > 0 else rnd.uniform(.2, .7)
            L_ = rnd.uniform(.55, .85) * (1.25 if side > 0 else .65)
            path = [(phi0 + side * L_ * k / 4, el0 + .14 * math.sin(math.pi * k / 4) - .2 * L_ * (k / 4) ** 1.6) for k in range(5)]
        pts = []
        for k, (phi, el) in enumerate(path):
            u = scalp_u(phi, el)
            if u.z < hairline(u) + .01: break
            pts.append((head_point(u, vol(u) + .012), .03 * (1 - .75 * (k / 4) ** 1.4)))
        if len(pts) >= 3: locks.append(pts)
    strands('hair_locks', locks, 1.0, mat(P['hair2'], rough=.55), res=6)
    if P['hair_style'] == 'bun':
        bc = head_point(Vector((0, .3, .95)).normalized(), .14)
        blob('bun', bc, (H * .25, H * .23, H * .19), mat(P['hair'], rough=.45, sheen=.4))
        strands('bun_wraps', [[bc + Vector((H * .255 * math.cos(a + k * .3), H * .235 * math.sin(a + k * .3), H * (.12 * math.sin(a * 2 + k) - .02))) for a in [j * math.pi / 8 for j in range(16)]] for k in range(9)],
                .003, mat(P['hair2'], rough=.4, sheen=.3), cyclic=True)
    if P['earrings']:
        for s in (-1, 1):
            e = head_point(Vector((s * .97, -.02, -.33)).normalized(), .04)
            strands('earring', [[e + Vector((0, H * .05 * math.cos(a), -H * .05 - H * .05 * math.sin(a))) for a in [j * math.pi / 8 for j in range(16)]]], .0035, mat('#e0b040', rough=.2, metal=1.0), cyclic=True)

    # ---------------- sweat ----------------
    glass = mat('#ffffff', rough=0.0, trans=1.0)
    for (x, z, k) in ((-.18, .36, .5), (.12, .42, .45), (.36, .3, .4), (-.48, .15, .45), (.3, -.22, .5), (-.05, .3, .35), (.52, .05, .4))[:E['sweat']]:
        p = head_point(face_dir(x, z), .02)
        def teardrop(v, k=k):
            if v.co.z > 0: f = 1 - v.co.z * .85; v.co.x *= f; v.co.y *= f
        blob('sweat', p, (H * .05 * k, H * .03 * k, H * .08 * k), glass, fn=teardrop)

    # ================= body =================
    CH = HC.z - H * TALL - P['neck']; b = P['body']
    TC = Vector((0, .12, CH - 1.12)); AX, AY, AZ = .7 * b, .3 * b ** .5, 1.0
    def rr(z): return (1 - min(1.0, abs((z - TC.z) / AZ)) ** 6) ** (1 / 6)
    def front_y(x, z):
        ax, ay = AX * rr(z), AY * rr(z); return TC.y - ay * math.sqrt(clamp(1 - (x / max(ax, 1e-3)) ** 2))
    def torso_shape(v):
        r_ = math.hypot(v.co.x, v.co.y); q = (1 - min(1.0, abs(v.co.z)) ** 6) ** (1 / 6)
        if r_ > 1e-6: v.co.x, v.co.y = v.co.x / r_ * q, v.co.y / r_ * q
    blob('neck', Vector((0, .05, CH - .02 + P['neck'] * .4)), (H * .4 * P['neckw'], H * .37 * P['neckw'], .2 + P['neck'] * .6), mat(P['skin'], rough=.5, sss=.15), ring=24, fn=lambda v: (setattr(v.co, 'x', v.co.x * (1 + .28 * max(0, -v.co.z))), setattr(v.co, 'y', v.co.y * (1 + .22 * max(0, -v.co.z)))))
    blob('torso', TC, (AX, AY, AZ), mat(P['jacket'], rough=.75, sheen=.5, bump=.03), fn=torso_shape, seg=64, ring=48)
    def hug(name, corners, m, off=.006, thick=.008, seg=(14, 18), bulge=0.0):
        """Panel lying on the torso front: corners are (x, z), the panel follows the torso surface."""
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=seg[0], y_segments=seg[1], size=1)
        A, B, C, D = [Vector((c[0], c[1])) for c in corners]
        for v in bm.verts:
            uu, vv = (v.co.x + 1) / 2, (v.co.y + 1) / 2; p = A.lerp(B, uu).lerp(D.lerp(C, uu), vv)
            v.co = Vector((p.x, front_y(p.x, p.y) - off - bulge * math.sin(math.pi * uu) * math.sin(math.pi * vv), p.y))
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return link(name, me, m)
    top = TC.z + AZ * .86
    shirt = mat(P['shirt'], rough=.6, sheen=.3, bump=.02)
    V = .1 if P['neckwear'] != 'none' else .14
    hug('shirt_front', [(-V - .03, top + .05), (V + .03, top + .05), (.05, top - .75), (-.05, top - .75)], shirt, off=.004)
    for s in (-1, 1):                                    # collar points
        hug('collar', [(s * .02, top + .1), (s * (V + .07), top + .13), (s * (V + .02), top - .03), (s * .04, top - .07)], shirt, off=.012, thick=.006, seg=(6, 6))
        hug('lapel', [(s * (V + .03), top + .08), (s * (V + .22), top + .02), (s * .2, top - .35), (s * .055, top - .8)], mat(P['lapel'], rough=.3 if P['neckwear'] == 'bow' else .7, sheen=.3), off=.012, thick=.012, bulge=.01)
    strands('collar_band', [[Vector((H * .43 * P['neckw'] * math.cos(a), .05 + H * .4 * P['neckw'] * math.sin(a), top + .1 + .03 * math.sin(a))) for a in [j * math.pi / 12 for j in range(24)]]], .022, shirt, cyclic=True)
    if P['neckwear'] == 'tie':
        tm = mat(P['tie'], rough=.4, sheen=.4, bump=.02)
        blob('tie_knot', Vector((0, front_y(0, top + .04) - .03, top + .04)), (.045, .03, .045), tm, fn=lambda v: setattr(v.co, 'x', v.co.x * (1 - .35 * (v.co.z < 0) * -v.co.z)))
        hug('tie', [(-.03, top + .01), (.03, top + .01), (.065, top - .7), (-.065, top - .7)], tm, off=.018, thick=.01, bulge=.008)
    elif P['neckwear'] == 'bow':
        bw = mat(P['tie'], rough=.35, sheen=.5)
        for s in (-1, 1):
            def wing(v, s=s):
                u = clamp((v.co.x + 1) / 2); h = (.35 + .65 * u ** .6) * (1 - .15 * math.exp(-((u - .6) / .12) ** 2))
                v.co.z *= h; v.co.x = s * (.02 + u * .12) / .14; v.co.y *= .5
            blob('bow', Vector((0, front_y(0, top + .04) - .035, top + .04)), (.14, .03, .06), bw, fn=wing)
        blob('bow_knot', Vector((0, front_y(0, top + .04) - .05, top + .04)), (.026, .02, .03), bw)
        for k in range(3):
            z = top - .15 - k * .17
            blob('stud', Vector((0, front_y(0, z) - .012, z)), (.014, .008, .014), mat('#0d0d0d', rough=.15, coat=1.0))
    for k in range(2 if P['neckwear'] != 'none' else 1):     # jacket buttons
        z = top - .82 - k * .2
        blob('button', Vector((0, front_y(0, z) - .02, z)), (.024, .01, .024), mat('#111111' if P['jacket'] != '#1b1b24' else '#c9a227', rough=.25, coat=1.0, metal=.0 if P['jacket'] != '#1b1b24' else 1.0))
    # arms and hands resting on the podium
    DZ = top - .95                                       # podium top
    sleeve = mat(P['jacket'], rough=.75, sheen=.5, bump=.03); skin = mat(P['skin'], rough=.5, sss=.15)
    for s in (-1, 1):
        sh = Vector((s * AX * .86, .12, top - .2)); el = Vector((s * (AX + .05), .0, top - .72)); wr = Vector((s * .3 * b + s * .05, -.5, DZ + .06))
        strands('sleeve', [[(sh, .12 * b ** .5), (sh.lerp(el, .5) + Vector((s * .02, 0, 0)), .105 * b ** .5), (el, .09 * b ** .5), (el.lerp(wr, .5), .08 * b ** .5), (wr, .068 * b ** .5)]], 1.0, sleeve, res=6)
        cuff = wr + (wr - el).normalized() * .02
        strands('cuff', [[(cuff, .058 * b ** .5), (cuff + (wr - el).normalized() * .03, .057 * b ** .5)]], 1.0, shirt, res=6)
        # hand: palm flat on the podium, fingers curled over the front edge a little
        yaw = math.atan2((wr - el).x, -(wr - el).y); Rz = Matrix.Rotation(-yaw, 3, 'Z'); hsz = H / .5 * (.95 + .15 * (b - 1))
        base = cuff + (wr - el).normalized() * .05
        blob('palm', base + Rz @ Vector((0, -.06, -.015)) * hsz, (.05 * hsz, .065 * hsz, .022 * hsz), skin, rot=Rz)
        fing = []
        for i, fx in enumerate((-.033, -.011, .011, .033)):
            L_ = (.075, .085, .08, .065)[i] * hsz; fx *= hsz; k0 = base + Rz @ Vector((fx, -.11 * hsz, -.012 * hsz))
            fing.append([(k0, .0135 * hsz), (k0 + Rz @ Vector((fx * .1, -L_ * .55, -.004)), .0125 * hsz), (k0 + Rz @ Vector((fx * .15, -L_, -.016)), .0105 * hsz)])
        tb = base + Rz @ Vector((-s * .045 * hsz, -.04 * hsz, -.01))
        fing.append([(tb, .015 * hsz), (tb + Rz @ Vector((-s * .03 * hsz, -.04 * hsz, -.008)), .013 * hsz), (tb + Rz @ Vector((-s * .03 * hsz, -.07 * hsz, -.016)), .011 * hsz)])
        strands('fingers', fing, 1.0, skin, res=4)
    if podium:
        pm = mat(P['podium'], rough=.35, coat=.6)
        box('podium_top', Vector((0, -.5, DZ - .03)), (1.5, .62, .06), mat('#16161c', rough=.2, coat=1.0))
        box('podium_body', Vector((0, -.45, DZ - .8)), (1.3, .5, 1.5), mat('#202028', rough=.4, coat=.3))
        box('podium_strip', Vector((0, -.705, DZ - .2)), (1.32, .02, .07), mat(P['podium'], rough=.3, emit=4.0))
        box('podium_strip2', Vector((0, -.705, DZ - 1.3)), (1.32, .02, .04), mat(P['podium'], rough=.3, emit=4.0))
        tx = bpy.data.curves.new('name', 'FONT'); tx.body = P['label']; tx.align_x = 'CENTER'; tx.size = .2; tx.extrude = .005
        to = link('name', tx, mat('#ffffff', rough=.4, emit=2.5), smooth=False, loc=(0, -.72, DZ - .55)); to.rotation_euler = (math.pi / 2, 0, 0)
    for o in set(bpy.data.objects) - before: o.location += Vector(at)
    return HC + Vector(at), CH

# ------------------------------------------------------------------ studio, camera, render
def studio(dark=True):
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .01, .016, 1) if dark else (.05, .05, .055, 1)
    def area(name, loc, tgt, power, size, col=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col
        o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area('key', (-3.5, -4.5, 4), (0, 0, 1.4), 1000, 5, (1, .94, .86))
    area('fill', (4, -5, 2.5), (0, 0, 1.3), 380, 6, (.9, .93, 1))
    area('rim', (0, 4, 4), (0, 0, 1.6), 700, 3, (1, .9, 1))
    if dark:                                              # set wall with light bars
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 3.5, 2)); wall = bpy.context.active_object; wall.scale = (30, 1, 12); wall.rotation_euler[0] = math.pi / 2
        wall.data.materials.append(mat('#191424', rough=.8))
        for i in range(-6, 7):
            box('lightbar', Vector((i * 1.3, 3.4, 2.4)), (.06, .05, 3.2), mat('#7b2fbf' if i % 2 else '#e8a317', emit=3.0))
    else:
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 3, 2)); wall = bpy.context.active_object; wall.scale = (30, 1, 12); wall.rotation_euler[0] = math.pi / 2
        wall.data.materials.append(mat('#6f7378', rough=.9))
def camera(loc, tgt, lens, res):
    sc = bpy.context.scene; cd = bpy.data.cameras.new('cam'); cd.lens = lens
    cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res[0], res[1], PCT
def render(path):
    sc = bpy.context.scene; sc.render.filepath = path; bpy.ops.render.render(write_still=True); print('rendered', path)
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear()

if MODE == 'lineup':
    fresh(); studio(True)
    pose = {'BIGRON': 'panic', 'DALE': 'worried', 'MAX': 'happy', 'PRIYA': 'smug'}
    for i, name in enumerate(('BIGRON', 'DALE', 'MAX', 'PRIYA')):
        build(CAST[name], EXPR[pose[name]], at=(-2.85 + 1.9 * i, 0, 0))
    camera((-.6, -9.5, 2.1), (0, 0, 1.15), 45, (1920, 1080)); render(OUT)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(OUT)[0] + '.blend')
elif MODE == 'sheet':
    name = ARGS[0] if ARGS else 'MAX'; tiles = []
    for ex in ('neutral', 'happy', 'panic', 'angry'):
        fresh(); studio(False); hc, ch = build(CAST[name], EXPR[ex], podium=False)
        camera((-.7, -3.6, hc.z + .25), (0, 0, hc.z - .12), 65, (1080, 1350)); p = os.path.splitext(OUT)[0] + '_' + ex + '.png'; render(p); tiles.append((ex, p))
    try:
        from PIL import Image, ImageDraw
        ims = [Image.open(p) for _, p in tiles]; w, h = ims[0].size; sheet = Image.new('RGB', (w * 2, h * 2))
        for k, im in enumerate(ims):
            sheet.paste(im, ((k % 2) * w, (k // 2) * h)); ImageDraw.Draw(sheet).text(((k % 2) * w + 20, (k // 2) * h + 16), tiles[k][0].upper(), fill=(255, 255, 255))
        sheet.save(OUT); print('sheet', OUT)
    except ImportError:
        print('PIL missing: tiles left as separate files')
else:
    name, ex = (ARGS + ['MAX', 'neutral'][len(ARGS):])[:2]
    fresh(); studio(False); hc, ch = build(CAST[name], EXPR[ex], podium=False)
    camera((-.7, -3.6, hc.z + .25), (0, 0, hc.z - .12), 65, (1080, 1350)); render(OUT)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(OUT)[0] + '.blend')
