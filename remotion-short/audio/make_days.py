# Jewel Director Days 2–5: lay narration (George) and Dennis (Callum) takes end to end per day, treat the special
# voices (mirror reflection, thought radio, young Dennis, the room playing lies backwards), add score + effects.
# Writes public/audio/jdN.wav, audio/jdN_stems/*.wav and src/jd/dayN.json (words, segments, marks, envelopes).
import numpy as np, scipy.io.wavfile as w, scipy.signal as sg, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30
rd = lambda p: (lambda r: r[1].astype(np.float32) / 32768.0)(w.read(p))
NM = json.load(open(f'{H}/jd25/narr_all.json')); DM = json.load(open(f'{H}/jd25/den_all.json'))
NARR = [rd(f'{H}/jd25/{m["file"]}') for m in NM]; DEN = [rd(f'{H}/jd25/{m["file"]}') for m in DM]
D1 = [rd(f'{H}/jd1/d{i}.wav') for i in range(6)]; D1T = ['What jewels?', 'Heh. Heh.', 'I was at work.', 'I was in bed.', "I've won.", 'Under.']
rng = np.random.default_rng(3)

def trim(x, pre=0.03, post=0.06, thr=0.02):
    e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); on = np.where(e > thr)[0]
    a, b = (max(0, on[0] - int(pre * SR)), min(len(x), on[-1] + int(post * SR))) if len(on) else (0, len(x))
    y = x[a:b].copy(); f = int(0.006 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y
def bp(x, lo, hi, o=2): b, a = sg.butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return sg.lfilter(b, a, x).astype(np.float32)
def lp(x, hi, o=2): b, a = sg.butter(o, hi / (SR / 2)); return sg.lfilter(b, a, x).astype(np.float32)
def verb(x, taps, keep=1.0):
    n = max(int(d * SR) for d, _ in taps); y = np.zeros(len(x) + n, np.float32); y[:len(x)] += x * keep
    for d, k in taps: m = int(d * SR); y[m:m + len(x)] += x * k
    return y
def mirror(x):   # glassy, a touch brighter and doubled
    y = x + bp(x, 2500, 9000) * 0.5; return verb(y * 0.8, [(0.011, 0.5), (0.029, 0.3), (0.061, 0.18), (0.12, 0.1)])
def radio(x):
    y = np.tanh(bp(x, 380, 3200) * 3.2) * 0.42; c = np.zeros(len(y), np.float32)
    idx = rng.integers(0, len(y), int(len(y) / SR * 40)); c[idx] = rng.normal(0, 0.5, len(idx)); c = bp(c, 1500, 7000)
    return (y + c * 0.25 + bp(rng.normal(0, 1, len(y)).astype(np.float32), 2000, 6000) * 0.012).astype(np.float32)
def young(x, semis=3.0):
    r = 2 ** (semis / 12); n = int(len(x) / r); return sg.resample(x, n).astype(np.float32) * 0.95
def hoarse(x): return (lp(x, 2600) * 0.75 + bp(rng.normal(0, 1, len(x)).astype(np.float32), 1500, 5000) * 0.006 * (np.abs(x) > 0.02)).astype(np.float32)
def backwards(x): return verb(x[::-1].copy() * 0.8, [(0.03, 0.4), (0.07, 0.25)])
FXV = {'mirror': mirror, 'radio': radio, 'young': young, 'hoarse': hoarse, 'rev': backwards, None: lambda x: x}

# ---- plans: (kind, ref, gap, {opts}) ----
# kind n: narration line index; d: Callum take index; d1: Day 1 take index; mark: name; hold: seconds of quiet
P = {
 2: [('n', 0, 0.15), ('mark', 'room', 0.25), ('n', 1, 0), ('mark', 'min1', 0.25), ('n', 2, 0), ('n', 3, 0.1), ('n', 4, 0.15),
     ('d1', 2, 0.1, {'fx': 'mirror', 'who': 'mirror', 'mark': 'refl'}), ('d1', 2, 0.12, {'mark': 'den'}), ('n', 5, 0.12), ('mark', 'min40', 0.6), ('n', 6, 0),
     ('d', 0, 0.1, {'mark': 'leave'}), ('mark', 'double', 0.45), ('n', 7, 0), ('hold', 0.7), ('mark', 'hour5', 0), ('n', 8, 0), ('d', 1, 0.12, {'mark': 'colour'}),
     ('mark', 'mouths', 0.1), ('n', 9, 0), ('hold', 1.3), ('n', 10, 0), ('d', 2, 0.25, {'mark': 'reveal'}), ('mark', 'stamp', 0.45), ('n', 11, 0.3),
     ('mark', 'tomorrow', 0.4), ('n', 12, 0), ('hold', 1.2)],
 3: [('n', 13, 0.15), ('d1', 1, 0.1, {'mark': 'chuckle', 'end': 1.6}), ('mark', 'room', 0.15), ('n', 14, 0), ('mark', 'min1', 0.3), ('n', 15, 0),
     ('d', 3, 0.15, {'fx': 'radio', 'who': 'radio', 'mark': 'lunch'}), ('mark', 'think', 0.15), ('n', 16, 0), ('d', 4, 0.12, {'fx': 'radio', 'who': 'radio', 'mark': 'dont'}),
     ('mark', 'min30', 0.4), ('n', 17, 0), ('n', 18, 0.12), ('d', 5, 0.12, {'mark': 'noidea'}), ('mark', 'crackle', 0.15), ('hold', 0.7), ('n', 19, 0),
     ('d', 6, 0.1, {'mark': 'lala'}), ('mark', 'hour6', 0.5), ('n', 20, 0), ('d', 4, 0.1, {'fx': 'radio', 'who': 'radio', 'mark': 'dont2', 'gain': 0.8}),
     ('n', 21, 0.15), ('d', 7, 0.15, {'fx': 'hoarse', 'mark': 'reveal'}), ('mark', 'stamp', 0.4), ('n', 22, 0.3), ('mark', 'tomorrow', 0.4), ('n', 23, 0), ('hold', 1.2)],
 4: [('n', 24, 0.15), ('mark', 'room', 0.25), ('n', 25, 0), ('d1', 3, 0.15, {'mark': 'lie'}), ('d1', 3, 0.1, {'fx': 'rev', 'who': 'room', 'mark': 'rev', 'text': '“deb ni saw I”'}),
     ('mark', 'lastweek', 0.3), ('n', 26, 0), ('hold', 0.4), ('mark', 'years', 0.2), ('n', 27, 0), ('hold', 0.6), ('mark', 'young', 0), ('n', 28, 0),
     ('mark', 'sit', 0.3), ('n', 29, 0), ('d1', 1, 0.15, {'fx': 'young', 'who': 'young', 'mark': 'ylaugh', 'end': 1.5}), ('mark', 'ask', 0.4), ('n', 30, 0),
     ('n', 31, 0.15), ('d', 8, 0.12, {'mark': 'brandnew'}), ('n', 32, 0.15), ('d', 9, 0.1, {'fx': 'young', 'who': 'young', 'mark': 'reveal'}), ('mark', 'stamp', 0.4),
     ('mark', 'argue', 0.3), ('n', 33, 0), ('mark', 'tomorrow', 0.45), ('n', 34, 0), ('hold', 1.2)],
 5: [('n', 35, 0.15), ('mark', 'room', 0.25), ('n', 36, 0), ('mark', 'asleep', 0.25), ('n', 37, 0), ('mark', 'lot1', 0.45), ('n', 38, 0), ('mark', 'lot2', 0.4), ('n', 39, 0),
     ('hold', 0.6), ('mark', 'lot3', 0.1), ('n', 40, 0), ('mark', 'gavelup', 0.25), ('n', 41, 0), ('d', 10, 0.2, {'mark': 'wait'}), ('d', 11, 0.1, {'mark': 'reveal'}),
     ('mark', 'stamp', 0.35), ('hold', 1.3), ('mark', 'home', 0), ('n', 42, 0), ('mark', 'under', 1.9), ('n', 43, 0), ('mark', 'jewels', 0.25), ('n', 44, 0),
     ('mark', 'question', 0.5), ('n', 45, 0), ('d', 12, 0.15, {'mark': 'maskback'}), ('mark', 'table', 0.5), ('n', 46, 0.35, {'mark': 'no'}), ('hold', 1.8)],
}

def build(day):
    plan = P[day]; voice = []; segs = []; words = []; marks = {}; t = 0.0
    tracks = {'narration': [], 'suspect': [], 'room': []}
    for it in plan:
        kind, ref = it[0], it[1]; gap = it[2] if len(it) > 2 else 0; o = it[3] if len(it) > 3 else {}
        t += gap
        if kind == 'mark': marks[ref] = round(t, 3); continue
        if kind == 'hold': t += ref; continue
        if kind == 'n':
            m = NM[ref]; x = trim(NARR[ref]); txt = m['text']; tr = 'narration'; who = 'narr'
        else:
            src = DEN[ref] if kind == 'd' else D1[ref]; txt = DM[ref]['text'] if kind == 'd' else D1T[ref]
            x = src[:int(o['end'] * SR)] if 'end' in o else src; x = trim(x); x = FXV[o.get('fx')](x) * o.get('gain', 1.0)
            who = o.get('who', 'dennis'); tr = 'suspect' if who in ('dennis', 'young') else 'room'
            txt = o.get('text', txt.replace('[whispers] ', ''))
        if 'mark' in o: marks[o['mark']] = round(t, 3)
        tracks[tr].append((t, x)); segs.append({'who': who, 'a': round(t, 3), 'b': round(t + len(x) / SR, 3), 'text': txt, 'ref': [kind, ref]})
        # word timing: spread words over the voiced span by length (no forced alignment available)
        e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); on = np.where(e > 0.02)[0]
        sa, sb = (on[0] / SR, on[-1] / SR) if len(on) else (0, len(x) / SR)
        ws = txt.split(); L = sum(len(v) + 1.5 for v in ws); c = 0.0
        for v in ws:
            a = t + sa + (sb - sa) * c / L; c += len(v) + 1.5; words.append({'s': who, 'w': v, 'a': round(a, 3), 'b': round(t + sa + (sb - sa) * c / L, 3), 'line': len(segs) - 1})
        t += len(x) / SR
    T = t; N = int(np.ceil(T * FPS)) * SR // FPS
    def mixdown(lst):
        y = np.zeros(N, np.float32)
        for a, x in lst: i = int(a * SR); x = x[:max(0, N - i)]; y[i:i + len(x)] += x
        return y
    st = {k: mixdown(v) for k, v in tracks.items()}
    mus, fx = score(day, marks, T, N, words, segs)
    dia = st['narration'] + st['suspect'] + st['room']
    de = np.convolve(np.abs(dia), np.ones(2400) / 2400, 'same'); duck = 1 - 0.4 * np.clip(de / 0.03, 0, 1)
    mus = mus * duck * 10 ** (-17 / 20) * 3.2
    tone = (lp(rng.normal(0, 1, N).astype(np.float32), 300, 1) * 0.006).astype(np.float32)
    mix = dia + mus + fx * 0.5 + tone; mix /= max(1.0, np.abs(mix).max() / 0.89)
    od = f'{H}/jd{day}_stems'; os.makedirs(od, exist_ok=True)
    for k, v in {**st, 'music': mus, 'effects': fx * 0.5}.items(): w.write(f'{od}/{k}.wav', SR, (np.clip(v, -1, 1) * 32767).astype(np.int16))
    w.write(f'{H}/../public/audio/jd{day}.wav', SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
    def env(x):
        n = N * FPS // SR; out = [float(np.sqrt((x[int(f / FPS * SR):int(f / FPS * SR) + SR // FPS] ** 2).mean())) for f in range(n)]; m = max(out) or 1
        return [round(v / m, 3) for v in out]
    J = {'day': day, 'len': round(N / SR, 3), 'frames': N * FPS // SR, 'words': words, 'segs': segs, 'marks': marks,
         'env': {'suspect': env(st['suspect']), 'room': env(st['room'])}}
    json.dump(J, open(f'{H}/../src/jd/day{day}.json', 'w'))
    print('day', day, 'len', J['len'], 'frames', J['frames']); print(' marks', marks)

# ---------------- score + effects (synthesised) ----------------
nt = lambda m: 440 * 2 ** ((m - 69) / 12)
ev = lambda n, d: np.exp(-np.arange(n) / SR * d).astype(np.float32)
def add(buf, at, x, g=1.0):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += x * g
def pluck(f, d=0.5, g=1.0, damp=0.497):
    n = int(d * SR); p = max(2, int(SR / f)); y = np.zeros(n, np.float32); y[:p] = rng.uniform(-1, 1, p)
    for i in range(p, n): y[i] = damp * (y[i - p] + y[i - p + 1])
    return y * g
def mbass(f, d=0.22): n = int(d * SR); tt = np.arange(n) / SR; return ((np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * ev(n, 14)).astype(np.float32)
def kick(): n = int(0.18 * SR); tt = np.arange(n) / SR; fr = 48 + 70 * np.exp(-tt * 40); return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * ev(n, 22)).astype(np.float32)
def snare(): n = int(0.07 * SR); return bp(rng.normal(0, 1, n).astype(np.float32), 1800, 6500) * ev(n, 60)
def bell(f, d=2.0): n = int(d * SR); tt = np.arange(n) / SR; return ((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 3)) * ev(n, 2.2)).astype(np.float32)
def pad(fs, d, att=0.3):
    n = int(d * SR); tt = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(4 * np.pi * f * tt) for f in fs) / len(fs)
    return (x * np.minimum(1, tt / att) * np.minimum(1, (d - tt) / 0.4)).astype(np.float32)
