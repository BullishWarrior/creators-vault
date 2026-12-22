"""The Bend, blocked by hand from a tutorial: a 3-beat loop. Beat 0 = right-arm swat, beat 1 = left, beat 2 = left again while the knees drop.
Each swat: hand rises past the face, chops across at shoulder height, folds down, falls to the side."""
import math
BPM = 130.7; BEAT = 60 / BPM
DN = ((.16, .02, -.50), (.24, -.12, -.94)); SC = ((.08, -.26, -.44), (-.20, -.54, -.62)); UP = ((.08, -.46, -.16), (-.12, -.64, .34)); AC = ((.14, -.50, .04), (-.38, -.76, .10)); FO = ((.22, -.44, -.04), (-.16, -.66, -.38))
RK = [(-.60, DN), (-.30, SC), (0, UP), (.22, AC), (.48, FO), (.90, DN)]
LK = [(.40, DN), (.70, SC), (1, UP), (1.22, AC), (1.46, FO), (1.72, SC), (2, UP), (2.22, AC), (2.48, FO), (2.90, DN)]
def sm(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def key(K, p):
    if p <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if p <= b: w = sm((p - a) / (b - a)); return tuple(tuple(i + (j - i) * w for i, j in zip(m, n)) for m, n in zip(x, y))
    return K[-1][1]
def bump(p, c, up, dn): d = (p - c + 1.5) % 3 - 1.5; return sm(1 + d / up) if d < 0 else sm(1 - d / dn)
def pose(beat):
    """beat (float) -> (dance dict, L arm, R arm, head angles)"""
    p = beat % 3; r = key(RK, p - 3 if p > 2.2 else p); l = key(LK, p); low = bump(p, 2.60, .75, .75); bob = .5 - .5 * math.cos(2 * math.pi * (p - .1))
    s = -bump(p, 0.05, .55, .55) + max(bump(p, 1.05, .55, .6), bump(p, 2.05, .6, .5)); drop = .13 + .07 * bob + .40 * low
    d = dict(drop=drop, hy=.03 + .42 * low * .55, hx=.09 * s, bend=5 + 22 * low + 3 * bob, side=9 * s, twist=-7 * s, steps=((-.27, -.02, 0), (.27, -.02, 0)))
    sh = lambda a: 'open' if a[1][2] > -.25 else 'relax'
    return d, (*l, sh(l)), (*r, sh(r)), (4 * s, -(3 + 12 * low), 5 * s)
def phase_for(beat, target):      # whole-beat shift that puts `target` closest to this beat
    k = min(range(3), key=lambda k: abs(((beat + k) % 3 - target + 1.5) % 3 - 1.5)); return k
