"""Episode 5 renderer, El Silbon. python show5.py <timing> <out> <worker> <n> [fps] | <out> at t1,t2 | <out> dance <worker> <n>"""
from acting import *
from silbon import *
from silbon import tubes
import bend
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
PM = Matrix.Translation((-9.1, 3.5, .78))                # the ring: the old machine plinth
def rz(a): return Matrix.Rotation(math.radians(a), 4, 'Z')
def on(x, y, a=0, z=0): return PM @ Matrix.Translation((x, y, z)) @ rz(a)
def fl(x, y, a=0): return Matrix.Translation((x, y, 0)) @ rz(a)
EDGE = .17                                             # half length of one glitch
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; u = (t - a) / (b - a); dt = t - a; m = {}; hud = dict(shot=k, u=u); shake = 0; le = LE.get(k, 0); end = b - a
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[]); sc = dict(BIGRON=0, PRIYA=0, DALE=0); hx, hy = SPOTS['MAX']
    if t >= SH['a1'][0]: sc.update(DALE=1, PRIYA=1)
    if t >= SH['a2'][0]: sc.update(DALE=2, PRIYA=2)
    if t >= SH['a3'][0] + .5: sc.update(DALE=4)
    lit = ('BIGRON',) if t >= SH['scores'][0] + .95 else (); hud['score'] = sc; boxes = []
    def SIL(*spots, show=True, sway=1):
        """spots: (from, to, base matrix, options). He exists only between from and to, and glitches at both ends"""
        for t0, t1, B, q in spots:
            g = max([1 - abs(dt - e) / EDGE for e in (t0, t1) if 0 < e < end] + [0]); vis = t0 <= dt < t1
            if not vis and g <= 0: continue
            r_ = np.random.default_rng(int(t * 30) + 7); jx = r_.uniform(-.28, .28) * (g > .15) * vis; q = dict(q); q.setdefault('head', (3 * math.sin(t * 1.1), 0, 9 * math.sin(math.pi * t / BEAT / 2) * BOP[0])); BB = B @ Matrix.Translation((jx, 0, 0)) @ Matrix.Rotation(math.radians(1.4 * math.sin(t * 1.7) * sway), 4, 'Y')
            if vis:
                r = silbon(S, BB, **q)
                if show: m['SIL'] = r['top']
                bx = r['box']
            else: bx = [tuple(BB @ Vector((x, 0, z))) for x in (-1.0, 1.0) for z in (.1, 6.4)]
            boxes.append((bx, max(g, 0)))
    def RON(base, keys, show=True, **q): low = lambda p: (p[0], (p[1][0], p[1][1] - .12, p[1][2]), p[2]); _, L, R, _ = pose_at(keys, dt); return actor(S, t, dt, 'BIGRON', keys, meta=m if show else {}, base=base @ Matrix.Translation((0, 0, 3.05 + .10 * (1 - pulse(t)) * BOP[0])), arms=q.pop('arms', (low(L), low(R))), **q)
    def BAG(B, keys, wob=1): W = B @ Matrix.Rotation(math.radians(5 * math.sin(t * 9) * wob), 4, 'Y') @ Matrix.Rotation(math.radians(4 * math.sin(t * 7 + 1) * wob), 4, 'X'); bigbag(S, W); actor(S, t, dt, 'BIGRON', [(q[0], q[1], 'rest', 'rest', q[2]) for q in keys], meta=m, base=W @ Matrix.Translation((0, 0, 2.66)), arms=(None, None), legs=False, bust=True)
    def A(n, keys, meta=None, **q):
        if n == 'BIGRON': low = lambda p: (mix(p[0], (p[0][0], p[0][1], p[0][2] * 1.3), 1), (p[1][0], p[1][1] - .16, p[1][2] - .40 * (p[1][2] < -.5)), p[2]); _, L, R, _ = pose_at(keys, dt); q.update(base=tallron(t), stretch=KR, arms=(low(L), low(R)))
        r = actor(S, t, dt, n, keys, meta=m if meta is None else meta, **q)
        if n == 'DALE': scarf(S, r['M'])
        return r
    def TR(D=None, B=None, P=None, show='DALE BIGRON PRIYA'):
        for n, K in (('DALE', D or [(0, 'dead', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])): A(n, K, m if n in show else {})
    def MX(*keys, pos=None, yaw=0, meta=None): return actor(S, t, dt, 'MAX', [(q[0], q[1], q[2], q[3] if len(q) > 3 and q[3] else 'mic', q[4] if len(q) > 4 else N0) for q in keys], pos, yaw, m if meta is None else meta)
    def dance(*keys):
        d, L, R, h = bend.pose(bt(t) + 3); actor(S, t, dt, 'MAX', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], (-7.0, -2.8), -4, m, arms=(L, R), hd=h, dance=d)
    FI = ((.20, -.30, -.30), (.02, -.72, -.02), 'fist'); FI2 = ((.24, -.26, -.34), (.10, -.52, -.14), 'fist'); PU = ((.16, -.55, -.10), (-.05, -1.15, .02), 'fist'); jab = .5 + .5 * math.sin(t * 2 * math.pi / BEAT / 2)
    guard = (tuple(mix(FI[i], FI2[i], jab) for i in (0, 1)) + ('fist',), tuple(mix(FI2[i], FI[i], jab) for i in (0, 1)) + ('fist',))
    BOP[0] = 0 if k in ('tease', 'tease2', 'tease3', 'pops', 'tilt') or (k == 'joints' and t > SY.FZT) else 1; BEH = fl(hx - .55, 2.5, 8)
    dynamic(S, t, sc, lit)
    if k in ('tease', 'tease2', 'tease3'): o.update(amb=.58, night=.05, tint='#cfdbe8', lights=[((hx + .8, -2.6, 5.2), '#ffe2b0', 3.0, .75), ((-7.6, 1.6, 5.6), '#b4f0c4', 3.8, .85), ((-3.4, 2.4, 5.6), '#b4f0c4', 3.0, .7)])
    if k == 'tease':          # he is in the background from the first frame; Max does not notice
        MX((0, 'grin', 'chest', None, (4, 0, 3)), (1.1, 'neutral', 'chest', None, (0, 0, -4)), (1.7, 'worry', 'chest', None, (10, 0, 3)), (2.5, 'neutral', 'down', None, (-6, 0, 0)), (2.9, 'worry', 'down', None, (0, 0, 4)), meta={})
        SIL((-9, 1.05, fl(-8.1, 4.4, 12), dict(L=HOLD, R=HANG)), (1.42, 2.25, fl(-3.1, 5.4, -10), dict(L=HOLD, R=HANG)), (2.62, 99, BEH, dict(L=HOLD, R=HANG, hunch=.15 + .25 * ease((dt - 2.6) / .8)))); cam = (mix((hx + .9, -6.2, 3.5), (hx + .3, -4.7, 3.7), ease(u)), mix((hx - .35, 2, 4.1), (hx - .15, 2, 4.35), u), 40, 2 * math.sin(t))
    elif k == 'tease2':
        MX((0, 'worry', 'ear', None, (0, 0, 5)), (.45, 'worry', 'ear', None, (14, 0, -5)), (le + .05, 'dead', 'down', None, (0, 0, 0)), meta={}); SIL((-9, 99, BEH, dict(L=mixp(HOLD, LOOM, ease(u)), R=mixp(HANG, LOOM, ease(u)), hunch=.4 + .5 * ease(u)))); cam = (mix((hx + .3, -4.7, 3.7), (hx + .1, -3.9, 3.9), ease(u)), (hx - .12, 2, 4.35), 40, 2 * math.sin(t))
    elif k == 'tease3':       # the last thing you see before the lights come on
        SIL((-9, .78, fl(hx - .4, 1.0, 0), dict(L=LOOM, R=LOOM, hunch=.75, head=(0, 0, 14 * math.sin(t * 13))))); m.clear(); w = ease(dt / .5); cam = (mix((hx - .4, -5.0, 3.6), (hx - .4, -3.0, 4.5), w), (hx - .4, .4, 4.7), 40, 7 - 14 * u); shake = .05 * math.sin(t * 63)
    elif k == 'intro':
        MX((0, 'grin', 'down'), (.2, 'wow', 'wide', None, (0, -4, 3)), (1.45, 'talk', 'low', None, (4, 0, 5)), (le - 1.5, 'sly', 'side', None, (-14, 0, -4)), (le - .95, 'wow', 'wide', None, (-6, -5, 4)))
        TR(show=''); w = ease((dt - le + 1.45) / .5); SIL((-9, 99, on(0, 0, 8), dict(L=HOLD, R=((.85, -.2, 4.2), (1.0 + .16 * math.sin(t * 11), -.45, 5.1)) if dt > le - .3 else HANG)))
        if dt < 1.8: crowd(S, t, 1)
        C1 = (mix((-3.0, -9.6, 7.4), (hx + .35, -3.6, 3.55), ease(dt / 1.5)), mix((CX, 8, 5.9), (hx + .05, .4, 3.35), ease(dt / 1.5))); C2 = ((-7.4, -8.2, 3.2), (-8.7, 1.2, 4.35)); cam = (mix(C1[0], C2[0], w), mix(C1[1], C2[1], w), 35 + 11 * ease(dt / 1.5) - 4 * w)
        if w < .7: m.pop('SIL', 0)
        else: m.pop('MAX', 0)
    elif k == 'dale':         # up from the bare feet to the hat
        SIL((-9, 1.55, on(0, 0, 6), dict(L=HOLD, R=HANG)), (1.75, 99, on(.25, -.7, -10), dict(L=HOLD, R=HANG))); w = ease((dt - .1) / 2.2); cam = (mix((-8.0, -3.4, 1.6), (-9.6, -2.6, 5.9), w), mix((-9.1, 3.2, 1.9), (-9.0, 2.8, 5.9), w), 42, 6 - 11 * u)
        if w < .55: m.clear()
    elif k in ('dale2', 'ron1', 'a1_ron', 'a2_dale', 'a3_pri', 'loser2', 'after'):
        n = {'a3_pri': 'PRIYA', 'ron1': 'BIGRON', 'a1_ron': 'BIGRON', 'loser2': 'BIGRON'}.get(k, 'DALE'); x, y = SPOTS[n]
        K = dict(ron1=[(0, 'grump', 'cross', 'cross', (0, 0, 0)), (.3, 'proud', 'hip', 'hip', (-12, -4, 5)), (le + .1, 'grin', 'cross', 'cross', (0, -5, -4))],
                 dale2=[(0, 'worry', 'chin', 'rest', (-10, 0, 4)), (.6, 'sad', 'chest', 'rest', (-8, 0, -6)), (le + .55, 'neutral', *R0, (0, 0, 0)), (le + .9, 'shock', 'cheeks', 'cheeks', (0, -6, 0))],
                 a1_ron=[(0, 'neutral', *R0, N0), (.25, 'proud', 'wide', 'wide', (0, -5, 5)), (le + .3, 'shock', 'low', 'rest', (0, 0, 0)), (le + .8, 'grump', 'cross', 'cross', (0, 4, -4))],
                 a2_dale=[(0, 'shock', 'cheeks', 'cheeks', (-14, 0, 0)), (.8, 'pain', 'tocam', 'cheeks', (-12, -3, 4)), (le + .2, 'shock', 'tocam', 'cheeks', (-14, -4, -4))],
                 a3_pri=[(0, 'neutral', *R0, N0), (.25, 'smug', 'chin', 'rest', (0, -4, 5)), (1.2, 'proud', 'chest', 'hip', (8, -5, -4)), (le + .5, 'grump', 'cross', 'cross', (0, 3, 4))],
                 loser2=[(0, 'grin', 'buzzup', 'buzzup', (0, 4, 0)), (.35, 'angry', 'buzzup', 'buzzup', (0, 6, 5))],
                 after=[(0, 'angry', 'hip', 'tocam', (-12, -3, 4)), (le * .45, 'scream', 'hip', 'tocam', (-14, -6, -4)), (le + .1, 'angry', 'hip', 'tocam', (-12, 0, 5))])[k]
        ot = dict(DALE='worry', BIGRON='grump', PRIYA='smug'); away = k in ('after',); [A(q, K if q == n else [(0, ot[q], *R0, (12 if q == 'PRIYA' else -14, 0, 0))], m if q == n else {}) for q in ('DALE', 'BIGRON', 'PRIYA') if not (away and q == 'BIGRON')]
        if k == 'dale2': SIL((le + .45, 99, fl(x + .5, 5.0, 0), dict(L=HOLD, R=((.85, -.2, 4.2), (1.0 + .16 * math.sin(t * 11), -.45, 5.1)))))
        if k == 'after': j = ease((dt - le * .38) / .22); dog(S, Matrix.Translation((x + .1, y - 1.02, 1.0 + .84 * j + .22 * math.sin(math.pi * min(max((dt - le * .38) / .35, 0), 1)))), bark=.5 + .5 * math.sin(t * 22), wag=math.sin(t * 24)) if j > 0 else None
        s = 1 if k in ('a1_ron', 'a2_dale', 'ron1') else -1; dz = .45 * (n == 'BIGRON'); lo = .30 * (k == 'after'); cam = (mix((x + s * 1.35, -1.7, 3.8 + dz), (x - s * .5, -.8 - 1.0 * lo, 3.35 + dz), ease(u)), (x, y, 3.24 + dz - lo), 45 - 3 * (n == 'BIGRON') - 5 * (k in ('after', 'dale2')), s * 4 * (1 - 2 * u))
    elif k in ('q1', 'q2', 'q3'):
        TR([(0, 'dead', *R0, N0), (.9, 'worry', 'chin', 'rest', (10, 0, 6)), (2, 'dead', *R0, (-6, 0, 0))], [(0, 'neutral', *R0, (-8, 0, 0)), (1.2, 'grump', 'chin', 'rest', (4, 4, 0))], [(0, 'neutral', *R0, (-10, 0, 0)), (1.0, 'smug', 'rest', 'chin', (6, 0, 4))]); s = -1 if k == 'q2' else 1
        cam = (mix((s * 3.0, -4.8, 4.6), (-s * 1.6, -4.0, 3.4), ease(u)), (0, 3.0, 3.75), 33) if k != 'q3' else (mix((0, -7.2, 5.4), (.6, -4.2, 3.3), ease(u)), (0, 3.0, 3.75), 34, 3 * math.sin(u * 3))
    elif k.endswith('_lock'):
        w = {'q1_lock': (('PRIYA', .35, 'smug', 'proud'), ('BIGRON', .75, 'grump', 'proud'), ('DALE', 1.2, 'dead', 'happy')), 'q2_lock': (('BIGRON', .3, 'sly', 'proud'), ('PRIYA', .7, 'smug', 'proud'), ('DALE', 1.15, 'pain', 'worry')), 'q3_lock': (('PRIYA', .3, 'smug', 'proud'), ('BIGRON', .8, 'worry', 'grump'), ('DALE', 1.4, 'pain', 'worry'))}[k]; L = lk(a, w); TR(L['DALE'], L['BIGRON'], L['PRIYA']); hud['lock'] = {n: q for n, q, _, _ in w}
        s = -1 if k == 'q2_lock' else 1; an = math.radians(-90 + s * (34 - 56 * ease(u))); cam = ((7.4 * math.cos(an), 3.0 + 7.4 * math.sin(an), 3.1 + .5 * u), (0, 3.0, 3.75), 33, -s * 2)
    elif k in ('a1', 'a2', 'a3', 'after2'):
        K = dict(a2=[(0, 'sly', 'chin'), (.12, 'wow', 'tocam', None, (0, -4, 5)), (le, 'grin', 'wide', None, (0, -4, -4))], after2=[(0, 'shock', 'down', None, (12, 0, 0)), (.4, 'scream', 'wide', None, (12, -5, 5)), (le + .2, 'dead', 'down', None, (0, 0, 0)), (le + .9, 'worry', 'shrug', None, (8, 0, 5))]).get(k) or [(0, 'sly', 'chin'), (.12, 'wow', dict(a1='up', a3='low')[k], None, (0, -4, 5)), (.95, 'grin', 'present', None, (-5, 0, -3)), (1.7, 'wow', 'wide', None, (4, -5, 4))]
        MX(*K); s = -1 if k == 'a2' else 1; w = out(dt / .35); cam = (mix(mix((hx + s * 1.8, -5.4, 3.0), (hx + s * .9, -3.3, 3.3), w), (hx - s * .3, -3.0, 3.6), ease(u)), (hx, .4, 3.3), 48, s * 6 * (1 - w))
        if k == 'a1': SIL((-9, 99, fl(hx - 1.7, 3.6, 14), dict(L=HOLD, R=((.7, -.3, 4.1), (.62, -.75, 4.6))))); cam = (cam[0], (hx - .25, .4, 3.65), 42, cam[3])
        if k == 'a2': SIL((.35, 99, fl(hx + .15, 2.3, 0), dict(L=LOOM, R=LOOM, hunch=.3 + .4 * ease((dt - .4) / .8)))); cam = (cam[0], (hx, .4, 3.85), 40, cam[3])
        if k == 'a3': SIL((-9, le - .25, fl(hx - 1.7, 3.6, 14), dict(L=HOLD if dt < .75 else FLAIL, R=HANG if dt < .75 else FLAIL))); cam = (cam[0], (hx - .25, .4, 3.65), 42, cam[3])
    elif k == 'scores':
        TR([(0, 'worry', *R0, (8, 0, 0)), (1.0, 'happy', *R0, (12, 0, 0))], [(0, 'worry', *R0, N0), (1.0, 'grin', *R0, (0, 0, 0))], [(0, 'smug', *R0, (0, -5, 0)), (1.0, 'proud', *R0, (0, -6, 0))]); w = ease((dt - .1) / 1.0); cam = (mix((3.4, -2.6, 2.5), (.1, -1.6, 2.9), w), mix((2.2, 3, 2.5), (0, 3, 2.95), w), 32)
    elif k == 'loser':
        x, y = SPOTS['BIGRON']; TR([(0, 'worry', *R0, (-18, 0, 0))], [(0, 'neutral', *R0, N0), (1.0, 'sly', *R0, (0, -4, 4)), (le - .7, 'grin', 'buzz', 'buzz', (0, 4, 0))], [(0, 'smug', *R0, (18, 0, 0))], 'BIGRON'); cam = (mix((x - 1.7, -3.2, 3.6), (x - .1, -1.0, 3.7), ease(u)), (x, y, 3.7), 38, -6 * ease(u)); o.update(amb=.8); o['lights'] += [((x + .3, .8, 6.6), '#ffe2a8', 2.2, .8)]
    elif k == 'strap':        # the size difference
        SIL((-9, 99, on(-1.0, .2, 34), dict(L=HOLD, R=HANG, head=(0, 14 * ease(u), 0)))); RON(on(1.35, -.5, -38), [(0, 'proud', *R0, (0, -4, 0)), (.6, 'neutral', *R0, (0, -16, 0)), (1.1, 'worry', *R0, (0, -26, 0))], arms=guard); w = ease(u); cam = (mix((-7.0, -5.4, 1.5), (-8.0, -7.4, 2.4), w), mix((-8.4, 3, 3.0), (-9.0, 3, 4.25), w), 40, 5 - 8 * u)
    elif k == 'plug':
        SIL((-9, 99, on(-1.1, .3, 34), dict(L=HOLD, R=((.85, -.2, 4.2), (1.0 + .16 * math.sin(t * 9), -.45, 5.1))))); RON(on(1.0, -.4, -38), [(0, 'angry', *R0, N0)], arms=guard, show=False)
        MX((0, 'wow', 'up', None, (0, -4, -4)), (.6, 'talk', 'chest', None, (6, 0, 5)), (le * .62, 'grin', 'tocam', None, (-4, 0, -4)), (le - .1, 'sly', 'wide', None, (0, -4, 5)), pos=(-6.5, -3.0)); m.pop('SIL', 0); w = out(dt / .4); cam = (mix(mix((-9.0, -11.6, 3.0), (-8.6, -10.4, 3.3), w), (-7.6, -9.8, 3.4), ease(u)), (-7.85, 0, 3.85), 52, -4 * (1 - w))
    elif k in ('tie', 'turn', 'fact', 'joints'):
        near = fl(-7.35, -1.35, 0); f0 = (W0('fact', 8) - a) if k == 'fact' else 0; cir = math.sin(t * 1.2)
        ring = (on(-1.0 + .3 * cir, .2, 34), dict(L=HOLD, R=HANG)); gone = k == 'joints' or (k == 'fact' and dt > f0)
        if k == 'fact': SIL((-9, f0, *ring), (f0 + .75, 99, near, dict(L=HOLD, R=HANG, hunch=.10 + .35 * ease((dt - f0 - .8) / 1.2))))
        elif k == 'joints': SIL((-9, 99, near, dict(L=mixp(HOLD, LOOM, ease(dt / .5)), R=mixp(HANG, LOOM, ease(dt / .5)), hunch=.45 + .35 * ease(dt / .7))))
        else: SIL((-9, 99, *ring))
        RON(on(1.0 - .3 * cir, -.4, -38), [(0, 'angry', *R0, N0)] if not gone else [(0, 'angry', *R0, N0), (f0 + .3 if k == 'fact' else 0, 'worry', 'shrug', 'shrug', (30, 0, 0))], **({} if gone else dict(arms=guard)))
        dance(*dict(tie=[(0, 'grin'), (.5, 'talk'), (2.0, 'sly')], turn=[(0, 'talk'), (1.4, 'sly')], fact=[(0, 'talk'), (1.6, 'proud'), (f0 + .9, 'sly'), (f0 + 1.6, 'worry')], joints=[(0, 'worry'), (.3, 'shock')])[k])
        C = dict(tie=((-9.6, -12.2, 3.0), (-8.0, -11.4, 3.5)), turn=((-6.2, -11.6, 2.4), (-7.2, -11.0, 3.2)), fact=((-9.4, -11.2, 2.6), (-7.6, -11.8, 3.4)), joints=((-7.6, -11.0, 3.2), (-7.2, -9.2, 3.6)))[k]; cam = (mix(*C, ease(u)), (-8.1, 0, 3.95) if k != 'joints' else mix((-8.0, 0, 3.95), (-7.2, 0, 4.2), ease(u)), 60 if k != 'joints' else 50)
    elif k == 'back':
        SIL((-9, 99, on(-1.45, .5, 38), dict(L=HOLD, R=HANG, head=(0, 12, 12 * math.sin(t * 2))))); RON(on(.75, -.6, -22), [(0, 'angry', *R0, (0, -8, 0)), (.8, 'scream', *R0, (6, -12, 5)), (le + .1, 'angry', *R0, (0, -8, 0))], arms=guard); cam = (mix((-7.2, -4.0, 3.2), (-8.6, -3.6, 3.7), ease(u)), (-8.55, 3, 4.15), 42, -5 + 8 * u)
    elif k == 'pops':
        i = sum(dt > p for p in POPT); sh = math.exp(-(dt - POPT[max(i - 1, 0)]) * 9) * (i > 0)
        if i < 3:
            side = (-1, 1, -1)[i]; pw = [ease(1 - abs(dt - p) / .16) for p in POPT[:2]]; pn = tuple(mix(FI[j], PU[j], max(pw)) for j in (0, 1)) + ('fist',); up = mixp(HANG, UP, ease((dt - .62) / .2)); RON(on(0, -.7, side * 34 if i else -34), [(0, 'angry', *R0, (0, -6, 0)), (.65, 'shock', *R0, (0, -20, 0))], arms=(pn, FI2) if i else (FI2, pn), show=False)
            SIL((-9, POPT[0], on(-1.5, .2, 40), dict(L=HOLD, R=HANG)), (POPT[0] + .10, POPT[1], on(1.5, .2, -40), dict(L=HOLD, R=HANG)), (POPT[1] + .10, 99, on(-1.1, .9, 20), dict(L=up, R=up, sack=(0, -.35, 6.4), sackrot=180, hunch=.2)), sway=0)
        else: SIL((-9, 99, on(-1.35, .5, 24), dict(L=HANG, R=HANG, sack=None)), sway=0); BAG(on(.55, -.6), [(0, 'shock', (0, 0, 0))], 2 * sh)
        m.clear(); cam = ((-8.3 + (.5, -.7, .4, .2)[i], -7.0 + .9 * (dt % .4), 3.2), (-9.0, 3, 4.05), 50, (4, -5, 3, -3)[i]); hud['cut'] = i; shake = .12 * math.sin(t * 65) * sh * (1 if i == 3 else .4); hud['pops'] = [a + p for p in POPT]
    elif k == 'mummy':
        SIL((-9, 99, on(-1.35, .5, 24), dict(L=((.8, -.1, 3.9), (.35, -.42, 3.5)), R=((.8, -.1, 3.9), (.35, -.42, 3.5)), sack=None, head=(20, 8, 6 * math.sin(t * 4))))); BAG(on(.55, -.6), [(0, 'shock', (0, -4, 0)), (.15, 'scream', (-8, -8, 5)), (le + .1, 'angry', (24, 0, -5)), (le + .7, 'worry', (0, 0, 5))], 1.2 if dt < le else .5); cam = (mix((-7.9, -4.6, 3.1), (-8.9, -5.6, 3.5), ease(u)), (-8.85, 3, 4.0), 42, 4 * (1 - 2 * u))
    elif k == 'tilt':         # a very small dog against a very large ghost
        x = 3.4 - 3.4 * out(dt / .7); hop = abs(math.sin(dt * 13)) * .16; fr_ = dt > .55; j = .35 * abs(math.sin((dt - .55) * 9)) if fr_ else 0
        SIL((-9, 1.55, on(-1.35 - .5 * ease((dt - .6) / .6), .6, 24, j), dict(L=FLAIL if fr_ else HANG, R=((.95, -.1, 5.0), (1.35 + .2 * math.sin(t * 30), -.2, 5.8)) if fr_ else HANG, sack=None, step=.35 * math.sin(t * 24) if fr_ else 0, head=(0, 0, 18 * math.sin(t * 25)) if fr_ else (-20, 14, 0)))); BAG(on(1.45, .3), [(0, 'angry', (-20, 0, 0)), (.8, 'shock', (-20, 0, 0)), (1.7, 'proud', (0, 0, 0))], .3)
        D = on(x - .1, -1.0) @ Matrix.Translation((0, 0, hop)) @ Matrix.Scale(1.35, 4); m['DOG'] = dog(S, D, bark=max(0, math.sin((dt - .1) * 18)), wag=math.sin(t * 26)); m.pop('BIGRON', 0); m.pop('SIL', 0); cam = (mix((-7.2, -5.6, 2.2), (-8.8, -6.2, 2.7), ease(u)), mix((-8.8, 3, 2.9), (-9.0, 3, 3.6), ease(u)), 47, 4 - 7 * u); shake = .03 * math.sin(t * 50) * (.5 < dt < 1.6)
    elif k == 'after3':
        BAG(on(.35, -.3), [(0, 'dead', (0, 0, 0)), (.3, 'grump', (-8, -3, 4)), (le + .1, 'dead', (0, 2, -4)), (le + .9, 'worry', (26, 6, 0))], .35); m['DOG'] = dog(S, on(-.55, -1.35) @ Matrix.Rotation(math.radians(12), 4, 'Z') @ Matrix.Scale(1.25, 4), bark=0, wag=math.sin(t * 22)); cam = (mix((-7.9, -3.6, 3.0), (-9.0, -5.0, 2.9), ease(u)), mix((-8.75, 3, 3.6), (-9.05, 3, 3.0), ease(u)), 42, 3 - 5 * u)
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.7, 'sly', 'wide', None, (4, 0, -4)), pos=(4.0, .8)); cam = (mix((2.4, -5.2, 3.0), (5.2, -4.6, 3.7), ease(u)), (4.8, 1.4, 3.2), 42)
    else:                     # he is back: loops into the first shot
        MX((0, 'sly', 'tocam', None, (0, 0, -4)), (.75, 'grin', 'chest', None, (4, 0, 5)), (1.1, 'sly', 'tocam', None, (0, 4, 0)), (le + .35, 'neutral', 'down', None, (0, 0, 0)), (le + .8, 'worry', 'down', None, (8, 0, 4))); SIL((le + .10, 99, BEH, dict(L=HOLD, R=HANG, hunch=.1 + .3 * ease((dt - le) / 1.4)))); w = ease((dt - le + .2) / 1.0); o.update(amb=1 - .5 * w, tint=None)
        if w > .3: o['lights'] = [((hx + .8, -2.6, 5.2), '#ffe2b0', 3.0, .75 * w)]; m.pop('MAX', 0); m.pop('SIL', 0)
        cam = (mix((hx + 1.3, -4.6, 3.2), (hx + .3, -4.7, 3.7), ease(u * 1.3)), mix((hx, .4, 3.25), (hx - .15, 2, 4.3), w), 40, 2 * math.sin(t))
    loc, tgt, lens, roll = (*cam, 0) if len(cam) == 3 else cam; hh = lambda s, f=1: .022 * (math.sin(t * 1.9 * f + s) + .6 * math.sin(t * 3.1 * f + 2 * s)); loc = np.array(loc) + [hh(1), hh(2), hh(3)]; tgt = np.array(tgt) + [hh(4) + shake, 0, hh(5) + shake * .7]
    S.camera(tuple(loc), tuple(tgt), lens, 1080, 1920, 1, roll + 12 * hh(6)); o['focus'] = float(np.linalg.norm(loc - tgt)) * .95; hud['heads'] = {n: S.project(p) for n, p in m.items()}
    if boxes:
        bx, g = max(boxes, key=lambda q: q[1]); P = [S.project(p) for p in bx]; hud['sil'] = [min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P), g] if min(p[2] for p in P) > .3 else [0, 0, 1080, 1920, g]
    if 'label' in hud: hud['label'] = (hud['label'][0], S.project(hud['label'][1]))
    return o, hud
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[3] == 'dance': w, n = int(sys.argv[4]), int(sys.argv[5]); J = [(f'{i // 2:05d}h', (i / 2 + .01) / 15) for i in range(1, int(TOTAL * 30), 2)]; jobs = [q for j, q in enumerate(J) if (j // 6) % n == w]      # in-between frames only
    elif sys.argv[3] == 'at': jobs = [(f'{float(x):06.2f}', float(x)) for x in sys.argv[4].split(',')]
    else: w, n = int(sys.argv[3]), int(sys.argv[4]); N = int(TOTAL * 15); jobs = [(f'{i:05d}', (i + .01) / 15) for i in range(N) if (i // 8) % n == w]
    S = Scene(); build(S); bpy.context.view_layer.update()
    for p in S.parts[1:]:                          # the lighting truss must not stripe anybody's face
        if min((p['ob'].matrix_world @ Vector(c)).z for c in p['ob'].bound_box) > 7.6: p['ob'].visible_shadow = False
    for nm, t in jobs:
        fn = f'{OUT}/{nm}.jpg'
        if os.path.exists(fn): continue
        t0 = time.time(); S.clear(); o, hud = frame(S, t); im = S.render(None, **o); im.save(fn + '.tmp', 'JPEG', quality=94); json.dump(hud, open(f'{OUT}/{nm}.json', 'w')); os.replace(fn + '.tmp', fn); print(nm, hud['shot'], round(time.time() - t0, 2), flush=True)
