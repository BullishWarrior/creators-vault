"""Style study: rebuilds the reference character look (long carved face, heavy-lidded eyes, eye-bag creases,
long nose, round wire glasses, droopy lower lip, thin mustache, sweat drops, black hatching on the shadow side)
in Blender. Renders a 9:16 close-up bust.
Usage: python style_study.py <out.png> [percent]
"""
import bpy, bmesh, math, sys, os
from mathutils import Vector

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/style.png'
PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
LIGHT = Vector((-.75, -.55, .45)).normalized()      # key from the upper left: the right half of the face falls into shadow

def rgb(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))

# ---------- materials: 3 hard bands + screen-space black hatching in the shadow bands ----------
_m = {}
def toon(hexc, shade=True, hatch=True):
    key = (hexc, shade, hatch)
    if key in _m: return _m[key]
    m = bpy.data.materials.new(hexc); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); out = N('ShaderNodeOutputMaterial'); L(em.outputs[0], out.inputs[0])
    base = N('ShaderNodeRGB'); base.outputs[0].default_value = (*rgb(hexc), 1)
    if not shade:
        L(base.outputs[0], em.inputs['Color']); _m[key] = m; return m
    geo = N('ShaderNodeNewGeometry'); dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = LIGHT
    L(geo.outputs['Normal'], dot.inputs[0])
    # band value: 1.0 lit, .74 mid, .52 shadow
    def thr(v, t):
        c = N('ShaderNodeMath'); c.operation = 'GREATER_THAN'; L(v, c.inputs[0]); c.inputs[1].default_value = t; return c.outputs[0]
    lit, mid = thr(dot.outputs['Value'], .12), thr(dot.outputs['Value'], -.25)
    a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L(lit, a.inputs[0]); a.inputs[1].default_value = .26; L(mid, a.inputs[2])   # lit*.26 + mid
    band = N('ShaderNodeMath'); band.operation = 'MULTIPLY_ADD'; L(a.outputs[0], band.inputs[0]); band.inputs[1].default_value = .22; band.inputs[2].default_value = .52
    col = N('ShaderNodeMix'); col.data_type = 'RGBA'; col.blend_type = 'MULTIPLY'; col.inputs[0].default_value = 1
    L(base.outputs[0], col.inputs[6]); L(band.outputs[0], col.inputs[7]); cur = col.outputs[2]
    if hatch:
        tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Window'], sep.inputs[0])
        sx = N('ShaderNodeMath'); sx.operation = 'MULTIPLY'; L(sep.outputs[0], sx.inputs[0]); sx.inputs[1].default_value = 9 / 16   # square pixels in 9:16
        def stripes(sign, freq):
            s = N('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; L(sx.outputs[0], s.inputs[0]); s.inputs[1].default_value = sign; L(sep.outputs[1], s.inputs[2])
            f = N('ShaderNodeMath'); f.operation = 'MULTIPLY'; L(s.outputs[0], f.inputs[0]); f.inputs[1].default_value = freq
            fr = N('ShaderNodeMath'); fr.operation = 'FRACT'; L(f.outputs[0], fr.inputs[0])
            ln = N('ShaderNodeMath'); ln.operation = 'LESS_THAN'; L(fr.outputs[0], ln.inputs[0]); ln.inputs[1].default_value = .34; return ln.outputs[0]
        d1, d2 = stripes(1, 105), stripes(-1, 105)
        in_mid = N('ShaderNodeMath'); in_mid.operation = 'LESS_THAN'; L(lit, in_mid.inputs[0]); in_mid.inputs[1].default_value = .5      # not lit
        in_dark = N('ShaderNodeMath'); in_dark.operation = 'LESS_THAN'; L(mid, in_dark.inputs[0]); in_dark.inputs[1].default_value = .5   # darkest band
        h1 = N('ShaderNodeMath'); h1.operation = 'MULTIPLY'; L(d1, h1.inputs[0]); L(in_mid.outputs[0], h1.inputs[1])
        h2 = N('ShaderNodeMath'); h2.operation = 'MULTIPLY'; L(d2, h2.inputs[0]); L(in_dark.outputs[0], h2.inputs[1])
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
def outline(o, t=.012):
    o.data.materials.append(BLACK); md = o.modifiers.new('outline', 'SOLIDIFY'); md.thickness = t; md.offset = 1; md.use_flip_normals = True
    md.material_offset = len(o.data.materials) - 1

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

# ---------- head ----------
H, WIDE, TALL, DEEP = .5, .74, 1.42, .92
HC = Vector((0, 0, 1.6))
def disp(u):
    d = 0.0
    for sx in (-1, 1):
        d -= .11 * gauss(u, (sx * .34, -.9, .14), .24)           # deep eye sockets
        d += .06 * gauss(u, (sx * .32, -.93, .34), .2)            # brow ridge
        d += .05 * gauss(u, (sx * .34, -.9, -.06), .17)           # eye bag pouch
        d += .045 * gauss(u, (sx * .6, -.72, .02), .25)           # cheekbone
        d -= .06 * gauss(u, (sx * .52, -.76, -.36), .26)          # hollow cheek
        d += .05 * gauss(u, (sx * .13, -.97, -.27), .09)          # nostril wings
        d += .025 * gauss(u, (sx * .3, -.9, -.62), .2)            # jowl
    for k in range(9):                                            # long nose: ridge from brow to a heavy tip
        z = .3 - k * .065; d += (.04 + k * .016) * gauss(u, (0, -1, z), .085)
    d += .06 * gauss(u, (0, -.97, -.48), .14)                     # upper lip mass
    d += .08 * gauss(u, (0, -.83, -.83), .22)                     # strong chin
    d -= .02 * gauss(u, (0, -.9, .38), .1)                        # frown dent between the brows
    return d
def head_point(u, out=0.0):
    p = u * (1 + disp(u) + out); jaw = .86 if u.z < -.35 else 1.0
    return HC + Vector((p.x * H * WIDE * (jaw + (1 - jaw) * max(0, u.z + .35) / .35 if u.z < -.35 else 1), p.y * H * DEEP, p.z * H * TALL))
def face_dir(x, z):                                               # direction on the face from front-view coordinates
    y = -math.sqrt(max(.02, 1 - x * x - z * z)); return Vector((x, y, z)).normalized()
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=96, radius=1, location=(0, 0, 0)); head = bpy.context.active_object
for v in head.data.vertices: v.co = head_point(v.co.normalized())
SKIN = '#f0c79c'; prep(head, 'head', SKIN, t=.014)

