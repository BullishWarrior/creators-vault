"""LOCKED IN cast, engraved-ink design. python cast.py <out.png> [lineup | NAME] [expression]
Character space: chin at z=0, crown about z=1, face looks along -Y, feet at z=FEET."""
import sys, math, bpy, numpy as np
from mathutils import Matrix, Vector
from inkkit import *
FEET = -3.05

CAST = dict(
 MAX=dict(skin='#f0c79a', lip='#c9736a', hair='#2c2430', suit='#6d3b86', dark='#3d2250', pants='#5a2f70', shirt='#f6f0dc', shoe='#2a2226', iris='#5f8f86',
   w=[(0, .19), (.10, .245), (.25, .275), (.45, .30), (.62, .325), (.8, .325), (1, .30)], yf=[(0, -.335), (.10, -.35), (.2, -.31), (.45, -.31), (.7, -.33), (1, -.27)],
   yb=[(0, -.05), (.2, .08), (.4, .27), (.7, .37), (1, .30)], top=(.74, 1.04), bot=(.12, -.03), chin=(.10, .06), cheek=.018, nose=(.52, .285, .13, .052), ear=(.41, .115),
   eye=(.132, .495, .088, .044), brow=(.60, .030), mouth=(.135, .125), body=(.50, .27, .40, 0), arm=.135, neck=.125, legs=.17),
 BIGRON=dict(skin='#e0a077', lip='#b8665a', hair='#8d8378', suit='#b5432f', dark='#7a2a20', pants='#4a5a63', shirt='#e8dcb8', shoe='#4a3226', iris='#6b5a3a',
   w=[(0, .33), (.12, .405), (.28, .42), (.45, .375), (.62, .335), (.8, .315), (1, .28)], yf=[(0, -.33), (.12, -.37), (.28, -.36), (.45, -.32), (.7, -.33), (1, -.26)],
   yb=[(0, .05), (.2, .2), (.4, .33), (.7, .36), (1, .28)], top=(.70, .97), bot=(.16, -.06), chin=(.13, .05), cheek=.035, nose=(.50, .33, .13, .078), ear=(.42, .10),
   eye=(.128, .50, .070, .034), brow=(.580, .050), mouth=(.145, .115), body=(.72, .44, .68, .16), arm=.185, neck=.25, legs=.23),
 DALE=dict(skin='#f4d2a8', lip='#cf8071', hair='#c0662c', suit='#2f8f86', dark='#1d5f5a', pants='#a5824e', shirt='#f3e9c8', shoe='#5a3a28', iris='#5a8a4a',
   w=[(0, .10), (.10, .15), (.25, .215), (.45, .27), (.62, .305), (.8, .315), (1, .29)], yf=[(0, -.23), (.10, -.25), (.2, -.27), (.45, -.31), (.7, -.33), (1, -.27)],
   yb=[(0, .0), (.2, .1), (.4, .26), (.7, .35), (1, .28)], top=(.72, 1.02), bot=(.12, -.03), chin=(.06, .03), cheek=.008, nose=(.50, .25, .24, .062), ear=(.43, .145),
   eye=(.125, .515, .083, .056), brow=(.655, .022), mouth=(.095, .105), body=(.40, .22, .31, 0), arm=.10, neck=.09, legs=.13),
 PRIYA=dict(skin='#b87a4e', lip='#a03a45', hair='#241a22', suit='#e2a42c', dark='#a8701a', pants='#2f4a5a', shirt='#f3e9d0', shoe='#2a2226', iris='#4a2e1c',
   w=[(0, .11), (.10, .175), (.25, .25), (.42, .295), (.62, .31), (.8, .315), (1, .29)], yf=[(0, -.28), (.10, -.30), (.2, -.295), (.45, -.31), (.7, -.33), (1, -.27)],
   yb=[(0, .0), (.2, .08), (.4, .26), (.7, .36), (1, .30)], top=(.72, 1.02), bot=(.13, -.03), chin=(.05, .03), cheek=.02, nose=(.49, .305, .09, .040), ear=(.41, .08),
   eye=(.128, .485, .086, .046), brow=(.60, .026), mouth=(.095, .15), body=(.41, .23, .32, 0), arm=.105, neck=.095, legs=.15, fem=True),
)
EXPR = dict(
 neutral=dict(), grin=dict(open=1.0, br=.35, smile=.045, gap=.055, teeth=1, look=.1), smug=dict(open=.62, br=.25, ang=-.25, smile=.03, skew=.03, look=.35),
 angry=dict(open=.7, br=-.5, ang=1, smile=-.045), worry=dict(open=1.15, br=.7, ang=-1, smile=-.03, gap=.04, teeth=1, look=-.35, sweat=1),
 shock=dict(open=1.5, br=1.2, ang=-.5, smile=-.01, gap=.13, look=0, sweat=1), scream=dict(open=1.45, br=.9, ang=-1.1, smile=-.02, gap=.21, sweat=1, pin=1), happy=dict(open=.8, br=.5, smile=.05, gap=.06, teeth=1))

def mirror(p): return [(-x, z) for x, z in p]

