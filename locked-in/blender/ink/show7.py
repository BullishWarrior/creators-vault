"""Episode 7 renderer, the Catapult, Christmas special. python show7.py <timing> <out> <worker> <n> [fps] | <out> at t1,t2 | <out> dance <worker> <n>"""
from acting import *
from xmas import *
from xmas import tubes
import bend, studio; studio.tvcam = lambda S: None      # the TV camera stood in the wheel's way
OUT = sys.argv[2]
LE = {}
for l in LN:
    if l['who']: LE[l['shot']] = l['t1'] - SH[l['shot']][0]      # when the talking stops, on the shot clock
import sync2; from sync2 import POPT; SY = sync2.Sync(TM); bt, drops, DN_ = SY.bt, SY.drops, SY.ND
KR = 1.16                                              # Ron never quite went back to his old size
def tallron(t, sw=1): return Matrix.Translation((*SPOTS['BIGRON'], .16 * (1 - pulse(t)) * BOP[0])) @ Matrix.Rotation(math.radians(2 * sw * math.cos(math.pi * t / BEAT) * BOP[0]), 4, 'Y') @ Matrix.Translation((0, 0, 3.05 * KR))
def scarf(S, M):
    def sm_():
        g = G((-.34, -.42, -.80), (.34, .34, .10), .014); r = np.sqrt(g.x ** 2 + (g.y - .05) ** 2); f = np.sqrt((r - .165) ** 2 + ((g.z + .08) * .8) ** 2) - .075
        return mesh(g, smin(f, cap(g, (.09, -.20, -.12), (.13, -.31, -.66), .055, .075), .04))
    def col(p, n): o = np.broadcast_to(rgb('#c8433a'), (len(p), 3)).copy(); v = np.where(p[:, 2] < -.18, p[:, 2] * 9, np.arctan2(p[:, 0], p[:, 1] - .05) * 2.6); o[(v % 1) < .42] = rgb('#f3e3b4'); return o
    S.add(sm_, M, col, key=('scarf',))
def mixp(A, B, w): return tuple(mix(p, q, w) for p, q in zip(A, B))
PM = Matrix.Translation((-8.5, 3.6, .78)); TX, TY = 4.35, 5.7; TOP = (TX, TY, 5.75)      # where Priya's neck ends up
for n_ in ('MAX', 'BIGRON', 'PRIYA'): CAST[n_].update(flat=True)                       # hair trimmed under the hats
def undust(S):
    """the two mystery machines make room for the tree"""
    for p in S.parts[1:]:
        q = p['ob'].matrix_world.translation
        for (x, y), (X, Y) in (((5.7, 5.0), (6.2, 3.0)), ((7.2, 2.4), (7.6, .4))):
            if abs(q.x - x) < .01 and abs(q.y - y) < .01: p['ob'].location.x = X; p['ob'].location.y = Y
    bpy.context.view_layer.update()