def tick(g=1.0): n = int(0.025 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * 3100 * tt) * ev(n, 260) * g).astype(np.float32)
def noise(d, lo, hi, dec=0): n = int(d * SR); x = bp(rng.normal(0, 1, n).astype(np.float32), lo, hi); return x * (ev(n, dec) if dec else 1)
def typewriter():
    y = np.zeros(int(0.5 * SR), np.float32); x = noise(0.05, 400, 6000, 90); y[:len(x)] += x; tt = np.arange(int(0.12 * SR)) / SR; y[:len(tt)] += np.sin(2 * np.pi * 140 * tt) * ev(len(tt), 40) * 0.6; return y
def popf(f=700, g=0.35): n = int(0.1 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * f * tt * (1 + 1.5 * np.exp(-tt * 40))) * ev(n, 30) * g).astype(np.float32)
def whoosh(d=0.6, rev=False):
    n = int(d * SR); x = noise(d, 300, 5000); e = np.sin(np.linspace(0, np.pi, n)) ** 2; y = (x * e).astype(np.float32); return y[::-1].copy() if rev else y
def tape_rewind(d=1.0):
    n = int(d * SR); tt = np.arange(n) / SR; f = 900 + 1800 * tt / d; ch = sg.sawtooth(2 * np.pi * np.cumsum(f) / SR) * 0.15
    return (bp((ch + rng.normal(0, 0.3, n)).astype(np.float32), 600, 7000) * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.1)).astype(np.float32)
