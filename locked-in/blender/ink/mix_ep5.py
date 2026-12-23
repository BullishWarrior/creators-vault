"""Episode 5 sound. python mix_ep5.py <lines_dir> <out.wav> <crowd_dir> <ep5 raw dir> <ep3 raw dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d as uf
from synth import *
from sync2 import *
from whistle import *
D, OUTF, CD, RD, R3 = sys.argv[1:6]; TM = json.load(open(f'{D}/timing.json')); L = TM['lines']; N = int((TM['total'] + .05) * SR); SY = Sync(TM); SH = SY.SH; T = lambda k, d=0: SH[k][0] + d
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
laugh(CB, J('ron1') + .05, 1.0, .9); laugh(LA, J('dale2') + .35, 1.8, 1.15); laugh(LB, J('a1_ron') + .05, 1.9, 1.15); laugh(LA, J('a2_dale') + .05, 2.0, 1.2); laugh(LB, J('a3_pri') + .05, 1.9, 1.15); laugh(OO, J('loser') - .1, 1.2, .9); laugh(CA, J('loser2') + .05, 1.0, .9); laugh(CA, J('plug') - .1, .9, .7); laugh(CB, J('back') + .05, 1.3, 1.0); laugh(LB, J('mummy') + .05, 1.9, 1.3); laugh(LA, J('after2') + .05, 2.4, 1.35); laugh(LB, J('after3') + .05, 2.3, 1.35)
def nz(d, n): a = mp3(d, n); return a / np.abs(a).max()
bark = nz(RD, 'bark'); i0 = np.flatnonzero(np.abs(bark) > .15)[0]; bark = bark[max(i0 - 300, 0):]; W_ = {}
def wh(t, d, near, g): at(fx, whistle(d, near), t, g)
# the legend: loud = he is far away, quiet = he is right behind you
wh(.05, 3.0, 0, .95); wh(T('tease2', 1.45), 1.7, 1, .34); wh(T('q2', 1.15), 1.5, 1, .30); wh(T('tie', -.4), 2.2, .3, .26); wh(T('fact', .9), 1.2, 0, .42); wh(J('fact') + .02, 1.5, 1, .34); wh(J('next2') + .05, 1.5, 1, .48)
gl = [(SH['tease'][0] + x, 1.0) for x in (1.05, 1.42, 2.25, 2.62)] + [(SH['tease3'][0] + .78, 1.2), (T('dale', 1.55), .8), (T('dale', 1.75), .8), (J('dale2') + .45, .9), (T('a2', .35), .9), (J('a3') - .25, .9), (T('tilt', 1.55), 1.1), (J('next2') + .10, 1.0)] + [(T('pops', x), .8) for x in (.2, .3, .6, .7)]
f8 = L[[l['shot'] for l in L].index('fact')]['w0'][8]; gl += [(f8, .9), (f8 + .75, .9)]
for i, (t, g) in enumerate(gl): at(fx, glitch(.30, i), t - .15, .95 * g)
at(fx, sfx_boom(.8), T('tease', 2.62)); at(fx, sfx_boom(1.0), T('tease3', .02)); at(fx, sfx_whoosh(.5, .45), T('intro', -.2)); laugh(CH_[int(.5 * SR):], T('intro', .9), 2.2, .5); laugh(OO, J('intro') - .1, 1.2, .5); at(fx, sfx_gasp(.4), J('dale2') + .55)
for d in SY.droptimes(): at(fx, sfx_lock(.6), d)
for k in ('dale', 'q1', 'q2', 'q3', 'a1', 'a2', 'a3', 'loser', 'after3', 'next', 'next2', 'back', 'plug'): at(fx, sfx_whoosh(.3, .32), T(k, -.18))
for k, v in dict(q1_lock=(.3, .7, 1.15), q2_lock=(.3, .7, 1.15), q3_lock=(.3, .7, 1.15)).items(): [at(fx, sfx_lock(1.0), T(k, a)) for a in v]
for k in ('a1', 'a2', 'a3'): at(fx, sfx_ding(.42), T(k, .05)); laugh(CH_[int(.5 * SR):], J(k) - .1, 1.2, .35)
for k in ('a1_ron', 'a3_pri'): at(fx, sfx_buzz(.30), T(k, -.08))
at(fx, sfx_drumroll(.95, .22), T('scores')); at(fx, sfx_buzz(.42), T('scores', 1.0)); at(fx, sfx_boom(.9), T('scores', 1.0)); at(fx, sfx_gasp(.35), T('scores', 1.05)); laugh(OO, T('strap', .2), 1.4, .8); [at(fx, sfx_ding(.6), T('strap', .05 + .16 * i), .9) for i in range(3)]
for p in POPT[:2]: at(fx, sfx_whoosh(.3, .9), T('pops', p - .14), 1.2)
at(fx, bonk(), T('pops', POPT[2]), 1.5); at(fx, sfx_boom(1.0), T('pops', POPT[2])); at(fx, sfx_gasp(.45), T('pops', 1.12)); laugh(OO, T('pops', 1.05), .8, .8)
at(fx, bark, T('tilt', .05), 1.15); at(fx, bark[:int(.35 * SR)], J('after3') + .75, .8); laugh(CH_[int(.5 * SR):], T('tilt', 1.5), 1.3, .6); laugh(CH_[int(.5 * SR):], T('next', 2.4), 1.2, .3)
e = np.sqrt(ma(vo ** 2, 8820)); on = np.clip(e / .035, 0, 1); dn = np.zeros(N); dn[int(T("tie") * SR):int(SH["joints"][1] * SR)] = 1; duck = ma(1 - (.66 + .07 * dn) * on, 2600); du2 = 1 - .45 * on; ld = 1 - .42 * np.clip(np.sqrt(ma(la ** 2, 8820)) / .08, 0, 1); qt = np.ones(N); [qt.__setitem__(slice(int(x * SR), int(y * SR)), g) for x, y, g in ((J('fact') - .05, SH['fact'][1] + .05, .16), (T('fact', .9), T('fact', 2.1), .75), (T('tilt'), T('tilt', 1.5), .7))]; mus = mu * 2.6 * duck * ld * ma(qt, 4400)
m = np.tanh((vo * 1.8 + mus + fx * .75 * (1 - .4 * on) + la * 1.3 * du2) * 1.2); m[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR)); sf.write(OUTF, m / np.abs(m).max() * .94, SR)
R = lambda x, a, b: 20 * np.log10(np.sqrt(np.mean(x[int(a * SR):int(b * SR)] ** 2)) + 1e-6)
for l in L:
    if l['who']: print(f"{l['shot']:8s} voice {R(vo * 1.8, l['t0'], l['t1']):5.1f} music under it {R(mus, l['t0'], l['t1']):5.1f}  fx {R(fx * .75, l['t0'], l['t1']):5.1f} | after: laugh {R(la * 1.3 * du2, l['t1'] + .1, l['t1'] + 1):5.1f} music {R(mus, l['t1'] + .1, l['t1'] + 1):5.1f}")
