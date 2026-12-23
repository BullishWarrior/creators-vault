"""Episode 4 renderer, the Guillotine. python show4.py <timing> <out> <worker> <n> [fps] | <out> at t1,t2 | <out> dance <worker> <n>"""
from acting import *
from guillotine import *
import bend
OUT = sys.argv[2]
LE = {}
for l in LN:
    if l['who']: LE[l['shot']] = l['t1'] - SH[l['shot']][0]      # when the talking stops, on the shot clock
import sync2; from sync2 import POPT; SY = sync2.Sync(TM); bt, drops, DN_ = SY.bt, SY.drops, SY.ND
KR = 1.16                                              # Ron never quite went back to his old size
def tallron(t, sw=1): return Matrix.Translation((*SPOTS['BIGRON'], .16 * (1 - pulse(t)) * BOP[0])) @ Matrix.Rotation(math.radians(2 * sw * math.cos(math.pi * t / BEAT) * BOP[0]), 4, 'Y') @ Matrix.Translation((0, 0, 3.05 * KR))
SLAM = .35                                            # tease: the blade lands here, then we cut to the others' faces
def blade_z(t):
    k = shot_at(t); dt = t - SH[k][0]
    if k in ('tease', 'tease2'): return ZUP
    if k == 'tease3': return ZUP - (ZUP - ZCUT) * min(dt / SLAM, 1) ** 2
    if k in ('strap', 'plug'): return ZLOW
    if k in ('tie', 'turn', 'back', 'fact', 'joints'): return ZLOW + (ZUP - ZLOW) * min(drops(bt(t)) / DN_, 1)
    if k == 'pops':
        z = ZUP - .30 * ease((dt - POPT[0] + .08) / .08) - .35 * ease((dt - POPT[1] + .08) / .08); f = min(max((dt - POPT[2] + .20) / .20, 0), 1); return z - (z - ZCUT) * f ** 2
    return ZCUT if t > SH['pops'][0] else ZUP
def scarf(S, M):
    def sm_():
        g = G((-.34, -.42, -.80), (.34, .34, .10), .014); r = np.sqrt(g.x ** 2 + (g.y - .05) ** 2); f = np.sqrt((r - .165) ** 2 + ((g.z + .08) * .8) ** 2) - .075
        return mesh(g, smin(f, cap(g, (.09, -.20, -.12), (.13, -.31, -.66), .055, .075), .04))
    def col(p, n): o = np.broadcast_to(rgb('#c8433a'), (len(p), 3)).copy(); v = np.where(p[:, 2] < -.18, p[:, 2] * 9, np.arctan2(p[:, 0], p[:, 1] - .05) * 2.6); o[(v % 1) < .42] = rgb('#f3e3b4'); return o
    S.add(sm_, M, col, key=('scarf',))
