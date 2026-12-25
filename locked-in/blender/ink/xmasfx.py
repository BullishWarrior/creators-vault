"""Catapult and Christmas sounds, made from nothing."""
import numpy as np
from scipy.signal import butter, sosfilt
from synth import SR
def bells(d=.5, g=1.0, seed=0):
    """sleigh bells, one shake"""
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(seed); x = np.zeros(n)
    for i in range(9): j = int(r.uniform(0, .07) * SR); f = r.uniform(3800, 8200); u = t[:n - j]; x[j:] += np.sin(2 * np.pi * f * u) * np.exp(-u * r.uniform(14, 26)) * r.uniform(.4, 1)
    return (g * x / np.abs(x).max()).astype(np.float32)
def twang():
    """rope goes, arm slams into the padding"""
    n = int(.9 * SR); t = np.arange(n) / SR; f = 92 + 210 * np.exp(-t * 9); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .35 * np.exp(-t * 6) + np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 21 * t))) / SR) * np.exp(-t * 4.5); x = sosfilt(butter(2, 2600, 'lowpass', fs=SR, output='sos'), x); return (x / np.abs(x).max()).astype(np.float32)
def slide(d=1.6, up=True):
    """slide whistle over the arc of the flight"""
    n = int(d * SR); t = np.arange(n) / SR; u = t / d; f = 620 + 900 * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .8; x = np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 6 * t))) / SR); return (x * np.clip(t / .03, 0, 1) * np.clip((d - t) / .08, 0, 1)).astype(np.float32)
def twinkle():
    n = int(1.6 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for i, m in enumerate((84, 88, 91, 96, 100, 103, 108)): j = int(i * .06 * SR); u = t[:n - j]; f = 440 * 2 ** ((m - 69) / 12); x[j:] += np.sin(2 * np.pi * f * u) * np.exp(-u * 4) + .3 * np.sin(2 * np.pi * 2.76 * f * u) * np.exp(-u * 9)
    return (x / np.abs(x).max()).astype(np.float32)
def rustle(d=.7):
    n = int(d * SR); t = np.arange(n) / SR; r = np.random.default_rng(4).standard_normal(n); x = sosfilt(butter(2, (1200, 6000), 'bandpass', fs=SR, output='sos'), r) * (np.exp(-t * 7) + .5 * np.exp(-((t - .25) / .06) ** 2)); return (x / np.abs(x).max()).astype(np.float32)
