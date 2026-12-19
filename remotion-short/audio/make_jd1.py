# Jewel Director Day 1 "The room that remembers": lay the recorded performances end to end, build the
# room's tiled echoes, a sectioned score and spot effects. Writes stems + mix (48 kHz) and src/jd/timeline.json.
import numpy as np, scipy.io.wavfile as w, scipy.signal as sg, json, os
H = os.path.dirname(os.path.abspath(__file__)); J = f'{H}/jd1'; SR = 48000; LEN = 70.0; N = int(LEN * SR)
rd = lambda p: (lambda r: r[1].astype(np.float32) / 32768.0)(w.read(p))
narr = rd(f'{J}/narr.wav'); D = [rd(f'{J}/d{i}.wav') for i in range(6)]
def _clean(ws):
    out, inside = [], False
    for x in ws:
        if x['text'].startswith('['): inside = True
        if not inside: out.append(x)
        if inside and x['text'].endswith(']'): inside = False
    return out
NW = _clean(json.load(open(f'{J}/narr_words.json')))
# tighten the narrator's long internal pauses to 0.3 s (keeps 0.15 s of air either side) and remap word times
def _tighten(x, keep=0.3, thr=0.012):
    h = int(0.01 * SR); r = np.sqrt(np.array([(x[i:i + h] ** 2).mean() for i in range(0, len(x) - h, h)])); q = r < thr
    cuts = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * 0.01 > keep + 0.02: cuts.append(((i * 0.01) + keep / 2, (j * 0.01) - keep / 2))
            i = j
        else: i += 1
    parts = []; last = 0.0
    for a, b in cuts: parts.append(x[int(last * SR):int(a * SR)]); last = b
    parts.append(x[int(last * SR):])
    def m(t):
        sh = 0.0
        for a, b in cuts:
            if t >= b: sh += b - a
            elif t > a: sh += t - a
        return t - sh
    return np.concatenate(parts), m
narr, _m = _tighten(narr)
for x in NW: x['start'] = _m(x['start']); x['end'] = _m(x['end'])

def quiet_point(x, t, span=0.12):  # nearest low-energy instant to t
    h = int(0.005 * SR); best = (t, 9)
    for d in np.arange(-span, span + 1e-6, 0.005):
        i = int((t + d) * SR)
        if i - h < 0 or i + h >= len(x): continue
        r = float(np.sqrt((x[i - h:i + h] ** 2).mean()))
        if r < best[1]: best = (t + d, r)
    return best[0]
def onoff(x, thr=0.02):
    e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); on = np.where(e > thr)[0]; return on[0] / SR, on[-1] / SR

def nseg(first, last):  # narrator words first..last (inclusive, by text index)
    a = quiet_point(narr, NW[first]['start'] - 0.05); b = quiet_point(narr, NW[last]['end'] + 0.07)
    return ('narr', a, b, first, last)
def widx(txt, after=0):
    for i in range(after, len(NW)):
        if NW[i]['text'].strip('.,?!').lower() == txt.lower(): return i
    raise KeyError(txt)
def dseg(i, pre=0.04, post=0.06):
    a, b = onoff(D[i]); return ('d%d' % i, max(0, a - pre), min(len(D[i]) / SR, b + post), None, None)

# word indices
iThis = 0; iColl = widx('collection'); iYou = widx('You', iColl); iBag = widx('bag'); iPull = widx('You', iBag); iSmile = widx('smiling')
iSo = widx('So'); iLie = widx('lie', iSo); iMin1 = widx('Minute'); iSays1 = widx('says', iMin1); iHe = widx('He', iSays1); iFunny = widx('funny')
iSoD = widx('So', iFunny); iWall = widx('wall'); iMin20 = widx('Minute', iWall); iLies = widx('lies'); iEvery = widx('Every', iLies); iOthers = widx('others')
iDen2 = widx('Dennis', iOthers); iSays2 = widx('says', iDen2); iThen = widx('Then', iSays2); iLooks = widx('He', iThen); iAgain = widx('again')
iHour = widx('Hour'); iNothing2 = widx('nothing', widx('get')); iFor = widx('For'); iWorks = widx('works'); iDen3 = widx('Dennis', iWorks); iWhisp = widx('whispers')
iHe2 = widx('He', iWhisp); iHasnt = widx("hasn't"); iNow = widx('Now'); iIt = widx('it', widx('doing')); iAsk = widx('You', iIt); iJewels = widx('jewels', iAsk)
iDen4 = widx('Dennis', iJewels); iQuiet = widx('quietly'); iUnder = widx('Under', iQuiet); iSay = widx('say', iUnder); iTom = widx('Tomorrow'); iLift = widx('lift')

