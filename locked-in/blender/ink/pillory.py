"""The Pillory: a hinged board with holes for the head and both hands, on two posts. Plus everything that gets thrown at it.
Machine space: x across, -y towards the audience, z up from the plinth top."""
from cast import *
from studio import tubes
from guillotine import paint
from xmas import balls
PM = Matrix.Translation((-9.1, 3.3, .78)); DECK = .22; BEND = 56; HIP = -1.62; YB = -.75; XH = .98       # board plane, hand holes
_c, _s = math.cos(math.radians(BEND)), math.sin(math.radians(BEND)); ZH = DECK + 3.05 + HIP - HIP * _c; YF = YB + .12 - HIP * _s      # neck height, where the feet stand
WOOD, DK, IRON = '#b5763f', '#6b4326', '#4a525a'
HEAD = PM @ Matrix.Translation((0, YB - .47, ZH - .10))
def pillory(S, shake=0, soft=True):
    M = PM @ Matrix.Translation((shake, 0, 0)); q0 = len(S.parts); S.anchor = tuple(M @ Vector((0, 0, 2)))
    S.block((0, .55, DECK / 2), (1.95, 1.75, DECK / 2), paint('#8a5a33', 1), M)
    for s in (-1, 1):
        S.block((s * 1.52, YB + .02, 1.75), (.13, .13, 1.75), paint(DK), M); S.add(lambda s=s: tubes([((s * 1.52, YB + .1, 1.5), (s * 1.52, .9, DECK))], .085, 8), M, flat(DK), key=('pbr', s))
        S.block((s * 1.52, YB + .02, 3.56), (.18, .18, .06), '#d79b2f', M); S.block((s * 1.30, YB - .12, ZH), (.05, .02, .20), IRON, M)
    def bm():
        g = G((-1.45, YB - .12, ZH - .56), (1.45, YB + .12, ZH + .56), .021); f = box(g, (0, YB, ZH), (1.41, .085, .50), .03)
        for x, r in ((0, .30), (-XH, .155), (XH, .155)): f = np.maximum(f, -(np.sqrt((g.x - x) ** 2 + (g.z - ZH) ** 2) - r))
        return mesh(g, f)
    def bc(p, n):
        o = paint(WOOD, 0)(p, n); o[np.abs(p[:, 2] - ZH) < .013] = INK
        for x, r in ((0, .375), (-XH, .215), (XH, .215)): d = np.sqrt((p[:, 0] - x) ** 2 + (p[:, 2] - ZH) ** 2); o[d < r] = rgb(DK); o[np.abs(d - r) < .012] = INK
        return o.astype(np.float32)
    S.add(bm, M, bc, key=('pboard',))
    if soft:
        for i in range(q0, len(S.parts)): S.parts[i]['ob'].visible_shadow = False
    S.anchor = (0, 0, 0)
def locked(wig=0, shake=0, open_=('open', 'open')):
    """actor() keywords for Big Ron bent over with his head and hands through the board"""
    C = CAST['BIGRON']; sh = C['body'][0]; ar = C['arm']; sz = -.43 - 1.1 * (ar - .12); B = PM @ Matrix.Translation((shake, YF, DECK + 3.05)); D = dict(bend=BEND, steps=((-.16, .05, 0), (.16, .05, 0)))
    M = B @ Matrix.Translation((0, 0, HIP)) @ Matrix.Rotation(math.radians(BEND), 4, 'X') @ Matrix.Translation((0, 0, -HIP)); I = M.inverted(); arms = []
    for s in (1, -1):
        w = I @ (PM @ Vector((s * XH + shake, YB - .20, ZH + .03 + wig * s))); e = I @ (PM @ Vector((s * (XH + .12) + shake, YB + .30, ZH - .10))); a = Vector((s * (sh - ar * .8), .02, sz)); f = lambda q: ((q.x - a.x) * s, q.y - a.y, q.z - a.z); arms.append((f(e), f(w), open_[0 if s > 0 else 1]))
    return dict(base=B, dance=D, arms=arms, hm=HEAD @ Matrix.Translation((shake, 0, 0)))
