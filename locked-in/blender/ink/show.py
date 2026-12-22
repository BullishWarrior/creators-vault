"""Episode 1 renderer. python show.py <timing.json> <out_dir> <worker> <n_workers> [fps]   |   ... <out_dir> at t1,t2,t3"""
import sys, json, os, time
from studio import *
TJ, OUT = sys.argv[1:3]; TM = json.load(open(TJ)); LN = TM['lines']; TOTAL = TM['total']
SH = {}
for l in LN: SH.setdefault(l['shot'], [l['t0'], l['end']])[1] = l['end']
import warp; OLDT, NEWT, LE = warp.make(TM)      # LE: when the last line of a shot ends, on the acting clock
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
def actor(S, t, dt, name, keys, pos=None, yaw=0, meta=None, arms=None, hd=None, **k):
    e, L, R, h = pose_at(keys, dt); L, R = arms or (L, R); h = hd or h; L, R = [(mix(p[0], (p[0][0], p[0][1] - .12, p[0][2]), 1), (p[1][0], p[1][1] - .16, p[1][2] + .17 * min(max((-.45 - p[1][2]) / .25, 0), 1)), p[2]) if p and name == 'BIGRON' else p for p in (L, R)]; ev = env_at(t, name); sd = {'MAX': 0, 'BIGRON': 1.7, 'DALE': 3.1, 'PRIYA': 4.4}[name]
    if ev is not None:
        g = round(ev * .17 / .03) * .03; g = min(g, .15 if name == 'DALE' else .18)
        e = dict(e, gap=max(g, .02 if e.get('teeth') else 0), teeth=1 if (g < .10 and e.get('teeth')) else 0); h = (h[0] + 2.5 * math.sin(t * 5 + sd), h[1] - 5 * ev, h[2] + 2 * math.sin(t * 3.3 + sd))
    if ((t + sd) % 2.9) < .13 and e.get('gap', 0) < .16: e['open'] = .12
    h = (h[0] + 1.6 * math.sin(t * 1.3 + sd), h[1] + 1.2 * math.sin(t * 1.9 + sd), h[2] + 1.3 * math.sin(t * 1.1 + sd * 2)); x, y = pos or SPOTS[name]
    r = character(S, name, (x, y, 3.05 + .012 * math.sin(t * 2.4 + sd)), yaw, 1, e, L, R, h, lean=(.8 * math.sin(t * 1.7 + sd), 1.1 * math.sin(t * 1.2 + sd)), **k); meta[name] = r['top']; return r
R0 = ('rest', 'rest'); N0 = (0, 0, 0)
def trio(S, t, dt, meta, D=None, B=None, P=None):
    for n, k in (('DALE', D or [(0, 'worry', *R0, N0)]), ('BIGRON', B or [(0, 'grump', *R0, N0)]), ('PRIYA', P or [(0, 'smug', *R0, N0)])): actor(S, t, dt, n, k, meta=meta)
def bw(x, y, z): return tuple(BULL @ Vector((x, y, z)))
def lk(t0, order):
    """buzz-in choreography for the lock-in beat"""
    return {n: [(0, e0, *R0, N0), (a - .28, e0, 'buzzup', 'rest', (4, 0, 0)), (a, e1, 'buzz', 'rest', (0, 6, 0)), (a + .5, e1, *R0, N0)] for n, a, e0, e1 in order}

import bend
W0 = lambda k, w: next(l['w0'][w] for l in LN if l['shot'] == k and l['who'])       # when a word is spoken
D0 = SH['fire'][0]; CUTIN = W0('inside', 4) - .10; FZ0 = W0('roar', 5); beat = lambda t: (t - D0) / bend.BEAT       # Max dances; cut inside on "until"; freeze on "was"
FSH = bend.phase_for(beat(FZ0), 2.6); _b = beat(FZ0) + FSH; FZB = _b + (2.6 - _b % 3)              # frozen at the bottom of the drop
def is_in(t): k = shot_at(t); return k in ('tease_eyes', 'inside2') or (k == 'inside' and t >= CUTIN)
def dancing(t): return shot_at(t) in ('fire', 'roar', 'fact') or (shot_at(t) == 'inside' and t < CUTIN)
def dancer(S, t, dt, m, keys, pos, yaw=0):
    k = shot_at(t); b = beat(t) + (FSH if k == 'roar' else 0); b = min(b, FZB) if k == 'roar' else b; d, L, R, h = bend.pose(b + 3); actor(S, t, dt, 'MAX', [(q[0], q[1], 'rest', 'rest', N0) for q in keys], pos, yaw, m, arms=(L, R), hd=h, dance=d)
