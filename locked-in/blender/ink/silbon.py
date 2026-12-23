"""El Silbon, the Whistler: twice the height of anybody, wide straw hat, sack of bones on his back. Plus Dale's dachshund and the big sack.
His space: feet at z = 0, facing -y, about 6.6 tall."""
from cast import *
from studio import tubes
SKIN, SHIRT, PANT, STRAW, SACK = '#b9c4ae', '#4a4a5c', '#2f3040', '#c9a24e', '#a5835a'
HANG = ((.62, .02, 3.55), (.66, -.22, 2.45)); REACH = ((.62, -.55, 4.30), (.35, -1.45, 4.35)); HOLD = ((.70, -.20, 4.20), (.42, .20, 4.95)); UP = ((.85, -.10, 5.0), (.80, -.35, 6.1)); LOOM = ((.95, -.35, 4.65), (.80, -1.05, 5.15)); FLAIL = ((1.0, -.1, 5.0), (1.45, -.2, 5.8)); WAVE = ((.85, -.2, 4.2), (1.0, -.45, 5.1))
def facefn(o_):
    def fn(p, n):
        x, y, z = p.T; o = np.broadcast_to(rgb(SKIN), (len(p), 3)).copy(); f = y < -.02; ax = np.abs(x)
        o[f & (((ax - .115) / .085) ** 2 + ((z - .06) / .105) ** 2 < 1)] = rgb('#17121a')
        o[f & (np.abs(np.sqrt((x / .062) ** 2 + ((z + .255) / .062) ** 2) - 1) < .30)] = INK; o[f & ((x / .05) ** 2 + ((z + .255) / .05) ** 2 < 1)] = rgb('#17121a')
        for s in (0, 1, 2): o[f & (np.abs(ax - .175 + .16 * (z + .10) + .02 * s) < .006) & (z < -.08 - .03 * s) & (z > -.26 + .03 * s)] = INK
        o[f & (np.abs(np.abs(x) - .09 - .5 * np.abs(z + .255)) < .006) & (np.abs(z + .255) < .05)] = INK; return o
    return fn
def rags(base, dark):
    def fn(p, n): o = np.broadcast_to(rgb(base), (len(p), 3)).copy(); a = np.arctan2(p[:, 0], -p[:, 1]); o[np.abs((a * 3.2 + .35 * np.sin(p[:, 2] * 4)) % 1 - .5) < .035] = rgb(dark); o[(np.abs(p[:, 0] - .20) < .10) & (np.abs(p[:, 2] - 3.75) < .11)] = rgb('#7a5a48'); return o
    return fn
def burlap(p, n): o = np.broadcast_to(rgb(SACK), (len(p), 3)).copy(); o[(np.abs(np.sin(p[:, 0] * 34 + p[:, 2] * 34)) < .10) | (np.abs(np.sin(p[:, 0] * 34 - p[:, 2] * 34)) < .10)] = rgb('#7d6040'); return o
def bone(S, M, L=.5):
    S.add(lambda: mesh(G((-.2, -.15, -.2), (.2, .15, L + .2), .018), np.minimum.reduce([cap(G((-.2, -.15, -.2), (.2, .15, L + .2), .018), (0, 0, 0), (0, 0, L), .05, .05)] + [ell(G((-.2, -.15, -.2), (.2, .15, L + .2), .018), (s * .06, 0, z), (.085, .07, .085)) for s in (-1, 1) for z in (-.02, L + .02)])), M, flat('#f1e9cf'), key=('bone', L))
