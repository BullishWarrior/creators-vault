# Jewel mystery Day 1: cut the narrator take into lines, slot the Dennis / parrot / safe takes into gaps,
# add a bouncy synth beat (ducked, silenced after "Listen") and SFX. Writes the mix + a timeline json.
import numpy as np, scipy.io.wavfile as w, scipy.signal as sg, json, os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); SR = 44100; LEN = 70.0; N = int(LEN * SR)
J = f'{H}/jewel'

def load(name):
    wav = f'{J}/{name}.wav'
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{J}/{name}.mp3', '-ac', '1', '-ar', str(SR), wav], check=True)
    r = w.read(wav)[1]; return r.astype(np.float32) / 32768.0

narr, den, par, safe = load('narr'), load('dennis'), load('parrot'), load('safe')
WORDS = {k: json.load(open(f'{J}/{k}_words.json')) for k in ['narr', 'dennis', 'parrot', 'safe']}

def resample(x, rate):  # rate > 1 = higher + shorter
    n = int(len(x) / rate); return sg.resample(x, n).astype(np.float32)
PAR_RATE, SAFE_RATE = 1.22, 0.86
parP = resample(par, PAR_RATE)
safeP = resample(safe, SAFE_RATE)
# metallic: short comb + band
d = int(0.0045 * SR); comb = safeP.copy(); comb[d:] += 0.6 * safeP[:-d]
b, a = sg.butter(2, [250 / (SR / 2), 5000 / (SR / 2)], 'band'); safeP = sg.lfilter(b, a, comb).astype(np.float32) * 1.4

SRC = {'narr': (narr, 1.0), 'dennis': (den, 1.0), 'parrot': (parP, PAR_RATE), 'safe': (safeP, SAFE_RATE)}
# (speaker, src_a, src_b, out_at) — src times in the original take's clock
SEG = [
    ('narr', 0.0, 11.2, 0.25),
    ('safe', 1.25, 2.24, 12.45),
    ('narr', 11.3, 17.655, 13.75),
    ('narr', 17.655, 21.425, 20.45),
    ('dennis', 0.1, 2.05, 24.45),
    ('narr', 21.425, 24.81, 26.75),
    ('narr', 24.81, 27.745, 31.2),
    ('dennis', 2.36, 3.85, 34.4),
    ('narr', 27.745, 30.015, 36.15),
    ('parrot', 0.1, 1.98, 39.1),
    ('narr', 30.015, 34.44, 41.9),
    ('dennis', 4.02, 5.33, 46.55),
    ('narr', 34.44, 37.865, 48.15),
    ('narr', 37.865, 45.95, 52.6),
    ('narr', 45.95, 53.3, 61.6),
]
voice = np.zeros(N, np.float32); words = []
for spk, sa, sb, at in SEG:
    x, rate = SRC[spk]; ia, ib = int(sa / rate * SR), int(sb / rate * SR); seg = x[ia:ib].copy()
    f = int(0.006 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    i = int(at * SR); seg = seg[:N - i]; voice[i:i + len(seg)] += seg
    for wd in WORDS[spk]:
        if wd['type'] != 'word' or wd['text'].startswith('[') or wd['text'].endswith(']') or wd['text'] == '...': continue
        if sa - 0.02 <= wd['start'] < sb:
            words.append({'s': spk, 'w': wd['text'], 'a': round(at + (wd['start'] - sa) / rate, 3), 'b': round(at + (min(wd['end'], sb) - sa) / rate, 3)})
words.sort(key=lambda z: z['a'])

rng = np.random.default_rng(7); mus = np.zeros(N, np.float32); out = np.zeros(N, np.float32)
def add(buf, at, x, g=1.0):
    i = int(at * SR)
    if i >= N: return
    x = x[:N - i]; buf[i:i + len(x)] += x * g
nt = lambda m: 440 * 2 ** ((m - 69) / 12)
def env(n, dec): return np.exp(-np.arange(n) / SR * dec).astype(np.float32)
def kick():
    n = int(0.3 * SR); tt = np.arange(n) / SR; f = 50 + 90 * np.exp(-tt * 35); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 12)).astype(np.float32)
