"""LOCKED IN studio: stage, curved wall, sign, podiums, lighting rig, audience, TV camera, and the Brazen Bull. Floor is z=0; +Y is upstage."""
from cast import *
CX, CY, RW = -3.2, -3.0, 13.5
SPOTS = dict(DALE=(-2.45, 3.1), BIGRON=(0.0, 3.35), PRIYA=(2.45, 3.1), MAX=(-5.0, .4)); COL = dict(MAX='#8d4fae', BIGRON='#cf4a38', DALE='#2f9c92', PRIYA='#eeb02e')
BULL = Matrix.Translation((-10.0, 3.6, .75)) @ Matrix.Rotation(math.radians(-24), 4, 'Z')
def T(x, y, z, rz=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z')
def quad(x0, x1, z0, z1): return np.array([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], np.float32), np.array([[0, 1, 2, 3]])
def tubes(segs, r, n=8):
    V, F = [], []
    for a, b in segs:
        a, b = np.array(a, float), np.array(b, float); d = unit(b - a); u = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); w = np.cross(d, u); k = len(V)
        for p in (a, b): V += [p + r * (math.cos(t) * u + math.sin(t) * w) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        F += [(k + i, k + n + i, k + n + (i + 1) % n, k + (i + 1) % n) for i in range(n)]
    return np.array(V, np.float32), np.array(F)
def instance(S, me_key, vf, M, col, **k): return S.add(vf, M, col, key=me_key, **k)

def wall_art(kind):
    w = 1.66; A = Art(-w, w, 0, 10.5, '#2c5557', 150); I = lambda *p, lw=.045: (A.path(p, False), A.col(None), A.c.set_line_width(lw), A.c.stroke())
    A.fill([(-w, 0), (w, 0), (w, 1.5), (-w, 1.5)], '#5d2a2c', .04, False)                                            # skirting
    for x in (-1.05, 0, 1.05): A.fill([(x - .42, .28), (x + .42, .28), (x + .42, 1.22), (x - .42, 1.22)], '#74373a', .03, False)
    A.fill([(-w, 1.5), (w, 1.5), (w, 1.72), (-w, 1.72)], '#d79b2f', .035, False)
    if kind == 0:                                                                                                    # arched alcove with drape
        arch = [(-1.12, 2.15), (-1.12, 6.4)] + [(-1.12 * math.cos(t), 6.4 + 1.12 * math.sin(t)) for t in np.linspace(0, math.pi, 20)] + [(1.12, 6.4), (1.12, 2.15)]
        A.fill([(x * 1.17, z + .13 * (z > 3) - .12 * (z < 3)) for x, z in arch], '#d79b2f', .04, False); A.fill(arch, '#8f2f33', .04, False)
        A.c.save(); A.path(arch); A.c.clip()
        for i, x in enumerate(np.linspace(-1.1, 1.1, 10)): A.ink([(x, 7.6), (x + .05 * (-1) ** i, 4.6), (x, 2.15)], .075, .5, 1, '#6d2028'); A.ink([(x + .11, 7.5), (x + .13, 4.4), (x + .11, 2.15)], .035, .3, 1, '#b4474a')
        A.c.restore()
    else:                                                                                                            # panel with keyhole
        A.fill([(-1.2, 2.15), (1.2, 2.15), (1.2, 7.6), (-1.2, 7.6)], '#396a6a', .04, False); A.fill([(-1.0, 2.35), (1.0, 2.35), (1.0, 7.4), (-1.0, 7.4)], '#2c5557', .03, False)
        for z in np.arange(2.9, 7.3, .62):
            for x in (-.66, 0, .66): A.fill([(x, z + .27), (x + .29, z), (x, z - .27), (x - .29, z)], '#396a6a', .022, False)
        A.fill([(-.34, 3.7), (.34, 3.7), (.19, 4.85), (-.19, 4.85)], '#e9dcae', .045, False); A.dot(0, 5.1, .43, '#e9dcae', line=.045); A.fill([(-.17, 4.7), (.17, 4.7), (.18, 5.0), (-.18, 5.0)], '#e9dcae', 0, False)
    A.fill([(-w, 8.1), (w, 8.1), (w, 8.55), (-w, 8.55)], '#d79b2f', .04, False); A.fill([(-w, 8.55), (w, 8.55), (w, 10.5), (-w, 10.5)], '#1f3f43', .04, False)
    for x in np.linspace(-w + .2, w - .2, 6): A.dot(x, 8.32, .12, '#fff2bd', line=.03)
    for s in (-1, 1): A.fill([(s * w, 1.72), (s * (w - .20), 1.72), (s * (w - .20), 8.1), (s * w, 8.1)], '#e9dcae', .035, False); [A.dot(s * (w - .10), z, .062, '#ffd35c', line=.022) for z in np.arange(2.0, 8, .42)]
    return A
def sign_art(ph):
    A = Art(-5.2, 5.2, -1.75, 1.75, '#d79b2f', 170); P = lambda k: [(-5.2 + k, -1.75 + k), (5.2 - k, -1.75 + k), (5.2 - k, 1.75 - k), (-5.2 + k, 1.75 - k)]
    A.fill(P(.04), '#d79b2f', .06, False); A.fill(P(.46), '#7c2529', .05, False); A.fill(P(.60), '#93302f', .025, False); i = 0
    for x in np.linspace(-4.95, 4.95, 27):
        for z in (-1.51, 1.51): i += 1; A.dot(x, z, .13, '#fff3c4' if (i // 2 + ph) % 2 else '#e8b23f', line=.03)
    for z in np.linspace(-1.1, 1.1, 6):
        for x in (-4.95, 4.95): i += 1; A.dot(x, z, .13, '#fff3c4' if (i // 2 + ph) % 2 else '#e8b23f', line=.03)
    for t, x in (('L', -4.18), ('CKED', -.42), ('IN', 3.62)): A.text(x + .07, -.09, t, 1.62, '#2a1216', 'Inter Black', line=.12); A.text(x, 0, t, 1.62, '#f7ecc8', 'Inter Black', line=.07)
    A.c.new_path(); A.c.arc(-3.02, .30, .40, 0, math.pi); A.col(None); A.c.set_line_width(.34); A.c.stroke(); A.c.new_path(); A.c.arc(-3.02, .30, .40, 0, math.pi); A.col('#cfd3c4'); A.c.set_line_width(.21); A.c.stroke()
    A.fill([(-3.62, -.76), (-2.42, -.76), (-2.42, .34), (-3.62, .34)], '#f2b92a', .07, False); A.dot(-3.02, -.12, .17); A.fill([(-3.09, -.18), (-2.95, -.18), (-2.90, -.52), (-3.14, -.52)], None, 0, False); return A
def podium_art(n, score, lit):
    A = Art(-.95, .95, 0, 1.75, COL[n], 330); q = lambda k: [(-.95 + k, .0 + k), (.95 - k, k), (.95 - k, 1.75 - k), (-.95 + k, 1.75 - k)]
    A.fill(q(.05), COL[n], .03, False); A.fill(q(.12), '#f1e7c6', .022, False); A.fill([(-.66, .60), (.66, .60), (.66, 1.36), (-.66, 1.36)], '#231a22' if not lit else '#5c1f22', .03, False)
    A.text(0, .98, str(score), .72, '#ffd35c' if not lit else '#ff7a55', 'Inter Black'); A.text(0, .34, {'BIGRON': 'BIG RON'}.get(n, n), .27, '#231a22', 'Inter Black')
    for x in np.linspace(-.78, .78, 9): A.dot(x, 1.52, .042, '#ffd35c' if not lit else '#ff7a55', line=.014)
    return A
def floor_col(p, n):
    x, y = p[:, 0] + 0, p[:, 1]; r = np.hypot(x - CX, y - 1.6); c = np.broadcast_to(rgb('#b98d5c'), (len(p), 3)).copy(); a = np.arctan2(y - 1.6, x - CX)
    u = x / .82; c *= (.92 + .10 * (np.floor(u) * .618 % 1))[:, None]; px = np.maximum(.012, 0); c[np.abs(u % 1 - .5) > .485] = INK; c[np.abs((y / 4.4 + np.floor(u) * .37) % 1 - .5) > .4965] = INK
    for r0, r1, h1, h2 in ((0, 1.7, '#8f2f33', '#8f2f33'), (1.7, 2.0, '#e2a42c', '#e2a42c'), (6.2, 7.3, '#efe3bd', '#2f5f60'), (7.3, 7.6, '#e2a42c', '#e2a42c')):
        k = (r >= r0) & (r < r1); ch = (np.floor(a / math.pi * 26) % 2 == 0); c[k & ch] = rgb(h1); c[k & ~ch] = rgb(h2)
    for r0 in (1.7, 2.0, 6.2, 7.3, 7.6): c[np.abs(r - r0) < .022] = INK
    return c * (1.10 - .30 * np.clip((r - 4) / 9, 0, 1))[:, None]

def bull_sdf(g):
    f = smin(ell(g, (0, 0, 2.55), (2.0, 1.05, 1.08)), ell(g, (1.1, 0, 2.75), (1.05, 1.02, 1.15)), .3); f = smin(f, ell(g, (-1.3, 0, 2.62), (.95, .96, 1.0)), .3); f = smin(f, ell(g, (.95, 0, 3.45), (.75, .48, .48)), .45)
    f = smin(f, cap(g, (1.45, 0, 2.95), (2.40, 0, 3.22), .88, .60), .35); f = smin(f, cap(g, (2.45, 0, 3.28), (3.20, 0, 2.62), .53, .33), .16); f = smin(f, ell(g, (3.30, 0, 2.52), (.30, .37, .28)), .08)
    for s in (-1, 1):
        f = smin(f, ell(g, (2.72, s * .34, 3.32), (.24, .14, .12)), .06); f = np.minimum(f, ell(g, (2.93, s * .37, 3.10), (.12, .10, .11))); f = smax(f, -ell(g, (3.55, s * .16, 2.62), (.10, .075, .07)), .03)
        h = smin(cap(g, (2.30, s * .36, 3.60), (2.42, s * .98, 3.78), .19, .15), cap(g, (2.42, s * .98, 3.78), (2.85, s * 1.22, 4.42), .15, .025), .08); f = smin(f, h, .04); f = smin(f, ell(g, (2.12, s * .72, 3.36), (.12, .30, .13)), .05)
        fl = smin(cap(g, (1.35, s * .60, 2.3), (1.42, s * .66, 1.15), .44, .22), cap(g, (1.42, s * .66, 1.15), (1.36, s * .66, .28), .20, .17), .08); hl = smin(smin(cap(g, (-1.40, s * .58, 2.35), (-1.25, s * .66, 1.35), .52, .25), cap(g, (-1.25, s * .66, 1.35), (-1.58, s * .66, .85), .23, .18), .1), cap(g, (-1.58, s * .66, .85), (-1.48, s * .66, .28), .18, .16), .08)
        for l, x in ((fl, 1.40), (hl, -1.44)): f = smin(f, smin(l, cap(g, (x, s * .66, .10), (x, s * .66, .24), .25, .20), .04), .16)
    f = smin(f, smin(cap(g, (-2.15, 0, 3.05), (-2.55, 0, 2.5), .12, .08), cap(g, (-2.55, 0, 2.5), (-2.45, .1, 1.45), .08, .06), .05), .08); return np.maximum(smin(f, ell(g, (-2.44, .1, 1.3), (.13, .13, .30)), .06), -g.z)
HB = ((-.25, -1.05, 2.72), (.78, .65, .66))
def bull_col(heat):
    c, r2, hot = rgb('#cf9140'), rgb('#e5b565'), rgb('#ff5a1e')
    def fn(p, n):
        x, y, z = p.T; o = np.where((n[:, 2:3] > .62), r2, c).astype(np.float32); body = (z > 1.6) & (x < 1.9) & (x > -2.05)
        for sx in (-1.45, .85): o[body & (np.abs(x - sx) < .018)] = INK; a = np.arctan2(z - 2.6, y) / math.pi * 17; [o.__setitem__(body & (((x - sx - q) ** 2 + ((a % 1 - .5) * .19) ** 2) < .0016), INK) for q in (-.10, .10)]
        for zb in (2.12,): o[body & (np.abs(z - zb) < .014) & (np.abs(x + .25) > .95)] = INK
        e = np.hypot(x - 2.97, z - 3.12); k = (np.abs(y) > .40) & (e < .12) & (np.abs(y) < .52); o[k] = rgb('#f7efd2'); o[k & (e < .055)] = INK
        k = (np.abs(y) > .30) & (np.abs(z - 3.27 - .55 * (x - 2.97)) < .045) & (np.abs(x - 2.95) < .22); o[k] = INK
        k = (z > 3.55) & (np.abs(y) > .55); o[k] = rgb('#efe3bd')
        if heat: w = np.clip(1.25 - (z - .9) / 2.2, 0, 1)[:, None] * heat * ((z > 1.0) | True)[:, None]; b = o.sum(1) > .5; o[b] = (o * (1 - .72 * w) + hot * .72 * w)[b]
        return o
    return fn
BC = {}
def bull(S, door=0.0, heat=0.0, M=BULL, shake=0.0):
    """door: 0 closed .. 1 open"""
    M = M @ Matrix.Translation((shake, 0, 0)); G0 = lambda: G((-2.9, -1.6, -.05), (3.8, 1.6, 4.6), .036)
    def bm(): g = G0(); f = bull_sdf(g); f = smax(f, -smax(ell(g, (-.1, 0, 2.6), (1.72, .93, .92)), -9 + 0 * g.x, .01), .02); return mesh(g, smax(f, -box(g, *HB, .10), .02))
    def dm(): g = G((-1.2, -1.6, 1.9), (.75, -.4, 3.55), .022); f = ell(g, (0, 0, 2.55), (2.0, 1.05, 1.08)); return mesh(g, smax(smax(f - .055, -(f + .035), .02), box(g, HB[0], tuple(v - .035 for v in HB[1]), .10), .02))
    h = round(heat, 1); BC.setdefault(h, bull_col(h)); S.anchor = tuple(M @ Vector((0, 0, 2.5))); S.add(bm, M, BC[h], key=('bull',), hatch=1.0)
    H = M @ Matrix.Translation((-1.03, -.98, 0)) @ Matrix.Rotation(math.radians(-118 * door), 4, 'Z') @ Matrix.Translation((1.03, .98, 0)); q = len(S.parts); S.add(dm, H, BC[h], key=('door',))
    def lock(): g = G((.30, -1.45, 2.35), (.80, -.85, 3.0), .016); f = box(g, (.50, -1.15, 2.60), (.16, .09, .15), .04); r = np.sqrt((g.x - .50) ** 2 + (g.z - 2.76) ** 2); return mesh(g, np.minimum(f, np.sqrt((r - .10) ** 2 + (g.y + 1.15) ** 2) - .032))
    if door < .02: S.add(lock, M, flat('#d9d3bc'), key=('padlock',))
    S.add(lambda: tubes([((-1.03, -1.0, 2.25), (-1.03, -1.0, 2.55)), ((-1.03, -1.0, 2.9), (-1.03, -1.0, 3.2))], .06), M, flat('#7a5426'), key=('hinge',)); S.anchor = (0, 0, 0)

def fire(S, t, power=1.0, M=BULL):
    if power < .05: return
    fr = int(t * 9) % 6; S.anchor = tuple(M @ Vector((0, 0, .5)))
    for li, (col, sc, dy) in enumerate((('#f0672a', 1.0, 0), ('#ffc23a', .62, -.14), ('#fff0b0', .30, -.26))):
        def fm(li=li, sc=sc):
            g = G((-1.6, -.55, 0), (1.6, .55, 1.9), .042); r = np.random.default_rng(fr * 7 + 1); f = None
            for i in range(7): x = -1.05 + .35 * i; h = (r.uniform(.75, 1.45)) * sc + .12; lean = r.uniform(-.16, .16); q = smin(ell(g, (x, 0, .16), (.24 * sc + .05, .24, .22)), cap(g, (x, 0, .18), (x + lean, 0, h), .17 * sc + .04, .012), .08); f = q if f is None else smin(f, q, .05)
            return mesh(g, f)
        S.add(fm, M @ Matrix.Translation((0, dy, .0)) @ Matrix.Diagonal((1, .6, max(power, .15), 1)), flat(col), key=('fire', fr, li), hatch=0, glow=1.0, line=1 if li == 0 else 0)
    S.add(lambda: tubes([((-1.3, -.35, .10), (1.2, -.15, .16)), ((-1.1, .1, .10), (1.3, -.45, .12)), ((-.6, -.6, .14), (.5, .3, .2))], .10, 10), M, flat('#6a4128'), key=('logs',)); S.anchor = (0, 0, 0)

def puffs(S, t, src, vel, n=9, size=.34, life=1.3, col='#efe8d2', rise=.9, glow=.0, key='p'):
    gid = 900 + hash(key) % 90
    for i in range(n):
        a = (t / life + i / n) % 1; sd = np.random.default_rng(int(i + 97 * math.floor(t / life + i / n))); j = sd.uniform(-1, 1, 3); p = np.array(src) + np.array(vel) * (a ** .75) * life + j * .22 * a + np.array((0, 0, rise)) * a * a; s = size * (.25 + 1.1 * a) * (1 if a < .72 else (1 - a) / .28)
        if s > .02: S.add(lambda: mesh(G((-1.1,) * 3, (1.1,) * 3, .11), ell(G((-1.1,) * 3, (1.1,) * 3, .11), (0, 0, 0), (1, 1, 1))), Matrix.Translation(p.tolist()) @ Matrix.Scale(s, 4), flat(col), key=('ball',), hatch=.35, group=gid, glow=glow)

def crowd(S, t, excite=0):
    r = np.random.default_rng(4)
    for i in range(13):
        x = -10.4 + i * 1.18 + r.uniform(-.2, .2); y = -9.3 - .8 * (i % 2); k = i % 3; b = abs(math.sin(t * (5 + r.uniform(0, 2)) + i)) * .16 * excite
        def hd(k=k): g = G((-.95, -.6, -1.6), (.95, .6, 1.3), .05); f = smin(ell(g, (0, 0, .35), (.36, .38, .48)), ell(g, (0, 0, -1.0), (.80, .42, .72)), .25); f = smin(f, [ell(g, (0, 0, .95), (.2, .2, .2)), ell(g, (0, .0, .55), (.5, .45, .42)), ell(g, (0, 0, .70), (.40, .40, .22))][k], .06); return mesh(g, f)
        S.add(hd, T(x, y, .55 + b, 0), flat(['#3b2a3d', '#2f3547', '#46302f'][k]), key=('fan', k), hatch=.5)

def tvcam(S):
    M = T(3.8, -7.4, 0, 28); d = '#3a3f47'
    S.block((0, 0, 3.0), (.42, .85, .42), d, M); S.block((0, .05, 3.52), (.16, .5, .10), '#59606a', M); S.add(lambda: tubes([((0, .85, 3.0), (0, 1.45, 3.0))], .30, 18), M, flat('#24272d')); S.block((.62, -.35, 3.15), (.20, .05, .16), '#24272d', M)
    S.add(lambda: tubes([((0, 0, .5), (0, 0, 2.6))], .15, 12), M, flat('#8b8f8c')); S.add(lambda: tubes([((0, 0, .45), (.8 * math.cos(a), .8 * math.sin(a), .12)) for a in (.5, 2.6, 4.7)], .08), M, flat(d)); S.block((0, -.87, 3.0), (.10, .02, .10), '#e0362c', M, glow=1.0)

def build(S):
    S.block((CX, 1, -.6), (30, 30, .1), '#4a3a3c', hatch=.6)
    def disc(): n = 96; a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = [(CX + 11.6 * math.cos(t), 1.6 + 9.6 * math.sin(t), z) for z in (0, -.5) for t in a]; return v, [tuple(range(n))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)]
    S.add(disc, Matrix(), lambda p, n: np.where((p[:, 2:3] < -.03), np.where(p[:, 2:3] > -.18, rgb('#e2a42c'), rgb('#7c2529')), floor_col(p, n)).astype(np.float32), smooth=False, hatch=.75, anchor=(-3, 0, 0))
    arts = [wall_art(k).sampler() for k in (0, 1)]; dth = 2 * math.atan(1.66 / RW)
    for i in range(-7, 8): a = math.pi / 2 + i * dth; S.add(lambda: quad(-1.66, 1.66, 0, 10.5), Matrix.Translation((CX + RW * math.cos(a), CY + RW * math.sin(a), -.5)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z'), arts[abs(i) % 2], key=('wq',), hatch=.62, group=800, bend=.0, smooth=False, anchor=(CX, CY + RW, 4))
    # rig
    for y, z in ((-1.2, 9.6), (5.6, 9.9)):
        seg = []; X = np.arange(-15, 9.1, 1.2)
        for i, x in enumerate(X[:-1]): seg += [((x, y, z), (x + 1.2, y, z)), ((x, y, z + .7), (x + 1.2, y, z + .7)), ((x, y, z + .7 * (i % 2)), (x + 1.2, y, z + .7 * ((i + 1) % 2)))]
        S.add(lambda seg=seg: tubes(seg, .07, 6), Matrix(), flat('#8b8f8c'), hatch=.5)
        for i, x in enumerate(np.arange(-12.5, 7, 2.7)):
            M = Matrix.Translation((x, y - .1, z - .15)) @ Matrix.Rotation(math.radians(38 + 8 * (i % 2)), 4, 'X') @ Matrix.Rotation(math.radians(14 * ((i % 3) - 1)), 4, 'Y')
            S.add(lambda: tubes([((0, 0, 0), (0, 0, -.85))], .34, 16), M, flat('#31424a'), key=('can',)); S.add(lambda: (np.array([(.33 * math.cos(t), .33 * math.sin(t), -.86) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], np.float32), np.arange(20)[None]), M, flat('#fff0b0'), key=('lens',), hatch=0, glow=1.0)
    # sign hung in front of the wall
    M = T(CX, 8.0, 7.35); S.block((0, .22, 0), (5.2, .2, 1.75), '#7c5a1c', M); S.add(lambda: tubes([((x, 8.2, 9.0), (x, 8.2, 12)) for x in (CX - 4, CX + 4)], .05), Matrix(), flat('#31424a'))
    # bull plinth
    P = Matrix.Translation((BULL.translation.x, BULL.translation.y, 0)) @ Matrix.Rotation(math.radians(-24), 4, 'Z')
    def brick(p, n): c = np.broadcast_to(rgb('#8a5a48'), (len(p), 3)).copy(); u = np.where(np.abs(n[:, 0]) > .7, p[:, 1], p[:, 0]); r = np.floor(p[:, 2] / .25); c *= (.9 + .2 * ((r * .37 + np.floor(u / .62 + .5 * (r % 2)) * .618) % 1))[:, None]; c[(p[:, 2] % .25 < .028) | ((u / .62 + .5 * (r % 2)) % 1 < .045)] = INK; c[n[:, 2] > .7] = rgb('#6b5a54'); return c
    S.block((.3, 0, .36), (3.2, 1.65, .36), brick, P); S.block((.3, 0, .73), (3.3, 1.75, .05), '#d9c79a', P)
    S.block((.3, -1.70, .38), (.95, .04, .20), lambda p, n: np.broadcast_to(rgb('#231a22'), (len(p), 3)), P)
    for x in (-3.3, 3.9): S.add(lambda x=x: tubes([((x, -2.6, 0), (x, -2.6, 1.3))], .06, 10), P, flat('#e2a42c')); S.add(lambda x=x: mesh(G((x - .2, -2.8, 1.2), (x + .2, -2.4, 1.6), .03), ell(G((x - .2, -2.8, 1.2), (x + .2, -2.4, 1.6), .03), (x, -2.6, 1.38), (.13, .13, .13))), P, flat('#e2a42c'))
    S.add(lambda: tubes([((-3.3 + 7.2 * i / 14, -2.6, 1.25 - .45 * math.sin(math.pi * i / 14)), (-3.3 + 7.2 * (i + 1) / 14, -2.6, 1.25 - .45 * math.sin(math.pi * (i + 1) / 14))) for i in range(14)], .055), P, flat('#93302f'))
    # two mystery machines under dust sheets
    for x, y, k in ((5.7, 5.0, 0), (7.2, 2.4, 1)):
        def sheet(k=k):
            g = G((-1.4, -1.4, -.02), (1.4, 1.4, 4.2), .045); a = np.arctan2(g.y, g.x); f = [ell(g, (0, 0, 1.0), (.95, .75, 2.4)), smin(ell(g, (0, 0, 1.2), (.55, .55, 2.6)), ell(g, (0, 0, 2.4), (1.1, .4, .5)), .5)][k]; fold = .075 * np.sin(a * 11 + 1.5 * np.sin(g.z * 2)) * np.clip(1.2 - g.z / 3.2, 0, 1); return mesh(g, np.maximum(smin(f + fold, ell(g, (0, 0, 0), (1.15, 1.05, .35)) + fold, .6), -g.z))
        A = Art(-1.4, 1.4, 0, 4.2, '#d9d2b8', 160); A.text(0, 1.85, '?', 1.5, '#93302f', 'Inter Black', line=.05); S.add(sheet, T(x, y, 0, 20), A.sampler('#d9d2b8', .0), anchor=(x, y, 1))
    tvcam(S); S.freeze(); return S
SG, PD = {}, {}
def dynamic(S, t, score=None, lit=(), who=('DALE', 'BIGRON', 'PRIYA')):
    ph = int(t * 4) % 2
    if ph not in SG: SG[ph] = sign_art(ph).sampler()
    S.add(lambda: quad(-5.2, 5.2, -1.75, 1.75), T(CX, 7.99, 7.35), SG[ph], key=('sq',), hatch=.0, glow=.55, smooth=False)
    for n in who:
        x, y = SPOTS[n]; k = (n, (score or {}).get(n, 0), n in lit); M = T(x, y - .98, 0)
        if k not in PD: PD[k] = podium_art(*k).sampler()
        S.block((0, .30, .84), (.93, .28, .84), COL[n], M); S.add(lambda: quad(-.95, .95, 0, 1.75), M, PD[k], key=('pq',), smooth=False, hatch=.5); S.block((0, .24, 1.77), (1.05, .42, .07), '#5d2a2c', M)
        S.add(lambda: mesh(G((-.3, -.3, -.05), (.3, .3, .2), .025), ell(G((-.3, -.3, -.05), (.3, .3, .2), .025), (0, 0, 0), (.2, .2, .14))), M @ Matrix.Translation((.62, .12, 1.84)), flat('#e0362c'), key=('buzz',))

def interior(S):
    """inside the bull: ribbed bronze barrel, seen from the front"""
    def barrel():
        X = np.linspace(-7, 7, 61); A = np.linspace(-math.pi * .80, math.pi * .80, 71); V = [(x, 1.9 * math.cos(a) - .2, 1.75 * math.sin(a) + .1) for x in X for a in A]; n = len(A); return np.array(V, np.float32), np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(X) - 1) for j in range(n - 1)])
    def col(p, n):
        x, y, z = p.T; o = np.broadcast_to(rgb('#a86a30'), (len(p), 3)).copy(); a = np.arctan2(z - .1, y + .2) / math.pi * 22; o[np.abs(x % 1.3 - .65) < .02] = INK
        for q in (-.12, .12): o[((x % 1.3 - .65 - q) ** 2 + ((a % 1 - .5) * .24) ** 2) < .0022] = INK
        o[np.abs(a % 5.5 - 2.75) < .06] = INK; return o
    S.add(barrel, Matrix(), col, anchor=(0, 1, 0), hatch=.9)
    S.add(lambda: tubes([((-.95, 1.2, .75), (.95, 1.2, .75)), ((-.95, 1.2, .75), (-.95, 1.2, 1.6)), ((.95, 1.2, .75), (.95, 1.2, 1.6))], .11, 12), Matrix(), flat('#e5b565')); S.freeze()

if __name__ == '__main__':
    import sys, time
    out, view = sys.argv[1:3]; S = Scene(); t0 = time.time()
    build(S); dynamic(S, 0, dict(DALE=1, BIGRON=3, PRIYA=4)); print('build', time.time() - t0)
    V = dict(wide=((-1.5, -14, 5.2), (-2.6, 3, 4.0), 30), bull=((-9.2, -5.5, 2.2), (-9.6, 3.6, 2.9), 34), trio=((1.5, -5.5, 3.6), (0, 3, 3.0), 36), hatch=((-9.9, -3.0, 3.6), (-10.2, 3.0, 3.6), 48))[view]
    arms = ((.16, -.10, -.52), (.05, -.62, -.78), 'relax')
    for n, e in (('DALE', 'worry'), ('BIGRON', 'angry'), ('PRIYA', 'smug')):
        if view in ('wide', 'trio'): character(S, n, (*SPOTS[n], 3.05), 0, 1, e, arms, arms)
    if view != 'hatch': character(S, 'MAX', (*SPOTS['MAX'], 3.05), 0, 1, 'grin', 'present', 'mic')
    o = 1.0 if view == 'hatch' else 0; bull(S, o, .6 if view == 'bull' else 0); fire(S, .3, 1.0 if view == 'bull' else 0)
    if o: character(S, 'DALE', tuple(BULL @ Vector((-.22, -.62, 2.45))), -24, .92, 'worry', None, None, bust=True, legs=False)
    if view == 'bull': puffs(S, .5, BULL @ Vector((3.55, -.1, 2.6)), (1.2, -.9, .2))
    if view == 'wide': crowd(S, .3, 1)
    S.camera(*V, 1080, 1920, 1); S.render(out, period=8, focus=np.linalg.norm(np.subtract(V[0], V[1])) * .9, lights=[(BULL @ Vector((0, -.6, .9)), '#ff8a3a', 1.7, 1.6)] if view == 'bull' else (), fog=('#4b5f5e', 9, 14, .35)); print('total', time.time() - t0)
