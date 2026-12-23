"""Episode 3 renderer, the Iron Maiden. python show3.py <timing> <out> <worker> <n> [fps] | <out> at t1,t2 | <out> dance <worker> <n>"""
from acting import *
from maiden import *
import bend
OUT = sys.argv[2]
LE = {}
for l in LN:
    if l['who']: LE[l['shot']] = l['t1'] - SH[l['shot']][0]      # when the talking stops, on the shot clock
import sync2; from sync2 import POPT; SY = sync2.Sync(TM); bt, drops, DN_ = SY.bt, SY.drops, SY.ND
CLOSED = .42                                          # how far the doors still stand open when Max stops dancing
def doors(t):
    """(left, right, bar)"""
    k = shot_at(t); dt = t - SH[k][0]
    if k == 'tease': return .62, .62, 0
    if k == 'tease2': w = ease((dt - .05) / .55); return .62 - .34 * w, .62 - .34 * w, 0
    if k == 'tease3': return .28 * (1 - ease(dt / .12)), .28 * (1 - ease(dt / .12)), 0
    if k in ('intro', 'strap', 'plug'): return .92, .92, 0
    if k in ('tie', 'turn', 'back', 'fact', 'joints'): v = .92 - (.92 - CLOSED) * min(drops(bt(t)) / DN_, 1); return v, v, 0
    if k == 'pops': return CLOSED * (1 - ease((dt - POPT[0] + .10) / .10)), CLOSED * (1 - ease((dt - POPT[1] + .10) / .10)), ease((dt - POPT[2] + .16) / .16)
    if k == 'mummy': return 0, 0, 1
    return 0, 0, 0
KR = 1.16                                              # Ron never quite went back to his old size
def tallron(t, sw=1): return Matrix.Translation((*SPOTS['BIGRON'], .16 * (1 - pulse(t)) * BOP[0])) @ Matrix.Rotation(math.radians(2 * sw * math.cos(math.pi * t / BEAT) * BOP[0]), 4, 'Y') @ Matrix.Translation((0, 0, 3.05 * KR))
LEAKS = [(-.27, -.72, -.95), (.24, -.66, .80), (-.13, -.92, -.30), (.28, -.98, 1.15), (-.29, -1.02, -.70), (.08, -.80, .28)]
def leaks(S, t, on, B):
    """cartoon gag: she drinks, and water squirts out of little holes in her jacket"""
    if on <= 0: return
    for i, (x, z, sx) in enumerate(LEAKS):
        g = ease((on - .13 * i) / .22) * (1 + .07 * math.sin(t * 21 + i * 2))
        if g <= .02: continue
        f = lambda q: (x + sx * .85 * q, -.24 - .75 * q, z + .95 * q - 1.55 * q * q); Q = np.linspace(0, g, 15); P = [f(q) for q in Q]; lo, hi = np.min(P, 0) - .09, np.max(P, 0) + .09
        def jet(P=P, lo=lo, hi=hi):
            g_ = G(lo, hi, .021); d = None
            for j, (p, q) in enumerate(zip(P, P[1:])): c = cap(g_, p, q, .046 - .0012 * j, .046 - .0012 * (j + 1)); d = c if d is None else np.minimum(d, c)
            return mesh(g_, d)
        S.add(jet, B, flat('#7fd0e4'), hatch=.1, glow=.45)
        for j in range(4): q = g * (1.02 + .34 * ((t * 2.6 + j / 4 + i * .17) % 1)); S.add(lambda: mesh(G((-1.1,) * 3, (1.1,) * 3, .11), ell(G((-1.1,) * 3, (1.1,) * 3, .11), (0, 0, 0), (1, 1, 1))), B @ Matrix.Translation(f(q)) @ Matrix.Scale(.030 + .014 * (j % 2), 4), flat('#c9eef4'), key=('ball',), hatch=.1, glow=.5)
