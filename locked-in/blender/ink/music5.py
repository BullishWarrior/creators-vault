"""Episode 5 track: silence for the whistle, then the 150 BPM groove, played by FluidR3 GM. python music5.py <timing.json> <out.wav>
Kick on every beat = every head bop. It drops out once, when Max freezes, and comes back after the scream."""
import sys, json, subprocess, os, mido
from sync2 import *
TM = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SY = Sync(TM); SH = SY.SH; END = TM['total']; T = lambda k, d=0: SH[k][0] + d; B = BEAT
INS = dict(bass=(0, 38), brass=(1, 61), lead=(2, 80), strings=(3, 48), marimba=(4, 12), timp=(5, 47), pizz=(6, 45), agogo=(7, 113), choir=(8, 52), sax=(10, 66), gtr=(11, 28), glock=(12, 9), tuba=(13, 58), orch=(14, 55)); EV = []
def n(ins, p, t, d, v=90):
    ch = 9 if ins == 'dr' else INS[ins][0]
    if 0 <= t < END - .02: EV.append((t, 1, ch, p, int(max(1, min(127, v))))); EV.append((min(t + d, END), 0, ch, p, 0))
def ch_(ins, ps, t, d, v=90): [n(ins, p, t, d, v) for p in ps]
K, SN, HH, OH, CR, CLAP, COW = 36, 38, 42, 46, 49, 39, 56
ROOT = (36, 36, 32, 34)                                                       # Cm Cm Ab Bb, four beats each
CH = ((60, 63, 67), (60, 63, 67), (60, 63, 68), (58, 62, 65))
HOOK = [(0, 72), (.75, 72), (1.5, 75), (2, 77), (3, 75), (3.5, 72), (4, 70), (4.75, 70), (5.5, 72), (6, 67), (7, 70), (7.5, 71), (8, 72), (8.75, 72), (9.5, 75), (10, 77), (11, 80), (11.5, 79), (12, 77), (12.5, 75), (13, 74), (14, 70), (15, 67), (15.5, 71)]
def level(t):
    k = SY.shot(t)
    if k in ('tease', 'tease2', 'tease3', 'pops') or t >= SH['next2'][1] - 1.55: return 0
    if k in ('pops',) or (k == 'joints' and t >= SY.FZT - .02): return 0
    if k == 'mummy': return 0
    if k.endswith('_lock'): return 1                                         # clock: kick, tick and a climbing pulse
    if k in ('loser', 'strap', 'scores', 'after', 'tilt'): return 2           # dark half: no hook
    return 4 if k in ('intro', 'tie', 'turn', 'fact', 'joints', 'next', 'next2', 'plug') else 3
