"""Shared acting helpers (poses, lip-sync, key-pose easing). Needs sys.argv[1] = timing.json"""
import sys, json, os, time
from studio import *
TM = json.load(open(sys.argv[1])); LN = TM["lines"]; TOTAL = TM["total"]; SH = {}
for l in LN: SH.setdefault(l["shot"], [l["t0"], l["end"]])[1] = l["end"]
def shot_at(t): return next((k for k, (a, b) in SH.items() if a <= t < b), LN[-1]['shot'])
def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def out(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def mix(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
def env_at(t, who):
    for l in LN:
        if l['who'] == who and l['t0'] <= t < l['t1']: e = l['env']; i = (t - l['t0']) * 30; j = int(i); return max(e[min(j, len(e) - 1)], .6 * e[min(j + 1, len(e) - 1)])
    return None
EX = dict(EXPR); EX.update(sly=dict(open=.75, br=.1, ang=.45, smile=.045, look=0), wow=dict(open=1.25, br=1.0, smile=.05, gap=.06, teeth=1), sad=dict(open=.7, br=.4, ang=-1, smile=-.05, look=0), proud=dict(open=.7, br=.6, smile=.03, look=0), dead=dict(open=.45, br=-.1, ang=-.3, smile=-.01, look=0), pain=dict(open=.9, br=.8, ang=-1.2, smile=-.03, gap=.05, teeth=1, sweat=1), talk=dict(open=.95, br=.35, smile=.03, look=0), grump=dict(open=.6, br=-.4, ang=.9, smile=-.05, look=-.3))
rest = ((.16, -.10, -.52), (.05, -.62, -.78), 'relax'); POSE.update(rest=rest, buzz=((.22, -.16, -.40), (.30, -.62, -.70), 'fist'), buzzup=((.34, -.10, -.18), (.34, -.45, .02), 'fist'), chest=((.24, -.10, -.44), (-.20, -.42, -.30), 'open'), wide=((.42, -.06, -.12), (.86, -.22, .22), 'open'), tocam=((.12, -.36, -.24), (.02, -.92, -.10), 'point'), side=((.36, -.05, -.22), (.88, -.18, -.10), 'point'), ear=((.36, -.14, -.12), (-.02, -.20, .34), 'open'), shrug=((.20, -.06, -.46), (.56, -.36, -.30), 'open'), chin=((.10, -.24, -.46), (-.22, -.50, -.02), 'fist'), low=((.24, .02, -.44), (.60, -.20, -.62), 'open'))
def pl(p): return POSE[p]
def pose_at(keys, dt):
    """keys: [(time, expr, L, R, (yaw, nod, tilt))]; every key eases in with a small overshoot"""
    i = max([k for k, q in enumerate(keys) if q[0] <= dt] or [0]); cur = keys[i]; prv = keys[max(i - 1, 0)]; u = min((dt - cur[0]) / .30, 1) if i else 1; w = out(u) + (.10 * math.sin(math.pi * min((dt - cur[0]) / .5, 1)) if i else 0)
    P = [(mix(pl(a)[0], pl(b)[0], w), mix(pl(a)[1], pl(b)[1], w), pl(b)[2] if u > .35 else pl(a)[2]) if a and b else None for a, b in ((prv[2], cur[2]), (prv[3], cur[3]))]
    e0, e1 = EX[prv[1]], EX[cur[1]]; ue = round(min((dt - cur[0]) / .16, 1) * 2) / 2 if i else 1; e = {k: e0.get(k, .85 if k == 'open' else 0) * (1 - ue) + e1.get(k, .85 if k == 'open' else 0) * ue for k in {*e0, *e1}}
    for k in ('teeth', 'sweat', 'pin'): e[k] = 1 if (e1 if ue > .4 else e0).get(k) else 0
    return e, P[0], P[1], mix(prv[4], cur[4], min(w, 1.05))
from sync2 import pulse, BEAT
BOP = [1.0]      # everybody bops their head on every beat; 0 = frozen
def actor(S, t, dt, name, keys, pos=None, yaw=0, meta=None, arms=None, hd=None, **k):
    e, L, R, h = pose_at(keys, dt); L, R = arms or (L, R); h = hd or h; L, R = [(mix(p[0], (p[0][0], p[0][1] - .12, p[0][2]), 1), (p[1][0], p[1][1] - .16, p[1][2] + .17 * min(max((-.45 - p[1][2]) / .25, 0), 1)), p[2]) if p and name == 'BIGRON' else p for p in (L, R)]; ev = env_at(t, name); sd = {'MAX': 0, 'BIGRON': 1.7, 'DALE': 3.1, 'PRIYA': 4.4}[name]
    if ev is not None:
        g = round(ev * .17 / .03) * .03; g = min(g, .15 if name == 'DALE' else .18)
        e = dict(e, gap=max(g, .02 if e.get('teeth') else 0), teeth=1 if (g < .10 and e.get('teeth')) else 0); h = (h[0] + 2.5 * math.sin(t * 5 + sd), h[1] - 5 * ev, h[2] + 2 * math.sin(t * 3.3 + sd))
    if ((t + sd) % 2.9) < .13 and e.get('gap', 0) < .16: e['open'] = .12
    h = (h[0] + 1.6 * math.sin(t * 1.3 + sd), h[1] + 1.2 * math.sin(t * 1.9 + sd), h[2] + 1.3 * math.sin(t * 1.1 + sd * 2)); x, y = pos or SPOTS[name]
    q = BOP[0] * (0 if k.get('dance') else 1); d = pulse(t); s = math.cos(math.pi * t / BEAT + (0 if name in ('MAX', 'BIGRON') else math.pi)); h = (h[0] + 2 * s * q, h[1] + (21 * d - 7) * q, h[2] + 8 * s * q); up = .18 * (1 - d) * q
    if name == 'MAX' and q and 'base' not in k: k['dance'] = dict(drop=.21 - up, hx=.03 * s, side=3.5 * s, bend=3 * d, steps=((-.10, 0, 0), (.10, 0, 0))); up = 0
    r = character(S, name, (x, y, 3.05 + up + .012 * math.sin(t * 2.4 + sd)), yaw, 1, e, L, R, h, lean=(.8 * math.sin(t * 1.7 + sd), 1.1 * math.sin(t * 1.2 + sd) + 2.5 * s * q * (name != 'MAX')), **k); meta[name] = r['top']; return r
R0 = ('rest', 'rest'); N0 = (0, 0, 0)
def trio(S, t, dt, meta, D=None, B=None, P=None):
    for n, k in (('DALE', D or [(0, 'worry', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])): actor(S, t, dt, n, k, meta=meta)
def bw(x, y, z): return tuple(BULL @ Vector((x, y, z)))
def lk(t0, order):
    """buzz-in choreography for the lock-in beat"""
    return {n: [(0, e0, *R0, N0), (a - .28, e0, 'buzzup', 'rest', (4, 0, 0)), (a, e1, 'buzz', 'rest', (0, 6, 0)), (a + .5, e1, *R0, N0)] for n, a, e0, e1 in order}
W0 = lambda k, w: next(l['w0'][w] for l in LN if l['shot'] == k and l['who'])       # when a word is spoken