def silbon(S, base, L=HOLD, R=HANG, head=(0, 0, 0), sack=(.42, .62, 4.15), hunch=0, step=0, glow=1.0, sackrot=0):
    """L: his arm on screen right, R: on screen left; each (elbow, hand) with x measured outwards. hunch: 0 upright .. 1 bent over you"""
    q0 = len(S.parts); B = base; S.anchor = tuple(B @ Vector((0, 0, 3.5))); hb = Matrix.Translation((0, 0, 2.9)) @ Matrix.Rotation(math.radians(34 * hunch), 4, 'X') @ Matrix.Translation((0, 0, -2.9)); U = B @ hb; st = round(step * 20) / 20
    def legs():
        g = G((-.55, -.75, -.02), (.55, .75, 3.15), .026); f = None
        for s in (-1, 1): y = s * st; k = (s * .23, -.10 + .4 * y, 1.55 + .1 * abs(st)); q = smin(cap(g, (s * .15, 0, 3.0), k, .15, .105), cap(g, k, (s * .24, .04 + y, .22), .105, .085), .05); f = q if f is None else np.minimum(f, q)
        return mesh(g, np.maximum(f, .30 + .06 * np.sin(g.x * 40) - g.z))
    S.add(legs, B, rags(PANT, '#1d1d28'), key=('slegs', st))
    for s in (-1, 1): S.add(lambda s=s: mesh(G((s * .24 - .2, -.55, -.02), (s * .24 + .2, .3, .55), .02), smin(cap(G((s * .24 - .2, -.55, -.02), (s * .24 + .2, .3, .55), .02), (s * .24, .04, .45), (s * .24, .04, .1), .06, .07), cap(G((s * .24 - .2, -.55, -.02), (s * .24 + .2, .3, .55), .02), (s * .24, .06, .08), (s * .27, -.38, .06), .075, .06), .05)), B @ Matrix.Translation((0, s * st, 0)), flat(SKIN), key=('sfoot', s))
    def torso():
        g = G((-.75, -.55, 2.35), (.75, .55, 5.05), .024); w = np.interp(g.z.ravel(), (2.35, 2.9, 3.9, 4.55, 4.85, 5.05), (.46, .34, .34, .50, .42, .10)).astype(np.float32).reshape(g.z.shape); d = w * .62; f = (np.sqrt((g.x / w) ** 2 + (g.y / d) ** 2) - 1) * d; a = np.arctan2(g.x, -g.y); return mesh(g, np.maximum(f, 2.55 + .16 * np.abs(np.sin(a * 4.5)) - g.z))
    S.add(torso, U, rags(SHIRT, '#2f2f3e'), key=('storso',))
    for s, P in ((1, L), (-1, R)):
        e, h = [np.array((s * round(q[0] * 25) / 25, round(q[1] * 25) / 25, round(q[2] * 25) / 25)) for q in P]; a = np.array((s * .42, .0, 4.62)); k = ('sarm', s, *e, *h); d = unit(h - e)
        def am(): g = grid([a, e, h], .22, .022); return mesh(g, np.maximum(smin(cap(g, a, e, .135, .10), cap(g, e, h - d * .15, .10, .115), .05), (g.x - h[0]) * d[0] + (g.y - h[1]) * d[1] + (g.z - h[2]) * d[2] + .20))
        def hm():
            u = unit(np.cross(d, (0, 1, .3))); g = grid([h - d * .3, h + d * .6], .30, .015); f = smin(cap(g, h - d * .30, h, .055, .06), ell(g, h + d * .04, (.10, .09, .10)), .05)
            for i in range(4): b = h + d * .08 + u * (.055 * (i - 1.5)); m = b + d * .20 + u * (.035 * (i - 1.5)); f = smin(f, np.minimum(cap(g, b, m, .028, .024), cap(g, m, m + d * .20 + np.array((0, -.06, -.05)), .024, .010)), .02)
            return mesh(g, f)
        S.add(am, U, rags(SHIRT, '#2f2f3e'), key=k + ('a',)); S.add(hm, U, flat(SKIN), key=k + ('h',))
    H = U @ Matrix.Translation((0, -.06, 5.42)) @ Matrix.Rotation(math.radians(-30 * hunch), 4, 'X') @ Matrix.Rotation(math.radians(head[0]), 4, 'Z') @ Matrix.Rotation(math.radians(head[1]), 4, 'X') @ Matrix.Rotation(math.radians(head[2]), 4, 'Y') @ Matrix.Translation((0, 0, .12)) @ Matrix.Scale(1.30, 4)
    def hd(): g = G((-.42, -.60, -.75), (.42, .42, .50), .016); f = smin(ell(g, (0, 0, .08), (.27, .29, .36)), ell(g, (0, -.07, -.24), (.17, .20, .22)), .14); f = smin(f, cap(g, (0, -.26, .02), (0, -.44, -.13), .035, .045), .05); f = smax(f, -ell(g, (.115, -.33, .06), (.075, .09, .09)), .03); f = smax(f, -ell(g, (-.115, -.33, .06), (.075, .09, .09)), .03); f = smin(f, ell(g, (0, -.265, -.255), (.075, .06, .075)), .03); return mesh(g, f)
    S.add(lambda: mesh(G((-.25, -.4, 4.6), (.25, .35, 5.6), .02), cap(G((-.25, -.4, 4.6), (.25, .35, 5.6), .02), (0, .02, 4.75), (0, -.03, 5.42), .15, .11)), U, flat(SKIN), key=('sneck',))
    S.add(hd, H, facefn(0), key=('shead',), hatch=.42)
    if glow > 0: [S.add(lambda: mesh(G((-1.1,) * 3, (1.1,) * 3, .11), ell(G((-1.1,) * 3, (1.1,) * 3, .11), (0, 0, 0), (1, 1, 1))), H @ Matrix.Translation((s * .115, -.262, .06)) @ Matrix.Scale(.042, 4), flat('#ffe27a'), key=('ball',), hatch=0, glow=1.0) for s in (-1, 1)]
    def hat():
        g = G((-1.12, -1.12, -.14), (1.12, 1.12, .62), .026); r = np.sqrt(g.x ** 2 + g.y ** 2); br = np.maximum(np.abs(g.z - .05 * np.cos(2 * np.arctan2(g.y, g.x)) * r - .10 * np.maximum(r - .8, 0)) - .028, r - 1.05 + .02 * np.sin(np.arctan2(g.y, g.x) * 17)); cr = np.maximum(ell(g, (0, 0, .12), (.36, .38, .40)), -.02 - g.z); return mesh(g, smin(br, smax(cr, -ell(g, (0, 0, .62), (.12, .34, .16)), .04), .05))
    def hcol(p, n): o = np.broadcast_to(rgb(STRAW), (len(p), 3)).copy(); r = np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2); o[(np.abs(r % .15 - .075) < .009) & (p[:, 2] < .14)] = rgb('#8f6d2c'); o[(p[:, 2] > .07) & (p[:, 2] < .17) & (r < .42)] = rgb('#7a2622'); return o
    hi = S.add(hat, H @ Matrix.Translation((0, .02, .27)) @ Matrix.Rotation(math.radians(7), 4, 'X'), hcol, key=('shat',))
    if sack:
        K = U @ Matrix.Translation(sack) @ Matrix.Rotation(math.radians(sackrot), 4, 'Y'); S.add(lambda: bagmesh(.58, .72), K, burlap, key=('ssack',)); bone(S, K @ Matrix.Translation((-.10, 0, .62)) @ Matrix.Rotation(-.35, 4, 'Y')); bone(S, K @ Matrix.Translation((.12, .05, .55)) @ Matrix.Rotation(.5, 4, 'Y'), .4)
    S.parts[hi]['ob'].visible_shadow = False          # the brim must not black out his face
    S.anchor = (0, 0, 0); return dict(top=tuple(H @ Vector((0, 0, .85))), H=H, box=[tuple(U @ Vector((x, 0, z))) for x in (-1.1, 1.1) for z in (.1, 6.3)])
