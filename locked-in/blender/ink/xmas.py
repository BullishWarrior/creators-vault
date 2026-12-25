"""Christmas dressing and the Catapult. Hats sit in head space; the catapult lies along x and throws towards +x."""
from cast import *
from silbon import dog
from studio import tubes
RED, GRN, GLD, WHT = '#c8322e', '#2e7d46', '#f0b932', '#f6f3e6'
def balls(pts, r, k=8):
    """many small spheres as one mesh"""
    P = np.asarray(pts, np.float32); r = np.broadcast_to(r, len(P)); la = np.linspace(0, math.pi, k // 2 + 1); lo = np.linspace(0, 2 * math.pi, k, endpoint=False); u = np.array([(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)) for a in la for b in lo], np.float32); q = np.array([(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(k // 2) for j in range(k)])
    return (P[:, None] + u[None] * r[:, None, None]).reshape(-1, 3), (q[None] + (np.arange(len(P)) * len(u))[:, None, None]).reshape(-1, 4)
def candy(p, n):
    a = np.arctan2(n[:, 1], n[:, 0]) / math.pi; return np.where((((p[:, 0] + p[:, 1] + p[:, 2]) * 2.2 + a) % 1 < .5)[:, None], rgb(RED), rgb(WHT)).astype(np.float32)
def fluffy(p, n): return np.broadcast_to(rgb(WHT), (len(p), 3)).copy()
def santahat(S, H, col=RED, sway=0, w=.40, elf=False):
    """covers the hair that show7 trims flat"""
    q = round(sway * 4) / 4; M = H @ Matrix.Translation((0, -.005, .78)) @ Matrix.Rotation(math.radians(-7), 4, 'X') @ Matrix.Rotation(math.radians(-5), 4, 'Y')
    tip = np.array((.50 + .10 * q, .10, .52 - .06 * abs(q))) if not elf else np.array((.16 * q, .05, 1.02))
    def cone():
        g = G((-w - .1, -w - .1, -.06), (max(w, tip[0]) + .15, w + .15, max(.78, tip[2] + .1)), .016); mid = np.array((.07, .02, .54)) if not elf else np.array((.03 * q, .02, .55))
        return mesh(g, np.maximum(smin(smin(ell(g, (0, 0, .02), (w, w * 1.04, .46)), cap(g, (0, 0, .22), tuple(mid), .25, .15), .10), cap(g, tuple(mid), tuple(tip), .15, .055), .08), -g.z))
    S.add(cone, M, flat(col), key=('hat', col, q, w, elf))
    def band():
        g = G((-w - .16, -w - .18, -.14), (w + .16, w + .18, .16), .016); a = np.arctan2(g.y, g.x); r = np.sqrt(g.x ** 2 + (g.y / 1.04) ** 2) - w - .012; return mesh(g, np.sqrt(r ** 2 + g.z ** 2) - .085 - .012 * np.sin(a * 13) * np.cos(g.z * 26))
    S.add(band, M, fluffy if not elf else flat(RED), key=('hatb', w, elf), hatch=.6)
    S.add(lambda: balls([tuple(tip)], .115 if not elf else .10, 14), M, fluffy if not elf else flat(GLD), key=('pom', q, elf), hatch=.6)
def antlers(S, H, nose=True):
    M = H @ Matrix.Translation((0, .06, .96))
    for s in (-1, 1): S.add(lambda s=s: tubes([((s * .17, 0, 0), (s * .27, 0, .30)), ((s * .27, 0, .30), (s * .46, 0, .46)), ((s * .46, 0, .46), (s * .50, 0, .72)), ((s * .27, 0, .30), (s * .24, 0, .58)), ((s * .40, 0, .41), (s * .37, 0, .64))], .045, 8), M, flat('#8a5a30'), key=('antl', s)); S.add(lambda s=s: balls([(s * .27, 0, .30), (s * .46, 0, .46), (s * .50, 0, .72), (s * .24, 0, .58), (s * .37, 0, .64)], .047, 8), M, flat('#8a5a30'), key=('antb', s))
    S.add(lambda: tubes([((.40 * math.cos(a), 0, .40 * math.sin(a) - .28), (.40 * math.cos(a + .25), 0, .40 * math.sin(a + .25) - .28)) for a in np.arange(.15, 2.9, .25)], .035, 8), M, flat(RED), key=('antband',))
    if nose: S.add(lambda: balls([(0, -.555, .285)], .115, 14), H, flat('#e0302a'), key=('rnose',), hatch=.5)
def dogantlers(S, top):
    S.add(lambda: tubes([((0, s * .08, -.12), (0, s * .16, .14)) for s in (-1, 1)] + [((0, s * .16, .14), (0, s * .30, .24)) for s in (-1, 1)] + [((0, s * .16, .14), (0, s * .12, .32)) for s in (-1, 1)], .032, 8), Matrix.Translation(top), flat('#d9a45a'), key=('dant',))
def star(S, M, r=1.0, glow=.35):
    def v():
        a = [math.pi / 2 + i * math.pi / 5 for i in range(10)]; o = [((r if i % 2 == 0 else r * .46) * math.cos(t), 0, (r if i % 2 == 0 else r * .46) * math.sin(t)) for i, t in enumerate(a)]; return o + [(0, -.16 * r, 0), (0, .16 * r, 0)], [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)]
    S.add(v, M, flat('#ffbe2e'), key=('xstar', r), smooth=False, glow=glow)