# (item, gap before). Gaps in seconds.
PLAN = [
    (nseg(iThis, iColl), 0.2), (nseg(iYou, iBag), 0.08), (nseg(iPull, iSmile), 0.08), (nseg(iSo, iLie), 0.35),
    (nseg(iMin1, iSays1), 0.08), (dseg(0), 0.12), ('ECHO:what', 0.12),
    (nseg(iHe, iFunny), 0.1), (dseg(1, post=0.02), 0.08), (nseg(iSoD, iWall), 0.05), ('ECHO:laugh', -0.85),
    (nseg(iMin20, iLies), 0.45), (nseg(iEvery, iOthers), 0.08),
    (nseg(iDen2, iSays2), 0.08), (dseg(2), 0.08), (nseg(iThen, iThen), 0.04), (dseg(3), 0.06), ('ECHO:work', 0.05), ('ECHO:bed', 0.02),
    (nseg(iLooks, iAgain), 0.08), (nseg(iHour, iNothing2), 0.45), (nseg(iFor, iWorks), 0.08), ('SILENCE', 2.2),
    (nseg(iDen3, iWhisp), 0.0), (dseg(4), 0.08), (nseg(iHe2, iHasnt), 0.1), ('ECHO:won', 0.08),
    (nseg(iNow, iIt), -0.35), ('ECHO:wonceil', 0.0),
    (nseg(iAsk, iJewels), 0.12), (nseg(iDen4, iQuiet), 0.5), (dseg(5, pre=0.06, post=0.12), 0.55), ('STAMP', 0.55),
    (nseg(iUnder, iSay), 0.08), (nseg(iTom, iLift), 0.1),
]
# --- the room: band-limited, short tiled reflections of his own takes
def room(x, g=0.7):
    b, a = sg.butter(2, [320 / (SR / 2), 3200 / (SR / 2)], 'band'); y = sg.lfilter(b, a, x)
    out = y.copy()
    for d, k in [(0.019, 0.55), (0.031, 0.4), (0.047, 0.3), (0.071, 0.2), (0.11, 0.12)]:
        n = int(d * SR); out[n:] += y[:-n] * k
    return (out * g).astype(np.float32)
def piece(x, a, b):
    s = x[int(a * SR):int(b * SR)].copy(); f = int(0.008 * SR)
    if len(s) > 2 * f: s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
    return s
