"""Sculpt Ferdie as blended signed-distance shapes -> meshes (one .npz per part)."""
import sys, numpy as np
from skimage import measure
OUT = sys.argv[1]
H = np.array([0.0, 0.0, 4.2])  # head centre; head is about a quarter of total height

def V(*a): return np.array(a, float)
def ell(p, c, r):
    q = p - V(*c); r = V(*r)
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def cone(p, a, b, ra, rb):
    a, b = V(*a), V(*b); ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
def rbox(p, c, half, rad):
    q = np.abs(p - V(*c)) - V(*half)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(axis=-1), 0) - rad
def su(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)
def sub(a, b, k): return -su(-a, b, k)

def head(p):  # p in head-local coordinates
    d = ell(p, (0, .02, .15), (.57, .50, .46))
    d = su(d, ell(p, (0, -.01, -.08), (.42, .43, .42)), .14)
    d = su(d, ell(p, (0, -.07, -.33), (.29, .34, .23)), .13)
    d = su(d, ell(p, (0, -.31, -.45), (.13, .11, .10)), .08)
    for s in (-1, 1):
        d = su(d, ell(p, (s*.27, -.31, -.09), (.13, .09, .08)), .09)
        d = su(d, cone(p, (s*.34, -.35, .11), (s*.04, -.45, .12), .05, .065), .07)
        d = sub(d, ell(p, (s*.19, -.50, .005), (.125, .14, .082)), .035)
        ear = ell(p, (s*.54, .06, -.03), (.065, .11, .155))
        ear = sub(ear, ell(p, (s*.59, .03, -.03), (.035, .06, .095)), .02)
        d = su(d, ear, .035)
        d = su(d, ell(p, (s*.065, -.50, -.16), (.058, .055, .05)), .03)
        d = sub(d, ell(p, (s*.045, -.55, -.20), (.022, .03, .014)), .01)
    d = su(d, cone(p, (0, -.44, .07), (0, -.57, -.12), .038, .065), .045)
    d = su(d, ell(p, (0, -.575, -.135), (.08, .075, .075)), .03)
    for pts, r in (([(-.16,-.40,-.27),(0,-.445,-.262),(.17,-.41,-.245)], .020),
                   ([(-.12,-.40,-.305),(0,-.44,-.315),(.13,-.41,-.29)], .028)):
        for a, b in zip(pts, pts[1:]):
            d = su(d, cone(p, a, b, r, r), .025)
    return sub(d, ell(p, (0, -.45, -.47), (.012, .04, .035)), .02)

def torso(p):
    d = rbox(p, (0, 0, 2.48), (.56, .14, .72), .24)
    d = su(d, cone(p, (-.68, 0, 3.02), (.68, 0, 3.02), .29, .29), .18)
    return su(d, ell(p, (0, -.05, 2.3), (.66, .42, .62)), .2)

def vee(p, extra=0.0):  # negative inside the shirt opening
    half = .03 + (p[..., 2] - 2.42) * .34 + extra
    return np.maximum(np.maximum(np.abs(p[..., 0]) - half, 2.42 - p[..., 2] - extra*2), p[..., 1])

def hand(p, s):
    w = V(s*1.12, -.06, 1.62)
    d = ell(p, tuple(w + V(0, 0, -.11)), (.13, .085, .15))
    for i, dx in enumerate((-.09, -.03, .03, .09)):
        a = w + V(dx, -.01, -.2); b = a + V(dx*.25, -.03, -.17 + abs(dx)*.4)
        d = su(d, cone(p, tuple(a), tuple(b), .036, .029), .015)
    return su(d, cone(p, tuple(w + V(-s*.10, -.03, -.06)), tuple(w + V(-s*.17, -.09, -.2)), .048, .034), .03)

def mesh(name, f, lo, hi, res, offset=(0, 0, 0)):
    lo, hi = V(*lo), V(*hi)
    ax = [np.arange(lo[i], hi[i] + res, res) for i in range(3)]
    p = np.stack(np.meshgrid(*ax, indexing="ij"), axis=-1)
    d = f(p)
    v, faces, _, _ = measure.marching_cubes(d, 0.0, spacing=(res,) * 3)
    np.savez(f"{OUT}/{name}.npz", v=v + lo + V(*offset), f=faces[:, ::-1])
    print(name, len(v))