def neck(S): S.add(lambda: tubes([((0, YB - .42, ZH - .02), (0, YB + .30, ZH - .02))], .235, 18), PM, flat(CAST['BIGRON']['skin']), key=('pneck',))
# ---- food
TOM, CAB, EGG, YOLK, CREAM = '#d8412f', '#86a83f', '#f4ead0', '#f0b52c', '#fbe08a'
def _ball(c, r, sq=1.0): return lambda: mesh(G((-r - .05,) * 3, (r + .05,) * 3, .02), ell(G((-r - .05,) * 3, (r + .05,) * 3, .02), c, (r, r, r * sq)))
def food(S, kind, M, s=1.0):
    M = M @ Matrix.Scale(s, 4)
    if kind == 'tomato': S.add(_ball((0, 0, 0), .19, .86), M, flat(TOM), key=('ftom',)); S.add(lambda: tubes([((0, 0, .13), (.13 * math.cos(a), .13 * math.sin(a), .185)) for a in np.arange(5) * 1.2566] + [((0, 0, .13), (.02, 0, .27))], .022, 6), M, flat('#4f7a34'), key=('fst',))
    elif kind == 'cabbage':
        def cm():
            g = G((-.36, -.36, -.34), (.36, .36, .34), .016); a = np.arctan2(g.x, -g.y); w = a * 5 / (2 * math.pi) + .9 * g.z; k = w - np.floor(w)
            return mesh(g, ell(g, (0, 0, 0), (.27, .27, .24)) - .05 * k * (1 - np.clip(np.abs(g.z) / .3, 0, 1) ** 2))
        def cc(p, n):
            a = np.arctan2(p[:, 0], -p[:, 1]); w = a * 5 / (2 * math.pi) + .9 * p[:, 2]; k = w % 1; o = np.broadcast_to(rgb('#6f9a3c'), (len(p), 3)).copy(); o[k > .72] = rgb('#a9c65a')
            v = np.abs(k - .42); o[v < .045] = rgb('#dbe8ae'); o[np.abs(v - .55 * np.abs((p[:, 2] * 9) % 1 - .15) * .5) < .022] = rgb('#c3d78a'); o[(k > .965) | (k < .02)] = INK; return o
        S.add(cm, M, cc, key=('fcab',))
    elif kind == 'egg': S.add(_ball((0, 0, 0), .12, 1.3), M, flat(EGG), key=('fegg',))
    elif kind == 'pie':                                   # opening faces -y
        S.add(lambda: mesh(G((-.5, -.16, -.5), (.5, .16, .5), .02), np.maximum(np.sqrt(G((-.5, -.16, -.5), (.5, .16, .5), .02).x ** 2 + G((-.5, -.16, -.5), (.5, .16, .5), .02).z ** 2) - .42 + .5 * G((-.5, -.16, -.5), (.5, .16, .5), .02).y, np.abs(G((-.5, -.16, -.5), (.5, .16, .5), .02).y) - .08)), M, flat('#c98a4a'), key=('fpt',))
        S.add(lambda: balls([(.43 * math.cos(a), -.08, .43 * math.sin(a)) for a in np.arange(22) * 2 * math.pi / 22], .068, 8), M, flat('#dda45c'), key=('fpr',))
        def cm():
            g = G((-.42, -.50, -.42), (.42, .06, .42), .015); r = np.sqrt(g.x ** 2 + g.z ** 2); a = np.arctan2(g.z, g.x)
            return mesh(g, smin(ell(g, (0, -.05, 0), (.37, .19, .37)), ell(g, (.02, -.24, .02), (.13, .14, .13)), .08) - .024 * np.sin(5 * a + 15 * r) * np.clip(r * 6, 0, 1))
        S.add(cm, M, flat(CREAM), key=('fpc',), hatch=.7)
