"""Render Episode 1 frames (stop-motion 10 fps) with the clay cast.
python episode3.py <outdir> [start_frame end_frame] [percent]
"""
import sys, os, math, importlib.util, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUTDIR = sys.argv[1]; F0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; F1 = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
PCT = int(sys.argv[4]) if len(sys.argv) > 4 else 100
sys.argv = ['clay_cast.py', '/tmp/unused.png', '50', 'lib']
spec = importlib.util.spec_from_file_location('cc', os.path.join(HERE, 'clay_cast.py')); cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
import bpy, bmesh
from mathutils import Vector
import plan
sc = cc.sc; mat = cc.mat; E = cc.empty; ell = cc.ellipsoid; V = Vector
os.makedirs(OUTDIR, exist_ok=True)

# ------------------------------------------------------------------ world
cc.stage('#0d0710')
sc.cycles.samples = 8
sc.render.resolution_x = 540; sc.render.resolution_y = 960; sc.render.resolution_percentage = PCT
sc.render.image_settings.file_format = 'PNG'

def box(name, c, s, m, parent=None, rot=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x * s[0] + c[0], v.co.y * s[1] + c[1], v.co.z * s[2] + c[2]))
    o = cc.to_obj(name, bm, m, False, parent); o.rotation_euler[2] = math.radians(rot); return o

# floor + walls
box('floor', (0, 0, -.05), (30, 30, .1), mat('#120a14', .22, coat=.3))
box('wall', (0, 4.2, 4), (24, .2, 9), mat('#4a0f1c', .8))
for i in range(-6, 7):
    col = '#ff2a3d' if i % 2 == 0 else '#ffb020'
    box('bar', (i * 1.25, 4.0, 3.6), (.09, .05, 6), mat(col, .3, emit=col))
box('ceil_ring', (0, 3.5, 7.2), (14, .1, .1), mat('#ff2a3d', .3, emit='#ff2a3d'))
box('stage', (0, -.2, .04), (6.4, 3.6, .08), mat('#1d1424', .15, coat=.8))
box('stage_trim', (0, -2.02, .08), (6.4, .05, .04), mat('#ffb020', .2, emit='#ffb020'))

PODS = {'BIGRON': -1.15, 'DALE': 0.0, 'PRIYA': 1.15}
PCOL = {'BIGRON': '#d62839', 'DALE': '#f2c230', 'PRIYA': '#1f9fa8', 'MAX': '#9b4dca'}
for n, x in PODS.items():
    box('pod', (x, -.18, .52), (.82, .5, 1.04), mat('#1c1527', .25, coat=.6)); box('podtop', (x, -.18, 1.06), (.9, .56, .04), mat('#2a2238', .2, coat=.8))
    box('podstrip', (x, -.44, .6), (.7, .02, .08), mat(PCOL[n], .4, emit=PCOL[n]))
MAXPOS = (-2.15, -1.05)
box('lect', (MAXPOS[0], MAXPOS[1] - .12, .52), (.82, .5, 1.04), mat('#1c1527', .25, coat=.6)); box('lecttop', (MAXPOS[0], MAXPOS[1] - .12, 1.06), (.9, .56, .04), mat('#2a2238', .2, coat=.8))
box('lectstrip', (MAXPOS[0], MAXPOS[1] - .38, .6), (.7, .02, .08), mat(PCOL['MAX'], .4, emit=PCOL['MAX']))

# lights
KEY = cc.light('key', (1.5, -4, 3.6), (0, 0, 1.5), 230, 3.5); RIM1 = cc.light('rim1', (-3.5, 2.5, 3), (0, 0, 1.5), 600, 2.5, (1, .25, .35)); RIM2 = cc.light('rim2', (3.5, 2.5, 3), (0, 0, 1.5), 500, 2.5, (.4, .5, 1))
FILL = cc.light('fill', (-1.5, -4, 2), (0, 0, 1.5), 40, 4, (1, .9, .85))
FIRE = cc.light('fire', (2.9, -1.4, .8), (2.9, -.6, 1), 0, 1, (1, .45, .1))
cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; CAM = bpy.data.objects.new('cam', cd); sc.collection.objects.link(CAM); sc.camera = CAM
def cam_to(loc, tgt, lens, roll=0):
    CAM.location = loc; cd.lens = lens
    q = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y'); e = q.to_euler(); e.rotate_axis('Z', 0); CAM.rotation_euler = e
    if roll: CAM.rotation_euler.rotate_axis('Y', math.radians(roll)) if False else None

