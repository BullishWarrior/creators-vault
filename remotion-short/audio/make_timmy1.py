# Timmy Patch, Episode 1 "Pisa": lay George (narrator) and Liam (Timmy) end to end, add a plucked score,
# time-jump whooshes and a few hits. Writes public/audio/timmy1.wav and src/timmy/ep1.json.
import numpy as np, scipy.io.wavfile as w, scipy.signal as sg, json, os
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30
rd = lambda p: (lambda r: r[1].astype(np.float32) / 32768.0)(w.read(p))
N = [rd(f'{H}/timmy1/n{i}.wav') for i in range(9)]; T = [rd(f'{H}/timmy1/t{i}.wav') for i in range(4)]
NT = ["This is Timmy. Timmy fixes history.", "Pisa. 1178. Three floors in, the new bell tower starts to lean.", "The builders love his idea.",
      "Then they stop. For about a hundred years. There were wars.", "Timmy waits.", "When they finally finish, they use his plan.",
      "Now the tower doesn't just lean. It bends.", "And that's why the Leaning Tower of Pisa is curved like a banana. True story.", "Timeline damage: one percent."]
TT = ["Why is that tower falling over? I can fix that.", "Easy. Just build the next floors taller on the low side!", "A hundred years?", "That's... worse."]
rng = np.random.default_rng(5)

def trim(x, pre=0.03, post=0.08, thr=0.015):
    e = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); on = np.where(e > thr)[0]
    a, b = (max(0, on[0] - int(pre * SR)), min(len(x), on[-1] + int(post * SR))) if len(on) else (0, len(x))
    y = x[a:b].copy(); f = int(0.006 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); return y

PLAN = [('mark', 'open', 0.0), ('n', 0, 0.2), ('t', 0, 0.2, 'point'), ('mark', 'jump1', 0.25), ('hold', 1.1),
        ('mark', 'pisa', 0), ('n', 1, 0), ('t', 1, 0.2, 'idea'), ('n', 2, 0.15, 'love'), ('n', 3, 0.15, 'stop'), ('t', 2, 0.15, 'hundred'),
        ('n', 4, 0.2, 'wait'), ('hold', 1.4), ('n', 5, 0, 'finish'), ('n', 6, 0.15, 'bends'), ('t', 3, 0.2, 'worse'),
        ('mark', 'jump2', 0.35), ('hold', 1.0), ('mark', 'today', 0), ('n', 7, 0), ('n', 8, 0.35, 'damage'), ('hold', 1.6)]

t = 0.0; segs = []; words = []; marks = {}; vox = []
for it in PLAN:
    k = it[0]
    if k == 'mark': t += it[2]; marks[it[1]] = round(t, 3); continue
    if k == 'hold': t += it[1]; continue
    t += it[2]
    if len(it) > 3: marks[it[3]] = round(t, 3)
    x = trim((N if k == 'n' else T)[it[1]]); txt = (NT if k == 'n' else TT)[it[1]]; who = 'narr' if k == 'n' else 'timmy'
    vox.append((t, x, who)); segs.append({'who': who, 'a': round(t, 3), 'b': round(t + len(x) / SR, 3), 'text': txt})
    ws = txt.split(); tot = sum(len(q) + 1 for q in ws); dur = len(x) / SR - 0.1; c = 0
    for q in ws:
        a = t + 0.04 + dur * c / tot; c += len(q) + 1; words.append({'s': who, 'w': q, 'a': round(a, 3), 'b': round(t + 0.04 + dur * c / tot, 3), 'line': len(segs) - 1})
    t += len(x) / SR
L = int(np.ceil(t * FPS)) / FPS; n = int(L * SR)
tr = {'narr': np.zeros(n, np.float32), 'timmy': np.zeros(n, np.float32)}
for a, x, who in vox: i = int(a * SR); tr[who][i:i + len(x)] += x[:n - i]

# ---- score: plucked lute-ish arpeggios (Karplus-Strong), D dorian, bouncy; drops out during jumps ----
def pluck(f, d=0.9, amp=0.3):
    m = int(SR / f); buf = rng.uniform(-1, 1, m).astype(np.float32); out = np.zeros(int(d * SR), np.float32)
    for i in range(len(out)): v = buf[i % m]; out[i] = v; buf[i % m] = 0.5 * (v + buf[(i + 1) % m]) * 0.996
    return out * amp * np.exp(-np.linspace(0, 4, len(out)))