TIERS = ((.55, 1.75, 1.55), (1.45, 1.45, 1.45), (2.35, 1.15, 1.35), (3.15, .85, 1.25), (3.85, .56, 1.15))
def tree(S, M, t=0, lit=1, top=True):
    """5.0 units to the tip. lit: 1 lights on. top: False once somebody has landed on it"""
    def green(k):
        z0, r, h = TIERS[k]; n = 72; A = np.linspace(0, 2 * math.pi, n, endpoint=False); L = np.linspace(0, 1, 9); V = [((r * (1 - .93 * u) * (1 + .12 * (1 - u) * math.cos(12 * a + k)) * math.cos(a)), (r * (1 - .93 * u) * (1 + .12 * (1 - u) * math.cos(12 * a + k)) * math.sin(a)), z0 + h * u - .16 * (1 - u) ** 3 * (1 + math.cos(12 * a + k)) / 2) for u in L for a in A] + [(0, 0, z0 + .25)]; e = len(V) - 1
        return V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(8) for j in range(n)] + [((j + 1) % n, j, e) for j in range(n)]
    S.anchor = tuple(M @ Vector((0, 0, 2.5)))
    for k in range(5 if top else 4): S.add(lambda k=k: green(k), M, lambda p, n: np.where((n[:, 2:3] > .28) & (np.sin(p[:, :1] * 9) + np.cos(p[:, 1:2] * 8 + p[:, 2:3] * 3) > 1.15), rgb(WHT), rgb('#2c7a48')).astype(np.float32), key=('xt', k))
    S.add(lambda: tubes([((0, 0, .1), (0, 0, .9))], .26, 14), M, flat('#7d4d2a'), key=('xtr',)); S.add(lambda: tubes([((0, 0, 0), (0, 0, .42))], .62, 20), M, flat(RED), key=('xpot',)); S.add(lambda: tubes([((0, 0, .36), (0, 0, .50))], .68, 20), M, flat(GLD), key=('xpotr',))
    def ring(j, m, seed):
        P = []
        for k, (z0, r, h) in enumerate(TIERS[:5 if top else 4]):
            for i in range(9 - k):
                if (i + k) % m == j: a = i * 2 * math.pi / (9 - k) + k * .7 + seed; u = .06 + .30 * ((i * .618 + k * .37) % 1); rr = r * (1 - .93 * u) + .07; P.append((rr * math.cos(a), rr * math.sin(a), z0 + h * u - .02))
        return P
    for j, c in enumerate((RED, GLD, '#4a86c8')): S.add(lambda j=j: balls(ring(j, 3, 0), .125, 12), M, flat(c), key=('xb', j, top))
    ph = int(t * 2.5) % 2
    for j, c in enumerate(('#ffe27a', '#ff7a5a')): S.add(lambda j=j: balls(ring(j, 2, 1.45), .075, 8), M, flat(c if lit else '#6b6a58'), key=('xl', j, top, ph, lit), glow=(1.0 if ph == j else .35) if lit else 0, hatch=.2)
    S.anchor = (0, 0, 0)
