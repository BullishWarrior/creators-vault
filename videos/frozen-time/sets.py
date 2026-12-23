"""Builds the 3D sets in Blender and bakes their lighting for scene.js.
Usage: python sets.py <home|street|store|room|shop|closet|bus> [samples] [texture size]   (needs: pip install bpy numpy pillow)
Coordinates here are three.js style: x right, y up, z toward the camera."""
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageFilter

NAME = sys.argv[1]
SPP = int(sys.argv[2]) if len(sys.argv) > 2 else 48
RES = int(sys.argv[3]) if len(sys.argv) > 3 else 4096
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sets')
os.makedirs(OUT, exist_ok=True)
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

lit, glow = bmesh.new(), bmesh.new()
for b in (lit, glow):
    b.loops.layers.float_color.new('Col')

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

def tint(h, k):
    return '#' + ''.join('%02x' % max(0, min(255, round(int(h[i:i + 2], 16) * k))) for i in (1, 3, 5))

GROUP = Matrix()  # current furniture placement
def place(x=0, y=0, z=0, ry=0):
    global GROUP
    GROUP = Matrix.Translation((x, y, z)) @ Matrix.Rotation(ry, 4, 'Y')

def add(tmp, m, color, emit=False):
    """copy a temp bmesh into the set with a transform and flat colour"""
    dst = glow if emit else lit
    layer = dst.loops.layers.float_color['Col']
    m = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ GROUP @ m  # y-up -> z-up
    vs = {v: dst.verts.new(m @ v.co) for v in tmp.verts}
    for f in tmp.faces:
        n = dst.faces.new([vs[v] for v in f.verts])
        for l in n.loops:
            l[layer] = lin(color)
    tmp.free()

def box(x, y, z, w, h, d, color, bevel=.012, rot=(0, 0, 0), emit=False):
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1)
    bmesh.ops.scale(b, vec=(w, h, d), verts=b.verts)
    if bevel and min(w, h, d) > bevel * 3:
        bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=1, affect='EDGES')
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Rotation(rot[2], 4, 'Z')
    add(b, m, color, emit)

def cyl(x, y, z, r1, r2, h, color, n=20, rot=(0, 0, 0), emit=False):
    """r1 bottom radius, r2 top radius, centred on y"""
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r1, radius2=max(r2, 1e-4), depth=h)
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'X')
    add(b, m, color, emit)

def blob(x, y, z, r, color, sy=1, sub=2):
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=sub, radius=r)
    bmesh.ops.scale(b, vec=(1, sy, 1), verts=b.verts)
    add(b, Matrix.Translation((x, y, z)), color)