mesh("skin_head", head, (-.75, -.75, -.65), (.75, .65, .72), .008, H)
for s, n in ((-1, "l"), (1, "r")):
    eye = V(s*.19, -.33, .01)
    def lid(p, z=.03, up=1, eye=eye):
        d = np.abs(np.linalg.norm(p - eye, axis=-1) - .117) - .011
        d = np.maximum(d, up * ((eye[2] + z * 1.0) - p[..., 2]))
        return np.maximum(d, p[..., 1] - eye[1] + .02)
    mesh(f"skin_lidup_{n}", lid, eye - .15, eye + .15, .005, H)
    mesh(f"skin_lidlo_{n}", lambda p: lid(p, -.058, -1), eye - .15, eye + .15, .005, H)
    mesh(f"skin_hand_{n}", lambda p: hand(p, s), (s*1.12-.3, -.35, 1.05), (s*1.12+.3, .15, 1.75), .009)
    mesh(f"cream_arm_{n}", lambda p: su(su(cone(p, (s*.86,0,3.02), (s*1.07,.02,2.34), .23, .175),
                                           cone(p, (s*1.07,.02,2.34), (s*1.12,-.05,1.76), .175, .125), .07),
                                        cone(p, (s*.72,0,3.08), (s*.9,0,2.95), .24, .24), .08),
         (min(s*.3, s*1.45), -.35, 1.6), (max(s*.3, s*1.45), .35, 3.45), .014)
    mesh(f"cream2_cuff_{n}", lambda p: rbox(p, (s*1.12, -.05, 1.69), (.075, .065, .045), .065),
         (s*1.12-.2, -.25, 1.55), (s*1.12+.2, .15, 1.85), .008)
    mesh(f"trouser_{n}", lambda p: cone(p, (s*.30,0,1.62), (s*.38,0,.22), .27, .15),
         (min(0, s*.75), -.35, 0), (max(0, s*.75), .35, 1.95), .016)
    mesh(f"shoe_{n}", lambda p: np.maximum(ell(p, (s*.41,-.11,.11), (.20,.34,.14)), .02 - p[..., 2]),
         (s*.41-.3, -.55, -.02), (s*.41+.3, .3, .35), .01)
mesh("skin_neck", lambda p: cone(p, (0,.04,3.3), (0,0,3.9), .185, .17), (-.3,-.3,3.1), (.3,.3,4.1), .012)
mesh("red_torso", torso, (-1.1, -.6, 1.4), (1.1, .5, 3.5), .013)
mesh("cream_shirt", lambda p: np.maximum(torso(p) - .012, vee(p)), (-.6,-.65,2.3), (.6,.1,3.5), .007)
mesh("red2_lapel", lambda p: np.maximum(np.maximum(torso(p) - .034, vee(p, .13)), -vee(p)),
     (-.7,-.65,2.1), (.7,.1,3.5), .007)
mesh("trouser_hips", lambda p: rbox(p, (0, 0, 1.58), (.46, .14, .06), .13), (-.7,-.4,1.3), (.7,.4,1.85), .014)

# ---- drawn details: points projected onto the sculpt -------------------------
def surf(f, x, z, off=.004):
    y = np.arange(-1.0, .2, .002)
    p = np.stack([np.full_like(y, x), y, np.full_like(y, z)], axis=-1)
    i = np.argmax(f(p) < 0)
    return (x, y[i] - off, z)
def spline(ctrl, n=24):
    c = np.array(ctrl, float); t = np.linspace(0, 1, len(c)); u = np.linspace(0, 1, n)
    k = min(2, len(c) - 1); px = np.polyfit(t, c[:, 0], k); pz = np.polyfit(t, c[:, 1], k)
    return np.polyval(px, u), np.polyval(pz, u)
strokes = []
def draw(mat, f, ctrl, r, off=.004, origin=V(0,0,0), taper=True, n=24):
    x, z = spline(ctrl, n)
    pts = np.array([surf(f, a, b, off) for a, b in zip(x, z)]) + origin
    w = np.sin(np.linspace(.12, np.pi - .12, n)) ** .7 if taper else np.ones(n)
    strokes.append((mat, pts, w * r))
hd = lambda ctrl, r, mat="ink", off=.004, **k: draw(mat, head, ctrl, r, off, H, **k)
# brows: one small and flat, one enormous and arched
hd([(-.32,.135),(-.21,.165),(-.08,.135)], .022, "brow", .01)
for dz, r in ((0, .048), (.025, .038), (-.015, .03)):
    hd([(.055,.135+dz),(.22,.30+dz),(.41,.19+dz)], r, "brow", .012)
