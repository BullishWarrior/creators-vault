"""Home-made barrel sounds: wooden knocks, a bowling strike, dizzy birds."""
import numpy as np
from synth import SR
def knock(seed=0, pitch=1.0):
    r = np.random.default_rng(seed); t = np.arange(int(.22 * SR)) / SR; y = sum(a * np.sin(2 * np.pi * f * pitch * (1 + .04 * r.standard_normal()) * t) * np.exp(-t * d) for f, a, d in ((190, 1, 26), (410, .6, 38), (735, .35, 55), (1180, .2, 80)))
    y += .5 * r.standard_normal(len(t)) * np.exp(-t * 260); return (y / np.abs(y).max() * .5).astype(np.float32)
def strike():
    r = np.random.default_rng(9); y = np.zeros(int(1.0 * SR), np.float32)
    for i, s in enumerate(np.concatenate([[0, .01, .02], np.sort(r.exponential(.13, 16))])):
        k = knock(100 + i, r.uniform(1.6, 3.4) if i > 2 else .7) * (1 if i < 3 else r.uniform(.35, .9)); a = int(s * SR)
        if a < len(y): k = k[:len(y) - a]; y[a:a + len(k)] += k
    return y / np.abs(y).max() * .6
def birds(d=2.0):
    y = np.zeros(int(d * SR), np.float32); r = np.random.default_rng(4); s = .0
    while s < d - .12:
        t = np.arange(int(.09 * SR)) / SR; f = r.uniform(2300, 3300); w = np.sin(2 * np.pi * (f * t + 5200 * t * t)) * np.sin(np.pi * t / .09) ** 2; a = int(s * SR); y[a:a + len(w)] += w[:len(y) - a]; s += r.choice([.11, .11, .24])
    return y * .3