def splat(S, M, col, r=.3, seed=0, curve=0.0, drip=.0):
    """a flat star of juice on the plane y = 0, facing the audience; curve wraps it round a face"""
    R = np.random.default_rng(seed); n = 44; a = np.arange(n) * 2 * math.pi / n; sp = np.ones(n) * .62
    for i in R.choice(n, 9, replace=False): sp[i] = R.uniform(.9, 1.25); sp[(i + 1) % n] = max(sp[(i + 1) % n], .75)
    v = []
    for q, h in ((1.0, 0), (.86, .035), (.45, .055), (.0, .065)):
        for k in range(n): x = q * r * sp[k] * math.cos(a[k]); z = q * r * sp[k] * math.sin(a[k]); z -= drip * (z < 0) * (abs(math.sin(3 * a[k])) > .8) * q; v.append((x, curve * (x * x + .5 * z * z) - h, z))
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(3) for k in range(n)]; S.add((v, f), M, flat(col), hatch=.55)
def bits(S, M, col, e, seed=0, n=9, v=2.6):
    """droplets flying off a hit, e seconds after it"""
    if not 0 <= e < .5: return
    R = np.random.default_rng(seed); a = R.uniform(0, 2 * math.pi, n); w = R.uniform(.5, 1, n) * v; P = np.stack([w * np.cos(a) * e, -.1 - 1.6 * e * R.uniform(.4, 1, n), w * np.sin(a) * e - 5 * e * e], 1); S.add(balls(P, R.uniform(.035, .075, n) * (1 - 1.4 * e), 8), M, flat(col), hatch=.5)
def custard(S, H, drip=0.0):
    """what is left of a pie on Max's face; eyes and mouth poke through"""
    dq = round(drip * 6) / 6
    def cm():
        g = G((-.46, -.62, -.30), (.46, .06, 1.0), .013); f = ell(g, (.02, -.24, .50), (.36, .19, .40)) + .022 * np.sin(g.x * 17 + 1) * np.sin(g.z * 13 + 1)
        for x, y, z, q in ((-.12, -.36, .84, .10), (.10, -.37, .80, .11), (.0, -.33, .95, .09), (-.27, -.31, .60, .09), (.29, -.30, .42, .10), (-.24, -.36, .26, .09), (.03, -.52, .37, .085), (.20, -.38, .24, .07)): f = smin(f, ell(g, (x, y, z), (q, q * .9, q * .85)), .025)
        for x, z, l in ((-.22, .16, .20), (.24, .20, .26)): f = smin(f, cap(g, (x, -.36, z), (x * 1.02, -.37, z - l * (.4 + dq)), .055, .05), .05)
        for s in (-1, 1): f = smax(f, -(np.sqrt(((g.x - s * .145) / 1.25) ** 2 + ((g.z - .50) / 1.0) ** 2) - .082), .03)
        return mesh(g, smax(f, -(np.sqrt((g.x / 1.5) ** 2 + (g.z - .13) ** 2) - .115), .03))
    S.add(cm, H, flat('#fbe08a'), hatch=.7, key=('cust', dq)); S.add(lambda: balls([(-.20, -.44, .74), (.17, -.47, .70), (.27, -.42, .30), (-.26, -.42, .40), (.03, -.61, .42), (-.05, -.42, .98)], .032, 6), H, flat('#b8763a'), key=('crumb',))
def crate(S, M):
    for y in (-.34, .34): [S.block((0, y, z), (.62, .03, .10), WOOD, M) for z in (.14, .38, .62)]
    for x in (-.60, .60): [S.block((x, 0, z), (.03, .34, .10), WOOD, M) for z in (.14, .38, .62)]
    S.block((0, 0, .1), (.6, .32, .05), DK, M); R = np.random.default_rng(3)
    for i, (x, y, k) in enumerate(((-.38, -.1, 'cabbage'), (0, -.14, 'tomato'), (.34, -.12, 'cabbage'), (-.12, .12, 'tomato'), (.2, .14, 'tomato'), (.05, -.02, 'egg'))): food(S, k, M @ Matrix.Translation((x, y, .66 + .1 * (i > 2))), 1.05)