def face_art(C, e):
    A = Art(-.62, .62, -.35, 1.15, C['skin'], 900); ex, ez, ew, eh = C['eye']; op = e.get('open', .85); sweat = e.get('sweat', 0)
    fem = C.get('fem'); bz, bt = C['brow']; ang, br, look = e.get('ang', 0), e.get('br', 0), e.get('look', 0); skd = 'shade'
    import colorsys
    r, g, b = rgb(C['skin']); h, l, s = colorsys.rgb_to_hls(r, g, b); dk = '#%02x%02x%02x' % tuple(int(255 * v) for v in colorsys.hls_to_rgb(h, l * .80, s * .8)); bl = '#%02x%02x%02x' % tuple(int(255 * v) for v in colorsys.hls_to_rgb((h - .03) % 1, l * .90, min(s * 1.05, 1)))
    for sd in (-1, 1):
        X = lambda u: sd * (ex + u * ew)                                              # u: -1 inner corner .. 1 outer corner
        hi = eh * op; lo = eh * (.62 + .25 * max(op - 1, 0)); tilt = .10 * ew * (1 if fem else 0) - ang * .10 * ew
        A.fill([(X(-1.25), ez - .01), (X(-.6), ez + hi * 1.7), (X(.4), ez + hi * 1.8), (X(1.25), ez + .005), (X(.5), ez - lo * 2.3), (X(-.6), ez - lo * 2.1)], dk, a=.55)   # tinted socket
        U = [(X(-1), ez - .004), (X(-.5), ez + hi * .80), (X(.1), ez + hi), (X(.62), ez + hi * .72), (X(1), ez + tilt)]; L = [(X(1), ez + tilt), (X(.5), ez - lo * .82), (X(-.1), ez - lo), (X(-.62), ez - lo * .62), (X(-1), ez - .004)]
        qu, ql = A.smooth(U), A.smooth(L); A.c.save(); A.path(np.concatenate([qu, ql])); A.col('#fbf6e6'); A.c.fill_preserve(); A.c.clip()
        ir = min(ew * .50, eh * 1.12) * (.80 if e.get('pin') else 1); ix, iz = sd * ex + look * ew * .5, ez + hi * .12
        A.dot(ix, iz, ir, C['iris'], line=.007); [A.ink([(ix + ir * .5 * math.cos(t), iz + ir * .5 * math.sin(t)), (ix + ir * .92 * math.cos(t), iz + ir * .92 * math.sin(t))], .004, 1, 1) for t in np.linspace(0, 6.28, 15)]
        A.dot(ix, iz, ir * (.28 if e.get('pin') else .46)); A.dot(ix + ir * .34, iz + ir * .36, ir * .20, '#ffffff')
        A.c.set_line_width(.026); A.col(None, .30); A.path(qu - [0, .006], False); A.c.stroke(); A.c.restore()                             # lid shadow on the eyeball
        A.ink(U, .019 if fem else .015, .4, .7); A.ink(L, .007, .3, .5)
        A.ink([(X(-.85), ez + hi * .85 + .010), (X(-.1), ez + hi * 1.22 + .016), (X(.75), ez + hi * .95 + .014), (X(1.12), ez + tilt + .012)], .007)                    # lid fold
        if fem: [A.ink([(X(u), ez + hi * k), (X(u + .28), ez + hi * k + .026)], .012, .9, .05) for u, k in ((.62, .75), (.84, .42), (1.0, .10))]
        else: A.ink([(X(-.9), ez - lo * 1.05 - .010), (X(-.1), ez - lo * 1.75 - .012), (X(.75), ez - lo * 1.25 - .010)], .008); A.ink([(X(-.55), ez - lo * 1.9 - .020), (X(.1), ez - lo * 2.25 - .022), (X(.6), ez - lo * 1.95 - .018)], .005)
        zi, zo = bz + br * .035 - ang * .040, bz + br * .035 + ang * .012; zo -= .012; zm = max(zi, zo) + .014
        B = [(sd * (ex - ew * 1.02), zi), (sd * (ex - ew * .1), zm), (sd * (ex + ew * 1.25), zo)]
        A.ink(B, bt, .62, .12, C['hair'] if C['hair'] != '#8d8378' else '#5c534b'); q = A.smooth(B)
        for k in range(3, len(q) - 4, 5): A.ink([q[k] - [0, bt * .34], q[k] + [sd * .016, bt * .42]], .0045, .8, .1)
        if ang > .3 or ang < -.6: A.ink([(sd * .022, bz + .035), (sd * .030, bz - .025)], .008)
    # forehead creases
    if not fem or br > .4:
        for k in range(3 if br > .3 else 2):
            z = bz + .085 + k * .042 + max(br, 0) * .02; w = .15 - .025 * k; A.ink([(-w, z - .008), (-w * .3, z + .006), (w * .4, z + .004), (w, z - .010)], .006)
    # nose: one bridge line on the shade side, wings and nostrils
    nt, nb, nl, nr = C['nose']; k = nr / .052
    A.fill([(-nr * 1.0, nb + .02), (0, nb + .055), (nr * 1.0, nb + .02), (nr * .8, nb - nr * .7), (-nr * .8, nb - nr * .7)], bl, a=.5)
    A.ink([(-.040, nt + .02), (-.034 * k, nt - .07), (-.045 * k, nb + .06)], .009, .1, .3)
    for sd in (-1, 1):
        A.ink([(sd * nr * 1.35, nb + .042), (sd * nr * 1.75, nb + .004), (sd * nr * 1.38, nb - nr * .62)], .012, .15, .5)
        A.fill([(sd * nr * .35, nb - nr * .80), (sd * nr * .72, nb - nr * .62), (sd * nr * 1.05, nb - nr * .82), (sd * nr * .70, nb - nr * 1.0)], '#3a1c18')
    # mouth
    mw, mz = C['mouth']; sm, gap, sk = e.get('smile', 0), e.get('gap', 0), e.get('skew', 0); mw *= (1 + 2.6 * max(sm, 0)) * (.82 if gap > .1 else 1)
    cl, cr = (-mw, mz + sm - sk), (mw, mz + sm + sk); up = [cl, (-mw * .5, mz + sm * .25 + gap * .28 + .004), (0, mz + gap * .22 - .002), (mw * .5, mz + sm * .25 + gap * .28 + .004 + sk * .3), cr]
    lo = [cr, (mw * .62, mz - gap * .75 + sm * .3), (0, mz - gap - .004), (-mw * .62, mz - gap * .75 + sm * .3), cl]
    lt = .020 if fem else .012
    if gap:
        qu, ql = A.smooth(up), A.smooth(lo); A.path(np.concatenate([qu, ql])); A.col(C['lip']); A.c.set_line_width(.042 if fem else .032); A.c.stroke_preserve(); A.col('#3b1218'); A.c.fill()
        A.c.save(); A.path(np.concatenate([qu, ql])); A.c.clip()
        if e.get('teeth'):
            A.col('#f8f0d4'); A.c.paint(); n = 9; my = lambda x: mz - gap * .42 + sm * .8 * (x / mw) ** 2
            A.ink([(x, my(x)) for x in np.linspace(-mw, mw, 7)], .0075, 1, 1)
            for i in range(1, n): x = -mw + 2 * mw * i / n; A.ink([(x, mz + .09), (x, mz - gap - .02)], .0045, 1, 1)
        else:
            A.fill([(-mw * .8, mz + gap * .5), (mw * .8, mz + gap * .5), (mw * .72, mz + gap * .04), (0, mz - gap * .06), (-mw * .72, mz + gap * .04)], '#f8f0d4', .006, False); [A.ink([(x, mz + gap), (x, mz)], .0045, 1, 1) for x in np.linspace(-mw * .55, mw * .55, 6)]
            A.fill([(-mw * .6, mz - gap * .95), (-mw * .3, mz - gap * .55), (0, mz - gap * .62), (mw * .3, mz - gap * .55), (mw * .6, mz - gap * .95), (0, mz - gap * 1.3)], '#d0636a', .006)
        A.c.restore(); A.ink(up, .012, .5, .5); A.ink(lo, .010, .5, .5)
    else:
        A.fill([cl, (-mw * .35, mz + lt * 1.3), (0, mz + lt * .8), (mw * .35, mz + lt * 1.3), cr, (mw * .4, mz - lt * 1.7), (-mw * .4, mz - lt * 1.7)], C['lip']); A.ink(up, .013, .3, .3); A.ink([(-mw * .4, mz - lt * 1.9), (0, mz - lt * 2.2), (mw * .4, mz - lt * 1.9)], .007)
    for sd, c in ((-1, cl), (1, cr)):                                                    # smile lines
        A.ink([(sd * nr * 1.9, nb - .002), (sd * (abs(c[0]) + .028), (nb + c[1]) / 2 + .01), (sd * (abs(c[0]) + .030), c[1] - .025)], .008 if not fem else .005)
        A.ink([(c[0] + sd * .006, c[1] + .014), (c[0] + sd * .014, c[1] - .012)], .010)
    A.ink([(-.045, mz - gap - .055), (0, mz - gap - .064), (.045, mz - gap - .055)], .007)
    nm = C['name']
    if nm == 'MAX': A.ink([(0, .055), (.004, .015)], .011, .3, .3)     # cleft chin
    if nm == 'BIGRON':  # stubble + walrus moustache
        rr = np.random.default_rng(2)
        for _ in range(420):
            x, z = rr.uniform(-.40, .40), rr.uniform(-.04, .27)
            if abs(x) > .20 or (z < .06 and gap < .08): A.ink([(x, z), (x + .003, z - .010)], .004, 1, .3)
        for sd in (-1, 1):
            m = [(0, nb - .068), (sd * .09, nb - .055), (sd * .19, mz + .055), (sd * .225, mz - .055), (sd * .165, mz - .015), (sd * .08, mz + .030 + gap * .2), (0, mz + .040 + gap * .2)]
            A.fill(m, C['hair'], .010)
            for t in np.linspace(.1, .95, 9): A.ink([(sd * .19 * t, nb - .066 - .05 * t), (sd * (.20 * t + .012), mz + .045 - .075 * t ** 2 + gap * .15)], .006, .3, .2)
    if nm == 'DALE':
        rr = np.random.default_rng(5); [A.dot(s * (.10 + rr.uniform(0, .11)), .335 + rr.uniform(-.035, .045), .0055, '#b8763f') for s in (-1, 1) for _ in range(11)]
    if nm == 'PRIYA': A.dot(.115, .215, .008)
    if C.get('soot'):
        rr = np.random.default_rng(9)
        for x, z, r in ((-.17, .30, .055), (.19, .40, .045), (.02, .72, .07), (-.20, .62, .04), (.10, .16, .035), (.23, .62, .04)):
            A.fill([(x + r * rr.uniform(.6, 1.2) * math.cos(t), z + r * .7 * rr.uniform(.6, 1.2) * math.sin(t)) for t in np.linspace(0, 5.5, 8)], '#4a3a36', a=.75)
    if sweat:
        for x, z, r in ((-.20, .74, .017), (.13, .80, .015), (.235, .66, .018), (-.07, .70, .013), (.235, .36, .015), (-.235, .33, .015)):
            A.fill([(x, z + r * 2.1), (x + r * .85, z), (x, z - r * 1.1), (x - r * .85, z)], '#9fd8d8', .007)
    return A

