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
# ---- the full first part, broken down from four reference clips: an 8-count.
# 0 left swat + knees drop, 1 right swat, 2 left swat again, 3 same hand flicks past the face to the ear, 4 arm falls out behind, 5 turn and both arms reach up, 6 hold and pulse, 7 back down.
# A swat comes from below: low across the hips, up the far side to the far shoulder, elbow lifts level, then the hand drops down the middle.
LOWX = ((.02, -.26, -.44), (-.44, -.46, -.66)); FAR = ((-.02, -.46, -.20), (-.50, -.58, .18)); HIGH = ((.24, -.46, .12), (-.28, -.60, .12)); FALL = ((.24, -.44, .00), (-.18, -.58, -.34))
FACE = ((.12, -.46, -.20), (-.06, -.68, .22)); EAR = ((.38, -.32, -.28), (.30, -.46, .24)); OUT = ((.44, -.10, -.26), (.80, -.18, -.52)); BACK = ((.26, .18, -.44), (.34, .30, -.88)); SCOOP = ((.12, -.30, -.40), (.06, -.72, -.52))
RL = ((-.10, -.36, .36), (-.22, -.68, .78)); RL2 = ((-.10, -.30, .42), (-.22, -.58, .88)); RR = ((-.02, -.44, .24), (-.06, -.82, .60)); RR2 = ((-.02, -.38, .32), (-.06, -.74, .70))
L8 = [(-.45, LOWX), (0, FAR), (.28, HIGH), (.58, FALL), (.92, DN), (1.2, DN), (1.55, LOWX), (2, FAR), (2.3, HIGH), (2.55, FACE), (2.85, EAR), (3.1, EAR), (3.45, OUT), (3.85, BACK), (4.02, BACK), (4.4, SCOOP), (4.8, RL), (5.3, RL2), (5.9, RL), (6.4, RL2), (7.05, DN), (7.55, LOWX)]
R8 = [(-.5, DN), (.1, DN), (.55, LOWX), (1, FAR), (1.28, HIGH), (1.58, FALL), (1.92, DN), (4.1, DN), (4.45, SCOOP), (4.85, RR), (5.3, RR2), (5.9, RR), (6.4, RR2), (7.05, DN)]
def curve(K, p):
    if p <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if p <= b: return x + (y - x) * sm((p - a) / (b - a))
    return K[-1][1]
def pose8(beat):
    p = beat % 8; q = p - 8 if p > 7.5 else p; c = lambda *K: curve(K, q); bob = .5 - .5 * math.cos(2 * math.pi * (p - .1))
    drop = .15 + .07 * bob + c((-.5, 0), (.28, .36), (1.1, .16), (2, .04), (3, 0), (4.1, .10), (4.8, 0), (7, 0), (7.5, 0)); s = c((-.5, 0), (.1, 1), (.5, .5), (1.05, -1), (1.5, 0), (2.05, 1), (3, .35), (3.9, -.3), (4.8, .9), (6.5, .9), (7.2, 0)); tw = c((-.5, 4), (.05, -13), (.55, 0), (1.05, 13), (1.55, 0), (2.05, -13), (3, 8), (3.9, 18), (4.3, 0), (4.8, -50), (6.5, -50), (7.2, 0), (7.5, 4)); r = c((4.2, 0), (4.8, 1), (6.5, 1), (7.1, 0))
    d = dict(drop=drop, hy=.55 * max(drop - .22, 0), hx=.12 * s, bend=5 + 3 * bob + 40 * max(drop - .22, 0) - 13 * r, side=8 * s, twist=tw, steps=((-.30, -.02, 0), (.30, -.02, 0)))
    l, a = key(L8, q), key(R8, q); sh = lambda a: 'open' if a[1][2] > .3 or r > .5 else 'fist' if a[1][2] > -.45 else 'relax'
    return d, (*l, sh(l)), (*a, sh(a)), (c((-.5, 0), (0, 8), (1, -8), (2, 10), (2.6, 14), (3, 4), (3.75, -20), (4.7, -14), (6.5, -14), (7.2, 0)), -4 - 14 * r - c((2.95, 0), (3.7, 8), (4.3, 0)) - 20 * max(drop - .22, 0), 5 * s)
