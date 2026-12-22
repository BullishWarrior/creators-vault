"""synth voices and sound effects (numpy only, original)"""
import math, numpy as np
SR = 44100; rng = np.random.default_rng(7)
def add(buf, x, t, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if i < len(buf) and i >= 0: buf[i:j] += (x[:j - i] * g).astype(np.float32)

def env(n, a=.005, d=.1, s=.6, r=.1):
    e = np.ones(n); na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, max(na, 1)); e[na:na + nd] = np.linspace(1, s, max(nd, 1))[:max(0, n - na)] if n > na else e[na:na + nd]
    e[na + nd:] = s; e[max(0, n - nr):] *= np.linspace(1, 0, min(nr, n)); return e

def tone(f, dur, kind='saw', g=1.0, a=.005, d=.1, s=.6, r=.08, vib=0, sweep=None):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = np.full(n, f, float) if sweep is None else np.linspace(f, sweep, n)
    if vib: fr = fr * (1 + .03 * np.sin(2 * np.pi * vib * t))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    if kind == 'saw': w = 2 * ((ph / (2 * np.pi)) % 1) - 1
    elif kind == 'sq': w = np.sign(np.sin(ph)) * .6
    elif kind == 'tri': w = 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1) - 1) - 1
    else: w = np.sin(ph)
    return (w * env(n, a, d, s, r) * g)

def lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR); y = np.zeros_like(x); p = 0.0
    # simple one-pole via cumulative filtering (vectorised using scipy-free trick: loop in chunks)
    out = np.empty_like(x); prev = 0.0
    for i in range(len(x)): prev = (1 - a) * x[i] + a * prev; out[i] = prev
    return out

def lp_fast(x, fc):
    # box-filter approximation (fast): moving average of width ~ SR/fc
    w = max(1, int(SR / (2 * fc))); k = np.ones(w) / w; return np.convolve(x, k, 'same')

def noise(dur): return rng.standard_normal(int(dur * SR))

def midi(m): return 440 * 2 ** ((m - 69) / 12)
def sfx_boom(g=.9):
    n = int(1.6 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (70 * np.exp(-t * 1.2) + 28) * t) * np.exp(-t * 2.2) + .25 * noise(1.6) * np.exp(-t * 7)) * g
def sfx_whoosh(dur=.7, g=.4):
    n = int(dur * SR); x = noise(dur); x = lp_fast(x, 3000) - lp_fast(x, 500); e = np.sin(np.linspace(0, np.pi, n)) ** 2; return x * e * g * 6
def sfx_buzz(g=.5):
    d = 1.0; return (tone(110, d, 'saw', 1, .004, .05, .9, .08) + tone(117, d, 'saw', .8, .004, .05, .9, .08)) * g * .55
def sfx_ding(g=.5):
    d = 1.4; return (tone(1046.5, d, 'sin', .6, .002, .5, .15, .6) + tone(1568, d, 'sin', .3, .002, .4, .1, .6) + tone(2093, d, 'sin', .15, .002, .3, .05, .5)) * g
def sfx_lock(g=.7):
    a = noise(.05) * np.exp(-np.arange(int(.05 * SR)) / SR * 90); b = tone(1800, .08, 'sin', .5, .001, .03, .0, .04); c = tone(240, .14, 'sin', .6, .001, .06, .0, .06)
    x = np.zeros(int(.35 * SR)); x[:len(a)] += a * .8; x[:len(b)] += b; x[int(.12 * SR):int(.12 * SR) + len(c)] += c; return x * g
def sfx_clang(g=.6, f=300):
    d = 1.8; t = np.arange(int(d * SR)) / SR; x = sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * (3 + m)) * (1 / m) for m in (1, 2.76, 5.4, 8.9)); return x * g * .6
def sfx_fire(dur, g=.35):
    x = noise(dur); x = lp_fast(x, 2500) * (1 + .6 * np.sin(np.linspace(0, dur * 9, len(x)))); pops = np.zeros_like(x)
    for _ in range(int(dur * 25)): i = rng.integers(0, len(x) - 400); pops[i:i + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 40) * .8
    e = np.minimum(1, np.minimum(np.arange(len(x)) / (.2 * SR), (len(x) - np.arange(len(x))) / (.3 * SR))); return (x * 2.2 + pops) * g * e
def sfx_hiss(dur, g=.25):
    x = lp_fast(noise(dur), 6000) * 0 + (noise(dur) - lp_fast(noise(dur), 1800)); e = np.sin(np.linspace(0, np.pi, len(x))) ** .6; return x * e * g
def sfx_splat(g=.8):
    n = int(.35 * SR); t = np.arange(n) / SR; x = lp_fast(noise(.35), 1800) * np.exp(-t * 14) * 3 + np.sin(2 * np.pi * (260 * np.exp(-t * 20) + 60) * t) * np.exp(-t * 16); return x * g
def sfx_scream(dur=1.3, g=.5, f=720):
    n = int(dur * SR); t = np.arange(n) / SR; fr = f * (1 + .22 * np.sin(np.pi * t / dur * .9)) * (1 + .04 * np.sin(2 * np.pi * 9 * t)); ph = 2 * np.pi * np.cumsum(fr) / SR
    x = sum(np.sin(ph * h) / h for h in (1, 2, 3, 4)) * (1 + .5 * np.sin(2 * np.pi * 40 * t)); form = lp_fast(x, 2200); e = env(n, .04, .1, .85, .25); return form * e * g * .5
def sfx_applause(dur, g=.4):
    x = noise(dur); x = lp_fast(x, 6000) - lp_fast(x, 1200); claps = np.zeros_like(x)
    for _ in range(int(dur * 120)): i = rng.integers(0, len(x) - 200); claps[i:i + 160] += rng.standard_normal(160) * np.exp(-np.arange(160) / 25)
    e = np.minimum(1, np.minimum(np.arange(len(x)) / (.3 * SR), (len(x) - np.arange(len(x))) / (.8 * SR))); return (x * 3 + claps * .35) * e * g
def sfx_gasp(g=.3):
    d = .6; x = noise(d); x = lp_fast(x, 3500) - lp_fast(x, 900); e = np.sin(np.linspace(0, np.pi, len(x))) ** 2; return x * e * g * 5
def sfx_wah(g=.45):
    out = np.zeros(int(2.2 * SR))
    for k, (f, d, t_) in enumerate(((233, .45, 0), (220, .45, .5), (208, .45, 1.0), (196, 1.0, 1.5))):
        s = tone(f, d, 'saw', 1, .02, .1, .9, .1, vib=6 if k == 3 else 0, sweep=f * (.8 if k == 3 else 1.0)); s = lp_fast(s, 1200 - 150 * k); out[int(t_ * SR):int(t_ * SR) + len(s)] += s[:len(out) - int(t_ * SR)]
    return out * g
def sfx_drumroll(dur, g=.3):
    n = int(dur * SR); x = np.zeros(n); k = 0; t = 0.0
    while t < dur: i = int(t * SR); m = min(1500, n - i); x[i:i + m] += rng.standard_normal(m) * np.exp(-np.arange(m) / 400); t += .06 - .035 * (t / dur); k += 1
    return x * np.linspace(.3, 1, n) * g
def sfx_tick(g=.4): return tone(1300, .05, 'sin', 1, .001, .02, .0, .03) * g