def head_sdf(g, C, gap=0):
    if gap > .08:      # drop the jaw: stretch everything below the mouth downwards
        import copy; g = copy.copy(g); t = np.clip((C['mouth'][1] + .02 - g.z) / .14, 0, 1); g.z = g.z + gap * .62 * t * t * (3 - 2 * t)
    f = prof(g, C['w'], C['yf'], C['yb'], C['top'], C['bot'], 2.35); ex, ez, ew, eh = C['eye']; nt, nb, nl, nr = C['nose']; yn = -.31
    cw, cr = C['chin']; f = smin(f, ell(g, (0, C['yf'][1][1] + .045, .055), (cw, cr + .02, cr + .015)), .08)
    for s in (-1, 1):
        f = smin(f, ell(g, (s * ex, yn + .015, C['brow'][0] - .035), (ew * 1.2, .05, .035)), .08)                      # brow ridge
        f = smax(f, -ell(g, (s * ex, yn - .035, ez), (ew * 1.15, .055, .065)), .06); f = smin(f, ell(g, (s * ex, yn + .055, ez), (ew * .95, .055, .060)), .045)   # socket, eyeball
        f = smin(f, ell(g, (s * C['w'][3][1] * .66, yn + .06, ez - .15), (.09, .05 + C['cheek'], .055)), .10)              # cheekbone
    f = smin(f, cap(g, (0, yn + .015, nt + .02), (0, yn - nl + nr * .6, nb), .026, nr), .045)
    for s in (-1, 1): f = smin(f, ell(g, (s * nr * .95, yn - .025, nb - .008), (nr * .62, nr * .95, nr * .60)), .03)
    bare = f; ze, er = C['ear']; ears = None
    for s in (-1, 1):
        w = float(np.interp(ze, *zip(*C['w']))); a = ell(g, (s * (w + .015), .03, ze), (.05, er * .62, er), s * .16); ears = a if ears is None else np.minimum(ears, a); a = smax(a, -ell(g, (s * (w + .058), -.005, ze + .012), (.032, er * .36, er * .60)), .02); f = smin(f, a, .03)
    return smin(f, cap(g, (0, .09, .16), (0, .06, -.32), C['neck'], C['neck'] * 1.08), .06), bare, ears