# ------------------------------------------------------------------ cast
CH = {}
posx = {'MAX': MAXPOS, 'BIGRON': (PODS['BIGRON'], 0), 'DALE': (PODS['DALE'], 0), 'PRIYA': (PODS['PRIYA'], 0)}
YAW = {'MAX': 14, 'BIGRON': 0, 'DALE': 0, 'PRIYA': 0}
for n in ('MAX', 'BIGRON', 'DALE', 'PRIYA'):
    CH[n] = cc.make(n, cc.CAST[n], loc=(posx[n][0], posx[n][1], 0), yaw=YAW[n])
HOME = {n: (posx[n][0], posx[n][1], 0) for n in CH}

MOOD = {
    'neutral': dict(brow=0, tilt=0, lid=.78, smile=.1, open=0),
    'smug': dict(brow=.25, tilt=-.25, lid=.6, smile=.75, open=0),
    'happy': dict(brow=.5, tilt=.1, lid=.95, smile=1, open=.35),
    'host': dict(brow=.45, tilt=.05, lid=.95, smile=.8, open=.15),
    'worry': dict(brow=.45, tilt=.9, lid=1, smile=-.4, open=0),
    'shock': dict(brow=1, tilt=.3, lid=1, smile=-.2, open=.8),
    'angry': dict(brow=-.2, tilt=-.9, lid=.6, smile=-.6, open=0),
    'sad': dict(brow=.1, tilt=1, lid=.55, smile=-.8, open=0),
    'scream': dict(brow=1, tilt=.8, lid=1, smile=-.5, open=1),
    'think': dict(brow=.2, tilt=0, lid=.6, smile=-.1, open=0, brow_asym=.6),
    'cocky': dict(brow=.3, tilt=-.4, lid=.55, smile=.9, open=.1),
}
ARMS = {
    'rest': ({'L': (6, 7), 'R': (6, 7)}, {'L': 14, 'R': 14}),
    'podium': ({'L': (36, 9), 'R': (36, 9)}, {'L': 62, 'R': 62}),
    'cheer': ({'L': (155, 22), 'R': (155, 22)}, {'L': 25, 'R': 25}),
    'shock': ({'L': (55, 22), 'R': (55, 22)}, {'L': 108, 'R': 108}),
    'present': ({'L': (36, 9), 'R': (40, 78)}, {'L': 62, 'R': 12}),
    'welcome': ({'L': (35, 70), 'R': (35, 70)}, {'L': 15, 'R': 15}),
    'point': ({'L': (36, 9), 'R': (92, 8)}, {'L': 62, 'R': 6}),
    'clap': ({'L': (48, 4), 'R': (48, 4)}, {'L': 100, 'R': 100}),
    'shrug': ({'L': (14, 38), 'R': (14, 38)}, {'L': 75, 'R': 75}),
    'slump': ({'L': (0, 4), 'R': (0, 4)}, {'L': 6, 'R': 6}),
    'stocks': ({'L': (88, 12), 'R': (88, 12)}, {'L': 0, 'R': 0}),
    'ask': ({'L': (36, 9), 'R': (70, 30)}, {'L': 62, 'R': 120}),
}

def lerp(a, b, k): return a + (b - a) * k
def blend_mood(a, b, k):
    A, B = dict(MOOD[a]), dict(MOOD[b]); out = {}
    for key in set(A) | set(B): out[key] = lerp(A.get(key, 0), B.get(key, 0), k)
    return out

SPEAK = {}  # name -> list of (t0,t1) absolute
for s in plan.SHOTS:
    for (a, b, txt, who) in s['caps_abs']: SPEAK.setdefault(who, []).append((a, b))
def speaking(n, T): return any(a <= T <= b for a, b in SPEAK.get(n, []))