def glass(S, B, tip, level):
    M = B @ Matrix.Translation((-.04, -.60, .02)) @ Matrix.Rotation(math.radians(-62 * tip), 4, 'X'); S.add(lambda: tubes([((0, 0, 0), (0, 0, .34))], .115, 16), M, flat('#d7eef0'), key=('glass',), hatch=.3, glow=.25)
    if level > .05: S.add(lambda: tubes([((0, 0, .02), (0, 0, .02 + .26 * level))], .121, 16), M, flat('#5fbcd3'), hatch=.2, glow=.3)
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; u = (t - a) / (b - a); dt = t - a; m = {}; hud = dict(shot=k, u=u); shake = 0; le = LE.get(k, 0)
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[]); sc = dict(BIGRON=0, PRIYA=0, DALE=0); hx, hy = SPOTS['MAX']
    if t >= SH['a1'][0]: sc.update(DALE=1, PRIYA=1)
    if t >= SH['a2'][0]: sc.update(PRIYA=2, BIGRON=1)
    if t >= SH['a3_dale'][0] + .9: sc.update(DALE=3)
    if t >= SH['a3'][0] + .5: sc.update(BIGRON=3)
    lit = ('PRIYA',) if t >= SH['scores'][0] + .95 else (); hud['score'] = sc
    def A(n, keys, meta=None, **q):
        if n == 'BIGRON': low = lambda p: (mix(p[0], (p[0][0], p[0][1], p[0][2] * 1.3), 1), (p[1][0], p[1][1] - .16, p[1][2] - .40 * (p[1][2] < -.5)), p[2]); _, L, R, _ = pose_at(keys, dt); q.update(base=tallron(t), stretch=KR, arms=(low(L), low(R)))
        return actor(S, t, dt, n, keys, meta=m if meta is None else meta, **q)
    def TR(D=None, B=None, P=None, show='DALE BIGRON PRIYA'):
        for n, K in (('DALE', D or [(0, 'dead', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])): A(n, K, m if n in show else {})
    def MX(*keys, pos=None, yaw=0, meta=None): return actor(S, t, dt, 'MAX', [(q[0], q[1], q[2], q[3] if len(q) > 3 and q[3] else 'mic', q[4] if len(q) > 4 else N0) for q in keys], pos, yaw, m if meta is None else meta)
    def PRI(*keys, fwd=0, sway=0, show=True):
        """Priya standing in the cabinet"""
        maiden(S, *doors(t), shake=shake_m, soft=('all',) if k in ('mummy', 'pops', 'tease3', 'strap', 'back') else ()); actor(S, t, dt, 'PRIYA', [(q[0], q[1], q[2] if len(q) > 2 else 'cheeks', q[3] if len(q) > 3 else 'cheeks', q[4] if len(q) > 4 else N0) for q in keys], meta=m if show else {}, base=inmate(sway + .03 * math.cos(math.pi * t / BEAT) * BOP[0], .05 * (1 - pulse(t)) * BOP[0], fwd))
    shake_m = 0
    def dance(*keys):
        d, L, R, h = bend.pose(bt(t) + 3); actor(S, t, dt, 'MAX', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], (-6.1, -3.0), -4, m, arms=(L, R), hd=h, dance=d)
    BOP[0] = 0 if k in ('pops', 'tease3', 'after_') or (k == 'joints' and t > SY.FZT) else 1
    dynamic(S, t, sc, lit)
    if k == 'tease':
        PRI((0, 'angry', 'tocam', 'hip', (-6, -2, -4)), (1.2, 'grump', 'cross', 'cross', (0, -6, 3)), (1.7, 'angry', 'wide', 'wide', (6, -4, 5)), (le + .02, 'worry', 'cheeks', 'cheeks', (0, 0, 0)), fwd=.35); cam = (mix(mw(1.3, -5.4, 3.3), mw(.35, -3.7, 3.6), ease(u)), mix(mw(0, 0, 3.0), mw(0, 0, 3.35), u), 44, 6 - 5 * u); o.update(amb=.9)
    elif k == 'tease2':
        PRI((0, 'worry', 'cheeks', 'cheeks'), (.2, 'shock', 'cheeks', 'cheeks'), fwd=.1); cam = (mw(2.9 - .7 * u, -5.6, 2.4), mw(0, -.4, 2.9), 40, -5 + 7 * u); shake = .03 * math.sin(t * 60); o.update(amb=.8)
    elif k == 'tease3':
        shake_m = .05 * math.sin(t * 70) * math.exp(-max(dt - .1, 0) * 7) * (dt > .1); PRI((0, 'shock', 'cheeks', 'cheeks'), fwd=.42 * ease((dt - .15) / .25)); m.clear(); w = out(dt / .8); cam = (mix(mw(.2, -5.4, 3.4), mw(-.5, -9.2, 3.0), w), mix(mw(0, 0, 3.4), mw(0, 0, 3.5), w), 40, -3 + 5 * u); shake = .16 * math.sin(t * 55) * math.exp(-max(dt - .1, 0) * 5) * (dt > .1); hud['slam'] = [a + .1]
    elif k == 'intro':
        MX((0, 'grin', 'down'), (.2, 'wow', 'wide', None, (0, -4, 3)), (1.45, 'talk', 'low', None, (4, 0, 5)), (le - 1.2, 'sly', 'side', None, (-14, 0, -4)), (le - .75, 'wow', 'wide', None, (-6, -5, 4)))
        TR(show=''); w = ease((dt - le + 1.25) / .6); maiden(S, *doors(t))
        if dt < 1.8: crowd(S, t, 1)
        C1 = (mix((-3.0, -9.6, 7.4), (hx + .35, -3.6, 3.55), ease(dt / 1.5)), mix((CX, 8, 5.9), (hx + .05, .4, 3.35), ease(dt / 1.5))); C2 = ((-6.6, -9.4, 3.6), (-8.55, 1.2, 4.35)); cam = (mix(C1[0], C2[0], w), mix(C1[1], C2[1], w), 35 + 11 * ease(dt / 1.5) - 3 * w); hud['label'] = ('IRON MAIDEN', mw(0, 0, 6.75)) if w > .8 else None
        if w > .5: m.pop('MAX', 0)
        if hud['label'] is None: del hud['label']
    elif k == 'dale':
        x, y = SPOTS['BIGRON']; TR([(0, 'dead', *R0, (14, 0, 0)), (.8, 'shock', *R0, (16, -12, 0))], [(0, 'dead', *R0, (0, 0, -5)), (1.0, 'grump', *R0, (8, 0, 3))], [(0, 'smug', *R0, (-14, -6, 0))], show='BIGRON'); cam = (mix((x + 2.4, -3.8, 2.4), (x + .5, -2.2, 3.7), out(u * 1.2)), mix((x, y, 2.6), (x, y, 3.75), out(u * 1.3)), 45, 4 * (1 - u))
    elif k in ('dale2', 'ron1', 'a1_ron', 'loser2', 'a2_dale', 'a3_dale', 'a1_pri'):
        n = {'dale2': 'BIGRON', 'a1_ron': 'BIGRON', 'a2_dale': 'DALE', 'a3_dale': 'DALE'}.get(k, 'PRIYA'); x, y = SPOTS[n]
        K = dict(dale2=[(0, 'dead', *R0, (0, 3, 0)), (.4, 'sad', 'shrug', 'shrug', (0, 5, 6)), (1.2, 'grump', 'hip', 'hip', (0, 14, -4)), (le + .3, 'dead', *R0, (0, 2, 5))],
                 ron1=[(0, 'smug', *R0, (-12, 0, 0)), (.4, 'proud', 'chest', 'rest', (0, -6, 4)), (1.4, 'smug', 'present', 'hip', (8, -3, -4)), (le + .2, 'proud', 'chin', 'rest', (0, -8, 5))],
                 a1_ron=[(0, 'neutral', *R0, N0), (.25, 'proud', 'wide', 'wide', (0, -5, 5)), (le + .3, 'shock', 'low', 'rest', (0, 0, 0)), (le + .8, 'grump', 'cross', 'cross', (0, 4, -4))],
                 loser2=[(0, 'shock', *R0, N0), (.3, 'angry', 'tocam', 'rest', (0, 0, 4)), (1.0, 'worry', 'shrug', 'shrug', (0, 3, -5)), (le + .3, 'shock', 'cheeks', 'cheeks', (0, -3, 0))],
                 a2_dale=[(0, 'worry', *R0, (-6, 0, 0)), (.4, 'sad', 'shrug', 'shrug', (0, 5, -6)), (le + .25, 'dead', *R0, (0, 3, 0)), (le + .9, 'happy', *R0, (6, 0, 5))],
                 a3_dale=[(0, 'worry', *R0, (-6, 0, 0)), (.3, 'worry', 'shrug', 'shrug', (0, 3, 6)), (le + .1, 'shock', 'low', 'low', (0, -3, 0)), (le + .55, 'happy', 'up', 'up', (0, -8, -5))], a1_pri=[(0, 'neutral', *R0, N0), (.15, 'smug', 'chin', 'rest', (8, -3, 6))])[k]
        ot = dict(DALE='dead', BIGRON='grump', PRIYA='smug'); [A(q, K if q == n else [(0, ot[q], *R0, (12 if q == 'PRIYA' else -14, 0, 0))], m if q == n else {}) for q in ('DALE', 'BIGRON', 'PRIYA')]
        s = 1 if k in ('a1_ron', 'a2_dale', 'ron1') else -1; dz = .45 * (n == 'BIGRON'); cam = (mix((x + s * 1.35, -1.7, 3.8 + dz), (x - s * .5, -.8, 3.35 + dz), ease(u)), (x, y, 3.24 + dz), 45 - 3 * (n == 'BIGRON'), s * 4 * (1 - 2 * u))
    elif k in ('q1', 'q2', 'q3'):
        TR([(0, 'dead', *R0, N0), (.9, 'worry', 'chin', 'rest', (10, 0, 6)), (2, 'dead', *R0, (-6, 0, 0))], [(0, 'neutral', *R0, (-8, 0, 0)), (1.2, 'grump', 'chin', 'rest', (4, 4, 0))], [(0, 'neutral', *R0, (-10, 0, 0)), (1.0, 'smug', 'rest', 'chin', (6, 0, 4))]); s = -1 if k == 'q2' else 1
        cam = (mix((s * 3.0, -4.8, 4.6), (-s * 1.6, -4.0, 3.4), ease(u)), (0, 3.0, 3.75), 33) if k != 'q3' else (mix((0, -7.2, 5.4), (.6, -4.2, 3.3), ease(u)), (0, 3.0, 3.75), 34, 3 * math.sin(u * 3))
    elif k.endswith('_lock'):
        w = {'q1_lock': (('PRIYA', .35, 'smug', 'proud'), ('BIGRON', .75, 'grump', 'proud'), ('DALE', 1.2, 'dead', 'happy')), 'q2_lock': (('PRIYA', .3, 'smug', 'proud'), ('BIGRON', .7, 'grump', 'grin'), ('DALE', 1.15, 'pain', 'happy')), 'q3_lock': (('PRIYA', .3, 'smug', 'proud'), ('BIGRON', .8, 'worry', 'grump'), ('DALE', 1.4, 'pain', 'worry'))}[k]; L = lk(a, w); TR(L['DALE'], L['BIGRON'], L['PRIYA']); hud['lock'] = {n: q for n, q, _, _ in w}
        s = -1 if k == 'q2_lock' else 1; an = math.radians(-90 + s * (34 - 56 * ease(u))); cam = ((7.4 * math.cos(an), 3.0 + 7.4 * math.sin(an), 3.1 + .5 * u), (0, 3.0, 3.75), 33, -s * 2)
    elif k in ('a1', 'a2', 'a3'):
        MX((0, 'sly', 'chin'), (.12, 'wow', dict(a1='up', a2='wide', a3='low')[k], None, (0, -4, 5)), (.95, 'grin', 'present', None, (-5, 0, -3)), (1.7, 'wow', 'wide', None, (4, -5, 4))); maiden(S, .92, .92); s = -1 if k == 'a2' else 1; w = out(dt / .35); cam = (mix(mix((hx + s * 1.8, -5.4, 3.0), (hx + s * .9, -3.3, 3.3), w), (hx - s * .3, -3.0, 3.6), ease(u)), (hx, .4, 3.3), 48, s * 6 * (1 - w))
    elif k == 'scores':
        TR([(0, 'worry', *R0, (8, 0, 0)), (1.0, 'happy', *R0, (12, 0, 0))], [(0, 'worry', *R0, N0), (1.0, 'grin', *R0, (14, 0, 0))], [(0, 'smug', *R0, (0, -5, 0)), (1.0, 'shock', *R0, (0, 6, 0))]); w = ease((dt - .1) / 1.0); cam = (mix((-3.4, -2.6, 2.5), (1.9, -1.6, 2.9), w), mix((-2.2, 3, 2.5), (2.1, 3, 2.75), w), 32)
    elif k == 'loser':
        x, y = SPOTS['PRIYA']; TR([(0, 'happy', *R0, (18, 0, 0))], [(0, 'grin', *R0, (18, 0, 0))], [(0, 'smug', *R0, (0, -6, 0)), (.7, 'neutral', *R0, N0), (1.3, 'shock', 'chest', 'rest', (0, -4, 0))], 'PRIYA'); cam = (mix((x - 1.7, -3.0, 3.4), (x - .1, -.5, 3.5), ease(u)), (x, y, 3.42), 38, -6 * ease(u)); o.update(amb=.8); o['lights'] += [((x + .3, .8, 6.2), '#ffe2a8', 2.2, .8)]
    elif k == 'strap':       # first proper look inside: up past the spikes to her face
        PRI((0, 'worry', 'cheeks', 'cheeks', (-20, 4, 0)), (.55, 'worry', 'cheeks', 'cheeks', (22, 0, 0)), (1.0, 'shock', 'cheeks', 'cheeks', N0)); w = ease(u); cam = (mix(mw(-2.0, -5.2, 1.5), mw(1.0, -5.0, 3.9), w), mix(mw(.2, 0, 1.5), mw(0, 0, 3.2), w), 42, 5 - 9 * u)
    elif k in ('tie', 'turn', 'fact', 'joints'):
        E = dict(tie=[(0, 'grump', 'cross', 'cross'), (1.5, 'worry', 'cheeks', 'cheeks')], turn=[(0, 'worry', 'cheeks', 'cheeks'), (1.6, 'shock', 'cheeks', 'cheeks')], fact=[(0, 'neutral', 'hip', 'hip', (10, 0, 0)), (1.6, 'angry', 'hip', 'hip', (14, -4, 4))], joints=[(0, 'worry', 'cheeks', 'cheeks'), (.8, 'shock', 'cheeks', 'cheeks')])[k]; q = bt(t) % 3; shake_m = .03 * math.sin(t * 60) * (2.45 < q < 2.9); PRI(*E)
        dance(*dict(tie=[(0, 'grin'), (.5, 'talk'), (2.4, 'grin')], turn=[(0, 'talk'), (1.4, 'sly')], fact=[(0, 'talk'), (1.6, 'proud'), (2.6, 'sly')], joints=[(0, 'sly'), (1.3, 'wow')])[k])
        C = dict(tie=((-9.6, -12.2, 3.0), (-8.0, -11.4, 3.5)), turn=((-6.2, -11.6, 2.4), (-7.2, -11.0, 3.2)), fact=((-9.4, -11.2, 2.6), (-7.6, -11.8, 3.4)), joints=((-7.8, -11.6, 3.0), (-7.6, -10.2, 3.0)))[k]; cam = (mix(*C, ease(u)), (-7.85, 0, 3.8), 50 if k != 'joints' else 49); shake = .035 * math.sin(t * 60) * (2.45 < q < 2.9)
    elif k == 'back':
        PRI((0, 'neutral', 'rest', 'rest', (-8, 0, 0)), (.4, 'smug', 'hip', 'hip', (0, -4, 4)), (1.2, 'angry', 'hip', 'tocam', (24, 4, 0)), (le + .2, 'grump', 'cross', 'cross', (0, -6, -5)), fwd=.55); cam = (mix(mw(-1.3, -4.7, 3.5), mw(.8, -4.2, 3.9), ease(u)), mw(0, 0, 3.2), 44, -5 + 8 * u)
    elif k == 'pops':
        i = sum(dt > p for p in POPT); sh = math.exp(-(dt - POPT[max(i - 1, 0)]) * 9) * (i > 0); shake_m = .05 * math.sin(t * 70) * sh; PRI((0, 'shock', 'cheeks', 'cheeks'), (.6, 'scream', 'cheeks', 'cheeks'), (1.0, 'shock', 'cheeks', 'cheeks'), fwd=.42 * ease((dt - 1.05) / .3)); m.clear()
        q = [((-2.4, -5.2, 3.2), (-.4, -.6, 2.9), 5), ((2.4, -5.2, 2.6), (.4, -.6, 2.7), -6), ((.3, -6.0, 2.2), (0, -.6, 2.3), 4)][max(i - 1, 0)]; cam = (mw(*q[0]), mw(*q[1]), 42 + 5 * (dt % .4), q[2]); hud['cut'] = max(i, 1); shake = .12 * math.sin(t * 65) * sh; hud['pops'] = [a + p for p in POPT]
    elif k == 'mummy':       # only her face shows, through the bars
        shake_m = .02 * math.sin(t * 50) * (dt < le); PRI((0, 'angry', 'cheeks', 'cheeks', (0, 0, 0)), (.5, 'scream', 'cheeks', 'cheeks', (-8, -3, 4)), (1.2, 'angry', 'cheeks', 'cheeks', (8, 0, -4)), (le + .15, 'dead', 'cheeks', 'cheeks', (0, 4, 8)), fwd=.44, show=False); w = ease((dt - le * .55) / 1.0); cam = (mix(mix(mw(.6, -3.9, 3.4), mw(.1, -3.0, 3.25), ease(dt / le)), mw(1.2, -9.6, 2.6), w), mix(mw(0, -.8, 3.22), mw(0, 0, 3.5), w), 42, 4 * (1 - 2 * u)); shake = .03 * math.sin(t * 55) * (dt < le)
    elif k in ('after', 'tilt', 'after2'):
        x, y = SPOTS['PRIYA']; B = Matrix.Translation((x, y, 3.05 + .10 * (1 - pulse(t)))) @ Matrix.Rotation(math.radians(1.5 * math.cos(math.pi * t / BEAT)), 4, 'Y'); on = (dt - 1.35) if k == 'tilt' else 9 if k == 'after2' else -1; sip = ease((dt - .30) / .35) * (1 - ease((dt - 1.10) / .25)) if k == 'tilt' else 0
        hold = ((.20, -.34, -.42 + .22 * sip), (-.13 - .18 * sip, -.62, -.02 + .48 * sip), 'fist'); hold0 = ((.16, -.26, -.46), (-.06, -.62, -.44), 'fist'); w = 0 if k == 'after' else ease(dt / .35) if k == 'tilt' and dt < 1.1 else 1 - ease((dt - 1.1) / .3) if k == 'tilt' else 0; ra = (mix(hold0[0], hold[0], w), mix(hold0[1], hold[1], w), 'fist')
        E = dict(after=[(0, 'dead', *R0, (0, 3, 0)), (.8, 'neutral', *R0, (-14, 0, 4))], tilt=[(0, 'proud', *R0, (0, -4, 0)), (.35, 'dead', *R0, (0, -14, 0)), (1.1, 'smug', *R0, (0, 0, 4)), (1.75, 'neutral', *R0, (0, 14, 0)), (2.35, 'shock', *R0, (0, 12, 0))], after2=[(0, 'dead', *R0, (0, 4, 0)), (.5, 'smug', *R0, (0, -4, 5)), (le + .3, 'proud', *R0, (0, -7, -4)), (le + 1.2, 'dead', *R0, (0, 6, 5))])[k]
        _, L, _, _ = pose_at(E, dt); actor(S, t, dt, 'PRIYA', E, meta=m, arms=(L if k != 'after2' else pl('hip'), ra), base=B); GB = B @ Matrix.Translation((-(CAST['PRIYA']['body'][0] - .105 * .8) - ra[1][0] - .04, ra[1][1] + .47, -.43 - 1.1 * (.105 - .12) + ra[1][2] - .04)); glass(S, GB, sip, 1 - .55 * ease((dt - .5) / .7) if k == 'tilt' else 1 if k == 'after' else .45); leaks(S, t, on, B)
        A('DALE', [(0, 'worry', *R0, (18, 0, 0)), (2.0, 'shock', *R0, (18, 0, 0))], {}); A('BIGRON', [(0, 'grump', *R0, (18, 0, 0)), (1.6, 'shock', *R0, (20, 4, 0))], {})
        if k == 'after': cam = (mix((x + 1.5, -1.6, 3.7), (x + .4, -1.3, 3.5), ease(u)), (x, y, 3.25), 42, 3 * (1 - u))
        elif k == 'tilt': w = ease((dt - 1.15) / .7); cam = (mix(mix((x + .4, -1.3, 3.5), (x - .3, -1.0, 3.55), ease(dt / 1.2)), (x - .6, -2.7, 3.45), w), mix((x, y, 3.25), (x, y, 2.95), w), 42 - 2 * w, 3 * math.sin(w * 3))
        else: w = ease((dt - le - .1) / 1.6); cam = (mix(mix((x - .6, -2.7, 3.45), (x + .3, -2.3, 3.5), ease(dt / le)), (x - 1.4, -5.6, 3.8), w), mix((x, y, 3.1), (x - .7, y, 3.0), w), 42 - 4 * w, -3 * (1 - w))
    elif k == 'plug':      # Max does an advert while Priya waits in the cabinet behind him
        PRI((0, 'grump', 'cross', 'cross', (0, -4, 0)), (le * .45, 'angry', 'cross', 'cross', (22, -4, 0)), (le * .8, 'dead', 'cross', 'cross', (14, 0, 6)), fwd=.2)
        MX((0, 'wow', 'up', None, (0, -4, -4)), (.6, 'talk', 'chest', None, (6, 0, 5)), (le * .62, 'grin', 'tocam', None, (-4, 0, -4)), (le - .1, 'sly', 'wide', None, (0, -4, 5)), pos=(-6.7, -3.0))
        w = out(dt / .4); cam = (mix(mix((-9.0, -11.6, 3.0), (-8.6, -10.4, 3.3), w), (-7.6, -9.6, 3.4), ease(u)), (-7.75, 0, 3.75), 50, -4 * (1 - w))
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.9, 'sly', 'wide', None, (4, 0, -4)), pos=(4.0, .8)); cam = (mix((2.4, -5.2, 3.0), (5.2, -4.6, 3.7), ease(u)), (4.8, 1.4, 3.2), 42)
    else:
        MX((0, 'sly', 'tocam', None, (0, 0, -4)), (.75, 'grin', 'chest', None, (4, 0, 5)), (1.4, 'sly', 'tocam', None, (0, 4, 0)), (2.3, 'grin', 'tocam', None, (0, 0, 6))); maiden(S, .92, .92); cam = (mix((hx + 1.3, -4.6, 3.2), (hx - .1, -2.0, 3.55), ease(u)), (hx, .4, 3.25), 40, 3 * math.sin(t * 1.5))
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
