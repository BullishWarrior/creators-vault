"""Episode 4 sound. python mix_ep4.py <lines_dir> <out.wav> <crowd_dir> <ep4 raw dir> <ep3 raw dir>"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d as uf
from synth import *
from sync2 import *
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
    if l['who']: x, sr = sf.read(f"{D}/l{l['i']:02d}.wav"); x = resample_poly(x, SR // 300, sr // 300); x = x * np.interp(np.arange(len(x)) / SR, (0, .33, .42), (4.5, 4.5, 1)) if l['shot'] == 'after' else x; at(vo, x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * .17, l['t0'])
s, sr = sf.read(f'{D}/score.wav'); s = s.mean(1)[:N]; mu[:len(s)] = s / np.sqrt(np.mean(s ** 2)) * .125
def crowd(n): a = mp3(CD, n); i = np.flatnonzero(np.abs(a) > .12 * np.abs(a).max())[0]; a = a[max(i - 400, 0):]; return a / ma(a ** 2, SR // 2).max() ** .5 * .16
LA, LB, CA, CB, CH_, OO = (crowd(n) for n in ('laughA', 'laughB', 'chuckA', 'chuckB', 'cheer', 'ooh'))
def laugh(x, t, d, g=1.0): x = x[:int(d * SR)].copy(); f = min(int(.6 * SR), len(x) // 2); x[-f:] *= np.linspace(1, 0, f) ** 1.4; at(la, x, t, g)
J = lambda k: max(l['t1'] for l in L if l['shot'] == k)
laugh(CB, J('dale2') + .05, 1.8, 1.1); laugh(LA, J('ron1') + .05, 1.8, 1.1); laugh(LB, J('a1_ron') + .05, 1.9, 1.15); laugh(LA, J('a2_dale') + .05, 2.0, 1.2); laugh(LB, J('did') + .05, 2.0, 1.25); laugh(OO, J('loser') - .1, 1.2, .9); laugh(CA, J('plug') - .1, .9, .7); laugh(CB, J('back') + .05, 1.7, 1.1); laugh(LB, T('tilt', .15), 1.9, 1.1); laugh(LA, J('after2') + .05, 2.4, 1.35); laugh(LB, J('after3') + .05, 2.3, 1.35); laugh(CA, J('next2') + .02, .9, .8)
def nz(d, n): a = mp3(d, n); return a / np.abs(a).max()
creak, slam, drop, snip = nz(R3, 'creak'), nz(R3, 'slam'), nz(RD, 'drop'), nz(RD, 'snip'); i0 = np.flatnonzero(np.abs(slam) > .3)[0]; slam = slam[max(i0 - 200, 0):][:int(1.2 * SR)]; slam = slam * np.linspace(1, 0, len(slam)) ** 1.5
ip = int(np.argmax(ma(drop ** 2, SR // 50))); print('drop hits at', round(ip / SR, 2)); whsh = drop[max(ip - int(.45 * SR), 0):ip + int(.8 * SR)]; whsh = whsh * np.minimum(1, np.linspace(0, 12, len(whsh))); lead = min(ip, int(.45 * SR)) / SR
def chop(t): at(fx, whsh, t - lead, 1.5); at(fx, slam, t - .01, 1.0); at(fx, sfx_boom(1.0), t)
cr = lambda i, d: creak[int((.6 + .7 * (i % 5)) * SR):][:int(d * SR)] * np.minimum(1, np.minimum(np.linspace(0, 8, int(d * SR)), np.linspace(6, 0, int(d * SR))))
for i, d in enumerate(SY.droptimes()): at(fx, cr(i, .6), d - .2, .8); at(fx, sfx_lock(.7), d)
at(fx, cr(0, .75), T('tease2', -.05), 1.1); chop(T('tease3', .35)); at(fx, sfx_gasp(.45), T('tease3', .42))
at(fx, sfx_whoosh(.5, .45), T('intro', -.2)); laugh(CH_[int(.5 * SR):], T('intro', .9), 2.2, .5); laugh(OO, J('intro') - .1, 1.2, .5)
for k in ('dale', 'q1', 'q2', 'q3', 'a1', 'a2', 'a3', 'tieline', 'loser', 'after3', 'next', 'next2', 'back', *(['plug'] if 'plug' in SH else [])): at(fx, sfx_whoosh(.3, .32), T(k, -.18))
for k, v in dict(q1_lock=(.35, .75, 1.2), q2_lock=(.3, .7, 1.15), q3_lock=(.4, .85, 1.4)).items(): [at(fx, sfx_lock(1.0), T(k, a)) for a in v]
for k in ('a1', 'a2', 'a3'): at(fx, sfx_ding(.42), T(k, .05)); laugh(CH_[int(.5 * SR):], J(k) - .1, 1.2, .35)
for k in ('a1_ron', 'a2_dale'): at(fx, sfx_buzz(.30), T(k, -.08))
at(fx, sfx_drumroll(.95, .22), T('scores')); at(fx, sfx_buzz(.42), T('scores', 1.0)); at(fx, sfx_boom(.9), T('scores', 1.0)); at(fx, sfx_gasp(.35), T('scores', 1.05)); at(fx, cr(1, 1.4), T('strap', .1), .9); laugh(OO, T('strap', .2), 1.4, .8)
for i, p in enumerate(POPT): (at(fx, cr(i + 2, .3), T('pops', p - .06), 1.3), at(fx, sfx_lock(1.6), T('pops', p), 1.2)) if i < 2 else chop(T('pops', p))
at(fx, sfx_gasp(.45), T('pops', 1.15)); at(fx, snip, T('after2', -.05), 1.2); laugh(LA, J('mummy') + .1, 1.1, .7); laugh(CH_[int(.5 * SR):], T('next', 2.4), 1.2, .3)
e = np.sqrt(ma(vo ** 2, 8820)); on = np.clip(e / .035, 0, 1); dn = np.zeros(N); dn[int(T("tie") * SR):int(SH["joints"][1] * SR)] = 1; duck = ma(1 - (.66 + .07 * dn) * on, 2600); du2 = 1 - .45 * on; ld = 1 - .42 * np.clip(np.sqrt(ma(la ** 2, 8820)) / .08, 0, 1); mus = mu * 2.6 * duck * ld
m = np.tanh((vo * 1.8 + mus + fx * .75 * (1 - .4 * on) + la * 1.3 * du2) * 1.2); m[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR)); sf.write(OUTF, m / np.abs(m).max() * .94, SR)
R = lambda x, a, b: 20 * np.log10(np.sqrt(np.mean(x[int(a * SR):int(b * SR)] ** 2)) + 1e-6)
for l in L:
    if l['who']: print(f"{l['shot']:8s} voice {R(vo * 1.8, l['t0'], l['t1']):5.1f} music under it {R(mus, l['t0'], l['t1']):5.1f}  fx {R(fx * .75, l['t0'], l['t1']):5.1f} | after: laugh {R(la * 1.3 * du2, l['t1'] + .1, l['t1'] + 1):5.1f} music {R(mus, l['t1'] + .1, l['t1'] + 1):5.1f}")
