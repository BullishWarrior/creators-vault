"""Original synthesised music bed + SFX for Episode 1 (numpy, no samples, no licences).
python audio.py <out.wav>
"""
import sys, wave, math, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import plan
SR = 44100; rng = np.random.default_rng(7)
N = int((plan.TOTAL + 1.0) * SR); mix = np.zeros(N, np.float32)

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

# ------------------------------------------------------------ music
BPM = 104; B = 60 / BPM; S16 = B / 4
def midi(m): return 440 * 2 ** ((m - 69) / 12)
PROG = [(45, [57, 60, 64]), (41, [53, 57, 60]), (43, [55, 59, 62]), (40, [52, 56, 59])]   # Am F G E
mus = np.zeros(N, np.float32)
bars = int((plan.TOTAL + 1) / (4 * B)) + 1
for bar in range(bars):
    t0 = bar * 4 * B; root, tri = PROG[bar % 4]
    sec = 'low' if t0 < 7 else 'full'
    # bass: driving 8ths
    for k in range(8):
        add(mus, tone(midi(root - 12 + (12 if k % 4 == 3 else 0)), B / 2 * .9, 'saw', .22, .004, .08, .5, .05), t0 + k * B / 2)
    # pad
    for nt in tri: add(mus, tone(midi(nt), 4 * B, 'tri', .05, .3, .2, .8, .6), t0)
    # arp staccato (plucky square), 16ths pattern
    pat = [0, 1, 2, 1, 2, 1, 0, 2]
    if sec == 'full':
        for k in range(16):
            if k % 2 == 0 or k % 4 == 3: add(mus, tone(midi(tri[pat[k % 8] % 3] + 12), S16 * .8, 'sq', .07, .002, .04, .2, .03), t0 + k * S16)
    # drums
    for k in range(16):
        tt = t0 + k * S16
        if k in (0, 8) or (k == 10 and bar % 2): n = int(.18 * SR); tt_ = np.arange(n) / SR; add(mus, np.sin(2 * np.pi * (110 * np.exp(-tt_ * 18) + 40) * tt_) * np.exp(-tt_ * 12) * .55, tt)
        if k in (4, 12): add(mus, noise(.16) * np.exp(-np.arange(int(.16 * SR)) / SR * 22) * .22 + tone(190, .16, 'sin', .15, .001, .05, .0, .05), tt)
        if k % 2 == 0: add(mus, noise(.05) * np.exp(-np.arange(int(.05 * SR)) / SR * 70) * .06, tt)
    # fill every 4 bars
    if bar % 4 == 3:
        for k in range(6): add(mus, noise(.08) * np.exp(-np.arange(int(.08 * SR)) / SR * 30) * .18, t0 + (3 + k / 6) * B)
mus *= .55
mix += mus

# ------------------------------------------------------------ sfx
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

S = []
def ev(t, x, g=1.0): add(mix, x, t, g)
for s in plan.SHOTS:
    t0, k = s['t0'], s['kind']; R = s.get('R')
    if k == 'cold': ev(t0 + .05, sfx_scream(1.3, .6, 820)); ev(t0 + .0, sfx_boom(.7)); ev(t0 + .3, sfx_fire(2.2, .3))
    elif k == 'logo': ev(t0 + 0, sfx_whoosh(.8, .5)); ev(t0 + .55, sfx_boom(1.0))
    elif s['id'] == 'intro': ev(t0 + .1, sfx_applause(4.6, .45))
    elif s['id'] == 'meet': [ev(t0 + i * 2, sfx_whoosh(.35, .35)) for i in range(3)]
    elif s['id'] == 'rules': ev(t0 + 1.8, sfx_clang(.35, 220))
    elif k == 'device':
        ev(t0, sfx_whoosh(.7, .5)); ev(t0 + .2, sfx_clang(.4, 180))
        if R['dev'] == 'BULL': ev(t0 + .3, sfx_fire(2.8, .3))
    elif k == 'question': ev(t0 + .1, sfx_whoosh(.4, .35)); ev(t0 + 2.6, sfx_drumroll(1.6, .25))
    elif k == 'lockin':
        for i in range(3): ev(t0 + i * 1.1 + .55, sfx_lock(.8)); ev(t0 + i * 1.1 + .1, sfx_tick(.3))
    elif k == 'answer':
        ev(t0, sfx_drumroll(1.2, .25)); ev(t0 + 1.2, sfx_boom(.6))
        for n_, p in R['picks'].items():
            pass
        ev(t0 + 1.25, sfx_ding(.5)); ev(t0 + 1.3, sfx_applause(1.8, .35)); ev(t0 + 1.9, sfx_buzz(.55)); ev(t0 + 1.3, sfx_gasp(.3))
    elif k == 'punish':
        dev = R['dev']; ev(t0 + .1, sfx_clang(.5, 160)); ev(t0 + .3, sfx_gasp(.35))
        if dev == 'BULL':
            ev(t0 + 1.7, sfx_clang(.8, 140)); ev(t0 + 1.8, sfx_fire(3.6, .4)); ev(t0 + 2.2, sfx_hiss(2.0, .22)); ev(t0 + 3.4, sfx_scream(1.5, .55, 700)); ev(t0 + 4.2, sfx_scream(.9, .45, 880))
        elif dev == 'STOCKS':
            ev(t0 + .3, sfx_clang(.4, 200)); ev(t0 + .5, sfx_scream(.5, .35, 640))
            for i in range(10): ev(t0 + 1.9 + i * .3, sfx_splat(.9)); ev(t0 + 1.95 + i * .3, sfx_scream(.25, .2, 600 + 40 * i)) if i % 3 == 0 else None
            ev(t0 + 3.4, sfx_applause(2.5, .3))
        else:
            ev(t0 + 1.7, sfx_clang(.9, 120)); ev(t0 + 1.9, sfx_hiss(1.0, .18)); ev(t0 + 3.4, sfx_scream(1.5, .55, 640)); ev(t0 + 4.3, sfx_clang(.5, 130)); ev(t0 + 4.6, sfx_scream(.8, .45, 760))
        ev(t0 + 5.6, sfx_wah(.5))
    elif k == 'outro': ev(t0, sfx_applause(5.6, .5)); ev(t0 + .1, sfx_boom(.7)); ev(t0 + 3.1, sfx_whoosh(.6, .4))

# duck the music slightly under SFX peaks and normalise
mix = np.tanh(mix * .9)
peak = np.max(np.abs(mix)); mix = mix / peak * .92
fade = np.minimum(1, (N - np.arange(N)) / (1.2 * SR)); mix = (mix * fade).astype(np.float32)
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ep1_audio.wav'
w = wave.open(out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close(); print('wrote', out, len(mix) / SR)
