"""Episode 2 renderer, the Rack. python show2.py <timing> <out> <worker> <n> [fps] | <out> at t1,t2 | <out> dance <worker> <n>"""
from acting import *
from rack import *
import bend
OUT = sys.argv[2]; SOOT = dict(soot=1, skin='#e9977a')
LE = {}
for l in LN:
    if l['who']: LE[l['shot']] = l['t1'] - SH[l['shot']][0]      # when the talking stops, on the shot clock
import sync2; from sync2 import POPT; SY = sync2.Sync(TM); bt, drops, DN_ = SY.bt, SY.drops, SY.ND
def spring(u): return 0 if u <= 0 else 1 - math.exp(-9 * u) * math.cos(26 * u)
def stretch_at(t):
    k = shot_at(t); a = SH[k][0]
    if k == 'tease': return 1.0
    if k in ('tease2',): return 1.0
    if k == 'tease3': return 1 + .22 * spring(t - a - .02)
    if k in ('tie', 'turn', 'back', 'fact', 'joints'): return 1 + .36 * drops(bt(t)) / DN_
    if k == 'pops': return 1.36 + .10 * sum(spring(t - a - p) for p in POPT)
    if k == 'mummy': return 1.66
    return 1.0
def angle_at(t):
    k = shot_at(t); a = SH[k][0]
    if k == 'tease2': return 1.6 * ease((t - a - .08) / .42)
    if k == 'tease3': return 1.6 + 1.6 * out((t - a) / .5)
    if k in ('tie', 'turn', 'back', 'fact', 'joints'): return math.pi / 3 * drops(bt(t))
    if k == 'pops': return 20 + 1.05 * sum(out((t - a - p) / .22) for p in POPT)
    return 0
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; u = (t - a) / (b - a); dt = t - a; m = {}; hud = dict(shot=k, u=u); shake = 0; le = LE.get(k, 0)
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[]); sc = dict(BIGRON=0, PRIYA=0, DALE=0); hx, hy = SPOTS['MAX']
    if t >= SH['a1'][0]: sc.update(DALE=1, PRIYA=1)
    if t >= SH['a2'][0]: sc.update(PRIYA=2, BIGRON=1)
    if t >= SH['a3'][0] + .5: sc.update(PRIYA=4, DALE=3)
    lit = ('BIGRON',) if t >= SH['scores'][0] + .95 else (); hud['score'] = sc
    def A(n, keys, meta=None, **q):
        if n == 'DALE': x, y = SPOTS['DALE']; q.setdefault('over', SOOT); puffs(S, t, (x, y - .05, 4.05), (.1, -.1, .7), 5, .15, 1.6, '#8d8890', .4)
        return actor(S, t, dt, n, keys, meta=m if meta is None else meta, **q)
    def TR(D=None, B=None, P=None, show='DALE BIGRON PRIYA'):
        for n, K in (('DALE', D or [(0, 'dead', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])): A(n, K, m if n in show else {})
    def MX(*keys, pos=None, yaw=0, meta=None): return actor(S, t, dt, 'MAX', [(q[0], q[1], q[2], q[3] if len(q) > 3 and q[3] else 'mic', q[4] if len(q) > 4 else N0) for q in keys], pos, yaw, m if meta is None else meta)
    def RON(expr, hd=N0, sway=0):
        kz = stretch_at(t); B, arm, W, F = victim(kz, sway + .05 * math.cos(math.pi * t / BEAT) * BOP[0]); rack(S, angle_at(t), W, F); actor(S, t, dt, 'BIGRON', [(q[0], q[1], 'rest', 'rest', q[2] if len(q) > 2 else N0) for q in expr], meta=m, arms=(arm, arm), base=B, stretch=kz); return FOOT + 3.05 * kz
    def dance(*keys):
        d, L, R, h = bend.pose(bt(t) + 3); actor(S, t, dt, 'MAX', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], (-6.95, -3.0), -4, m, arms=(L, R), hd=h, dance=d)
    BOP[0] = 0 if k in ('pops', 'tease3', 'mummy') or (k == 'joints' and t > SY.FZT) else 1
    dynamic(S, t, sc, lit)
    if k == 'tease':
        c = RON([(0, 'angry', (-6, -4, -4)), (.5, 'grin', (8, -6, 5)), (1.2, 'proud', (0, -8, 0))]); cam = (mix(rw(1.7, -4.6, c - .2), rw(.35, -3.0, c + .25), ease(u)), mix(rw(0, 0, c - .15), rw(0, 0, c + .25), u), 44, 7 - 5 * u); o.update(amb=.85)
    elif k == 'tease2':
        RON([(0, 'shock')]); m.clear(); cam = (rw(5.0 - .8 * u, -3.1, LOW + 1.9), rw(1.9, 0, LOW + .75), 40, -5 + 7 * u); shake = .05 * math.sin(t * 60) * (dt > .1); o.update(amb=.75)
    elif k == 'tease3':
        c = RON([(0, 'scream', (6, -10, 4)), (.5, 'scream', (-8, -6, -6))], sway=.03 * math.sin(t * 40)); w = out(dt / .5); cam = (mix(rw(.2, -2.7, c + .3), rw(-1.3, -7.4, 1.2), w), mix(rw(0, 0, c + .3), rw(.2, 0, 4.3), w), 40, -4 + 6 * u); shake = .10 * math.sin(t * 55) * math.exp(-dt * 2)
    elif k == 'intro':
        MX((0, 'grin', 'down'), (.2, 'wow', 'wide', None, (0, -4, 3)), (1.45, 'talk', 'low', None, (4, 0, 5)), (le - 1.2, 'sly', 'side', None, (-14, 0, -4)), (le - .75, 'wow', 'wide', None, (-6, -5, 4)))
        TR(show=''); w = ease((dt - le + 1.25) / .6); rack(S, 0)
        if dt < 1.8: crowd(S, t, 1)
        C1 = (mix((-3.0, -9.6, 7.4), (hx + .35, -3.6, 3.55), ease(dt / 1.5)), mix((CX, 8, 5.9), (hx + .05, .4, 3.35), ease(dt / 1.5))); C2 = ((-6.3, -9.0, 3.8), (-7.9, 1.2, 4.3)); cam = (mix(C1[0], C2[0], w), mix(C1[1], C2[1], w), 35 + 11 * ease(dt / 1.5) - 3 * w); hud['label'] = ('THE RACK', rw(0, 0, LEN + .5)) if w > .8 else None
        if w > .5: m.pop('MAX', 0)
        if hud['label'] is None: del hud['label']
    elif k in ('dale', 'dale2'):
        x, y = SPOTS['DALE']; TR([(0, 'dead', *R0, (0, 0, -7)), (1.0, 'dead', *R0, (8, 0, -3))] if k == 'dale' else [(0, 'dead', *R0, (0, 0, -3)), (.5, 'sad', 'shrug', 'rest', (0, 4, 6)), (le + .25, 'dead', *R0, (0, 3, 8))], [(0, 'shock', *R0, (-20, 0, 0)), (1, 'grin', *R0, (-20, 0, 0))], show='DALE'); cam = (mix((x + 2.2, -4.2, 4.0), (x + .5, -1.6, 3.6), out(u * 1.2)), (x, y, 3.42), 46, 4 * (1 - u)) if k == 'dale' else (mix((x + .8, -.9, 3.6), (x - .5, -.35, 3.4), ease(u)), (x, y, 3.42), 43, -4 + 7 * u)
    elif k in ('ron1', 'a1_ron', 'loser2', 'a2_dale', 'a1_pri'):
        n = {'a2_dale': 'DALE', 'a1_pri': 'PRIYA'}.get(k, 'BIGRON'); x, y = SPOTS[n]
        K = dict(ron1=[(0, 'grump', *R0, (14, 0, 0)), (.3, 'angry', 'side', 'rest', (12, 0, 5)), (1.1, 'grump', 'buzz', 'buzz', (-4, 4, -4)), (le + .25, 'proud', 'cross', 'cross', (0, -4, 0))], a1_ron=[(0, 'neutral', *R0, N0), (.25, 'proud', 'wide', 'wide', (0, -5, 5)), (le + .3, 'shock', 'low', 'rest', (0, 0, 0)), (le + .8, 'grump', 'cross', 'cross', (0, 4, -4))],
                 loser2=[(0, 'grump', *R0, N0), (.25, 'angry', 'tocam', 'rest', (0, 0, 4)), (1.0, 'proud', 'hip', 'hip', (6, -6, -4))], a2_dale=[(0, 'worry', *R0, (-6, 0, 0)), (.4, 'sad', 'shrug', 'shrug', (0, 5, -6)), (le - .75, 'pain', 'cheeks', 'cheeks', (0, 0, 5)), (le + .3, 'dead', *R0, (0, 3, 0))], a1_pri=[(0, 'neutral', *R0, N0), (.15, 'smug', 'chin', 'rest', (8, -3, 6))])[k]
        ot = dict(DALE='dead', BIGRON='grump', PRIYA='smug'); [A(q, K if q == n else [(0, ot[q], *R0, (12 if q == 'PRIYA' else -14, 0, 0))], m if q == n else {}) for q in ('DALE', 'BIGRON', 'PRIYA')]
        s = 1 if k in ('a1_ron', 'a2_dale') else -1; cam = (mix((x + s * 1.35, -1.7, 3.8), (x - s * .5, -.8, 3.35), ease(u)), (x, y, 3.24), 45, s * 4 * (1 - 2 * u))
    elif k in ('q1', 'q2', 'q3'):
        TR([(0, 'dead', *R0, N0), (.9, 'worry', 'chin', 'rest', (10, 0, 6)), (2, 'dead', *R0, (-6, 0, 0))], [(0, 'neutral', *R0, (-8, 0, 0)), (1.2, 'grump', 'chin', 'rest', (4, 4, 0))], [(0, 'neutral', *R0, (-10, 0, 0)), (1.0, 'smug', 'rest', 'chin', (6, 0, 4))]); s = -1 if k == 'q2' else 1
        cam = (mix((s * 3.0, -4.8, 4.6), (-s * 1.6, -4.0, 3.4), ease(u)), (0, 3.0, 3.75), 33) if k != 'q3' else (mix((0, -7.2, 5.4), (.6, -4.2, 3.3), ease(u)), (0, 3.0, 3.75), 34, 3 * math.sin(u * 3))
    elif k.endswith('_lock'):
        w = {'q1_lock': (('PRIYA', .35, 'smug', 'proud'), ('BIGRON', .75, 'grump', 'proud'), ('DALE', 1.2, 'dead', 'happy')), 'q2_lock': (('PRIYA', .3, 'smug', 'proud'), ('BIGRON', .7, 'grump', 'grin'), ('DALE', 1.15, 'pain', 'shock')), 'q3_lock': (('PRIYA', .4, 'neutral', 'smug'), ('DALE', .85, 'worry', 'happy'), ('BIGRON', 1.4, 'worry', 'grump'))}[k]; L = lk(a, w); TR(L['DALE'], L['BIGRON'], L['PRIYA']); hud['lock'] = {n: q for n, q, _, _ in w}
        s = -1 if k == 'q2_lock' else 1; an = math.radians(-90 + s * (34 - 56 * ease(u))); cam = ((7.4 * math.cos(an), 3.0 + 7.4 * math.sin(an), 3.1 + .5 * u), (0, 3.0, 3.75), 33, -s * 2)
    elif k in ('a1', 'a2', 'a3'):
        MX((0, 'sly', 'chin'), (.12, 'wow', dict(a1='up', a2='wide', a3='tocam')[k], None, (0, -4, 5)), (.95, 'grin', 'present', None, (-5, 0, -3))); rack(S, 0); s = -1 if k == 'a2' else 1; w = out(dt / .35); cam = (mix(mix((hx + s * 1.8, -5.4, 3.0), (hx + s * .9, -3.3, 3.3), w), (hx - s * .3, -3.0, 3.6), ease(u)), (hx, .4, 3.3), 48, s * 6 * (1 - w))
    elif k == 'scores':
        TR([(0, 'worry', *R0, (8, 0, 0)), (1.0, 'happy', *R0, (12, 0, 0))], [(0, 'neutral', *R0, N0), (1.0, 'shock', *R0, (0, 4, 0))], [(0, 'smug', *R0, N0), (1.0, 'proud', *R0, (-12, 0, 0))]); w = ease((dt - .1) / 1.0); cam = (mix((-3.4, -2.6, 2.5), (.5, -1.6, 2.9), w), mix((-2.2, 3, 2.5), (.1, 3, 2.75), w), 32)
    elif k == 'loser':
        x, y = SPOTS['BIGRON']; TR([(0, 'happy', *R0, (18, 0, 0))], [(0, 'shock', *R0, N0), (.9, 'worry', *R0, (0, 3, 0)), (1.5, 'angry', 'cross', 'cross', (0, -4, 0))], [(0, 'smug', *R0, (-18, 0, 0))], 'BIGRON'); cam = (mix((x + 1.5, -3.0, 3.4), (x + .1, -.5, 3.5), ease(u)), (x, y, 3.42), 38, 6 * ease(u)); o.update(amb=.8); o['lights'] += [((x + .3, .8, 6.2), '#ffe2a8', 2.2, .8)]
    elif k == 'strap':
        c = RON([(0, 'worry', (-14, 0, 0)), (.55, 'shock', (12, -8, 0)), (1.0, 'grump', (0, 0, 0))]); w = ease(u); cam = (mix(rw(-2.6, -5.0, 1.7), rw(1.5, -4.6, 5.6), w), mix(rw(0, 0, 1.4), rw(0, 0, 5.2), w), 42, 5 - 9 * u); shake = sum(.06 * math.sin(t * 70) * math.exp(-(dt - q) * 9) for q in (.12, .85) if dt > q); hud['slam'] = [a + .12, a + .85]
    elif k in ('tie', 'turn', 'fact', 'joints'):
        E = dict(tie=[(0, 'grump'), (1.5, 'worry')], turn=[(0, 'grump'), (1.0, 'pain')], fact=[(0, 'happy'), (1.2, 'worry'), (2.2, 'pain')], joints=[(0, 'pain'), (.8, 'shock')])[k]; RON([(q[0], q[1], (6 * math.sin(t * 4), -5, 4 * math.sin(t * 3))) for q in E])
        dance(*dict(tie=[(0, 'grin'), (.5, 'talk'), (2.4, 'grin')], turn=[(0, 'talk'), (1.4, 'sly')], fact=[(0, 'talk'), (1.6, 'proud'), (2.6, 'sly')], joints=[(0, 'sly'), (1.3, 'wow')])[k])
        C = dict(tie=((-9.6, -12.0, 3.0), (-8.0, -11.2, 3.5)), turn=((-6.2, -11.4, 2.4), (-7.2, -10.8, 3.2)), fact=((-9.4, -11.0, 2.6), (-7.6, -11.6, 3.4)), joints=((-7.8, -11.4, 3.0), (-7.6, -10.0, 3.0)))[k]; cam = (mix(*C, ease(u)), (-8.45, 0, 3.9), 53 if k != 'joints' else 51); q = bt(t) % 3; shake = .035 * math.sin(t * 60) * (2.45 < q < 2.9)
    elif k == 'back':
        c = RON([(0, 'happy', (0, -4, 0)), (.5, 'proud', (8, -6, 6)), (1.5, 'happy', (-6, -4, -5)), (le + .3, 'grin', (0, -6, 8))]); cam = (mix(rw(-1.5, -3.6, c + .1), rw(.9, -3.1, c + .5), ease(u)), rw(0, 0, c + .18), 44, -5 + 8 * u)
    elif k == 'pops':
        i = sum(dt > p for p in POPT); c = RON([(0, 'shock', (0, -4, 0)), (.18, 'pin' if 'pin' in EX else 'shock', (10, -8, 8)), (.6, 'shock', (-12, -6, -8)), (1.0, 'pain', (0, -12, 6))])
        q = [((2.0, -3.6, c - .2), (.35, 0, c - .55), 5), ((-2.4, -3.9, 3.0), (0, 0, 2.7), -6), ((.4, -3.4, c + .4), (0, 0, c + .1), 4)][max(i - 1, 0)]; cam = (rw(*q[0]), rw(*q[1]), 42 + 5 * (dt % .4), q[2]); hud['cut'] = max(i, 1); shake = .10 * math.sin(t * 65) * math.exp(-(dt - POPT[max(i - 1, 0)]) * 9) * (i > 0); hud['pops'] = [a + p for p in POPT]
    elif k == 'mummy':
        c = RON([(0, 'scream', (4, -10, 4)), (.45, 'scream', (-8, -8, -5)), (le + .15, 'dead', (0, 4, 10))], sway=.03 * math.sin(t * 45) * (dt < le)); w = out(dt / .8); cam = (mix(rw(.2, -2.3, c + .4), rw(1.3, -7.9, 1.0), w), mix(rw(0, 0, c + .4), rw(.1, 0, 4.5), w), 40, 5 * (1 - u)); shake = .07 * math.sin(t * 55) * (dt < le)
    elif k in ('after', 'tilt', 'after2'):
        x, y = SPOTS['BIGRON']; kz = 2.05; sw = 2.0 * math.cos(math.pi * t / BEAT); B = Matrix.Translation((x, y, .20 * (1 - pulse(t)))) @ Matrix.Rotation(math.radians(sw), 4, 'Y') @ Matrix.Translation((0, 0, 3.05 * kz)); hz = 3.05 * kz; dl = .18 * math.sin(t * 2.2)
        arm = lambda s: ((.18, -.04, -1.05), (.12 + dl * s, -.22, -2.05), 'relax'); up = (-10 if k == 'after' else 0, 0, 0)
        E = dict(after=[(0, 'neutral', *R0, N0)], tilt=[(0, 'dead', *R0, (0, 6, 0)), (.9, 'neutral', *R0, (10, 0, 0))], after2=[(0, 'neutral', *R0, (18, 0, 0)), (.35, 'happy', *R0, (12, -3, 6)), (le + .3, 'proud', *R0, (-10, 0, -4)), (le + 1.1, 'dead', *R0, (0, 5, 6))])[k]
        actor(S, t, dt, 'BIGRON', E, meta=m if k != 'after' else {}, arms=(arm(1), arm(-1)), base=B, stretch=kz); A('DALE', [(0, 'dead', *R0, (14, 0, 0)), (.7, 'shock', *R0, (18, -26, 0))] if k == 'after' else [(0, 'shock', *R0, (18, -26, 0))], {}); A('PRIYA', [(0, 'smug', *R0, (-14, 0, 0)), (.9, 'shock', *R0, (-18, -26, 0))] if k == 'after' else [(0, 'shock', *R0, (-18, -26, 0))], {})
        if k == 'after': cam = (mix((x + 1.3, -.9, 2.5), (x + .3, -.7, 2.7), ease(u)), mix((x, y, 2.15), (x, y, 2.45), u), 40)
        elif k == 'tilt': w = ease(dt / 1.25); cam = (mix((x + .3, -.7, 2.7), (x - .6, -1.6, hz + .1), w), mix((x, y, 2.45), (x, y, hz + .40), w), 40 + 3 * w, 3 * math.sin(w * 3))
        else: w = ease((dt - le - .15) / 1.6); cam = (mix(mix((x - .6, -1.6, hz + .1), (x + .2, -.6, hz + .25), ease(dt / le)), (x + 1.6, -8.6, 4.0), w), mix((x, y, hz + .40), (x, y, 4.35), w), 43 - 4 * w, -3 * (1 - w))
    elif k == 'plug':      # Max does an advert while Ron is already strapped in behind him
        RON([(0, 'grump', (0, -4, 0)), (le * .45, 'angry', (12, -6, 0)), (le * .8, 'dead', (10, 0, 6))])
        MX((0, 'wow', 'up', None, (0, -4, -4)), (.6, 'talk', 'chest', None, (6, 0, 5)), (le * .62, 'grin', 'tocam', None, (-4, 0, -4)), (le - .1, 'sly', 'wide', None, (0, -4, 5)), pos=(-6.95, -3.0))
        w = out(dt / .4); cam = (mix(mix((-9.0, -11.6, 3.0), (-8.6, -10.4, 3.3), w), (-7.6, -9.6, 3.4), ease(u)), (-8.1, 0, 3.75), 50, -4 * (1 - w))
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.9, 'sly', 'wide', None, (4, 0, -4)), pos=(4.0, .8)); cam = (mix((2.4, -5.2, 3.0), (5.2, -4.6, 3.7), ease(u)), (4.8, 1.4, 3.2), 42)
    else:
        MX((0, 'sly', 'tocam', None, (0, 0, -4)), (.75, 'grin', 'chest', None, (4, 0, 5)), (1.4, 'sly', 'tocam', None, (0, 4, 0)), (2.3, 'grin', 'tocam', None, (0, 0, 6))); rack(S, 0); cam = (mix((hx + 1.3, -4.6, 3.2), (hx - .1, -2.0, 3.55), ease(u)), (hx, .4, 3.25), 40, 3 * math.sin(t * 1.5))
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
    for p in S.parts[1:]:                          # the lighting truss must not stripe Ron's face
        if min((p['ob'].matrix_world @ Vector(c)).z for c in p['ob'].bound_box) > 7.6: p['ob'].visible_shadow = False
    for nm, t in jobs:
        fn = f'{OUT}/{nm}.jpg'
        if os.path.exists(fn): continue
        t0 = time.time(); S.clear(); o, hud = frame(S, t); im = S.render(None, **o); im.save(fn + '.tmp', 'JPEG', quality=94); json.dump(hud, open(f'{OUT}/{nm}.json', 'w')); os.replace(fn + '.tmp', fn); print(nm, hud['shot'], round(time.time() - t0, 2), flush=True)
