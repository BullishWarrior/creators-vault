"""Soundtrack for the 'Most Hated Rulers' Shorts. Usage: python3 make_hated.py <takes.json> <dir with takes> <out.wav> <ep>
Ceausescu episode timeline: cheer 0-26 · shout 26.5 · boo 30-47 · guards 47.5 · cut 51.7 · cards 52-62 · vote 62-69
"""
import json, os, subprocess, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100; DUR = 69.0; N = int(SR * DUR)
rng = np.random.default_rng(4)
TAKES, SRC, OUT = sys.argv[1], sys.argv[2], sys.argv[3]

def t_(d): return np.arange(int(SR * d)) / SR
def bp(x, lo, hi, o=2): return signal.sosfilt(signal.butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)
def add(buf, x, at, g=1.0):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    a = max(0, -i); e = min(len(x), len(buf) - i); buf[i + a:i + e] += x[a:e] * g
def reverb(x, secs=1.2, wet=0.25):
    n = int(SR * secs); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * secs / 4)); ir = lp(ir, 3500)
    return x + wet * signal.fftconvolve(x, ir / np.abs(ir).sum() * 6)[:len(x)]
def swell(a, b, shape=1.0):
    t = np.arange(N) / SR; return np.clip((t - a) / (b - a), 0, 1) ** shape
def gate(a, b, fi=0.5, fo=0.5):
    t = np.arange(N) / SR; return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)

# ---- ambience ----
T = np.arange(N) / SR
wind = lp(rng.standard_normal(N), 380) * (0.5 + 0.5 * np.sin(T * 0.37)) * 0.55
murmur = bp(rng.standard_normal(N), 220, 2200) * (0.6 + 0.4 * lp(rng.standard_normal(N), 3) * 20).clip(0.2, 1.4)
crowd = murmur * gate(0, 51.7, 1.5, 0.12) * 0.16
# organised cheers 0-26 (swells), clapping
cheer = np.zeros(N)
for c in (6.4, 10.6, 15.0, 19.2, 23.4):
    cheer += bp(rng.standard_normal(N), 350, 3000) * np.exp(-((T - c) / 1.1) ** 2) * 0.35
claps = np.zeros(N)
for k in np.arange(6.0, 25.0, 1.15):
    tt = t_(0.08); add(claps, hp(rng.standard_normal(len(tt)), 1500) * np.exp(-tt * 70), k, 0.55)
# PA speech: syllabic formant noise
pa = np.zeros(N); i0, i1 = int(8 * SR), int(26.4 * SR)
seg = rng.standard_normal(i1 - i0); tt = np.arange(i1 - i0) / SR
syl = (np.sin(2 * np.pi * (3.8 + 1.2 * np.sin(tt * 0.7)) * tt) * 0.5 + 0.5) ** 1.5 * (0.5 + 0.5 * (lp(rng.standard_normal(i1 - i0), 2) * 12).clip(-1, 1))
pa[i0:i1] = (bp(seg, 380, 2600) + 0.6 * bp(seg, 900, 1500)) * syl * 0.5
pa = lp(pa, 3200)
# boo: low "oo" drone + whistles
f0 = 135 + 8 * np.sin(T * 5.5)
boo = sum(np.sin(2 * np.pi * np.cumsum(f0 * h) / SR) / h for h in (1, 2, 3, 4)) * 0.25
boo = lp(boo + bp(rng.standard_normal(N), 150, 700) * 0.9, 900) * swell(30, 38, 1.2) * gate(30, 51.7, 0.01, 0.12)
boo *= 0.55 + 0.45 * np.sin(T * 3.1 + np.sin(T * 0.9) * 2) ** 2
whistles = np.zeros(N)
for w in (31.5, 33.9, 36.4, 39.0, 42.5, 44.8):
    tt = t_(0.6); f = 2300 + 700 * np.sin(tt * 6) + 600 * tt
    add(whistles, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.6) * 0.07, w)
# footsteps of the guards, mic squeal, hard cut
steps = np.zeros(N)
for k in np.arange(47.6, 50.4, 0.34):
    tt = t_(0.18); add(steps, lp(rng.standard_normal(len(tt)), 400) * np.exp(-tt * 28) * 1.3 + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 30), k, 0.8)