def setc(n, T, mood='neutral', arms='rest', head=(0, 0, 0), look=(0, 0), blink=None, mood2=None, k=0, bob=0, talk=None, shake=0, extra=None, pos=None):
    C = CH[n]; P = cc.CAST[n]
    m = blend_mood(mood, mood2, k) if mood2 else dict(MOOD[mood])
    sp = talk if talk is not None else speaking(n, T)
    if sp: m['open'] = max(m.get('open', 0), .12 + .38 * abs(math.sin(T * 17.0) * math.cos(T * 7.3)) + .1 * abs(math.sin(T * 31)))
    if blink is None: blink = 1 if (int(T * 10) % 37 == 5) else 0
    if extra: m.update(extra)
    cc.expr(C, P, brow=m.get('brow', 0), tilt=m.get('tilt', 0), lid=m.get('lid', .78), smile=m.get('smile', 0), open=m.get('open', 0), look=look, brow_asym=m.get('brow_asym', 0), blink=blink)
    ua, fa = ARMS[arms]; cc.pose(C, ua=ua, fa=fa)
    C.hp.rotation_euler = (math.radians(head[0]), math.radians(head[1]), math.radians(head[2]))
    h = pos or HOME[n]; r = random.Random(int(T * 10) + sum(map(ord, n)))
    C.root.location = (h[0] + (r.uniform(-1, 1) * shake), h[1] + bob * .0 + (r.uniform(-1, 1) * shake), h[2] + bob)

def where(n, loc=None, yaw=None, scale=None):
    C = CH[n]
    if loc: C.root.location = loc
    if yaw is not None: C.root.rotation_euler = (0, 0, math.radians(yaw))
    if scale is not None: C.root.scale = scale

def allobjs(o, out=None):
    out = [] if out is None else out; out.append(o)
    for c in o.children: allobjs(c, out)
    return out
def vis(o, on):
    for x in allobjs(o): x.hide_render = not on; x.hide_viewport = not on

# ------------------------------------------------------------------ devices
BRONZE = mat('#b07a2a', .3, metal=1); DARKB = mat('#5a3a12', .45, metal=1); IRON = mat('#2a2d33', .4, metal=1); WOOD = mat('#6b4423', .75); STONE = mat('#2b2530', .6)
DEV = {}
def cone(name, m, parent, loc, rot, r1=.022, depth=.3):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=r1, radius2=.002, depth=depth)
    for v in bm.verts: v.co.z += depth / 2
    o = cc.to_obj(name, bm, m, True, parent); o.location = loc; o.rotation_euler = rot; return o


def build_bull():
    r = E('BULL', (2.95, -.9, 0)); r.rotation_euler[2] = math.radians(-8)
    box('plinth', (0, 0, .08), (3.2, 1.7, .16), STONE, r)
    ell('body', (0, 0, 1.05), (1.0, .56, .6), BRONZE, r, 32); ell('hump', (-.55, 0, 1.55), (.42, .34, .3), BRONZE, r, 24)
    ell('head', (-1.05, 0, 1.28), (.5, .36, .38), BRONZE, r, 28); ell('snout', (-1.5, 0, 1.15), (.24, .22, .18), BRONZE, r, 20)
    for s in (-1, 1):
        ell('nos', (-1.7, s * .08, 1.18), (.03, .03, .035), mat('#0a0603', .9), r, 10)
        ell('eye', (-1.25, s * .3, 1.42), (.07, .05, .06), mat('#f6ecd0', .3, emit='#ffb020'), r, 12)
        cc.tube('horn', [V((-1.0, s * .28, 1.55)), V((-1.02, s * .5, 1.72)), V((-1.1, s * .62, 1.98)), V((-1.2, s * .52, 2.12))], .045, BRONZE, r, 8)
        ell('ear', (-.82, s * .42, 1.5), (.12, .06, .06), BRONZE, r, 12)
        for lx in (-.7, .7):
            box('leg', (lx, s * .3, .5), (.26, .2, .66), BRONZE, r)
    cc.tube('tail', [V((1.0, 0, 1.2)), V((1.3, 0, 1.0)), V((1.38, 0, .6))], .035, BRONZE, r, 6)
    hinge = E('hinge', (.45, -.55, .72), r)
    dr = box('door', (-.4, -.0, .35), (.8, .06, 1.0), DARKB, hinge)
    box('doorframe', (0, -.552, 1.07), (1.0, .02, 1.2), mat('#2a1a08', .6), r)
    for k in (-1, 1): ell('rivet', (-.4 + k * .3, -.07, .6), (.03, .03, .03), BRONZE, hinge, 8)
    glow = ell('fire', (0, 0, .42), (.9, .5, .12), mat('#ff5a10', .3, emit='#ff5a10'), r, 16)
    ell('fire2', (0, 0, .5), (.6, .35, .18), mat('#ffc030', .3, emit='#ffc030'), r, 16)
    DEV['BULL'] = dict(root=r, hinge=hinge, glow=[o for o in r.children if o.name.startswith('fire')]); return r

