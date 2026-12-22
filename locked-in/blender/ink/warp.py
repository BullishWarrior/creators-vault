"""Acting beats were blocked against the first recording. Map between that shot clock and the current one, anchored on every line's start and end."""
import json, os
import numpy as np
def make(TM):
    OLD = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'timing_v3.json')))
    def anchors(L):
        A = {}
        for l in L:
            a = A.setdefault(l['shot'], dict(s=l['t0'], p=[0.]))
            if l['who']: a['p'] += [l['t0'] - a['s'], l['t1'] - a['s']]
        return {k: np.maximum.accumulate(np.array(a['p']) + np.arange(len(a['p'])) * 1e-6) for k, a in A.items()}
    O, N = anchors(OLD['lines']), anchors(TM['lines'])
    def m(x, a, b): return float(b[-1] + x - a[-1]) if x >= a[-1] else float(np.interp(x, a, b))      # after the last line time runs 1:1
    return (lambda k, d: m(d, N[k], O[k])), (lambda k, d: m(d, O[k], N[k]) if d >= 0 else d), {k: float(v[-1]) for k, v in O.items()}
