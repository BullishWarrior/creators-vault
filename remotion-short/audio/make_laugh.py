# Mix for "The Laughing Epidemic": voice + synthesized pizzicato bed + SFX
import numpy as np, scipy.io.wavfile as w, scipy.signal as sg, json, os
H = os.path.dirname(os.path.abspath(__file__)); SR = 44100; LEN = 67.2; N = int(LEN * SR)
rd = lambda p: (lambda r: (r[1].astype(np.float32) / 32768.0) if r[1].ndim == 1 else r[1].mean(1).astype(np.float32) / 32768.0)(w.read(p))
voice = rd(f'{H}/lol/voice.wav'); laugh = rd(f'{H}/lol/laugh_sfx.wav')
out = np.zeros(N, np.float32); mus = np.zeros(N, np.float32); rng = np.random.default_rng(3)
def add(buf, at, x, g=1.0):
    i = int(at * SR); x = x[:max(0, N - i)]; buf[i:i + len(x)] += x * g
def pluck(f, d=0.6, g=1.0):  # Karplus-Strong pizzicato
    n = int(d * SR); p = max(2, int(SR / f)); y = np.zeros(n, np.float32); y[:p] = rng.uniform(-1, 1, p)
    for i in range(p, n): y[i] = 0.497 * (y[i - p] + y[i - p + 1])
    return y * np.exp(-np.arange(n) / SR * 5) * g
nt = lambda m: 440 * 2 ** ((m - 69) / 12)
# quirky minor pizzicato loop, 90 bpm 8ths
bpm = 90; e = 60 / bpm / 2
mel = [62, 65, 69, 65, 64, 67, 70, 67, 62, 65, 69, 72, 71, 67, 64, 61]
bass = [38, 38, 45, 45, 40, 40, 45, 37]
t0, k = 0.0, 0
while t0 < LEN:
    if 1.0 < t0 < 63.6 or t0 > 65.6:
        add(mus, t0, pluck(nt(mel[k % 16]), 0.5, 0.35 if k % 2 == 0 else 0.25))
        if k % 2 == 0: add(mus, t0, pluck(nt(bass[(k // 2) % 8]), 0.9, 0.5))
    t0 += e; k += 1
# vibes: eerie high bell every bar
for b in np.arange(1.0, 63, 4 * 60 / bpm * 2):
    tt = np.arange(int(1.6 * SR)) / SR; add(mus, b, (np.sin(2 * np.pi * nt(86) * tt) * np.exp(-tt * 3)) * 0.08)
# duck under voice
env = np.abs(voice); env = sg.lfilter([1], [1, -0.9995], env) * 0.0005 * SR / 22
env = np.convolve(np.abs(voice), np.ones(4410) / 4410, 'same'); duck = 1 - 0.55 * np.clip(env / (env.max() * 0.25), 0, 1)
duck = np.pad(duck, (0, max(0, N - len(duck))), constant_values=1)[:N]
out += mus * duck * 0.55
add(out, 0, voice, 1.0)
# SFX
def whoosh(d=0.35, g=0.25):
    n = int(d * SR); x = rng.normal(0, 1, n).astype(np.float32); b, a = sg.butter(2, [600 / (SR / 2), 4000 / (SR / 2)], 'band'); x = sg.lfilter(b, a, x)
    return x * np.sin(np.linspace(0, np.pi, n)) ** 2 * g
def pop(f=700, d=0.1, g=0.4):
    tt = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * tt * (1 + 1.5 * np.exp(-tt * 40))) * np.exp(-tt * 30) * g
def thud(g=0.9):
    tt = np.arange(int(0.6 * SR)) / SR; x = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 9) + rng.normal(0, 1, len(tt)) * np.exp(-tt * 30) * 0.4; return x * g
def tick(g=0.15):
    tt = np.arange(int(0.03 * SR)) / SR; return np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 200) * g
for c in [4.4, 7.2, 11.1, 14.6, 19.0, 22.5, 26.5, 29.5, 34.6, 41.3, 47.6, 53.6, 58.7]: add(out, c - 0.12, whoosh())
for p in [8.4, 31.1, 38.4, 43.9, 45.2, 47.7]: add(out, p, pop())
for i in range(40): add(out, 15.6 + i * 1.9 / 40, tick())       # dots filling
for i in range(18): add(out, 39.6 + i * 1.4 / 18, tick(0.2))     # months flipping
add(out, 24.25, thud()); add(out, 35.2, thud(0.5)); add(out, 36.1, thud(0.5))
add(out, 44.25, pop(300, 0.25, 0.5))   # ruler bonk
lg = laugh / (np.abs(laugh).max() + 1e-6)
add(out, 8.5, lg[:int(2.6 * SR)] * np.linspace(1, 0.3, int(2.6 * SR)), 0.22)
add(out, 11.1, lg[int(1 * SR):int(2.1 * SR)], 0.2)
add(out, 54.2, lg[:int(4.5 * SR)] * np.minimum(1, np.linspace(0, 3, int(4.5 * SR))), 0.18)
add(out, 65.6, lg, 0.5)
out = out / max(1.0, np.abs(out).max() / 0.95)
w.write(f'{H}/../public/audio/laugh.wav', SR, (out * 32767).astype(np.int16)); print('ok', len(out) / SR)
