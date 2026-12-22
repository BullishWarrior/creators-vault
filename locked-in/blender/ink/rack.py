"""The Rack: tilted oak bed on the stage plinth, a roller at each end, ropes to wrists and ankles, spoked hand wheels.
Rack space: x across, z up the bed (feet end 0), body lies against y = BED."""
from cast import *
from studio import tubes, T, BULL
TILT = 27; BED = .50; LEN = 8.4; FOOT = 1.15; TOP = 7.95; LOW = .55
PL = Matrix.Translation((BULL.translation.x, BULL.translation.y, .78)) @ Matrix.Rotation(math.radians(-18), 4, 'Z')
RK = PL @ Matrix.Translation((.2, -1.15, .10)) @ Matrix.Rotation(math.radians(-TILT), 4, 'X')
def rw(x, y, z): return tuple(RK @ Vector((x, y, z)))
def wood(c, ax=2, w=.34):
    c = rgb(c)
    def fn(p, n):
        o = np.broadcast_to(c, (len(p), 3)).copy(); u = p[:, 0] if ax == 2 else p[:, 2]; v = p[:, ax]; k = np.floor(u / w); o *= (.90 + .20 * ((k * .618) % 1))[:, None]
        g = (u + .035 * np.sin(v * 2.1 + k * 2)) / .085; o[np.abs(g % 1 - .5) < .05 * (1 + np.sin(v * 1.3 + k * 3))] = c * .52; return o
    return fn
def ring(r, n=22): a = np.linspace(0, 2 * math.pi, n + 1); return [((0, r * math.cos(x), r * math.sin(x)), (0, r * math.cos(y), r * math.sin(y))) for x, y in zip(a, a[1:])]
def wheel(S, x, z, ang, r=.92):
    M = RK @ Matrix.Translation((x, .12, z)) @ Matrix.Rotation(ang, 4, 'X'); A = [i * math.pi / 3 for i in range(6)]
    S.add(lambda: tubes(ring(r), .085, 8), M, flat('#4a4f57'), key=('wring', r)); S.add(lambda: tubes([((0, .1 * math.cos(a), .1 * math.sin(a)), (0, (r + .36) * math.cos(a), (r + .36) * math.sin(a))) for a in A], .062, 8), M, flat('#a8713c'), key=('wsp', r))
    S.add(lambda: tubes([((0, (r + .12) * math.cos(a), (r + .12) * math.sin(a)), (0, (r + .42) * math.cos(a), (r + .42) * math.sin(a))) for a in A], .10, 10), M, flat('#c9402f'), key=('wgr', r)); S.add(lambda: tubes([((-.16, 0, 0), (.16, 0, 0))], .20, 14), M, flat('#d79b2f'), key=('whub',))
def rack(S, ang=0.0, wrists=None, ankles=None, shake=0.0):
    """ang: wheel angle (rad); wrists / ankles: ((x, y, z), (x, y, z)) rope ends in rack space"""
    S.anchor = rw(0, 0, 4); oak, dk = wood('#a06a3a'), wood('#7d4d2a')
    for x in (-1.42, 1.42): S.block((x, .42, LEN / 2), (.17, .30, LEN / 2), oak, RK)
    S.block((0, BED + .12, LEN / 2), (1.26, .08, LEN / 2 - .15), dk, RK)
    for z in (1.6, 4.1, 6.6): S.block((0, BED + .03, z), (1.26, .05, .13), oak, RK)
    for z in (.10, LEN - .10): S.block((0, .42, z), (1.6, .24, .13), oak, RK)
    for z, w in ((LOW, -ang), (TOP, ang)):
        M = RK @ Matrix.Translation((0, .12, z)) @ Matrix.Rotation(w, 4, 'X')
        S.add(lambda: tubes([((-1.85, 0, 0), (1.85, 0, 0))], .20, 16), M, wood('#c48a4c', 0, .3), key=('roll',))
        for x in (-.55, .55): S.add(lambda: tubes([((-.20 + .10 * i, 0, 0), (-.13 + .10 * i, 0, 0)) for i in range(5)], .27, 14), M @ Matrix.Translation((x, 0, 0)), flat('#dcc58e'), key=('wrap',), hatch=.8)
        for x in (-1.42, 1.42): S.block((x, .12, z), (.21, .27, .27), '#4a4f57', RK)
    wheel(S, 2.0, TOP, ang); wheel(S, 2.0, LOW + .75, -ang); S.add(lambda: tubes([((1.9, .12, LOW), (1.9, .12, LOW + .75))], .10, 8), RK, flat('#4a4f57'), key=('wlink',))
    for ends, z in ((wrists, TOP), (ankles, LOW)):
        for p in ends or ():
            q = (math.copysign(.55, p[0]), -.14, z); S.add(lambda: tubes([(p, q)], .055, 8), RK, flat('#dcc58e'), hatch=.8)
            S.add(lambda: tubes([((0, 0, -.09), (0, 0, .09))], .19, 14), RK @ Matrix.Translation(p), flat('#dcc58e'), key=('cuff',), hatch=.8)
    c, s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT)); P = PL @ Matrix.Translation((.2, -1.15, .10))
    S.add(lambda: tubes([((x, .7 * c + z * s, -.7 * s + z * c), (x, .7 * c + z * s + .35, -.88)) for x in (-1.3, 1.3) for z in (6.6,)] + [((-1.3, .7 * c + 4.4 * s, -.7 * s + 4.4 * c), (1.3, .7 * c + 6.6 * s, -.7 * s + 6.6 * c))], .15, 8), P, flat('#7d4d2a'), key=('prop',))
    S.anchor = (0, 0, 0)
SZ = -.43 - 1.1 * (CAST['BIGRON']['arm'] - .12); SX = CAST['BIGRON']['body'][0] - CAST['BIGRON']['arm'] * .80
def victim(k, sway=0):
    """matrix, arm poses and rope ends for Ron stretched to k"""
    B = RK @ Matrix.Translation((sway, 0, FOOT + 3.05 * k)); s = 1 + .6 * (k - 1); el, wr = (.08, .0, .60 * s), (-.02, .08, 1.20 * s); arm = (el, wr, 'fist')
    wz = FOOT + 3.05 * k + SZ * k + wr[2]; W = [(sg * (SX - .02) + sway, -.06, wz - .02) for sg in (1, -1)]; a = CAST['BIGRON']['body'][2] * .52 + .02; F = [(sg * a, -.02, FOOT + .30) for sg in (1, -1)]; return B, arm, W, F
