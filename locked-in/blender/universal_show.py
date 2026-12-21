"""LOCKED IN episode 1 - renders every key shot (9:16) with the Universal cast in the show layout.
Writes <outdir>/<shot>.png and <outdir>/shots.json (head screen positions for the UI overlays).
Usage: python universal_show.py <outdir> [percent] [shot,shot,...]
"""
import sys, os, json, math
OUTDIR = sys.argv[1]; PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 50; ONLY = sys.argv[3].split(',') if len(sys.argv) > 3 else None
sys.argv = ['universal_cast.py', '/tmp/unused.png', '50', 'lib']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import universal_cast as UC
import bpy, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
sc = UC.sc; mat = UC.mat; ell = UC.ell
os.makedirs(OUTDIR, exist_ok=True)

LAYOUT = dict(MAX=dict(x=0, y=1.7, z=.7), BIGRON=dict(x=-1.7, y=-.3, z=0), DALE=dict(x=0, y=-.3, z=0), PRIYA=dict(x=1.7, y=-.3, z=0))
rigs = {}
for n, L in LAYOUT.items():
    rigs[n] = UC.build(n, {**UC.CAST[n], **L})

# ---------------- set ----------------
def box(name, c, size, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0] + c[0], v.co.y * size[1] + c[1], v.co.z * size[2] + c[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(m); sc.collection.objects.link(o); return o
dark = mat('#1c1a26', .25, coat=.6); top = mat('#2a2738', .2, coat=.8)
for n in ('BIGRON', 'DALE', 'PRIYA'):
    L = LAYOUT[n]; pc = UC.CAST[n]['pod']
    box('desk', (L['x'], L['y'] - .4, .52), (1.45, .5, 1.04), dark); box('desk_top', (L['x'], L['y'] - .4, 1.06), (1.52, .56, .05), top)
    box('strip', (L['x'], L['y'] - .67, .5), (1.3, .02, .07), mat(pc, .4, emit=pc))
box('platform', (0, 1.7, .35), (2.6, 1.6, .7), mat('#3a2f12', .3, metal=.8)); box('platform_trim', (0, .88, .5), (2.6, .02, .06), mat('#e8a317', .4, emit='#e8a317'))
box('floor', (0, 0, -.025), (40, 40, .05), mat('#14121c', .6))
box('wall', (0, 4.3, 3), (40, .2, 8), mat('#1a1626', .8))
for i in range(-7, 8): ell('bar', (i * .9, 4.1, 2.6), (.03, .03, 1.7), mat('#7b2fbf' if i % 2 else '#e8a317', .5, emit='#7b2fbf' if i % 2 else '#e8a317'))
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.045, .04, .07, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; sc.world = w
def area(loc, tgt, e, size, col=(1, 1, 1)):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc
    t = bpy.data.objects.new('t', None); sc.collection.objects.link(t); t.location = tgt; c = o.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
area((-3.5, -5, 5.5), (0, 0, 1.8), 1500, 6, (1, .94, .86)); area((5, -4, 3.5), (0, 0, 1.6), 500, 6, (.85, .9, 1)); area((0, 4, 5), (0, 1.7, 2), 700, 5, (1, .85, 1))

# ---------------- poses (stand-ins for expressions until the face shape keys exist) ----------------
def reset(arm):
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
def arms(arm, up, lo, only=None):
    for sgn, s_ in ((1, 'l'), (-1, 'r')):
        if only and s_ != only: continue
        UC.rot_bone(arm, f'upperarm_{s_}', 'Y', up * sgn); UC.rot_bone(arm, f'lowerarm_{s_}', 'X', lo)
def pose(name, pn):
    arm = rigs[name]['arm']; reset(arm); R = UC.rot_bone
    if name == 'MAX':
        if pn == 'cheer': arms(arm, -80, -8)
        elif pn == 'point': arms(arm, 74, -12, only='l'); R(arm, 'upperarm_r', 'Z', 88)
        else: arms(arm, 74, -12)
        if pn == 'think': R(arm, 'Head', 'Z', 12); R(arm, 'Head', 'X', 6)
        if pn == 'shock': R(arm, 'neck_01', 'X', -6); R(arm, 'Head', 'X', -10)
        return
    if pn == 'cheer': arms(arm, -80, -10); R(arm, 'Head', 'X', -8)
    elif pn == 'shock': arms(arm, 35, -70); R(arm, 'neck_01', 'X', -8); R(arm, 'Head', 'X', -12)
    else: arms(arm, 72, -75)
    if pn == 'slump': R(arm, 'spine_02', 'X', 12); R(arm, 'neck_01', 'X', 12); R(arm, 'Head', 'X', 22)
    elif pn == 'think': R(arm, 'Head', 'Z', 14); R(arm, 'Head', 'X', 5)

# ---------------- cameras ----------------
cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36; co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co
tg = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tg)
tr = co.constraints.new('TRACK_TO'); tr.target = tg; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
def hz(n): L = LAYOUT[n]; return rigs[n]['ez'] * rigs[n]['scale'][2] + L['z']
def cam_for(kind):
    if kind == 'wide': return (0, -7.4, 2.3), (0, 0.4, 1.95), 50
    if kind == 'host_cu': z = hz('MAX'); return (.3, .35, z + .3), (0, 1.7, z - .12), 85
    if kind == 'host_med': z = hz('MAX'); return (.25, -.9, z + .4), (0, 1.7, z - .3), 70
    n = kind.split('_')[1]; L = LAYOUT[n]; z = hz(n); return (L['x'] + .3, L['y'] - 1.45, z + .1), (L['x'], L['y'], z - .17), 85

