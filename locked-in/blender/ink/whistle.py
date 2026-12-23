"""El Silbon's whistle, built from the notes of the legend: do re mi fa so la si, climbing. No recording is used."""
import numpy as np
from scipy.signal import butter, sosfilt
from synth import SR, midi
NOTES = (72, 74, 76, 77, 79, 81, 83)
def whistle(dur=3.0, near=0.0, seed=3, notes=NOTES, hold=.34):
    """near 0 = he sounds close (loud, dry, breathy); 1 = he sounds far away (thin, washed in echo)"""
    n = int(dur * SR); t = np.arange(n) / SR; k = len(notes); w = np.ones(k); w[-1] = hold * k / (1 - hold) * (1 - 1 / k); e = np.concatenate([[0], np.cumsum(w) / w.sum()]) * dur
    f = np.zeros(n); a = np.zeros(n)
    for i, m in enumerate(notes):
        q = (t >= e[i]) & (t < e[i + 1]); u = t[q] - e[i]; d = e[i + 1] - e[i]; p = midi(notes[i - 1]) if i else midi(m) * .94; f[q] = midi(m) + (p - midi(m)) * np.exp(-u / .028); a[q] = np.minimum(1, u / .03) * (1 - .55 * np.clip((u - d + .07) / .07, 0, 1)) * (.75 + .25 * i / k)
    last = t > e[-2]; vib = np.clip((t - e[-2] - .12) / .3, 0, 1) * last; f = f * (1 + .011 * vib * np.sin(2 * np.pi * 5.6 * t)); f = np.where(last, f * (1 - .05 * np.clip((t - dur + .28) / .28, 0, 1)), f); a *= np.clip((dur - t) / .22, 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR; r = np.random.default_rng(seed); br = r.standard_normal(n); br = sosfilt(butter(2, (900, 3200), 'bandpass', fs=SR, output='sos'), br); x = a * (np.sin(ph) + .10 * np.sin(2 * ph) + .03 * np.sin(3 * ph) + br * (.16 - .10 * near) * (.6 + .4 * np.sin(ph)))
    y = np.zeros(n + int(1.6 * SR)); y[:n] = x * (1 - .55 * near); g = .22 + .33 * near
    for d in (.031, .047, .089, .137, .211, .307, .433, .601, .823, 1.13): j = int(d * SR); y[j:j + n] += x * g * np.exp(-d * (2.6 - 1.1 * near)) * (1 if int(d * 1000) % 2 else -1)
    if near: y = sosfilt(butter(1, 2600 - 1200 * near, 'lowpass', fs=SR, output='sos'), y)
    return (y / np.abs(y).max()).astype(np.float32)
def glitch(d=.34, seed=0):
    """digital tear: gated, bit-crushed bursts"""
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR; o = np.zeros(n); i = 0
    while i < n:
        m = int(r.uniform(.010, .042) * SR); j = min(i + m, n); f = r.choice([90, 180, 420, 1300, 2600]); s = np.sign(np.sin(2 * np.pi * f * t[i:j])) * .5 + r.standard_normal(j - i) * r.uniform(.1, .8); h = int(r.choice([1, 4, 9, 16])); s = np.repeat(s[::h], h)[:j - i]; o[i:j] = np.round(s * 5) / 5 * r.choice([0, .6, 1, 1]); i = j
    return (sosfilt(butter(2, 6500, 'lowpass', fs=SR, output='sos'), o) * np.linspace(1, .3, n) * .5).astype(np.float32)
def bonk():
    n = int(.5 * SR); t = np.arange(n) / SR; f = 210 * np.exp(-t * 5) + 90; return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) + .5 * np.sin(2 * np.pi * 640 * t) * np.exp(-t * 40) + .35 * np.random.default_rng(1).standard_normal(n) * np.exp(-t * 60)).astype(np.float32)
