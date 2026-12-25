"""Episode 8 sound. python mix_ep8.py <lines_dir> <out.wav> <crowd_dir> <ep7 raw dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d as uf
from synth import *
from sync2 import *
from whistle import bonk
from foodfx import *
D, OUTF, CD, RD = sys.argv[1:5]; TM = json.load(open(f'{D}/timing.json')); L = TM['lines']; N = int((TM['total'] + .05) * SR); SY = Sync(TM); SH = SY.SH; T = lambda k, d=0: SH[k][0] + d
ma = lambda x, k: np.maximum(uf(np.asarray(x, np.float64), k, mode='constant'), 0)
def mp3(d, n): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{d}/{n}.mp3', '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
def at(b, x, t, g=1.0): add(b, np.asarray(x), max(t, 0), g)
from scipy.signal import butter, sosfilt
def tin(x):
    y = sosfilt(butter(2, (320, 3400), 'bandpass', fs=SR, output='sos'), x)
    for d, g in ((.011, .55), (.023, .40), (.041, .28)): k = int(d * SR); y[k:] += g * y[:-k].copy()
    return y
vo, fx, mu, la = (np.zeros(N, np.float32) for _ in range(4))
for l in L:
    if l['who']: x, sr = sf.read(f"{D}/l{l['i']:02d}.wav"); x = resample_poly(x, SR // 300, sr // 300); at(vo, x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * .17, l['t0'])
s, sr = sf.read(f'{D}/score.wav'); s = s.mean(1)[:N]; mu[:len(s)] = s / np.sqrt(np.mean(s ** 2)) * .125
def crowd(n): a = mp3(CD, n); i = np.flatnonzero(np.abs(a) > .12 * np.abs(a).max())[0]; a = a[max(i - 400, 0):]; return a / ma(a ** 2, SR // 2).max() ** .5 * .16
LA, LB, CA, CB, CH_, OO = (crowd(n) for n in ('laughA', 'laughB', 'chuckA', 'chuckB', 'cheer', 'ooh'))
def laugh(x, t, d, g=1.0): x = x[:int(d * SR)].copy(); f = min(int(.6 * SR), len(x) // 2); x[-f:] *= np.linspace(1, 0, f) ** 1.4; at(la, x, t, g)
J = lambda k: max(l['t1'] for l in L if l['shot'] == k)
laugh(LB, J('ron1') + .02, 1.3, 1.2); laugh(LA, J('a2_ron') + .02, 1.2, 1.2); laugh(CB, J('priya2') + .02, .8, .9); laugh(OO, J('loser') - .1, .6, .8); laugh(LB, J('loser2') + .02, 1.2, 1.2); laugh(CA, J('plug') - .1, .8, .7); laugh(CB, J('fact') - .05, .8, .9); laugh(CB, J('back') + .02, .7, 1.0); laugh(LA, J('pops') + .02, 1.4, 1.35); laugh(CB, J('dale3') + .02, .9, 1.0); laugh(OO, J('after2') - .1, .7, .9); laugh(LA, J('mummy') + .02, 1.4, 1.35); laugh(LB, J('after3') + .02, 1.7, 1.4)
def nz(d, n): a = mp3(d, n); return a / np.abs(a).max()
E3 = SH['tease3'][1]; at(fx, sfx_whoosh(.6, .9), 0, 1.2); at(fx, sfx_whoosh(.5, .9), T('tease3'), 1.3); at(fx, sfx_boom(1.0), E3 - .06, .9); [(at(fx, sfx_whoosh(.3, .12), max(.3 * i - .2, 0)), at(fx, splat(i), .3 * i + .09, .30 if .3 < .3 * i < 1.8 else .8)) for i in range(8)]; laugh(CH_[int(.5 * SR):], T('intro', .7), 2.0, .5); laugh(OO, J('intro') - .1, .9, .5)
HT = (.22, .42, .60, .76, .92, 1.06, 1.20); [(at(fx, sfx_whoosh(.25, .5), T('snap', h - .22)), at(fx, splat(20 + i, 1.3), T('snap', h - .02), 1.25)) for i, h in enumerate(HT)]; at(fx, sfx_whoosh(.3, .7), T('snap', 1.26)); at(fx, gulp(), T('snap', 1.56), 1.5); at(fx, munch(.36), T('snap', 1.8), .9)
at(fx, munch(.30), T("pops"), .25); at(fx, munch(.9), J('pops') + .1, .8); laugh(CH_[int(.4 * SR):], T('snap', .3), 1.5, .8)
at(fx, sfx_whoosh(.4, .9), T('tilt', -.02), 1.2); at(fx, pie(), T('tilt', .33), 1.6); at(fx, sfx_boom(.8), T('tilt', .33), .8); at(fx, sfx_gasp(.45), T('tilt', .40)); laugh(CH_[int(.4 * SR):], T('tilt', .5), 1.2, .8); at(fx, splat(50, .6), T('mummy', .1), .5)
for d in SY.droptimes(): at(fx, sfx_lock(.6), d)
for k in ('ron1', 'a2_ron', 'priya2', 'loser2', 'dale3', 'after2', 'mummy', 'q1', 'q2', 'q3', 'a1', 'a2', 'a3', 'loser', 'after3', 'next', 'next2', 'back', 'plug'): at(fx, sfx_whoosh(.3, .32), T(k, -.18))
for k, v in dict(q1_lock=(.1, .25, .4), q2_lock=(.1, .25, .4), q3_lock=(.1, .25, .4)).items(): [at(fx, sfx_lock(1.0), T(k, a)) for a in v]
for k in ('a1', 'a2', 'a3'): at(fx, sfx_ding(.42), T(k, .05)); laugh(CH_[int(.5 * SR):], J(k) - .1, 1.2, .35)
at(fx, sfx_buzz(.30), T('a2_ron', -.05))
at(fx, sfx_drumroll(.52, .22), T('scores')); at(fx, sfx_buzz(.42), T('scores', .55)); at(fx, sfx_boom(.9), T('scores', .55)); at(fx, sfx_gasp(.35), T('scores', .6)); laugh(CH_[int(.5 * SR):], T('next', 1.4), 1.2, .3)
e = np.sqrt(ma(vo ** 2, 8820)); on = np.clip(e / .035, 0, 1); dn = np.zeros(N); dn[int(T("tie") * SR):int(SH["joints"][1] * SR)] = 1; duck = ma(1 - (.74 + .02 * dn) * on, 2600); du2 = 1 - .45 * on; ld = 1 - .42 * np.clip(np.sqrt(ma(la ** 2, 8820)) / .08, 0, 1); qt = np.ones(N); mus = mu * 2.6 * duck * ld
m = np.tanh((vo * 1.8 + mus + fx * .75 * (1 - .4 * on) + la * 1.3 * du2) * 1.2); m[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR)); sf.write(OUTF, m / np.abs(m).max() * .94, SR)
R = lambda x, a, b: 20 * np.log10(np.sqrt(np.mean(x[int(a * SR):int(b * SR)] ** 2)) + 1e-6)
for l in L:
    if l['who']: print(f"{l['shot']:8s} voice {R(vo * 1.8, l['t0'], l['t1']):5.1f} music under it {R(mus, l['t0'], l['t1']):5.1f}  fx {R(fx * .75, l['t0'], l['t1']):5.1f} | after: laugh {R(la * 1.3 * du2, l['t1'] + .1, l['t1'] + 1):5.1f} music {R(mus, l['t1'] + .1, l['t1'] + 1):5.1f}")