def hair(g, C, f):
    """hair volume = head shell above a hairline, plus the style's masses"""
    n = C['name']; x, y, z = np.abs(g.x), g.y, g.z
    if n == 'MAX':   # swept quiff
        line = np.minimum(np.maximum(.80 - 1.9 * np.maximum(y + .24, 0), .36), 9); line = np.where(y > .06, np.maximum(line - 2.2 * (y - .06), .12), line); h = np.maximum(f - .022, line - z)
        h = smin(h, ell(g, (.05, -.15, 1.00), (.28, .20, .105), -.20), .09); return smin(h, ell(g, (-.02, .05, .95), (.27, .28, .10)), .08)
    if n == 'BIGRON':  # bald on top, hair round the back and sides
        line = np.where(y > .04, np.maximum(.42 - 2.0 * (y - .04), .16), .46); h = smax(f - .030, np.maximum(line - z, -(y - .02)), .03)
        for dy, dz, q in ((.02, .50, .085), (.05, .42, .080), (.10, .54, .10), (.13, .42, .10), (.20, .50, .11), (.24, .38, .10)): h = smin(h, np.sqrt((x - .345 + .35 * np.maximum(dy - .08, 0)) ** 2 + (y - dy) ** 2 + (z - dz) ** 2) - q * .82, .03)
        return smax(h, z - .67, .03)
    if n == 'DALE':    # mop of curls
        line = np.maximum(.79 - 2.0 * np.maximum(y + .2, 0), .40); line = np.where(y > .06, np.maximum(line - 2.2 * (y - .06), .16), line); h = np.maximum(f - .022, line - z); r = np.random.default_rng(11)
        for i in range(46):
            t = r.uniform(0, 6.283); u = r.uniform(.05, 1) ** .5; px, py = .31 * u * math.cos(t), .04 + .33 * u * math.sin(t); pz = .78 + .30 * math.sqrt(max(1 - u * u * .93, 0)) - .10 * (py > .1) * u
            q = r.uniform(.075, .105); h = smin(h, ell(g, (px, py, pz), (q, q, q)), .018)
        return h
    # PRIYA: sleek centre parting into a high bun
    line = np.maximum(.86 - .80 * x - 1.5 * np.maximum(y + .22, 0), .42); line = np.where(y > .06, np.maximum(line - 2.2 * (y - .06), .14), line); h = np.maximum(f - .026, line - z); h = smax(h, -cap(g, (0, -.5, .80), (0, .1, 1.09), .008, .010), .02)
    b = ell(g, (0, .16, 1.17), (.185, .175, .155)); return smin(h, b, .015)

def hair_col(C):
    c, k = rgb(C['hair']), C['name']; hi = np.clip(c * 1.55 + .10, 0, 1)
    def fn(p, n):
        x, y, z = p.T
        if k == 'DALE': a = 3.2 * np.sin(11 * x + 2) + 2.6 * np.sin(13 * z + 5 * y); v = np.sin(46 * (x * np.cos(a * .5) + z * np.sin(a * .5)) + 5 * y) * .97
        elif k == 'MAX': v = np.where(z > .80, np.sin(85 * (x + .55 * (z - .8) + 1.3 * (z - .95) ** 2 * 3)), np.sin(90 * (y + .35 * z)))
        elif k == 'PRIYA': v = np.where(z > 1.045, np.sin(80 * (z - .5 * x + 2 * x * x)), np.sin(26 * np.arctan2(x, .35 + np.abs(1.05 - z)) * 1.6))
        else: v = np.sin(120 * (z + .5 * y))
        w = np.sin(23 * x + 31 * z + 17 * y) * .10; t = (v > .80 + w)[:, None]; d = (v < -.88 + w)[:, None]; return np.where(d, INK, np.where(t, hi, c)).astype(np.float32)
    return fn

