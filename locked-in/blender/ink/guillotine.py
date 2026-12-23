"""The Guillotine: red painted frame, slanted blade on a rope, a neck board and a plank. Comedy rules: the blade only ever gets the hair.
Machine space: x across, -y towards the audience, z up from the plinth top."""
from cast import *
from studio import tubes, BULL
GM = Matrix.Translation((BULL.translation.x + .9, BULL.translation.y - .1, .78)) @ Matrix.Rotation(math.radians(6), 4, 'Z')
YP, ZP = -.90, 2.20; UX = .92; TOP = 6.3; ZUP = 5.05; ZCUT = ZP - .06 + .81; ZLOW = 3.62     # neck pivot, blade heights
def gw(x, y, z): return tuple(GM @ Vector((x, y, z)))
def paint(c, ax=2):
    c = rgb(c)
    def fn(p, n):
        o = np.broadcast_to(c, (len(p), 3)).copy(); u = p[:, 0] if ax == 2 else p[:, 2]; v = p[:, ax]; g = (u + .02 * np.sin(v * 2.3)) / .11; o[np.abs(g % 1 - .5) < .045 * (1 + np.sin(v * 1.4 + 2 * np.floor(g)))] = c * .62; return o
    return fn
RED, DK, IRON, BRASS = '#a63c30', '#6f2620', '#4a525a', '#d79b2f'
def blade(S, M, z, ang=0):
    """z = height of the cutting edge at x = 0"""
    B = M @ Matrix.Translation((0, YP + .06, z)) @ Matrix.Rotation(ang, 4, 'Y'); w = .77; k = .21
    v = [(x, y, q) for y in (-.03, .03) for x, q in ((-w, k * w), (w, -k * w), (w, .92), (-w, .92))]; f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    def col(p, n):
        o = np.broadcast_to(rgb('#a9b6bd'), (len(p), 3)).copy(); d = p[:, 2] + k * p[:, 0]; o[d < .17] = rgb('#eef4f3'); o[np.abs(d - .17) < .010] = INK; o[(np.abs(p[:, 0] - .12 - .45 * (p[:, 2] - .5)) < .035) & (d > .22)] = rgb('#d3dde0'); return o
    S.add((v, f), B, col, smooth=False, hatch=.6); S.block((0, 0, 1.05), (w + .03, .10, .17), IRON, B); [S.block((x, -.10, 1.05), (.05, .02, .05), BRASS, B) for x in (-.5, 0, .5)]
    S.add(lambda: tubes([((0, 0, 1.2), (0, 0, 1.36))], .09, 10), B, flat(BRASS), key=('bhook',)); return z + 1.3
def guillotine(S, z=ZUP, ang=0, rope=True, shake=0, soft=True):
    M = GM @ Matrix.Translation((shake, 0, 0)); q0 = len(S.parts); S.anchor = tuple(M @ Vector((0, 0, 3))); red, dk = paint(RED), paint(DK, 0)
    for s in (-1, 1):
        S.block((s * UX, YP + .20, TOP / 2), (.13, .30, TOP / 2), red, M); S.block((s * UX, .1, .11), (.16, 1.45, .11), paint(DK, 1), M); S.block((s * (UX - .145), YP + .06, TOP / 2), (.02, .06, TOP / 2 - .1), IRON, M)
        S.add(lambda s=s: tubes([((s * UX, 1.25, .2), (s * UX, YP + .45, 2.6))], .10, 8), M, flat(DK), key=('gbr', s))
        [S.block((s * UX, YP - .11, h), (.15, .015, .07), BRASS, M) for h in (.5, 3.4, 5.9)]
    S.block((0, YP + .20, TOP + .14), (1.30, .34, .17), dk, M); S.block((0, YP + .20, TOP + .36), (.95, .24, .06), BRASS, M); S.block((0, YP + .2, .11), (UX, .16, .11), dk, M)
    y0 = YP + .43
    def lm(): g = G((-.82, y0 - .13, .95), (.82, y0 + .13, 3.0), .021); f = box(g, (0, y0, 1.98), (.785, .085, .98), .02); return mesh(g, np.maximum(f, -(np.sqrt(g.x ** 2 + (g.z - ZP) ** 2) - .20)))
    def lc(p, n): o = paint('#c98a4a', 0)(p, n); o[np.abs(p[:, 2] - ZP) < .014] = INK; r = np.sqrt(p[:, 0] ** 2 + (p[:, 2] - ZP) ** 2); o[r < .275] = rgb(IRON); o[np.abs(r - .275) < .012] = INK; return o.astype(np.float32)
    S.add(lm, M, lc, key=('lunette',)); [S.block((s * .62, y0 - .10, ZP), (.07, .02, .11), BRASS, M) for s in (-1, 1)]
    S.block((0, 1.35, ZP - .42), (.46, 1.75, .07), paint('#b5763f', 1), M); [S.block((x, y, (ZP - .49) / 2), (.07, .07, (ZP - .49) / 2), DK, M) for x in (-.36, .36) for y in (.1, 2.2) if y < 1.4]
    top = blade(S, M, z, ang)
    if rope: S.add(lambda: tubes([((0, YP + .06, top), (0, YP + .06, TOP))], .035, 8), M, flat('#dcc58e'), hatch=.7)
    S.add(lambda: tubes([((0, YP - .16, TOP + .10), (UX + .22, YP - .16, TOP + .10)), ((UX + .22, YP - .16, TOP + .10), (UX + .22, YP - .16, 1.7))], .035, 8), M, flat('#dcc58e'), key=('grope',), hatch=.7); S.block((UX + .18, YP - .10, 1.7), (.07, .09, .20), IRON, M)
    if soft:
        for i in range(q0, len(S.parts)): S.parts[i]['ob'].visible_shadow = False
    S.anchor = (0, 0, 0)
def lying(sway=0):
    """(body matrix, head matrix) for somebody face down on the plank with his head through the board, looking at the audience"""
    B = GM @ Matrix.Translation((0, YP + .46, ZP - .06)) @ Matrix.Rotation(math.radians(90), 4, 'X'); return B, GM @ Matrix.Translation((sway, YP - .06, ZP - .06))
def neck(S): S.add(lambda: tubes([((0, YP + .02, ZP), (0, YP + .62, ZP))], .125, 18), GM, flat(CAST['MAX']['skin']), key=('neck',))