def snap():
    n = int(0.15 * SR); x = rng.normal(0, 1, n).astype(np.float32); b, a = sg.butter(2, [1500 / (SR / 2), 7000 / (SR / 2)], 'band'); return sg.lfilter(b, a, x) * env(n, 30)
def hat():
    n = int(0.05 * SR); x = rng.normal(0, 1, n).astype(np.float32); b, a = sg.butter(2, 7000 / (SR / 2), 'high'); return sg.lfilter(b, a, x) * env(n, 80)
def mar(f, d=0.35):  # marimba-ish: sine + 4x partial, fast decay
    n = int(d * SR); tt = np.arange(n) / SR; return ((np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 3.98 * tt) * np.exp(-tt * 40)) * env(n, 11)).astype(np.float32)
def bassp(f, d=0.3):
    n = int(d * SR); tt = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt); b, a = sg.butter(2, 700 / (SR / 2)); return sg.lfilter(b, a, x).astype(np.float32) * env(n, 7)

bpm = 116; e = 60 / bpm / 2
mel = [72, None, 76, 79, None, 76, 74, None, 72, None, 69, 72, None, 74, 76, None,
       77, None, 76, 74, None, 72, 74, None, 76, None, 72, 67, None, 69, 71, None]
bass = [48, 48, 55, 55, 53, 53, 55, 43]
QUIET = (11.35, 13.5)          # music + ambience stop after "Listen"
OUTRO = 69.0
t0, k = 0.0, 0
while t0 < LEN:
    if not (QUIET[0] <= t0 < QUIET[1]) and t0 < OUTRO:
        rounds = 20.4 < t0 < 61.6
        if k % 4 == 0: add(mus, t0, kick(), 0.7)
        if k % 4 == 2: add(mus, t0, snap(), 0.25)
        if rounds or k % 2 == 1: add(mus, t0, hat(), 0.12 if rounds else 0.07)
        m = mel[k % 32]
        if m and not (52.6 < t0 < 61.6): add(mus, t0, mar(nt(m)), 0.16)
        if k % 2 == 0: add(mus, t0, bassp(nt(bass[(k // 2) % 8])), 0.3)
    t0 += e; k += 1
# duck under voice
ev = np.convolve(np.abs(voice), np.ones(3000) / 3000, 'same'); duck = 1 - 0.6 * np.clip(ev / (ev.max() * 0.2), 0, 1)
out += mus * duck * 0.5
# room tone / ambience (cut in the quiet beat too)
amb = sg.lfilter(*sg.butter(1, 400 / (SR / 2)), rng.normal(0, 1, N).astype(np.float32)) * 0.012
amb[int(QUIET[0] * SR):int(QUIET[1] * SR)] = 0
out += amb
out += voice

# ---- SFX ----
def clink(f=None, g=0.25):
    f = f or rng.uniform(2800, 5200); n = int(0.25 * SR); tt = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt)) * env(n, 22)).astype(np.float32) * g
def rustle(d=0.8, g=0.12):
    n = int(d * SR); x = rng.normal(0, 1, n).astype(np.float32); b, a = sg.butter(2, [900 / (SR / 2), 6000 / (SR / 2)], 'band'); x = sg.lfilter(b, a, x)
    am = np.abs(np.convolve(rng.normal(0, 1, n), np.ones(900) / 900, 'same')) * 6; return (x * np.clip(am, 0, 1) * np.sin(np.linspace(0, np.pi, n))).astype(np.float32) * g
def chime(g=0.3):
    n = int(1.4 * SR); tt = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * nt(m) * tt) * np.exp(-tt * (3 + i)) for i, m in enumerate([84, 88, 91]))
    x[int(0.09 * SR):] += (np.sin(2 * np.pi * nt(96) * tt) * np.exp(-tt * 4))[:n - int(0.09 * SR)]; return x.astype(np.float32) * g