def torso_art(C):
    A = Art(-1.0, 1.0, -1.9, .1, C['suit'], 620); n = C['name']; sh, dp, wst, bel = C['body']; nk = C['neck']
    def btn(x, z, h=None, r=.020): A.dot(x, z, r, h, line=.008)
    if n in ('MAX', 'PRIYA'):
        v = -1.02 if n == 'MAX' else -.98
        for x in np.arange(-.96, .97, .066):
            if n == 'MAX': A.c.set_line_width(.007); A.col(C['dark']); A.path([(x * .9, 0), (x, -1.9)], False); A.c.stroke()
        A.fill([(-nk * 1.25, .1), (nk * 1.25, .1), (nk * 1.2, -.15), (0, v), (-nk * 1.2, -.15)], C['shirt'], curved=False)
        if n == 'MAX':
            for x in (-.10, -.065, .065, .10): A.ink([(x, -.2), (x * .5, v + .22)], .006, 1, .2)
            for z in (-.42, -.58, -.74): btn(0, z, '#2a2226', .015)
        else:
            for k in range(3): A.ink([(-.10, -.16 - .055 * k), (0, -.19 - .055 * k), (.10, -.16 - .055 * k)], .006)
            A.ink([(-.095, -.20), (0, -.40), (.095, -.20)], .009, 1, 1, '#d8a02a'); A.dot(0, -.43, .030, '#cf4a3a', line=.008)
        for s in (-1, 1):
            A.fill([(s * nk * 1.0, -.05), (s * nk * 1.5, -.10), (s * (sh * .56), -.40), (s * (sh * .42), -.465), (s * (sh * .52), -.52), (s * .012, v - .03), (s * nk * 1.05, -.24)], C['dark'], .013, False)
        A.ink([(.012, v), (.03, v - .4), (.10, -1.9)], .013, 1, 1); [btn(.055, v - .09 - k * .19, C['dark']) for k in range(2)]
        A.fill([(.23, -.60), (.40, -.575), (.40, -.61), (.23, -.635)], C['dark'], .008, False)
        if n == 'MAX': A.fill([(.245, -.60), (.265, -.50), (.30, -.555), (.335, -.485), (.385, -.58)], '#f2b92a', .009, False)
    elif n == 'BIGRON':   # chunky zip cardigan over a shirt
        A.fill([(-nk * 1.1, .1), (nk * 1.1, .1), (nk * .85, -.2), (0, -.50), (-nk * .85, -.2)], C['shirt'], .012, False); A.ink([(0, -.2), (0, -.5)], .008, 1, 1); btn(0, -.36, '#f6f0dc', .016)
        for x in np.arange(-.96, .97, .085): A.ink([(x, -1.9), (x, -1.62)], .009, 1, .6)
        A.ink([(-1, -1.61), (0, -1.66), (1, -1.61)], .012, 1, 1)
        for s in (-1, 1): A.fill([(s * nk * .95, .02), (s * nk * 1.4, -.04), (s * nk * 1.05, -.30), (0, -.58), (0, -.50), (s * nk * .8, -.22)], C['dark'], .012, False)
        A.ink([(0, -.56), (.02, -1.2), (0, -1.9)], .022, 1, 1); [btn(.045, -.72 - .22 * k, '#e6b23a', .028) for k in range(5)]
        for s in (-1, 1): A.fill([(s * .24, -1.22), (s * .50, -1.20), (s * .52, -1.50), (s * .25, -1.52)], C['suit'], .012, False); A.ink([(s * .24, -1.27), (s * .505, -1.25)], .010, 1, 1)
        for z in (-.55, -.62): A.ink([(-1, z), (-.35, z - .03), (-.06, z - .05)], .035, 1, 1, '#e6b23a'); A.ink([(1, z), (.35, z - .03), (.06, z - .05)], .035, 1, 1, '#e6b23a')
    else:                 # DALE: argyle sweater vest, shirt, skinny tie
        q = .125
        for i in range(-8, 9):
            for j in range(-1, 9):
                if (i + j) % 2 == 0: x, z = i * q, -.25 - j * q * 1.45; A.fill([(x, z + q * 1.45), (x + q, z), (x, z - q * 1.45), (x - q, z)], C['dark'] if j % 2 else '#e2a42c', .007, False)
        for s in (-1, 1): [A.ink([(s * (i * q * 2 - 1.2), 0.1), (s * (i * q * 2 - 1.2 + 2 / 1.45), -1.9)], .005, 1, 1, '#f3e9c8') for i in range(-6, 10)]
        A.fill([(-nk * 1.7, .1), (nk * 1.7, .1), (nk * 1.6, -.12), (0, -.72), (-nk * 1.6, -.12)], C['shirt'], .012, False)
        A.fill([(-.035, -.17), (.035, -.17), (.05, -.62), (0, -.72), (-.05, -.62)], '#a8382c', .010, False); A.fill([(-.045, -.115), (.045, -.115), (.028, -.19), (-.028, -.19)], '#a8382c', .010, False)
        for s in (-1, 1): A.ink([(s * nk * 1.75, .05), (s * nk * 1.7, -.13), (0, -.76)], .034, 1, 1, C['dark'], curved=False)
        A.ink([(-1, -1.60), (1, -1.60)], .014, 1, 1); [A.ink([(x, -1.9), (x, -1.6)], .008, 1, 1) for x in np.arange(-.96, .97, .05)]
    return A

POSE = dict(  # elbow, wrist (relative to shoulder, x outward), hand shape
 down=((.10, .04, -.52), (.13, -.10, -.98), 'relax'), hip=((.40, .10, -.40), (.10, -.18, -.72), 'fist'), present=((.34, -.10, -.42), (.72, -.42, -.18), 'open'), point=((.20, -.28, -.42), (.24, -.84, -.24), 'point'),
 mic=((.14, -.14, -.52), (-.20, -.46, -.36), 'mic'), up=((.44, -.05, -.02), (.42, -.18, .46), 'open'), cheeks=((.20, -.26, -.36), (-.14, -.44, .10), 'open'), cross=((.12, -.18, -.50), (-.52, -.40, -.42), 'fist'), clasp=((.12, -.10, -.52), (-.24, -.42, -.62), 'fist'))

def unit(v): v = np.array(v, float); return v / (np.linalg.norm(v) + 1e-9)
def grid(pts, pad, h): p = np.array(pts); return G(p.min(0) - pad, p.max(0) + pad, h)

def hand(S, M, C, w, d, s, shape, k, key=None):
    d = unit(d); up = np.array((0, 0, 1.)) if abs(d[2]) < .8 else np.array((0, -1., 0)); side = unit(np.cross(d, up)) * s; nrm = unit(np.cross(side, d)); side = side if shape != 'open' else side
    w = np.array(w); P = lambda a, b, c: w + k * (a * d + b * side + c * nrm)
    def hm():
        g = grid([P(a, b, c) for a in (-.05, .42) for b in (-.17, .17) for c in (-.16, .16)], .02, .0085)
        f = smin(cap(g, P(.0, 0, 0), P(.08, 0, 0), .058 * k, .066 * k), smin(cap(g, P(.10, -.045, 0), P(.15, -.045, 0), .052 * k, .046 * k), cap(g, P(.10, .045, 0), P(.15, .045, 0), .052 * k, .046 * k), .03), .04)
        for i in range(4):
            b = -.072 + .048 * i; L = (.13, .155, .15, .115)[i]; r = .026 * k; fan = (b * .55) if shape == 'open' else 0
            curl = {'relax': .55, 'open': .06, 'fist': 1.0, 'mic': 1.0, 'point': 0.0 if i == 0 else 1.0}[shape]
            a0 = P(.165, b, 0); t1 = curl * 1.45; a1 = P(.165 + L * .5 * math.cos(t1), b + fan, -L * .5 * math.sin(t1)); t2 = curl * 3.0; a2 = P(.165 + L * (.5 * math.cos(t1) + .5 * math.cos(t2)), b + fan * 1.8, -L * .5 * (math.sin(t1) + math.sin(t2)))
            f = smin(f, np.minimum(cap(g, a0, a1, r * 1.05, r), cap(g, a1, a2, r, r * .86)), .006)
        th = (P(.02, -.05, -.01), P(.10, -.125, -.03), P(.18, -.145, -.03)) if shape in ('open', 'relax') else (P(.03, -.05, -.02), P(.11, -.105, -.06), P(.16, -.045, -.10))
        f = smin(f, np.minimum(cap(g, th[0], th[1], .036 * k, .030 * k), cap(g, th[1], th[2], .030 * k, .024 * k)), .02); return mesh(g, f)
    S.add(hm, M, flat(C['skin']), hatch=.8, key=key, dz=.035, crease=.1); return P

