"""Procedural soundtrack + SFX for "Detention Escape" ep1. Run: python3 audio/make_audio.py
Writes public/audio/mix.wav. Every sound is synthesized here, so there are no licensing issues."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
import os

SR = 44100
DUR = 61.0
N = int(SR * DUR)
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(SR * d)) / SR

def env(n, a=0.005, r=0.1, sustain=None):
    e = np.ones(n)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    nr = min(n, int(r * SR))
    e[-nr:] *= np.exp(-np.linspace(0, 6, nr))
    return e

def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def lp(x, f, order=2):
    sos = signal.butter(order, f, btype='low', fs=SR, output='sos'); return signal.sosfilt(sos, x)
def hp(x, f, order=2):
    sos = signal.butter(order, f, btype='high', fs=SR, output='sos'); return signal.sosfilt(sos, x)

def add(buf, x, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf): return
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += x * gain

def reverb(x, secs=1.2, wet=0.25, tone=4000):
    ir = rng.standard_normal(int(SR * secs)) * np.exp(-np.linspace(0, 7, int(SR * secs)))
    ir = lp(ir, tone); ir /= np.abs(ir).sum() ** 0.5 * 8
    return x * (1 - wet) + signal.fftconvolve(x, ir)[: len(x)] * wet

def midi(m): return 440 * 2 ** ((m - 69) / 12)

# ---------------- instruments ----------------
def pluck(freq, dur=0.5, bright=0.5):
    n = int(SR * dur); p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = bright * buf[i % p] + (1 - bright) * 0.5 * (buf[i % p] + buf[(i + 1) % p])
        buf[i % p] *= 0.996
    return out * env(n, 0.002, dur * 0.6)

def clarinet(freq, dur):
    t = t_(dur); vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
    ph = 2 * np.pi * freq * np.cumsum(vib) / SR
    x = sum(np.sin(k * ph) / k for k in (1, 3, 5, 7))
    return lp(x, 2500) * env(len(t), 0.02, 0.08) * 0.5

def kick():
    t = t_(0.35); f = 40 + 90 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

def snare():
    t = t_(0.25)
    return (hp(rng.standard_normal(len(t)), 1500) * 0.6 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t * 18)

def hat(open_=False):
    t = t_(0.2 if open_ else 0.05)
    return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * (15 if open_ else 80)) * 0.5

def string_stab(freqs, dur=0.25):
    t = t_(dur)
    x = sum(signal.sawtooth(2 * np.pi * f * t * (1 + d)) for f in freqs for d in (-0.003, 0.003))
    return lp(x / (2 * len(freqs)), 3000) * env(len(t), 0.005, dur * 0.7)

def drone(freq, dur):
    t = t_(dur)
    x = sum(signal.sawtooth(2 * np.pi * freq * m * t * (1 + d)) for m in (1, 1.5) for d in (-0.002, 0.002))
    return lp(x, 400) * np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 0.8) * 0.15

# ---------------- music ----------------
music = np.zeros(N)
BEAT = 0.5  # 120 bpm
bass_line = [50, 53, 57, 56, 55, 53, 52, 49]       # D minor sneaky walk
mel = [74, None, 77, 76, None, 74, 73, None, 74, None, 69, None, 70, 69, 68, None]

def sneaky(start, end, intensity=1.0):
    b = 0; tt = start
    while tt < end - 0.01:
        add(music, pluck(midi(bass_line[b % 8] - 12), 0.45, 0.3), tt, 0.55)
        if b % 2 == 1: add(music, string_stab([midi(62), midi(65), midi(69)], 0.12), tt + 0.25, 0.10 * intensity)
        add(music, hat(), tt + 0.25, 0.10)
        m = mel[b % 16]
        if m and intensity > 0.9 and (b // 16) % 2 == 0:
            add(music, clarinet(midi(m), 0.22), tt, 0.16)
        tt += BEAT; b += 1

def chase(start, end):
    tt = start; b = 0
    while tt < end - 0.01:
        add(music, kick(), tt, 0.7)
        if b % 2 == 1: add(music, snare(), tt, 0.35)
        add(music, hat(), tt, 0.12); add(music, hat(), tt + 0.25, 0.12)
        root = [50, 50, 53, 48][(b // 4) % 4]
        for k in (0, 0.25):
            add(music, pluck(midi(root - 12), 0.24, 0.2), tt + k, 0.5)
        add(music, string_stab([midi(root + 12), midi(root + 15), midi(root + 19)], 0.2), tt + 0.25, 0.14)
        tt += BEAT; b += 1

sneaky(0.0, 20.0)
add(music, drone(midi(38), 7.5), 20.0, 1.0)            # eye opens: tension
sneaky(27.0, 38.0, 1.1)
add(music, drone(midi(37), 8.5), 38.0, 1.0)            # hiding from janitor
chase(46.0, 53.0)
music = reverb(music, 1.0, 0.18)

# ---------------- SFX ----------------
sfx = np.zeros(N)

def thump(gain=1.0, dur=0.12):
    t = t_(dur)
    return (lp(rng.standard_normal(len(t)), 600) * 0.6 + np.sin(2 * np.pi * 70 * t)) * np.exp(-t * 40) * gain

def step_tile(soft=False):
    t = t_(0.09)
    click = hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 120) * (0.15 if soft else 0.5)
    return click + thump(0.25 if soft else 0.6, 0.09)

def snore(dur=2.6):
    t = t_(dur)
    inhale = np.clip(t / (dur * 0.55), 0, 1) * (t < dur * 0.55)
    exhale = (t >= dur * 0.55) * np.exp(-(t - dur * 0.55) * 3)
    flutter = 0.55 + 0.45 * np.sin(2 * np.pi * 28 * t)
    n = rng.standard_normal(len(t))
    return bp(n, 90, 700) * (inhale * flutter * 1.6) + bp(n, 300, 1600) * exhale * 0.4

def tick():
    t = t_(0.03); return hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 300)

def scrape(dur=0.7):
    t = t_(dur); stick = (np.sin(2 * np.pi * 37 * t) > 0.2).astype(float)
    return bp(rng.standard_normal(len(t)), 500, 2200) * stick * env(len(t), 0.03, 0.2) * 0.9

def creak(dur=1.9):
    t = t_(dur)
    f = 180 + 120 * np.cumsum(rng.standard_normal(len(t))) / np.sqrt(len(t)) * 3 + 60 * np.sin(2 * np.pi * 0.7 * t)
    x = signal.sawtooth(2 * np.pi * np.cumsum(np.abs(f)) / SR)
    am = (np.sin(2 * np.pi * 22 * t) > -0.3).astype(float)
    return bp(x * am, 300, 2500) * env(len(t), 0.05, 0.4) * 0.6

def sting():
    t = t_(2.5)
    boom = np.sin(2 * np.pi * np.cumsum(35 + 60 * np.exp(-t * 6)) / SR) * np.exp(-t * 2.5)
    cluster = sum(signal.sawtooth(2 * np.pi * midi(m) * t) for m in (62, 63, 68, 74)) / 4
    return boom * 0.9 + lp(cluster, 2500) * np.exp(-t * 1.8) * 0.35

def whoosh(dur=0.6):
    t = t_(dur); n = rng.standard_normal(len(t))
    lo = 300 + 3000 * (t / dur)
    out = np.zeros_like(n)
    for i in range(0, len(t), 1024):
        seg = n[i:i + 1024]; c = lo[i]
        out[i:i + len(seg)] = bp(seg, c * 0.7, min(c * 1.4, 18000))
    return out * np.sin(np.pi * t / dur) * 0.8

def heartbeat(count):
    out = np.zeros(int(SR * count * 0.85))
    for k in range(count):
        for off, g in ((0, 1.0), (0.18, 0.7)):
            tt = t_(0.15)
            add(out, np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 25) * g, k * 0.85 + off)
    return out

def door_bar():
    t = t_(0.4)
    clank = sum(np.sin(2 * np.pi * f * t) for f in (620, 1130, 1870)) * np.exp(-t * 14) * 0.2
    return clank + thump(1.0, 0.4)

room = lp(np.cumsum(rng.standard_normal(N)) / 300, 300); room /= np.abs(room).max()

# classroom 0-32
for s in range(0, 27): add(sfx, tick(), s + 0.0, 0.35)
for at in (4.2, 7.0, 10.0, 24.3): add(sfx, snore(), at, 0.55)
add(sfx, scrape(), 13.2, 0.7)
for k, at in enumerate(np.arange(14.6, 19.8, 0.62)): add(sfx, step_tile(True), at, 0.8)
add(sfx, sting() * 0.6, 20.2, 0.9)
add(sfx, heartbeat(5), 20.6, 0.9)
for at in np.arange(27.2, 28.2, 0.62): add(sfx, step_tile(True), at, 0.8)
add(sfx, creak(), 28.4, 0.9)
# corridor 32-46
for at in np.arange(32.2, 38.0, 0.48): add(sfx, step_tile(), at, 0.6)
add(sfx, whoosh(), 38.0, 0.8); add(sfx, sting() * 0.5, 38.25, 0.7)
add(sfx, heartbeat(6), 39.2, 1.0)
for at in np.arange(39.5, 46.0, 0.7): add(sfx, step_tile(), at, 0.35)   # janitor walking
# yard 46-57
add(sfx, door_bar(), 46.05, 0.9)
for at in np.arange(46.4, 52.6, 0.3): add(sfx, step_tile(), at, 0.55)
add(sfx, sting(), 52.8, 1.0)
add(sfx, whoosh(0.8), 56.4, 0.8); add(sfx, sting() * 0.7, 57.1, 0.8)
sfx = reverb(sfx, 0.8, 0.2)
add(sfx, room, 0, 0.02)

mix = music * 0.8 + sfx * 0.9
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix /= max(1e-9, np.abs(mix).max()) / 0.9
fade = int(SR * 0.6); mix[-fade:] *= np.linspace(1, 0, fade)
os.makedirs('public/audio', exist_ok=True)
wavfile.write('public/audio/mix.wav', SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16))
print('wrote public/audio/mix.wav', DUR, 's')

# ---------------- vote card (end of every episode) + recap opener ----------------
def write(name, x):
    x = np.tanh(x * 1.1) / np.tanh(1.1); x /= max(1e-9, np.abs(x).max()) / 0.9
    wavfile.write(f'public/audio/{name}.wav', SR, (np.stack([x, x], 1) * 32767).astype(np.int16))

vote = np.zeros(int(SR * 6.5))
add(vote, sting(), 0.0, 0.9)
add(vote, drone(midi(38), 6.3), 0.1, 1.4)
k = 0.0; gap = 0.5
while k < 6.2:
    add(vote, tick() * 1.5, k + 0.4, 0.7); add(vote, pluck(midi(62 if int(k * 2) % 2 else 69), 0.2, 0.2), k + 0.4, 0.25)
    k += gap; gap = max(0.18, gap * 0.93)
fade = int(SR * 0.3); vote[-fade:] *= np.linspace(1, 0, fade)
write('vote', reverb(vote, 1.0, 0.2))

recap = np.zeros(int(SR * 2.6))
add(recap, whoosh(0.7), 0.0, 0.9); add(recap, sting() * 0.6, 0.55, 0.8)
recap[-int(SR * 0.4):] *= np.linspace(1, 0, int(SR * 0.4))
write('recap', recap)
print('wrote vote.wav, recap.wav')

# ================= per-episode soundtracks (series format) =================
def pencil_crack():
    t = t_(0.25); n = rng.standard_normal(len(t))
    x = hp(n, 1800) * np.exp(-t * 60) * 1.2; x += thump(0.4, 0.25)[:len(x)] * 0.5; return x

def glass():
    t = t_(1.6); n = rng.standard_normal(len(t))
    x = hp(n, 3000) * np.exp(-t * 6) * 0.7
    for k in range(14):
        tt = t_(0.3); f = rng.uniform(2500, 7000)
        add(x, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 20) * 0.25, rng.uniform(0.05, 0.9))
    return x + thump(0.8, 1.6) * 0.4

def keys(dur=1.5):
    x = np.zeros(int(SR * dur)); k = 0.0
    while k < dur - 0.05:
        tt = t_(0.03); add(x, hp(rng.standard_normal(len(tt)), 2000) * np.exp(-tt * 200) * 0.6, k); k += rng.uniform(0.06, 0.16)
    return x

def beep(f=1200, d=0.12):
    tt = t_(d); return np.sin(2 * np.pi * f * tt) * env(len(tt), 0.005, 0.03) * 0.3

def heavy_step():
    x = thump(1.0, 0.2); s = step_tile() * 0.5; x[:len(s)] += s; return x

def rattle():
    tt = t_(0.6); return bp(rng.standard_normal(len(tt)), 800, 3000) * (np.sin(2 * np.pi * 18 * tt) > 0) * np.exp(-tt * 3) * 0.7

import json, os
VCUES = json.load(open('audio/voice_cues.json')) if os.path.exists('audio/voice_cues.json') else {}

def voices(n_ep, n):
    # ElevenLabs lines (see split_voices.py), RMS-matched, plus a smoothed envelope for ducking
    v = np.zeros(n)
    for c in VCUES.get(str(n_ep), []):
        x = wavfile.read('public/audio/voice/' + c['file'])[1].astype(float) / 32767
        act = x[np.abs(x) > 0.02]
        x = x * (0.16 / max(1e-4, np.sqrt(np.mean(act ** 2)) if len(act) else 1))
        add(v, x, c['at'], 1.0)
    env = (np.abs(v) > 0.01).astype(float)
    k = int(SR * 0.25); env = np.convolve(env, np.ones(k) / k, 'same'); env = np.clip(env * 3, 0, 1)
    return v, env

def build(L, music_parts, sfx_parts, vote_at, recap, n_ep=0):
    n = int(SR * L); mu = np.zeros(n); fx = np.zeros(n)
    global music
    for kind, a, b in music_parts:
        music = np.zeros(n)
        if kind == 'sneaky': sneaky(a, b)
        elif kind == 'sneaky_soft': sneaky(a, b, 0.6)
        elif kind == 'chase': chase(a, b)
        elif kind == 'drone': add(music, drone(midi(38), b - a), a, 1.0)
        elif kind == 'drone_low': add(music, drone(midi(33), b - a), a, 1.2)
        mu += music
    mu = reverb(mu, 1.0, 0.18)
    for fn, at, g in sfx_parts: add(fx, fn(), at, g)
    fx = reverb(fx, 0.8, 0.2)
    if recap: add(fx, whoosh(0.7), 0.0, 0.9); add(fx, sting() * 0.6, 0.55, 0.8)
    vote = wavfile.read('public/audio/vote.wav')[1][:, 0].astype(float) / 32767
    v, env = voices(n_ep, n)
    out = mu * 0.75 * (1 - 0.6 * env) + fx * 0.9 * (1 - 0.3 * env)
    out[int(vote_at * SR):] *= 0.0
    i = int(vote_at * SR); vt = vote[:n - i]
    add(out, vt * (1 - 0.55 * env[i:i + len(vt)]), vote_at, 0.85)
    out += v
    out = np.tanh(out * 1.1) / np.tanh(1.1); out /= max(1e-9, np.abs(out).max()) / 0.9
    out[-int(SR * 0.4):] *= np.linspace(1, 0, int(SR * 0.4))
    return out

def steps(a, b, gap, g, fn=None):
    return [((fn or step_tile), x, g) for x in np.arange(a, b, gap)]

def ticks(a, b, g=0.35): return [(tick, float(x), g) for x in np.arange(a, b, 1.0)]

ep = {}
# EP1: 0-2.8 hook, 4.3 class (c = t-4.3), vote 55.3
ep[1] = build(62.1,
    [('drone', 0.0, 2.9), ('sneaky', 4.3, 47.2), ('drone_low', 47.3, 55.3)],
    [(sting, 0.25, 0.8), (whoosh, 2.6, 0.9), (lambda: sting() * 0.5, 3.0, 0.6)] + ticks(4.3, 47.3) +
    [(snore, 8.7, 0.5), (snore, 11.6, 0.45), (snore, 28.0, 0.3), (snore, 44.0, 0.4),
     (lambda: scrape(0.25), 13.6, 0.4), (whoosh, 29.6, 0.35), (lambda: scrape(), 38.5, 0.7)] +
    steps(39.9, 47.1, 0.62, 0.8, lambda: step_tile(True)) +
    [(pencil_crack, 47.3, 1.0), (lambda: sting() * 0.7, 47.45, 0.8), (lambda: heartbeat(6), 48.3, 1.0), (sting, 50.0, 0.9)],
    55.3, False, 1)
# EP2: recap 0-2.5, class 2.5-17.5, corridor 17.5-55 (e = t-17.5), vote 55
ep[2] = build(61.8,
    [('drone_low', 2.5, 9.0), ('sneaky_soft', 9.0, 17.5), ('sneaky', 17.5, 42.1), ('drone', 42.1, 55.0)],
    [(lambda: heartbeat(5), 2.6, 1.0), (snore, 6.6, 0.55)] + steps(10.1, 12.9, 0.62, 0.8, lambda: step_tile(True)) +
    [(creak, 13.7, 0.9), (whoosh, 17.2, 0.6)] + steps(17.7, 22.5, 0.48, 0.6) +
    [(lambda: beep(900, 0.08), 28.0, 0.4), (lambda: beep(900, 0.08), 29.0, 0.4)] + steps(32.1, 42.0, 0.48, 0.55) +
    [(creak, 41.8, 0.7), (sting, 42.1, 1.0), (lambda: heartbeat(8), 44.4, 1.0), (lambda: scrape(1.2), 44.8, 0.25), (lambda: scrape(1.2), 46.6, 0.25)] +
    steps(50.5, 55.0, 0.7, 0.8, heavy_step) + [(whoosh, 52.6, 0.5)],
    55.0, True, 2)
# EP3: recap, corridor 2.5-18 (h = t-2.5), closet 18-41.5 (k = t-18), yard 41.5-56 (y = t-41.5), vote 56
ep[3] = build(62.8,
    [('drone_low', 2.5, 18.0), ('drone', 18.0, 32.0), ('drone_low', 32.0, 38.4), ('chase', 38.5, 48.2), ('drone', 48.3, 56.0)],
    [(whoosh, 2.5, 0.7)] + steps(2.6, 4.5, 0.3, 0.6) + steps(4.6, 7.1, 0.7, 0.8, heavy_step) + [(lambda: heartbeat(6), 7.0, 1.0)] +
    steps(9.1, 14.0, 0.7, 0.5, heavy_step) + steps(14.5, 18.0, 0.62, 0.7, lambda: step_tile(True)) + [(creak, 17.6, 0.5)] +
    [(lambda: keys(2.0), 23.0, 0.8), (beep, 24.9, 1.0), (beep, 25.4, 1.0), (glass, 28.9, 0.9), (sting, 32.0, 1.0), (lambda: beep(600, 0.4), 32.05, 0.8),
     (lambda: keys(1.8), 35.9, 0.8), (lambda: beep(1500, 0.25), 37.9, 1.0)] + steps(38.4, 40.5, 0.45, 1.0, heavy_step) +
    [(rattle, 39.0, 0.9), (door_bar, 40.0, 0.9), (whoosh, 41.3, 0.7)] + steps(41.8, 48.0, 0.3, 0.55) +
    [(sting, 48.3, 1.0), (lambda: heartbeat(7), 49.5, 0.9)],
    56.0, True, 3)
for k, x in ep.items():
    wavfile.write(f'public/audio/ep{k}.wav', SR, (np.stack([x, x], 1) * 32767).astype(np.int16))
print('wrote ep1-3.wav')
