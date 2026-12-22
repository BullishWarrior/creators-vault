"""Episode 1 sound. python mix2.py <lines_dir> <out.wav> <crowd_dir>"""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from synth import *
D, OUTF = sys.argv[1:3]; TM = json.load(open(f'{D}/timing.json')); L = TM['lines']; N = int((TM['total'] + .05) * SR); SH = {}
for l in L: SH.setdefault(l['shot'], [l['t0'], l['end']])[1] = l['end']
from scipy.ndimage import uniform_filter1d as uf
def ma(x, k): return np.maximum(uf(np.asarray(x, np.float64), k, mode='constant'), 0)
def wav(n): a, sr = sf.read(f'{D}/{n}.wav'); return resample_poly(a, SR // 300, sr // 300)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def at(b, x, t, g=1.0): add(b, np.asarray(x), t, g)
vo, fx, mu = (np.zeros(N, np.float32) for _ in range(3))
for l in L:
    if l['who']:
        x = wav(f"l{l['i']:02d}"); x = x / np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) * .17
        if l['shot'] == 'inside2': y = bp(x, 250, 3200); e = np.zeros(len(y) + 9000); e[:len(y)] = y; e[2600:2600 + len(y)] += .45 * y; e[5900:5900 + len(y)] += .25 * y; x = e * 1.2
        at(vo, x, l['t0'])