HS = {'BIGRON': 1.28, 'PRIYA': .88}
FACES = {}
def face(C, e):
    k = (C['name'], C.get('soot', 0), tuple(sorted((a, round(float(b), 2)) for a, b in e.items())))
    if k not in FACES:
        if len(FACES) > 90: FACES.pop(next(iter(FACES)))
        FACES[k] = face_art(C, e).sampler(C['skin'], -.02)
    return FACES[k]
STAT = {}
def cutz(g): return .79 - .21 * g.x                                              # the plane the blade cuts along
def bald(hc, C):
    """hair colour with a clean shaved circle on the cut face"""
    def fn(p, n):
        o = np.array(hc(p, n), np.float32); r = np.sqrt((p[:, 0] / .235) ** 2 + ((p[:, 1] + .01) / .27) ** 2); top = p[:, 2] > .79 - .21 * p[:, 0] - .02
        o[top & (r < 1)] = rgb(C['skin']); o[top & (np.abs(r - 1) < .05)] = INK; return o
    return fn
def quiff(S, M):
    """the piece of Max's hair that came off, in his head space"""
    C = dict(CAST['MAX'], name='MAX')
    def qm(): g = G((-.60, -.66, .56), (.60, .52, 1.42), .0115); f, b, r = head_sdf(g, C); return mesh(g, np.maximum(hair(g, C, b), cutz(g) - g.z))
    S.add(qm, M, hair_col(C), key=('quiff',))
