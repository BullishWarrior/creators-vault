"""Prize wheel sounds, made from nothing: peg clicks, rolling rumble, toaster, wooden crack."""
import numpy as np
from scipy.signal import butter, sosfilt
from synth import SR
def click(g=1.0, seed=0):
    n = int(.06 * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); return (g * (np.sin(2 * np.pi * (1500 + 90 * (seed % 3)) * t) * np.exp(-t * 130) + .6 * np.sin(2 * np.pi * 520 * t) * np.exp(-t * 90) + .5 * r.standard_normal(n) * np.exp(-t * 400))).astype(np.float32)
def rumble(d, a=.2, b=.2, rate=5.0, seed=2):
    """heavy wooden wheel on floorboards; fades in over a, out over b"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed).standard_normal(n); lo = sosfilt(butter(3, (45, 240), 'bandpass', fs=SR, output='sos'), r); mid = sosfilt(butter(2, (300, 900), 'bandpass', fs=SR, output='sos'), r); bump = np.exp(-((t * rate) % 1) * 5)
    x = lo * (1.6 + 1.8 * bump) + mid * .55 * bump + .10 * np.sin(2 * np.pi * 62 * t) * bump; return (x / np.abs(x).max() * np.clip(t / max(a, .01), 0, 1) * np.clip((d - t) / max(b, .01), 0, 1)).astype(np.float32)
def toaster():
    """spring, then the bell"""
    n = int(1.3 * SR); t = np.arange(n) / SR; x = sum(g * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, g, k in ((2093, 1, 3.6), (4186, .4, 5), (6270, .2, 8))); s = np.sin(2 * np.pi * np.cumsum(180 + 260 * np.exp(-t * 18)) / SR) * np.exp(-t * 16); return (.55 * x + .8 * s).astype(np.float32)
def crack():
    n = int(.7 * SR); t = np.arange(n) / SR; r = np.random.default_rng(5); x = np.zeros(n)
    for a, g in ((0, 1), (.05, .5), (.11, .8), (.19, .4), (.24, .6)): i = int(a * SR); u = t[:n - i]; x[i:] += g * (r.standard_normal(n - i) * np.exp(-u * 70) + np.sin(2 * np.pi * r.uniform(150, 340) * u) * np.exp(-u * 26))
    return (x / np.abs(x).max()).astype(np.float32)
