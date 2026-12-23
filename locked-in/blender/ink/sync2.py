"""Episode 2 clock. Everything (bop, dance, crank, music, graphics) runs on one 150 BPM grid that starts at 0:00."""
import math, bend
BEAT = .4; bend.BEAT = BEAT; POPT = (.2, .6, 1.0)
def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def pulse(t): return (.5 + .5 * math.cos(2 * math.pi * t / BEAT)) ** 1.4      # 1 on the beat, 0 between
class Sync:
    def __init__(s, TM):
        s.SH = {}; [s.SH.setdefault(l['shot'], [l['t0'], l['end']]).__setitem__(1, l['end']) for l in TM['lines']]
        s.D0 = round(s.SH['tie'][0] / BEAT) * BEAT; fz = next(l['w0'][-1] for l in TM['lines'] if l['shot'] == 'joints'); b = (fz - s.D0) / BEAT; s.FSH = bend.phase_for(b, 2.6); b += s.FSH; s.FZB = b + (2.6 - b % 3); s.FZT = s.D0 + (s.FZB - s.FSH) * BEAT; s.ND = max(s.drops(s.FZB), 1)
    def shot(s, t): return next((k for k, (a, b) in s.SH.items() if a <= t < b), list(s.SH)[-1])
    def bt(s, t):
        b = (t - s.D0) / BEAT; return min(b + s.FSH, s.FZB) if s.shot(t) == 'joints' else b
    def drops(s, b):                                    # one crank step per knee drop
        c = (b - 2.6) / 3; f = math.floor(c); r = (c - f) * 3; return max(f + 1 + (ease((r - 2.45) / .55) if r > 2.45 else 0), 0)
    def droptimes(s): return [s.D0 + (2.6 + 3 * i) * BEAT for i in range(60) if s.D0 + (2.6 + 3 * i) * BEAT < s.SH['joints'][0]] + [s.FZT]
