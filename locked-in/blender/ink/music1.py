"""Original game-show score, played by sampled instruments (FluidR3 GM, MIT). python music1.py <timing.json> <out.wav>
Every section starts exactly on its shot, so hits land on the cuts."""
import sys, json, subprocess, os, math, mido
TM = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SH = {}
for l in TM['lines']: SH.setdefault(l['shot'], [l['t0'], l['end']])[1] = l['end']
END = TM['total']; T = lambda k, d=0: SH[k][0] + d
import warp; _, NEW, _ = warp.make(TM); A = lambda k, d: SH[k][0] + NEW(k, d)
INS = dict(bass=(0, 32), brass=(1, 61), piano=(2, 0), strings=(3, 48), trem=(4, 44), timp=(5, 47), pizz=(6, 45), bell=(7, 14), choir=(8, 52), sax=(10, 66), gtr=(11, 28), glock=(12, 9), tuba=(13, 58), orch=(14, 55))
EV = []
def n(ins, p, t, d, v=90):
    ch = 9 if ins == 'dr' else INS[ins][0]
    if t < END - .02: EV.append((t, 1, ch, p, int(max(1, min(127, v))))); EV.append((min(t + d, END), 0, ch, p, 0))
def ch_(ins, ps, t, d, v=90): [n(ins, p, t, d, v) for p in ps]
K, SN, HH, OH, CR, TAMB, CLAP, RIDE = 36, 38, 42, 46, 49, 54, 39, 51
PROG = [(36, (60, 63, 67, 70)), (41, (60, 63, 65, 69)), (32, (60, 63, 67, 68)), (43, (59, 62, 65, 67))]          # Cm7 F7 Ab G7
RIFF = [(0, 72), (.75, 75), (1.5, 77), (2, 78), (2.5, 77), (3, 75), (3.5, 72)]
def funk(t0, t1, bpm=118, full=True, v=1.0):
    B = 60 / bpm; bar = 0
    ch_('orch', (48, 60), t0, .3, 80 * v) if full else None; n('dr', CR, t0, 1, 95 * v) if full else None
    while t0 + bar * 4 * B < t1 - .1:
        b = t0 + bar * 4 * B; r, c = PROG[bar % 4]; q = lambda x: b + x * B
        def p(ins, pp, x, d, vv):
            if q(x) < t1 - .06: n(ins, pp, q(x), min(d * B, t1 - q(x)), vv * v)
        for x, s in ((0, 0), (.75, 12), (1.5, 0), (2, 7), (2.75, 10), (3.25, 12), (3.5, 10)): p('bass', r + s, x, .4, 104)
        for x in (0, 1.75, 2.5): p('dr', K, x, .2, 110)
        for x in (1, 3): p('dr', SN, x, .2, 100); p('dr', CLAP, x, .2, 60)
        for x in range(8): p('dr', OH if x == 7 else HH, x / 2, .1, 74 if x % 2 else 58)
        for x in range(16): p('dr', TAMB, x / 4, .1, 30)
        for x in (.5, 1.25, 2.5, 3.25): [p('gtr', y, x, .14, 62) for y in c[1:]]
        if full:
            for x in (1.5, 3.5): [p('brass', y, x, .28, 92) for y in c]
            if bar % 2 == 0: [p('sax', y, x, .45, 86) for x, y in RIFF]; [p('brass', y - 12, x, .4, 66) for x, y in RIFF]
        bar += 1
    if t1 - t0 > 3 and full:
        for i in range(4): n('dr', (50, 48, 45, 41)[i], t1 - .48 + .12 * i, .12, 90 * v)
def tension(t0, t1, up=0):
    t, i = t0, 0
    while t < t1 - .08:
        u = (t - t0) / (t1 - t0); n('pizz', (60, 63, 66, 63)[i % 4] + up, t, .15, 72 + 40 * u); n('dr', 76 if i % 2 else 77, t, .1, 70); i += 1; t += .25 - .10 * u
    ch_('trem', (48 + up, 54 + up, 60 + up), t0, t1 - t0, 78); n('timp', 36 + up, t0, .8, 95)
    for j in range(14): n('timp', 43, t1 - .7 + .05 * j, .08, 50 + 4 * j)
def sting(t, root=60, big=False): ch_('brass', (root, root + 4, root + 7, root + 12), t, .55, 112); ch_('orch', (root - 12, root), t, .4, 96); n('dr', CR, t, 1.2, 105); n('timp', 36 + root % 12, t, .8, 108); [n('glock', root + 24 + s, t + .07 * i, .5, 84) for i, s in enumerate((0, 4, 7, 12))]
def wah(t):                                     # sad trombones, lands with the laugh
    for i, p in enumerate((58, 57, 56, 55)): n('tuba', p - 12, t + .20 * i, .17 if i < 3 else .55, 92); n('sax', p, t + .20 * i, .17 if i < 3 else .55, 70)
def rim(t): n('dr', SN, t, .1, 98); n('dr', SN, t + .13, .1, 84); n('dr', K, t + .30, .1, 110); n('dr', CR, t + .30, .9, 88)      # ba-dum-tss
def doom(t0, t1, lvl=1.0, pulse=.92):
    d = t1 - t0; roots = (36, 37, 34, 36); seg = 3.2; i = 0
    while i * seg < d - .1:
        a = t0 + i * seg; e = min(seg + .15, t1 - a); r = roots[i % 4]; ch_('strings', (r, r + 12, r + 15, r + 19), a, e, 84 * lvl); ch_('choir', (r + 24, r + 27), a, e, 66 * lvl); n('tuba', r, a, e * .9, 74 * lvl); i += 1
    t = t0
    while t < t1 - .15: n('timp', 36, t, .3, 104 * lvl); n('timp', 36, t + .22, .3, 76 * lvl); t += pulse