def character(S, name, loc=(0, 0, 0), yaw=0, scale=1.0, expr='neutral', L='down', R='down', head=(0, 0, 0), legs=True, lean=(0, 0), bust=False, over=None, dance=None, base=None, stretch=1.0, hm=None):
    """head = (yaw, nod, tilt) degrees; L/R are the figure's screen-right / screen-left arms"""
    C = dict(CAST[name], name=name, **(over or {})) if not over else {**CAST[name], 'name': name, **over}; e = EXPR[expr] if isinstance(expr, str) else expr
    M = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Scale(scale, 4); foot = Matrix.Translation((0, 0, FEET + 1)); M = M @ foot @ Matrix.Rotation(math.radians(lean[0]), 4, 'X') @ Matrix.Rotation(math.radians(lean[1]), 4, 'Y') @ foot.inverted()
    if base is not None: M = base
    MF = M                                          # feet stay on the floor; hips, torso and head move
    if dance:                                       # dict(drop, hx, hy, bend, twist, side, steps=((dx, dy, lift), (dx, dy, lift)))
        dn = dict(drop=0, hx=0, hy=0, bend=0, twist=0, side=0, steps=((0, 0, 0), (0, 0, 0))); dn.update(dance); hipz = -1.62
        M = M @ Matrix.Translation((dn['hx'], dn['hy'], hipz - dn['drop'])) @ Matrix.Rotation(math.radians(dn['twist']), 4, 'Z') @ Matrix.Rotation(math.radians(dn['side']), 4, 'Y') @ Matrix.Rotation(math.radians(dn['bend']), 4, 'X') @ Matrix.Translation((0, 0, -hipz))
    kz = stretch; MZ = M @ Matrix.Diagonal((1, 1, kz, 1)); MS = M @ Matrix.Translation((0, 0, FEET * (kz - 1)))      # the rack: body scales, head, hands and shoes do not
    S.anchor = tuple(M @ Vector((0, 0, 0))); piv = Vector((0, .06, -.02)); H = (M if hm is None else hm) @ Matrix.Translation(piv) @ Matrix.Rotation(math.radians(head[0]), 4, 'Z') @ Matrix.Rotation(math.radians(head[1]), 4, 'X') @ Matrix.Rotation(math.radians(head[2]), 4, 'Y') @ Matrix.Translation(-piv)
    gap = round(e.get('gap', 0), 2) if e.get('gap', 0) > .08 else 0
    stub, flat_ = C.get('stub'), C.get('flat')      # stub: no neck under the head; flat: the guillotine took the top off his hair
    def hs(): g = G((-.60, -.66, -.34), (.60, .52, 1.42), .0115); return g, head_sdf(g, C, gap)
    def hdm():
        g, (f, b, r) = hs()
        if stub: f = np.maximum(f, np.minimum(-.02 - g.z, g.y + .16))
        return mesh(g, np.maximum(f, g.z - cutz(g) + .012) if flat_ else f)
    def rm(): g, (f, b, r) = hs(); h = smax(hair(g, C, b), -(r - .012), .015); return mesh(g, np.maximum(h, g.z - cutz(g)) if flat_ else h)
    if (name, 'hc') not in STAT: STAT[name, 'hc'] = hair_col(C); STAT[name, 'tc'] = torso_art(C).sampler(C['suit'], .02)
    S.head = S.add(hdm, H, face(C, e), hatch=.95, key=('head', name, gap, stub, flat_)); S.add(rm, H, bald(STAT[name, 'hc'], C) if flat_ else STAT[name, 'hc'], key=('hair', name, flat_))
    sh, dp, ws, bel = C['body']; sz = -.43 - 1.1 * (C['arm'] - .12); nk = C['neck']; bot = -.52 if bust else -1.62 if name == 'DALE' else -1.74; b0 = -1.62 if name == 'DALE' else -1.74
    def tm():
        g = G((-sh - .3, -.75, bot - .05), (sh + .3, .55, .02), .017)
        f = prof(g, [(b0, ws * 1.08), (-1.45, ws * 1.06), (-1.15, ws), (-.7, sh * .92), (-.4, sh), (0, sh)], [(b0, -dp * 1.0), (-1.15, -dp - bel), (-.7, -dp * 1.05 - bel * .4), (-.3, -dp * .8), (0, -dp * .6)], [(b0, dp), (-.7, dp), (0, dp * .7)], (-.42, -.13), (b0 + .06, b0 - .2), 2.6)
        f = smin(f, cap(g, (0, .05, -.18), (0, .06, -.12), nk * 1.5, nk * 1.25), .16)
        if C.get('fem'): f = smin(f, ell(g, (0, -dp * .72, -.62), (sh * .60, .17, .17)), .14)
        return mesh(g, np.maximum(f, bot - g.z))
    S.add(tm, MZ, STAT[name, 'tc'], key=('torso', name, bust))
    def cm():
        g = G((-.4, -.4, -.24), (.4, .5, .12), .010); rr = np.sqrt(g.x ** 2 + (g.y - .055) ** 2) - (nk * 1.16 + .018 + .10 * np.maximum(-.08 - g.z, 0)); f = np.maximum(np.abs(rr) - .017, np.maximum(g.z + .015 - .25 * (g.y - .05), -.22 - g.z))
        return mesh(g, np.maximum(f, -(np.abs(g.x) - .02 + g.z * .55 + 10 * (g.y > 0)) * .8) if name in ('MAX', 'DALE') else f)
    S.add(cm, M, flat(C['shirt']), hatch=.7, bend=.15, key=('collar', name))
    if name == 'MAX':
        def bm():
            y = -nk * 1.16 - .03; g = G((-.30, y - .12, -.30), (.30, y + .14, .04), .0085); f = ell(g, (0, y - .035, -.125), (.038, .035, .042))
            for s in (-1, 1): X = s * g.x; f = np.minimum(f, smax(smax(np.abs(g.z + .125) - (.030 + .27 * X), np.abs(g.y - y + .015) - .035, .02), np.maximum(X - .215, .02 - X), .03))
            return mesh(g, f)
        def bow(p, n): x = np.abs(p[:, 0]); a = (np.abs(p[:, 2] + .125) - .10 * x) * 90; c = np.broadcast_to(rgb('#f2b92a'), (len(p), 3)).copy(); c[(x > .05) & (x < .13) & (np.abs(np.sin(a * .5)) < .16)] = INK; return c
        S.add(bm, M, bow, hatch=.9, key=('bow',))
    MA = M @ Matrix.Translation((0, 0, sz * (kz - 1)))
    ar = C['arm']; sleeve = C['shirt'] if name == 'DALE' else C['suit']; st = rgb(C['dark']); sl = rgb(sleeve); out = {}
    for s, pn in ((1, L), (-1, R)):
        if pn is None: continue
        el, wr, shp = POSE[pn] if isinstance(pn, str) else pn; el = tuple(round(v * 50) / 50 for v in el); wr = tuple(round(v * 50) / 50 for v in wr); kk = (name, s, el, wr)
        a = np.array((s * (sh - ar * .80), .02, sz)); b = a + np.array((s * el[0], el[1], el[2])); c = a + np.array((s * wr[0], wr[1], wr[2])); d = unit(c - b); c0 = c - d * .06; cr = ar * .66
        def am(): g = grid([a, b, c], ar * 1.6, .015); f = smin(cap(g, a, b, ar * 1.12, ar * .92), cap(g, b, c0, ar * .92, ar * .74), .05); return mesh(g, np.maximum(f, (g.x - c0[0]) * d[0] + (g.y - c0[1]) * d[1] + (g.z - c0[2]) * d[2]))
        def um(): g = grid([c0 - d * .04, c], cr * 1.7, .011); q = (g.x - c[0]) * d[0] + (g.y - c[1]) * d[1] + (g.z - c[2]) * d[2]; return mesh(g, np.maximum(np.maximum(cap(g, c0 - d * .1, c + d * .1, cr, cr), q), -q - .12))
        def scol(p, n, a=a):
            o = np.broadcast_to(sl, (len(p), 3)).copy()
            if name == 'MAX': o[np.abs((((p[:, 0] - a[0]) + .3 * p[:, 1]) / .066 + .5) % 1 - .5) < .055] = st
            if name == 'BIGRON': o[(np.abs(p[:, 2] + .58) < .018) | (np.abs(p[:, 2] + .65) < .018)] = rgb('#e6b23a')
            return o
        S.add(am, MA, scol, key=('arm', 'a') + kk); S.add(um, MA, flat(C['shirt'] if name != 'BIGRON' else C['dark']), hatch=.7, bend=.15, key=('arm', 'c') + kk)
        P = hand(S, MA, C, c - d * .02, d, s, shp, HS.get(name, 1.02), key=('arm', 'h', shp) + kk); out[s] = P
        if shp == 'mic':
            p0, u = P(.19, 0, -.055), unit((0, -.12, 1)); q = p0 + u * .27
            def grille(p, n, q=q): o = np.broadcast_to(rgb('#c9c2a8'), (len(p), 3)).copy(); v = p - q; o[(np.abs(np.sin(75 * (v[:, 0] + v[:, 2]))) < .25) | (np.abs(np.sin(75 * (v[:, 0] - v[:, 2]))) < .25)] = INK; return o
            def m1(): g = grid([p0 - u * .22, p0 + u * .34], .1, .010); return mesh(g, cap(g, p0 - u * .20, p0 + u * .20, .026, .036))
            def m2(): g = grid([q], .11, .009); return mesh(g, ell(g, q, (.070, .070, .078)))
            S.add(m1, MA, flat('#2a2226'), key=('arm', 'm1') + kk); S.add(m2, MA, grille, hatch=.7, key=('arm', 'm2') + kk)
    if legs and not bust and dance:
        lr = C['legs']; hc = np.array((dn['hx'], dn['hy'], hipz - dn['drop'])); LG = []; tw = math.radians(dn['twist'])
        for s, (dx, dy, lift) in zip((-1, 1), dn['steps']):
            x = ws * .52; hp = hc + np.array((s * x * math.cos(tw), s * x * math.sin(tw), 0)); an = np.array((s * (x + .03) + dx, dy, FEET + .10 + lift)); v = an - hp; D = np.linalg.norm(v); th, sn = .74, .74
            Dc = min(D, th + sn - .004); h = math.sqrt(max(th ** 2 - (Dc / 2) ** 2, 0)); u = v / D; f = np.array((s * .34, -1., 0)); f = f - u * np.dot(f, u); f /= np.linalg.norm(f); LG.append((hp, hp + v * .5 + f * h, an))
        def lm():
            g = grid([p for l in LG for p in l] + [hc - .1, hc + .1], .30, .019); f = None
            for a, b, c in LG: q = smin(cap(g, a, b, lr * 1.18, lr * .95), cap(g, b, c, lr * .95, lr * .84), .05); f = q if f is None else np.minimum(f, q)
            return mesh(g, smin(f, ell(g, tuple(hc + np.array((0, 0, .02))), (ws * .96, dp * .96, .21)), .08))
        S.add(lm, MF, flat(C['pants']))
        for s, (dx, dy, lift) in zip((-1, 1), dn['steps']):
            x = ws * .52 + .03
            def fm(): g = G((-.2 + s * x, -.52, FEET - .02), (.2 + s * x, .25, FEET + .26), .013); q = smin(ell(g, (s * x, -.24, FEET + .07), (.115, .20, .095)), ell(g, (s * x, .04, FEET + .10), (.10, .14, .12)), .08); return mesh(g, np.maximum(q, FEET - g.z))
            S.add(fm, MF @ Matrix.Translation((dx, dy, lift)), flat(C['shoe']), key=('shoe', name, s))
    elif legs and not bust:
        lr = C['legs']
        def lm():
            g = G((-ws - .25, -.45, FEET + .06), (ws + .25, .45, bot + .35), .018); f = None
            for s in (-1, 1): x = ws * .52; q = smin(cap(g, (s * x, 0, bot + .1), (s * (x + .02), -.02, -2.35), lr * 1.18, lr * .92), cap(g, (s * (x + .02), -.02, -2.35), (s * (x + .03), .02, FEET + .06), lr * .92, lr * .84), .04); f = q if f is None else np.minimum(f, q)
            return mesh(g, np.maximum(smin(f, ell(g, (0, 0, bot + .05), (ws * .98, dp * .98, .22)), .06), FEET + .13 - g.z))
        def pcol(p, n): o = np.broadcast_to(rgb(C['pants']), (len(p), 3)).copy(); k = (np.abs(np.abs(p[:, 0]) - ws * .52 - .015) < .007) & (p[:, 1] < 0) & (p[:, 2] < bot - .12); o[k] = INK; return o
        S.add(lm, MZ, pcol, key=('legs', name))
        for s in (-1, 1):
            x = ws * .52 + .03
            def fm(): g = G((-.2 + s * x, -.52, FEET - .02), (.2 + s * x, .25, FEET + .26), .013); q = smin(ell(g, (s * x, -.24, FEET + .07), (.115, .20, .095)), ell(g, (s * x, .04, FEET + .10), (.10, .14, .12)), .08); return mesh(g, np.maximum(q, FEET - g.z))
            S.add(fm, MS, flat(C['shoe']), key=('shoe', name, s))
    S.anchor = (0, 0, 0); return dict(M=M, H=H, top=tuple(H @ Vector((0, 0, 1.36 if name == 'PRIYA' else 1.2))))

