"""Episode 6 sound. python mix_ep6.py <lines_dir> <out.wav> <crowd_dir> <ep6 raw dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d as uf
from synth import *
from sync2 import *
from whistle import bonk
from wheelsfx import *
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
laugh(CB, J('tease2') + .02, .9, .6); laugh(LB, J('dale') + .05, 1.4, 1.1); laugh(LB, J('a1_dale') + .05, 1.5, 1.2); laugh(LA, J('a2_dale') + .05, 1.6, 1.25); laugh(OO, J('loser') - .1, 1.0, .9); laugh(CA, J('loser2') + .05, 1.2, 1.0); laugh(CA, J('plug') - .1, .9, .7); laugh(CB, J('back') + .05, 1.2, 1.1); laugh(OO, J('fact') - .2, .9, .6); laugh(CB, J('joints') - .1, .6, .9); laugh(LB, J('mummy') + .05, 1.7, 1.35); laugh(LA, J('after2') + .05, 1.6, 1.3); laugh(LB, J('after3') + .05, 2.0, 1.4)
def nz(d, n): a = mp3(d, n); return a / np.abs(a).max()
bark = nz(RD, 'bark'); i0 = np.flatnonzero(np.abs(bark) > .15)[0]; bark = bark[max(i0 - 300, 0):]; W_ = {}
E3 = SH['tease3'][1]; at(fx, rumble(E3 + .1, .02, .12), 0, 1.25); at(fx, bark, .35, .5); at(fx, sfx_whoosh(.5, .9), T('tease3', .10), 1.2); at(fx, sfx_boom(1.0), T('tease3', .42), 1.1); at(fx, sfx_whoosh(.5, .45), T('intro', -.1)); laugh(CH_[int(.5 * SR):], T('intro', .9), 2.2, .5); laugh(OO, J('intro') - .1, 1.0, .5)
def ticks(f, a, b, g, gap=.045):                          # one click for every peg that passes the pointer
    ts = np.arange(a, b, .002); z = np.floor(np.array([f(t) for t in ts]) / 22.5); last = -1
    for i in np.flatnonzero(np.diff(z)):
        if ts[i] - last >= gap: at(fx, click(g, i), ts[i]); last = ts[i]
slow = lambda t: 40 + 30 * t; Tj = T('joints'); Tp = T('pops'); STOP = 1.6
ticks(slow, T('plug'), Tj, .30); ticks(lambda t: slow(t) + 700 * max(t - Tj - .15, 0) ** 2, Tj, Tp, .16); ticks(lambda t: 90 - 1500 * (1 - min((t - Tp) / STOP, 1)) ** 2.2, Tp, Tp + STOP, 1.0)
at(fx, sfx_lock(1.0), Tj + .10, .45); at(fx, sfx_whoosh(.8, .35), Tj + .3); at(fx, rumble(STOP, .1, 1.1, 9), Tp, .55); at(fx, toaster(), Tp + STOP + .02, .9); laugh(CH_[int(.5 * SR):], Tp + STOP, 1.2, .8)
at(fx, crack(), T('tilt', .05), .9); at(fx, crack(), T('tilt', .42), 1.2); at(fx, sfx_boom(1.0), T('tilt', .80), 1.2); at(fx, rumble(2.4, .1, .5), T('tilt', .75), 1.1); at(fx, sfx_gasp(.45), T('tilt', .5)); laugh(OO, T('tilt', .45), 1.3, .9)
[at(fx, bark[:int(.35 * SR)], T('tilt', d), g) for d, g in ((1.05, .8), (1.55, 1.0), (2.1, 1.0), (2.5, .7))]; at(fx, rumble(1.9, .3, .6), T('after3'), .22); at(fx, bark[:int(.35 * SR)], J('after3') + .5, .6); at(fx, rumble(1.45, 1.1, .02), SH['next2'][1] - 1.45, 1.25)
for d in SY.droptimes(): at(fx, sfx_lock(.6), d)
for k in ('dale', 'a1_dale', 'a2_dale', 'loser2', 'q1', 'q2', 'q3', 'a1', 'a2', 'a3', 'loser', 'after3', 'next', 'next2', 'back', 'plug'): at(fx, sfx_whoosh(.3, .32), T(k, -.18))
for k, v in dict(q1_lock=(.3, .7, 1.15), q2_lock=(.3, .7, 1.15), q3_lock=(.3, .7, 1.15)).items(): [at(fx, sfx_lock(1.0), T(k, a)) for a in v]
for k in ('a1', 'a2', 'a3'): at(fx, sfx_ding(.42), T(k, .05)); laugh(CH_[int(.5 * SR):], J(k) - .1, 1.2, .35)
for k in ('a1_dale', 'a2_dale'): at(fx, sfx_buzz(.30), T(k, -.08))
at(fx, sfx_drumroll(.95, .22), T('scores')); at(fx, sfx_buzz(.42), T('scores', 1.0)); at(fx, sfx_boom(.9), T('scores', 1.0)); at(fx, sfx_gasp(.35), T('scores', 1.05)); laugh(CH_[int(.5 * SR):], T('next', 1.4), 1.2, .3)
e = np.sqrt(ma(vo ** 2, 8820)); on = np.clip(e / .035, 0, 1); dn = np.zeros(N); dn[int(T("tie") * SR):int(SH["joints"][1] * SR)] = 1; duck = ma(1 - (.74 + .02 * dn) * on, 2600); du2 = 1 - .45 * on; ld = 1 - .42 * np.clip(np.sqrt(ma(la ** 2, 8820)) / .08, 0, 1); qt = np.ones(N); mus = mu * 2.6 * duck * ld
m = np.tanh((vo * 1.8 + mus + fx * .75 * (1 - .4 * on) + la * 1.3 * du2) * 1.2); m[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR)); sf.write(OUTF, m / np.abs(m).max() * .94, SR)
R = lambda x, a, b: 20 * np.log10(np.sqrt(np.mean(x[int(a * SR):int(b * SR)] ** 2)) + 1e-6)
for l in L:
    if l['who']: print(f"{l['shot']:8s} voice {R(vo * 1.8, l['t0'], l['t1']):5.1f} music under it {R(mus, l['t0'], l['t1']):5.1f}  fx {R(fx * .75, l['t0'], l['t1']):5.1f} | after: laugh {R(la * 1.3 * du2, l['t1'] + .1, l['t1'] + 1):5.1f} music {R(mus, l['t1'] + .1, l['t1'] + 1):5.1f}")