def nt(m): return 440 * 2 ** ((m - 69) / 12)
mus = np.zeros(n, np.float32); bpm = 112; beat = 60 / bpm
prog = [[50, 57, 62, 65], [48, 55, 60, 64], [46, 53, 58, 62], [48, 55, 60, 67]]
cache = {}
def add(buf, at, x, g=1.0):
    i = int(at * SR);
    if i >= len(buf): return
    buf[i:i + len(x)] += x[:len(buf) - i] * g
bt = 0.0; k = 0
while bt < L - 1.0:
    inside = any(marks[a] - 0.1 < bt < marks[b] for a, b in [('jump1', 'pisa'), ('jump2', 'today')])
    if not inside:
        ch = prog[(k // 8) % 4]; m = ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12
        if m not in cache: cache[m] = pluck(nt(m), 0.8, 0.22)
        add(mus, bt, cache[m])
        if k % 4 == 0:
            b = ch[0] - 12
            if b not in cache: cache[b] = pluck(nt(b), 1.4, 0.35)
            add(mus, bt, cache[b])
    bt += beat / 2; k += 1
# during the "Timmy waits" hold the music slows and goes up an octave (a century passing)
# ---- effects ----
fx = np.zeros(n, np.float32)
def whoosh(d=1.1, up=True):
    m = int(d * SR); x = rng.normal(0, 1, m).astype(np.float32); out = np.zeros(m, np.float32)
    for j, s in enumerate(range(0, m, 2400)):
        u = s / m; f = 300 + (u if up else 1 - u) * 5000; b, a = sg.butter(2, [max(60, f * 0.6) / (SR / 2), min(SR / 2 - 100, f * 1.4) / (SR / 2)], 'band')
        out[s:s + 2400] = sg.lfilter(b, a, x[s:s + 2400])
    env = np.sin(np.linspace(0, np.pi, m)) ** 1.5; return out * env * 0.6
def shimmer(d=1.0):
    m = int(d * SR); tt = np.arange(m) / SR; x = sum(np.sin(2 * np.pi * f * tt * (1 + tt * 0.6)) for f in [880, 1320, 1760, 2640]) * 0.05
    return (x * np.exp(-tt * 2)).astype(np.float32)
def thud(): m = int(0.4 * SR); tt = np.arange(m) / SR; return (np.sin(2 * np.pi * 70 * tt * (1 - tt)) * np.exp(-tt * 12) * 0.7).astype(np.float32)
def tick(): m = int(0.05 * SR); return (rng.normal(0, 1, m) * np.exp(-np.linspace(0, 8, m)) * 0.25).astype(np.float32)
def stamp(): m = int(0.25 * SR); tt = np.arange(m) / SR; return ((np.sin(2 * np.pi * 110 * tt) * 0.5 + rng.normal(0, 1, m) * 0.25) * np.exp(-tt * 25)).astype(np.float32)
add(fx, marks['jump1'] - 0.05, whoosh(1.2, True)); add(fx, marks['jump1'] + 0.2, shimmer(1.2))
add(fx, marks['jump2'] - 0.05, whoosh(1.1, True)); add(fx, marks['jump2'] + 0.2, shimmer(1.1))
add(fx, marks['pisa'], thud(), 0.6); add(fx, marks['today'], thud(), 0.6)
w0 = marks['wait'] + 0.6
for j in range(18): add(fx, w0 + j * 0.075, tick(), 0.8)                  # a century of clock ticks, fast
add(fx, marks['worse'] - 0.1, thud(), 0.9)
ts = [x for x in words if x['w'].startswith('story')];
if ts: add(fx, ts[0]['a'], stamp(), 1.0); marks['truestamp'] = ts[0]['a']
add(fx, marks['damage'] + 0.6, stamp(), 0.7)
# ---- mix: duck music under voices ----
vo = tr['narr'] + tr['timmy']; env = np.convolve(np.abs(vo), np.ones(2400) / 2400, 'same'); duck = 1 - 0.55 * np.clip(env / 0.05, 0, 1)
mix = vo + mus * 10 ** (-17 / 20) * 2.2 * duck + fx
mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.9
w.write(f'{H}/../public/audio/timmy1.wav', SR, (mix * 32767).astype(np.int16))
def envf(x):
    hop = SR // FPS; e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) if i < len(x) else 0 for i in range(0, len(x), hop)]); return [round(float(v), 3) for v in np.clip(e / 0.08, 0, 1)]
json.dump({'len': L, 'frames': int(round(L * FPS)), 'words': words, 'segs': segs, 'marks': marks, 'env': {'narr': envf(tr['narr']), 'timmy': envf(tr['timmy'])}},
          open(f'{H}/../src/timmy/ep1.json', 'w'))
print('len', L, marks)