def glass(): n = int(0.6 * SR); tt = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * k) for f, k in [(2400, 6), (3720, 8), (5230, 11)]).astype(np.float32) * 0.25
def crackle(d=0.8): n = int(d * SR); c = np.zeros(n, np.float32); idx = rng.integers(0, n, int(d * 220)); c[idx] = rng.normal(0, 1, len(idx)); return bp(c, 800, 8000) * 1.2 + noise(d, 1500, 6000) * 0.1
def gavel(): x = noise(0.09, 150, 2500, 45) * 1.4; tt = np.arange(int(0.15 * SR)) / SR; y = np.zeros(int(0.6 * SR), np.float32); y[:len(x)] += x; y[:len(tt)] += np.sin(2 * np.pi * 180 * tt) * ev(len(tt), 30); return verb(y, [(0.05, 0.3), (0.12, 0.2), (0.25, 0.1)])
def snore(d=1.6): n = int(d * SR); tt = np.arange(n) / SR; e = np.sin(np.linspace(0, np.pi, n)) ** 1.5; f = 70 + 10 * np.sin(tt * 9); return (lp(sg.sawtooth(2 * np.pi * np.cumsum(f) / SR).astype(np.float32) * e, 600) * 0.4 + noise(d, 300, 1800) * e * 0.05).astype(np.float32)
def steps(n=4, gap=0.32): y = np.zeros(int((n * gap + 0.3) * SR), np.float32); [add(y, i * gap, noise(0.12, 80, 900, 35) * 0.6) for i in range(n)]; return y
def chime(fs, d=2.5): return sum(bell(f, d) for f in fs) / len(fs)

