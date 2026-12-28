"""Episode 9 sound. python mix_ep9.py <lines_dir> <out.wav> <crowd_dir> <ep7 raw dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d as uf
from synth import *
from sync2 import *
from whistle import bonk
from wheelsfx import crack, rumble
from barrelfx import *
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
laugh(LB, J('dale1') + .02, 1.3, 1.2); laugh(LA, J('a3_ron') + .02, 1.2, 1.2); laugh(OO, J('loser') - .1, .6, .8); laugh(LB, J('loser2') + .02, 1.3, 1.25); laugh(CA, J('plug') - .1, .8, .7); laugh(CA, J('tie') - .1, .7, .7); laugh(CB, J('fact') - .05, .8, .9); laugh(LB, J('back') + .02, 1.0, 1.1); laugh(LA, J('mummy') + .02, 1.4, 1.35); laugh(LB, J('after2') + .02, 1.6, 1.4)
def nz(d, n): a = mp3(d, n); return a / np.abs(a).max()
bark = nz(RD, 'bark'); E3 = SH['tease3'][1]; at(fx, sfx_whoosh(.6, .9), 0, .9); at(fx, rumble(E3, .7, 1.2, 9), 0, .55); [at(fx, knock(i), i * math.pi / 9, .7 if i in (0, 5, 6) else .15) for i in range(int(E3 * 9 / math.pi) + 1)]; at(fx, sfx_boom(1.0), E3 - .06, .9); laugh(CH_[int(.5 * SR):], T('intro', .7), 2.0, .5); laugh(OO, J('intro') - .1, .9, .5)
[at(fx, knock(30 + i, 1.4), T('joints', .2 + .4 * i), .35) for i in range(6) if T('joints', .2 + .4 * i) < SY.FZT]
[at(fx, knock(20 + i, 1.5), T('snap', .1 + .21 * i), .6) for i in range(3)]; at(fx, bark[:int(.7 * SR)], T('snap', .42), .55); at(fx, bonk(), T('snap', .55), .9); at(fx, sfx_whoosh(.3, .6), T('snap', .55)); at(fx, knock(3, .7), T('snap', .87), 1.6); at(fx, sfx_boom(.7), T('snap', .87), .9); [at(fx, knock(5 + i), T('snap', .87 + d), .6) for i, d in enumerate((.35, .70))]
at(fx, rumble(SH['pops'][1] - T('snap', .95), .3, 1.2, 8), T('snap', .95), .6); [at(fx, knock(40 + i), T('pops', i * math.pi / 8), .16) for i in range(5)]
at(fx, rumble(.42, 1.0, 1.6, 12), T('tilt'), 1.5); at(fx, sfx_whoosh(.4, .9), T('tilt', .02), .8); at(fx, strike(), T('tilt', .41), 1.7); at(fx, sfx_boom(1.0), T('tilt', .42), 1.0); at(fx, sfx_gasp(.45), T('tilt', .6)); laugh(CH_[int(.4 * SR):], T('tilt', .5), 1.5, .9)
[at(fx, knock(60 + i, .6), T('mummy', -.05 + .13 * i), .8 - .2 * i) for i in range(3)]; at(fx, birds(1.4), T('mummy', .1), .35); at(fx, birds(2.0), T('after2', 0), .5); at(fx, bark[:int(.6 * SR)], T('next2', 2.45), .4)
for d in SY.droptimes(): at(fx, sfx_lock(.6), d)
for k in ('dale1', 'a3_ron', 'loser2', 'after2', 'q1', 'q2', 'q3', 'a1', 'a2', 'a3', 'loser', 'next', 'next2', 'back', 'plug'): at(fx, sfx_whoosh(.3, .32), T(k, -.18))
for k, v in dict(q1_lock=(.1, .25, .4), q2_lock=(.1, .25, .4), q3_lock=(.1, .25, .4)).items(): [at(fx, sfx_lock(1.0), T(k, a)) for a in v]
for k in ('a1', 'a2', 'a3'): at(fx, sfx_ding(.42), T(k, .05)); laugh(CH_[int(.5 * SR):], J(k) - .1, 1.2, .35)
at(fx, sfx_buzz(.30), T('a3_ron', -.05))
at(fx, sfx_drumroll(.52, .22), T('scores')); at(fx, sfx_buzz(.42), T('scores', .55)); at(fx, sfx_boom(.9), T('scores', .55)); at(fx, sfx_gasp(.35), T('scores', .6)); laugh(CH_[int(.5 * SR):], T('next', 1.4), 1.2, .3)
e = np.sqrt(ma(vo ** 2, 8820)); on = np.clip(e / .035, 0, 1); dn = np.zeros(N); dn[int(T("tie") * SR):int(SH["joints"][1] * SR)] = 1; duck = ma(1 - (.74 + .02 * dn) * on, 2600); du2 = 1 - .45 * on; ld = 1 - .42 * np.clip(np.sqrt(ma(la ** 2, 8820)) / .08, 0, 1); qt = np.ones(N); mus = mu * 2.6 * duck * ld
m = np.tanh((vo * 1.8 + mus + fx * .75 * (1 - .4 * on) + la * 1.3 * du2) * 1.2); m[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR)); sf.write(OUTF, m / np.abs(m).max() * .94, SR)
R = lambda x, a, b: 20 * np.log10(np.sqrt(np.mean(x[int(a * SR):int(b * SR)] ** 2)) + 1e-6)
for l in L:
    if l['who']: print(f"{l['shot']:8s} voice {R(vo * 1.8, l['t0'], l['t1']):5.1f} music under it {R(mus, l['t0'], l['t1']):5.1f}  fx {R(fx * .75, l['t0'], l['t1']):5.1f} | after: laugh {R(la * 1.3 * du2, l['t1'] + .1, l['t1'] + 1):5.1f} music {R(mus, l['t1'] + .1, l['t1'] + 1):5.1f}")
