"""The Drunkard's Cloak: a barrel with a hole for the head and two for the hands. Space = the wearer's body: origin at the neck, z up, -y to the front."""
from cast import *
from studio import tubes
from xmas import balls, star
from silbon import dog
ZT, ZB = -.13, -2.18; ZC = (ZT + ZB) / 2; RM, RE = .74, .58      # top, bottom, middle; radius at the belly and the ends
def _r(z): return RM - (RM - RE) * ((z - ZC) / ((ZT - ZB) / 2)) ** 2
def barrel(S, M):
    def bm():
        g = G((-.80, -.80, ZB - .04), (.80, .80, ZT + .05), .022); r = np.sqrt(g.x ** 2 + g.y ** 2); R = _r(g.z); z = np.abs(g.z - ZC) - (ZT - ZB) / 2
        wall = np.maximum(np.abs(r - R + .03) - .035, z); lid = np.maximum(np.abs(g.z - ZT + .09) - .03, r - R + .01); f = np.minimum(wall, np.maximum(lid, .20 - r)); a = np.arctan2(g.x, g.y) * 14 / (2 * math.pi)
        f = np.minimum(f, np.maximum(np.abs(r - R - .012) - .020, np.minimum.reduce([np.abs(g.z - h) - .055 for h in (ZT - .16, ZT - .74, ZB + .74, ZB + .16)])))
        for s in (-1, 1): f = np.maximum(f, -np.maximum(np.sqrt((g.y + .06) ** 2 + (g.z + .56) ** 2) - .155, -s * g.x))
        return mesh(g, f)
    def bc(p, n):
        a = np.arctan2(p[:, 0], p[:, 1]) * 14 / (2 * math.pi); r = np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2); c = rgb('#b5763f'); o = c[None] * (.88 + .20 * ((np.floor(a) * 7) % 3) / 2)[:, None]; o[(np.abs(a % 1 - .5) > .475) & (n[:, 2] < .6)] = INK
        g = a % 1; o[np.abs(np.sin(g * 9 + .9 * np.sin(p[:, 2] * 2.4 + np.floor(a)))) < .06] = c * .62
        h = np.minimum.reduce([np.abs(p[:, 2] - q) for q in (ZT - .16, ZT - .74, ZB + .74, ZB + .16)]); o[(h < .065) & (r > _r(p[:, 2]) - .02)] = rgb('#59626b'); d = np.sqrt((p[:, 1] + .06) ** 2 + (p[:, 2] + .56) ** 2); o[(d < .215) & (np.abs(p[:, 0]) > .3)] = rgb('#5a3820'); return o.astype(np.float32)
    S.add(bm, M, bc, key=('barrel',))
def stars(S, H, t, z=1.45, r=.55):
    for i in range(4): a = t * 5 + i * math.pi / 2; star(S, H @ Matrix.Translation((r * math.cos(a), r * math.sin(a) * .8, z + .07 * math.sin(t * 7 + i))), .15, .3)