b = 0
while b * B < END - .3:
    t = b * B; L = level(t); bar = (b // 4) % 4; q = b % 4; r = ROOT[bar]; c = CH[bar]; dance = SY.shot(t) in ('tie', 'turn', 'fact', 'joints')
    def h(ins, p, x, d, v):
        if level(t + x * B) > 0: n(ins, p, t + x * B, d * B, v)
    if L:
        h('dr', K, 0, .3, 124); h('dr', K, 0, .3, 90); [h('dr', HH, x, .1, v) for x, v in ((.25, 40), (.75, 46))]; h('dr', OH, .5, .2, 74 if L > 1 else 40)
        if q in (1, 3) and L > 1: h('dr', CLAP, 0, .3, 112); h('dr', SN, 0, .3, 92)
        if L > 1: h('bass', r, 0, .32, 112); h('bass', r + 12, .5, .30, 116); (h('bass', r + (7 if q == 1 else 10), .75, .2, 98) if q in (1, 3) else None)
    if L == 1:
        u = (t - SH[SY.shot(t)][0]) / (SH[SY.shot(t)][1] - SH[SY.shot(t)][0]); [h('pizz', 60 + (0, 3, 6, 3)[(2 * b + i) % 4], x, .2, 84 + 34 * u) for i, x in enumerate((0, .5))]; h('dr', 76, 0, .1, 90); h('dr', 77, .5, .1, 78); h('bass', 36, 0, .8, 90)
    if L >= 3: [h('gtr', p, .5, .22, 72) for p in c]; [h('marimba', p + 12, x, .2, 60) for p, x in zip(c, (0, .25, .75))]
    if L == 2: [h('strings', p - 12, 0, 1, 82) for p in c]; h('timp', 36, 0, .3, 86)
    if L == 4:
        for x, p in HOOK:
            if int(x) == b % 16: h('agogo', p, x % 1, .4, 116); h('sax', p - 12, x % 1, .4, 84); h('lead', p, x % 1, .28, 60)
        if q == 0: [h('brass', p, 0, .4, 92) for p in c]
        if q == 2: [h('brass', p, .5, .3, 84) for p in c]
    elif L == 3 and (b // 16) % 2 == 0:
        for x, p in HOOK:
            if int(x) == b % 16: h('marimba', p, x % 1, .4, 92); h('agogo', p, x % 1, .3, 74)
    b += 1
for d in SY.droptimes(): n('dr', 41, d, .3, 122); n('tuba', 36, d, .5, 118); ch_('brass', (48, 55, 60), d, .3, 104)       # each knee drop turns the wheel
def sting(t, root=60): ch_('brass', (root, root + 4, root + 7, root + 12), t, .5, 112); ch_('orch', (root - 12, root), t, .4, 96); n('dr', CR, t, 1.2, 104); [n('glock', root + 24 + s, t + .05 * i, .5, 84) for i, s in enumerate((0, 4, 7, 12))]
def wah(t): [(n('tuba', p - 12, t + .2 * i, .17 if i < 3 else .5, 96), n('sax', p, t + .2 * i, .17 if i < 3 else .5, 78)) for i, p in enumerate((58, 57, 56, 55))]
for k in ('intro', 'tie', 'after2', 'next'): n('dr', CR, T(k), 1, 104); ch_('orch', (48, 60), T(k), .3, 90)
for q in '123': sting(T('a' + q), 60)
for k in ('a1_ron', 'a2_dale'): wah(SH[k][1] - 1.2)
ch_('orch', (36, 42, 48), T('scores', 1.0), .8, 122); n('dr', CR, T('scores', 1.0), 1, 110)
[ch_('orch', (36 + 2 * i, 48 + 2 * i, 54 + 2 * i), T('pops', p), .18, 118) for i, p in enumerate(POPT)]
ch_('orch', (36, 48, 54, 60), T('mummy'), 1, 124); ch_('choir', (60, 66, 72, 78), T('mummy'), 1.0, 116); [n('timp', 36, T('mummy') + .05 * j, .05, 110 - 2 * j) for j in range(18)]
[n('dr', SN, SH['mummy'][1] - .4 + .05 * j, .05, 60 + 6 * j) for j in range(8)]; [n('strings', 55 + j, T('tilt', .11 * j), .11, 90) for j in range(13)]; ch_('strings', (24, 36, 37), 0, SH['tease3'][1] - .1, 74); ch_('choir', (48, 54), T('tease2'), SH['tease3'][1] - T('tease2') - .1, 70); ch_('strings', (24, 36, 37), SH['next2'][1] - 1.5, 1.45, 74); [n('timp', 36, SH['tease3'][1] - .5 + .0625 * j, .06, 60 + 8 * j) for j in range(8)]
VOL = dict(bass=116, brass=88, lead=62, strings=90, marimba=96, timp=104, pizz=108, agogo=108, choir=88, sax=88, gtr=84, glock=84, tuba=96, orch=96); PAN = dict(brass=46, sax=80, gtr=34, marimba=88, agogo=58)
mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr)
for k, (c, pg) in INS.items(): tr += [mido.Message('program_change', channel=c, program=pg, time=0), mido.Message('control_change', channel=c, control=7, value=VOL[k], time=0), mido.Message('control_change', channel=c, control=10, value=PAN.get(k, 64), time=0), mido.Message('control_change', channel=c, control=91, value=26, time=0)]
last = 0
for t, on, c, p, v in sorted(EV): k = int(round(t * 1920)); tr.append(mido.Message('note_on' if on else 'note_off', channel=c, note=p, velocity=v, time=k - last)); last = k
mid.save(OUT + '.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.5', '-r', '44100', '-F', OUT, '/usr/share/sounds/sf2/FluidR3_GM.sf2', OUT + '.mid'], check=True, stdout=subprocess.DEVNULL); os.remove(OUT + '.mid'); print('notes', len(EV) // 2)