d0a, d0b = onoff(D[0]); d1a, d1b = onoff(D[1]); d2a, d2b = onoff(D[2]); d3a, d3b = onoff(D[3]); d4a, d4b = onoff(D[4])
ECHO = {  # name: list of (offset, audio, mouth id)
    'what': [(0.0, room(piece(D[0], d0a + (d0b - d0a) * 0.42, d0b + 0.05)), 0)],
    'laugh': [(0.0, room(piece(D[1], d1a, min(d1b, d1a + 1.0)), 0.55), 1)],
    'work': [(0.0, room(piece(D[2], d2a + (d2b - d2a) * 0.45, d2b + 0.05)), 6)],
    'bed': [(0.0, room(piece(D[3], d3a + (d3b - d3a) * 0.45, d3b + 0.05)), 7)],
    'won': [(i * 0.17 + (i // 2) * 0.12, room(piece(D[4], d4a, d4b + 0.05), 0.42), i % 9) for i in range(9)],
    'wonceil': [(0.0, room(piece(D[4], d4a + (d4b - d4a) * 0.4, d4b + 0.08), 1.0), 9)],
}
SRC = {'narr': narr, **{'d%d' % i: D[i] for i in range(6)}}
voice = np.zeros(N, np.float32); dennis = np.zeros(N, np.float32); roomst = np.zeros(N, np.float32)
words, segs, echoes, events = [], [], [], {}
t = 0.0
for item, gap in PLAN:
    t += gap
    if isinstance(item, str):
        if item == 'SILENCE': events['hold'] = [round(t - gap, 3), round(t, 3)]; continue
        if item == 'STAMP': events['stamp'] = round(t, 3); continue
        name = item.split(':')[1]; end = t
        for off, x, m in ECHO[name]:
            i = int((t + off) * SR); voiceseg = x[:max(0, N - i)]; roomst[i:i + len(voiceseg)] += voiceseg
            echoes.append({'name': name, 'mouth': m, 'a': round(t + off, 3), 'b': round(t + off + len(x) / SR, 3)}); end = max(end, t + off + len(x) / SR)
        t = end; continue
    spk, a, b, wf, wl = item; x = piece(SRC[spk], a, b); i = int(t * SR); x = x[:N - i]
    (voice if spk == 'narr' else dennis)[i:i + len(x)] += x
    segs.append({'s': spk, 'a': round(t, 3), 'b': round(t + len(x) / SR, 3), 'src': [round(a, 3), round(b, 3)]})
    if spk == 'narr':
        for k in range(wf, wl + 1):
            ww = NW[k]; words.append({'s': 'narr', 'w': ww['text'].replace('...', ''), 'a': round(t + ww['start'] - a, 3), 'b': round(t + ww['end'] - a, 3)})
    t += len(x) / SR
TOTAL = t
print('TOTAL', round(TOTAL, 2))
# Dennis line text + envelope for lip sync
DTXT = ['What jewels?', 'Heh. Heh.', 'I was at work.', 'I was in bed.', "I've won.", 'Under.']
dl = [s for s in segs if s['s'] != 'narr']
for s in dl:
    k = int(s['s'][1]); words.append({'s': 'dennis', 'w': DTXT[k], 'a': s['a'] + 0.02, 'b': s['b'], 'k': k})
for e in echoes:
    if e['name'] in ('what', 'work', 'bed'): words.append({'s': 'room', 'w': {'what': '“What jewels?”', 'work': '“At work?”', 'bed': '“In bed.”'}[e['name']], 'a': e['a'], 'b': e['b']})
words.sort(key=lambda z: z['a'])
def env_frames(x):
    n = int(LEN * 30); out = []
    for f in range(n):
        i = int(f / 30 * SR); seg = x[i:i + SR // 30]; out.append(round(float(np.sqrt((seg ** 2).mean())) if len(seg) else 0, 4))
    m = max(out) or 1; return [round(v / m, 3) for v in out]

# ---------------- score ----------------
rng = np.random.default_rng(11); mus = np.zeros(N, np.float32); fx = np.zeros(N, np.float32)
def add(buf, at, x, g=1.0):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    if i >= N: return
    x = x[:N - i]; buf[i:i + len(x)] += x * g
nt = lambda m: 440 * 2 ** ((m - 69) / 12)
ev = lambda n, d: np.exp(-np.arange(n) / SR * d).astype(np.float32)
def pluck(f, d=0.5, g=1.0, damp=0.497):
    n = int(d * SR); p = max(2, int(SR / f)); y = np.zeros(n, np.float32); y[:p] = rng.uniform(-1, 1, p)
    for i in range(p, n): y[i] = damp * (y[i - p] + y[i - p + 1])
    return y * g
def mbass(f, d=0.22):
    n = int(d * SR); tt = np.arange(n) / SR; x = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt); return (x * ev(n, 14)).astype(np.float32)
def kick():
    n = int(0.18 * SR); tt = np.arange(n) / SR; fr = 48 + 70 * np.exp(-tt * 40); return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * ev(n, 22)).astype(np.float32)
def clip_snare():
    n = int(0.07 * SR); x = rng.normal(0, 1, n).astype(np.float32); b, a = sg.butter(2, [1800 / (SR / 2), 6500 / (SR / 2)], 'band'); return sg.lfilter(b, a, x) * ev(n, 60)
def bell(f, d=2.0):
    n = int(d * SR); tt = np.arange(n) / SR; return ((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 3)) * ev(n, 2.2)).astype(np.float32)
def pad(fs, d, att=0.3):
    n = int(d * SR); tt = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * 2 * f * tt) for f in fs) / len(fs)
    e = np.minimum(1, tt / att) * np.minimum(1, (d - tt) / 0.4); return (x * e).astype(np.float32)