import bend
def bend_beat(t0, t1, grid=None):
    """original dark club beat on the dance grid: 3-beat loop, big hit on the knee drop"""
    B = bend.BEAT; g = t0 if grid is None else grid; b = int(math.ceil((t0 - g) / B - .02))
    while g + b * B < t1 - .05:
        t = g + b * B; p = b % 3; r = (36, 36, 34, 39)[(b // 3) % 4]
        def h(ins, note, dt, d, v):
            if t + dt * B < t1 - .03: n(ins, note, t + dt * B, min(d * B, t1 - t - dt * B), v)
        h('dr', K, 0, .3, 118); h('dr', CLAP, .5, .2, 84); h('dr', SN, .5, .2, 62)
        for x in (0, .25, .5, .75): h('dr', HH, x, .1, 78 if x == .5 else 50)
        h('bass', r, 0, .42, 118); h('bass', r + 12, .5, .2, 100); h('bass', r + (7 if p == 1 else 10), .75, .2, 100)
        h('pizz', r + (36, 39, 43)[p], 0, .3, 104); h('pizz', r + (43, 36, 42)[p], .5, .3, 92)
        if p == 2: h('dr', K, .6, .3, 124); h('dr', 41, .6, .4, 112); h('tuba', r, .6, .5, 112); h('brass', r + 24, .6, .3, 84); h('brass', r + 27, .6, .3, 84)
        if p == 0 and (b // 3) % 2: h('bell', r + 36, 0, 2, 66)
        b += 1
_g = T('fire'); _w = next(l['w0'][5] for l in TM['lines'] if l['shot'] == 'roar'); _k = bend.phase_for((_w - _g) / bend.BEAT, 2.6); _b = (_w - _g) / bend.BEAT + _k; FZ = _w + (2.6 - _b % 3) * bend.BEAT      # music stops dead when Max freezes
doom(0, T('intro', -.06), 1.0); n('bell', 48, .02, 3, 110); n('bell', 47, T('tease_trio'), 3, 100)
for j in range(12): n('dr', SN, T('intro', -.6) + .05 * j, .05, 40 + 6 * j)
funk(T('intro'), T('machine', -.10), v=.95)
for k in ('meet_ron', 'meet_dale'): rim(SH[k][1] - (1.17 if k == 'meet_ron' else 1.95))
doom(T('machine'), T('q1', -.05), .95); sting(A('machine', 1.25), 48)
for q in '123':
    funk(T('q' + q), T(f'q{q}_lock', -.02), 104, False, .75); tension(T(f'q{q}_lock'), T('a' + q, -.02), int(q) - 1); sting(SH['a' + q][1] - .36, 60 + 2 * (int(q) - 1))
funk(T('a1_dale'), T('q2', -.05), 118, False, .7); wah(SH['a1_dale'][1] - 1.42); funk(T('a2_ron'), T('q3', -.05), 118, False, .7); wah(SH['a2_ron'][1] - 1.42)
doom(T('scores'), T('loser2', -.05), .9); wah(SH['loser2'][1] - 1.80)
[n('dr', SN, T('scores') + .06 * j, .05, 34 + j) for j in range(int((A('scores', 1.6) - T('scores')) / .06))]; sting(A('scores', 1.62), 49)
doom(T('door'), T('fire', -.02), 1.0, .80); ch_('orch', (36, 48, 54), A('door', 1.1), .6, 118)
bend_beat(T('fire'), FZ); rim(SH['inside2'][1] - 1.44); ch_('orch', (36, 48, 55), T('roar2'), 1, 124); ch_('brass', (36, 43, 48, 54), T('roar2'), 1.7, 118); ch_('choir', (60, 66, 72), T('roar2'), 1.9, 108); bend_beat(T('fact'), T('after', -.05), T('fire'))
funk(T('after'), SH['after2'][0] - .05, 104, False, .55); rim(SH['after2'][1] - 2.42); funk(SH['after2'][1] - 1.9, T('next', -.03), 118, True, .8); funk(T('next'), END - .75, 118, False, .85); sting(END - .72, 60)
VOL = dict(bass=104, brass=84, strings=92, trem=88, timp=104, pizz=104, bell=110, choir=88, sax=84, gtr=70, glock=80, tuba=92, orch=92, piano=80); PAN = dict(brass=46, sax=84, gtr=30, strings=64, glock=90, pizz=50)
mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr)
for k, (c, pg) in INS.items(): tr += [mido.Message('program_change', channel=c, program=pg, time=0), mido.Message('control_change', channel=c, control=7, value=VOL[k], time=0), mido.Message('control_change', channel=c, control=10, value=PAN.get(k, 64), time=0), mido.Message('control_change', channel=c, control=91, value=46, time=0)]
last = 0
for t, on, c, p, v in sorted(EV): k = int(round(max(t, 0) * 1920)); tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=p, velocity=v, time=k - last)); last = k
mid.save(OUT + '.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.5', '-r', '44100', '-F', OUT, '/usr/share/sounds/sf2/FluidR3_GM.sf2', OUT + '.mid'], check=True, stdout=subprocess.DEVNULL); os.remove(OUT + '.mid'); print('notes', len(EV) // 2)