def bagmesh(r, h):
    g = G((-r - .2, -r - .2, -h - .1), (r + .2, r + .2, h + .35), .03); f = ell(g, (0, 0, -.05), (r, r * .85, h)); a = np.arctan2(g.y, g.x); f = f + .03 * np.sin(a * 6 + g.z * 3); f = smin(f, cap(g, (0, 0, h * .7), (0, 0, h + .05), .17, .24), .15); return mesh(g, np.maximum(f, g.z - h - .08))
def bigbag(S, M):
    """the sack with Ron in it: open at the top, his head sticks out"""
    def bm():
        g = G((-1.15, -.95, 0), (1.15, .95, 2.75), .036); a = np.arctan2(g.y, g.x); w = np.interp(g.z.ravel(), (0, .25, 1.1, 2.0, 2.4, 2.75), (.62, .92, .98, .78, .58, .66)).astype(np.float32).reshape(g.z.shape) + .03 * np.sin(a * 7 + 2 * g.z); return mesh(g, np.maximum((np.sqrt((g.x / w) ** 2 + (g.y / (w * .8)) ** 2) - 1) * w * .8, np.maximum(.03 - g.z, g.z - 2.62 - .05 * np.sin(a * 5))))
    S.add(bm, M, burlap, key=('bigbag',)); S.add(lambda: tubes([((.60 * math.cos(a), .48 * math.sin(a), 2.36), (.60 * math.cos(a + .27), .48 * math.sin(a + .27), 2.36)) for a in np.arange(0, 2 * math.pi, .2618)], .045, 8), M, flat('#e0cfa0'), key=('bagrope',))