hd([(-.24,.30),(-.02,.325),(.12,.31)], .006)
hd([(-.19,.38),(-.02,.40),(.17,.38)], .005)
for s in (-1, 1):
    hd([(s*.10,-.105),(s*.20,-.19),(s*.215,-.285)], .0048)       # nose-to-mouth fold
    hd([(s*.10,-.105),(s*.19,-.125),(s*.28,-.085)], .0036)      # eye bag
    hd([(s*.335,.025),(s*.375,.02),(s*.40,.04)], .004)
hd([(-.175,-.272),(.0,-.292),(.12,-.275),(.205,-.232)], .012)  # smug mouth, one corner up
hd([(.195,-.205),(.225,-.228),(.228,-.262)], .007)
hd([(.01,-.262),(.07,-.268),(.135,-.25)], .011, "cream", .012)  # teeth showing
hd([(-.07,-.365),(0,-.378),(.07,-.362)], .006)
rng = np.random.default_rng(3)
for _ in range(45):
    x = rng.uniform(-.3, .3); z = rng.uniform(-.52, -.34)
    if abs(x) < .24 - (-.34 - z) * .5:
        hd([(x, z), (x+.006, z-.008)], .0022, n=4, taper=False)
# hair: comb-over strands lying across the crown, plus tufts above the ears
def top(x, y):
    z = np.arange(.9, -.2, -.002)
    p = np.stack([np.full_like(z, x), np.full_like(z, y), z], axis=-1)
    hit = head(p) < 0
    return z[np.argmax(hit)] if hit.any() else None
for i, y0 in enumerate((-.21, -.12, -.03, .07, .17, .27)):
    x = np.linspace(-.50, .34 + .03*(i % 3), 30)
    y = y0 + .07*np.sin(np.linspace(0, 2.6, 30)) - .03
    pts = np.array([(a, b, t + .016) for a, b in zip(x, y) if (t := top(a, b)) is not None]) + H
    strokes.append(("hair", pts, .034*np.sin(np.linspace(.45, np.pi-.04, len(pts)))**.7))
for s in (-1, 1):
    def tufts(p, s=s):
        d = ell(p, (s*.47, .24, .10), (.10, .17, .13))
        for c, r in (((s*.50,.13,.14),.075), ((s*.46,.32,.02),.09), ((s*.36,.43,.06),.10), ((s*.22,.49,.07),.10), ((s*.05,.51,.07),.10)):
            d = su(d, ell(p, c, (r, r, r*1.15)), .04)
        return d
    mesh(f"hair_side_{s+1}", tufts, (-.75,-.2,-.2), (.75,.75,.4), .008, H)
    for k, z0 in enumerate((.19, .12, .05)):
        y = np.linspace(.06, .40, 14); z = z0 - .05*np.linspace(0, 1, 14)**2
        xs = np.arange(.8, 0, -.003)
        pts = []
        for yy, zz in zip(y, z):
            q = np.stack([s*xs, np.full_like(xs, yy), np.full_like(xs, zz)], axis=-1)
            hit = tufts(q) < 0
            if hit.any():
                pts.append((s*(xs[np.argmax(hit)] + .004), yy, zz))
        strokes.append(("ink", np.array(pts) + H, .0045*np.sin(np.linspace(.2, np.pi-.2, len(pts)))))
# waistcoat details
tf = lambda p: torso(p) - .034
for s in (-1, 1):
    draw("ink", tf, [(s*.03,2.42),(s*.27,2.9),(s*.44,3.27)], .008)
    draw("ink", torso, [(s*.30,2.08),(s*.45,2.06),(s*.60,2.09)], .010)
    draw("ink", torso, [(s*.55,2.62),(s*.40,2.52),(s*.30,2.50)], .005)
draw("ink", torso, [(0,2.40),(.005,2.05),(0,1.75)], .007, taper=False)
draw("ink", torso, [(.34,2.86),(.47,2.855),(.60,2.875)], .009)
np.savez(f"{OUT}/strokes.npz", n=len(strokes), **{f"m{i}": s[0] for i, s in enumerate(strokes)},
         **{f"p{i}": s[1] for i, s in enumerate(strokes)}, **{f"r{i}": s[2] for i, s in enumerate(strokes)})
extra = {"buttons": [surf(torso, .06, z, .0) for z in (2.3, 2.08, 1.86)],
         "square": [surf(torso, x, z, .012) for x, z in ((.38,2.865),(.47,3.0),(.56,2.875))]}
np.savez(f"{OUT}/extra.npz", **{k: np.array(v) for k, v in extra.items()})