# eyes: small white, big brown iris, heavy upper lid that covers the top half
for s in (-1, 1):
    u = face_dir(s * .34, .12); c = head_point(u, -.03)
    sphere('eyew', c, (H * .17, H * .06, H * .105), '#f4efe6', ol=False, shade=False)
    sphere('iris', c + Vector((0, -H * .06, -H * .01)), (H * .1, H * .03, H * .1), '#8a6a3a', ol=False, shade=False)
    sphere('pupil', c + Vector((0, -H * .085, -H * .01)), (H * .04, H * .015, H * .04), '#1a120c', ol=False, shade=False)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=c); lid = bpy.context.active_object
    lid.scale = (H * .2, H * .1, H * .13); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(lid.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -H * .018 + abs(v.co.x) * .12], context='VERTS'); bm.to_mesh(lid.data); bm.free()
    lid.rotation_euler[1] = s * .12; prep(lid, 'lid', '#e3ae84', t=.01)
    sphere('bagtone', head_point(face_dir(s * .34, .0), -.005), (H * .17, H * .05, H * .07), '#c79a78', ol=False)
    # eye-bag creases: three nested arcs under each eye
    for k, (dz, w) in enumerate(((-.06, .17), (-.11, .19), (-.16, .16))):
        pts = [head_point(face_dir(s * .34 + s * w * f, .12 + dz - .05 * (1 - f * f)), .02) for f in (-1, -.5, 0, .5, 1)]
        curve('bag', pts, .0055 - k * .001)
    # lid crease above the eye and a brow hair stroke
    curve('crease', [head_point(face_dir(s * .34 + s * .16 * f, .22 + .03 * (1 - f * f)), .015) for f in (-1, -.4, .4, 1)], .005)
    bpts = [head_point(face_dir(s * (.16 + .2 * f), .34 + .04 * math.sin(f * 3) - s * 0), .03) for f in (0, .33, .66, 1)]
    curve('brow', bpts, .018, '#2a1f1a')
    # nasolabial fold
    curve('fold', [head_point(face_dir(s * x, z), .015) for x, z in ((.16, -.24), (.22, -.36), (.24, -.48), (.22, -.58))], .005)
    # wire glasses: round rims, bridge, temple arm
    g = head_point(face_dir(s * .34, .12), .1)
    bpy.ops.mesh.primitive_torus_add(location=g, major_radius=H * .25, minor_radius=H * .016, major_segments=48)
    rim = bpy.context.active_object; rim.rotation_euler[0] = math.pi / 2; prep(rim, 'rim', '#111111', ol=False, shade=False)
    curve('temple', [g + Vector((s * H * .25, 0, 0)), head_point(face_dir(s * .9, .1), .02), HC + Vector((s * H * WIDE * 1.0, H * .2, H * .1))], .007, '#111111')
    # ears
    sphere('ear', HC + Vector((s * H * WIDE * 1.0, H * .05, -H * .05)), (H * .06, H * .1, H * .17), '#e3ae84', t=.01)