T = lambda k, d=0: SH[k][0] + d
# ---- music: rendered by music1.py
sc, sr0 = sf.read(f'{D}/score.wav'); sc = sc.mean(1) if sc.ndim > 1 else sc; assert sr0 == SR; sc = sc[:N]; mu[:len(sc)] = sc / np.sqrt(np.mean(sc ** 2)) * .115
import warp; _, NEW, _ = warp.make(TM); A = lambda k, d: SH[k][0] + NEW(k, d)
import subprocess
def crowd(n):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{sys.argv[3]}/{n}.mp3', '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
    i = np.flatnonzero(np.abs(a) > .12 * np.abs(a).max())[0]; a = a[max(i - 400, 0):]; q = ma(a ** 2, SR // 2).max() ** .5; return a / q * .16
LA, LB, CB, CH_, OO = (crowd(n) for n in ('laughA', 'laughB', 'chuckB', 'cheer', 'ooh')); la = np.zeros(N, np.float32)
def laugh(x, t, d, g=1.0): x = x[:int(d * SR)].copy(); f = min(int(.7 * SR), len(x) // 2); x[-f:] *= np.linspace(1, 0, f) ** 1.4; at(la, x, t, g)
J = lambda k: max(l['t1'] for l in L if l['shot'] == k)      # when the joke lands
laugh(CB, J('meet_ron') + .06, 1.9, 1.0); laugh(LA, J('meet_ron') + .10, 1.9, .5); laugh(CB, J('meet_priya') + .06, 1.5, .8); laugh(LA, J('meet_dale') + .10, 3.0, 1.25); laugh(LB, J('a1_dale') + .08, 2.3, 1.1); laugh(CB, J('a2_ron') + .06, 2.2, 1.15); laugh(LA, J('a2_ron') + .1, 2.2, .6)
laugh(LA, J('loser2') + .10, 2.7, 1.25); laugh(LB, J('inside2') + .06, 2.2, 1.0); laugh(LA, J('after2') + .08, 3.6, 1.45); laugh(LB, J('after2') + .3, 3.4, .8); laugh(CB, J('next2') + .05, 1.6, 1.0)
# ---- effects
def roar(d, f0=92):
    n = int(d * SR); q = np.arange(n) / SR; u = q / d; f = f0 * (1 + .55 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** .8) * (1 + .02 * np.sin(2 * np.pi * 6 * q)); ph = np.cumsum(f) / SR; s = 2 * (ph % 1) - 1 + .7 * (2 * ((ph * 1.006) % 1) - 1) + .5 * (2 * ((ph * .5) % 1) - 1); s = s * (1 + .5 * np.sin(2 * np.pi * 27 * q)) + noise(d)[:n] * .35
    x = bp(s, 90, 420) * 1.1 + bp(s, 480, 900) * .8 + bp(s, 1200, 2400) * .25; e = np.minimum(1, np.minimum(q / .12, (d - q) / .55)); x = np.tanh(x * 1.5) * e; y = np.zeros(n + SR // 2); y[:n] = x
    for dl, g in ((.09, .4), (.17, .3), (.29, .2)): i = int(dl * SR); y[i:i + n] += x * g
    return y
at(fx, sfx_boom(.8), 0); at(fx, sfx_fire(3.1, .30), 0); at(fx, roar(1.0, 80), .02, .28); at(fx, bp(wav('x_help'), 250, 2600), T('tease_eyes', .05), .9); at(fx, sfx_boom(.7), T('tease_eyes')); at(fx, sfx_whoosh(.4, .4), T('tease_trio', -.15)); at(fx, sfx_gasp(.3), T('tease_trio', .8))
def clap(t, d, g): laugh(CH_[int(.5 * SR):], t, d + .6, g * 3)
at(fx, sfx_whoosh(.6, .45), T('intro', -.2)); at(fx, sfx_boom(.7), T('intro')); clap(T('intro', 1.8), 2.8, .26)
for k in ('meet_ron', 'meet_priya', 'meet_dale'): at(fx, sfx_whoosh(.34, .35), T(k, -.30))
at(fx, sfx_clang(.5, 170), A('machine', 1.25)); at(fx, sfx_boom(.8), A('machine', 1.25)); at(fx, OO, T('machine', 1.7), .7)
LK = dict(q1_lock=((.55, 0), (1.0, 0), (1.6, 0)), q2_lock=((.5, 0), (1.05, 0), (1.6, 0)), q3_lock=((.6, 0), (1.2, 0), (2.1, 0)))
for k, v in LK.items(): at(fx, sfx_whoosh(.35, .3), T(k[:2], -.08)); [at(fx, sfx_lock(1.0), T(k, a)) for a, _ in v]
for k, g in (('a1', .32), ('a2', .32), ('a3', .4)): at(fx, sfx_whoosh(.3, .4), T(k, -.30)); at(fx, sfx_ding(.38), SH[k][1] - .33); clap(SH[k][1] - .30, 1.2, g * .8)
for k in ('a1_dale', 'a2_ron'): at(fx, sfx_buzz(.30), T(k, -.12)); 
at(fx, OO, T('a3', 1.3), .7); at(fx, sfx_drumroll(1.7, .20), A('scores', 1.65) - 1.7); at(fx, sfx_buzz(.40), A('scores', 1.65)); at(fx, sfx_boom(.9), A('scores', 1.65)); at(fx, sfx_gasp(.35), A('scores', 1.75))
at(fx, sfx_boom(.8), A('loser', .45)); 
at(fx, wav('x_no'), T('door', -.05), .55); at(fx, sfx_clang(.95, 120), T('door', 1.1)); at(fx, sfx_boom(1.0), T('door', 1.1)); at(fx, sfx_lock(1.2), T('door', 1.45))
at(fx, sfx_whoosh(.5, .4), A('fire', .75)); at(fx, sfx_fire(T('after') - T('fire') - .9, .26), T('fire', .9)); at(fx, sfx_hiss(2.6, .10), T('inside', .4)); at(fx, sfx_hiss(1.8, .12), T('inside2')); at(fx, sfx_boom(.5), T('inside'))
at(fx, roar(1.95, 88), T('roar2', -.06), 1.15); at(fx, sfx_boom(1.0), T('roar2', -.05)); at(fx, bp(wav('x_aah'), 200, 1300), T('roar2', .05), .35); at(fx, sfx_hiss(1.9, .22), T('roar2')); at(fx, sfx_gasp(.3), T('fact', .05))
at(fx, sfx_ding(.35), T('after', -.05)); at(fx, sfx_hiss(3.0, .06), T('after')); clap(J('after2') + .9, 1.7, .24); at(fx, sfx_whoosh(.4, .4), T('next', -.1)); at(fx, OO, T('next', 2.0), .7); at(fx, sfx_whoosh(.35, .35), T('next2', -.1)); at(fx, sfx_lock(1.0), A('next2', 2.55))
# ---- duck music and crowd under speech, master
e = np.sqrt(ma(vo ** 2, 8820)); duck = 1 - .74 * np.clip(e / .035, 0, 1); duck = ma(duck, 2600); du2 = 1 - .45 * np.clip(e / .035, 0, 1); lv = np.sqrt(ma(la ** 2, 8820)); ld = 1 - .45 * np.clip(lv / .08, 0, 1); mixd = vo * 1.75 + mu * 1.0 * duck * ld + fx * .75 * duck + la * 1.0 * du2
mixd = np.tanh(mixd * 1.25); f = np.ones(N); f[-int(.12 * SR):] = np.linspace(1, 0, int(.12 * SR)); mixd = mixd * f; mixd = mixd / np.abs(mixd).max() * .94; sf.write(OUTF, mixd, SR); print('ok', N / SR, 'rms', np.sqrt(np.mean(mixd ** 2)))
R = lambda x, a, b: 20 * np.log10(np.sqrt(np.mean(x[int(a * SR):int(b * SR)] ** 2)) + 1e-6)
for k in ('meet_ron', 'meet_priya', 'meet_dale', 'a1_dale', 'a2_ron', 'loser2', 'inside2', 'after2', 'next2'): j = J(k); print(f'{k:11s} voice {R(vo * 1.75, j - .8, j):5.1f}  laugh {R(la * du2, j + .15, j + 1.15):5.1f}  music {R(mu * 1.0 * duck * ld, j + .15, j + 1.15):5.1f}  fx {R(fx * .75 * duck, j + .15, j + 1.15):5.1f}')
