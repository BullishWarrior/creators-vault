"""Episode 9 renderer, the Drunkard's Cloak. python show9.py <timing> <out> <worker> <n> [fps] | <out> at t1,t2 | <out> dance <worker> <n>"""
from acting import *
from barrel import *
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
def rx(a): return Matrix.Rotation(math.radians(a), 4, 'X')
def TT(*p): return Matrix.Translation(p)
PL = (-9.1, 3.3, .78)                                  # the plinth
POKE = lambda w=0, up=0: ((.24, -.03, -.17), (.50, -.10, -.13 + up + w), 'open')      # a hand out of the hole
R_ROLL = .76
EX['scream2'] = dict(open=1.45, br=1.0, ang=-1.0, gap=.17, sweat=1, look=0); EX['dizzy'] = dict(open=.55, br=.7, ang=-.6, smile=.03, look=0)
def hand_at(name, r, s, w, off=(0, -.16, .06)):
    C = CAST[name]; sh = C['body'][0]; ar = C['arm']; sz = -.43 - 1.1 * (ar - .12); return r['M'] @ Matrix.Translation((s * (sh - ar * .8 + w[0]) + off[0], .02 + w[1] + off[1], sz + w[2] + off[2]))
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; u = (t - a) / (b - a); dt = t - a; m = {}; hud = dict(shot=k, u=u); shake = 0; le = LE.get(k, 0)
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[]); sc = dict(BIGRON=0, PRIYA=0, DALE=0); hx, hy = SPOTS['MAX']
    if t >= SH['a1'][0]: sc.update(PRIYA=1)
    if t >= SH['a2'][0]: sc.update(PRIYA=2, BIGRON=1)
    if t >= SH['a3'][0] + .3: sc.update(BIGRON=3)
    lit = ('DALE',) if t >= SH['scores'][0] + .55 else (); hud['score'] = sc; tease = k in ('tease', 'tease2', 'tease3'); jailed = t >= SH['plug'][0] or tease; loose = k in ('back', 'tilt', 'mummy')
    def RON_(keys): low = lambda p: (mix(p[0], (p[0][0], p[0][1], p[0][2] * 1.3), 1), (p[1][0], p[1][1] - .16, p[1][2] - .40 * (p[1][2] < -.5)), p[2]); _, L, R_, _ = pose_at(keys, dt); return dict(base=tallron(t), stretch=KR, arms=(low(L), low(R_)))
    def A(n, keys, meta=None, **q):
        if n == 'BIGRON': q.update(RON_(keys))
        return actor(S, t, dt, n, keys, meta=m if meta is None else meta, **q)
    def TR(D=None, B=None, P=None, show='DALE BIGRON PRIYA', skip=''):
        for n, K in (('DALE', D or [(0, 'happy', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])):
            if n not in skip and not (n == 'DALE' and jailed): A(n, K, m if n in show else {})
    def MX(*keys, pos=None, yaw=0, meta=None, **q):
        return actor(S, t, dt, 'MAX', [(c[0], c[1], c[2], c[3] if len(c) > 3 and c[3] else 'mic', c[4] if len(c) > 4 else N0) for c in keys], pos, yaw, m if meta is None else meta, **q)
    def dance(*keys):
        d, L, R_, h = bend.pose8(bt(t) - math.ceil(bt(SH['tie'][0]) - .3)); actor(S, t, dt, 'MAX', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], (-6.55, -5.0), -4, m, arms=(L, R_), hd=h, dance=d)
    def BD(base, ex, head=(0, 0, 0), show=False, legs=None, arms=None, dizzy=False):
        """Dale in the barrel. legs = ((dx, dy, lift), (dx, dy, lift))"""
        w = .05 * math.sin(t * 9); L_, R_ = arms or (POKE(w), POKE(-w)); r = actor(S, t, dt, 'DALE', [(q[0], q[1], 'rest', 'rest', N0) for q in ex], base=base, arms=(L_, R_), hd=head, meta=m if show else {}, dance=dict(steps=legs or ((-.05, 0, 0), (.05, 0, 0)))); barrel(S, base)
        if dizzy: stars(S, r['H'], t)
        return r
    def STAND(x, y, z=0, a=0, tilt=0): p = pulse(t) * BOP[0]; return TT(x, y, z + 3.05 + .07 * (1 - p) * BOP[0]) @ rz(a) @ TT(0, 0, -2.6) @ ry(tilt + 3 * math.cos(math.pi * t / BEAT) * BOP[0]) @ TT(0, 0, 2.6)
    def bophead(): return (0, 12 * pulse(t) * BOP[0], 6 * math.cos(math.pi * t / BEAT) * BOP[0])
    def ROLL(x, y, spin, yaw=0, z=0): return TT(x, y, R_ROLL + z) @ rz(yaw) @ rx(spin) @ ry(90) @ TT(0, 0, -ZC)      # lying down, head to the right
    def KICK(w=17): return ((-.12, -.35 * math.sin(t * w), .18 + .16 * math.sin(t * w + 1)), (.12, .35 * math.sin(t * w), .18 - .16 * math.sin(t * w + 1)))
    def DOG(x, y, z, a=0, s_=1.4, bark=0): return dog(S, TT(x, y, z) @ rz(a) @ Matrix.Scale(s_, 4), bark=bark, wag=math.sin(t * 25))
    BOP[0] = 0 if k in ('snap', 'pops', 'tilt') or tease or (k == 'joints' and t > SY.FZT) else 1
    dynamic(S, t, sc, lit)
    if not jailed and k not in ('dale1', 'a3_ron', 'loser2'): barrel(S, TT(PL[0], PL[1], PL[2] - ZB))
    if k in ('plug', 'tie', 'fact'): o['lights'] = [((PL[0] + .8, 0, 6.2), '#ffe2b0', 2.6, .75)]
    if tease:                                           # already out of control
        y = 1.5 - 2.6 * t; z = .16 * abs(math.sin(t * 9)); w = ease(dt / .4) if k == 'tease3' else 0
        BD(ROLL(-.75, y, 500 * t, -14 + 8 * math.sin(t * 3), z), [(0, 'scream2')], (0, -6, 0), show=k == 'tease2', legs=KICK()); TR(None, [(0, 'dead', *R0, (0, 8, 0))], [(0, 'wow', 'cheeks', 'cheeks', (0, 6, 4))], show=''); MX((0, 'shock', 'up', None, (10, 8, 0)), pos=(-3.4, .6), meta={})
        o['lights'] = [((.6, y - 2.6, 4.4), '#ffe2b0', 2.2, .6)]; cam = ((.9 + .5 * math.sin(t * 2), y - 5.4 + 1.5 * w, 2.5 - .5 * w), (.15, y, 1.25), 34, 5 * math.sin(t * 3)); shake = .05 * math.sin(t * 43)
    elif k == 'intro':
        MX((0, 'grin', 'up'), (.5, 'wow', 'wide', None, (0, -4, 3)), (1.4, 'talk', 'low', None, (4, 0, 5)), (le - 1.5, 'sly', 'side', None, (-14, 0, -4)), (le - .85, 'wow', 'wide', None, (-6, -5, 4))); TR(show=''); w = ease((dt - le + 1.3) / .45)
        C1 = (mix((-1.0, -9.5, 6.2), (hx + .9, -4.0, 3.55), ease(dt / 1.5)), mix((CX + 1.5, 8, 5.0), (hx + .15, .4, 3.4), ease(dt / 1.5))); C2 = ((-7.0, -7.0, 3.2), (-8.9, 2.5, 3.0)); cam = (mix(C1[0], C2[0], w), mix(C1[1], C2[1], w), 33 + 11 * ease(dt / 1.5) - 8 * w)
        if w > .5: m.pop('MAX', 0); hud['label'] = ('THE CLOAK', (PL[0], PL[1] - .3, 3.15))
    elif k in ('dale1', 'a3_ron', 'loser2'):
        n = 'BIGRON' if k == 'a3_ron' else 'DALE'; x, y = SPOTS[n]
        K = dict(dale1=[(0, 'neutral', *R0, (-14, 0, 0)), (.25, 'wow', 'chest', 'chest', (-6, -4, 5)), (.8, 'proud', 'chin', 'hip', (0, -8, -5)), (le + .1, 'happy', 'chin', 'hip', (0, -4, 5))],
                 a3_ron=[(0, 'shock', *R0, (0, 0, 0)), (.3, 'neutral', 'shrug', 'shrug', (0, 4, 4)), (le + .05, 'dead', *R0, (0, 0, 0)), (le + .5, 'sly', *R0, (0, 0, 0))],
                 loser2=[(0, 'shock', 'chest', 'chest', (0, 0, 0)), (.4, 'worry', 'shrug', 'shrug', (0, -4, 5)), (le + .1, 'sad', 'cheeks', 'cheeks', (0, 4, -4))])[k]
        ot = dict(DALE='happy', BIGRON='grump', PRIYA='smug'); [A(q, K if q == n else [(0, ot[q], *R0, (12 if q == 'PRIYA' else -14, 0, 0))], m if q == n else {}) for q in ('DALE', 'BIGRON', 'PRIYA')]
        s = 1 if k == 'dale1' else -1; dz = .45 * (n == 'BIGRON') + .1; cam = (mix((x + s * 1.35, -2.1, 3.8 + dz), (x - s * .5, -1.2, 3.45 + dz), ease(u)), (x, y, 3.42 + dz), 42 - 3 * (n == 'BIGRON'), s * 4 * (1 - 2 * u))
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
        TR([(0, 'happy', *R0, N0), (.5, 'shock', *R0, (0, 6, 0))], [(0, 'grump', *R0, (0, 0, 0)), (.55, 'sly', *R0, (-14, 0, 0))], [(0, 'smug', *R0, (0, -5, 0)), (.5, 'grin', *R0, (-18, 0, 0))]); w = ease((dt - .1) / .6); cam = (mix((3.4, -2.6, 2.5), (-2.0, -2.4, 3.1), w), mix((2.2, 3, 2.6), (-2.35, 3, 3.3), w), 33)
    elif k == 'loser':
        x, y = SPOTS['DALE']; TR([(0, 'worry', *R0, N0), (.9, 'sad', 'chin', 'rest', (0, 0, 5)), (le - .7, 'shock', 'cheeks', 'cheeks', (0, -4, 0))], [(0, 'sly', *R0, (-18, 0, 0))], [(0, 'smug', *R0, (-18, 0, 0))], 'DALE'); cam = (mix((x - 1.7, -3.6, 3.8), (x - .1, -1.4, 3.6), ease(u)), (x, y, 3.5), 37, -6 * ease(u)); o.update(amb=.8); o['lights'] = [((x - .3, .8, 6.2), '#ffe2a8', 2.2, .8)]
    elif k in ('plug', 'tie', 'fact'):
        BD(STAND(*PL), dict(plug=[(0, 'worry'), (1.8, 'dead')], tie=[(0, 'neutral'), (1.0, 'shock'), (2.2, 'wow')], fact=[(0, 'worry'), (1.5, 'sad'), (3.0, 'shock')])[k], bophead(), arms=(POKE(.2 * math.sin(t * 15)), POKE(-.2 * math.sin(t * 15))) if k == 'tie' and dt > 1.6 else None)
        if k == 'plug': MX((0, 'wow', 'up', None, (0, -4, -4)), (.6, 'talk', 'chest', None, (6, 0, 5)), (le * .62, 'grin', 'tocam', None, (-4, 0, -4)), (le - .1, 'sly', 'wide', None, (0, -4, 5)), pos=(-6.0, -2.9)); w = out(dt / .4); cam = (mix(mix((-9.4, -11.6, 3.0), (-9.0, -10.8, 3.3), w), (-8.0, -10.2, 3.4), ease(u)), (-8.1, 0, 3.55), 47, -4 * (1 - w))
        else:
            dance(*dict(tie=[(0, 'grin'), (.5, 'talk'), (1.8, 'sly')], fact=[(0, 'talk'), (1.6, 'proud'), (2.4, 'sly')])[k]); C = dict(tie=((-9.2, -13.2, 2.9), (-8.2, -12.5, 3.3)), fact=((-6.6, -12.7, 2.5), (-7.6, -12.1, 3.1)))[k]; cam = (mix(*C, ease(u)), (-7.4, 0, 3.1), 49)
    elif k == 'back':                                    # Ron, fashion critic
        x0, y0 = -5.2, -.9; BD(STAND(x0, y0), [(0, 'worry'), (.8, 'happy'), (1.3, 'dead')], (-22 + bophead()[0], bophead()[1], 0), show=False); K = [(0, 'grump', 'rest', 'rest', (16, 8, 0)), (.3, 'proud', 'rest', 'rest', (18, 6, 4)), (le + .1, 'dead', 'rest', 'rest', (0, 0, 0))]; _, L_, R_, _ = pose_at(K, dt)
        actor(S, t, dt, 'BIGRON', K, base=TT(-7.35, -.6, 3.05 * KR + .1 * (1 - pulse(t))) @ rz(14), stretch=KR, arms=(POSE['hip'], POSE['rest']), meta=m); cam = (mix((-5.3, -7.4, 3.6), (-6.0, -6.2, 3.7), ease(u)), (-6.3, -.8, 3.35), 38, 5 * (1 - 2 * u))
    elif k == 'joints':                                  # one small step
        x = -4.3 + .32 * dt * (t < SY.FZT) + .32 * (SY.FZT - a) * (t >= SY.FZT); fz = t >= SY.FZT; w = math.sin(math.pi * t / BEAT) * (not fz); BD(STAND(x, -3.2, 0, 12, 7 * w), [(0, 'worry'), (1.4, 'proud')], (0, 4, -6 * w), show=True, legs=((-.03, -.12 * w, max(0, .20 * w)), (.03, .12 * w, max(0, -.20 * w))))
        MX((0, 'grin', 'up', None, (10, -4, -6)), (.9, 'talk', 'chest', None, (8, 0, 5)), (1.7, 'sly', 'tocam', None, (0, 0, 0)), pos=(-6.1, -1.9)); cam = (mix((-5.6, -9.8, 3.4), (-4.6, -9.2, 3.2), ease(u)), (-4.8, -2.6, 2.95), 38, 3 * u)
    elif k == 'snap':                                    # the dog was always going to be there
        TR_, TF = .55, .32; q = min(max((dt - TR_) / TF, 0), 1); g = max(dt - TR_ - TF, 0); X0 = -2.4; x = X0 + 1.5 * min(dt, TR_) / TR_; w = math.sin(dt * 15)
        if q < 1:
            al = 90 * q * q; B = TT(x + 1.9 * q, -3.6, 0) @ TT(0, 0, (1 - q) * (3.05 + ZC) + q * R_ROLL + .9 * math.sin(math.pi * q)) @ ry(al + 6 * w * (q == 0)) @ TT(0, 0, -ZC); lg = ((-.03, -.15 * w, max(0, .22 * w)), (.03, .15 * w, max(0, -.22 * w))) if q == 0 else KICK()
        else: B = ROLL(x + 1.9 + .2 * g, -3.6 + 2.6 * g * g, -520 * g * min(g * 2.4, 1), 0, .30 * abs(math.sin(g * 9)) * math.exp(-g * 4)); lg = KICK()
        r = BD(B, [(0, 'proud'), (TR_ - .02, 'shock'), (TR_ + .2, 'scream2')], (0, 4 if q == 0 else -4, 0), show=q == 0, legs=lg); m['DOG'] = DOG(.35, -3.6, 0, 0, 1.4, max(0, math.sin(dt * 30)) * (dt > TR_ - .15) * (dt < 1.2)); m.pop('DALE', 0) if q else None
        cam = (mix((-1.6, -10.4, 2.9), (.6, -10.0, 2.6), ease((dt - .3) / .6)), mix((-1.0, -3.6, 2.3), (.7, -3.2, 1.6), ease((dt - .3) / .6)), 36, 0); shake = .16 * math.sin(t * 60) * math.exp(-g * 9) * (g > 0)
    elif k == 'pops':
        y = -1.0 - 2.3 * dt; z = .14 * abs(math.sin(t * 8)); BD(ROLL(-.9, y, 430 * dt - 60, 16 + 8 * math.sin(t * 3), z), [(0, 'scream2'), (.7, 'shock')], (0, -4, 0), show=False, legs=KICK()); o['lights'] = [((.6, y - 2.6, 4.4), '#ffe2b0', 2.2, .6)]
        cam = ((1.2 - 1.1 * u, y - 4.7, 2.3), (.05, y, 1.2), 34, 6 * math.sin(t * 2.6)); shake = .05 * math.sin(t * 43)
    elif k == 'tilt':                                    # three pins, one ball
        HIT = .42; e = dt - HIT; y = -6.6 + 5.6 * dt / HIT if e < 0 else -1.0 + 1.6 * out(e / .7); BD(ROLL(-.3, y, -620 * dt * (e < 0) - (260 + 200 * out(max(e, 0) / .7)) * (e >= 0), 0, .1 * abs(math.sin(t * 10))), [(0, 'scream2')], (0, -4, 0), legs=KICK())
        for n, x, y0, vx, vz, sp in (('PRIYA', 1.25, -.1, 3.6, 7.5, 250), ('MAX', -1.35, -.1, -3.6, 7.2, -270), ('BIGRON', 0, -.7, .5, 8.8, 330)):
            f = max(e - .04 * (n != 'BIGRON'), 0); h = 3.05 * (KR if n == 'BIGRON' else 1); B = TT(x + vx * f, y0 + 1.2 * f, h - 1.3 + vz * f - 7.5 * f * f) @ ry(sp * f) @ TT(0, 0, 1.3); fl = (((.40, -.05, .10 + .1 * math.sin(t * 30)), (.80, -.10, .34 + .2 * math.sin(t * 30)), 'open'),) * 2 if f > 0 else ((POSE['cheeks'],) * 2 if n == 'PRIYA' else (POSE['up'], POSE['up']) if n == 'MAX' else (POSE['rest'],) * 2)
            actor(S, t, dt, n, [(0, 'dead' if n == 'BIGRON' else 'shock', 'rest', 'rest', N0), (.15, 'scream2', 'rest', 'rest', N0)], base=B, arms=fl, hd=(0, 14 * (e < 0), 0), meta={}, **(dict(stretch=KR) if n == 'BIGRON' else {}))
        cam = (mix((.2, -11.6, 3.4), (.1, -9.6, 3.6), ease(dt / .5)), (0, 0, 2.5 + .9 * out(max(e, 0) / .5)), 43, 3 * math.sin(t * 4)); shake = .22 * math.sin(t * 60) * math.exp(-max(e, 0) * 6) * (e > 0)
    elif k == 'mummy':                                   # a pile of people
        br = .03 * math.sin(t * 5); limp = (((.20, -.25, -.30), (.16, -.62, -.42), 'relax'),) * 2
        for n, x, z, sd in (('BIGRON', -1.75, .58, -1), ('PRIYA', 1.7, 1.42 + br, 1), ('MAX', -1.6, 2.05 + 1.5 * br, -1)):
            hd = (0, 0, -sd * 32) if n == 'PRIYA' else (0, 0, -sd * 20); r = actor(S, t, dt, n, [(0, 'dead', 'rest', 'rest', N0), (.5, 'grump' if n == 'PRIYA' else 'dizzy', 'rest', 'rest', N0)], base=TT(x, -1.6 + .15 * (n == 'MAX'), z) @ ry(90 * sd), arms=limp, hd=hd, meta=m if n == 'PRIYA' else {}); stars(S, r['M'], t + z, .95, .5) if n != 'PRIYA' else None
        cam = (mix((1.0, -7.4, 2.8), (.4, -6.6, 2.5), ease(u)), (mix((-.1,), (.32,), ease(u))[0], -1.6, 1.75), 36, 4 * (1 - 2 * u))
    elif k == 'after2':
        sw = 9 * math.sin(t * 3.4); BD(STAND(-.4, -2.6, 0, 0, sw), [(0, 'dizzy'), (.3, 'wow'), (le + .1, 'happy'), (le + .7, 'dizzy')], (10 * math.sin(t * 3), 0, 14 * math.sin(t * 2.6)), show=True, dizzy=True); cam = (mix((.7, -7.4, 3.6), (-.2, -6.5, 3.4), ease(u)), (-.4, -2.6, 3.15), 38, -5 * (1 - 2 * u))
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.7, 'sly', 'wide', None, (4, 0, -4)), pos=(2.7, -.8)); cam = (mix((3.4, -8.4, 3.2), (4.6, -7.8, 3.8), ease(u)), (4.8, 1.0, 3.7), 36)
    else:
        MX((0, 'grin', 'tocam', None, (0, 0, -4)), (.9, 'sly', 'side', None, (6, 0, 5)), (le, 'grin', 'wide', None, (0, -4, -4)), pos=(-.5, -1.6)); TR(None, [(0, 'grump', *R0, N0)], [(0, 'grump', *R0, N0)], ''); BD(STAND(1.55, -1.9), [(0, 'happy'), (1.0, 'proud'), (le, 'wow')], bophead(), show=True); m['DOG'] = DOG(.9, -3.9, 0, 0, 1.3, max(0, math.sin(t * 19)))
        w = ease(dt / 1.4); cam = (mix((.9, -9.6, 3.2), (.5, -10.4, 3.7), w), mix((.6, 0, 3.0), (.6, 2, 3.5), w), 40)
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