def light(kind, x, y, z, energy, color=(1, 1, 1), size=1, target=None, spot=1.2):
    d = bpy.data.lights.new('L', kind)
    d.energy, d.color = energy, color
    if kind == 'SUN': d.angle = size
    elif kind == 'AREA': d.size = size
    else: d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size, d.spot_blend = spot, .7
    o = bpy.data.objects.new('L', d)
    o.location = (x, -z, y)
    if target:
        t = Vector((target[0], -target[2], target[1]))
        o.rotation_euler = (t - o.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(o)

def world(color, k):
    w = bpy.data.worlds.new('W'); scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = lin(color); bg.inputs[1].default_value = k

def planks(x0, x1, z0, z1, tones, w=.42, gap='#8a5c34'):
    box((x0 + x1) / 2, -.06, (z0 + z1) / 2, x1 - x0, .1, z1 - z0, gap, 0)
    x = x0
    while x < x1 - .01:
        z = z0 - random.random() * 2
        while z < z1:
            L = 1.6 + random.random() * 2.2
            a, b = max(z, z0), min(z + L, z1)
            if b - a > .02:
                box(x + w / 2, -.005, (a + b) / 2, w - .008, .02, b - a - .008, random.choice(tones), 0)
            z += L
        x += w

def window(x, y, z, w, h, frame='#c9763a', trim='#e0b483', bars='#0f2430'):
    box(x, y, z + .02, w, h, .02, '#a9c4c0', 0, emit=True)
    # the view outside: buildings and a tree, painted flat like the cafe windows
    for i, (bx, bw, bh, c) in enumerate([(-.33, .34, .62, '#b98f7c'), (.05, .36, .8, '#c9ab8c'), (.37, .26, .55, '#8d9a92')]):
        box(x + bx * w, y - h / 2 + bh * h / 2, z + .035, bw * w, bh * h, .01, c, 0, emit=True)
        for r in range(4):
            for q in (-1, 0, 1):
                yy = y - h / 2 + .12 * h + r * .17 * h
                if yy < y - h / 2 + bh * h - .08 * h:
                    box(x + bx * w + q * bw * w * .28, yy, z + .045, bw * w * .14, .085 * h, .006, '#5c7a80', 0, emit=True)
    cyl(x - .12 * w, y - .17 * h, z + .052, .17 * w, .17 * w, .006, '#4f8a66', 24, (math.pi / 2, 0, 0), emit=True)
    for s in (-1, 1):
        box(x + s * (w / 2 + .09), y, z + .07, .18, h + .1, .16, frame, .02)
        box(x + s * w / 2, y, z + .09, .06, h, .1, bars, .01)
    for s in (-1, 0, 1): box(x, y + s * h / 2, z + .09, w, .06, .1, bars, .01)
    box(x, y, z + .09, .05, h, .1, bars, .01)
    box(x, y + h / 2 + .14, z + .1, w + .5, .2, .24, trim, .025)
    box(x, y - h / 2 - .1, z + .16, w + .5, .11, .36, trim, .025)

def bottle(x, y, z, k=1):
    cyl(x, y + .15 * k, z, .075 * k, .075 * k, .3 * k, '#2f9fd0', 12)
    cyl(x, y + .16 * k, z, .078 * k, .078 * k, .1 * k, '#dff0f2', 12)
    cyl(x, y + .335 * k, z, .075 * k, .03 * k, .07 * k, '#4bb7e0', 12)
    cyl(x, y + .39 * k, z, .034 * k, .034 * k, .045 * k, '#e4662f', 10)

def can(x, y, z, c):
    cyl(x, y + .11, z, .085, .085, .22, c, 14)
    cyl(x, y + .11, z, .088, .088, .09, '#e9dcbc', 14)
    cyl(x, y + .225, z, .078, .078, .012, '#aab6bd', 14)

def apple(x, y, z, c='#c8332c'):
    blob(x, y + .075, z, .08, c, .92)
    cyl(x, y + .165, z, .007, .007, .05, '#4d2f18', 5)

def chair(x, z, ry, c='#0f6256', wood='#7a4324'):
    place(x, 0, z, ry)
    for a in (-1, 1):
        for b in (-1, 1): cyl(a * .19, .24, b * .19, .025, .03, .48, wood, 8)
        cyl(a * .2, .72, -.2, .024, .024, .55, wood, 8)
    box(0, .5, 0, .5, .08, .48, c, .025)
    box(0, .92, -.2, .5, .24, .07, c, .025)
    place()

def pendant(x, y, z, top):
    cyl(x, (y + top) / 2 + .1, z, .012, .012, top - y - .1, '#1d1a18', 6)
    cyl(x, y + .11, z, .36, .1, .22, '#b4562a', 28)
    cyl(x, y + .012, z, .33, .33, .02, '#ffe9b8', 28, emit=True)
    cyl(x, y + .25, z, .06, .04, .1, '#5a3420', 12)
    light('POINT', x, y - .18, z, 44, (1, .74, .42), .15)

def plant(x, z, k=1, y=0):
    cyl(x, y + .16 * k, z, .15 * k, .2 * k, .32 * k, '#a4532d', 14)
    for i in range(9):
        a = i * 2.4; r = .1 + .1 * (i % 3)
        blob(x + math.cos(a) * r * k, y + (.42 + .11 * (i % 4)) * k, z + math.sin(a) * r * k, .13 * k, ['#1f6b4d', '#2b815a', '#185a43'][i % 3], 1.5, 1)

def home():
    H, B = 4.3, -4.2
    planks(-7, 8, B, 6, ['#c8965c', '#d6a76c', '#ba864e', '#deb47c', '#cc9b62'])
    # back wall in two paints, split by a wood pillar
    for x0, x1, c in ((-7, .6, '#c99b72'), (.6, 8, '#a9836c')):
        n = int((x1 - x0) / 1.5) or 1
        for i in range(n):
            w = (x1 - x0) / n
            box(x0 + w * (i + .5), H / 2, B - .1, w - .012, H, .2, c, 0)
    box(.5, H / 2, B - .1, 15, H, .04, '#6d5244', 0)
    for x in (-7, 8): box(x, H / 2, .9, .2, H, 10.4, '#7d5a52' if x > 0 else '#b98a63', 0)
    box(.5, H + .1, .9, 15.4, .2, 10.4, '#dcc39a', 0)
    for x in (-4.6, -.2, 4.2): box(x, H - .1, .9, .26, .24, 10.2, '#8f4f28', .02)
    box(.6, H / 2, B + .1, .34, H, .3, '#7b4122', .03)
    box(.6, H - .36, B + .14, .5, .24, .42, '#b7743e', .03)
    box(.5, .11, B + .04, 15, .2, .07, '#123d5e', .01)
    box(7.86, .11, .9, .07, .2, 10, '#123d5e', .01)

    # kitchen run
    teal, wood = '#0f5a55', '#d29a5c'
    for i in range(6):
        x = -6.5 + i * .92
        box(x, .56, B + .42, .9, .9, .78, teal, .015)
        box(x, .52, B + .82, .72, .68, .03, tint(teal, 1.25), .01)
        box(x, .52, B + .84, .54, .5, .02, tint(teal, .9), .008)
        box(x + .26, .74, B + .87, .03, .16, .03, '#e3b260', .006)
    box(-4.2, 1.05, B + .44, 5.6, .09, .88, wood, .02)
    for i in range(18):
        for j in range(3):
            box(-6.72 + i * .31, 1.22 + j * .2, B + .02, .295, .185, .03, random.choice(['#e8dcc2', '#ded0b2', '#efe5cf']), .006)
    window(-4.1, 2.55, B, 2.5, 1.5)
    for x in (-6.35, -1.95):  # wall cupboards
        box(x, 2.75, B + .26, .95, 1.2, .5, teal, .015)
        for s in (-1, 1):
            box(x + s * .235, 2.75, B + .53, .42, 1.06, .03, tint(teal, 1.25), .01)
            box(x + s * .07, 2.45, B + .56, .025, .16, .025, '#e3b260', .005)
    # stove, sink and counter clutter
    box(-1.0, .56, B + .44, .86, 1.0, .84, '#27313c', .02)
    box(-1.0, .46, B + .88, .62, .46, .03, '#0c131c', .01)
    for s in (-1, 1):
        for q in (-.18, .2): cyl(-1.0 + s * .2, 1.075, B + .42 + q, .13, .13, .02, '#0c0f14', 18)
        cyl(-1.0 + s * .22, .86, B + .88, .035, .035, .05, '#d8d2c4', 10, (math.pi / 2, 0, 0))
    cyl(-1.2, 1.2, B + .25, .17, .17, .2, '#c23f2f', 20); cyl(-1.2, 1.31, B + .25, .18, .1, .04, '#d9d3c5', 20)
    cyl(-4.1, 1.3, B + .2, .025, .025, .4, '#c9d2d6', 10); cyl(-4.1, 1.5, B + .33, .022, .022, .28, '#c9d2d6', 10, (math.pi / 2, 0, 0))
    for i, c in enumerate(['#d9562f', '#e2a93a', '#e8e0cc']):
        cyl(-5.6 + i * .24, 1.2, B + .3, .09, .09, .22 + .05 * i, c, 14); cyl(-5.6 + i * .24, 1.33 + .025 * i, B + .3, .095, .095, .03, '#6d3d20', 14)
    box(-2.55, 1.22, B + .3, .42, .26, .26, '#b93d2d', .04); box(-2.55, 1.36, B + .3, .3, .02, .06, '#1a1414', 0)
    plant(-6.6, B + .4, .6, 1.09)
    # fridge
    box(-.05, 1.12, B + .5, .9, 2.24, .86, '#e6dcc4', .05)
    box(-.05, 1.42, B + .94, .86, .03, .02, '#a89d86', 0)
    for y, h in ((1.72, .4), (1.05, .5)): box(-.36, y, B + .97, .04, h, .05, '#8b8f8e', .01)
    for x, y, c in ((.1, 1.85, '#d9562f'), (.22, 1.7, '#f2efe2'), (-.05, 1.65, '#1f7f8f')): box(x, y, B + .94, .13, .15, .012, c, 0, (0, 0, .1))
    # wall clock, stopped at eight
    place(-3.1 + .35, 0, 0)
    place()
    cyl(1.55, 3.05, B + .06, .36, .36, .09, '#14283a', 32, (math.pi / 2, 0, 0))
    cyl(1.55, 3.05, B + .11, .31, .31, .02, '#f3ecd6', 32, (math.pi / 2, 0, 0))
    for i in range(12):
        a = i * math.pi / 6; box(1.55 + math.sin(a) * .26, 3.05 + math.cos(a) * .26, B + .125, .018, .05, .008, '#14283a', 0, (0, 0, -a))
    box(1.55, 3.16, B + .13, .022, .23, .01, '#14283a', 0)
    box(1.55 - .075, 3.05 - .043, B + .13, .03, .17, .01, '#14283a', 0, (0, 0, math.radians(120)))
    # breakfast table
    cyl(-3.0, .92, 1.0, .98, .98, .09, '#c98a4c', 40); cyl(-3.0, .86, 1.0, .9, .98, .04, '#8a5228', 40)
    cyl(-3.0, .46, 1.0, .09, .09, .84, '#143c3c', 14); cyl(-3.0, .05, 1.0, .46, .12, .1, '#143c3c', 20)
    chair(-4.5, .85, 1.45); chair(-1.45, .7, -1.35)
    # living side
    box(3.6, .32, B + .95, 2.7, .42, 1.0, '#c85a2a', .06); box(3.6, .86, B + .55, 2.7, .8, .28, '#b64f24', .07)
    for s in (-1, 1):
        box(3.6 + s * 1.4, .52, B + .95, .28, .66, 1.05, '#b64f24', .06)
        box(3.6 + s * .64, .6, B + 1.0, 1.22, .2, .86, '#d9692f', .06)
    box(2.65, .88, B + .92, .46, .46, .16, '#1f7f8f', .06, (-.25, .1, .2)); box(4.6, .88, B + .92, .46, .46, .16, '#e2a93a', .06, (-.25, -.1, -.15))
    cyl(3.4, .012, -.35, 1.95, 1.95, .02, '#5b4a86', 56); cyl(3.4, .02, -.35, 1.7, 1.7, .02, '#7763a8', 56); cyl(3.4, .028, -.35, 1.15, 1.15, .02, '#5b4a86', 48)
    for x, y, w, h, c, c2 in ((2.75, 2.5, .8, 1.0, '#74b3ab', '#d9562f'), (3.75, 2.7, .95, .66, '#1d4f80', '#e2a93a'), (4.75, 2.45, .62, .82, '#d8c08c', '#1f7f8f')):
        box(x, y, B + .03, w + .1, h + .1, .06, '#33201a', .01); box(x, y, B + .065, w, h, .01, c, 0)
        cyl(x + .08, y - .05, B + .075, .17, .17, .01, c2, 24, (math.pi / 2, 0, 0)); box(x, y - h * .36, B + .08, w * .96, h * .2, .01, tint(c, .7), 0)
    cyl(1.7, .85, B + .6, .025, .025, 1.7, '#1d2a33', 10); cyl(1.7, .03, B + .6, .2, .2, .05, '#1d2a33', 20)
    cyl(1.7, 1.83, B + .6, .3, .18, .4, '#ffdf9e', 24, emit=True); light('POINT', 1.7, 1.5, B + .85, 28, (1, .75, .42), .2)
    # bookcase and door on the right
    box(6.3, 1.3, B + .3, 1.3, 2.6, .06, '#5f331a', 0)
    for s in (-1, 1): box(6.3 + s * .66, 1.3, B + .32, .07, 2.64, .46, '#8a4e28', .01)
    for j in range(6):
        y = .1 + j * .5; box(6.3, y, B + .32, 1.3, .055, .46, '#8a4e28', .01)
        if j < 5:
            x = 5.72
            while x < 6.82:
                w, h = .05 + random.random() * .05, .26 + random.random() * .13
                if random.random() < .85: box(x + w / 2, y + .03 + h / 2, B + .34, w, h, .3, random.choice(['#c23f2f', '#1f7f8f', '#e2a93a', '#e8dcc2', '#1d4f80', '#5b4a86', '#2b815a']), .004)
                x += w + .006
    plant(5.3, B + .55, 1.25)
    box(7.86, 1.3, -.6, .08, 2.6, 1.3, '#c8611f', .01); box(7.84, 1.3, -.6, .06, 2.74, 1.46, '#5f331a', .01)
    # dog things
    cyl(5.0, .06, .55, .25, .19, .12, '#1f7f8f', 24); cyl(5.0, .125, .55, .19, .19, .01, '#6b3d20', 20)
    pendant(-3.0, 3.0, .9, H); pendant(3.4, 3.15, -.6, H)
    world('#ffe6c4', .95)
    light('AREA', -4.1, 2.6, B + .5, 150, (.8, .93, 1), 2, (-3, 0, 2))
    light('AREA', 0, 3.9, 4.5, 420, (1, .9, .76), 5, (0, 1, -2))
    light('SPOT', -6, 3.9, 5.5, 900, (1, .86, .66), .35, (-1.5, .5, -2.5), 1.3)
    light('SPOT', 1, 4.0, 5.5, 850, (1, .86, .66), .35, (4.2, .5, -2.5), 1.3)

def street():
    asphalt, walk = '#36465a', '#9a9a92'
    box(0, -.06, 0, 60, .1, 13, asphalt, 0)
    box(0, .02, -9.2, 60, .2, 5.5, walk, .02); box(0, .02, 9.5, 60, .2, 6, walk, .02)
    for x in range(-28, 29, 3): box(x, -.004, 1.9, 1.5, .012, .09, '#c9bd7e', 0)
    for i in range(10): box(-2.6 + i * .62, -.003, -1.9, .33, .014, 8.2, '#dcdacb', 0, (0, .5, 0))
    cols = ['#a8382a', '#67705a', '#3f566a', '#a8382a', '#5d6852', '#b2402c', '#47607a', '#6d765f', '#a03326', '#3f566a', '#67705a', '#a8382a']
    x = -23
    for i, c in enumerate(cols):
        w = 3.3 + (i * 7 % 4) * .35; h = 6 + (i * 5 % 7) * 1.35; z = -13.4 - (i % 2) * .5; cx = x + w / 2
        box(cx, h / 2, z, w, h, 3.4, c, .03); box(cx, h + .1, z, w + .2, .24, 3.6, tint(c, .7), .03)
        f = z + 1.7
        for r in range(int((h - 2.4) / 1.3) + 1):
            y = 2.75 + r * 1.3
            if y + .6 > h: break
            for q in (-1, 0, 1):
                a = cx + q * w * .29
                box(a, y, f + .02, .6, .78, .06, tint(c, .55), 0)
                for s in (-1, 1): box(a + s * .15, y, f + .05, .26, .68, .05, '#a9bba4', .008)
                box(a, y - .42, f + .13, .84, .07, .26, '#c9c3a6', .012); box(a, y - .24, f + .24, .84, .035, .03, '#c9c3a6', 0)
        for q in (-1, 1):
            box(cx + q * w * .28, 1.05, f + .03, .8, 1.5, .08, '#16202c', .01); box(cx + q * w * .28, 1.05, f + .06, .68, 1.3, .06, '#58737b', 0)
        box(cx, .95, f + .04, .74, 1.8, .1, '#141c27', .01); box(cx, 1.95, f + .25, w * .92, .16, .5, ['#1c6e84', '#cf7a2e', '#1c6e84', '#e3b24a'][i % 4], .02)
        x += w + .06
    for px in (-9, -3.2, 3.6, 10): # lamps
        cyl(px, 2.3, -6.9, .07, .06, 4.6, '#142334', 10); box(px + .5, 4.55, -6.9, 1.2, .1, .2, '#dfe3dc', .02); box(px, .2, -6.9, .24, .2, .24, '#142334', .02)
    # bus stop
    box(-5.6, .1, -5.4, 3.8, .16, 1.9, '#55718c', .02)
    for s in (-1, 1): box(-5.6 + s * 1.65, 1.5, -6.1, .1, 2.8, .1, '#0f2b45', .01)
    box(-5.6, 2.95, -5.6, 3.9, .14, 1.7, '#0f5a72', .03); box(-5.6, 1.6, -6.12, 3.2, 1.9, .03, '#5d7f98', 0); box(-5.6, .62, -5.7, 2.7, .09, .5, '#0f6e8e', .02)
    box(-7.6, 1.6, -5.0, .08, 1.5, .9, '#0f2b45', .01); box(-7.55, 1.6, -5.0, .03, 1.3, .74, '#d9562f', 0)
    # traffic light
    cyl(8.6, 1.6, 2.6, .07, .07, 3.2, '#142334', 10); box(8.6, 3.4, 2.6, .42, 1.05, .36, '#0d1622', .03)
    for j, c in enumerate(['#5a1d1a', '#5c4a16', '#46e08a']): cyl(8.6, 3.72 - j * .31, 2.79, .11, .11, .03, c, 16, (math.pi / 2, 0, 0), emit=j == 2)
    for tx, tz in ((-10.5, -7.4), (.6, -7.6), (12.5, -7.4)):
        cyl(tx, .9, tz, .12, .09, 1.8, '#5a3a24', 10)
        for i in range(7): a = i * 2.4; blob(tx + math.cos(a) * .4, 2.2 + (i % 3) * .42, tz + math.sin(a) * .35, .62, ['#3f7d5c', '#4c8f69', '#356e52'][i % 3], 1, 2)
    world('#b9d3e6', .95)
    light('SUN', 9, 14, 10, 2.9, (1, .9, .75), .03, (0, 0, -3))

def store():
    H, B = 4.4, -4.4
    navy = '#345a80'
    box(0, -.06, 0, 18, .1, 16, '#0b1a2b', 0)
    for i in range(18):
        for j in range(16):
            box(-8.5 + i, -.006, -7.5 + j, .985, .02, .985, ['#33506c', '#2a4560'][(i + j) % 2], 0)
    n = 12
    for i in range(n): box(-8.25 + i * 1.5, H / 2, B - .1, 1.485, H, .2, navy, 0)
    box(0, H / 2, B - .1, 18, H, .04, '#0c1a2a', 0)
    for s in (-1, 1): box(s * 8, H / 2, 1, .2, H, 14, '#2c4a6e', 0)
    box(0, H + .1, 1, 18, .2, 14, '#34526e', 0); box(0, .1, B + .04, 18, .2, .07, '#0f6e8e', .01)
    for x in (-4.6, 0, 4.6): box(x, H - .06, -.8, 1.9, .07, .28, '#8fd8e6' if x == 0 else '#6e93a6', .01, emit=True)
    def shelf(x, z, ry, seed):
        random.seed(seed); place(x, 0, z, ry)
        for a in (-1, 1):
            for b in (-1, 1): box(a * 1.15, 1.35, b * .27, .07, 2.7, .07, '#c8702c', .008)
        for L in range(4):
            y = .22 + L * .72; box(0, y, 0, 2.34, .06, .6, '#b4622a', .01); box(0, y - .01, .305, 2.34, .09, .02, '#e3b24a', 0)
            i = 0
            for q in range(10):
                xx = -1.02 + q * .226
                kind = (L + q // 5 + seed) % 3
                for zz in (.13, -.13):
                    if random.random() < .08: continue
                    if kind == 0: bottle(xx, y + .03, zz, 1.05)
                    elif kind == 1:
                        c = ['#c8332c', '#2b815a', '#e2a93a'][(q // 2) % 3]; can(xx, y + .03, zz, c)
                        if random.random() < .6: can(xx, y + .26, zz, c)
                    else: box(xx, y + .03 + .19, zz, .2, .38, .16, ['#d9562f', '#1f7f8f', '#e2a93a', '#7763a8'][(q + L) % 4], .008); box(xx, y + .26, zz + .083, .13, .13, .006, '#efe5cf', 0)
        place()
    shelf(-3.5, B + .55, 0, 1); shelf(-.95, B + .55, 0, 2); shelf(3.6, B + .55, 0, 3); shelf(-6.4, -1.9, 1.0, 5); shelf(6.3, -1.9, -1.0, 6)
    # bright doorway he never reached
    box(1.35, 1.35, B + .02, 1.36, 2.6, .05, '#ffdc9a', 0, emit=True)
    for s in (-1, 1): box(1.35 + s * .74, 1.4, B + .06, .13, 2.8, .16, '#c8702c', .02)
    box(1.35, 2.78, B + .06, 1.62, .14, .16, '#c8702c', .02)
    # crates and loose supplies
    def crate(x, z, ry, fill):
        place(x, 0, z, ry)
        for s in (-1, 1):
            for j in range(3):
                box(0, .09 + j * .15, s * .3, .9, .12, .035, '#b8783f', .006); box(s * .44, .09 + j * .15, 0, .035, .12, .58, '#a4662f', .006)
        box(0, .03, 0, .86, .04, .56, '#7d4a22', 0)
        for i in range(4):
            for j in range(3): fill(-.3 + i * .2, .36, -.17 + j * .17)
        place()
    crate(-2.3, -1.75, .2, apple); crate(3.1, -1.6, -.3, lambda x, y, z: apple(x, y, z, '#e2a93a')); crate(4.3, -.7, .5, bottle)
    for x, z in ((-1.35, -1.55), (-1.05, -1.8), (2.05, -2.2), (2.3, -1.95), (-3.3, -.9)): bottle(x, 0, z, 1.1)
    for x, z, c in ((-1.6, -2.1, '#c8332c'), (2.55, -2.35, '#2b815a'), (-3.0, -1.15, '#e2a93a'), (3.95, -1.75, '#c8332c')): can(x, 0, z, c)
    for x, z in ((-1.75, -1.25), (2.45, -1.45), (-2.9, -.75)): apple(x, 0, z)
    world('#4a78a4', 1.0)
    light('AREA', 0, H - .2, -.8, 200, (.55, .85, 1), 2.4, (0, 0, -.8))
    light('SPOT', 1.35, 2.5, B + .25, 420, (1, .74, .38), .25, (.2, 0, 1.4), 1.25)
    light('AREA', 0, 1.8, 7, 420, (.6, .8, 1), 5, (0, 2.8, B))
    light('AREA', -3, 3.8, 5, 260, (.5, .72, 1), 4, (0, .5, -2))
    light('AREA', 2.5, 3.6, .2, 130, (1, .85, .62), 1.6, (0, 1, B))

def bus():
    """drives toward -x; origin at the middle of its near-front wheel line, on the road"""
    box(0, 1.05, 0, 6.4, 1.3, 2.3, '#0c7484', .1); box(0, 2.25, 0, 6.4, 1.2, 2.3, '#d6dad2', .12)
    box(0, 2.9, 0, 5.4, .14, 1.7, '#b3bab6', .04)
    for s in (-1, 1):
        for i in range(6): box(-2.45 + i * .98, 2.22, s * 1.16, .84, .78, .04, '#101b2a', .01)
        for i in range(6): box(-2.6 + i * .98, 2.3, s * 1.185, .1, .5, .01, '#33506a', 0, (0, 0, -.35))
        box(0, .85, s * 1.17, 6.2, .13, .03, '#e07a2c', 0); box(0, 1.45, s * 1.17, 6.2, .05, .03, '#d6dad2', 0)
        for q in (-1, 1):
            cyl(q * 2, .44, s * 1.08, .46, .46, .24, '#0d1118', 26, (math.pi / 2, 0, 0)); cyl(q * 2, .44, s * 1.21, .22, .22, .04, '#8b979c', 18, (math.pi / 2, 0, 0)); cyl(q * 2, .44, s * 1.235, .08, .08, .03, '#d9562f', 10, (math.pi / 2, 0, 0))
    # face of the bus
    box(-3.2, 2.12, 0, .06, .95, 2.0, '#101b2a', .02); box(-3.235, 2.2, .5, .01, .7, .12, '#33506a', 0, (.35, 0, 0)); box(-3.235, 2.2, .72, .01, .7, .05, '#33506a', 0, (.35, 0, 0))
    box(-3.22, 2.72, 0, .06, .24, 1.3, '#0b0f16', .01); box(-3.255, 2.72, 0, .01, .13, .9, '#ffb43a', 0, emit=True)
    box(-3.22, .5, 0, .16, .22, 2.24, '#1a2430', .03); box(-3.2, 1.08, 0, .06, .3, 1.1, '#0a4c58', .02)
    for i in range(4): box(-3.235, .98 + i * .07, 0, .02, .025, .96, '#12303a', 0)
    for s in (-1, 1):
        cyl(-3.21, 1.08, s * .82, .19, .19, .06, '#e8ecee', 22, (math.pi / 2, math.pi / 2, 0)); cyl(-3.245, 1.08, s * .82, .15, .15, .02, '#fff2c0', 22, (math.pi / 2, math.pi / 2, 0), emit=True)
        box(-3.35, 2.2, s * 1.22, .08, .42, .16, '#0d1622', .02); box(-3.25, 1.45, s * .55, .02, .03, .8, '#0d1118', 0, (s * .3, 0, 0))
    world('#b9d3e6', 1.05)
    light('SUN', 2, 14, 16, 2.6, (1, .9, .75), .03, (0, 0, -3)); light('AREA', -8, 3, 4, 260, (1, .95, .88), 4, (-3, 1, 0))
    box(0, -.3, 0, 14, .1, 10, '#36465a', 0)

def room():
    H, B = 4.2, -4.0
    planks(-7, 7, B, 6, ['#c8965c', '#d6a76c', '#ba864e', '#deb47c', '#cc9b62'], .5)
    for i in range(9): box(-6.2 + i * 1.556, H / 2, B - .1, 1.54, H, .2, '#a97c62', 0)
    box(0, H / 2, B - .1, 14, H, .04, '#6d4f42', 0)
    box(-7, H / 2, .9, .2, H, 10.4, '#6b5170', 0); box(7, H / 2, .9, .2, H, 10.4, '#8d6654', 0)
    box(0, H + .1, .9, 14.4, .2, 10.4, '#dcc9a6', 0); box(0, .12, B + .04, 14, .22, .07, '#1d3c60', .01); box(-6.88, .12, .9, .07, .22, 10, '#1d3c60', .01)
    for x, z in ((-3.4, -1.6), (1.2, -1.6), (4.6, .4), (-.8, 1.6)): box(x, H - .03, z, 1.6, .06, .16, '#f4fbff', 0, emit=True)
    window(-1.0, 2.35, B, 2.1, 1.6)
    # bed, foot toward the camera's right
    box(-4.9, .24, B + 1.0, 3.3, .3, 1.7, '#17375c', .03); box(-4.9, .5, B + 1.0, 3.2, .26, 1.6, '#dfe8ee', .06)
    box(-4.35, .6, B + 1.0, 2.15, .16, 1.68, '#2c7cb4', .06); box(-3.65, .66, B + 1.0, .6, .1, 1.7, '#8fd0e6', .04)
    box(-6.1, .72, B + 1.0, .62, .2, 1.1, '#f6f2e4', .08); box(-6.62, .7, B + 1.0, .12, 1.3, 1.75, '#17375c', .03)
    # orange chest, shelf, desk
    box(-2.35, .34, B + .5, 1.15, .62, .62, '#d0692a', .03); box(-2.35, .68, B + .5, 1.2, .07, .67, '#e58a3c', .02); box(-2.35, .4, B + .83, .2, .05, .02, '#7a3514', .005)
    cyl(-2.62, .86, B + .5, .11, .11, .24, '#1f7f8f', 18, (math.pi / 2, 0, 0)); cyl(-2.62, .86, B + .63, .09, .09, .01, '#f3ecd6', 18, (math.pi / 2, 0, 0)); box(-2.62, .895, B + .64, .012, .07, .006, '#14283a', 0); box(-2.645, .845, B + .64, .012, .055, .006, '#14283a', 0, (0, 0, 2.1))
    box(2.1, 2.45, B + .05, 2.3, 1.35, .08, '#1d4a50', .01); box(2.1, 2.45, B + .1, 2.14, 1.2, .02, '#5aa79c', 0)
    box(3.75, 2.05, B + .06, .95, .7, .06, '#1d3c60', .01); box(3.75, 2.05, B + .1, .5, .3, .01, '#e2a93a', 0)
    box(4.7, .98, B + .7, 2.2, .08, .95, '#b8743a', .02)
    for s in (-1, 1): box(4.7 + s * 1.0, .48, B + .7, .08, .95, .85, '#8a5228', .01)
    box(4.6, 1.42, B + .5, .95, .6, .06, '#141c27', .02); box(4.6, 1.42, B + .54, .86, .5, .01, '#1d5f74', 0, emit=True); box(4.6, 1.08, B + .5, .1, .14, .1, '#141c27', .01); box(4.6, 1.03, B + .9, .7, .03, .22, '#e8ecee', .01)
    chair(4.7, B + 1.75, math.pi, '#2c7cb4', '#22303c')
    for i, c in enumerate(['#c23f2f', '#e2a93a', '#1f7f8f', '#5b4a86']): box(5.5, 1.06 + i * .06, B + .6, .34, .055, .26, c, .004, (0, .1 * i, 0))
    cyl(-.2, .012, 1.0, 1.7, 1.7, .02, '#2a6d7c', 48); cyl(-.2, .02, 1.0, 1.42, 1.42, .02, '#3f97a4', 48); cyl(-.2, .028, 1.0, .8, .8, .02, '#e6d9b8', 40)
    plant(6.2, B + 1.1, 1.3); plant(.6, B + .4, .9)
    blob(-5.4, .2, 1.4, .22, '#d9702a'); box(5.9, .2, .4, .6, .4, .5, '#c98f52', .01, (0, .3, 0))
    world('#ffe9cf', .9)
    light('AREA', -1.0, 2.4, B + .5, 170, (.85, .95, 1), 2, (0, 0, 2)); light('AREA', 0, 3.9, 4.5, 380, (1, .92, .8), 5, (0, 1, -2)); light('SPOT', 5, 3.9, 5, 700, (1, .86, .66), .35, (-3, .5, -2.5), 1.3)

def shop():
    H, B = 4.4, -4.6
    box(0, -.06, 0, 22, .1, 16, '#8fa3a8', 0)
    for i in range(22):
        for j in range(15): box(-10.5 + i, -.006, -7 + j, .985, .02, .985, ['#dfe4df', '#c9d3d2'][(i + j) % 2], 0)
    for i in range(14): box(-9.75 + i * 1.5, H / 2, B - .1, 1.485, H, .2, '#e9dcc0', 0)
    box(0, H / 2, B - .1, 21, H, .04, '#a4937a', 0); box(0, 3.75, B + .04, 21, .5, .06, '#0f6e8e', .01); box(0, 3.44, B + .05, 21, .08, .06, '#e3b24a', .01)
    for s in (-1, 1): box(s * 10.5, H / 2, 1, .2, H, 14, '#cbbfa8', 0)
    box(0, H + .1, 1, 22, .2, 14, '#e6e2d6', 0)
    for x in range(-8, 9, 4):
        for z in (-2.2, 1.2): box(x, H - .03, z, 2.2, .06, .3, '#f6fdff', 0, emit=True)
    def rack(x, z, ry, mode, seed, L=5):
        random.seed(seed); place(x, 0, z, ry); T = .24 + L * .62
        box(0, T / 2, -.3, 2.4, T, .05, '#cfd6d4', 0)
        for a in (-1, 1): box(a * 1.2, T / 2, 0, .06, T, .66, '#49606c', .01)
        for l in range(L):
            y = .16 + l * .62; box(0, y, 0, 2.36, .05, .62, '#eef1ee', .008); box(0, y, .32, 2.36, .08, .02, '#d9562f' if mode == 'goods' else '#0f8fb4', 0)
            for q in range(10):
                xx = -1.03 + q * .229
                for zz in (.16, -.1):
                    if mode == 'water': bottle(xx, y + .02, zz, 1.15)
                    elif mode == 'last' and l == L - 1 and q > 2: bottle(xx, y + .02, zz, 1.15)
                    elif mode == 'goods':
                        if random.random() < .06: continue
                        k = (l + q // 4 + seed) % 3; c = ['#c8332c', '#2b815a', '#e2a93a', '#7763a8', '#1f7f8f'][(q // 2 + l) % 5]
                        if k == 0: can(xx, y + .02, zz, c); can(xx, y + .25, zz, c)
                        elif k == 1: box(xx, y + .24, zz, .2, .42, .16, c, .008); box(xx, y + .27, zz + .083, .13, .14, .006, '#efe5cf', 0)
                        else: apple(xx, y + .02, zz, ['#c8332c', '#e2a93a', '#7fae3a'][(q // 3) % 3]); apple(xx + .05, y + .13, zz, ['#c8332c', '#e2a93a', '#7fae3a'][(q // 3) % 3])
            if mode in ('empty', 'last') and random.random() < .6: box(random.uniform(-.9, .9), y + .03, .1, .2, .01, .14, '#d8c9a0', 0, (0, random.random(), 0))
        place()
    for x in (-7.6, -5.15): rack(x, B + .4, 0, 'water', int(x * 3) + 40)
    rack(-1.2, B + .4, 0, 'empty', 7); rack(1.25, B + .4, 0, 'last', 8); rack(3.7, B + .4, 0, 'empty', 9); rack(7.6, B + .4, 0, 'goods', 10)
    rack(-9.6, -.8, 1.3, 'goods', 3); rack(9.6, -.8, -1.3, 'goods', 4); rack(9.4, 1.9, -1.3, 'goods', 6)
    # hanging signs, a till and a trolley of nothing
    for x, c in ((-6.4, '#0f8fb4'), (1.2, '#0f8fb4'), (7.6, '#d9562f')):
        box(x, 3.55, B + 1.5, 1.7, .5, .06, c, .02); [cyl(x + s * .7, 4.05, B + 1.5, .012, .012, .7, '#49606c', 6) for s in (-1, 1)]
        if c == '#0f8fb4': cyl(x, 3.52, B + 1.55, .13, .13, .02, '#f4fbff', 20, (math.pi / 2, 0, 0)); cyl(x, 3.66, B + 1.55, .1, .004, .02, '#f4fbff', 3)
        else: cyl(x, 3.55, B + 1.55, .15, .15, .02, '#f4fbff', 20, (math.pi / 2, 0, 0))
    box(5.6, .5, -.9, 2.2, 1.0, .8, '#0f6e8e', .03); box(5.6, 1.02, -.9, 2.3, .06, .9, '#eef1ee', .015); box(6.3, 1.28, -.95, .42, .36, .3, '#1a2430', .03)
    world('#f2f6f2', 1.0)
    light('AREA', -4, H - .15, -.8, 330, (1, .98, .92), 3, (-5, 0, -2)); light('AREA', 4, H - .15, -.8, 330, (1, .98, .92), 3, (3, 0, -2)); light('AREA', 0, 3, 7, 520, (1, .95, .85), 5, (0, 1, B))

def closet():
    H, B = 3.6, -2.4
    box(0, -.06, 0, 9, .1, 12, '#1a2430', 0)
    for i in range(9):
        for j in range(11): box(-4 + i, -.006, -5 + j, .985, .02, .985, ['#46566a', '#3d4c60'][(i + j) % 2], 0)
    for i in range(6): box(-3.75 + i * 1.5, H / 2, B - .1, 1.485, H, .2, '#4c5a78', 0)
    box(0, H / 2, B - .1, 9, H, .04, '#1a2430', 0)
    for s in (-1, 1): box(s * 4, H / 2, 1, .2, H, 12, '#43506c', 0)
    box(0, H + .1, 1, 9, .2, 12, '#3a465c', 0)
    random.seed(12)
    for x in (-2.7, -.35):
        for a in (-1, 1): box(x + a * 1.08, 1.3, B + .35, .06, 2.6, .5, '#7a5a38', .008)
        for l in range(4):
            y = .2 + l * .72; box(x, y, B + .35, 2.2, .05, .52, '#94703f', .008); q = -1
            while q < .75:
                w = .3 + random.random() * .3; h = .25 + random.random() * .3; box(x + q + w / 2, y + .03 + h / 2, B + .35, w, h, .38, random.choice(['#a8783f', '#96683a', '#b88a50', '#5d6f80']), .01); box(x + q + w / 2, y + .03 + h / 2, B + .545, w * .16, h, .006, '#d8c08c', 0); q += w + .07
    for i, (x, c) in enumerate(((1.5, '#d9562f'), (1.85, '#2c7cb4'), (2.2, '#e2a93a'))): cyl(x, 1.1, B + .18 + i * .03, .02, .02, 2.0, '#a8783f', 8, (-.08, 0, .05)); box(x + .04, .14, B + .3, .36, .24, .1, c, .02)
    cyl(3.0, .25, B + .6, .3, .22, .5, '#c23f2f', 24); cyl(3.0, .505, B + .6, .27, .27, .01, '#5d2018', 24)
    for x, z in ((-3.3, -.5), (3.2, -.4)): box(x, .3, z, .8, .6, .6, '#a8783f', .01, (0, .3 * x / 3, 0)); box(x, .3, z, .12, .61, .61, '#d8c08c', 0, (0, .3 * x / 3, 0))
    box(0, .1, .35, 3.4, .16, 1.3, '#6b7f96', .06); box(-1.35, .24, .35, .55, .16, .9, '#d9dfe6', .06)
    world('#3b5a92', .5)
    light('AREA', 0, 3.2, 3.5, 60, (.45, .62, 1), 3, (0, 0, -1)); light('SPOT', 3.6, 2.4, 4.5, 260, (1, .72, .4), .1, (.4, 0, -.2), .5)

{'bus': bus, 'room': room, 'shop': shop, 'closet': closet, 'home': home, 'street': street, 'store': store}[NAME]()

def to_object(bm, name, emit):
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me)
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    col = nt.nodes.new('ShaderNodeVertexColor'); col.layer_name = 'Col'
    sh = nt.nodes.new('ShaderNodeEmission' if emit else 'ShaderNodeBsdfDiffuse')
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(col.outputs[0], sh.inputs[0]); nt.links.new(sh.outputs[0], out.inputs[0])
    if emit: sh.inputs[1].default_value = 1.6
    me.materials.append(mat)
    return ob, nt

ob, nt = to_object(lit, 'lit', False)
ob2, _ = to_object(glow, 'glow', True)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0008, area_weight=0)
bpy.ops.object.mode_set(mode='OBJECT')
print(NAME, 'triangles', len(ob.data.polygons), flush=True)

# bake light only; flat colours stay crisp as vertex colours
img = bpy.data.images.new('bake', RES, RES, float_buffer=True)
tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; nt.nodes.active = tex
scene.render.engine = 'CYCLES'; c = scene.cycles
c.device, c.samples, c.max_bounces, c.diffuse_bounces, c.use_denoising = 'CPU', SPP, 4, 3, False
c.sample_clamp_indirect = 3
scene.render.bake.margin = 10
bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True)
px = np.empty(RES * RES * 4, np.float32); img.pixels.foreach_get(px)
rgb = np.clip(px.reshape(RES, RES, 4)[::-1, :, :3] / 2, 0, 1)  # stored at half range
print('light mean/p99', rgb.mean() * 2, np.percentile(rgb, 99) * 2)
srgb = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055)
im = Image.fromarray((srgb * 255 + .5).astype(np.uint8))
im = im.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(.8))
im.save(os.path.join(OUT, NAME + '.jpg'), quality=95, subsampling=0)

def dump(ob, uv):
    me = ob.data; n = len(me.loops)
    vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)[vi][:, [0, 2, 1]] * np.array([1, 1, -1], np.float32)
    col = np.empty(n * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', col)
    parts = [co, col.reshape(-1, 4)[:, :3]]
    if uv:
        u = np.empty(n * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', u); parts.append(u.reshape(-1, 2))
    np.concatenate(parts, 1).astype(np.float32).tofile(os.path.join(OUT, f'{NAME}.{ob.name}.bin'))
dump(ob, True); dump(ob2, False)