def score(day, M, T, N, words, segs):
    mus = np.zeros(N, np.float32); fx = np.zeros(N, np.float32); e8 = 60 / 112 / 2
    W = lambda txt, after=0: next(x for x in words if x['s'] == 'narr' and x['a'] >= after and x['w'].strip('.,?!').lower() == txt)
    # A: cheeky recap groove until the room
    k = 0; t = 0.0; pizz = [64, 67, 71, 67, 69, 72, 71, 67]; bl = [40, 40, 47, 45]
    while t < M['room'] - 0.1:
        if k % 4 == 0: add(mus, t, kick(), 0.5)
        if k % 4 == 2: add(mus, t, snare(), 0.2)
        if k % 2 == 0: add(mus, t, mbass(nt(bl[(k // 2) % 4])), 0.42)
        add(mus, t, pluck(nt(pizz[k % 8] + (day - 2) * 2), 0.3, 0.26)); t += e8; k += 1
    # B: sparse bells, then a syncopated pulse, then ticking strings toward the reveal; dead air for the confession
    rv = M['reveal']; mid = M['room'] + (rv - M['room']) * 0.4
    for i, bt in enumerate(np.arange(M['room'] + 0.3, mid, 1.6)): add(mus, bt, bell(nt([84, 88, 83, 86][i % 4] + day % 3)), 0.07)
    for i, bt in enumerate(np.arange(mid, rv - 4.0, e8)):
        if i % 8 in (0, 3, 6): add(mus, bt, mbass(nt([36, 36, 39, 34][(i // 8) % 4]), 0.3), 0.4)
        if i % 4 == 0: add(mus, bt, tick(0.5))
    for bt in np.arange(max(mid, rv - 9), rv - 2.2, e8 / 2): add(mus, bt, tick(0.35 + 0.4 * (bt - (rv - 9)) / 7))
    add(mus, rv - 2.2, pad([nt(33)], 2.0, 0.2), 0.3)
    # stamp + after
    add(fx, M['stamp'], typewriter(), 0.9)
    if day < 5:
        add(mus, M['stamp'] + 0.35, pad([nt(50), nt(55), nt(60), nt(66)], 2.4, 0.05), 0.22)
        tm = M['tomorrow']; lab = [x for x in words if x['a'] > tm and x['s'] == 'narr']
        popw = {2: ('portrait', 'thought'), 3: ('rewinds,', 'calendar'), 4: ('auction,', 'lost')}[day]
        for wv in lab:
            if wv['w'].lower().strip('.,?!') in [p.strip(',') for p in popw]: add(fx, wv['a'], popf(700 if wv['w'].lower().startswith(popw[0][:4]) else 820, 0.4))
    # day specific sound
    if day == 2:
        add(fx, M['room'] - 0.1, glass(), 0.6); add(fx, M['refl'] - 0.2, glass(), 0.3)
        add(fx, M['leave'] - 0.2, steps(5, 0.3)[::-1].copy() * 0.6 + 0, 0.8); add(fx, M['double'] + 0.3, glass(), 0.5)
        add(fx, M['mouths'] + 2.8, whoosh(0.5), 0.3)
    if day == 3:
        add(fx, M['room'] + 0.5, crackle(0.6), 0.5); add(fx, M['crackle'], crackle(1.1), 0.9); add(fx, M['lala'], crackle(2.0) * 0.6, 0.5)
        add(fx, M['dont2'], crackle(3.5) * 0.3, 0.4)
    if day == 4:
        add(fx, M['rev'] - 0.25, tape_rewind(0.4), 0.6); add(fx, M['lastweek'] + 1.2, tape_rewind(1.0), 0.8); add(fx, M['years'] + 0.9, tape_rewind(1.0), 0.8)
        add(fx, M['years'] + 3.3, tape_rewind(1.6), 0.9); add(fx, M['young'], steps(4, 0.34), 0.8)
    if day == 5:
        add(fx, M['asleep'] + 1.2, snore(1.8), 0.7); add(fx, M['lot2'] + 4.2, snore(1.6), 0.6)
        for t0 in (M['lot1'], M['lot2']):
            s = next(x for x in words if x['a'] > t0 and x['w'].lower().startswith('sold')); add(fx, s['a'], gavel(), 0.9)
        add(fx, M['gavelup'] + 0.3, whoosh(0.4), 0.3)
        add(fx, M['home'] - 0.2, whoosh(0.7), 0.4)
        add(fx, M['under'] - 0.9, noise(0.5, 200, 2000) * np.hanning(int(0.5 * SR)).astype(np.float32) * 0.4)
        # the resolution: warm major chord and bells when the jewels come out
        add(mus, M['under'] - 0.3, pad([nt(48), nt(55), nt(64), nt(67), nt(72)], 6.5, 0.4), 0.35)
        for i, f in enumerate([76, 79, 84, 88]): add(mus, M['jewels'] + i * 0.18, bell(nt(f), 2.5), 0.12)
        add(fx, M['jewels'] + 0.1, chime([4200, 5100]), 0.4)
        add(mus, M['no'] + 0.25, pluck(nt(40), 0.8, 0.8, 0.499), 0.7)
    return mus, fx

if __name__ == '__main__':
    for d in ([int(a) for a in sys.argv[1:]] or [2, 3, 4, 5]): build(d)