def room(S, wall='#dfdabb', x=9):
    S.block((0, 2.0, 2), (x, .05, 6), wall, hatch=.95); S.block((0, 1.93, FEET + .75), (x, .03, .75), '#b9c7b6', hatch=.9)
    S.block((0, 1.88, FEET + 1.52), (x, .07, .05), '#a7b7a6', hatch=.9); S.block((0, 1.89, FEET + .13), (x, .05, .13), '#a7b7a6', hatch=.9)
    for i in range(-8, 9): S.block((i * 1.25, 1.90, FEET + .82), (.50, .012, .50), '#c6d2c2', hatch=.9)
    def boards(p, n): c = np.broadcast_to(rgb('#c79f68'), (len(p), 3)).copy(); u = p[:, 0] / .62; c *= (.94 + .09 * (np.floor(u) * .618 % 1))[:, None]; c[np.abs(u % 1 - .5) > .486] = INK; c[(np.abs((p[:, 1] / 3.1 + np.floor(u) * .37) % 1 - .5) > .4965)] = INK; return c
    S.block((0, -3, FEET - .05), (x, 5, .05), boards, hatch=.95)

if __name__ == '__main__':
    out = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else 'lineup'; ex = sys.argv[3] if len(sys.argv) > 3 else None; S = Scene(); room(S)
    if mode == 'lineup':
        for n, x, y, e, l, r, h in (('MAX', -2.75, -5, 'grin', 'present', 'mic', (6, 0, 4)), ('BIGRON', -.62, 0, 'angry', 'hip', 'down', (0, 0, 0)), ('DALE', 1.0, 0, 'worry', 'clasp', 'clasp', (-8, 0, -5)), ('PRIYA', 2.4, 6, 'smug', 'down', 'hip', (6, 0, 4))): character(S, n, (x, 0, 0), y, 1, e, l, r, h)
        S.camera((0, -11.5, -.5), (0, 0, -.88), 56, 1920, 1200)
    else:
        P = dict(MAX=('grin', 'down', 'mic', (0, 0, 3)), BIGRON=('angry', 'down', 'down', (0, 0, 0)), DALE=('worry', 'down', 'down', (0, 0, -4)), PRIYA=('smug', 'down', 'down', (0, 0, 3)))[mode]
        character(S, mode, (0, 0, 0), 10, 1, ex or P[0], P[1], P[2], P[3], legs=False); S.camera((0, -6, .32), (0, 0, .12), 78, 810, 1000)
    S.render(out, **(dict(period=4.4, weight=2.1) if mode == 'lineup' else {}))
