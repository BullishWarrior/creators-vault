"""Episode 1 sound. python mix1.py <lines_dir> <out.wav>"""
import sys, json, numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt
from synth import *
D, OUTF = sys.argv[1:3]; TM = json.load(open(f'{D}/timing.json')); L = TM['lines']; N = int((TM['total'] + .05) * SR); SH = {}
for l in L: SH.setdefault(l['shot'], [l['t0'], l['end']])[1] = l['end']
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
# ---- music
def drum(b, t, k, g=1):
    if k == 'k': n = int(.2 * SR); q = np.arange(n) / SR; at(b, np.sin(2 * np.pi * (45 * q + 6 * (1 - np.exp(-q * 22)))) * np.exp(-q * 14), t, .55 * g)
    if k == 's': at(b, noise(.17) * np.exp(-np.arange(int(.17 * SR)) / SR * 24), t, .16 * g)
    if k == 'h': at(b, noise(.04) * np.exp(-np.arange(int(.04 * SR)) / SR * 90), t, .06 * g)
def pluck(f, d, g): n = int(d * SR); q = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * h * q) * np.exp(-q * (5 + 3 * h)) / h for h in (1, 2, 3, 4)) * g
def groove(t0, t1, bpm=116, g=1.0, bright=True):
    B = 60 / bpm; prog = [(36, (60, 63, 67)), (36, (60, 63, 67)), (41, (60, 65, 68)), (43, (59, 62, 67))]; walk = (0, 7, 12, 10, 7, 3, 5, 6); t = t0; k = 0
    while t < t1 - .02:
        r, ch = prog[(k // 8) % 4]; sw = .08 * B * (k % 2)
        at(mu, tone(midi(r + walk[k % 8]), B / 2 * .85, 'tri', .34 * g, .004, .08, .55, .05), t + sw)
        if k % 8 in (2, 5) and bright: [at(mu, tone(midi(n), .16, 'saw', .055 * g, .006, .06, .4, .06), t + sw) for n in ch]
        if k % 8 in (0, 3, 4, 7) and bright: at(mu, pluck(midi(ch[(k * 2) % 3] + 12), .5, .05 * g), t + sw)
        drum(mu, t, 'k', g) if k % 4 == 0 else None; drum(mu, t, 's', g) if k % 4 == 2 else None; drum(mu, t + sw, 'h', g); t += B / 2; k += 1
def tension(t0, t1, g=1.0, f=36):
    t, i = t0, 0
    while t < t1 - .05: u = (t - t0) / (t1 - t0); at(mu, tone(midi(f + 12), .14, 'tri', .30 * g * (.6 + .5 * u), .003, .05, .3, .05), t); at(mu, pluck(midi((72, 75, 78, 75)[i % 4] + int(u * 3)), .3, .06 * g), t); at(fx, sfx_tick(.10), t); t += .25 - .07 * u; i += 1
def drone(t0, t1, g=1.0):
    d = t1 - t0; n = int(d * SR); q = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * q + p) * a for f, a, p in ((55, .5, 0), (55.6, .4, 1), (82.4, .22, 2), (110.5, .15, 0), (116.5, .10, 1))) * (.8 + .2 * np.sin(q * 5)); e = np.minimum(1, np.minimum(q / .3, (d - q) / .25)); at(mu, x * e, t0, .28 * g); t = t0
    while t < t1 - .2: drum(mu, t, 'k', 1.1 * g); drum(mu, t + .22, 'k', .7 * g); t += .92
drone(0, T('intro') - .05, 1.1); groove(T('intro'), T('machine'), g=.95); drone(T('machine'), T('q1') - .05, .9)
for q in '123':
    groove(T('q' + q), T(f'q{q}_lock'), g=.55, bright=False); tension(T(f'q{q}_lock'), T('a' + q), 1.0, 36 + int(q) - 1)
