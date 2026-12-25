"""Episode 8 renderer, the Pillory. python show8.py <timing> <out> <worker> <n> [fps] | <out> at t1,t2 | <out> dance <worker> <n>"""
from acting import *
from pillory import *
from studio import tubes
import bend, studio; studio.tvcam = lambda S: None      # the TV camera stood in the wheel's way
OUT = sys.argv[2]
LE = {}
for l in LN:
    if l['who']: LE[l['shot']] = l['t1'] - SH[l['shot']][0]      # when the talking stops, on the shot clock
import sync2; from sync2 import POPT; SY = sync2.Sync(TM); bt, drops, DN_ = SY.bt, SY.drops, SY.ND
KR = 1.16                                              # Ron never quite went back to his old size
def tallron(t, sw=1): return Matrix.Translation((*SPOTS['BIGRON'], .16 * (1 - pulse(t)) * BOP[0])) @ Matrix.Rotation(math.radians(2 * sw * math.cos(math.pi * t / BEAT) * BOP[0]), 4, 'Y') @ Matrix.Translation((0, 0, 3.05 * KR))
def mixp(A, B, w): return tuple(mix(p, q, w) for p, q in zip(A, B))
def rz(a): return Matrix.Rotation(math.radians(a), 4, 'Z')
def ry(a): return Matrix.Rotation(math.radians(a), 4, 'Y')
HOLD = ((.30, -.30, -.30), (.30, -.66, -.10), 'open'); COCK = ((.42, .10, .10), (.42, .02, .62), 'fist'); THROW = ((.22, -.42, -.02), (.10, -.94, .0), 'open')
HITS = [(.22, 'tomato', -.62, .30, TOM), (.42, 'egg', .20, .72, YOLK), (.60, 'cabbage', .66, -.28, CAB), (.76, 'tomato', -.22, .74, TOM), (.92, 'egg', -.70, -.22, YOLK), (1.06, 'tomato', .62, .32, TOM), (1.20, 'cabbage', -.05, -.36, CAB)]      # when, what, where on the board / face
GULP = 1.55; EX['gape'] = dict(open=1.35, br=1.1, gap=.21, look=0)
def hand_at(name, r, s, w, off=(0, -.16, .06)):
    C = CAST[name]; sh = C['body'][0]; ar = C['arm']; sz = -.43 - 1.1 * (ar - .12); return r['M'] @ Matrix.Translation((s * (sh - ar * .8 + w[0]) + off[0], .02 + w[1] + off[1], sz + w[2] + off[2]))
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; u = (t - a) / (b - a); dt = t - a; m = {}; hud = dict(shot=k, u=u); shake = 0; le = LE.get(k, 0)
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[]); sc = dict(BIGRON=0, PRIYA=0, DALE=0); hx, hy = SPOTS['MAX']
    if t >= SH['a1'][0]: sc.update(PRIYA=1)
    if t >= SH['a2'][0]: sc.update(PRIYA=2, DALE=1)
    if t >= SH['a3'][0] + .3: sc.update(PRIYA=4)
    lit = ('BIGRON',) if t >= SH['scores'][0] + .55 else (); hud['score'] = sc; tease = k in ('tease', 'tease2', 'tease3'); jailed = t >= SH['plug'][0] or tease; out_ = t >= SH['back'][0] or tease; pied = SH['tilt'][0] + .34
    def RON_(keys): low = lambda p: (mix(p[0], (p[0][0], p[0][1], p[0][2] * 1.3), 1), (p[1][0], p[1][1] - .16, p[1][2] - .40 * (p[1][2] < -.5)), p[2]); _, L, R_, _ = pose_at(keys, dt); return dict(base=tallron(t), stretch=KR, arms=(low(L), low(R_)))
    def A(n, keys, meta=None, **q):
        if n == 'BIGRON': q.update(RON_(keys))
        return actor(S, t, dt, n, keys, meta=m if meta is None else meta, **q)
    def TR(D=None, B=None, P=None, show='DALE BIGRON PRIYA', skip=''):
        for n, K in (('DALE', D or [(0, 'happy', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])):
            if n not in skip and not (n == 'BIGRON' and jailed): A(n, K, m if n in show else {})
    def MX(*keys, pos=None, yaw=0, meta=None, **q):
        r = actor(S, t, dt, 'MAX', [(c[0], c[1], c[2], c[3] if len(c) > 3 and c[3] else 'mic', c[4] if len(c) > 4 else N0) for c in keys], pos, yaw, m if meta is None else meta, **q)
        if t >= pied: custard(S, r['H'], min((t - pied) / 2.5, 1))
        return r
    def dance(*keys):
        d, L, R_, h = bend.pose8(bt(t) - math.ceil(bt(SH['tie'][0]) - .3)); actor(S, t, dt, 'MAX', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], (-6.55, -5.0), -4, m, arms=(L, R_), hd=h, dance=d)
    def RL(ex, head=(0, 0, 0), show=False, sk=0, e=None, hands=('open', 'open')):
        """Ron in the pillory: his head bops on the beat, his fingers wiggle"""
        p = pulse(t) * BOP[0]; k_ = [(q[0], q[1], 'rest', 'rest', N0) for q in ex]; h = (head[0], head[1] + 12 * p, head[2] + 5 * math.cos(math.pi * t / BEAT) * BOP[0]); K = locked(.02 * math.sin(t * 9), sk, hands)
        r = actor(S, t, dt, 'BIGRON', k_, meta=m if show else {}, hd=h, **K); neck(S); return r
    def mess(n, H=None, e=9.):                          # the first n hits have landed
        for i, (tm, kd, x, z, c) in enumerate(HITS[:n]):
            on = abs(x) < .32 and z > 0; M_ = H @ Matrix.Translation((x * 1.05, -.47 + .10 * (i == 1), z)) if on and H else PM @ Matrix.Translation((x * 1.5, YB - .10, ZH + z * (.9 if z > 0 else 1)))
            splat(S, M_ @ ry(i * 47 % 360) if not on else M_, c, (.17 if on else .34) * (1.2 if kd == 'cabbage' and not on else 1), i, .9 if on else 0, .0)
    BOP[0] = 0 if k in ('snap', 'tilt') or tease or (k == 'joints' and t > SY.FZT) else 1
    dynamic(S, t, sc, lit)
    if k not in ('ron1', 'a2_ron', 'priya2', 'loser2'): pillory(S, .05 * math.sin(t * 47) if k == 'snap' and any(0 < dt - h[0] < .14 for h in HITS) else 0)
    if t >= SH['fact'][0] and k not in ('next', 'next2'): crate(S, Matrix.Translation((-6.35, 1.0, .02)) @ rz(12))
    RLX, RLY = -9.1, 3.3 + YB - .47; RLZ = .78 + ZH + .42      # the middle of Ron's face when he is locked in
    if jailed and k not in ('next', 'next2'): o['lights'] = [((RLX + .8, RLY - 2.8, 6.2), '#ffe2b0', 2.6, .75)]
    if tease:                                           # already being pelted, already complaining
        r = RL([(0, 'grump'), (.4, 'angry'), (1.5, 'grump')], (8 * math.sin(t * 7), -4, 4 * math.sin(t * 5)), show=True, sk=.02 * math.sin(t * 40)); mess(3 + int(t / .4), r['H'])
        for i in range(8):                              # food keeps coming
            q = (t - .3 * i + .25) / .34; x, z = ((-1.2, .5), (1.1, .1), (.5, 1.3), (-1.0, -.4), (1.2, .7), (-.4, 1.35), (.9, -.5), (-1.25, .1))[i]; kd = ('tomato', 'cabbage', 'egg')[i % 3]; c = (TOM, CAB, YOLK)[i % 3]
            if 0 < q < 1: food(S, kd, Matrix.Translation(mix((RLX + x * .4 + (1.5 if i % 2 else -1.0), RLY - 5.0, 2.9), (RLX + x, RLY + .30, 3.45 + z), q)) @ Matrix.Translation((0, 0, .9 * q * (1 - q) * 4 * .5)) @ rz(700 * q), 1.25)
            elif q >= 1: M_ = Matrix.Translation((RLX + x, 3.3 + YB - .11, 3.45 + z)); bits(S, M_, c, (q - 1) * .34, i)
        w = ease(dt / .4) if k == 'tease3' else 0; cam = ((RLX + 1.5 - .8 * t / 2.4, RLY - 4.6 + 1.0 * t / 2.4 + 1.3 * w, 3.7), (RLX + .05, RLY, RLZ - .15), 50, 4 * math.sin(t * 2.6)); shake = .03 * math.sin(t * 41)
    elif k == 'intro':
        MX((0, 'grin', 'up'), (.5, 'wow', 'wide', None, (0, -4, 3)), (1.4, 'talk', 'low', None, (4, 0, 5)), (le - 1.5, 'sly', 'side', None, (-14, 0, -4)), (le - .85, 'wow', 'wide', None, (-6, -5, 4))); TR(show=''); w = ease((dt - le + 1.3) / .45)
        C1 = (mix((-1.0, -9.5, 6.2), (hx + .9, -4.0, 3.55), ease(dt / 1.5)), mix((CX + 1.5, 8, 5.0), (hx + .15, .4, 3.4), ease(dt / 1.5))); C2 = ((-7.0, -7.0, 3.2), (-8.9, 2.5, 3.5)); cam = (mix(C1[0], C2[0], w), mix(C1[1], C2[1], w), 33 + 11 * ease(dt / 1.5) - 8 * w)
        if w > .5: m.pop('MAX', 0); hud['label'] = ('PILLORY', tuple(PM @ Vector((0, -.6, 3.75))))
    elif k in ('ron1', 'a2_ron', 'priya2', 'loser2'):
        n = 'PRIYA' if k == 'priya2' else 'BIGRON'; x, y = SPOTS[n]
        K = dict(ron1=[(0, 'dead', *R0, (14, 0, 0)), (.35, 'grump', 'chest', 'rest', (0, 4, 4)), (le + .1, 'dead', *R0, (0, 0, 0))],
                 a2_ron=[(0, 'grump', *R0, (10, 0, 0)), (.25, 'angry', 'point', 'hip', (0, 2, 4)), (le + .05, 'dead', 'shrug', 'shrug', (0, 4, -4))],
                 priya2=[(0, 'smug', *R0, (0, -4, 0)), (.5, 'proud', 'chest', 'rest', (6, -8, 4)), (le - .2, 'smug', 'chin', 'hip', (-12, -6, -4))],
                 loser2=[(0, 'neutral', *R0, (0, 0, 0)), (.2, 'wow', 'chest', 'chest', (0, -4, 5)), (le + .1, 'happy', 'up', 'up', (0, -6, -4))])[k]
        ot = dict(DALE='happy', BIGRON='grump', PRIYA='smug'); [A(q, K if q == n else [(0, ot[q], *R0, (12 if q == 'PRIYA' else -14, 0, 0))], m if q == n else {}) for q in ('DALE', 'BIGRON', 'PRIYA')]
        s = 1 if k in ('loser2', 'a2_ron') else -1; dz = .45 * (n == 'BIGRON') + .1; cam = (mix((x + s * 1.35, -2.1, 3.8 + dz), (x - s * .5, -1.2, 3.45 + dz), ease(u)), (x, y, 3.42 + dz), 42 - 3 * (n == 'BIGRON'), s * 4 * (1 - 2 * u))
    elif k in ('q1', 'q2', 'q3'):
        TR([(0, 'dead', *R0, N0), (.9, 'worry', 'chin', 'rest', (10, 0, 6)), (2, 'dead', *R0, (-6, 0, 0))], [(0, 'neutral', *R0, (-8, 0, 0)), (1.2, 'grump', 'chin', 'rest', (4, 4, 0))], [(0, 'neutral', *R0, (-10, 0, 0)), (1.0, 'smug', 'rest', 'chin', (6, 0, 4))]); s = -1 if k == 'q2' else 1
        cam = (mix((s * 3.0, -4.8, 4.6), (-s * 1.6, -4.0, 3.4), ease(u)), (0, 3.0, 3.75), 33) if k != 'q3' else (mix((0, -7.2, 5.4), (.6, -4.2, 3.3), ease(u)), (0, 3.0, 3.75), 34, 3 * math.sin(u * 3))
    elif k.endswith('_lock'):
        w = {'q1_lock': (('PRIYA', .1, 'smug', 'proud'), ('BIGRON', .25, 'grump', 'grump'), ('DALE', .4, 'grin', 'happy')), 'q2_lock': (('DALE', .1, 'grin', 'happy'), ('PRIYA', .25, 'smug', 'proud'), ('BIGRON', .4, 'neutral', 'grump')), 'q3_lock': (('BIGRON', .1, 'sly', 'proud'), ('DALE', .25, 'worry', 'happy'), ('PRIYA', .4, 'smug', 'worry'))}[k]; L = lk(a, w); TR(L['DALE'], L['BIGRON'], L['PRIYA']); hud['lock'] = {n: q for n, q, _, _ in w}
        s = -1 if k == 'q2_lock' else 1; an = math.radians(-90 + s * (34 - 56 * ease(u))); cam = ((7.4 * math.cos(an), 3.0 + 7.4 * math.sin(an), 3.1 + .5 * u), (0, 3.0, 3.75), 33, -s * 2)
    elif k in ('a1', 'a2', 'a3'):
        K = dict(a2=[(0, 'sly', 'chin'), (.12, 'wow', 'tocam', None, (0, -4, 5)), (le, 'grin', 'wide', None, (0, -4, -4))], a3=[(0, 'sly', 'chin'), (.12, 'shock', 'low', None, (0, -4, 5)), (.6, 'wow', 'tocam', None, (0, -4, -4))]).get(k) or [(0, 'sly', 'chin'), (.12, 'wow', 'up', None, (0, -4, 5)), (.95, 'grin', 'present', None, (-5, 0, -3))]
        MX(*K); s = -1 if k == 'a2' else 1; w = out(dt / .35); cam = (mix(mix((hx + s * 1.8, -5.6, 3.0), (hx + s * .9, -3.7, 3.4), w), (hx - s * .3, -3.4, 3.7), ease(u)), (hx, .4, 3.5), 46, s * 6 * (1 - w))
    elif k == 'scores':
        TR([(0, 'worry', *R0, N0), (.5, 'grin', *R0, (14, 0, 0))], [(0, 'grump', *R0, (0, 0, 0)), (.55, 'shock', *R0, (0, 6, 0))], [(0, 'smug', *R0, (0, -5, 0)), (.5, 'proud', *R0, (-14, 0, 0))]); w = ease((dt - .1) / .6); cam = (mix((-3.4, -2.6, 2.5), (.4, -2.4, 3.2), w), mix((-2.2, 3, 2.6), (.1, 3, 3.5), w), 33)
    elif k == 'loser':
        x, y = SPOTS['BIGRON']; TR([(0, 'happy', *R0, (18, 0, 0))], [(0, 'grump', *R0, N0), (.9, 'dead', 'chin', 'rest', (0, 0, 5)), (le - .6, 'neutral', *R0, (0, -4, 0))], [(0, 'smug', *R0, (-18, 0, 0))], 'BIGRON'); cam = (mix((x + 1.9, -3.8, 4.1), (x + .1, -1.6, 4.0), ease(u)), (x, y, 3.9), 37, 6 * ease(u)); o.update(amb=.8); o['lights'] = [((x - .3, .8, 6.6), '#ffe2a8', 2.2, .8)]
    elif k in ('plug', 'tie', 'fact'):
        RL(dict(plug=[(0, 'grump'), (1.8, 'dead')], tie=[(0, 'neutral'), (1.6, 'grump')], fact=[(0, 'grump'), (1.5, 'wow'), (2.2, 'happy')])[k], (8 * math.sin(t * 2), 0, 4))
        if k == 'plug': MX((0, 'wow', 'up', None, (0, -4, -4)), (.6, 'talk', 'chest', None, (6, 0, 5)), (le * .62, 'grin', 'tocam', None, (-4, 0, -4)), (le - .1, 'sly', 'wide', None, (0, -4, 5)), pos=(-6.0, -2.9)); w = out(dt / .4); cam = (mix(mix((-9.4, -11.6, 3.0), (-9.0, -10.8, 3.3), w), (-8.0, -10.2, 3.4), ease(u)), (-8.1, 0, 3.55), 47, -4 * (1 - w))
        else:
            dance(*dict(tie=[(0, 'grin'), (.5, 'talk'), (1.8, 'sly')], fact=[(0, 'talk'), (1.6, 'proud'), (2.4, 'sly')])[k]); C = dict(tie=((-9.2, -13.2, 2.9), (-8.2, -12.5, 3.3)), fact=((-6.6, -12.7, 2.5), (-7.6, -12.1, 3.1)))[k]; cam = (mix(*C, ease(u)), (-7.4, 0, 3.1), 49)
    elif k == 'back':                                    # Dale is polite about it
        r = actor(S, t, dt, 'DALE', [(0, 'worry', 'rest', 'rest', (-16, 0, 0)), (.4, 'sad', 'rest', 'rest', (-10, 4, 8)), (le + .05, 'grin', 'rest', 'rest', (-10, 0, 0))], (-5.7, .4), -30, m, arms=(HOLD, HOLD)); [food(S, q, hand_at('DALE', r, s, HOLD[1]), 1.0) for s, q in ((1, 'tomato'), (-1, 'cabbage'))]
        RL([(0, 'grump')], (22, 0, 0)); cam = (mix((-4.9, -4.0, 3.5), (-5.9, -3.3, 3.6), ease(u)), (-6.0, .6, 3.4), 40, -4 + 8 * u)
    elif k == 'joints':
        RL([(0, 'grump'), (.6, 'happy')], (6, 0, 5), show=True); MX((0, 'grin', 'up', None, (0, -4, -6)), (.75, 'talk', 'tocam', None, (0, 0, 5)), (le, 'sly', 'tocam', None, (0, 0, 0)), pos=(-5.3, -.4)); w = ease((dt - .3) / .4); q = mix(HOLD[1], COCK[1], w)
        cam = (mix((-5.6, -8.4, 3.2), (-6.7, -7.8, 3.4), ease(u)), (-7.4, 1.5, 3.2), 35, 3 * u)
    elif k == 'snap':                                    # everything at once
        g = dt - GULP; r = RL([(0, 'grump'), (.22, 'shock'), (.8, 'angry'), (1.24, 'gape')] if g < 0 else [(0, 'wow')], (6 * math.sin(dt * 13) * (g < 0), -4 - 6 * (dt > 1.25), 0), show=True, sk=.03 * math.sin(t * 50) * (dt < 1.3)) if g < 0 else RL([(0, 'gape'), (GULP + .22, 'happy')], (5 * math.sin(t * 15) * (g > .3), 4, 0), show=True)
        n = sum(dt >= h[0] for h in HITS); mess(n, r['H'])
        for i, (tm, kd, x, z, c) in enumerate(HITS):
            q = (dt - tm) / .24 + 1; on = abs(x) < .32 and z > 0; P1 = (RLX + x * 1.5, RLY + (0 if on else .35), .78 + ZH + z)
            if 0 < q < 1: food(S, kd, Matrix.Translation(mix((RLX + (2.2 if i % 2 else -1.6), RLY - 5.4, 2.6), P1, q)) @ Matrix.Translation((0, 0, 1.6 * q * (1 - q))) @ rz(600 * q) @ ry(300 * q), 1.3)
            bits(S, Matrix.Translation(P1), c, dt - tm, i)
        q = (g + .32) / .32
        if 0 < q < 1: food(S, 'tomato', Matrix.Translation(mix((RLX + 1.6, RLY - 5.0, 2.8), (RLX, RLY - .30, .78 + ZH + .06), q)) @ Matrix.Translation((0, 0, 3.0 * q * (1 - q))) @ rz(400 * q), 1.0 - .25 * q)      # straight into his mouth
        elif q >= 1 and g < .24: food(S, 'tomato', r['H'] @ Matrix.Translation((0, -.40, .13)), .82)
        cam = (mix((RLX + 1.3, RLY - 5.2, 3.9), (RLX - .2, RLY - 3.6, 3.75), ease(u)), (RLX, RLY, RLZ - .15), 50 + 3 * ease((dt - 1.3) / .4), 5 * math.sin(dt * 3)); shake = sum(.06 * math.sin(t * 60) for h in HITS if 0 < dt - h[0] < .12)
    elif k in ('pops', 'after3'):
        if k == 'pops': ch_ = math.sin(t * 15); r = RL([(0, 'happy'), (.5, 'proud'), (le - .1, 'dead'), (le + .35, 'grump')], (5 * ch_ * (dt > le or dt < .3), -3 + 5 * ch_ * (dt > le + .1), 5 * math.sin(t * 3)), show=True); cam = (mix((RLX - 1.4, RLY - 3.6, 3.7), (RLX + .4, RLY - 3.0, 3.9), ease(u)), (RLX, RLY, RLZ - .1), 50, -4 * (1 - 2 * u))
        else: r = RL([(0, 'neutral'), (.2, 'wow'), (le + .1, 'happy'), (le + .7, 'dead')], (22, -4, 4), show=True); cam = (mix((RLX + 1.8, RLY - 3.4, 3.7), (RLX + .9, RLY - 2.9, 3.9), ease(u)), (RLX, RLY, RLZ - .1), 48, 4 * (1 - 2 * u))
        mess(7, r['H'])
    elif k == 'dale3':
        actor(S, t, dt, 'DALE', [(0, 'shock', 'chest', 'chest', (-14, 0, 0)), (.4, 'wow', 'cheeks', 'cheeks', (-8, -4, 5)), (le, 'shock', 'point', 'cheeks', (0, 0, -4))], (-5.7, .4), -10, m); RL([(0, 'happy')], (16, 0, 0)); cam = (mix((-4.7, -4.0, 3.6), (-5.5, -3.0, 3.6), ease(u)), (-5.75, .5, 3.45), 40, 5 * (1 - 2 * u))
    elif k == 'after2':                                  # she has not forgotten episode seven
        w = ease((dt - le + .45) / .4); H_ = mix(HOLD[1], COCK[1], w); ha = (mix(HOLD[0], COCK[0], w), H_, 'open'); r = actor(S, t, dt, 'PRIYA', [(0, 'smug', 'rest', 'rest', (-12, 0, 0)), (.5, 'sly', 'rest', 'rest', (-8, 0, 6)), (1.3, 'angry', 'rest', 'rest', (-6, 3, -4)), (le, 'proud', 'rest', 'rest', (-10, 0, 0))], (-2.5, -2.4), -18, m, arms=(ha, POSE['hip'])); food(S, 'pie', hand_at('PRIYA', r, 1, H_, (0, -.22, .22)) @ rz(-20), .95)
        cam = (mix((-1.6, -7.2, 3.3), (-2.5, -6.0, 3.5), ease(u)), (-2.3, -2.4, 3.35), 39, -4 + 8 * u)
    elif k == 'tilt':
        q = (dt - .02) / .32; e = t - pied; r = MX((0, 'shock', 'up', None, (12, 0, 0)), pos=(-5.0, .4), hd=None if e < 0 else (0, -16 * math.exp(-e * 5) + 2, 0)); P1 = r['H'] @ Vector((0, -.50, .42))
        if q < 1: food(S, 'pie', Matrix.Translation(mix((-3.2, -4.6, 3.6), P1, q)) @ Matrix.Translation((0, 0, 1.2 * q * (1 - q))) @ rz(180 + 60 * (1 - q)) @ ry(500 * q), 1.05)
        else:
            z = 2.4 * max(e - .28, 0) ** 2; food(S, 'pie', Matrix.Translation(P1) @ Matrix.Translation((0, -.05 - .4 * max(e - .28, 0), -z)) @ Matrix.Rotation(math.radians(170 + 60 * z), 4, 'X'), 1.05) if z < 1.6 else None; bits(S, Matrix.Translation(P1), '#fbe08a', e, 5, 18, 3.8)
            if e < .34: splat(S, r['H'] @ Matrix.Translation((0, -.42, .42)), '#fbe08a', .62 + .9 * min(e, .15), 4)
        cam = (mix((-4.0, -4.6, 3.7), (-4.9, -3.3, 3.6), ease(u)), (-5.0, .4, 3.5), 42, 4 * u); shake = .14 * math.sin(t * 60) * math.exp(-e * 8) * (e > 0)
    elif k == 'mummy':
        MX((0, 'dead', 'rest', None, (0, 0, 0)), (.55, 'worry', 'rest', None, (0, 4, 6)), (le + .1, 'dead', 'shrug', None, (0, 0, -3)), pos=(-5.0, .4)); cam = (mix((-5.8, -3.2, 3.7), (-4.8, -2.7, 3.6), ease(u)), (-5.0, .4, 3.5), 42, 4 * math.sin(t * 1.4))
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.7, 'sly', 'wide', None, (4, 0, -4)), pos=(2.7, -.8)); cam = (mix((3.4, -8.4, 3.2), (4.6, -7.8, 3.8), ease(u)), (4.8, 1.0, 3.7), 36)
    else:
        MX((0, 'grin', 'tocam', None, (0, 0, -4)), (.9, 'sly', 'side', None, (6, 0, 5)), (le, 'grin', 'wide', None, (0, -4, -4)), pos=(-.2, -1.6)); TR([(0, 'grin', 'up', 'up', N0)], None, None, 'DALE', 'PRIYA')
        r = actor(S, t, dt, 'PRIYA', [(0, 'proud', 'rest', 'rest', (-8, 0, 0)), (1.0, 'sly', 'rest', 'rest', (0, 0, 5))], (1.75, -1.7), 0, m, arms=(HOLD, HOLD)); [food(S, 'pie', hand_at('PRIYA', r, s, HOLD[1], (0, -.20, .20)), .8) for s in (1, -1)]
        w = ease(dt / 1.4); cam = (mix((.9, -9.0, 3.2), (.6, -9.8, 3.8), w), mix((.7, 0, 3.4), (.8, 2, 3.8), w), 40)
    loc, tgt, lens, roll = (*cam, 0) if len(cam) == 3 else cam; hh = lambda s, f=1: .022 * (math.sin(t * 1.9 * f + s) + .6 * math.sin(t * 3.1 * f + 2 * s)); loc = np.array(loc) + [hh(1), hh(2), hh(3)]; tgt = np.array(tgt) + [hh(4) + shake, 0, hh(5) + shake * .7]
    S.camera(tuple(loc), tuple(tgt), lens, 1080, 1920, 1, roll + 12 * hh(6)); o['focus'] = float(np.linalg.norm(loc - tgt)) * .95; hud['heads'] = {n: S.project(p) for n, p in m.items()}
    if 'label' in hud: hud['label'] = (hud['label'][0], S.project(hud['label'][1]))
    return o, hud
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[3] == 'dance': w, n = int(sys.argv[4]), int(sys.argv[5]); J = [(f'{i // 2:05d}h', (i / 2 + .01) / 15) for i in range(1, int(TOTAL * 30), 2)]; jobs = [q for j, q in enumerate(J) if (j // 6) % n == w]      # in-between frames only
    elif sys.argv[3] == 'at': jobs = [(f'{float(x):06.2f}', float(x)) for x in sys.argv[4].split(',')]
    else: w, n = int(sys.argv[3]), int(sys.argv[4]); N = int(TOTAL * 15); jobs = [(f'{i:05d}', (i + .01) / 15) for i in range(N) if (i // 8) % n == w]
    S = Scene(); build(S); S.freeze(); bpy.context.view_layer.update()
    for p in S.parts[1:]:                          # the lighting truss must not stripe anybody's face
        if min((p['ob'].matrix_world @ Vector(c)).z for c in p['ob'].bound_box) > 7.6: p['ob'].visible_shadow = False
    for nm, t in jobs:
        fn = f'{OUT}/{nm}.jpg'
        if os.path.exists(fn): continue
        t0 = time.time(); S.clear(); o, hud = frame(S, t); im = S.render(None, **o); im.save(fn + '.tmp', 'JPEG', quality=94); json.dump(hud, open(f'{OUT}/{nm}.json', 'w')); os.replace(fn + '.tmp', fn); print(nm, hud['shot'], round(time.time() - t0, 2), flush=True)
