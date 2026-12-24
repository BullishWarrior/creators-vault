"""The Breaking Wheel, run like a prize wheel. Wheel space: centre at the origin, it lies in the xz plane and faces -y, spinning about y."""
from cast import *
from silbon import dog
from studio import tubes
R = 2.62; HUB = 3.25                                   # radius, height of the hub above the plinth
SLOT = ['PAIN', 'MORE PAIN', 'OUCH', 'PAIN', 'NOPE', 'PAIN', 'FREE TOASTER', 'REGRET']; SC = ['#c8433a', '#f0c23c', '#2f8f86', '#f3e6c0', '#2f8f86', '#c8433a', '#8a55b8', '#f0c23c']
_A = {}
def _art():
    if 'a' not in _A:
        A = Art(-R, R, -R, R, '#8a5a30', 210); c = A.c
        for i in range(8):
            a = math.pi / 2 - i * math.pi / 4; a0, a1 = a - math.pi / 8, a + math.pi / 8; c.new_path(); c.move_to(0, 0); c.arc(0, 0, R - .16, a0, a1); c.close_path(); A.col(SC[i]); c.fill_preserve(); A.col(None); c.set_line_width(.045); c.stroke()
            dk = SC[i] in ('#f0c23c', '#f3e6c0'); w = SLOT[i].split()
            for j, q in enumerate(w): r_ = R - .50 - .38 * j; s = min(.44, 2.15 * (1 - .06 * j) / max(len(q), 1)); c.save(); c.translate(r_ * math.cos(a), r_ * math.sin(a)); c.rotate(a - math.pi / 2); A.text(0, 0, q, s, '#1c1518' if dk else '#fff3d0', 'Inter Black'); c.restore()
        A.dot(0, 0, 1.02, '#a06a3a', line=.04)
        for i in range(16): a = i * math.pi / 8; A.dot((R - .09) * math.cos(a), (R - .09) * math.sin(a), .06, '#fff0b0', line=.018)
        _A['a'] = A.sampler('#7d4d2a', .02)
    return _A['a']
def _circ(r, y, n=64): a = np.linspace(0, 2 * math.pi, n + 1); return [((r * math.cos(p), y, r * math.sin(p)), (r * math.cos(q), y, r * math.sin(q))) for p, q in zip(a, a[1:])]
def wheel(S, M, ang=0.0):
    """M: hub matrix; ang: degrees, clockwise as you look at it. Returns the turning matrix"""
    W = M @ Matrix.Rotation(math.radians(ang), 4, 'Y'); S.anchor = tuple(M.translation)
    def disc():
        n = 72; a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = [(R * math.cos(t), y, R * math.sin(t)) for y in (-.13, .13) for t in a]; return v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    S.add(disc, W, _art(), key=('pwdisc',), smooth=False, hatch=.55); S.add(lambda: tubes(_circ(R, 0), .155, 10), W, flat('#4a4f57'), key=('pwrim',))
    S.add(lambda: tubes([((1.0 * math.cos(a), .24, 1.0 * math.sin(a)), ((R - .1) * math.cos(a), .24, (R - .1) * math.sin(a))) for a in np.arange(8) * math.pi / 4], .10, 8) , W, flat('#7d4d2a'), key=('pwspk',)); S.add(lambda: tubes([((0, .1, 0), (0, .62, 0))], .24, 16), W, flat('#d79b2f'), key=('pwhub',))
    S.add(lambda: tubes([(((R + .10) * math.cos(a), 0, (R + .10) * math.sin(a)), ((R + .32) * math.cos(a), 0, (R + .32) * math.sin(a))) for a in np.arange(16) * math.pi / 8 + math.pi / 16], .055, 8), W, flat('#e2a42c'), key=('pwpeg',))
    S.anchor = (0, 0, 0); return W
def stand(S, M, lever=0.0, broken=0):
    """two A-frames behind the wheel, the pointer on top, and the lever Max should not lean on. M: plinth matrix under the hub"""
    S.anchor = tuple(M @ Vector((0, .8, 2)))
    S.add(lambda: tubes([((s * 1.55, .75, 0), (0, .62, HUB + .05)) for s in (-1, 1)] + [((-1.0, .72, 1.15), (1.0, .72, 1.15)), ((0, .95, 0), (0, .66, HUB + R + .75))], .15, 8), M, flat('#7d4d2a'), key=('pwst',)); S.add(lambda: tubes([((0, .75, HUB + R + .72), (0, -.30, HUB + R + .72))], .10, 8), M, flat('#7d4d2a'), key=('pwarm',))
    S.add(lambda: ([(-.27, -.36, .10), (.27, -.36, .10), (0, -.36, -.46), (-.27, -.22, .10), (.27, -.22, .10), (0, -.22, -.46)], [(0, 1, 2)[::-1], (3, 4, 5), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]), M @ Matrix.Translation((0, 0, HUB + R + .78)), flat('#e0362c'), key=('pwptr',), smooth=False)
    P = M @ Matrix.Translation((2.95, -.25, 0)); S.block((0, 0, .28), (.32, .26, .28), '#4a4f57', P); Q = P @ Matrix.Translation((0, 0, .5)) @ Matrix.Rotation(math.radians(-32 + 74 * lever), 4, 'Y')
    S.add(lambda: tubes([((0, 0, 0), (0, 0, 1.75))], .065, 8), Q, flat('#8b8f8c'), key=('pwlev',)); S.add(lambda: mesh(G((-.3, -.3, 1.5), (.3, .3, 2.1), .02), ell(G((-.3, -.3, 1.5), (.3, .3, 2.1), .02), (0, 0, 1.80), (.20, .20, .20))), Q, flat('#e0362c'), key=('pwknob',)); S.anchor = (0, 0, 0)
STAR = (((.42, .02, .16), (.92, .0, .42), 'fist'), ((.42, .02, .16), (.92, .0, .42), 'fist'))
def strapped(W): return W @ Matrix.Rotation(math.radians(22.5), 4, 'Y') @ Matrix.Translation((0, -.50, .95))     # neck matrix of whoever is on it
def straps(S, W):
    V = W @ Matrix.Rotation(math.radians(22.5), 4, 'Y'); S.add(lambda: tubes([((-.62, -.10, z), (-.45, -.80, z)) for z in (.0,)] + [((-.45, -.80, 0), (.45, -.80, 0)), ((.45, -.80, 0), (.62, -.10, 0)), ((-.52, -.10, -1.35), (-.36, -.72, -1.35)), ((-.36, -.72, -1.35), (.36, -.72, -1.35)), ((.36, -.72, -1.35), (.52, -.10, -1.35))], .075, 8), V, flat('#dcc58e'), key=('pwstrap',), hatch=.8)
if __name__ == '__main__':
    import sys; from studio import *; from silbon import dog; S = Scene(); build(S); dynamic(S, 0); PM = Matrix.Translation((-9.1, 3.5, .78)); stand(S, PM, 0); H = PM @ Matrix.Translation((0, 0, HUB))
    W = wheel(S, H, float(sys.argv[2])); character(S, 'DALE', base=strapped(W), L=STAR[0], R=STAR[1], expr='worry'); straps(S, W); character(S, 'MAX', (-5.3, 1, 3.05)); S.camera((-8.0, -9.5, 3.6), (-8.0, 3, 4.0), 40, 1080, 1300, 1); S.render(None, period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a').save(sys.argv[1], quality=92)