def present(S, M, s=(.5, .5, .4), c=RED, r=GLD):
    x, y, z = s; S.block((0, 0, z), (x, y, z), c, M); S.block((0, 0, z), (x * .16, y + .015, z + .015), r, M); S.block((0, 0, z), (x + .015, y * .16, z + .015), r, M); S.add(lambda: tubes([((0, 0, 0), (q * .16, 0, .20)) for q in (-1, 1)] + [((q * .16, 0, .20), (q * .26, 0, .04)) for q in (-1, 1)] + [((q * .26, 0, .04), (0, 0, 0)) for q in (-1, 1)], .035, 6), M @ Matrix.Translation((0, 0, 2 * z)), flat(r), key=('xbow',))
def dress(S):
    """everything that never moves"""
    snow = lambda x0, x1, y, z, r, seed: [(x, y + .04 * math.sin(7 * i + seed), z + .03 * math.sin(3 * i + seed)) for i, x in enumerate(np.arange(x0, x1 + .01, r * 1.05))]
    S.add(lambda: balls(snow(-8.3, 1.9, 7.95, 9.12, .21, 0), [.21 + .06 * math.sin(i * 1.7) for i in range(len(snow(-8.3, 1.9, 7.95, 9.12, .21, 0)))], 12), Matrix(), fluffy, hatch=.6)
    from studio import SPOTS
    for n in ('DALE', 'BIGRON', 'PRIYA'): x, y = SPOTS[n]; pts = snow(x - 1.0, x + .42, y - 1.12, 1.84, .085, x); S.add(lambda pts=pts: balls(pts, [.095 + .03 * math.sin(i * 2.1) for i in range(len(pts))], 10), Matrix(), fluffy, hatch=.6)
    for i, (x, y, a, s, c, r) in enumerate(((3.1, 4.75, 12, (.42, .40, .34), RED, GLD), (5.6, 4.0, -18, (.55, .5, .42), '#3f78b8', WHT), (4.7, 3.55, 25, (.34, .34, .26), GRN, RED), (6.4, 4.9, 8, (.45, .4, .6), GLD, RED), (-6.6, 6.6, -14, (.6, .55, .5), GRN, GLD), (-5.5, 6.9, 20, (.45, .45, .75), RED, WHT))): present(S, Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z'), s, c, r)
FLAKE = np.random.default_rng(12).uniform(0, 1, (190, 5))
def snowfall(S, t, cam):
    f = FLAKE; x = -14 + 23 * f[:, 0] + .35 * np.sin(t * (.6 + f[:, 3]) + 9 * f[:, 4]); y = -7 + 13.5 * f[:, 1]; z = 9.4 - (9.4 * f[:, 2] + t * (.9 + .8 * f[:, 3])) % 9.4; P = np.stack([x, y, z], 1); k = np.linalg.norm(P - np.array(cam), axis=1) > 3.0; S.add(lambda: balls(P[k], .035 + .035 * f[k, 4], 6), Matrix(), flat('#fbfaf2'), hatch=0, line=0, glow=.8, smooth=True)
# ------------------------------------------------------------------ the machine
ARM = 2.75; PIV = (.75, 0, .72); LOADED, FIRED = 176., 72.
def armm(M, ang): return M @ Matrix.Translation(PIV) @ Matrix.Rotation(math.radians(-ang), 4, 'Y')
def bucketm(M, ang): return armm(M, ang) @ Matrix.Translation((ARM, 0, 0)) @ Matrix.Rotation(math.pi, 4, 'Y')      # z points up out of the bucket when it is loaded
def rider(M, ang): return bucketm(M, ang) @ Matrix.Translation((0, 0, 1.98))
def catapult(S, M, ang=LOADED, rope=True):
    S.anchor = tuple(M @ Vector((-.5, 0, 1.4))); wood = flat('#8a5a30')
    S.add(lambda: tubes([((-3.3, y, .42), (2.2, y, .42)) for y in (-1.0, 1.0)] + [((x, -1.0, .42), (x, 1.0, .42)) for x in (-3.2, 2.1)], .17, 8), M, wood, key=('cf',))
    S.add(lambda: tubes([((1.25, y, .4), (1.25, y, 3.0)) for y in (-1.0, 1.0)], .16, 12), M, candy, key=('cu',)); S.add(lambda: tubes([((2.1, y, .5), (1.3, y, 2.5)) for y in (-1.0, 1.0)], .11, 8), M, wood, key=('cd',))
    S.add(lambda: tubes([((1.25, -1.15, 2.95), (1.25, 1.15, 2.95))], .17, 12), M, wood, key=('cx',)); S.add(lambda: tubes([((1.22, -.55, 2.95), (1.22, .55, 2.95))], .28, 16), M, flat(RED), key=('cp',)); S.add(lambda: tubes([((PIV[0], -.92, PIV[2]), (PIV[0], .92, PIV[2]))], .27, 14), M, lambda p, n: np.where(np.sin(p[:, 1:2] * 46) > -.35, rgb('#dcc58e'), INK).astype(np.float32), key=('cs',))
    for x in (-2.7, 1.8): S.add(lambda x=x: tubes([((x, y - .09, .42), (x, y + .09, .42)) for y in (-1.28, 1.28)], .46, 24), M, flat('#4a4f57'), key=('cw', x)); S.add(lambda x=x: tubes([((x, y - .13, .42), (x, y + .13, .42)) for y in (-1.28, 1.28)], .16, 14), M, flat(GLD), key=('cwh', x))
    A = armm(M, ang); S.add(lambda: tubes([((0, 0, 0), (ARM + .35, 0, 0))], .16, 10), A, wood, key=('ca',))
    B = bucketm(M, ang)
    def bk():
        n = 32; a = np.linspace(0, 2 * math.pi, n, endpoint=False); pr = [(.0, .16), (.62, .16), (.80, 1.12), (.72, 1.12), (.55, .26), (.0, .26)]; return [(r * math.cos(q), r * math.sin(q), z) for r, z in pr for q in a], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(5) for j in range(n)]
    S.add(bk, B, lambda p, n: np.where(((np.arctan2(p[:, 1:2], p[:, :1]) / math.pi * 6) % 1) < .5, rgb(RED), rgb('#a92823')).astype(np.float32), key=('ck',)); S.add(lambda: balls([(.80 * math.cos(q), .80 * math.sin(q), 1.12) for q in np.linspace(0, 2 * math.pi, 30, endpoint=False)], .11, 10), B, fluffy, key=('ckf',), hatch=.6)
    e = M.inverted() @ (A @ Vector((ARM * .60, 0, 0)))
    if rope: S.add(lambda: tubes([(tuple(e), (-1.55, 0, .30))], .05, 8), M, flat('#dcc58e')); S.add(lambda: tubes([((-1.55, -.95, .42), (-1.55, .95, .42))], .15, 12), M, wood, key=('cwin',))
    S.anchor = (0, 0, 0)