squeal = np.zeros(N); tt = t_(0.9)
add(squeal, np.sin(2 * np.pi * np.cumsum(3100 + 120 * np.sin(tt * 40)) / SR) * np.exp(-tt * 3.0) * 0.12, 50.4)
scene = (wind * 0.5 + crowd + cheer * gate(0, 26.5, 0.2, 0.1) + claps * gate(0, 26.0, 0.1, 0.1) + pa * 0.5 + boo * 0.9 + whistles + steps + squeal) * gate(0, 51.7, 0.05, 0.1)
# thump when the picture cuts
cut = np.zeros(N); tt = t_(1.4); add(cut, np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 3.5) * 0.9, 51.65)
# ---- cards: drone + heartbeat, execution boom ----
dr = np.zeros(N); tt = t_(10)
add(dr, (np.sin(2 * np.pi * 73.4 * tt) + 0.5 * np.sin(2 * np.pi * 110 * tt) + 0.3 * np.sin(2 * np.pi * 146.8 * tt)) * 0.12 * np.minimum(1, tt), 52.0)
hb = np.zeros(N)
for k in np.arange(53.0, 62.0, 0.85):
    for off, g in ((0, 1.0), (0.2, 0.65)):
        tt = t_(0.15); add(hb, np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 24) * g, k + off, 0.8)
boom = np.zeros(N); tt = t_(2.5)
add(boom, (np.sin(2 * np.pi * np.cumsum(32 + 55 * np.exp(-tt * 5)) / SR) * np.exp(-tt * 1.8) + lp(rng.standard_normal(len(tt)), 300) * np.exp(-tt * 8) * 0.5) * 0.9, 56.5)
# ---- vote: sting + accelerating ticks + drone ----
vote = np.zeros(N); tt = t_(2.0)
add(vote, (np.sin(2 * np.pi * np.cumsum(40 + 60 * np.exp(-tt * 6)) / SR) * np.exp(-tt * 2.2)) * 0.8, 62.0)
k, gap = 62.4, 0.55
while k < 68.7:
    tt = t_(0.04); add(vote, hp(rng.standard_normal(len(tt)), 2500) * np.exp(-tt * 150) * 0.5, k); k += gap; gap = max(0.2, gap * 0.93)
dv = np.zeros(N); tt = t_(7); add(dv, (np.sin(2 * np.pi * 55 * tt) + 0.4 * np.sin(2 * np.pi * 82.4 * tt)) * 0.1, 62.0)

fx = reverb(scene * 1.0, 1.2, 0.22) + cut + (dr + hb * 0.8 + boom + vote + dv) * 0.9

# ---- voices ----
def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(float) / 32767
voice = np.zeros(N)
for name, tk in json.load(open(TAKES)).items():
    a = load(os.path.join(SRC, tk['file']))
    for i, (st, en, text, at) in enumerate(tk['segs']):
        s = int(max(0, st - 0.05) * SR); e = int((en + 0.2) * SR)
        c = a[s:e].copy(); f = int(0.01 * SR); c[:f] *= np.linspace(0, 1, f); c[-4 * f:] *= np.linspace(1, 0, 4 * f)
        act = c[np.abs(c) > 0.02]; c *= (0.18 if 'shout' in name else 0.17) / max(1e-4, np.sqrt(np.mean(act ** 2)) if len(act) else 1)
        add(voice, c, at)
env = np.convolve((np.abs(voice) > 0.01).astype(float), np.ones(int(SR * 0.25)) / int(SR * 0.25), 'same').clip(0, 1) * 3
env = env.clip(0, 1)
out = fx * (1 - 0.5 * env) * 0.9 + voice
out = np.tanh(out * 1.1) / np.tanh(1.1); out /= max(1e-9, np.abs(out).max()) / 0.9
out[-int(SR * 0.4):] *= np.linspace(1, 0, int(SR * 0.4))
wavfile.write(OUT, SR, (np.stack([out, out], 1) * 32767).astype(np.int16))
print('wrote', OUT, DUR, 's')
