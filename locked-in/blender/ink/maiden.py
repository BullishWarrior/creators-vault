"""The Iron Maiden: a bell-shaped iron cabinet with a carved face, two spiked doors and a barred peephole.
Maiden space: x across, -y towards the audience, z up from the plinth top."""
from cast import *
from studio import tubes, BULL
MM = Matrix.Translation((BULL.translation.x + .9, BULL.translation.y - .1, .78)) @ Matrix.Rotation(math.radians(6), 4, 'Z')
ZS, WS = zip((0, 1.62), (.5, 1.55), (1.4, 1.40), (2.4, 1.32), (3.6, 1.30), (4.2, 1.16), (4.6, .74), (4.85, .47), (5.2, .44)); DEP = .92; HX = 1.50; SPLIT = -.06; Z0, Z1 = .22, 4.38
PZ = (2.84, 3.60, .50)                                                             # peephole: z range, half width
WF = PchipInterpolator(ZS, WS)
def mw(x, y, z): return tuple(MM @ Vector((x, y, z)))
def bell(g, k=0.):
    w = WF(np.clip(g.z, 0, 5.2)).astype(np.float32) - k; d = w * DEP; return (np.sqrt((g.x / w) ** 2 + (g.y / d) ** 2) - 1) * np.minimum(w, d)
def shell(g): return np.maximum(bell(g), -np.maximum(bell(g, .11), np.maximum(.12 - g.z, g.z - 4.62)))
def face_sdf(g):
    f = ell(g, (0, -.02, 5.72), (.56, .55, .74)); f = smin(f, ell(g, (0, -.30, 5.22), (.24, .20, .16)), .15)                        # head, chin
    f = smin(f, cap(g, (0, -.52, 5.90), (0, -.70, 5.60), .05, .10), .07)
    for s in (-1, 1): f = smin(f, ell(g, (s * .27, -.42, 5.52), (.15, .13, .13)), .10); f = smin(f, ell(g, (s * .21, -.50, 5.79), (.13, .075, .07)), .04)
    hood = np.maximum(ell(g, (0, .10, 5.74), (.80, .74, .98)), -ell(g, (0, -.62, 5.66), (.60, .66, .80))); hood = np.maximum(hood, 4.75 - g.z)
    return np.minimum(f, hood)
STEEL, DARK, BRASS = '#77828b', '#4d565e', '#d79b2f'
def rivets(o, p, zs, n=26):
    a = np.arctan2(p[:, 0], -p[:, 1]) / math.pi * n
    for z in zs: o[((a % 1 - .5) * .17) ** 2 + (p[:, 2] - z) ** 2 < .0024] = INK
def body_col(p, n):
    x, y, z = p.T; o = np.broadcast_to(rgb(STEEL), (len(p), 3)).copy(); r = np.sqrt(x ** 2 + (y / DEP) ** 2); ins = (r < WF(np.clip(z, 0, 5.2)) - .055) & (z < 4.7); o[ins] = rgb('#3a2a30')
    for a, b in ((0, .30), (4.30, 4.52)): o[~ins & (z > a) & (z < b)] = rgb(BRASS); [o.__setitem__(~ins & (np.abs(z - q) < .016), INK) for q in (a, b)]
    q = o.copy(); rivets(q, p, (.15, 4.41)); o = np.where(ins[:, None], o, q); return o.astype(np.float32)
def head_col(p, n):
    x, y, z = p.T; o = np.broadcast_to(rgb('#8b969d'), (len(p), 3)).copy(); ax = np.abs(x); fr = (y < -.18) & ((x / .56) ** 2 + ((z - 5.72) / .74) ** 2 < 1.0); o[~fr] = rgb(DARK)
    band = ~fr & (np.abs(np.sqrt((x / .63) ** 2 + ((z - 5.66) / .84) ** 2) - 1.0) < .055) & (y < -.05); o[band] = rgb(BRASS)
    o[fr & (((ax - .29) / .11) ** 2 + ((z - 5.50) / .075) ** 2 < 1)] = rgb('#c4786c')
    lid = fr & (np.abs(ax - .21) < .125); u = (ax - .21) / .125; zl = 5.765 - .05 * (1 - u ** 2); o[lid & (np.abs(z - zl) < .015 + .008 * (1 - u ** 2))] = INK                       # closed eyes
    for k in (-.6, 0, .6): o[fr & (np.abs(ax - .21 - .125 * k - .10 * (zl - z)) < .008) & (z < zl) & (z > zl - .055)] = INK
    o[fr & (np.abs(ax - .21) < .15) & (np.abs(z - 5.945 - .05 * (1 - ((ax - .21) / .15) ** 2)) < .014)] = INK
    m = fr & (ax < .17); o[m & (np.abs(z - 5.385) < .034 * (1 - (ax / .17) ** 2) + .006)] = rgb('#a8433f'); o[fr & (ax < .20) & (np.abs(z - 5.385 - .55 * ax ** 2) < .010)] = INK                  # knowing smile
    return o.astype(np.float32)
def spikes(side):
    """cones on the inside of one door (or side=0: the back wall)"""
    out = []
    for z in np.arange(.65, 4.2, .52):
        w = float(WF(z)) - .10
        for x in ((.22, .62, 1.0) if side else (-.95, -.32, .32, .95)):
            x = x * side if side else x
            if side and PZ[0] - .15 < z < PZ[1] + .15 and abs(x) < .8: continue
            y = DEP * w * math.sqrt(max(1 - (x / w) ** 2, .05)); d = unit((-.5 * x, y if side else -y, 0)); out.append((np.array((x, -y if side else y, z)), d, .42 if side else .26))
    return out