def rz(a): return Matrix.Rotation(math.radians(a), 4, 'Z')
def ry(a): return Matrix.Rotation(math.radians(a), 4, 'Y')
FLY = (((.40, -.05, .10), (.86, -.10, .30), 'open'), ((.40, -.05, .10), (.86, -.10, .30), 'open')); SUPER = (((.16, -.10, .42), (.14, -.16, .98), 'open'), ((.16, -.10, .42), (.14, -.16, .98), 'open'))
STAR_ = (((.42, .0, .14), (.92, -.05, .36), 'open'), ((.42, .0, .14), (.92, -.05, .36), 'open')); ARMS_ = (((.34, -.16, -.34), (.62, -.40, -.52), 'fist'), ((.34, -.16, -.34), (.62, -.40, -.52), 'fist')); SNAP = .30; LET = .16                     # when the rope goes; when she leaves the bucket, after the arm starts
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; u = (t - a) / (b - a); dt = t - a; m = {}; hud = dict(shot=k, u=u); shake = 0; le = LE.get(k, 0)
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[((TX - .6, TY - 2.2, 4.6), '#ffd9a0', 2.6, .45)]); sc = dict(BIGRON=0, PRIYA=0, DALE=0); hx, hy = SPOTS['MAX']
    if t >= SH['a1'][0]: sc.update(DALE=1)
    if t >= SH['a2'][0]: sc.update(DALE=2, BIGRON=1)
    if t >= SH['a3'][0] + .3: sc.update(DALE=4)
    lit = ('PRIYA',) if t >= SH['scores'][0] + .55 else (); hud['score'] = sc; sw = math.cos(math.pi * t / BEAT) * BOP[0]
    def hat(n, r):
        if n == 'DALE': scarf(S, r['M']); antlers(S, r['H'])
        else: santahat(S, r['H'], *dict(MAX=(RED, sw, .40, False), BIGRON=(GRN, sw * .7, .42, True), PRIYA=(RED, -sw, .39, False))[n])
        return r
    def RON_(keys): low = lambda p: (mix(p[0], (p[0][0], p[0][1], p[0][2] * 1.3), 1), (p[1][0], p[1][1] - .16, p[1][2] - .40 * (p[1][2] < -.5)), p[2]); _, L, R_, _ = pose_at(keys, dt); return dict(base=tallron(t), stretch=KR, arms=(low(L), low(R_)))
    def A(n, keys, meta=None, **q):
        if n == 'BIGRON': q.update(RON_(keys))
        return hat(n, actor(S, t, dt, n, keys, meta=m if meta is None else meta, **q))
    away = t >= SH['plug'][0]; landed = t >= SH['tilt'][0] or k in ('tease', 'tease2', 'tease3') and False
    def TR(D=None, B=None, P=None, show='DALE BIGRON PRIYA', skip=''):
        for n, K in (('DALE', D or [(0, 'happy', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])):
            if n not in skip and not (n == 'PRIYA' and away): A(n, K, m if n in show else {})
    def MX(*keys, pos=None, yaw=0, meta=None, **q): return hat('MAX', actor(S, t, dt, 'MAX', [(c[0], c[1], c[2], c[3] if len(c) > 3 and c[3] else 'mic', c[4] if len(c) > 4 else N0) for c in keys], pos, yaw, m if meta is None else meta, **q))
    def dance(*keys):
        d, L, R_, h = bend.pose8(bt(t) - math.ceil(bt(SH['tie'][0]) - .3)); hat('MAX', actor(S, t, dt, 'MAX', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], (-6.55, -5.0), -4, m, arms=(L, R_), hd=h, dance=d))
    def PR(base, ex, arms=None, head=(0, 0, 0), legs=False, show=False): return hat('PRIYA', actor(S, t, dt, 'PRIYA', [(q[0], q[1], 'rest', 'rest', head) for q in ex], base=base, arms=arms, meta=m if show else {}, legs=legs))
    def DOG(x, y, z, a=0, s=1.4, bark=0): top = dog(S, Matrix.Translation((x, y, z)) @ rz(a) @ Matrix.Scale(s, 4), bark=bark, wag=math.sin(t * 25)); dogantlers(S, top); return top
    def path(q):                                        # bucket to treetop
        p0 = rider(PM, 100).translation; return (mix((p0.x, p0.y, p0.z), TOP, q)[0], mix((p0.y,), (TY,), q)[0], p0.z + (TOP[2] - p0.z) * q + 4 * 1.75 * q * (1 - q))
    BOP[0] = 0 if k in ('tease', 'tease2', 'tease3', 'snap', 'pops', 'tilt') or (k == 'joints' and t > SY.FZT) else 1
    dynamic(S, t, sc, lit); fly = k in ('tease', 'tease2', 'tease3')
    # the machine and whoever is in it
    ang = LOADED + .8 * math.sin(t * 7) * (k in ('snap',)); q_ = 0
    if k == 'snap' and dt > SNAP + .25: q_ = min((dt - SNAP - .25) / .22, 1); ang = LOADED + (FIRED - LOADED) * q_ * q_
    elif k in ('pops', 'tilt', 'mummy', 'after2', 'after3', 'next', 'next2') or fly: ang = FIRED + (9 * math.sin(dt * 26) * math.exp(-dt * 5) if k == 'pops' else 0)
    seat = SH['plug'][0] <= t and k in ('plug', 'tie', 'fact', 'back', 'joints') or (k == 'snap' and q_ < .72)
    if k not in ('ron1', 'dale2', 'loser2', 'after3', 'next', 'a1_pri'): catapult(S, PM, ang, rope=ang > 165 and not (k == 'snap' and dt > SNAP))
    # the tree: rocks when she lands
    e = t - SH['tilt'][0]; hit = 9 * math.sin(e * 11) * math.exp(-e * 3.0) if landed else 0; TM_ = Matrix.Translation((TX, TY, 0)) @ ry(hit); tree(S, TM_, t, 1 if t > SH['tilt'][0] + .5 or t < SH['snap'][0] else .0, top=not landed)
    if landed:
        N = TM_ @ Matrix.Translation((0, 0, TOP[2])); sp = e > .5
        if k not in ('mummy',): PR(N, [(0, 'dead' if k == 'tilt' and e < .6 else 'proud')], STAR_ if sp else FLY, (0, 0, 6 * math.sin(t * 2)))
        if sp: star(S, N @ Matrix.Translation((0, .55, .15)) @ Matrix.Scale(min(1, .3 + (e - .5) * 5), 4), 1.75, .45); o['lights'] = [((TX, TY - 2.4, 7.0), '#ffe9a8', 3.4, .8)]
    if fly:                                             # she is already in the air
        g = t; x = -9.5 + 3.5 * g; z = 5.0 + .25 * math.sin(g * 2.2); y = 2.4
        if k == 'tease3': w = ease(dt / .36); y -= 5.7 * w; z -= .35 * w
        ti = 58 + 6 * math.sin(g * 6); sh_ = math.sin(g * 21); PR(Matrix.Translation((x, y, z)) @ rz(-10 - 30 * (k == 'tease3') * ease(dt / .36)) @ ry(ti), [(0, 'scream')], ((SUPER[0][0], (.24, -.16, .92 + .08 * sh_), 'open'), (SUPER[1][0], (.24, -.16, .92 - .08 * sh_), 'open')), (0, 0, 8 * math.sin(g * 9)), legs=True)
        if k != 'tease3': TR([(0, 'wow', *R0, (0, -16, 0))], [(0, 'dead', *R0, (0, -14, 0))], None, '', 'PRIYA')
        o['lights'] = [((x + .6, y - 3.4, 6.0), '#ffe6c0', 2.6, 1.1)]; cam = ((-9.5 + 3.5 * min(g, SH['tease3'][0]) + 1.2, -4.4, 4.0), (-9.5 + 3.5 * min(g, SH['tease3'][0]) + .35, 2.4, 4.75), 44, 5 * math.sin(g * 3)); shake = .035 * math.sin(t * 41) + (.1 * math.sin(t * 63) if k == 'tease3' else 0)
    elif k == 'intro':
        MX((0, 'grin', 'up'), (.5, 'wow', 'wide', None, (0, -4, 3)), (1.4, 'talk', 'low', None, (4, 0, 5)), (le - 1.5, 'sly', 'side', None, (-14, 0, -4)), (le - .85, 'wow', 'wide', None, (-6, -5, 4))); TR(show=''); w = ease((dt - le + 1.3) / .45)
        C1 = (mix((-1.0, -9.5, 6.2), (hx + .9, -4.0, 3.55), ease(dt / 1.5)), mix((CX + 1.5, 8, 5.0), (hx + .15, .4, 3.4), ease(dt / 1.5))); C2 = ((-7.0, -7.6, 3.0), (-8.9, 2.5, 3.5)); cam = (mix(C1[0], C2[0], w), mix(C1[1], C2[1], w), 33 + 11 * ease(dt / 1.5) - 8 * w)
        if w > .5: m.pop('MAX', 0); hud['label'] = ('CATAPULT', tuple(PM @ Vector((-.4, -.4, 3.9))))
    elif k in ('ron1', 'a1_pri', 'dale2', 'loser2', 'after3'):
        n = dict(ron1='BIGRON', after3='BIGRON', dale2='DALE').get(k, 'PRIYA'); x, y = SPOTS[n]
        K = dict(ron1=[(0, 'dead', *R0, (14, 0, 0)), (.5, 'grump', 'chest', 'rest', (0, 4, 4)), (le + .1, 'dead', *R0, (0, 0, 0))],
                 a1_pri=[(0, 'shock', *R0, (-10, -4, 0)), (.3, 'wow', 'cheeks', 'cheeks', (0, -4, 5)), (le + .1, 'worry', 'chin', 'rest', (14, 0, -4))],
                 dale2=[(0, 'shock', 'chest', 'chest', (0, 0, 0)), (.6, 'wow', 'up', 'up', (0, -8, 5)), (1.2, 'grin', 'buzzup', 'up', (0, -6, -5)), (le, 'happy', 'up', 'up', (0, -8, 4))],
                 loser2=[(0, 'shock', 'chest', 'chest', (0, 0, 0)), (.5, 'grump', 'point', 'hip', (-6, 0, -5)), (le + .1, 'worry', 'shrug', 'shrug', (0, 4, 5))],
                 after3=[(0, 'dead', *R0, (24, -10, 0)), (.3, 'proud', 'chin', 'rest', (0, 0, 4)), (le + .15, 'dead', *R0, (22, -10, 0)), (le + .8, 'neutral', *R0, (0, -4, -4))])[k]
        ot = dict(DALE='happy', BIGRON='grump', PRIYA='smug'); [A(q, K if q == n else [(0, ot[q], *R0, (12 if q == 'PRIYA' else -14, 0, 0))], m if q == n else {}) for q in ('DALE', 'BIGRON', 'PRIYA') if not (q == 'PRIYA' and away)]
        s = 1 if k == 'loser2' else -1; dz = .45 * (n == 'BIGRON') + .1; cam = (mix((x + s * 1.35, -2.1, 3.8 + dz), (x - s * .5, -1.2, 3.45 + dz), ease(u)), (x, y, 3.42 + dz), 42 - 3 * (n == 'BIGRON'), s * 4 * (1 - 2 * u))
        if k == 'after3': cam = (mix((-2.3, -4.0, 3.0), (-1.7, -3.7, 3.2), ease(u)), (2.0, 4.2, 4.75), 34, 3 * (1 - 2 * u))
    elif k in ('q1', 'q2', 'q3'):
        TR([(0, 'dead', *R0, N0), (.9, 'worry', 'chin', 'rest', (10, 0, 6)), (2, 'dead', *R0, (-6, 0, 0))], [(0, 'neutral', *R0, (-8, 0, 0)), (1.2, 'grump', 'chin', 'rest', (4, 4, 0))], [(0, 'neutral', *R0, (-10, 0, 0)), (1.0, 'smug', 'rest', 'chin', (6, 0, 4))]); s = -1 if k == 'q2' else 1
        cam = (mix((s * 3.0, -4.8, 4.6), (-s * 1.6, -4.0, 3.4), ease(u)), (0, 3.0, 3.75), 33) if k != 'q3' else (mix((0, -7.2, 5.4), (.6, -4.2, 3.3), ease(u)), (0, 3.0, 3.75), 34, 3 * math.sin(u * 3))
    elif k.endswith('_lock'):
        w = {'q1_lock': (('PRIYA', .1, 'smug', 'proud'), ('BIGRON', .25, 'grump', 'grump'), ('DALE', .4, 'grin', 'happy')), 'q2_lock': (('DALE', .1, 'grin', 'happy'), ('PRIYA', .25, 'smug', 'proud'), ('BIGRON', .4, 'neutral', 'grump')), 'q3_lock': (('BIGRON', .1, 'sly', 'proud'), ('DALE', .25, 'worry', 'happy'), ('PRIYA', .4, 'smug', 'worry'))}[k]; L = lk(a, w); TR(L['DALE'], L['BIGRON'], L['PRIYA']); hud['lock'] = {n: q for n, q, _, _ in w}
        s = -1 if k == 'q2_lock' else 1; an = math.radians(-90 + s * (34 - 56 * ease(u))); cam = ((7.4 * math.cos(an), 3.0 + 7.4 * math.sin(an), 3.1 + .5 * u), (0, 3.0, 3.75), 33, -s * 2)
    elif k in ('a1', 'a2', 'a3', 'after2'):
        K = dict(a2=[(0, 'sly', 'chin'), (.12, 'wow', 'tocam', None, (0, -4, 5)), (le, 'grin', 'wide', None, (0, -4, -4))], a3=[(0, 'sly', 'chin'), (.12, 'shock', 'low', None, (0, -4, 5)), (.6, 'wow', 'tocam', None, (0, -4, -4))], after2=[(0, 'shock', 'up', None, (16, -8, 0)), (.35, 'wow', 'up', None, (10, -5, 5)), (le, 'grin', 'wide', None, (0, -4, -5))]).get(k) or [(0, 'sly', 'chin'), (.12, 'wow', 'up', None, (0, -4, 5)), (.95, 'grin', 'present', None, (-5, 0, -3))]
        MX(*K); s = -1 if k == 'a2' else 1; w = out(dt / .35); cam = (mix(mix((hx + s * 1.8, -5.6, 3.0), (hx + s * .9, -3.7, 3.4), w), (hx - s * .3, -3.4, 3.7), ease(u)), (hx, .4, 3.5), 46, s * 6 * (1 - w))
    elif k == 'scores':
        TR([(0, 'worry', *R0, N0), (.5, 'grin', *R0, (-14, 0, 0))], [(0, 'grump', *R0, (0, 0, 0)), (.5, 'sly', *R0, (18, 0, 0))], [(0, 'smug', *R0, (0, -5, 0)), (.5, 'shock', *R0, (0, 14, 0))]); w = ease((dt - .1) / .6); cam = (mix((-3.4, -2.6, 2.5), (1.7, -1.8, 2.8), w), mix((-2.2, 3, 2.6), (1.9, 3, 3.0), w), 33)
    elif k == 'loser':
        x, y = SPOTS['PRIYA']; TR([(0, 'happy', *R0, (-18, 0, 0))], [(0, 'sly', *R0, (18, 0, 0))], [(0, 'shock', *R0, N0), (.9, 'worry', 'chin', 'rest', (0, 0, 5)), (le - .6, 'shock', 'cheeks', 'cheeks', (0, -4, 0))], 'PRIYA'); cam = (mix((x + 1.7, -3.4, 3.7), (x + .1, -1.2, 3.6), ease(u)), (x, y, 3.45), 37, 6 * ease(u)); o.update(amb=.8); o['lights'] += [((x - .3, .8, 6.2), '#ffe2a8', 2.2, .8)]
    elif k in ('plug', 'tie', 'fact'):
        PR(rider(PM, ang), dict(plug=[(0, 'grump'), (1.8, 'worry')], tie=[(0, 'worry'), (1.6, 'shock')], fact=[(0, 'shock'), (1.6, 'dead'), (2.4, 'scream')])[k], ARMS_, (8 * math.sin(t * 2), 0, 4))
        if k == 'plug': MX((0, 'wow', 'up', None, (0, -4, -4)), (.6, 'talk', 'chest', None, (6, 0, 5)), (le * .62, 'grin', 'tocam', None, (-4, 0, -4)), (le - .1, 'sly', 'wide', None, (0, -4, 5)), pos=(-6.0, -2.9)); w = out(dt / .4); cam = (mix(mix((-9.4, -11.6, 3.0), (-9.0, -10.8, 3.3), w), (-8.0, -10.2, 3.4), ease(u)), (-8.1, 0, 3.55), 47, -4 * (1 - w))
        else:
            dance(*dict(tie=[(0, 'grin'), (.5, 'talk'), (1.8, 'sly')], fact=[(0, 'talk'), (1.6, 'proud'), (2.4, 'sly')])[k]); C = dict(tie=((-9.2, -13.2, 2.9), (-8.2, -12.5, 3.3)), fact=((-6.6, -12.7, 2.5), (-7.6, -12.1, 3.1)))[k]; cam = (mix(*C, ease(u)), (-7.75, 0, 3.1), 51)
    elif k == 'back':
        PR(rider(PM, ang), [(0, 'worry'), (.5, 'shock'), (le + .1, 'sad')], ARMS_, (12 * math.sin(t * 3.4), 6 * math.sin(t * 2), 0), show=True); p = rider(PM, ang).translation; cam = (mix((p.x + 1.5, -4.3, 4.3), (p.x + .3, -3.4, 4.0), ease(u)), (p.x + .1, 3.4, p.z + .15), 40, -5 + 8 * u)
    elif k == 'joints':
        PR(rider(PM, ang), [(0, 'worry')], ARMS_, (0, 0, 5)); MX((0, 'grin', 'up', None, (0, -4, -6)), (.75, 'talk', 'tocam', None, (0, 0, 5)), (le, 'dead', 'tocam', None, (0, 0, 0)), pos=(-5.0, .2)); m['DOG'] = DOG(-8.6, 1.5, .82, 0, 1.4, .3 * (math.sin(t * 22) > 0)); cam = (mix((-5.6, -7.6, 3.2), (-6.6, -7.2, 3.3), ease(u)), (-7.6, 1.5, 3.1), 36, 3 * u)
    elif k == 'snap':
        cr = PM @ Vector((-1.2, -.9, .55)); jaw = max(0, math.sin(dt * 30)) if dt < SNAP else 0; top = DOG(cr.x + .95, cr.y - .15, .82, 0, 1.4, jaw); m['DOG'] = top
        if seat: PR(rider(PM, ang), [(0, 'shock'), (SNAP, 'scream')], ARMS_)
        w = ease((dt - .30) / .22); cam = (mix((cr.x + .3, -2.6, 1.9), (cr.x + 1.6, -7.6, 3.4), w), mix((cr.x + .3, 3, 1.75), (cr.x + 1.5, 3, 3.9), w), 40 - 4 * w, 0); shake = .10 * math.sin(t * 60) * (dt > SNAP + .2)
    elif k == 'pops':                                    # over everybody's heads
        q = min(dt / (b - a), 1); p = path(.06 + .92 * q); m['PRIYA'] = tuple(Vector(p) + Vector((0, 0, 1.5))); sh_ = math.sin(t * 23); PR(Matrix.Translation(p) @ ry(62 + 330 * ease((q - .25) / .75)), [(0, 'scream')], ((FLY[0][0], (.86, -.10, .25 + .2 * sh_), 'open'), (FLY[1][0], (.86, -.10, .25 - .2 * sh_), 'open')), legs=True); m.pop('PRIYA', 0)
        TR([(0, 'wow', *R0, (-30 + 60 * q, -16, 0))], [(0, 'dead', *R0, (-30 + 60 * q, -14, 0))], None, ''); x = min(max(p[0] + .3, -8.6), 4.0); o['lights'] = [((p[0] + .3, p[1] - 3.6, p[2] + 1.6), '#ffe6c0', 2.8, 1.0)]; cam = ((x - .3, -5.6, 3.9), (x + .2, 3, 3.0 + .42 * p[2]), 36, 6 * (q - .5)); shake = .04 * math.sin(t * 44)
    elif k == 'tilt':
        TR([(0, 'wow', *R0, (30, -16, 0))], [(0, 'dead', *R0, (28, -14, 0))], None, ''); w = ease((dt - .5) / .4); cam = (mix((3.2, -6.8, 3.0), (3.6, -4.6, 4.6), w), mix((4.0, 5, 4.4), (4.35, 5, 5.7), w), 38, 0); shake = .16 * math.sin(t * 60) * math.exp(-dt * 6)
    elif k == 'mummy':
        N = TM_ @ Matrix.Translation((0, 0, TOP[2])); PR(N, [(0, 'dead'), (.35, 'worry'), (1.1, 'proud'), (le + .1, 'smug')], STAR_ if dt > 1.0 else FLY, (10 * math.sin(t * 5) * (dt < 1), -4 * (dt > 1), 6), show=True); cam = (mix((3.2, -1.6, 5.2), (4.9, -1.0, 6.0), ease(u)), (TX, TY, 5.95), 36, 4 * math.sin(t * 2.4))
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.7, 'sly', 'wide', None, (4, 0, -4)), pos=(2.7, -.8)); cam = (mix((3.4, -8.4, 3.2), (4.6, -7.8, 3.8), ease(u)), (4.8, 1.0, 3.7), 36)
    else:
        MX((0, 'grin', 'tocam', None, (0, 0, -4)), (.9, 'wow', 'up', None, (0, -4, 5)), (le, 'grin', 'wide', None, (0, -4, -4)), pos=(.7, -1.6)); TR([(0, 'grin', 'up', 'up', N0)], [(0, 'grump', *R0, N0)], None, ''); m['DOG'] = DOG(-.7, -2.7, .06, 0, 1.4, max(0, math.sin(t * 19))); w = ease(dt / 1.4); cam = (mix((.9, -8.6, 3.2), (.6, -10.8, 3.9), w), mix((.7, 0, 3.5), (1.3, 2, 4.0), w), 40)
    loc, tgt, lens, roll = (*cam, 0) if len(cam) == 3 else cam; hh = lambda s, f=1: .022 * (math.sin(t * 1.9 * f + s) + .6 * math.sin(t * 3.1 * f + 2 * s)); loc = np.array(loc) + [hh(1), hh(2), hh(3)]; tgt = np.array(tgt) + [hh(4) + shake, 0, hh(5) + shake * .7]
    S.camera(tuple(loc), tuple(tgt), lens, 1080, 1920, 1, roll + 12 * hh(6)); o['focus'] = float(np.linalg.norm(loc - tgt)) * .95; hud['heads'] = {n: S.project(p) for n, p in m.items()}
    snowfall(S, t, loc)
    if 'label' in hud: hud['label'] = (hud['label'][0], S.project(hud['label'][1]))
    return o, hud
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[3] == 'dance': w, n = int(sys.argv[4]), int(sys.argv[5]); J = [(f'{i // 2:05d}h', (i / 2 + .01) / 15) for i in range(1, int(TOTAL * 30), 2)]; jobs = [q for j, q in enumerate(J) if (j // 6) % n == w]      # in-between frames only
    elif sys.argv[3] == 'at': jobs = [(f'{float(x):06.2f}', float(x)) for x in sys.argv[4].split(',')]
    else: w, n = int(sys.argv[3]), int(sys.argv[4]); N = int(TOTAL * 15); jobs = [(f'{i:05d}', (i + .01) / 15) for i in range(N) if (i // 8) % n == w]
    S = Scene(); build(S); undust(S); dress(S); S.freeze(); bpy.context.view_layer.update()
    for p in S.parts[1:]:                          # the lighting truss must not stripe anybody's face
        if min((p['ob'].matrix_world @ Vector(c)).z for c in p['ob'].bound_box) > 7.6: p['ob'].visible_shadow = False
    for nm, t in jobs:
        fn = f'{OUT}/{nm}.jpg'
        if os.path.exists(fn): continue
        t0 = time.time(); S.clear(); o, hud = frame(S, t); im = S.render(None, **o); im.save(fn + '.tmp', 'JPEG', quality=94); json.dump(hud, open(f'{OUT}/{nm}.json', 'w')); os.replace(fn + '.tmp', fn); print(nm, hud['shot'], round(time.time() - t0, 2), flush=True)