CHARS = ['BIGRON', 'DALE', 'PRIYA']
SHOTS = {}
SHOTS['wide_idle'] = ('wide', {})
SHOTS['wide_r1'] = ('wide', {'BIGRON': 'cheer', 'DALE': 'slump', 'PRIYA': 'think', 'MAX': 'cheer'})
SHOTS['wide_r2'] = ('wide', {'PRIYA': 'cheer', 'BIGRON': 'slump', 'DALE': 'shock', 'MAX': 'cheer'})
SHOTS['wide_r3'] = ('wide', {'DALE': 'cheer', 'BIGRON': 'think', 'PRIYA': 'shock', 'MAX': 'cheer'})
SHOTS['wide_final'] = ('wide', {'MAX': 'cheer'})
for p in ('neutral', 'think', 'shock', 'cheer'): SHOTS['host_cu_' + p] = ('host_cu', {'MAX': p})
SHOTS['host_med_neutral'] = ('host_med', {'MAX': 'neutral'})
for n in CHARS:
    for p in ('neutral', 'think', 'shock', 'cheer', 'slump'): SHOTS[f'c_{n}_{p}'] = (f'c_{n}', {n: p})

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 28; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, PCT
meta = {}
mp = os.path.join(OUTDIR, 'shots.json')
if os.path.exists(mp): meta = json.load(open(mp))
for sid, (kind, poses) in SHOTS.items():
    if ONLY and sid not in ONLY: continue
    for n in rigs: pose(n, poses.get(n, 'neutral'))
    loc, tgt, lens = cam_for(kind); co.location = loc; tg.location = tgt; cd.lens = lens; bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUTDIR, sid + '.png'); bpy.ops.render.render(write_still=True)
    heads = {}
    for n in rigs:
        L = LAYOUT[n]; p = world_to_camera_view(sc, co, Vector((L['x'], L['y'], hz(n) + .15))); heads[n] = [round(p.x * 1080, 1), round((1 - p.y) * 1920, 1)]
    meta[sid] = dict(kind=kind, heads=heads); json.dump(meta, open(mp, 'w'), indent=1); print('shot', sid, flush=True)