def holes(S, M):
    for x, z in ((-.25, -.72), (.22, -.66), (-.12, -.95), (.24, -.98), (.07, -.80)): S.add(lambda: mesh(G((-1.1,) * 3, (1.1,) * 3, .11), ell(G((-1.1,) * 3, (1.1,) * 3, .11), (0, 0, 0), (1, 1, 1))), M @ Matrix.Translation((x, -.30, z)) @ Matrix.Scale(.042, 4), flat('#2a1a1c'), key=('ball',), hatch=.1)
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; u = (t - a) / (b - a); dt = t - a; m = {}; hud = dict(shot=k, u=u); shake = 0; le = LE.get(k, 0); LOCK = k in ('tease', 'tease2', 'tease3', 'strap', 'plug', 'tie', 'turn', 'back', 'fact', 'joints', 'pops', 'mummy')
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[]); sc = dict(BIGRON=0, PRIYA=0, DALE=0); hx, hy = SPOTS['MAX']; cutt = SH['pops'][0] + POPT[2]
    CAST['MAX'].update(flat=t >= cutt or None, stub=LOCK or None)
    if t >= SH['a1'][0]: sc.update(DALE=1, PRIYA=1)
    if t >= SH['a2'][0]: sc.update(BIGRON=1)
    lit = ('DALE', 'BIGRON', 'PRIYA') if t >= SH['scores'][0] + .95 else (); hud['score'] = sc; shake_m = 0
    def A(n, keys, meta=None, **q):
        if n == 'BIGRON': low = lambda p: (mix(p[0], (p[0][0], p[0][1], p[0][2] * 1.3), 1), (p[1][0], p[1][1] - .16, p[1][2] - .40 * (p[1][2] < -.5)), p[2]); _, L, R, _ = pose_at(keys, dt); q.update(base=tallron(t), stretch=KR, arms=(low(L), low(R)))
        r = actor(S, t, dt, n, keys, meta=m if meta is None else meta, **q)
        if n == 'DALE': scarf(S, r['M'])
        if n == 'PRIYA': holes(S, r['M'])
        return r
    def TR(D=None, B=None, P=None, show='DALE BIGRON PRIYA'):
        for n, K in (('DALE', D or [(0, 'dead', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])): A(n, K, m if n in show else {})
    def MX(*keys, pos=None, yaw=0, meta=None): return actor(S, t, dt, 'MAX', [(q[0], q[1], q[2], q[3] if len(q) > 3 and q[3] else 'mic', q[4] if len(q) > 4 else N0) for q in keys], pos, yaw, m if meta is None else meta)
    def GL(*keys, show=True, sway=0):
        """Max locked in the guillotine; keys: (time, expression, head angles)"""
        guillotine(S, blade_z(t), rope=t < cutt - .2, shake=shake_m); B, H = lying(sway); neck(S); d = pulse(t) * BOP[0]
        actor(S, t, dt, 'MAX', [(q[0], q[1], *R0, q[2] if len(q) > 2 else N0) for q in keys], meta={}, base=B, hm=H @ Matrix.Rotation(math.radians(-7 * d), 4, 'X'))
        if show: m['MAX'] = tuple(H @ Vector((0, 0, 1.30 if t < cutt else 1.0)))
    def dance(*keys):
        d, L, R, h = bend.pose(bt(t) + 3); r = actor(S, t, dt, 'DALE', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], (-7.0, -2.8), -4, m, arms=(L, R), hd=h, dance=d); scarf(S, r['M'])
    BOP[0] = 0 if k in ('pops', 'tease3') or (k == 'joints' and t > SY.FZT) else 1
    dynamic(S, t, sc, lit)
    if k == 'tease':
        GL((0, 'angry', (-6, -2, -4)), (.7, 'scream', (6, -4, 5)), (1.4, 'angry', (-8, -3, 0)), (le + .02, 'worry', (0, -12, 0))); cam = (mix(gw(1.6, -6.4, 2.6), gw(.35, -4.3, 3.2), ease(u)), mix(gw(0, -.9, 3.3), gw(0, -.9, 3.0), u), 40, 6 - 5 * u); o.update(amb=.9)
    elif k == 'tease2':
        GL((0, 'worry', (0, -14, 0)), (.15, 'shock', (0, -18, 0))); cam = (gw(1.3 - .5 * u, -4.6, 1.5), gw(0, -.9, 4.15), 34, -5 + 7 * u); shake = .03 * math.sin(t * 60); o.update(amb=.8)
    elif k == 'tease3':
        if dt < SLAM: GL((0, 'shock', (0, -16, 0))); m.clear(); cam = (gw(.5, -4.2, 1.5), gw(0, -.9, 4.1), 34, 4); hud['cut'] = 0
        else:
            w = out((dt - SLAM) / .4); TR([(0, 'shock', 'cheeks', 'cheeks', (18, 0, 0))], [(0, 'shock', *R0, (18, 0, 0))], [(0, 'pain', 'cheeks', 'rest', (18, 0, 0))], show=''); cam = ((-.6 + .5 * w, -4.2 + .7 * w, 3.6), (0, 3.0, 3.75), 36, -3); hud['cut'] = 1; shake = .14 * math.sin(t * 55) * math.exp(-(dt - SLAM) * 6)
        hud['slam'] = [a + SLAM]
    elif k == 'intro':
        MX((0, 'grin', 'down'), (.2, 'wow', 'wide', None, (0, -4, 3)), (1.45, 'talk', 'low', None, (4, 0, 5)), (le - 1.2, 'sly', 'side', None, (-14, 0, -4)), (le - .75, 'wow', 'wide', None, (-6, -5, 4)))
        TR(show=''); w = ease((dt - le + 1.25) / .6); guillotine(S, blade_z(t))
        if dt < 1.8: crowd(S, t, 1)
        C1 = (mix((-3.0, -9.6, 7.4), (hx + .35, -3.6, 3.55), ease(dt / 1.5)), mix((CX, 8, 5.9), (hx + .05, .4, 3.35), ease(dt / 1.5))); C2 = ((-6.4, -10.0, 3.2), (-8.45, 1.2, 4.45)); cam = (mix(C1[0], C2[0], w), mix(C1[1], C2[1], w), 35 + 11 * ease(dt / 1.5) - 3 * w)
        if w > .8: hud['label'] = ('GUILLOTINE', gw(0, -.7, 6.9))
        if w > .5: m.pop('MAX', 0)
    elif k == 'dale':
        x, y = SPOTS['PRIYA']; TR([(0, 'dead', *R0, (14, 0, 0))], [(0, 'dead', *R0, (14, 0, -5))], [(0, 'dead', *R0, (0, 0, -5)), (1.0, 'smug', *R0, (-8, -4, 3))], show='PRIYA'); cam = (mix((x - 2.4, -3.8, 2.4), (x - .5, -2.0, 3.4), out(u * 1.2)), mix((x, y, 2.4), (x, y, 3.25), out(u * 1.3)), 45, -4 * (1 - u))
    elif k in ('dale2', 'ron1', 'a1_ron', 'a2_dale', 'did', 'after3', 'after', 'loser'):
        n = {'dale2': 'PRIYA', 'after': 'PRIYA', 'loser': 'PRIYA', 'a1_ron': 'BIGRON', 'after3': 'BIGRON'}.get(k, 'DALE'); x, y = SPOTS[n]
        K = dict(dale2=[(0, 'dead', *R0, (0, 3, 0)), (.4, 'proud', 'chest', 'rest', (0, -5, 5)), (1.2, 'dead', 'hip', 'hip', (0, 0, -4)), (le + .4, 'smug', *R0, (-10, -4, 5))],
                 ron1=[(0, 'worry', *R0, (-6, 0, 0)), (.4, 'worry', 'chest', 'chest', (0, 4, 5)), (1.2, 'happy', 'chest', 'chest', (0, -4, -5)), (le + .4, 'dead', 'chest', 'rest', (0, 3, 6))],
                 a1_ron=[(0, 'neutral', *R0, N0), (.25, 'proud', 'wide', 'wide', (0, -5, 5)), (le + .3, 'shock', 'low', 'rest', (0, 0, 0)), (le + .8, 'grump', 'cross', 'cross', (0, 4, -4))],
                 a2_dale=[(0, 'worry', *R0, (-6, 0, 0)), (.4, 'sad', 'shrug', 'shrug', (0, 5, -6)), (le + .25, 'dead', *R0, (0, 3, 0)), (le + .9, 'happy', *R0, (6, 0, 5))],
                 did=[(0, 'worry', *R0, (0, 6, 4)), (.15, 'happy', 'up', 'rest', (0, -3, -5)), (le + .3, 'grin', 'up', 'rest', (0, -5, 6)), (le + 1.0, 'dead', *R0, (0, 3, 0))],
                 loser=[(0, 'smug', 'hip', 'rest', (0, 8, 0)), (1.1, 'proud', 'hip', 'rest', (0, 5, 4)), (le - .9, 'smug', 'hip', 'rest', (-16, -4, 5)), (le + .1, 'grin', 'hip', 'rest', (-14, -5, -4))],
                 after=[(0, 'smug', 'chin', 'rest', (-12, -3, 5)), (.7, 'proud', 'chin', 'hip', (-12, -5, -5))],
                 after3=[(0, 'grump', *R0, N0), (.15, 'proud', 'hip', 'hip', (0, -4, 6)), (le + .2, 'grin', 'wide', 'hip', (14, -5, -6)), (le + 1.0, 'proud', 'hip', 'hip', (-12, -5, 5))])[k]
        ot = dict(DALE='dead', BIGRON='grump', PRIYA='smug'); q_ = {}
        if k == 'loser': ra = ((.20, -.26, -.44), (.14, -.60, -.22), 'fist'); q_['arms'] = (pl('hip'), ra)
        for q in ('DALE', 'BIGRON', 'PRIYA'):
            r = A(q, K if q == n else [(0, ot[q], *R0, (12 if q == 'PRIYA' else -14, 0, 0))], m if q == n else {}, **(q_ if q == n else {}))
            if q == 'PRIYA' and k == 'loser': P = r['M'] @ Matrix.Translation((-(CAST['PRIYA']['body'][0] - .105 * .8) - .14, -.66, -.56)) @ Matrix.Rotation(math.radians(-24), 4, 'X'); S.block((0, 0, .16), (.21, .012, .27), '#f6ecca', P); [S.block((0, -.014, .33 - .075 * i), (.15 if i else .08, .003, .013), '#3a2a30', P) for i in range(5)]
            if q == 'BIGRON' and t >= SH['after3'][0]: h = r['H']; quiff(S, h @ Matrix.Translation((0, .0, .10)) @ Matrix.Scale(1.12, 4) @ Matrix.Rotation(math.radians(6 * math.sin(math.pi * t / BEAT)), 4, 'Y'))
        s = 1 if k in ('a1_ron', 'a2_dale', 'ron1') else -1; dz = .45 * (n == 'BIGRON'); top = .15 * (k == 'after3'); cam = (mix((x + s * 1.35, -1.7, 3.8 + dz), (x - s * .5, -.8, 3.35 + dz), ease(u)), (x, y, 3.24 + dz + top), 45 - 3 * (n == 'BIGRON') - 3 * (k == 'after3'), s * 4 * (1 - 2 * u))
    elif k in ('q1', 'q2', 'q3'):
        TR([(0, 'dead', *R0, N0), (.9, 'worry', 'chin', 'rest', (10, 0, 6)), (2, 'dead', *R0, (-6, 0, 0))], [(0, 'neutral', *R0, (-8, 0, 0)), (1.2, 'grump', 'chin', 'rest', (4, 4, 0))], [(0, 'neutral', *R0, (-10, 0, 0)), (1.0, 'smug', 'rest', 'chin', (6, 0, 4))]); s = -1 if k == 'q2' else 1
        cam = (mix((s * 3.0, -4.8, 4.6), (-s * 1.6, -4.0, 3.4), ease(u)), (0, 3.0, 3.75), 33) if k != 'q3' else (mix((0, -7.2, 5.4), (.6, -4.2, 3.3), ease(u)), (0, 3.0, 3.75), 34, 3 * math.sin(u * 3))
    elif k.endswith('_lock'):
        w = {'q1_lock': (('PRIYA', .35, 'smug', 'proud'), ('BIGRON', .75, 'grump', 'proud'), ('DALE', 1.2, 'dead', 'happy')), 'q2_lock': (('BIGRON', .3, 'sly', 'proud'), ('PRIYA', .7, 'smug', 'proud'), ('DALE', 1.15, 'pain', 'happy')), 'q3_lock': (('PRIYA', .3, 'smug', 'proud'), ('BIGRON', .8, 'worry', 'grump'), ('DALE', 1.4, 'pain', 'worry'))}[k]; L = lk(a, w); TR(L['DALE'], L['BIGRON'], L['PRIYA']); hud['lock'] = {n: q for n, q, _, _ in w}
        s = -1 if k == 'q2_lock' else 1; an = math.radians(-90 + s * (34 - 56 * ease(u))); cam = ((7.4 * math.cos(an), 3.0 + 7.4 * math.sin(an), 3.1 + .5 * u), (0, 3.0, 3.75), 33, -s * 2)
    elif k in ('a1', 'a2', 'a3', 'tieline', 'loser2'):
        K = dict(tieline=[(0, 'neutral', 'chin', None, (10, 0, 5)), (.5, 'sly', 'shrug', None, (6, 0, -5)), (le + .05, 'worry', 'chin', None, (12, 0, 4))], loser2=[(0, 'shock', 'down', None, (0, -4, 0)), (.25, 'angry', 'wide', None, (12, -5, 5)), (le - .2, 'scream', 'tocam', None, (10, 0, -4))]).get(k) or [(0, 'sly', 'chin'), (.12, 'wow', dict(a1='up', a2='wide', a3='low')[k], None, (0, -4, 5)), (.95, 'grin', 'present', None, (-5, 0, -3)), (1.7, 'wow', 'wide', None, (4, -5, 4))]
        MX(*K); guillotine(S, blade_z(t)); s = -1 if k in ('a2', 'loser2') else 1; w = out(dt / .35); cam = (mix(mix((hx + s * 1.8, -5.4, 3.0), (hx + s * .9, -3.3, 3.3), w), (hx - s * .3, -3.0, 3.6), ease(u)), (hx, .4, 3.3), 48, s * 6 * (1 - w))
    elif k == 'scores':
        TR([(0, 'worry', *R0, (8, 0, 0)), (1.0, 'shock', *R0, (12, 0, 0))], [(0, 'worry', *R0, N0), (1.0, 'shock', *R0, (14, 0, 0))], [(0, 'smug', *R0, (0, -5, 0)), (1.0, 'shock', *R0, (0, 6, 0))]); w = ease((dt - .1) / 1.0); cam = (mix((-3.4, -2.6, 2.5), (0, -5.0, 3.0), w), mix((-2.2, 3, 2.5), (0, 3, 3.1), w), 34)
    elif k == 'strap':       # up from his face to the blade, waiting
        GL((0, 'worry', (-20, 4, 0)), (.55, 'worry', (22, 0, 0)), (1.0, 'shock', (0, -14, 0))); w = ease(u); cam = (mix(gw(-2.0, -4.9, 2.0), gw(1.2, -5.6, 2.3), w), mix(gw(0, -.9, 2.6), gw(0, -.9, 3.6), w), 40, 5 - 9 * u)
    elif k == 'plug':        # the advert goes out on time, even with his head in the machine
        GL((0, 'dead', (0, 0, 0)), (.3, 'grin', (0, -4, -5)), (1.6, 'talk', (6, -3, 5)), (le * .62, 'wow', (-5, -4, -4)), (le - .1, 'grin', (0, 0, 4))); w = out(dt / .4); cam = (mix(mix(gw(.9, -4.6, 2.2), gw(.6, -3.9, 2.6), w), gw(-.5, -3.6, 2.9), ease(u)), gw(0, -.9, 2.95), 40, -4 * (1 - w))
    elif k in ('tie', 'turn', 'fact', 'joints'):
        E = dict(tie=[(0, 'grump'), (1.5, 'worry', (0, -10, 0))], turn=[(0, 'worry', (12, 0, 0)), (1.3, 'angry', (18, 0, 0))], fact=[(0, 'neutral', (10, 0, 0)), (1.6, 'dead', (14, -4, 4))], joints=[(0, 'worry', (16, 0, 0)), (.8, 'shock', (18, -4, 0))])[k]; q = bt(t) % 3; shake_m = .02 * math.sin(t * 60) * (2.45 < q < 2.9); GL(*E)
        dance(*dict(tie=[(0, 'grin'), (.5, 'talk'), (2.4, 'grin')], turn=[(0, 'talk'), (1.4, 'happy')], fact=[(0, 'talk'), (1.6, 'proud'), (2.6, 'happy')], joints=[(0, 'sly'), (1.3, 'wow')])[k])
        C = dict(tie=((-9.6, -12.2, 3.0), (-8.0, -11.4, 3.5)), turn=((-6.2, -11.6, 2.4), (-7.2, -11.0, 3.2)), fact=((-9.4, -11.2, 2.6), (-7.6, -11.8, 3.4)), joints=((-7.8, -11.6, 3.0), (-7.6, -10.2, 3.0)))[k]; cam = (mix(*C, ease(u)), (-8.25, 0, 3.95), 63 if k != 'joints' else 56); shake = .035 * math.sin(t * 60) * (2.45 < q < 2.9)
    elif k == 'back':
        GL((0, 'worry', (-8, 0, 0)), (.3, 'pain', (0, -4, 6)), (1.0, 'sad', (10, 0, -6)), (le + .2, 'dead', (0, -8, 4))); cam = (mix(gw(-1.3, -4.1, 2.7), gw(.8, -3.7, 3.1), ease(u)), gw(0, -.9, 2.95), 42, -5 + 8 * u)
    elif k == 'pops':
        i = sum(dt > p for p in POPT); sh = math.exp(-(dt - POPT[max(i - 1, 0)]) * 9) * (i > 0); shake_m = .04 * math.sin(t * 70) * sh; GL((0, 'shock', (0, -16, 0)), (.6, 'scream', (0, -16, 0)), (.95, 'shock', (0, 0, 0))); m.clear()
        q = [((-1.3, -4.8, 1.7), (0, -.9, 4.0), 5), ((1.3, -4.6, 1.8), (0, -.9, 3.8), -6), ((.4, -5.6, 2.7), (0, -.9, 3.4), 3)][min(i, 2) if i else 0]; cam = (gw(*q[0]), gw(*q[1]), 34 + 4 * (dt % .4) if i < 2 else 36, q[2]); hud['cut'] = i; shake = .12 * math.sin(t * 65) * sh; hud['pops'] = [a + p for p in POPT]
        if dt >= POPT[2]: f = (dt - POPT[2]) / .6; quiff(S, lying()[1] @ Matrix.Translation((.9 * f, -.5 - .9 * f, 1.9 * f - 1.5 * f * f + .10)) @ Matrix.Rotation(3.2 * f, 4, 'Y'))
    elif k == 'mummy':
        shake_m = .012 * math.sin(t * 50) * (dt < le); GL((0, 'shock', (0, -10, 0)), (.2, 'scream', (0, -8, 5)), (le + .1, 'sad', (0, 6, -8)), (le + .6, 'pain', (14, 8, 4))); w = ease((dt - le * .8) / .8); cam = (mix(mix(gw(.6, -3.9, 3.2), gw(.1, -3.2, 3.5), ease(dt / le)), gw(1.4, -6.2, 2.9), w), mix(gw(0, -.9, 2.9), gw(.3, -.9, 2.2), w), 40, 4 * (1 - 2 * u)); shake = .03 * math.sin(t * 55) * (dt < le); quiff(S, GM @ Matrix.Translation((.95, -1.75, -.70)) @ Matrix.Rotation(.5, 4, 'Z'))
    elif k in ('tilt', 'after2'):
        K = [(0, 'dead', 'down', None, N0), (.35, 'neutral', 'ear', None, (0, -6, 6)), (.75, 'worry', 'ear', None, (0, -8, -5)), (1.1, 'dead', 'down', None, (0, 3, 0))] if k == 'tilt' else [(0, 'dead', 'down', None, (0, 2, 0)), (.3, 'grin', 'present', None, (0, 0, 5)), (le + .2, 'grin', 'wide', None, (0, -3, -4)), (le + 1.0, 'sad', 'down', None, (0, 6, 5))]
        MX(*K); guillotine(S, blade_z(t), rope=False)
        cam = (mix((hx + 1.3, -3.6, 3.9), (hx + .3, -2.6, 4.5), ease(u)), (hx, .4, 3.4), 46, 4 * (1 - u)) if k == 'tilt' else (mix((hx + .3, -2.6, 4.5), (hx - .7, -3.4, 4.1), ease(u)), (hx, .4, 3.4), 46, -3 * u)
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.7, 'sly', 'wide', None, (4, 0, -4)), pos=(4.0, .8)); cam = (mix((2.4, -5.2, 3.0), (5.2, -4.6, 3.7), ease(u)), (4.8, 1.4, 3.2), 42)
    else:
        MX((0, 'sly', 'tocam', None, (0, 0, -4)), (.75, 'grin', 'chest', None, (4, 0, 5)), (1.4, 'sly', 'tocam', None, (0, 4, 0)), (2.3, 'grin', 'tocam', None, (0, 0, 6))); guillotine(S, blade_z(t), rope=False); cam = (mix((hx + 1.3, -4.6, 3.2), (hx - .1, -2.0, 3.55), ease(u)), (hx, .4, 3.25), 40, 3 * math.sin(t * 1.5))
    loc, tgt, lens, roll = (*cam, 0) if len(cam) == 3 else cam; hh = lambda s, f=1: .022 * (math.sin(t * 1.9 * f + s) + .6 * math.sin(t * 3.1 * f + 2 * s)); loc = np.array(loc) + [hh(1), hh(2), hh(3)]; tgt = np.array(tgt) + [hh(4) + shake, 0, hh(5) + shake * .7]
    S.camera(tuple(loc), tuple(tgt), lens, 1080, 1920, 1, roll + 12 * hh(6)); o['focus'] = float(np.linalg.norm(loc - tgt)) * .95; hud['heads'] = {n: S.project(p) for n, p in m.items()}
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