def build_stocks():
    r = E('STOCKS', (2.95, -.9, 0)); r.rotation_euler[2] = math.radians(-8)
    box('dais', (0, 0, .1), (2.6, 1.7, .2), WOOD, r)
    for sx in (-.78, .78): box('post', (sx, -.2, 1.0), (.14, .14, 1.7), WOOD, r)
    box('board_lo', (0, -.2, 1.2), (1.7, .1, .16), WOOD, r); box('board_hi', (0, -.2, 1.36), (1.7, .1, .16), mat('#5a371c', .75), r)
    box('beam', (0, -.2, 1.92), (1.8, .14, .14), WOOD, r)
    for hx in (-.45, .45): box('hold', (hx, -.265, 1.285), (.17, .02, .17), mat('#0b0705', .9), r)
    box('hold_c', (0, -.265, 1.285), (.26, .02, .24), mat('#0b0705', .9), r)
    DEV['STOCKS'] = dict(root=r); return r

def build_maiden():
    r = E('MAIDEN', (2.95, -.9, 0)); r.rotation_euler[2] = math.radians(-8)
    box('base', (0, 0, .08), (1.8, 1.2, .16), STONE, r)
    secs = [(.16, .3, .24, 0), (.5, .44, .33, 0), (1.1, .52, .38, 0), (1.7, .44, .31, 0), (2.1, .27, .21, 0), (2.24, .06, .06, 0)]
    def half(front):
        bm = bmesh.new(); rings = []; n = 32
        for (z, a, b, cy) in secs: rings.append([bm.verts.new((x, y, z)) for (x, y) in cc.superellipse(a, b, n)])
        for r0, r1 in zip(rings, rings[1:]):
            for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=front, clear_outer=not front)
        be = [e for e in bm.edges if e.is_boundary]
        if be: bmesh.ops.holes_fill(bm, edges=be, sides=0) if False else bmesh.ops.triangle_fill(bm, edges=be, use_beauty=True)
        return bm
    back = cc.to_obj('back', half(False), IRON, False, r)
    for p in back.data.polygons: p.use_smooth = True
    hinge = E('hinge', (-.52, -.02, 0), r)
    door = cc.to_obj('door', half(True), IRON, False, hinge)
    for p in door.data.polygons: p.use_smooth = True
    door.location = (.52, 0, 0)
    sp = mat('#c9ccd2', .25, metal=1); rr = random.Random(4)
    for k in range(40):
        z = rr.uniform(.45, 2.0); w = max(.08, .42 * (1 - ((z - 1.1) / 1.1) ** 2)); x = rr.uniform(-w, w)
        cone('spk', sp, r, (x, .05, z), (math.radians(90), 0, 0), .016, .2)
        cone('spd', sp, hinge, (x + .52, -.05, z), (math.radians(-90), 0, 0), .016, .2)
    for z in (.7, 1.0, 1.3): ell('eyebolt', (0, -.37, z), (.02, .02, .02), mat('#4a4e58', .3, metal=1), r)
    DEV['MAIDEN'] = dict(root=r, hinge=hinge); return r

build_bull(); build_stocks(); build_maiden()

