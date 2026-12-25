"""Food fight sounds: splats, a pie, a gulp and chewing, all synthesised."""
import numpy as np
from synth import *
def _b(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, (lo, hi), 'bandpass', fs=SR, output='sos'), x)
def splat(seed=0, big=1.0):
    r = np.random.default_rng(seed); n = int(.34 * SR); t = np.arange(n) / SR; x = _b(r.standard_normal(n), 250, 2600) * np.exp(-t * 26) * 2.2 + np.sin(2 * np.pi * (150 * t - 130 * t * t)) * np.exp(-t * 20) * .9 * big
    for _ in range(7): k = int(r.uniform(.05, .26) * SR); m = min(n - k, int(.03 * SR)); q = np.arange(m) / SR; f = r.uniform(500, 1300); x[k:k + m] += .30 * np.sin(2 * np.pi * (f * q + 9000 * q * q)) * np.exp(-q * 120)      # wet drips
    return x / np.abs(x).max() * .8
def pie(): n = int(.7 * SR); t = np.arange(n) / SR; x = np.zeros(n); a = splat(9, 1.6); x[:len(a)] += a; x += _b(np.random.default_rng(4).standard_normal(n), 180, 900) * np.exp(-t * 9) * .9; return x / np.abs(x).max() * .9
def gulp(): n = int(.30 * SR); t = np.arange(n) / SR; f = np.where(t < .13, 210 + 900 * t, 330 - 900 * (t - .13)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(t / .02, 1) * np.exp(-np.maximum(t - .15, 0) * 26) * .8
def munch(d=.9, rate=4.6):
    r = np.random.default_rng(6); n = int(d * SR); x = np.zeros(n)
    for i in range(int(d * rate)): k = int(i / rate * SR); m = min(n - k, int(.11 * SR)); q = np.arange(m) / SR; x[k:k + m] += _b(r.standard_normal(m), 500, 3200) * np.abs(np.sin(2 * np.pi * 34 * q)) * np.exp(-q * 22)
    return x / np.abs(x).max() * .6
