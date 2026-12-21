"""Ink-style cast builder (shared by every LOCKED IN character). Rebuilds the reference character look (long carved face, heavy-lidded eyes, eye-bag creases,
long nose, round wire glasses, droopy lower lip, thin mustache, sweat drops, black hatching on the shadow side)
in Blender. Renders a 9:16 close-up bust.
Usage: python ink_cast.py <out.png> [percent] [study|lineup]
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/style.png'
PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
LIGHT = Vector((.5, -.7, .5)).normalized()        # key from the upper right: the near (camera-side) cheek falls into hatched shadow, like the reference

def rgb(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))

# ---------- materials: 3 hard bands + screen-space black hatching in the shadow bands ----------
_m = {}
def toon(hexc, shade=True, hatch=True, tone=False):
    key = (hexc, shade, hatch, tone)
    if key in _m: return _m[key]
    m = bpy.data.materials.new(hexc); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); out = N('ShaderNodeOutputMaterial'); L(em.outputs[0], out.inputs[0])
    base = N('ShaderNodeRGB'); base.outputs[0].default_value = (*rgb(hexc), 1)
    if tone:
        at = N('ShaderNodeAttribute'); at.attribute_name = 'tone'; tm = N('ShaderNodeMix'); tm.data_type = 'RGBA'; tm.blend_type = 'MULTIPLY'; tm.inputs[0].default_value = 1
        L(base.outputs[0], tm.inputs[6]); L(at.outputs['Color'], tm.inputs[7]); 
        basecol = tm.outputs[2]
    else:
        basecol = base.outputs[0]
    if not shade:
        L(basecol, em.inputs['Color']); _m[key] = m; return m
    geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = LIGHT
    L(geo.outputs['Normal'], dot.inputs[0])
    # band value: 1.0 lit, .74 mid, .52 shadow
    def thr(v, t):
        c = N('ShaderNodeMath'); c.operation = 'GREATER_THAN'; L(v, c.inputs[0]); c.inputs[1].default_value = t; return c.outputs[0]
    lit, mid = thr(dot.outputs['Value'], .3), thr(dot.outputs['Value'], -.1)
    a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L(lit, a.inputs[0]); a.inputs[1].default_value = 1.29; L(mid, a.inputs[2])   # lit*.26 + mid
    band = N('ShaderNodeMath'); band.operation = 'MULTIPLY_ADD'; L(a.outputs[0], band.inputs[0]); band.inputs[1].default_value = .28; band.inputs[2].default_value = .36
    col = N('ShaderNodeMix'); col.data_type = 'RGBA'; col.blend_type = 'MULTIPLY'; col.inputs[0].default_value = 1
    L(basecol, col.inputs[6]); L(band.outputs[0], col.inputs[7]); cur = col.outputs[2]
    if hatch:
        tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Window'], sep.inputs[0])
        sx = N('ShaderNodeMath'); sx.operation = 'MULTIPLY'; L(sep.outputs[0], sx.inputs[0]); sx.inputs[1].default_value = ASPECT   # square pixels: frame width / height
        # hand-drawn feel: strokes wobble a little, and get fatter as the shadow deepens
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 1; L(tc.outputs['Window'], nz.inputs['Vector'])
        wob = N('ShaderNodeMath'); wob.operation = 'MULTIPLY_ADD'; L(nz.outputs['Fac'], wob.inputs[0]); wob.inputs[1].default_value = .006; wob.inputs[2].default_value = -.003
        wid = N('ShaderNodeMath'); wid.operation = 'MULTIPLY_ADD'; L(dot.outputs['Value'], wid.inputs[0]); wid.inputs[1].default_value = -.35; wid.inputs[2].default_value = .27
        wid.use_clamp = True
        def stripes(sign, freq):
            s = N('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; L(sx.outputs[0], s.inputs[0]); s.inputs[1].default_value = sign; L(sep.outputs[1], s.inputs[2])
            s2 = N('ShaderNodeMath'); s2.operation = 'ADD'; L(s.outputs[0], s2.inputs[0]); L(wob.outputs[0], s2.inputs[1])
            f = N('ShaderNodeMath'); f.operation = 'MULTIPLY'; L(s2.outputs[0], f.inputs[0]); f.inputs[1].default_value = freq
            fr = N('ShaderNodeMath'); fr.operation = 'FRACT'; L(f.outputs[0], fr.inputs[0])
            ln = N('ShaderNodeMath'); ln.operation = 'LESS_THAN'; L(fr.outputs[0], ln.inputs[0]); L(wid.outputs[0], ln.inputs[1]); return ln.outputs[0]
        d1, d2 = stripes(1, 80), stripes(-1, 80)
        in_mid = N('ShaderNodeMath'); in_mid.operation = 'LESS_THAN'; L(lit, in_mid.inputs[0]); in_mid.inputs[1].default_value = .5      # not lit
        in_dark = N('ShaderNodeMath'); in_dark.operation = 'LESS_THAN'; L(mid, in_dark.inputs[0]); in_dark.inputs[1].default_value = .5   # darkest band
        h1 = N('ShaderNodeMath'); h1.operation = 'MULTIPLY'; L(d1, h1.inputs[0]); L(in_mid.outputs[0], h1.inputs[1])
        h2 = N('ShaderNodeMath'); h2.operation = 'MULTIPLY'; L(in_dark.outputs[0], h2.inputs[0]); h2.inputs[1].default_value = .8      # darkest band: near-solid ink shape
        hh = N('ShaderNodeMath'); hh.operation = 'MAXIMUM'; L(h1.outputs[0], hh.inputs[0]); L(h2.outputs[0], hh.inputs[1])
        ink = N('ShaderNodeMix'); ink.data_type = 'RGBA'; L(hh.outputs[0], ink.inputs[0]); L(cur, ink.inputs[6]); ink.inputs[7].default_value = (.02, .02, .02, 1)
        cur = ink.outputs[2]
    L(cur, em.inputs['Color']); _m[key] = m; return m

def outline_mat():
    m = bpy.data.materials.new('outline'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    g = N('ShaderNodeNewGeometry'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); mx = N('ShaderNodeMixShader'); o = N('ShaderNodeOutputMaterial')
    em.inputs['Color'].default_value = (0, 0, 0, 1)
    nt.links.new(g.outputs['Backfacing'], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m
BLACK = outline_mat(); INK = toon('#0a0a0a', False)
def outline(o, t=.018):
    n = len(o.data.materials)
    for _ in range(n): o.data.materials.append(BLACK)          # one outline slot per material, so every face's shell turns black
    md = o.modifiers.new('outline', 'SOLIDIFY'); md.thickness = t; md.offset = 1; md.use_flip_normals = True; md.material_offset = n

def prep(o, name, color, ol=True, t=.012, shade=True, hatch=True, smooth=True):
    o.name = name; bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(toon(color, shade, hatch))
    if smooth: bpy.ops.object.shade_smooth()
    if ol: outline(o, t)
    return o
def sphere(name, loc, s, color, **k):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=k.pop('seg', 40), ring_count=k.pop('ring', 24), radius=1, location=loc)
    o = bpy.context.active_object; o.scale = s; rot = k.pop('rot', None)
    if rot: o.rotation_euler = rot
    return prep(o, name, color, **k)
def curve(name, pts, r=.006, color='#0a0a0a'):
    cd = bpy.data.curves.new(name, 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = r; cd.bevel_resolution = 2
    sp = cd.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o); cd.materials.append(toon(color, False)); return o
def gauss(u, c, s): return math.exp(-((u - Vector(c).normalized()).length / s) ** 2)

def gx(u, c, sx, sy, sz):                       # anisotropic bump on the unit sphere
    return math.exp(-(((u.x - c[0]) / sx) ** 2 + ((u.y - c[1]) / sy) ** 2 + ((u.z - c[2]) / sz) ** 2))

# =====================================================================================
def gx4(u, c, sx, sy, sz):                      # flat-topped bump with steep sides (ears read as ears, not swelling)
    return math.exp(-((((u.x - c[0]) / sx) ** 2 + ((u.y - c[1]) / sy) ** 2 + ((u.z - c[2]) / sz) ** 2)) ** 2)


DEFAULT = dict(H=.5, WIDE=.58, TALL=1.56, EYE_A=.225, EYE_UP=.028, NOSE_TIP_Z=-.36, jowl=.02, nose=.19, chin=.07, lipsize=.14, jaw=.28,
               skin='#f0c79c', lip='#e8939b', iris='#8a6a3a', bags=.62, stubble=1.0, brow='#1f1612', brow_t=1.0, brow_tilt=.14, glasses=True, stache=True,
               frown=.012, hair='#2a1f1a', hair_style='slick', hairline=.5, drops=7, neck=0.0, jacket='#5d2d73', lapel='#2b1a33', shirt='#f4f1ea',
               neckwear='bow', tie='#d62839', tie2='#7a1020', earrings=False, body=1.0, pos=(0, 0, 0))
CAST = {
    'MAX':    dict(),                                            # host: purple tux, round glasses, handlebar mustache
    'BIGRON': dict(H=.56, WIDE=.7, TALL=1.42, EYE_A=.19, EYE_UP=.04, jowl=.09, nose=.24, chin=.1, jaw=.7, skin='#e9a98a', lip='#c97a74', iris='#4c7a45',
                   bags=.7, stubble=.7, brow='#9a9aa6', brow_t=1.3, brow_tilt=-.12, glasses=False, stache=False, frown=.03, hair='#bdbdc6', hairline=.66,
                   drops=5, jacket='#1b2a49', lapel='#14203a', shirt='#f4f4ee', neckwear='tie', tie='#d62839', tie2='#8a1020', body=1.3),
    'DALE':   dict(H=.46, WIDE=.52, TALL=1.72, EYE_A=.21, NOSE_TIP_Z=-.4, nose=.22, chin=.05, jaw=.35, skin='#f1c7a0', lip='#d99a8f', iris='#5b7fa0', bags=.45,
                   stubble=0.0, brow='#2f2118', brow_tilt=-.2, stache=False, frown=.0, hair='#2f2118', hairline=.42, drops=6, neck=.18, jacket='#c9952a',
                   lapel='#a87a1c', shirt='#fbfbf5', neckwear='tie', tie='#1f6f78', tie2='#134a50', body=.85),
    'PRIYA':  dict(H=.48, WIDE=.58, TALL=1.46, EYE_A=.23, EYE_UP=.07, nose=.15, chin=.04, lipsize=.12, jaw=.3, jowl=0.0, skin='#b9744a', lip='#9c4a4a',
                   iris='#3a2412', bags=.35, stubble=0.0, brow='#16100e', brow_t=1.2, brow_tilt=.05, glasses=False, stache=False, frown=.0, hair='#16100e',
                   hair_style='bun', hairline=.55, drops=4, jacket='#1d1d27', lapel='#1f9fa8', shirt='#1f9fa8', neckwear='none', earrings=True, body=.92),
}

def build(P):
    global H, WIDE, TALL, DEEP, HC, EYE_X, EYE_Z, NOSE_TIP_Z, MOUTH_Z, LIP_Z, CHIN_Z, EYE_A, EYE_UP, EYE_LO, SKIN, CH, BODY0
    P = {**DEFAULT, **P}
    # =====================================================================================
    #  HEAD: one continuous mesh. Ears, cheekbones, lids, eye bags, nose and lips are all
    #  sculpted into the same surface; the eyes are real openings with eyeballs behind them.
    # =====================================================================================
    H, WIDE, TALL, DEEP = P['H'], P['WIDE'], P['TALL'], .92
    HC = Vector((0, 0, 1.6))
    # proportions (front-view height on the unit head, top of skull = 1, chin = -1)
    EYE_X, EYE_Z = .34, .06          # eyes sit just above the middle of the head
    NOSE_TIP_Z = P['NOSE_TIP_Z']                # long nose
    MOUTH_Z = -.56                   # mouth line
    LIP_Z = -.63                     # droopy lower lip
    CHIN_Z = -.84
    EYE_A, EYE_UP, EYE_LO = P['EYE_A'], P['EYE_UP'], .058     # almond opening: half-width, upper and lower height (small upper = heavy lid)

    def disp(u):
        d = 0.0
        for s in (-1, 1):
            ex = s * EYE_X
            d -= .10 * gx(u, (ex, -.92, EYE_Z), .2, .5, .14)                       # socket
            d += .07 * gx(u, (ex, -.92, EYE_Z + .085), .2, .5, .05)                 # heavy upper lid mass over the eye
            d += .05 * gx(u, (s * (EYE_X - .02), -.92, EYE_Z + .27), .2, .5, .07)  # brow ridge
            d += .055 * gx(u, (ex + s * .01, -.92, EYE_Z - .1), .17, .5, .045)     # lower lid / first bag
            d += .035 * gx(u, (ex + s * .02, -.9, EYE_Z - .19), .19, .5, .05)      # second bag
            d += .02 * gx(u, (s * .58, -.76, -.08), .18, .5, .16)                    # cheekbone, blended into the face
            d -= .03 * gx(u, (s * .5, -.78, -.4), .18, .5, .2)                     # hollow under the cheekbone
            d += .045 * gx(u, (s * .12, -.97, NOSE_TIP_Z - .02), .06, .5, .06)     # nostril wing
            d -= .03 * gx(u, (s * .2, -.95, MOUTH_Z + .1), .05, .5, .2)            # smile-line groove
            d += P['jowl'] * gx(u, (s * .3, -.88, CHIN_Z + .2), .15, .5, .15)            # jowl
            d += .3 * gx4(u, (s * .99, .1, -.06), .1, .12, .19)                  # ear, grown out of the skull
            d -= .05 * gx(u, (s * .99, .0, -.02), .05, .12, .14)                   # ear bowl
        # nose: one ridge from the brow down to a heavy tip
        d += P['nose'] * .53 * gx(u, (0, -1, (EYE_Z + .2 + NOSE_TIP_Z) / 2), .05, .5, .3)
        d += P['nose'] * gx(u, (0, -1, NOSE_TIP_Z), .08, .5, .075)
        d -= .03 * gx(u, (0, -.98, EYE_Z + .2), .05, .5, .05)                     # frown dent between the brows
        d += .035 * gx(u, (0, -.98, MOUTH_Z + .07), .2, .5, .06)                  # upper lip (under the mustache)
        d += P['lipsize'] * gx(u, (0, -.97, LIP_Z - .01), .26, .5, .075)                         # droopy lower lip
        d -= .03 * gx(u, (0, -.96, LIP_Z - .08), .18, .5, .035)                   # fold under the lip
        d += P['chin'] * gx(u, (0, -.85, CHIN_Z), .42, .5, .12)                         # strong, broad chin
        for s in (-1, 1): d += .07 * gx(u, (s * .66, -.5, -.66), .16, .5, .12)  # angle of the jaw
        return d
    def head_point(u, out=0.0):
        p = u * (1 + disp(u) + out)
        t_ = max(0.0, min(1.0, (-.3 - u.z) / .6)); jaw = 1 + P['jaw'] * t_ * t_       # cancel the sphere's taper: square, broad jaw             # jaw tapers to a narrower chin
        jaw *= 1 + .14 * max(0.0, min(1.0, (u.z + .05) / .5))                    # wide temples: no egg-shaped skull
        z = p.z if p.z < .25 else .25 + (p.z - .25) * .72                       # flatter, shorter skull dome
        return HC + Vector((p.x * H * WIDE * jaw, p.y * H * DEEP, z * H * TALL))
    def face_dir(x, z):
        y = -math.sqrt(max(.02, 1 - x * x - z * z)); return Vector((x, y, z)).normalized()
    def eye_edge(s, f, upper):         # point on the almond rim, f in -1..1 from inner to outer corner (front-view coords)
        t = 1 - f * f; z = EYE_Z - .02 * f + (EYE_UP * t ** .7 if upper else -EYE_LO * t)
        return s * (EYE_X + EYE_A * f), z
    def in_eye(u, s):
        if u.y > -.3: return False
        dx = (u.x - s * EYE_X) / EYE_A
        if abs(dx) >= 1: return False
        t = 1 - dx * dx; dz = u.z - EYE_Z + .02 * dx * s * s                        # outer corners droop a little
        return -EYE_LO * t < dz < EYE_UP * t ** .7
    def in_lip(u): return u.y < -.5 and ((u.x / .27) ** 2 + ((u.z - LIP_Z + .01) / .085) ** 2) < 1

    bpy.ops.mesh.primitive_uv_sphere_add(segments=220, ring_count=170, radius=1, location=(0, 0, 0)); head = bpy.context.active_object
    me = head.data; dirs = [v.co.normalized() for v in me.vertices]
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i, u in enumerate(dirs) if in_eye(u, -1) or in_eye(u, 1)], context='VERTS')   # eye openings
    for v in bm.verts:                  # snap the jagged cut onto the smooth almond so the lid edge is clean
        if not v.is_boundary: continue
        u = v.co.normalized(); s_ = 1 if u.x > 0 else -1
        f = max(-1.0, min(1.0, (u.x - s_ * EYE_X) / (s_ * EYE_A)))
        up = u.z > EYE_Z - .02 * f
        x, z = eye_edge(s_, f, up); y = -math.sqrt(max(.02, 1 - x * x - z * z)); v.co = Vector((x, y, z)).normalized()
    bm.to_mesh(me); bm.free()
    SKIN = P['skin']
    tone = me.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        u = v.co.normalized(); v.co = head_point(u)
        k = 1.0
        for s in (-1, 1):
            g_ = gx(u, (s * EYE_X + s * .02, -.92, EYE_Z - .1), .23, .5, .085); k *= 1 - P['bags'] * max(0.0, min(1.0, (g_ - .3) / .06))   # eye bag: flat, hard-edged cel shape
            k -= .12 * gx(u, (s * EYE_X, -.92, EYE_Z + .1), .18, .5, .035)            # lid crease
        k -= .1 * gx(u, (0, -.97, NOSE_TIP_Z - .08), .14, .5, .04)                    # under the nose
        k -= .25 * P['stubble'] * gx(u, (0, -.9, CHIN_Z + .1), .15, .5, .09)                         # stubble goatee, painted into the skin
        k -= .2 * P['stubble'] * gx(u, (0, -.9, CHIN_Z - .05), .3, .5, .12)                          # five-o'clock shadow on the chin
        c_ = (k, k * (.92 + .08 * k), k * (.9 + .1 * k))
        e = (u.x / .27) ** 2 + ((u.z - LIP_Z + .01) / .085) ** 2                         # lip painted with a soft edge (no jagged face boundary)
        m = 0.0 if u.y > -.5 else max(0.0, min(1.0, (1.15 - e) / .3))
        lip = tuple(a / b for a, b in zip(rgb(P['lip']), rgb(SKIN)))
        tone.data[v.index].color = tuple(c_[i] * (1 - m) + lip[i] * m for i in range(3)) + (1,)
    me.materials.append(toon(SKIN, tone=True)); me.materials.append(toon('#e8939b'))
    for p in me.polygons:
        if in_lip(Vector(sum((me.vertices[i].co - HC for i in p.vertices), Vector()) / len(p.vertices)).normalized()): p.material_index = 1
    head.name = 'head'; bpy.context.view_layer.objects.active = head; bpy.ops.object.shade_smooth(); outline(head, .02)
    # the in_lip test used positions, so redo it with directions for accuracy
    for p in me.polygons:
        c = Vector(sum((me.vertices[i].co - HC for i in p.vertices), Vector()) / len(p.vertices))
        u = Vector((c.x / (H * WIDE), c.y / (H * DEEP), c.z / (H * TALL))).normalized()
        p.material_index = 0

    # ---- eyes: eyeball in the socket, iris and pupil on its front, a glint. The lid edge is the rim of the opening ----
    for s in (-1, 1):
        rim = head_point(face_dir(s * EYE_X, EYE_Z)); r = H * WIDE * EYE_A * 1.25
        c = rim + Vector((0, r * .78, 0))
        sphere('eyeball', c, (r, r, r), '#efe8dc', ol=False, shade=False)
        fr = c + Vector((0, -r * .93, -r * .16))
        sphere('iris', fr, (r * .7, r * .14, r * .7), P['iris'], ol=False, shade=False)
        sphere('iris_rim', fr + Vector((0, r * .01, 0)), (r * .76, r * .13, r * .76), '#3a2814', ol=False, shade=False)
        sphere('pupil', fr + Vector((0, -r * .05, 0)), (r * .3, r * .1, r * .3), '#140d08', ol=False, shade=False)
        sphere('glint', fr + Vector((-r * .18, -r * .1, r * .18)), (r * .08, r * .05, r * .08), '#ffffff', ol=False, shade=False)
        # ink lines that follow the sculpted folds
        for k, (dz, w, rr) in enumerate(((-.08, .95, .006), (-.125, 1.0, .005), (-.17, .85, .004))):
            curve('bag', [head_point(face_dir(s * EYE_X + s * EYE_A * w * f, EYE_Z + dz - .025 * (1 - f * f)), .012) for f in (-.9, -.45, 0, .45, .9)], rr)
        curve('lash', [head_point(face_dir(*eye_edge(s, f, True)), .006) for f in (-1, -.6, -.2, .2, .6, .95)] + [head_point(face_dir(s * (EYE_X + EYE_A * 1.12), EYE_Z - .03), .006)], .01)
        curve('lowerlid', [head_point(face_dir(ex_, EYE_Z + (ez_ - EYE_Z) * .85), .006) for ex_, ez_ in (eye_edge(s, f, False) for f in (-.9, -.5, 0, .5, .9))], .004)
        curve('lidcrease', [head_point(face_dir(s * EYE_X + s * EYE_A * 1.05 * f, EYE_Z + .1 + .02 * (1 - f * f)), .012) for f in (-1, -.4, .4, 1)], .004)
        bp = head_point(face_dir(s * (EYE_X + .02), EYE_Z + .165), .02)
        sphere('brow', bp, (H * WIDE * .3, H * .04 * P['brow_t'], H * .055 * P['brow_t']), P['brow'], ol=False, shade=False, rot=(0, s * P['brow_tilt'], s * .25))
        curve('fold', [head_point(face_dir(s * x, z), .012) for x, z in ((.25, NOSE_TIP_Z - .06), (.29, NOSE_TIP_Z - .12), (.32, MOUTH_Z + .06))], .004)
        curve('ear_inner', [head_point(Vector((s * .99, y, z)).normalized(), .03) for y, z in ((-.05, .1), (-.1, 0), (-.05, -.15))], .005)
        # round wire glasses sitting on the nose
        g = head_point(face_dir(s * EYE_X, EYE_Z - .02), .15); R = H * WIDE * .33
        if P['glasses']:
          bpy.ops.mesh.primitive_torus_add(location=g, major_radius=R, minor_radius=H * .022, major_segments=64)
          rim_o = bpy.context.active_object; rim_o.rotation_euler[0] = math.pi / 2; prep(rim_o, 'rim', '#111111', ol=False, shade=False)
          curve('temple', [g + Vector((s * R, 0, 0)), head_point(face_dir(s * .88, EYE_Z + .02), .03), head_point(Vector((s * .97, .1, .02)).normalized(), .03)], .007, '#111111')
        # mustache: thin, drooping at the ends
        if P['stache']: curve('stache', [head_point(face_dir(s * x, z), .03) for x, z in ((.0, MOUTH_Z + .075), (.1, MOUTH_Z + .072), (.2, MOUTH_Z + .05), (.3, MOUTH_Z + .01), (.37, MOUTH_Z - .04), (.39, MOUTH_Z - .075))], .016, '#1f1612')
        if P['stache']: curve('stache2', [head_point(face_dir(s * x, z), .035) for x, z in ((.02, MOUTH_Z + .055), (.12, MOUTH_Z + .052), (.22, MOUTH_Z + .03), (.3, MOUTH_Z - .005))], .011, '#1f1612')
    if P['glasses']: curve('bridge', [head_point(face_dir(-.15, EYE_Z + .03), .14), head_point(face_dir(0, EYE_Z + .09), .13), head_point(face_dir(.15, EYE_Z + .03), .14)], .007, '#111111')
    curve('mouth', [head_point(face_dir(x, MOUTH_Z - P['frown'] * (abs(x) / .2) ** 2), .015) for x in (-.2, -.1, 0, .1, .2)], .006)
    # nose: ink line down the lit side of the bridge, nostril and wing curves
    curve_unused = ([head_point(face_dir(-.075, EYE_Z - .13), .02), head_point(face_dir(-.075, EYE_Z - .1), .02), head_point(face_dir(-.09, NOSE_TIP_Z + .1), .02), head_point(face_dir(-.13, NOSE_TIP_Z), .03)], .006)
    for s_ in (-1, 1):
        curve('nostril', [head_point(face_dir(s_ * x, z), .02) for x, z in ((.1, NOSE_TIP_Z + .035), (.15, NOSE_TIP_Z), (.145, NOSE_TIP_Z - .045), (.1, NOSE_TIP_Z - .07))], .005)
        curve('nosehole', [head_point(face_dir(s_ * .065, NOSE_TIP_Z - .07), .02), head_point(face_dir(s_ * .035, NOSE_TIP_Z - .078), .02)], .006)
    curve('lipline', [head_point(face_dir(x, LIP_Z - .01 - .082 * math.sqrt(max(0, 1 - (x / .28) ** 2))), .015) for x in (-.23, -.13, 0, .13, .23)], .005)
    curve('cleft', [head_point(face_dir(0, CHIN_Z + .03), .012), head_point(face_dir(0, CHIN_Z - .07), .012)], .005)
    # stubble goatee: stippled ink dots on the skin, one mesh
    import random; random.seed(7)
    sbm = bmesh.new()
    for _ in range(int(1400 * P['stubble'])):
        x = random.uniform(-.34, .34); z = random.uniform(CHIN_Z - .16, MOUTH_Z + .04)
        on_chin = z < LIP_Z - .1 and abs(x) < .26 * (1 - max(0, (CHIN_Z - .06 - z) / .1) * .6)
        around_mouth = abs(x) > .27 and abs(x) < .34 and z < MOUTH_Z + .02 and z > LIP_Z - .14
        if not (on_chin or around_mouth) or random.random() < .25: continue
        p = head_point(face_dir(x, z), .008); r = H * random.uniform(.004, .007)
        bmesh.ops.create_icosphere(sbm, subdivisions=1, radius=r, matrix=__import__('mathutils').Matrix.Translation(p))
    if P['stubble'] > 0:
        sme = bpy.data.meshes.new('stubble'); sbm.to_mesh(sme); st = bpy.data.objects.new('stubble', sme); sc.collection.objects.link(st)
        bpy.ops.object.select_all(action='DESELECT'); st.select_set(True); bpy.context.view_layer.objects.active = st; prep(st, 'stubble', '#1f1612', ol=False, shade=False)
    sbm.free()
    # hair: short, dark, slicked, with a hairline
    bpy.ops.mesh.primitive_uv_sphere_add(segments=320, ring_count=240, radius=1, location=(0, 0, 0)); hair = bpy.context.active_object
    def hairline(u):   # front hairline high on the forehead, dropping to sideburns in front of the ears
        side = min(1.0, abs(u.x) / .9); return (P['hairline'] - (P['hairline'] - .05) * side ** 2) if u.y < 0 else -.1
    bm = bmesh.new(); bm.from_mesh(hair.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.normalized().z < hairline(v.co.normalized()) or (abs(v.co.x) > .93 and -.3 < v.co.y < .35 and v.co.z < .25)], context='VERTS')
    for v in bm.verts:                          # snap the cut edge onto the smooth hairline curve (no grid staircase)
        if v.is_boundary:
            u = v.co.normalized(); z = hairline(u); xy = Vector((u.x, u.y))
            if xy.length > 1e-4 and abs(u.x) < .93: xy = xy.normalized() * math.sqrt(max(0, 1 - z * z)); v.co = Vector((xy.x, xy.y, z))
    bm.to_mesh(hair.data); bm.free()
    for v in hair.data.vertices: u = v.co.normalized(); v.co = head_point(u, .03)
    prep(hair, 'hair', P['hair'], t=.012)
    # side part and comb strokes, so the hair reads as slicked hair, not a helmet
    def scalp(x0, t, out=.05):
        a = .35 + t * 1.25                                   # angle from the front hairline over the top toward the back
        return head_point(Vector((x0 * (1 - .25 * t), -math.cos(a), math.sin(a) * .95)).normalized(), out)
    if P['hair_style'] != 'bun': curve('part', [scalp(-.3, t, .052) for t in (.2, .35, .5, .7, .9)], .006, '#0a0a0a')
    for x0, t0, t1 in ((-.42, .05, .7), (-.55, .1, .6), (-.66, .15, .55), (-.14, .02, .8), (.02, .0, .75), (.18, .03, .7), (.34, .06, .65), (.5, .1, .6), (.64, .15, .5)):
        if P['hair_style'] == 'bun': x0 *= .8; t0 = .22
        t0 = max(t0, .24); curve('strand', [scalp(x0, t0 + (t1 - t0) * k / 4, .05) for k in range(5)], .0035, '#0a0a0a')
    # sweat drops on forehead and cheek
    for (x, z, k) in ((-.18, .36, .55), (.12, .4, .5), (.36, .3, .45), (-.48, .15, .5), (.3, -.22, .55), (-.05, .3, .4), (.52, .05, .45))[:P['drops']]:
        p = head_point(face_dir(x, z), .07)
        dme = bpy.data.meshes.new('drop'); dbm = bmesh.new(); bmesh.ops.create_uvsphere(dbm, u_segments=24, v_segments=16, radius=1)
        for v in dbm.verts:
            v.co = Vector((v.co.x * H * .06 * k, v.co.y * H * .04 * k, v.co.z * H * .09 * k))
            if v.co.z > 0: f = 1 - v.co.z / (H * .09 * k) * .85; v.co.x *= f; v.co.y *= f
        dbm.to_mesh(dme); dbm.free(); dr = bpy.data.objects.new('drop', dme); sc.collection.objects.link(dr); dr.location = p
        bpy.ops.object.select_all(action='DESELECT'); dr.select_set(True); prep(dr, 'drop', '#a9dcef', t=.007, shade=False)
        sphere('glint', p + Vector((-H * .015 * k, -H * .04, -H * .01)), (H * .016 * k, H * .01, H * .024 * k), '#ffffff', ol=False, shade=False)

    # =====================================================================================
    #  TUXEDO: wing collar, a real butterfly bow tie, pleated bib with three studs, peaked satin lapels
    # =====================================================================================
    def panel(name, corners, color, thick=.012, bulge=0.0, seg=(10, 10), ol=True, t=.008):
        """Bilinear sheet between 4 corners (a,b,c,d going round), thickened, optionally bulged forward."""
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=seg[0], y_subdivisions=seg[1], size=2); o = bpy.context.active_object
        A, B, C, D = [Vector(c) for c in corners]
        for v in o.data.vertices:
            uu, vv = (v.co.x + 1) / 2, (v.co.y + 1) / 2
            p = A.lerp(B, uu).lerp(D.lerp(C, uu), vv); p.y -= bulge * math.sin(math.pi * uu) * math.sin(math.pi * vv); v.co = p
        o.data.update(); prep(o, name, color, ol=False, smooth=True)
        so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = thick; so.offset = 0
        if ol: outline(o, t)
        return o
    CH = HC.z - H * TALL * 1.0 - P['neck']           # just under the chin
    sphere('neck', Vector((0, .08, CH - .05 + P['neck'] / 2)), (.16 * H / .5, .15, .22 + P['neck'] / 2), SKIN, t=.01)
    BODY0 = set(bpy.data.objects)
    tme = bpy.data.meshes.new('torso'); tbm = bmesh.new(); bmesh.ops.create_uvsphere(tbm, u_segments=48, v_segments=32, radius=1)
    for v in tbm.verts:                                          # boxy superellipsoid: square shoulders instead of an egg
        z = v.co.z; r = math.hypot(v.co.x, v.co.y)
        rr = (1 - min(1.0, abs(z)) ** 3.5) ** (1 / 3.5)
        if r > 1e-6: v.co.x, v.co.y = v.co.x / r * rr, v.co.y / r * rr
        v.co = Vector((v.co.x * .74, v.co.y * .4, z * 1.0))
    tbm.to_mesh(tme); tbm.free(); to = bpy.data.objects.new('torso', tme); sc.collection.objects.link(to); to.location = (0, .15, CH - .98)
    bpy.ops.object.select_all(action='DESELECT'); to.select_set(True); prep(to, 'torso', P['jacket'], t=.014)
    # shirt bib with pleats and studs
    panel('bib', [(-.17, -.24, CH - .02), (.17, -.24, CH - .02), (.2, -.33, CH - .75), (-.2, -.33, CH - .75)], P['shirt'], bulge=.03)
    for x in ((-.15, -.11, -.07, .07, .11, .15) if P['neckwear'] == 'bow' else ()):
        pts = []
        for vv in (.08, .3, .55, .8, .97):                       # follow the bib surface (same mapping as panel())
            uu = (x + .17 + .03 * vv) / (.34 + .06 * vv)
            pts.append(Vector((x * (1 + .15 * vv), -.24 - .09 * vv - .03 * math.sin(math.pi * uu) * math.sin(math.pi * vv) - .008, CH - .02 - .73 * vv)))
        curve('pleat', pts, .0035)
    if P['neckwear'] == 'bow': panel('placket', [(-.03, -.255, CH - .08), (.03, -.255, CH - .08), (.03, -.345, CH - .75), (-.03, -.345, CH - .75)], '#f4f1ea', thick=.006, t=.005)
    for k in range(3 if P['neckwear'] == 'bow' else 0):
        z = CH - .22 - k * .17; y = -.262 - (k + 1) * .025
        sphere('stud', Vector((0, y - .012, z)), (.017, .01, .017), '#111111', t=.004, shade=False)
        sphere('stud_glint', Vector((-.005, y - .024, z + .005)), (.004, .002, .004), '#cfcfcf', ol=False, shade=False)
    # wing collar: two small pointed tips folded down beside the knot
    for s in (-1, 1):
        panel('collar', [(s * .02, -.2, CH + .07), (s * .13, -.16, CH + .08), (s * .1, -.23, CH - .02), (s * .035, -.25, CH - .035)], P['shirt'], thick=.006, t=.005)
    # bow tie: two flared wings pinched at a wrapped knot, with folds
    def bow_wing(s):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=18, y_subdivisions=12, size=2); o = bpy.context.active_object
        L_, Hh = .13, .055
        for v in o.data.vertices:
            u = (v.co.x + 1) / 2; w = v.co.y                         # u: 0 at the knot, 1 at the tip; w: -1..1 across
            h = Hh * (.38 + .62 * u ** .6) * (1 - .18 * math.exp(-((u - .6) / .12) ** 2))   # flare + pinch in the middle of the wing
            h *= 1 - .12 * (u > .9) * (1 - abs(w))                   # slight notch at the outer edge
            x = s * (.025 + u * L_); z = w * h
            y = -.27 - .015 * math.cos(w * math.pi / 2) * math.sin(u * math.pi) - .01 * (1 - u)   # puffs forward, cupped
            v.co = Vector((x, y, CH + .015 + z))
        o.data.update(); prep(o, 'bow', '#141414', ol=False)
        so = o.modifiers.new('thick', 'SOLIDIFY'); so.thickness = .012; so.offset = 0; outline(o, .007)
        for wz in (-.4, .35):                                        # fabric folds running from the knot
            curve('bowfold', [Vector((s * .03, -.29, CH + .015 + wz * .02)), Vector((s * .09, -.295, CH + .015 + wz * .045)), Vector((s * .14, -.285, CH + .015 + wz * .05))], .003, '#3a3a3a')
    if P['neckwear'] == 'bow':
        for s in (-1, 1): bow_wing(s)
        sphere('knot', Vector((0, -.29, CH + .015)), (.028, .018, .03), '#1d1d1d', t=.006)
    elif P['neckwear'] == 'tie':                                     # four-in-hand necktie: knot plus a blade that widens downward
        panel('tie_knot', [(-.032, -.265, CH + .02), (.032, -.265, CH + .02), (.022, -.275, CH - .045), (-.022, -.275, CH - .045)], P['tie'], thick=.014, t=.006)
        panel('tie_blade', [(-.022, -.272, CH - .045), (.022, -.272, CH - .045), (.055, -.31, CH - .55), (-.055, -.31, CH - .55)], P['tie'], thick=.01, bulge=.01, t=.006)
        curve('tie_tip', [Vector((-.055, -.322, CH - .55)), Vector((0, -.326, CH - .6)), Vector((.055, -.322, CH - .55))], .004)
        for k in range(3): curve('tie_stripe', [Vector((-.03 - k * .006, -.29 - k * .008, CH - .14 - k * .13)), Vector((.03 + k * .006, -.29 - k * .008, CH - .2 - k * .13))], .006, P['tie2'])
    # peaked satin lapels over the jacket front
    for s in (-1, 1):
        panel('lapel', [(s * .19, -.25, CH + .02), (s * .36, -.22, CH + .03), (s * .3, -.28, CH - .2), (s * .21, -.34, CH - .78)], P['lapel'], bulge=.015)
        panel('jacket_front', [(s * .3, -.22, CH - .05), (s * .62, -.05, CH - .02), (s * .66, -.1, CH - 1.5), (s * .22, -.36, CH - 1.5)], P['jacket'], bulge=.04)
    # extras
    if P['hair_style'] == 'bun':                                     # top-knot bun with a wrap line
        bc = head_point(Vector((0, .35, .94)).normalized(), .12); sphere('bun', bc, (H * .26, H * .24, H * .2), P['hair'], t=.01)
        curve('bun_wrap', [bc + Vector((H * .24 * math.cos(a), H * .22 * math.sin(a), -H * .1)) for a in [i * math.pi / 6 for i in range(13)]], .004)
    if P['earrings']:
        for s in (-1, 1): sphere('earring', head_point(Vector((s * .99, .05, -.3)).normalized(), .1), (H * .035,) * 3, '#e0b23a', t=.004)
    # widen the body for heavier characters (everything built after the neck)
    for o in [o for o in bpy.data.objects if o not in BODY0]:
        if o.type in ('MESH', 'CURVE') and P['body'] != 1:
            from mathutils import Matrix
            o.data.transform(Matrix.Scale(P['body'], 4, (1, 0, 0)))
            o.location.x *= P['body']

def place(P, built_from):
    """Move everything one build() made to the character's spot."""
    for o in [o for o in bpy.data.objects if o not in built_from]:
        o.location += Vector(P.get('pos', (0, 0, 0)))

MODE = sys.argv[3] if len(sys.argv) > 3 else 'study'
ASPECT = 9 / 16 if MODE == 'study' else 16 / 9
if MODE == 'study':
    build(CAST['MAX'])
    cam_loc, cam_tgt, fov, res = (-.9, -3.85, 2.05), (0, 0, 1.35), 30, (1080, 1920)
else:                                                            # lineup: the whole cast, left to right
    for i, name in enumerate(('BIGRON', 'DALE', 'MAX', 'PRIYA')):
        n0 = set(bpy.data.objects); P = {**CAST[name], 'pos': (-2.7 + 1.8 * i, 0, 0)}; build(P); place(P, n0)
    cam_loc, cam_tgt, fov, res = (-.9, -9.2, 2.3), (0, 0, 1.3), 25, (1920, 1080)

# ---------- background, camera, render ----------
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 4, 1)); bg = bpy.context.active_object; bg.rotation_euler[0] = math.pi / 2
prep(bg, 'wall', '#aeb8b6', ol=False, shade=False, smooth=False)
cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(fov)
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); cam.location = cam_loc
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tgt.location = cam_tgt
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'; sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = res[0], res[1], PCT
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(OUT)[0] + '.blend'); print('done', OUT)