# interior props for scream close-ups (hidden unless used)
INS = {}
def build_inside():
    sp = mat('#c9ccd2', .25, metal=1)
    r = E('INS', (0, 0, 0)); box('wall_b', (0, .75, 1.6), (3, .05, 3), mat('#3a2208', .4, metal=1), r); INS['bull'] = r
    r2 = E('INS2', (0, 0, 0)); box('wall_m', (0, .75, 1.6), (3, .05, 3), mat('#1a1214', .6), r2)
    for sx in (-.36, .36):
        for k in range(10):
            for j in range(4):
                cone('sp', sp, r2, (sx, -.12 - (k % 5) * .1, 1.3 + j * .17 + (k // 5) * .08), (0, math.radians(90 if sx < 0 else -90), 0), .02, .22)
    INS['maiden'] = r2
build_inside()

# food + splats for the stocks
FOOD = []
for i in range(14):
    col = ('#c0281c', '#7bb03a', '#e8c93a', '#6b4a22')[i % 4]
    o = ell('food', (0, 0, 0), (.07, .07, .07), mat(col, .5), None, 12); FOOD.append(o)
SPLAT = []
for i in range(10):
    col = ('#b02418', '#e8c93a', '#6b8a2a', '#8a5a2a')[i % 4]
    o = ell('splat', (0, 0, 0), (.02, .008, .02), mat(col, .45), None, 10); SPLAT.append(o)
STEAM = [ell('steam', (0, 0, 0), (.1, .1, .1), mat('#d8d8dc', .9), None, 10) for _ in range(10)]

def reset():
    for n in CH: where(n, HOME[n], YAW[n], (1, 1, 1)); [setattr(o, 'hide_render', False) for o in allobjs(CH[n].root)]
    for d in DEV.values():
        vis(d['root'], False)
    for o in INS.values(): vis(o, False)
    for o in FOOD + SPLAT + STEAM: o.hide_render = True
    FIRE.data.energy = 0; KEY.data.energy = 230; RIM1.data.energy = 500; RIM2.data.energy = 420; FILL.data.energy = 40
    DEV['BULL']['hinge'].rotation_euler = (0, 0, 0); DEV['MAIDEN']['hinge'].rotation_euler = (0, 0, 0)

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def contestants(T, moods=None, arms=None, skip=(), **kw):
    for n in ('BIGRON', 'DALE', 'PRIYA'):
        if n in skip: continue
        setc(n, T, (moods or {}).get(n, 'neutral'), (arms or {}).get(n, 'podium'), **kw)

CU = lambda n, dx=.15, dy=-1.45, z=1.66, lens=85, tz=1.6: ((HOME[n][0] + dx, HOME[n][1] + dy, z), (HOME[n][0], HOME[n][1], tz), lens)
DEVLOC = (2.95, -.9)

def shot_cold(T, t, d):
    for m_ in ('MAX', 'BIGRON', 'DALE'): [setattr(o, 'hide_render', True) for o in allobjs(CH[m_].root)]
    vis(INS['bull'], True); n = 'PRIYA'; setc(n, T, 'scream', 'shock', shake=.006, talk=True, extra=dict(open=1), pos=(0, 0, 0))
    FIRE.location = (.4, -1.2, 1.3); FIRE.data.energy = 70 + 30 * math.sin(T * 40); KEY.data.energy = 0; FILL.data.energy = 25; RIM1.data.energy = 60; RIM2.data.energy = 0
    FIRE.rotation_euler = (V((0, 0, 1.6)) - V(FIRE.location)).to_track_quat('-Z', 'Y').to_euler()
    cam_to((.1 + .02 * t, -1.2 - .1 * t, 1.66), (0, 0, 1.62), 85)

def shot_logo(T, t, d):
    contestants(T, moods={'BIGRON': 'smug', 'DALE': 'neutral', 'PRIYA': 'smug'}); setc('MAX', T, 'host', 'welcome', talk=False)
    k = t / d; cam_to((0 + .1 - .3 * k, -6.4 + .8 * k, 1.9), (-.3, 0, 1.45), 46)

def shot_max(T, t, d, arms=None):
    contestants(T, moods={'BIGRON': 'smug', 'DALE': 'neutral', 'PRIYA': 'smug'}, talk=False)
    ar = arms or ('welcome' if t < 2.3 else 'present')
    setc('MAX', T, 'host', ar, head=(0, 3 * math.sin(T * 3), 6 * math.sin(T * 2)))
    k = t / d; mx, my = MAXPOS
    cam_to((mx + .85 - .15 * k, my - 2.1 + .15 * k, 1.72), (mx - .02, my, 1.56), 85)

def shot_meet(T, t, d):
    idx = min(2, int(t // 2)); n = ('BIGRON', 'DALE', 'PRIYA')[idx]; lt = t - idx * 2
    mood = {'BIGRON': 'cocky', 'DALE': 'worry', 'PRIYA': 'smug'}[n]
    contestants(T, moods={n: mood}, talk=False); setc('MAX', T, 'host', 'present')
    setc(n, T, mood, 'podium', head=(0, 4 * math.sin(T * 2.5), 5 * math.sin(T * 1.7)), look=(.3, 0))
    loc, tgt, lens = CU(n, .1 + .05 * lt, -1.4 + .1 * lt); cam_to(loc, tgt, lens)

def shot_device(T, t, d, R):
    contestants(T, talk=False); setc('MAX', T, 'host', 'point')
    dv = DEV[R['dev']]; vis(dv['root'], True)
    if R['dev'] == 'BULL':
        FIRE.location = (2.5, -2.0, .9); FIRE.data.energy = 180 + 120 * math.sin(T * 30); FIRE.rotation_euler = (V((2.8, -.9, .9)) - V(FIRE.location)).to_track_quat('-Z', 'Y').to_euler()
    k = t / d; cam_to((1.0 + .5 * k, -4.4 + .3 * k, 1.5), (2.9, -.9, 1.2), 42)

def shot_question(T, t, d, R):
    contestants(T, moods={'BIGRON': 'think', 'DALE': 'worry', 'PRIYA': 'think'}, talk=False)
    setc('MAX', T, 'host', 'present', head=(0, 2 * math.sin(T * 3), 5 * math.sin(T * 2)))
    mx, my = MAXPOS; k = t / d
    cam_to((mx + .85 - .1 * k, my - 2.1, 1.72), (mx - .02, my, 1.56), 85)

def shot_lock(T, t, d, R):
    idx = min(2, int(t // 1.1)); n = ('BIGRON', 'DALE', 'PRIYA')[idx]; lt = t - idx * 1.1
    contestants(T, talk=False)
    pick = R['picks'][n]; right = pick == R['correct']
    setc(n, T, 'worry' if lt < .6 else 'cocky', 'podium', head=(3, 0, 8 * math.sin(T * 5)), look=(math.sin(T * 4) * .6, 0))
    loc, tgt, lens = CU(n, .12, -1.35 + .1 * lt, tz=1.6); cam_to(loc, tgt, lens)

def shot_answer(T, t, d, R):
    lo = R['loser']; winners = [n for n in ('BIGRON', 'DALE', 'PRIYA') if n != lo and R['picks'][n] == R['correct']]
    losers = [n for n in ('BIGRON', 'DALE', 'PRIYA') if R['picks'][n] != R['correct']]
    mood = {}; arms = {}
    for n in ('BIGRON', 'DALE', 'PRIYA'):
        win = R['picks'][n] == R['correct']
        if t < 1.2: mood[n] = 'worry'; arms[n] = 'podium'
        else: mood[n] = 'happy' if win else 'shock'; arms[n] = 'cheer' if win else 'shock'
    contestants(T, moods=mood, arms=arms, talk=False)
    setc('MAX', T, 'host', 'present' if t < 1.2 else 'cheer', head=(0, 0, 6 * math.sin(T * 3)))
    if t < 1.2:
        mx, my = MAXPOS; cam_to((mx + .85, my - 2.1, 1.72), (mx - .02, my, 1.56), 85)
    else:
        n = lo; loc, tgt, lens = CU(n, .12, -1.45 + .08 * (t - 1.2), tz=1.55); cam_to(loc, tgt, lens)

def shot_punish(T, t, d, R):
    lo = R['loser']; dev = R['dev']; dv = DEV[dev]; vis(dv['root'], True)
    others = [n for n in ('BIGRON', 'DALE', 'PRIYA')]
    contestants(T, moods={n: ('happy' if R['picks'][n] == R['correct'] else 'worry') for n in others}, arms={n: 'clap' if R['picks'][n] == R['correct'] else 'podium' for n in others}, talk=False)
    setc('MAX', T, 'host', 'point', talk=(5.3 <= t <= 7.0))
    dx, dy = DEVLOC; L = CH[lo]
    # phase A 0-1.8: loser at the door; B 1.8-3.4: shut + torture; C 3.4-5.6: inside CU; D 5.6-7: aftermath
    if t < 1.8:
        if dev == 'BULL': dv['hinge'].rotation_euler[2] = math.radians(-95 * ease(t / .8)); where(lo, (dx - .15, dy - 1.5, 0), -8)
        elif dev == 'MAIDEN': dv['hinge'].rotation_euler[2] = math.radians(105 * ease(t / .8)); where(lo, (dx - .6, dy - 1.7, 0), 5)
        else: where(lo, (dx, dy + .05, 0), 0)
        L.root.location = (L.root.location.x, L.root.location.y, 0)
        pp = (dx, dy + .05, 0) if dev == 'STOCKS' else ((dx - .15, dy - 1.5, 0) if dev == 'BULL' else (dx - .6, dy - 1.7, 0))
        setc(lo, T, 'worry' if t < 1.0 else 'scream', 'shock' if dev != 'STOCKS' else 'stocks', head=(0, 0, 4 * math.sin(T * 9)), pos=pp)
        cam_to((1.5, -4.2, 1.55), (dx - .1, dy - 1.0, 1.35), 55)
    elif t < 3.4:
        k = (t - 1.8) / 1.6
        if dev == 'BULL':
            dv['hinge'].rotation_euler[2] = math.radians(-95 * (1 - ease(k * 3)))
            L.root.hide_render = True; [setattr(o, 'hide_render', True) for o in allobjs(L.root)]
            FIRE.location = (dx - .5, dy - 1.6, .6); FIRE.data.energy = 300 + 150 * math.sin(T * 35)
            dv['root'].location = (dx + random.Random(int(T * 10)).uniform(-.012, .012) * k * 3, dy, 0)
            for i, o in enumerate(STEAM):
                o.hide_render = False; ph = (t * .8 + i * .17) % 1; o.location = (dx - 1.65 * math.cos(math.radians(8)) + .05 * i, dy - .1, 1.2 + 1.4 * ph); o.scale = (.25 + .5 * ph, .25 + .5 * ph, .25 + .5 * ph)
        elif dev == 'MAIDEN':
            dv['hinge'].rotation_euler[2] = math.radians(105 * (1 - ease(k * 3)))
            [setattr(o, 'hide_render', True) for o in allobjs(L.root)]
        else:
            setc(lo, T, 'scream', 'stocks', head=(8, 0, 5 * math.sin(T * 13)), talk=True, pos=(dx, dy + .05, 0))
            FOODT(T, t - 1.8, lo, dx, dy)
        cam_to((1.4 + .25 * math.sin(T * 40) * (dev != 'STOCKS') * .05, -4.7, 1.6), (dx, dy - .5, 1.3), 40)
        if dev == 'STOCKS': cam_to((dx - .15, dy - 2.0, 1.62), (dx, dy, 1.5), 60)
    elif t < 5.6:
        k = (t - 3.4) / 2.2
        vis(DEV[dev]['root'], False)
        for n in others:
            if n != lo: [setattr(o, 'hide_render', True) for o in allobjs(CH[n].root)]
        [setattr(o, 'hide_render', True) for o in allobjs(CH['MAX'].root)]
        if dev == 'STOCKS':
            vis(dv['root'], True); setc(lo, T, 'scream' if t < 4.6 else 'sad', 'stocks', head=(8, 0, 4 * math.sin(T * 11)), talk=t < 4.6, pos=(dx, dy + .05, 0))
            FOODT(T, t - 1.8, lo, dx, dy, close=True); [setattr(o, 'hide_render', False) for o in allobjs(CH[lo].root)]
            cam_to((dx + .08, dy - 1.3, 1.64), (dx, dy, 1.6), 85)
        else:
            [setattr(o, 'hide_render', False) for o in allobjs(L.root)]
            if dev == 'BULL':
                vis(INS['bull'], True); FIRE.location = (0.0, -.9, .9); FIRE.data.energy = 110 + 50 * math.sin(T * 38); KEY.data.energy = 0; FILL.data.energy = 25; RIM1.data.energy = 0; RIM2.data.energy = 0
                FIRE.rotation_euler = (V((0, 0, 1.6)) - V(FIRE.location)).to_track_quat('-Z', 'Y').to_euler()
            else:
                vis(INS['maiden'], True); FIRE.location = (0, -1.2, 1.9); FIRE.data.energy = 60 + 20 * math.sin(T * 30); KEY.data.energy = 0; FILL.data.energy = 25; RIM1.data.energy = 0; RIM2.data.energy = 0
                FIRE.rotation_euler = (V((0, 0, 1.6)) - V(FIRE.location)).to_track_quat('-Z', 'Y').to_euler()
            setc(lo, T, 'scream' if k < .75 else 'worry', 'shock', head=(6, 5 * math.sin(T * 12), 6 * math.sin(T * 14)), shake=.012, talk=k < .75, pos=(0, 0, 0))
            cam_to((.05 + .02 * k, -1.18 - .08 * k, 1.64), (0, 0, 1.6), 85)
    else:
        k = (t - 5.6) / 1.4
        if dev == 'STOCKS':
            vis(dv['root'], True); setc(lo, T, 'sad', 'stocks', head=(14, 0, 0), talk=False, pos=(dx, dy + .05, 0)); FOODT(T, 9, lo, dx, dy, close=True)
            cam_to((dx + .1, dy - 1.5, 1.62), (dx, dy, 1.58), 70)
        else:
            if dev == 'MAIDEN': dv['hinge'].rotation_euler[2] = math.radians(105)
            if dev == 'BULL': dv['hinge'].rotation_euler[2] = math.radians(-95)
            for o in STEAM[:5]: o.hide_render = False; o.location = (dx - 1.4 + .15 * STEAM.index(o), dy - .3, 1.3 + .4 * STEAM.index(o)); o.scale = (.5, .5, .5)
            [setattr(o, 'hide_render', False) for o in allobjs(L.root)]
            setc(lo, T, 'sad', 'slump', head=(22, 0, 0), talk=False, pos=(dx - .5, dy - 1.6, 0))
            loc, tgt, lens = ((dx - .35, dy - 3.0, 1.55), (dx - .5, dy - 1.6, 1.5), 70); cam_to(loc, tgt, lens)

def FOODT(T, t, lo, dx, dy, close=False):
    hp = V((dx, dy - .1, 1.66)); rr = random.Random(7)
    for i, o in enumerate(FOOD):
        t0 = i * .3; ph = (t - t0) / .45
        if ph < 0: o.hide_render = True; continue
        o.hide_render = False
        src = V((dx + rr.uniform(-1.5, 1.5), dy - 3.4, 2.4 + rr.uniform(0, .6))); dst = hp + V((rr.uniform(-.07, .07), -.1, rr.uniform(-.07, .09)))
        if ph >= 1: o.hide_render = True; continue
        p = src.lerp(dst, ph); p.z += math.sin(ph * math.pi) * .6; o.location = p
    hits = max(0, min(len(SPLAT), int(t / .3) - 1)); rr2 = random.Random(3)
    for i, o in enumerate(SPLAT):
        c = V((rr2.uniform(-.06, .06), 0, rr2.uniform(-.06, .08)))
        if i < hits:
            o.hide_render = False; o.parent = CH[lo].hp
            o.location = cc.surf(CH[lo], c.x / cc.HX, (c.z + .0) / cc.HZ, -.001) if False else cc.surf(CH[lo], c.x / cc.HX * 1.4, c.z / cc.HZ * 1.3 - .05, .0)
            o.scale = (1.0 + .3 * (i % 3), 1, .9 + .3 * (i % 2))
        else: o.hide_render = True

def shot_outro(T, t, d):
    contestants(T, moods={n: 'happy' for n in ('BIGRON', 'DALE', 'PRIYA')}, arms={n: 'cheer' for n in ('BIGRON', 'DALE', 'PRIYA')}, talk=False)
    setc('MAX', T, 'host', 'welcome' if t < 3 else 'cheer', head=(0, 0, 5 * math.sin(T * 3)))
    for k_ in DEV.values(): vis(k_['root'], True)
    if t < 3: cam_to((.5, -7.2 + .6 * t / 3, 2.0), (.5, 0, 1.45), 42)
    else:
        mx, my = MAXPOS; cam_to((mx + .85, my - 2.1, 1.72), (mx - .02, my, 1.56), 85)

HAND = {'cold': shot_cold, 'logo': shot_logo, 'max_med': shot_max, 'meet': shot_meet, 'device': shot_device, 'question': shot_question, 'lockin': shot_lock, 'answer': shot_answer, 'punish': shot_punish, 'outro': shot_outro}

# ------------------------------------------------------------------ render loop
gf = 0
for s in plan.SHOTS:
    for i in range(s['frames']):
        if gf < F0 or gf >= F1 or (os.environ.get('FRAMES') and gf not in set(map(int, os.environ['FRAMES'].split(',')))): gf += 1; continue
        fn = os.path.join(OUTDIR, f'f{gf:05d}.png')
        if os.path.exists(fn): gf += 1; continue
        T = s['t0'] + i / plan.FPS_R; t = i / plan.FPS_R
        reset(); kw = dict(R=s['R']) if 'R' in s else {}
        HAND[s['kind']](T, t, s['dur'], **kw)
        bpy.context.view_layer.update()
        sc.render.filepath = fn; bpy.ops.render.render(write_still=True); print('frame', gf, s['id'], flush=True)
        gf += 1