def frame(S, t):
    k = shot_at(t); a, b = SH[k]; d = b - a; u = (t - a) / d; dt = OLDT(k, t - a); m = {}; hud = dict(shot=k, u=u); fl = 1 + .18 * math.sin(t * 23) + .12 * math.sin(t * 37 + 1); shake = 0
    o = dict(period=8.0, fog=('#4b5f5e', 9, 14, .35), bg='#17131a', lights=[]); FL = lambda s, r=1.8: o['lights'].append((bw(0, -.7, .9), '#ff8a3a', r, s * fl))
    sc = dict(BIGRON=0, PRIYA=0, DALE=0)
    if t >= SH['a1'][0]: sc.update(BIGRON=1, PRIYA=1)
    if t >= SH['a2'][0]: sc.update(PRIYA=2, DALE=1)
    if t >= SH['a3'][0] + NEWT('a3', .5): sc.update(PRIYA=4, BIGRON=3)
    lit = ('DALE',) if t >= SH['scores'][0] + NEWT('scores', 1.6) else (); hud['score'] = sc; HM = ('mic', )
    def MX(*keys, pos=None, yaw=0): return actor(S, t, dt, 'MAX', [(q[0], q[1], q[2], q[3] if len(q) > 3 and q[3] else 'mic', q[4] if len(q) > 4 else N0) for q in keys], pos, yaw, m)
    inside = is_in(t); FEETZ = 3.05
    if not inside: dynamic(S, t, sc, lit)
    heat = 0; door = 0; dale_in = False
    hx, hy, hz = SPOTS['MAX'][0], SPOTS['MAX'][1], 3.45
    if k == 'tease_bull':
        heat = .9; FL(2.6); fire(S, t); puffs(S, t, bw(3.6, -.12, 2.6), (1.5, -1.3, .1), 11, .40); shake = .035 * math.sin(t * 60) * (t % .7 < .3); cam = (mix((-8.6, -6.6, 1.5), (-7.9, -3.6, 2.2), ease(u)), mix((-9.4, 3.2, 2.6), (-8.6, 2.6, 3.1), ease(u)), 34); o.update(amb=.50, tint='#b9b4e0'); hud['label'] = ('???', bw(-.2, -.8, 3.7))
    elif inside:
        dt = OLDT(k, t - a); dark = k == 'tease_eyes'; X = [(0, 'pain', 'chest', 'chest', (-6, 0, -4)), (.45, 'scream', 'wide' if not dark else 'chest', 'chest', (5, -4, 5)), (.95, 'scream', 'chest', 'chest', (-6, -4, -5))] if dark else [(0, 'worry', 'chest', 'chest', (-14, 0, -4)), (.9, 'pain', 'shrug', 'chest', (12, 4, 4)), (1.9, 'pain', 'chest', 'shrug', (-6, -4, -4))] if k == 'inside' else [(0, 'pain', 'shrug', 'shrug', N0), (1.0, 'wow', 'shrug', 'shrug', (0, -2, 6)), (LE.get('inside2', 0) + .35, 'dead', 'chest', 'chest', (0, 2, 0))]
        r = actor(S, t, dt, 'DALE', X, (0, -.15), 0, m, legs=False); g = .7 if dark else 1.0; S.anchor = (0, 0, 0); z0 = 3.05
        cam = (mix((.35, -4.2, z0 + .35), (-.10, -2.7, z0 + .42), ease(u)), (0, 0, z0 + .42), 62, 5 * math.sin(t * 2.2)) if dark else (mix((1.7, -4.3, z0 + .1), (-1.2, -3.6, z0 + .6), ease(u)), (0, 0, z0 + .20), 66, 3 * math.sin(t * 1.4)) if k == 'inside' else (mix((-1.2, -3.5, z0 + .3), (.5, -2.9, z0 + .5), ease(u)), (0, 0, z0 + .30), 62, -3)
        if dark: o.update(amb=.045, eyes=True, weight=2.6); m.clear()
        else:
            o.update(amb=.62, tint='#ffc9a0'); o['lights'] += [((0, -.9, z0 - 1.5), '#ff6a22', 1.9, (1.3 + 1.0 * (u if k == 'inside' else 1)) * fl)]; puffs(S, t, (-1.0, .6, z0 - 1.2), (.1, 0, .6), 6, .22, 1.8, key='a'); puffs(S, t + .5, (1.0, .6, z0 - 1.2), (-.1, 0, .6), 6, .22, 1.7, key='b')
        o['fog'] = None; hud['pain'] = None if dark else (4 + 3 * u if k == 'inside' else 7 + 1.5 * u)
    elif k == 'tease_trio':
        trio(S, t, dt, m, [(0, 'worry', *R0, (-10, 0, 0)), (.9, 'shock', *R0, (8, 0, 0))], [(0, 'grump', *R0, N0), (.8, 'angry', *R0, (10, 0, 0))], [(0, 'smug', *R0, N0), (1.1, 'neutral', *R0, (-12, 0, 0))]); cam = (mix((-3.6, -3.4, 2.9), (2.6, -3.4, 3.3), ease(u)), mix((-1.7, 3.1, 3.1), (1.3, 3.1, 3.1), ease(u)), 34); o.update(amb=.72, tint='#d8d2ee')
    elif k in ('intro', 'intro2'):
        MX((0, 'grin', 'down'), (.25, 'wow', 'wide', None, (0, -4, 3)), (1.3, 'grin', 'low', None, (4, 0, 5))) if k == 'intro' else MX((0, 'grin', 'low', None, (4, 0, 5)), (.5, 'talk', 'present', None, (-6, 0, 0)), (1.7, 'sly', 'side', None, (-12, 0, -4)), (2.6, 'grin', 'chest', None, (0, 0, 4)))
        if k == 'intro': trio(S, t, dt, m); bull(S); crowd(S, t, 1); m.pop('DALE', 0); m.pop('BIGRON', 0); m.pop('PRIYA', 0); cam = (mix((-3.0, -9.6, 7.4), (hx + .25, -3.5, 3.55), ease(u * 1.25)), mix((CX, 8, 5.9), (hx + .05, .4, 3.3), ease(u * 1.3)), 35 + 13 * ease(u * 1.25))
        else: bull(S); actor(S, t, dt, 'DALE', [(0, 'worry', *R0, N0)], meta={}); actor(S, t, dt, 'BIGRON', [(0, 'grump', *R0, N0)], meta={}); cam = (mix((hx + 1.5, -4.2, 3.6), (hx - 1.5, -3.5, 3.4), ease(u)), (hx, .4, 3.2), 50)
    elif k.startswith('meet_'):
        n = {'ron': 'BIGRON', 'priya': 'PRIYA', 'dale': 'DALE'}[k[5:]]; x, y = SPOTS[n]; s = dict(BIGRON=1, PRIYA=-1, DALE=1)[n]
        K = dict(BIGRON=[(0, 'grump', *R0, N0), (.75, 'angry', 'chest', 'rest', (6, -3, 5)), (1.5, 'grin', 'cross', 'cross', (-4, -4, -3))], PRIYA=[(0, 'neutral', *R0, N0), (.6, 'smug', 'chin', 'rest', (8, 0, 6)), (1.2, 'proud', 'shrug', 'rest', (-6, -3, -4))], DALE=[(0, 'happy', *R0, N0), (.7, 'worry', 'shrug', 'rest', (-10, 0, -4)), (1.5, 'worry', 'shrug', 'shrug', (4, 3, 6)), (2.0, 'pain', 'chest', 'chest', (0, 0, -5)), (LE.get('meet_dale', 0) + .25, 'dead', *R0, (0, 3, 0)), (LE.get('meet_dale', 0) + 1.2, 'worry', *R0, (0, 0, -7))])[n]
        for q in ('DALE', 'BIGRON', 'PRIYA'): actor(S, t, dt, q, K if q == n else [(0, dict(DALE='worry', BIGRON='grump', PRIYA='smug')[q], *R0, (0, 0, 0))], meta=m if q == n else {})
        w = out(dt / .45); A = (x + s * 2.6, -4.6, 3.9); B = (x + s * 1.0, -.95, 3.5); C = (x - s * .7, -.75, 3.35); cam = (mix(mix(A, B, w), C, ease(u) * w), (x, y, 3.16), 48, s * 5 * (1 - w))
    elif k == 'machine':
        MX((0, 'sly', 'side'), (1.4, 'wow', 'wide', None, (-10, -4, 0)), pos=(-6.0, -.6), yaw=-14); puffs(S, t, bw(3.6, -.12, 2.6), (1.0, -.8, .1), 5, .2); m.pop('MAX'); bull(S); an = math.radians(-128 + 62 * ease(u)); cam = ((BULL.translation.x + .6 + 8.2 * math.cos(an), 3.2 + 8.2 * math.sin(an), 2.0 + 1.8 * ease(u)), (BULL.translation.x + .5, 3.4, 3.35), 33); hud['label'] = ('BRAZEN BULL', bw(.4, 0, 4.15))
    elif k == 'machine2':
        MX((0, 'talk', 'present', None, (6, 0, 0)), (.9, 'talk', 'chest', None, (0, 0, 4)), (1.6, 'sly', 'side', None, (-8, 2, -5))); bull(S); cam = (mix((-3.4, -4.4, 3.2), (-4.3, -3.4, 3.7), ease(u)), (-5.45, .6, 3.3), 45)
    elif k in ('q1', 'q2', 'q3'):
        E3 = k == 'q3'; trio(S, t, dt, m, [(0, 'worry', *R0, (0, 0, 0)), (.9, 'dead', 'chin', 'rest', (10, 0, 6)), (2, 'worry', *R0, (-6, 0, 0))], [(0, 'neutral', *R0, (-8, 0, 0)), (1.2, 'grump', 'chin', 'rest', (4, 4, 0))], [(0, 'neutral', *R0, (-10, 0, 0)), (1.0, 'smug', 'rest', 'chin', (6, 0, 4))]); s = {'q1': 1, 'q2': -1, 'q3': 1}[k]
        cam = (mix((s * 3.0, -4.8, 4.6), (-s * 1.6, -4.0, 3.4), ease(u)), (0, 3.0, 3.75), 33) if not E3 else (mix((0, -7.2, 5.4), (.6, -4.2, 3.3), ease(u)), (0, 3.0, 3.75), 34, 3 * math.sin(u * 3))
    elif k.endswith('_lock'):
        w = {'q1_lock': (('BIGRON', .55, 'grump', 'proud'), ('PRIYA', 1.0, 'smug', 'proud'), ('DALE', 1.6, 'worry', 'happy')), 'q2_lock': (('PRIYA', .5, 'smug', 'proud'), ('DALE', 1.05, 'worry', 'worry'), ('BIGRON', 1.6, 'grump', 'angry')), 'q3_lock': (('PRIYA', .6, 'neutral', 'smug'), ('BIGRON', 1.2, 'worry', 'grump'), ('DALE', 2.1, 'pain', 'shock'))}[k]; L = lk(a, w); trio(S, t, dt, m, L['DALE'], L['BIGRON'], L['PRIYA']); hud['lock'] = {n: q for n, q, _, _ in w}
        s = -1 if k == 'q2_lock' else 1; an = math.radians(-90 + s * (34 - 56 * ease(u))); cam = ((7.4 * math.cos(an), 3.0 + 7.4 * math.sin(an), 3.1 + .5 * u), (0, 3.0, 3.75), 33, -s * 2)
    elif k in ('a1', 'a2', 'a3'):
        MX((0, 'sly', 'chin'), (.12, 'wow', dict(a1='up', a2='wide', a3='tocam')[k], None, (0, -4, 5)), (.9, 'grin', 'present', None, (-5, 0, -3))); bull(S); actor(S, t, dt, 'DALE', [(0, 'worry', *R0, N0)], meta={}); s = -1 if k == 'a2' else 1; w = out(dt / .35); cam = (mix(mix((hx + s * 1.8, -5.4, 3.0), (hx + s * .9, -3.3, 3.3), w), (hx - s * .3, -3.0, 3.6), ease(u)), (hx, .4, 3.3), 48, s * 6 * (1 - w)); shake = 0
    elif k in ('a1_dale', 'a2_ron', 'loser2'):
        n = 'BIGRON' if k == 'a2_ron' else 'DALE'; x, y = SPOTS[n]; K = dict(a1_dale=[(0, 'shock', *R0, N0), (.35, 'sad', 'shrug', 'shrug', (0, 6, -6)), (LE.get('a1_dale', 0) + .3, 'dead', *R0, (0, 3, 0))], a2_ron=[(0, 'shock', *R0, N0), (.25, 'angry', 'tocam', 'rest', (0, 0, 4)), (.9, 'angry', 'buzz', 'buzz', (-6, 5, -4)), (LE.get('a2_ron', 0) + .3, 'grump', 'cross', 'cross', (0, 2, 0))], loser2=[(0, 'shock', 'chest', 'chest', N0), (.45, 'worry', 'cheeks', 'rest', (5, 0, 7)), (1.4, 'sad', *R0, (0, 6, -5)), (LE.get('loser2', 0) + .9, 'dead', *R0, (0, 2, 4))])[k]
        for q in ('DALE', 'BIGRON', 'PRIYA'): actor(S, t, dt, q, K if q == n else [(0, 'smug' if q == 'PRIYA' else 'proud', *R0, (12 if q == 'PRIYA' else -14, 0, 0))], meta=m if q == n else {})
        s = -1 if n == 'BIGRON' else 1; cam = (mix((x + s * 1.3, -1.4, 3.7), (x - s * .5, -.55, 3.3), ease(u)), (x, y, 3.24), 47, s * 3 * (1 - 2 * u))
    elif k == 'scores':
        trio(S, t, dt, m, [(0, 'worry', *R0, (8, 0, 0)), (1.7, 'shock', *R0, (0, 0, 0))], [(0, 'worry', *R0, N0), (1.7, 'grin', *R0, (-14, 0, 4))], [(0, 'smug', *R0, N0), (1.7, 'happy', *R0, (12, 0, 0))]); w = ease((dt - .2) / 1.7); cam = (mix((3.6, -2.4, 2.5), (-1.9, -1.5, 2.9), w), mix((2.0, 3, 2.5), (-2.3, 3, 2.75), w), 32)
    elif k == 'loser':
        x, y = SPOTS['DALE']; actor(S, t, dt, 'DALE', [(0, 'shock', *R0, N0), (.7, 'shock', 'chest', 'chest', (0, -4, 0))], meta=m); actor(S, t, dt, 'BIGRON', [(0, 'grin', 'rest', 'side', (-20, 0, 0))], meta={}); cam = (mix((x + 1.2, -2.6, 3.4), (x + .1, .05, 3.55), ease(u)), (x, y, 3.42), 36, 6 * ease(u)); o.update(amb=.8); o['lights'] += [((x + .3, .8, 6.2), '#ffe2a8', 2.2, .8)]
    elif k == 'door':
        dale_in = True; w = (dt - .75) / .35; door = 1 - min(max(w, 0), 1) ** 2; bull(S, door); shake = .05 * math.sin(dt * 70) * math.exp(-(dt - 1.1) * 7) if dt > 1.1 else 0; c = bw(-.2, -.9, 2.8); cam = (mix(bw(1.5, -5.4, 3.3), bw(-.5, -4.6, 3.0), ease(u)), c, 50, 2 * math.sin(t)); hud['slam'] = SH[k][0] + 1.1
        if door > .03: r = character(S, 'DALE', bw(-.18, -.72, 2.40), -24, .92, EX['pain'] if dt < .5 else EX['scream'], None, None, (6 * math.sin(t * 9), 0, 4 * math.sin(t * 7)), bust=True, legs=False); m['DALE'] = r['top']
    elif k == 'fire':
        heat = .9 * ease((dt - 1.0) / 1.6); p = ease((dt - .75) / .7); fire(S, t, p); FL(2.4 * p); bull(S, 0, heat); dancer(S, t, dt, m, [(0, 'grin'), (.6, 'talk'), (2.2, 'grin')], (-5.55, -1.5), -4); cam = (mix((-7.4, -8.6, 2.2), (-5.9, -7.6, 2.9), ease(u)), mix((-6.35, 0, 2.35), (-6.0, 0, 2.25), ease(u)), 54); o.update(amb=1 - .35 * p); hud['pain'] = 1 + 3 * u; puffs(S, t, bw(3.6, -.12, 2.6), (1.0, -.8, .1), int(1 + 6 * p), .24)
    elif k == 'inside':
        w = (t - a) / (CUTIN - a); heat = 1; fire(S, t); FL(2.4); bull(S, 0, 1, shake=.012 * math.sin(t * 50)); puffs(S, t, bw(3.6, -.12, 2.6), (1.0, -.8, .1), 6, .24); dancer(S, t, dt, m, [(0, 'grin'), (.5, 'talk')], (-5.55, -1.5), -4); cam = (mix((-4.4, -6.3, 1.9), (-5.0, -5.6, 2.3), ease(w)), mix((-5.8, 0, 2.50), (-5.75, 0, 2.55), w), 44, -3); o.update(amb=.72); hud['pain'] = 4 + .5 * w; hud['cut'] = 1
    elif k == 'roar':
        heat = 1; fire(S, t); FL(2.2); dancer(S, t, dt, m, [(0, 'talk'), (.9, 'grin'), (1.6, 'sly'), (2.05, 'wow')], (-5.55, -1.5), -4); bull(S, 0, heat, shake=.02 * math.sin(t * 50)); puffs(S, t, bw(3.6, -.12, 2.6), (1.2, -.2, .2), 6, .26); cam = (mix((-7.2, -7.8, 2.4), (-5.9, -6.0, 2.4), ease(u)), mix((-6.1, 0, 2.3), (-5.8, 0, 2.2), ease(u)), 49); o.update(amb=.8)
    elif k == 'roar2':
        heat = 1; fire(S, t); FL(2.8, 2.0); q = math.exp(-u * 1.2); bull(S, 0, 1, shake=.05 * math.sin(t * 70) * q); puffs(S, t * 1.5, bw(3.62, -.16, 2.58), (3.0, -1.9, .1), 15, .62, 1.1, key='a'); puffs(S, t * 1.5 + .4, bw(3.62, .16, 2.58), (3.2, .7, .1), 13, .50, 1.1, key='b'); shake = .05 * q; cam = (mix(bw(7.4, -4.6, 1.8), bw(6.0, -3.4, 2.3), out(u)), bw(3.5, -.1, 2.75), 34, -5 + 8 * u); o.update(amb=.62, tint='#ffd9c0'); hud['pain'] = 10
    elif k == 'fact':
        heat = .5; dancer(S, t, dt, m, [(0, 'talk'), (1.3, 'proud'), (2.2, 'grin'), (3.4, 'sly')], (-5.55, -1.5), -4); bull(S, 0, heat); puffs(S, t, bw(3.6, -.12, 2.6), (.6, -.4, .2), 5, .22); fire(S, t, .35); FL(.8); cam = (mix((-4.3, -7.6, 2.0), (-7.0, -6.6, 2.7), ease(u)), mix((-5.8, 0, 2.3), (-5.75, 0, 2.3), ease(u)), 51)
    elif k in ('after', 'after2'):
        x, y = SPOTS['DALE']; K = [(0, 'dead', *R0, (0, 0, -7)), (.9, 'dead', *R0, (10, 0, -3))] if k == 'after' else [(0, 'dead', *R0, (0, 0, -3)), (.15, 'proud', 'shrug', 'rest', (0, -2, 6)), (.9, 'dead', *R0, (0, 4, 8))]
        actor(S, t, dt, 'DALE', K, meta=m, over=dict(soot=1, skin='#e9977a')); actor(S, t, dt, 'BIGRON', [(0, 'shock', *R0, (-22, 0, 0)), (1.1, 'grin', *R0, (-22, 0, 0))], meta={}); puffs(S, t, (x, y - .05, 4.05), (.1, -.1, .7), 8, .20, 1.6, '#8d8890', .4)
        cam = (mix((x - 1.6, -3.2, 3.9), (x + .2, -1.6, 3.6), ease(u)), (x, y, 3.45), 46) if k == 'after' else (mix((x + .7, -.7, 3.5), (x - .5, .0, 3.35), ease(u)), (x, y, 3.45), 42, -4 + 6 * u)
    elif k == 'next':
        MX((0, 'talk', 'chest', None, (0, 0, 4)), (.9, 'sly', 'side', None, (14, 0, 4)), (1.7, 'sly', 'wide', None, (4, 0, -4)), pos=(4.0, .8)); cam = (mix((2.4, -5.2, 3.0), (5.2, -4.6, 3.7), ease(u)), (4.8, 1.4, 3.2), 42)
    else:
        MX((0, 'sly', 'tocam', None, (0, 0, -4)), (.75, 'grin', 'chest', None, (4, 0, 5)), (1.5, 'sly', 'tocam', None, (0, 4, 0)), (2.4, 'grin', 'tocam', None, (0, 0, 6))); bull(S); actor(S, t, dt, 'DALE', [(0, 'worry', *R0, N0)], meta={}); cam = (mix((hx + 1.3, -4.6, 3.2), (hx - .1, -2.0, 3.55), ease(u)), (hx, .4, 3.25), 40, 3 * math.sin(t * 1.5))
    if k in ('tease_bull',): bull(S, 0, heat, shake=shake)
    if k in ('after', 'tease_trio'): bull(S)
    loc, tgt, lens, roll = (*cam, 0) if len(cam) == 3 else cam; hh = lambda s, f=1: .022 * (math.sin(t * 1.9 * f + s) + .6 * math.sin(t * 3.1 * f + 2 * s)); loc = np.array(loc) + [hh(1), hh(2), hh(3)]; tgt = np.array(tgt) + [hh(4) + shake, 0, hh(5) + shake * .7]
    S.camera(tuple(loc), tuple(tgt), lens, 1080, 1920, 1, roll + 12 * hh(6)); o['focus'] = float(np.linalg.norm(loc - tgt)) * .95
    hud['heads'] = {n: S.project(p) for n, p in m.items()}
    if 'label' in hud: hud['label'] = (hud['label'][0], S.project(hud['label'][1]))
    return o, hud

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[3] == 'dance':      # python show.py <timing> <out> dance <worker> <n>: only the dance shots, 30 fps (half frames end in h)
        w, n = int(sys.argv[4]), int(sys.argv[5]); J = [(f'{i // 2:05d}' + 'h' * (i % 2), (i / 2 + .01) / 15) for i in range(int(TOTAL * 30)) if dancing((i / 2 + .01) / 15)]; jobs = [q for j, q in enumerate(J) if (j // 8) % n == w]
    elif sys.argv[3] == 'at': jobs = [(f'{float(x):06.2f}', float(x)) for x in sys.argv[4].split(',')]
    else: w, n = int(sys.argv[3]), int(sys.argv[4]); fps = int(sys.argv[5]) if len(sys.argv) > 5 else 15; N = int(TOTAL * fps); ch = 8; jobs = [(f'{i:05d}', (i + .01) / fps) for i in range(N) if (i // ch) % n == w]
    ST, IN = None, None; import gc; cur = None
    for nm, t in jobs:
        fn = f'{OUT}/{nm}.jpg'
        if os.path.exists(fn): continue
        ins = is_in(t)
        if cur != ins:
            S = Scene(); (interior if ins else build)(S)
            if ins:
                for p in S.parts[1:]: p['ob'].matrix_world = Matrix.Translation((0, 0, 3.05)) @ p['ob'].matrix_world; p['Mi'] = np.array(p['ob'].matrix_world.inverted(), np.float32)
            cur = ins
        t0 = time.time(); S.clear(); o, hud = frame(S, t); t1 = time.time(); im = S.render(None, **o); im.save(fn + '.tmp', 'JPEG', quality=94); json.dump(hud, open(f'{OUT}/{nm}.json', 'w')); os.replace(fn + '.tmp', fn); print(nm, hud['shot'], round(t1 - t0, 2), round(time.time() - t1, 2), flush=True)