curve('bridge', [head_point(face_dir(-.17, .14), .12), head_point(face_dir(0, .2), .12), head_point(face_dir(.17, .14), .12)], .007, '#111111')
# mouth: thin dark line, thin mustache, heavy droopy pink lower lip
curve('mouth', [head_point(face_dir(x, -.555 - .05 * (abs(x) / .24) ** 2), .03) for x in (-.24, -.12, 0, .12, .24)], .007)
for s in (-1, 1):
    curve('stache', [head_point(face_dir(s * x, z), .035) for x, z in ((.0, -.43), (.1, -.44), (.2, -.48), (.28, -.56), (.31, -.63))], .013, '#2a1f1a')
lip = sphere('lip', head_point(face_dir(0, -.6), -.02), (H * .24, H * .1, H * .06), '#e6a0a8', t=.01, rot=(.35, 0, 0))
sphere('goatee', head_point(face_dir(0, -.72), -.01), (H * .1, H * .06, H * .08), '#3a2a22', t=.008)
curve('chin_cleft', [head_point(face_dir(0, -.76), .01), head_point(face_dir(0, -.86), .01)], .005)
# hair: dark slicked cap with a side part
sphere('hair', HC + Vector((0, H * .12, H * .55)), (H * WIDE * 1.06, H * .98, H * .95), '#2a1f1a', t=.014)
# sweat drops: pale blue teardrops with a white glint
for i, (x, z) in enumerate(((-.22, .36), (.18, .4), (.46, .24), (-.5, .05), (.04, .3), (.3, -.2))):
    p = head_point(face_dir(x, z), .06)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1, location=p); dr = bpy.context.active_object; dr.scale = (H * .07, H * .05, H * .1)
    bpy.ops.object.transform_apply(scale=True)
    for v in dr.data.vertices:
        if v.co.z > 0: v.co.x *= 1 - v.co.z / (H * .1) * .8; v.co.y *= 1 - v.co.z / (H * .1) * .8
    prep(dr, 'drop', '#a9dcef', t=.006, shade=False)
    sphere('glint', p + Vector((-H * .015, -H * .04, H * .0)), (H * .018, H * .01, H * .026), '#ffffff', ol=False, shade=False)

# ---------- bust: neck, wing collar shirt with pleats, black bow tie, purple tux ----------
sphere('neck', HC + Vector((0, H * .15, -H * 1.3)), (H * .36, H * .34, H * .4), '#d9a97f')
sphere('shirt', HC + Vector((0, H * .05, -H * 2.35)), (H * 1.2, H * .7, H * .95), '#f4f1ea')
for x in (-.12, -.04, .04, .12):
    curve('pleat', [HC + Vector((x, -H * .66, -H * 1.7)), HC + Vector((x * 1.1, -H * .73, -H * 2.5))], .004)
for s in (-1, 1):
    sphere('bow', HC + Vector((s * H * .22, -H * .5, -H * 1.55)), (H * .22, H * .1, H * .11), '#151515', t=.01)
    sphere('jacket', HC + Vector((s * H * .95, H * .1, -H * 2.45)), (H * .85, H * .75, H * 1.1), '#5d2d73')
    sphere('lapel', HC + Vector((s * H * .5, -H * .45, -H * 2.3)), (H * .22, H * .12, H * .8), '#2b1a33', rot=(0, s * .35, 0))
sphere('knot', HC + Vector((0, -H * .55, -H * 1.55)), (H * .07, H * .07, H * .08), '#151515', ol=False)

# ---------- background, camera, render ----------
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 4, 1)); bg = bpy.context.active_object; bg.rotation_euler[0] = math.pi / 2
prep(bg, 'wall', '#aeb8b6', ol=False, shade=False, smooth=False)
cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(30)
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); cam.location = (.15, -4.8, 1.6)
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 1.3)
for s_ in (-1, 1): sphere('collar', HC + Vector((s_ * H * .22, -H * .42, -H * 1.4)), (H * .16, H * .05, H * .1), '#f4f1ea', rot=(0, s_ * .7, 0), t=.008)
tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'; sc.camera = cam
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(OUT)[0] + '.blend'); print('done', OUT)