groove(T('a1'), T('q2'), g=.8); groove(T('a2'), T('q3'), g=.8); groove(T('a3'), T('scores'), g=.8); drone(T('scores'), T('after') - .1, 1.0); groove(T('after'), TM['total'], g=.85)
# ---- effects
def roar(d, f0=92):
    n = int(d * SR); q = np.arange(n) / SR; u = q / d; f = f0 * (1 + .55 * np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** .8) * (1 + .02 * np.sin(2 * np.pi * 6 * q)); ph = np.cumsum(f) / SR; s = 2 * (ph % 1) - 1 + .7 * (2 * ((ph * 1.006) % 1) - 1) + .5 * (2 * ((ph * .5) % 1) - 1); s = s * (1 + .5 * np.sin(2 * np.pi * 27 * q)) + noise(d)[:n] * .35
    x = bp(s, 90, 420) * 1.1 + bp(s, 480, 900) * .8 + bp(s, 1200, 2400) * .25; e = np.minimum(1, np.minimum(q / .12, (d - q) / .55)); x = np.tanh(x * 1.5) * e; y = np.zeros(n + SR // 2); y[:n] = x
    for dl, g in ((.09, .4), (.17, .3), (.29, .2)): i = int(dl * SR); y[i:i + n] += x * g
    return y
at(fx, sfx_boom(.8), 0); at(fx, sfx_fire(3.1, .30), 0); at(fx, roar(1.0, 80), .02, .28); at(fx, bp(wav('x_help'), 250, 2600), T('tease_eyes', .05), .9); at(fx, sfx_boom(.7), T('tease_eyes')); at(fx, sfx_whoosh(.4, .4), T('tease_trio', -.15)); at(fx, sfx_gasp(.3), T('tease_trio', .8))
def clap(t, d, g): at(fx, bp(sfx_applause(d, g), 500, 7000), t)
at(fx, sfx_whoosh(.6, .45), T('intro', -.2)); at(fx, sfx_boom(.7), T('intro')); clap(T('intro', 1.8), 2.8, .26)
for k in ('meet_ron', 'meet_priya', 'meet_dale'): at(fx, sfx_whoosh(.34, .35), T(k, -.30))
at(fx, wav('x_laugh'), T('machine', -.55), .30); at(fx, sfx_clang(.5, 170), T('machine', 1.25)); at(fx, sfx_boom(.8), T('machine', 1.25)); at(fx, wav('x_ooh'), T('machine', 1.7), .30)
LK = dict(q1_lock=((.55, 0), (1.0, 0), (1.6, 0)), q2_lock=((.5, 0), (1.05, 0), (1.6, 0)), q3_lock=((.6, 0), (1.2, 0), (2.1, 0)))
for k, v in LK.items(): at(fx, sfx_whoosh(.35, .3), T(k[:2], -.08)); [at(fx, sfx_lock(1.0), T(k, a)) for a, _ in v]
for k, g in (('a1', .32), ('a2', .32), ('a3', .4)): at(fx, sfx_whoosh(.3, .4), T(k, -.30)); at(fx, sfx_ding(.38), SH[k][1] - .33); clap(SH[k][1] - .30, 1.2, g * .8)
for k in ('a1_dale', 'a2_ron'): at(fx, sfx_buzz(.30), T(k, -.12)); at(fx, wav('x_laugh'), T(k, .95), .24)
at(fx, wav('x_ooh'), T('a3', 1.3), .28); at(fx, sfx_drumroll(1.7, .20), T('scores', .1)); at(fx, sfx_buzz(.40), T('scores', 1.65)); at(fx, sfx_boom(.9), T('scores', 1.65)); at(fx, sfx_gasp(.35), T('scores', 1.75))
at(fx, sfx_boom(.8), T('loser', .45)); at(fx, wav('x_chant'), T('loser', 1.25), .42); at(fx, wav('x_laugh'), T('loser2', 1.25), .30)
at(fx, wav('x_no'), T('door', -.05), .55); at(fx, sfx_clang(.95, 120), T('door', 1.1)); at(fx, sfx_boom(1.0), T('door', 1.1)); at(fx, sfx_lock(1.2), T('door', 1.45))
at(fx, sfx_whoosh(.5, .4), T('fire', .75)); at(fx, sfx_fire(T('after') - T('fire') - .9, .26), T('fire', .9)); at(fx, sfx_hiss(2.6, .10), T('inside', .4)); at(fx, sfx_hiss(1.8, .12), T('inside2')); at(fx, sfx_boom(.5), T('inside'))
at(fx, roar(1.95, 88), T('roar2', -.06), 1.15); at(fx, sfx_boom(1.0), T('roar2', -.05)); at(fx, bp(wav('x_aah'), 200, 1300), T('roar2', .05), .35); at(fx, sfx_hiss(1.9, .22), T('roar2')); at(fx, sfx_gasp(.3), T('fact', .05))
at(fx, sfx_ding(.35), T('after', -.05)); at(fx, sfx_hiss(3.0, .06), T('after')); at(fx, wav('x_laugh'), T('after2', .95), .50); clap(T('after2', 1.0), 2.0, .28); at(fx, sfx_whoosh(.4, .4), T('next', -.1)); at(fx, wav('x_ooh'), T('next', 2.0), .25); at(fx, sfx_whoosh(.35, .35), T('next2', -.1)); at(fx, sfx_lock(1.0), T('next2', 2.55))
# ---- duck music and crowd under speech, master
e = np.sqrt(np.convolve(vo ** 2, np.ones(8820) / 8820, 'same')); duck = 1 - .74 * np.clip(e / .035, 0, 1); duck = np.convolve(duck, np.ones(2600) / 2600, 'same'); mixd = vo * 1.75 + mu * .55 * duck + fx * .75 * duck
mixd = np.tanh(mixd * 1.25); f = np.ones(N); f[-int(.12 * SR):] = np.linspace(1, 0, int(.12 * SR)); mixd = mixd * f; mixd = mixd / np.abs(mixd).max() * .94; sf.write(OUTF, mixd, SR); print('ok', N / SR, 'rms', np.sqrt(np.mean(mixd ** 2)))