def cones(L, n=10):
    V, F = [], []
    for p, d, h in L:
        u = unit(np.cross(d, (0, 0, 1))); w = np.cross(d, u); k = len(V); V += [p - d * .04 + .085 * (math.cos(t) * u + math.sin(t) * w) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)] + [p + d * h]; F += [(k + i, k + (i + 1) % n, k + n) for i in range(n)]
    return np.array(V, np.float32), np.array(F)
def maiden(S, dl=0.0, dr=0.0, bar=0.0, shake=0.0, soft=()):
    """dl / dr: 0 shut .. 1 wide open (118 degrees); bar: 0 lifted away .. 1 dropped across the doors"""
    M = MM @ Matrix.Translation((shake, 0, 0)); q0 = len(S.parts); S.anchor = tuple(M @ Vector((0, 0, 2.6))); GG = lambda h: G((-1.75, -1.6, -.02), (1.75, 1.6, 5.3), h)
    def bm(): g = GG(.032); f = shell(g); return mesh(g, np.maximum(f, -np.maximum(g.y - SPLIT, np.maximum(Z0 - g.z, g.z - Z1))))
    S.add(bm, M, body_col, key=('mbody',), hatch=.95)
    S.add(lambda: mesh(G((-.95, -.9, 4.7), (.95, .95, 6.8), .018), face_sdf(G((-.95, -.9, 4.7), (.95, .95, 6.8), .018))), M, head_col, key=('mhead',), hatch=.9)
    S.add(lambda: cones(spikes(0)), M, flat('#c9cfd0'), key=('mspk', 0), smooth=False)
    for s, o in ((-1, dl), (1, dr)):
        H = M @ Matrix.Translation((s * HX, SPLIT, 0)) @ Matrix.Rotation(math.radians(s * 118 * o), 4, 'Z') @ Matrix.Translation((-s * HX, -SPLIT, 0))
        def dm(s=s):
            g = GG(.024); f = np.maximum(shell(g), np.maximum(g.y - SPLIT + .012, np.maximum(Z0 + .015 - g.z, g.z - Z1 + .015))); f = np.maximum(f, .008 - s * g.x)
            return mesh(g, np.maximum(f, -np.maximum(np.abs(g.x) - PZ[2], np.maximum(PZ[0] - g.z, g.z - PZ[1]))))
        def dc(p, n, s=s):
            x, y, z = p.T; q = np.broadcast_to(rgb(STEEL), (len(p), 3)).copy(); r = np.sqrt(x ** 2 + (y / DEP) ** 2); ins = r < WF(np.clip(z, 0, 5.2)) - .055; q[ins] = rgb('#5a3a3c')
            for zb in (.72, 2.35, 3.98): k = ~ins & (np.abs(z - zb) < .13); q[k] = rgb(BRASS); q[~ins & (np.abs(np.abs(z - zb) - .13) < .014)] = INK
            v = q.copy(); rivets(v, p, (.72, 2.35, 3.98)); q = np.where(ins[:, None], q, v)
            fr = ~ins & (np.abs(x) < PZ[2] + .10) & (z > PZ[0] - .10) & (z < PZ[1] + .10); q[fr] = rgb(DARK); return q.astype(np.float32)
        S.add(dm, H, dc, key=('mdoor', s), hatch=.95); S.add(lambda s=s: cones(spikes(s)), H, flat('#c9cfd0'), key=('mspk', s), smooth=False)
        yb = lambda x: -DEP * math.sqrt(1.30 ** 2 - x * x) + .05
        S.add(lambda s=s: tubes([((s * x, yb(x), PZ[0] - .06), (s * x, yb(x), PZ[1] + .06)) for x in (.13, .33)], .032, 8), H, flat('#2c3238'), key=('mbars', s), hatch=.6)
        S.add(lambda s=s: tubes([((s * (HX + .02), SPLIT - .02, z), (s * (HX + .02), SPLIT - .02, z + .40)) for z in (.55, 2.15, 3.6)], .085, 10), M, flat(DARK), key=('mhinge', s))
        S.add(lambda s=s: tubes([((s * .24, -1.34, 1.72), (s * .24, -1.34, 2.02))], .05, 8), H, flat(BRASS), key=('mgrip', s))
    if bar > .02: B = M @ Matrix.Translation((0, -1.36, 1.35 + 1.5 * (1 - bar))) @ Matrix.Rotation(math.radians(50 * (1 - bar)), 4, 'Y'); S.block((0, 0, 0), (1.05, .09, .13), '#8a5a34', B); [S.block((x, -.03, 0), (.08, .09, .17), DARK, B) for x in (-.7, .7)]
    for i in range(q0, len(S.parts)):                 # keep her face readable: these parts throw no shadow
        if i - q0 in (0, 1) or 'all' in soft: S.parts[i]['ob'].visible_shadow = False
    S.anchor = (0, 0, 0)
SC = .92
def inmate(sway=0, up=0, fwd=0): return MM @ Matrix.Translation((sway, -.05 - fwd, .10 + 3.05 * SC + up)) @ Matrix.Scale(SC, 4)