def click(g=0.5):
    n = int(0.04 * SR); x = rng.normal(0, 1, n).astype(np.float32) * env(n, 160); tt = np.arange(n) / SR; return (x + np.sin(2 * np.pi * 1800 * tt) * env(n, 120)) * g
def whoosh(d=0.3, g=0.16):
    n = int(d * SR); x = rng.normal(0, 1, n).astype(np.float32); b, a = sg.butter(2, [500 / (SR / 2), 3500 / (SR / 2)], 'band'); return sg.lfilter(b, a, x) * np.sin(np.linspace(0, np.pi, n)) ** 2 * g
def pop(f=650, g=0.3):
    n = int(0.1 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * f * tt * (1 + 1.5 * np.exp(-tt * 40))) * env(n, 30) * g).astype(np.float32)
def boing(g=0.25):
    n = int(0.5 * SR); tt = np.arange(n) / SR; f = 220 + 140 * np.sin(tt * 40) * np.exp(-tt * 6); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 6) * g).astype(np.float32)
def thump(g=0.4):
    n = int(0.3 * SR); tt = np.arange(n) / SR; return ((np.sin(2 * np.pi * 90 * tt) * env(n, 18) + rng.normal(0, 1, n) * env(n, 60) * 0.3) * g).astype(np.float32)
def dingdong(g=0.25):
    n = int(1.2 * SR); tt = np.arange(n) / SR; a = np.sin(2 * np.pi * nt(76) * tt) * np.exp(-tt * 3); b = np.zeros(n); h = int(0.45 * SR); b[h:] = (np.sin(2 * np.pi * nt(72) * tt) * np.exp(-tt * 3))[:n - h]; return ((a + b) * g).astype(np.float32)
def zip_(g=0.15):
    n = int(0.12 * SR); tt = np.arange(n) / SR; return (np.sin(2 * np.pi * np.cumsum(900 + 2500 * tt / 0.12) / SR) * np.sin(np.linspace(0, np.pi, n)) * g).astype(np.float32)

add(out, 0.45, rustle(1.1, 0.12))
for i in range(12): add(out, 0.6 + i * 0.075 + rng.uniform(0, 0.03), clink(g=0.18))
for tt_, gg in [(1.95, 0.3), (2.32, 0.22), (2.55, 0.14), (2.7, 0.08)]: add(out, tt_, clink(3400, gg))       # ruby bounces
add(out, 5.25, rustle(1.6, 0.15)); add(out, 6.95, boing()); add(out, 7.55, thump(0.35))           # mask pull, hair, mask drops
for c in [4.95, 8.25, 10.4, 16.3, 20.35, 26.6, 31.1, 38.4, 41.9, 48.1, 52.6, 58.55, 60.25, 62.4, 69.0]: add(out, c - 0.1, whoosh())
add(out, QUIET[1] - 0.02, click(0.6))                                                             # beat back with a click
for tt_ in [13.85, 14.05, 14.25]: add(out, tt_, click(0.25))                                       # dial turns into a mouth
add(out, 18.1, pop(500)); add(out, 18.95, pop(800)); add(out, 19.6, pop(700, 0.2))                 # lie → safe → tile
add(out, 26.65, dingdong())
for c in [30.35, 41.15, 51.8]: add(out, c, click(0.55)); add(out, c + 0.08, chime())               # word lands
for tt_ in [38.7, 39.3, 40.9]: add(out, tt_, pop(1200, 0.08))                                      # blinks
add(out, 59.95, zip_())
add(out, 62.9, pop(600)); add(out, 63.6, pop(750))
for tt_, gg in [(69.25, 0.28), (69.55, 0.2), (69.75, 0.12)]: add(out, tt_, clink(3400, gg))
out = out / max(1.0, np.abs(out).max() / 0.95)
os.makedirs(f'{H}/../public/audio', exist_ok=True)
w.write(f'{H}/../public/audio/jewel1.wav', SR, (out * 32767).astype(np.int16))
json.dump({'len': LEN, 'words': words}, open(f'{H}/../src/jewel/timeline.json', 'w'), indent=0)
print('ok', len(words), 'words')
for z in words: print(z['s'][0], z['a'], z['b'], z['w'])