def tick(g=1.0):
    n = int(0.025 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * 3100 * tt) * ev(n, 260) * g).astype(np.float32)

SEGT = {s['a']: s for s in segs}
tRoom = segs[3]['a']                     # "So you put him in a room..."
tPulse = next(s['a'] for s in segs if s['src'][0] >= NW[iMin20]['start'] - 0.2)  # minute twenty
tHour = next(s['a'] for s in segs if s['src'][0] >= NW[iHour]['start'] - 0.2)
tNow = next(s['a'] for s in segs if s['src'][0] >= NW[iNow]['start'] - 0.2)
tAsk = next(s['a'] for s in segs if s['src'][0] >= NW[iAsk]['start'] - 0.2)
tUnderWhat = next(s['a'] for s in segs if s['src'][0] >= NW[iUnder]['start'] - 0.2)
tTom = next(s['a'] for s in segs if s['src'][0] >= NW[iTom]['start'] - 0.2)
bpm = 112; e8 = 60 / bpm / 2
# A: cheeky 0 → room
k = 0; tt0 = 0.0
pizz = [64, 67, 71, 67, 69, 72, 71, 67, 64, 66, 67, 62, 64, None, 67, None]
bassl = [40, 40, 47, 45, 43, 43, 47, 35]
while tt0 < tRoom - 0.05:
    if k % 4 == 0: add(mus, tt0, kick(), 0.55)
    if k % 4 == 2: add(mus, tt0, clip_snare(), 0.22)
    if k % 2 == 0: add(mus, tt0, mbass(nt(bassl[(k // 2) % 8])), 0.42)
    p = pizz[k % 16]
    if p: add(mus, tt0, pluck(nt(p), 0.35, 0.3))
    tt0 += e8; k += 1
# B: sparse high bells from the room to minute twenty
for i, bt in enumerate(np.arange(tRoom + 0.3, tPulse, 1.6)):
    add(mus, bt, bell(nt([84, 88, 83, 86, 91, 84, 79, 86][i % 8])), 0.07)
# C: + low syncopated pulse until hour six
for i, bt in enumerate(np.arange(tPulse, tHour, e8)):
    if i % 8 in (0, 3, 6): add(mus, bt, mbass(nt([36, 36, 39, 34][(i // 8) % 4]), 0.3), 0.4)
    if i % 6 == 0: add(mus, bt, bell(nt([84, 86, 88][(i // 6) % 3]), 1.2), 0.045)
# D: ticking strings, denser as the trick fails (hour six → the ceiling)
hold = events['hold']
for bt in np.arange(tHour, tNow + 2.0, e8 / 2):
    if hold[0] - 0.6 <= bt < hold[1] + 1.4: continue            # the five quiet seconds: room tone only
    dens = 0.5 + 0.5 * (bt - tHour) / max(1, tNow - tHour)
    add(mus, bt, tick(0.5 * dens))
    step = int(round((bt - tHour) / (e8 / 2)))
    if step % 2 == 0 and (bt > hold[1] or rng.random() < dens): add(mus, bt, pluck(nt([62, 65, 62, 69, 62, 65, 68, 69][(step // 2) % 8] + (12 if bt > hold[1] else 0)), 0.22, 0.22, 0.49))
# E: one low sustained note after the ceiling, fading to room tone
add(mus, tNow + 1.6, pad([nt(33)], max(0.5, tAsk - tNow - 1.2), att=0.15), 0.35)
# F: after the stamp, one short unresolved chord
add(mus, events['stamp'] + 0.35, pad([nt(50), nt(55), nt(60), nt(66)], 2.4, att=0.05), 0.22)

# ---------------- effects ----------------
def noise_b(d, lo, hi, dec=0):
    n = int(d * SR); x = rng.normal(0, 1, n).astype(np.float32); b, a = sg.butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); x = sg.lfilter(b, a, x)
    return x * (ev(n, dec) if dec else 1)
def creak(d=0.9):
    n = int(d * SR); tt = np.arange(n) / SR; f = 180 + 90 * np.sin(tt * 7) + rng.normal(0, 8, n); x = sg.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(tt * 37) ** 2)
    b, a = sg.butter(2, [300 / (SR / 2), 2500 / (SR / 2)], 'band'); return (sg.lfilter(b, a, x) * np.sin(np.linspace(0, np.pi, n)) * 0.25).astype(np.float32)
def step(): return noise_b(0.12, 80, 900, 35) * 0.6
def latch(rev=0.0):
    x = np.concatenate([noise_b(0.03, 1500, 7000, 120) * 0.9, np.zeros(int(0.05 * SR), np.float32), noise_b(0.05, 600, 4000, 70) * 0.8])
    if rev:
        y = np.zeros(len(x) + int(1.2 * SR), np.float32); y[:len(x)] = x
        for d, kk in [(0.06, 0.5), (0.11, 0.35), (0.19, 0.25), (0.3, 0.15), (0.45, 0.08)]: nn = int(d * SR); y[nn:nn + len(x)] += x * kk
        return y
    return x
def clink(f, g=0.3):
    n = int(0.3 * SR); tt = np.arange(n) / SR; return ((np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt)) * ev(n, 18) * g).astype(np.float32)
def snap(): return (noise_b(0.04, 200, 2500, 80) * 1.0 + np.pad(mbass(110, 0.05), (0, int(0.04 * SR) - int(0.05 * SR) if False else 0))[:int(0.04 * SR)] * 0.4).astype(np.float32)
def rustle(d, g=0.18):
    n = int(d * SR); x = noise_b(d, 900, 6500); am = np.clip(np.abs(np.convolve(rng.normal(0, 1, n), np.ones(1200) / 1200, 'same')) * 7, 0, 1); return (x * am * np.sin(np.linspace(0, np.pi, n)) * g).astype(np.float32)
def flop(): return noise_b(0.18, 120, 1500, 22) * 0.5
def comic_pluck(): return pluck(nt(40), 0.7, 0.8, 0.499)
def cer_click(): n = int(0.03 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * 5200 * tt) * ev(n, 200) * 0.5).astype(np.float32)
def page(): return rustle(0.35, 0.35)
def pencil(): return noise_b(0.03, 2500, 8000, 150) * 0.35
def popf(f=700, g=0.35): n = int(0.1 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * f * tt * (1 + 1.5 * np.exp(-tt * 40))) * ev(n, 30) * g).astype(np.float32)
def typewriter():
    x = noise_b(0.05, 400, 6000, 90) * 1.0; y = np.zeros(int(0.5 * SR), np.float32); y[:len(x)] += x; tt = np.arange(int(0.12 * SR)) / SR; y[:len(tt)] += np.sin(2 * np.pi * 140 * tt) * ev(len(tt), 40) * 0.6; return y
def heel(): return noise_b(0.06, 100, 1200, 50) * 0.35

# timing anchors from the actual performance
W = lambda txt, n=0: [z for z in words if z['s'] == 'narr' and z['w'].strip('.,?!').lower() == txt.lower()][n]
add(fx, 0.25, creak(0.9), 0.8); [add(fx, 0.9 + i * 0.32, step()) for i in range(3)]
for i, f in enumerate([4200, 3600, 3000]): add(fx, W('jewellery')['a'] - 0.2 + i * 0.22, clink(f), 0.9)
add(fx, W('collection')['b'] + 0.02, latch(), 0.6)
add(fx, W('collection')['b'] - 0.25, snap(), 0.9)
add(fx, W('bag')['a'] + 0.05, comic_pluck(), 0.55)
tPull = W('pull')['a']; add(fx, tPull + 0.15, rustle(1.0, 0.25)); add(fx, tPull + 1.15, flop())
add(fx, W('room')['a'] - 0.4, latch(rev=1), 0.8)
add(fx, next(e['a'] for e in echoes if e['name'] == 'won') - 0.47, cer_click())
seg_ev = next(s for s in segs if s['src'][0] >= NW[iEvery]['start'] - 0.2)
for i in range(6): add(fx, W('lies')['b'] + 0.25 + i * 0.2, pencil())
add(fx, W('mouth')['b'] - 0.1, popf(650)); add(fx, W('others')['a'] - 0.2, popf(700)); add(fx, W('others')['a'] - 0.08, popf(820)); add(fx, W('others')['b'] + 0.05, pad([nt(45), nt(52)], 0.8, 0.02), 0.25)
add(fx, W('page')['a'] - 0.1, page())
for i, bt in enumerate(np.arange(tHour + 0.5, hold[0] + 1.2, 0.55)): add(fx, bt, heel())
add(fx, events['stamp'], typewriter(), 0.9)
add(fx, W('mirror')['a'], popf(620, 0.4)); add(fx, W('lift')['a'], popf(780, 0.4))
# room tone (continuous except true silence), louder after the score dies
tone = (sg.lfilter(*sg.butter(1, 300 / (SR / 2)), rng.normal(0, 1, N).astype(np.float32)) * 0.006).astype(np.float32)

# ---------------- mix ----------------
dia = voice + dennis + roomst
de = np.convolve(np.abs(dia), np.ones(2400) / 2400, 'same'); duck = 1 - 0.37 * np.clip(de / 0.03, 0, 1)   # extra ~4 dB under speech
soft = np.zeros(N, np.float32)
for z in words:
    if z['s'] == 'dennis' and z.get('k') in (4, 5): soft[int(z['a'] * SR):int(z['b'] * SR)] = 1
duck *= 1 - 0.37 * np.convolve(soft, np.ones(4800) / 4800, 'same')
mus_g = 10 ** (-17 / 20) * 3.2
mix = dia + mus * duck * mus_g + fx * 0.5 + tone
mix[int(tAsk * SR):int(events['stamp'] * SR)] -= (mus * duck * mus_g)[int(tAsk * SR):int(events['stamp'] * SR)]   # kill the score for the question + confession
pk = np.abs(mix).max(); mix /= max(1.0, pk / 0.89)
out = f'{H}/jd1/stems'; os.makedirs(out, exist_ok=True)
for nm, x in [('narration', voice), ('suspect', dennis), ('room', roomst), ('music', mus * duck * mus_g), ('effects', fx * 0.5)]:
    w.write(f'{out}/{nm}.wav', SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
os.makedirs(f'{H}/../public/audio', exist_ok=True)
w.write(f'{H}/../public/audio/jd1.wav', SR, (np.clip(mix, -1, 1) * 32767).astype(np.int16))
os.makedirs(f'{H}/../src/jd', exist_ok=True)
T = {'len': LEN, 'total_audio': round(TOTAL, 3), 'words': words, 'segs': segs, 'echoes': echoes, 'events': events,
     'env': {'dennis': env_frames(dennis), 'room': env_frames(roomst)},
     'anchors': {k: round(v, 3) for k, v in {'room': tRoom, 'min20': tPulse, 'hour6': tHour, 'ceiling': tNow, 'ask': tAsk, 'underwhat': tUnderWhat, 'tomorrow': tTom}.items()}}
json.dump(T, open(f'{H}/../src/jd/timeline.json', 'w'))
for s in segs: print(s['s'], s['a'], s['b'])
print('events', events, T['anchors'])