def dog(S, M, bark=0, wag=0, run=0):
    """Sausage: a very long dachshund. Faces -y... sideways: nose towards -x"""
    C = '#8a4a26'
    def bd(): g = G((-.95, -.26, .02), (.95, .26, .75), .017); f = cap(g, (-.52, 0, .40), (.55, 0, .38), .165, .150); return mesh(g, np.minimum.reduce([f] + [smin(f, cap(g, (x, y, .34), (x - .02, y, .07), .065, .05), .04) for x in (-.50, .52) for y in (-.09, .09)]))
    S.add(bd, M, lambda p, n: np.where(p[:, 2:3] < .13, rgb('#5a2e16'), np.where((p[:, 2:3] < .32) & (np.abs(p[:, 1:2]) < .12), rgb('#c98a50'), rgb(C))).astype(np.float32), key=('dogb',)); S.add(lambda: tubes([((.66, 0, .46), (.86, 0, .60)), ((.86, 0, .60), (.98, 0, .80))], .032, 8), M @ Matrix.Translation((.66, 0, .46)) @ Matrix.Rotation(.5 * wag, 4, 'X') @ Matrix.Translation((-.66, 0, -.46)), flat(C), key=('dogt',))
    H = M @ Matrix.Translation((-.62, 0, .62)) @ Matrix.Rotation(.30 * bark, 4, 'Y') @ Matrix.Rotation(.55, 4, 'Z'); b = round(bark * 3) / 3
    def hd(): g = G((-.62, -.24, -.36), (.26, .24, .28), .014); f = smin(ell(g, (0, 0, .03), (.19, .17, .17)), cap(g, (-.1, 0, 0), (-.46, 0, -.015 + .05 * b), .11, .062), .08); f = smin(f, cap(g, (.06, 0, -.06), (.12, 0, -.32), .12, .13), .08); return mesh(g, np.minimum(f, cap(g, (-.10, 0, -.07), (-.38, 0, -.09 - .16 * b), .06, .040)))
    def hc(p, n): o = np.broadcast_to(rgb(C), (len(p), 3)).copy(); x, y, z = p.T; o[(x < -.2) & (z < .0)] = rgb('#c98a50'); o[(x + .50) ** 2 + (z - .02 - .05 * b) ** 2 < .0032] = INK; o[(x + .13) ** 2 + (z - .085) ** 2 < .0016] = INK; o[(x + .14) ** 2 + (z - .095) ** 2 < .00012] = 1; o[(np.abs(y) < .05) & (z < -.03) & (x < -.15) & (n[:, 2] > .3)] = rgb('#d0605a'); return o
    S.add(hd, H, hc, key=('dogh', b)); [S.add(lambda s=s: mesh(G((-.12, s * .17 - .09, -.36), (.22, s * .17 + .09, .14), .013), ell(G((-.12, s * .17 - .09, -.36), (.22, s * .17 + .09, .14), .013), (.05, s * .175, -.10), (.105, .040, .20))), H, flat('#5a2e16'), key=('doge', s)) for s in (-1, 1)]
    S.add(lambda: tubes([((.10 + .0 * a, .15 * math.cos(a), -.20 + .15 * math.sin(a)), (.10, .15 * math.cos(a + .5), -.20 + .15 * math.sin(a + .5))) for a in np.arange(0, 6.3, .5)], .028, 6), H, flat('#c8433a'), key=('dogc',)); return tuple(H @ Vector((0, 0, .35)))
if __name__ == '__main__':
    import sys; from studio import *; S = Scene(); build(S); dynamic(S, 0)
    r = silbon(S, Matrix.Translation((-5.4, 0, 0))); silbon(S, Matrix.Translation((-2.6, -.4, 0)) @ Matrix.Rotation(.3, 4, 'Z'), L=LOOM, R=LOOM, hunch=.8, head=(0, 0, 8)); bigbag(S, T(-.2, -1.6, 0)); character(S, 'BIGRON', (-.2, -1.6, 2.35), legs=False, L=None, R=None, bust=True, expr='angry'); dog(S, T(-8.0, -2.4, 0) @ Matrix.Scale(1.4, 4), 1, 1)
    character(S, 'MAX', (-7.6, 0, 3.05)); S.camera((-3.9, -13.5, 3.6), (-3.9, 0, 3.1), 44, 1500, 1200, 1); S.render(None, period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', amb=1).save(sys.argv[1], quality=92)
