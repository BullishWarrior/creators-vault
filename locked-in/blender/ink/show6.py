"""Episode 6 renderer, the Breaking Wheel. python show6.py <timing> <out> <worker> <n> [fps] | <out> at t1,t2 | <out> dance <worker> <n>"""
from acting import *
from wheel import *
from wheel import tubes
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
PM = Matrix.Translation((-9.1, 3.5, .78)); HM = PM @ Matrix.Translation((0, 0, HUB))
def rz(a): return Matrix.Rotation(math.radians(a), 4, 'Z')
PHI = -30; DX, DY = math.cos(math.radians(PHI)), math.sin(math.radians(PHI)); LX, LY = -9.9, .1      # the lane the runaway wheel comes down
STOP = 1.6                                             # when it stops on the prize
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; u = (t - a) / (b - a); dt = t - a; m = {}; hud = dict(shot=k, u=u); shake = 0; le = LE.get(k, 0); spin = None
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[]); sc = dict(BIGRON=0, PRIYA=0, DALE=0); hx, hy = SPOTS['MAX']
    if t >= SH['a1'][0]: sc.update(PRIYA=1)
    if t >= SH['a2'][0]: sc.update(PRIYA=2, BIGRON=1)
    if t >= SH['a3'][0] + .5: sc.update(BIGRON=3)
    lit = ('DALE',) if t >= SH['scores'][0] + .75 else (); hud['score'] = sc
    def RON_(keys): low = lambda p: (mix(p[0], (p[0][0], p[0][1], p[0][2] * 1.3), 1), (p[1][0], p[1][1] - .16, p[1][2] - .40 * (p[1][2] < -.5)), p[2]); _, L, R_, _ = pose_at(keys, dt); return dict(base=tallron(t), stretch=KR, arms=(low(L), low(R_)))
    def A(n, keys, meta=None, **q):
        if n == 'BIGRON': q.update(RON_(keys))
        r = actor(S, t, dt, n, keys, meta=m if meta is None else meta, **q)
        if n == 'DALE': scarf(S, r['M'])
        return r
    def TR(D=None, B=None, P=None, show='DALE BIGRON PRIYA', skip=''):
        for n, K in (('DALE', D or [(0, 'dead', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])):
            if n not in skip: A(n, K, m if n in show else {})
    def MX(*keys, pos=None, yaw=0, meta=None, **q): return actor(S, t, dt, 'MAX', [(c[0], c[1], c[2], c[3] if len(c) > 3 and c[3] else 'mic', c[4] if len(c) > 4 else N0) for c in keys], pos, yaw, m if meta is None else meta, **q)
    def dance(*keys):
        d, L, R_, h = bend.pose(bt(t) + 3); actor(S, t, dt, 'MAX', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], (-6.4, -2.9), -4, m, arms=(L, R_), hd=h, dance=d)
    def ON(H, ang, ex=None, head=(0, 0, 0), show=False):
        """wheel, and Dale tied to it if ex = [(time, expression)]"""
        W = wheel(S, H, ang)
        if ex:
            r = actor(S, t, dt, 'DALE', [(q[0], q[1], 'rest', 'rest', head) for q in ex], base=strapped(W), arms=STAR, meta=m if show else {}); scarf(S, r['M']); straps(S, W)
        return W
    def RUN(s_, ex='scream', head=None, gap=3.7, dogx=True):
        """Max legging it down the lane, the wheel gap units behind him. s_: how far Max has run"""
        q = s_ - gap; H = Matrix.Translation((LX + DX * q, LY + DY * q, R + .12 + .10 * abs(math.sin(q * 1.9)))) @ rz(PHI); ON(H, math.degrees(q / R) + 40, [(0, 'scream')]); p = t * 2 * math.pi * 2.6; sn, cs = math.sin(p), math.cos(p)
        actor(S, t, dt, 'MAX', [(0, ex, 'rest', 'rest', head or (0, 0, 7 * sn))], (LX + DX * s_, LY + DY * s_), PHI + 62, {}, arms=(((.30, -.20 * sn, -.28), (.22, -.10 - .50 * sn, -.12 + .10 * sn), 'open'), ((.30, .20 * sn, -.28), (.22, -.10 + .50 * sn, -.12 - .10 * sn), 'open')), dance=dict(drop=.10 + .09 * math.cos(2 * p), bend=-7, side=4 * sn, steps=((0, -.55 * sn, .62 * max(cs, 0)), (0, .55 * sn, .62 * max(-cs, 0)))))
        if dogx: dog(S, Matrix.Translation((LX + DX * (q - 3.0) - .4, LY + DY * (q - 3.0), .10 + .25 * abs(sn))) @ rz(PHI + 180) @ Matrix.Scale(1.25, 4), bark=max(0, math.sin(t * 19)), wag=math.sin(t * 25))
    BOP[0] = 0 if k in ('tease', 'tease2', 'tease3', 'pops', 'tilt') or (k == 'joints' and t > SY.FZT) else 1; away = t >= SH['plug'][0]; slow = 40 + 30 * t
    dynamic(S, t, sc, lit)
    if k not in ('tilt', 'after2', 'after3', 'next', 'next2', 'tease', 'tease2', 'tease3'): stand(S, PM, lever=ease((dt - .02) / .22) if k == 'joints' else 1 if k in ('pops', 'mummy') else 0)
    elif k == 'tilt': stand(S, PM, lever=1)
    if k in ('tease', 'tease2', 'tease3'): o.update(amb=.72, tint='#e2dce6', lights=[((-4.4, -2.0, 5.2), '#ffe2b0', 3.2, .7), ((-7.0, 3.0, 6.2), '#ffb0a0', 3.6, .5)])
    if k in ('tease', 'tease2', 'tease3'):          # one run at the camera, cut only by the bang
        g = t; s_ = 3.6 + 1.62 * min(g, SH['tease3'][0]); T3 = SH['tease3'][0]
        if k != 'tease3':
            RUN(s_, 'scream' if k == 'tease2' or .55 < dt < 1.1 else 'shock', (35 * ease((dt - .35) / .2) * (1 - ease((dt - 1.0) / .2)), 0, 6 * math.sin(t * 16)) if k == 'tease' else None, gap=3.9 - .55 * g / T3); px, py = LX + DX * s_, LY + DY * s_; c = 5.0 - .5 * g / T3
            cam = ((px + DX * 2.6 + DY * 5.6, py + DY * 2.6 - DX * (c + .6), 2.2), (px - DX * 1.55, py - DY * 1.55, 3.05), 39, 5 * math.sin(t * 3)); shake = .035 * math.sin(t * 47)
        else:                                       # straight over the lens
            q = ease(dt / .5); H = Matrix.Translation((-4.6, mix((1.6,), (-3.9,), q)[0], R + .12)) @ rz(-12); ON(H, 40 + 200 * dt, [(0, 'scream')]); cam = ((-4.5, -7.4, 1.9), (-4.6, 0, 3.0), 36, 10 * q); shake = .10 * math.sin(t * 63)
    elif k == 'intro':
        MX((0, 'grin', 'down'), (.2, 'wow', 'wide', None, (0, -4, 3)), (1.2, 'talk', 'low', None, (4, 0, 5)), (le - 1.35, 'sly', 'side', None, (-14, 0, -4)), (le - .85, 'wow', 'wide', None, (-6, -5, 4))); TR(show=''); w = ease((dt - le + 1.3) / .45); ON(HM, slow)
        C1 = (mix((-3.0, -9.0, 6.6), (hx + .35, -3.6, 3.55), ease(dt / 1.2)), mix((CX, 8, 5.7), (hx + .05, .4, 3.35), ease(dt / 1.2))); C2 = ((-7.6, -7.6, 3.0), (-8.6, 2.5, 4.1)); cam = (mix(C1[0], C2[0], w), mix(C1[1], C2[1], w), 35 + 11 * ease(dt / 1.2) - 4 * w)
        if w > .5: m.pop('MAX', 0); hud['label'] = ('BREAKING WHEEL', tuple(HM @ Vector((0, -.4, R + 1.0))))
    elif k in ('dale', 'a1_dale', 'a2_dale', 'loser2', 'after3'):
        n = 'BIGRON' if k == 'after3' else 'DALE'; x, y = SPOTS[n]
        K = dict(dale=[(0, 'wow', 'cheeks', 'cheeks', (-12, 0, 4)), (.5, 'grin', 'wide', 'chest', (-10, -4, -4)), (le + .1, 'happy', 'buzzup', 'buzzup', (0, -5, 5))],
                 a1_dale=[(0, 'worry', *R0, N0), (.3, 'grin', 'shrug', 'shrug', (0, 0, 7)), (le + .15, 'sad', 'shrug', 'rest', (0, 6, -5))],
                 a2_dale=[(0, 'happy', 'chest', 'chest', (0, -10, 4)), (.7, 'grin', 'chest', 'cheeks', (0, -14, -6)), (le + .3, 'dead', *R0, (0, 4, 0))],
                 loser2=[(0, 'grin', 'buzzup', 'buzzup', (0, 4, 0)), (.3, 'scream', 'up', 'up', (0, -8, 5)), (.8, 'wow', 'buzzup', 'up', (0, -6, -5)), (le + .1, 'happy', 'up', 'up', (0, -8, 4))],
                 after3=[(0, 'dead', *R0, (-20, 0, 0)), (.4, 'grump', 'chin', 'rest', (0, 0, 4)), (le + .1, 'dead', *R0, (18, 0, 0)), (le + .8, 'neutral', *R0, (0, -4, -4))])[k]
        ot = dict(DALE='happy', BIGRON='grump', PRIYA='smug'); [A(q, K if q == n else [(0, ot[q], *R0, (12 if q == 'PRIYA' else -14, 0, 0))], m if q == n else {}) for q in ('DALE', 'BIGRON', 'PRIYA') if not (q == 'DALE' and away)]
        if k == 'after3': xx_ = 6.8 - 13.0 * u; ON(Matrix.Translation((xx_, 6.0, R + .45 + .12 * abs(math.sin(xx_ * 2)))), math.degrees(xx_ / R), [(0, 'scream')]); dog(S, Matrix.Translation((xx_ + 4.4, 5.6, 1.6 + .3 * abs(math.sin(t * 13)))) @ Matrix.Scale(1.3, 4), bark=max(0, math.sin(t * 19)), wag=math.sin(t * 25))
        if k in ('dale',): ON(HM, slow)
        s = 1 if k in ('a1_dale', 'loser2') else -1; dz = .45 * (n == 'BIGRON'); cam = (mix((x + s * 1.35, -1.7, 3.8 + dz), (x - s * .5, -.8, 3.35 + dz), ease(u)), (x, y, 3.24 + dz), 45 - 3 * (n == 'BIGRON'), s * 4 * (1 - 2 * u))
        if k == 'after3': cam = (mix((x + .9, -3.6, 4.0), (x - .4, -2.8, 3.9), ease(u)), (x, y, 3.9), 40, 3 * (1 - 2 * u))
    elif k in ('q1', 'q2', 'q3'):
        TR([(0, 'dead', *R0, N0), (.9, 'worry', 'chin', 'rest', (10, 0, 6)), (2, 'dead', *R0, (-6, 0, 0))], [(0, 'neutral', *R0, (-8, 0, 0)), (1.2, 'grump', 'chin', 'rest', (4, 4, 0))], [(0, 'neutral', *R0, (-10, 0, 0)), (1.0, 'smug', 'rest', 'chin', (6, 0, 4))]); s = -1 if k == 'q2' else 1
        cam = (mix((s * 3.0, -4.8, 4.6), (-s * 1.6, -4.0, 3.4), ease(u)), (0, 3.0, 3.75), 33) if k != 'q3' else (mix((0, -7.2, 5.4), (.6, -4.2, 3.3), ease(u)), (0, 3.0, 3.75), 34, 3 * math.sin(u * 3))
    elif k.endswith('_lock'):
        w = {'q1_lock': (('PRIYA', .25, 'smug', 'proud'), ('BIGRON', .5, 'grump', 'proud'), ('DALE', .8, 'dead', 'happy')), 'q2_lock': (('DALE', .2, 'grin', 'happy'), ('PRIYA', .5, 'smug', 'proud'), ('BIGRON', .8, 'neutral', 'grump')), 'q3_lock': (('BIGRON', .25, 'sly', 'proud'), ('DALE', .55, 'worry', 'happy'), ('PRIYA', .85, 'smug', 'worry'))}[k]; L = lk(a, w); TR(L['DALE'], L['BIGRON'], L['PRIYA']); hud['lock'] = {n: q for n, q, _, _ in w}
        s = -1 if k == 'q2_lock' else 1; an = math.radians(-90 + s * (34 - 56 * ease(u))); cam = ((7.4 * math.cos(an), 3.0 + 7.4 * math.sin(an), 3.1 + .5 * u), (0, 3.0, 3.75), 33, -s * 2)
    elif k in ('a1', 'a2', 'a3', 'after2'):
        K = dict(a2=[(0, 'sly', 'chin'), (.12, 'wow', 'tocam', None, (0, -4, 5)), (le, 'grin', 'wide', None, (0, -4, -4))], a3=[(0, 'sly', 'chin'), (.12, 'shock', 'low', None, (0, -4, 5)), (.6, 'wow', 'tocam', None, (0, -4, -4))], after2=[(0, 'shock', 'down', None, (12, 0, 0)), (.3, 'scream', 'wide', None, (10, -5, 5)), (le + .15, 'sad', 'cheeks', None, (8, 6, 0)), (le + .7, 'sad', 'down', None, (0, 10, -5))]).get(k) or [(0, 'sly', 'chin'), (.12, 'wow', 'up', None, (0, -4, 5)), (.95, 'grin', 'present', None, (-5, 0, -3))]
        MX(*K); s = -1 if k == 'a2' else 1; w = out(dt / .35); cam = (mix(mix((hx + s * 1.8, -5.4, 3.0), (hx + s * .9, -3.3, 3.3), w), (hx - s * .3, -3.0, 3.6), ease(u)), (hx, .4, 3.3), 48, s * 6 * (1 - w))
        if k in ('a1', 'a3'): ON(HM, slow)
    elif k == 'scores':
        TR([(0, 'grin', *R0, (8, 0, 0)), (.75, 'shock', *R0, (0, 14, 0))], [(0, 'worry', *R0, N0), (.75, 'grin', *R0, (-14, 0, 0))], [(0, 'smug', *R0, (0, -5, 0)), (.75, 'proud', *R0, (-12, -6, 0))]); w = ease((dt - .1) / .8); cam = (mix((3.4, -2.6, 2.5), (-1.7, -1.8, 2.8), w), mix((2.2, 3, 2.5), (-1.9, 3, 2.9), w), 33)
    elif k == 'loser':
        x, y = SPOTS['DALE']; TR([(0, 'shock', *R0, N0), (.9, 'worry', 'chin', 'rest', (0, 0, 5)), (le - .6, 'wow', 'cheeks', 'cheeks', (0, -4, 0))], [(0, 'sly', *R0, (18, 0, 0))], [(0, 'smug', *R0, (18, 0, 0))], 'DALE'); cam = (mix((x - 1.7, -3.2, 3.6), (x - .1, -1.0, 3.5), ease(u)), (x, y, 3.3), 38, -6 * ease(u)); o.update(amb=.8); o['lights'] += [((x + .3, .8, 6.2), '#ffe2a8', 2.2, .8)]
    elif k == 'plug':
        ON(HM, slow, [(0, 'happy'), (1.5, 'worry')]); MX((0, 'wow', 'up', None, (0, -4, -4)), (.6, 'talk', 'chest', None, (6, 0, 5)), (le * .62, 'grin', 'tocam', None, (-4, 0, -4)), (le - .1, 'sly', 'wide', None, (0, -4, 5)), pos=(-6.3, -3.0)); w = out(dt / .4); cam = (mix(mix((-8.8, -11.6, 3.0), (-8.4, -10.4, 3.3), w), (-7.4, -9.8, 3.4), ease(u)), (-7.7, 0, 3.75), 52, -4 * (1 - w))
    elif k in ('tie', 'turn', 'fact'):
        ON(HM, slow, dict(tie=[(0, 'happy'), (1.2, 'worry')], turn=[(0, 'worry'), (1.2, 'shock')], fact=[(0, 'grin'), (2.6, 'worry')])[k]); dance(*dict(tie=[(0, 'grin'), (.5, 'talk'), (1.8, 'sly')], turn=[(0, 'talk'), (1.4, 'sly')], fact=[(0, 'talk'), (1.6, 'proud'), (2.8, 'sly')])[k])
        C = dict(tie=((-9.4, -12.2, 3.0), (-7.8, -11.4, 3.5)), turn=((-6.0, -11.6, 2.4), (-7.0, -11.0, 3.2)), fact=((-9.2, -11.2, 2.6), (-7.4, -11.6, 3.4)))[k]; cam = (mix(*C, ease(u)), (-7.9, 0, 3.75), 58)
    elif k == 'back':
        ON(HM, slow, [(0, 'shock'), (.5, 'scream'), (le + .1, 'sad')], (0, 0, 5 * math.sin(t * 5)), True); cam = (mix((-8.2, -4.4, 3.4), (-9.4, -3.6, 4.2), ease(u)), (-9.1, 3, 4.15), 40, -5 + 8 * u)
    elif k == 'joints':       # he leans on the lever
        w = ease((dt - .02) / .22); v = max(dt - .15, 0); an = slow + 700 * v * v; ON(HM, an, [(0, 'worry'), (.25, 'scream')]); spin = (tuple(HM.translation), 1400 * v / 30)
        MX((0, 'grin', 'hip', 'side', (0, -4, -6)), (.18, 'shock', 'low', 'side', (-16, 0, -5)), (le, 'dead', 'down', 'side', (0, 0, 0)), pos=(-4.35 - .12 * w, 2.9)); cam = (mix((-6.4, -6.0, 3.3), (-6.7, -5.2, 3.6), ease(u)), (-6.8, 3, 3.75), 40, 4 * u)
    elif k == 'pops':
        q = min(dt / STOP, 1); an = 90 - 1500 * (1 - q) ** 2.2 + (5 * math.sin((dt - STOP) * 22) * math.exp(-(dt - STOP) * 6) if dt > STOP else 0); ON(HM, an, [(0, 'scream'), (STOP + .05, 'dead')], (0, 0, 14 * math.sin(t * 9))); spin = (tuple(HM.translation), 1500 * 2.2 * (1 - q) ** 1.2 / STOP / 30)
        cam = (mix((-8.6, -5.4, 3.4), (-9.1, -4.3, 4.3), ease(q)), (-9.1, 3, 4.35), 41 + 3 * ease(q), 6 * (1 - q)); shake = .07 * math.sin(t * 60) * (1 - q)
        if dt > STOP: hud['label'] = ('FREE TOASTER', tuple(HM @ Vector((0, -.4, R + .8))))
    elif k == 'mummy':
        ON(HM, 90 + 1.5 * math.sin(t * 6), [(0, 'dead'), (.3, 'talk'), (.9, 'grin'), (le + .1, 'happy'), (le + .8, 'worry')], (10 * math.sin(t * 5), 0, 16 * math.cos(t * 5)), True); cam = (mix((-8.6, -3.2, 4.3), (-8.4, -2.0, 4.4), ease(u)), (-8.65, 3, 4.3), 40, 5 * math.sin(t * 2.4))
    elif k == 'tilt':         # and off it goes
        w = min(max((dt - .55) / 2.1, 0), 1); w = w * w * (1.6 - .6 * w); x = -9.1 + 15.5 * w; y = 3.5 - 4.9 * ease(w * 4); fall = ease((dt - .5) / .35); z = (.78 + HUB) * (1 - fall) + (R + .12 + .35 * abs(math.sin(x * 1.1)) * (1 - w)) * fall; tw = 6 * math.sin(t * 40) * (dt < .55)
        ON(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(tw), 4, 'X'), 90 + math.degrees((x + 9.1) / R), [(0, 'worry'), (.45, 'scream')]); TR(None, [(0, 'neutral', *R0, (-28, 0, 0)), (1.2, 'shock', *R0, (0, 0, 0)), (1.9, 'dead', *R0, (26, 0, 0))], [(0, 'smug', *R0, (-28, 0, 0)), (1.4, 'shock', 'cheeks', 'cheeks', (0, 0, 0)), (2.1, 'worry', *R0, (26, 0, 0))], '', 'DALE')
        dx = x - 4.6
        if dt > .95: m['DOG'] = dog(S, Matrix.Translation((x - 3.6, -2.0, .06 + .3 * abs(math.sin(t * 13)))) @ rz(180) @ Matrix.Scale(1.4, 4), bark=max(0, math.sin(t * 19)), wag=math.sin(t * 25))
        cx = min(max(x - 1.25, -8.6), 4.6); cam = ((cx - .5, -9.0, 3.2), (cx, 1, 3.3), 34, 5 * (u - .5)); shake = .07 * math.sin(t * 52) * (.4 < dt)
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.7, 'sly', 'wide', None, (4, 0, -4)), pos=(4.0, .8)); cam = (mix((2.4, -5.2, 3.0), (5.2, -4.6, 3.7), ease(u)), (4.8, 1.4, 3.2), 42)
    else:                     # it comes back: runs straight into the first frame
        w = ease((dt - le + .1) / .5); s_ = 3.6; px, py = LX + DX * s_, LY + DY * s_; q = -5.2 + 4.6 * ease((dt - le + .1) / 1.4)
        MX((0, 'grin', 'tocam', None, (0, 0, -4)), (le + .15, 'neutral', 'down', None, (0, 0, 0)), (le + .5, 'worry', 'ear', None, (0, 0, 6)), (le + .95, 'scream', 'wide', None, (0, -4, 0)), pos=(px, py), yaw=0); H = Matrix.Translation((LX + DX * q, LY + DY * q, R + .12)) @ rz(PHI); ON(H, math.degrees(q / R) + 40, [(0, 'scream')])
        cam = ((px + DX * 2.6 + DY * 5.6, py + DY * 2.6 - DX * 5.6, 2.2 + .7 * (1 - w)), (px - DX * 1.55 * w, py - DY * 1.55 * w, 3.05), 39, 0); o.update(amb=1 - .28 * w); shake = .05 * math.sin(t * 47) * w
        if w > .3: m.pop('MAX', 0)
    loc, tgt, lens, roll = (*cam, 0) if len(cam) == 3 else cam; hh = lambda s, f=1: .022 * (math.sin(t * 1.9 * f + s) + .6 * math.sin(t * 3.1 * f + 2 * s)); loc = np.array(loc) + [hh(1), hh(2), hh(3)]; tgt = np.array(tgt) + [hh(4) + shake, 0, hh(5) + shake * .7]
    S.camera(tuple(loc), tuple(tgt), lens, 1080, 1920, 1, roll + 12 * hh(6)); o['focus'] = float(np.linalg.norm(loc - tgt)) * .95; hud['heads'] = {n: S.project(p) for n, p in m.items()}
    if spin:
        c = S.project(spin[0]); hud['spin'] = [c[0], c[1], S.f * (R + .35) / max(c[2], .5), spin[1]]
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
