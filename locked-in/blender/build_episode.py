"""LOCKED IN ep.1 animatic: rendered shots + camera moves + captions + timer + pressure gauges + padlocks + sentence tiles -> mp4 (silent).
Usage: python build_episode.py <shots_dir> <out.mp4> [t0 t1]   (t0/t1 = optional seconds range for quick previews)
"""
import sys, os, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SHOTS, OUT = sys.argv[1], sys.argv[2]
T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; T1 = float(sys.argv[4]) if len(sys.argv) > 4 else 110
W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def F(sz): return ImageFont.truetype(FONT, sz)
META = json.load(open(os.path.join(SHOTS, 'shots.json')))
CREAM, INK, YEL, GREEN, RED, BLUE = (244, 233, 205), (11, 26, 34), (255, 210, 63), (46, 204, 113), (255, 59, 59), (58, 209, 196)
NAMES = {'BIGRON': 'BIG RON', 'DALE': 'DALE', 'PRIYA': 'PRIYA'}
COL = {'BIGRON': (214, 40, 57), 'DALE': (242, 194, 48), 'PRIYA': (31, 159, 168)}

# --------------------------------------------------------------- the episode
SENT = [['MOCHI', 'IS', 'LOCKED', 'IN'], ['THE', 'OLD', 'LIGHTHOUSE']]
ROUNDS = [
    dict(q=['In the 1500s, gossips wore an iron', 'cage on their head. What was it called?'], opts=['SCOLD\'S BRIDLE', 'IRON MAIDEN', 'BRAZEN BULL'],
         picks={'BIGRON': 0, 'DALE': 1, 'PRIYA': 2}, says={'BIGRON': 'A.', 'DALE': 'Uh... B?', 'PRIYA': 'C.'}, right=0, winner='BIGRON', loser='DALE', loser_pose='slump',
         word='LOCKED', reveal='It\'s A. The Scold\'s Bridle!', who='Ron, you\'re locked in!', gauge={'BIGRON': .3, 'DALE': .85, 'PRIYA': .55}),
    dict(q=['Locked in the stocks, what did', 'the crowd usually throw at you?'], opts=['ROTTEN FOOD', 'WATER BALLOONS', 'FEATHERS'],
         picks={'BIGRON': 1, 'DALE': 2, 'PRIYA': 0}, says={'BIGRON': 'B.', 'DALE': 'C... tar and feathers?', 'PRIYA': 'A.'}, right=0, winner='PRIYA', loser='DALE', loser_pose='shock',
         word='LIGHTHOUSE', reveal='A! Rotten food.', who='Priya, you\'re locked in!', gauge={'BIGRON': .5, 'DALE': .9, 'PRIYA': .25}),
    dict(q=['True or false: the Iron Maiden coffin', 'was probably never used on real people.'], opts=['TRUE', 'FALSE'],
         picks={'BIGRON': 1, 'DALE': 0, 'PRIYA': 1}, says={'BIGRON': 'False.', 'DALE': 'True.', 'PRIYA': 'False.'}, right=0, winner='DALE', loser='BIGRON', loser_pose='slump',
         word='MOCHI', reveal='TRUE. Mostly a myth!', who='Dale, you\'re locked in!', gauge={'BIGRON': .7, 'DALE': .35, 'PRIYA': .6}),
]
R0 = [10, 40, 70]; REVEAL_AT = [r + 25.0 for r in R0]

def shotfile(n): return os.path.join(SHOTS, n + '.png')
SEGS = []   # (t0, t1, shot, zoom0, zoom1, cx, cy)
def seg(a, b, shot, z0=1.0, z1=1.07, cx=.5, cy=.5): SEGS.append((a, b, shot, z0, z1, cx, cy))
seg(0, 4, 'host_cu_neutral', 1.0, 1.1); seg(4, 10, 'wide_idle', 1.0, 1.35, .5, .4)
for i, R in enumerate(ROUNDS):
    r = R0[i]; seg(r, r + 8, 'host_med_neutral', 1.0, 1.1)
    for k, n in enumerate(('BIGRON', 'DALE', 'PRIYA')): seg(r + 8 + k * 2.67, r + 8 + (k + 1) * 2.67, f"c_{n}_{'shock' if (n == 'DALE' and i < 2) else 'think'}", 1.0, 1.14)
    seg(r + 16, r + 19, 'host_cu_think', 1.0, 1.12)
    seg(r + 19, r + 22, 'wide_idle', 1.2, 1.3, .5, .4); seg(r + 22, r + 25, f'wide_r{i + 1}', 1.3, 1.45, .5, .4)
    seg(r + 25, r + 27, f"c_{R['loser']}_{R['loser_pose']}", 1.0, 1.1); seg(r + 27, r + 30, f"c_{R['winner']}_cheer", 1.0, 1.12)
seg(100, 103, 'wide_final', 1.0, 1.4, .5, .4); seg(103, 110, 'host_cu_cheer', 1.0, 1.12)

CAPS = [(0.2, 3.9, 'Welcome back to', 'LOCKED IN!'), (4.2, 7.0, 'Tonight: Big Ron, Dale and Priya.', ''), (7.0, 10, 'Somebody stole Mochi the dog.', 'Crack the sentence. Find him.')]
for i, R in enumerate(ROUNDS):
    r = R0[i]
    CAPS += [(r + .3, r + 3.8, f'Question {i + 1}.', ''), (r + 3.8, r + 8, R['q'][0], R['q'][1])]
    for k, n in enumerate(('BIGRON', 'DALE', 'PRIYA')): CAPS.append((r + 8.1 + k * 2.67, r + 10.6 + k * 2.67, f'{NAMES[n]}:', R['says'][n]))
    CAPS += [(r + 16.2, r + 19, 'Final answers locked in?', ''), (r + 19.2, r + 22, 'The answer is...', ''), (r + 22.2, r + 27, R['reveal'], R['who']), (r + 27.1, r + 30, f"WORD {i + 1}:", R['word'])]
CAPS += [(100.2, 103.5, 'Mochi is locked in the...', 'something.'), (103.5, 106.5, 'Three words found. Four to go.', ''), (106.5, 110, 'Follow to crack the sentence!', '')]

# --------------------------------------------------------------- drawing helpers
_img = {}
def base(n):
    if n not in _img:
        p = shotfile(n)
        if not os.path.exists(p): p = shotfile('wide_idle')
        _img[n] = Image.open(p).convert('RGB').resize((W, H))
    return _img[n]
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def stroke_text(d, xy, text, font, fill=CREAM, sw=8, anchor='mm'):
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0))
def pill(d, box, fill, outline=(0, 0, 0), w=6, r=26): d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)

def padlock(d, cx, cy, s, state, t):
    """state: 'closed' (red, shaking), 'open' (green), 'idle' (grey)"""
    col = {'closed': RED, 'open': GREEN, 'idle': (170, 170, 180)}[state]
    sh = math.sin(t * 60) * 7 if state == 'closed' else 0; cx += sh
    bw, bh = s * .86, s * .66
    sx0, sx1 = cx - bw * .32, cx + bw * .32; top = cy - bh * .5
    lift = s * .34 if state == 'open' else 0
    d.arc((sx0 - (s * .16 if state == 'open' else 0), top - s * .56 - lift, sx1 - (s * .16 if state == 'open' else 0), top + s * .22 - lift), 180, 360, fill=(0, 0, 0), width=int(s * .2))
    d.arc((sx0 - (s * .16 if state == 'open' else 0) + 5, top - s * .56 - lift + 5, sx1 - (s * .16 if state == 'open' else 0) - 5, top + s * .22 - lift - 5), 180, 360, fill=(205, 205, 212), width=int(s * .1))
    d.rounded_rectangle((cx - bw / 2, top, cx + bw / 2, top + bh), int(s * .14), fill=col, outline=(0, 0, 0), width=7)
    d.ellipse((cx - s * .08, cy - s * .12, cx + s * .08, cy + s * .04), fill=(20, 20, 20)); d.rectangle((cx - s * .03, cy, cx + s * .03, cy + s * .2), fill=(20, 20, 20))

def gauge(d, cx, cy, r, v, t):
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=CREAM, outline=(0, 0, 0), width=6)
    for a0, a1, c in ((180, 240, BLUE), (240, 300, YEL), (300, 360, RED)): d.pieslice((cx - r * .86, cy - r * .86, cx + r * .86, cy + r * .86), a0, a1, fill=c)
    d.pieslice((cx - r * .5, cy - r * .5, cx + r * .5, cy + r * .5), 180, 360, fill=CREAM)
    v = max(0, min(1, v + math.sin(t * 17) * .015 * (1 + 3 * v))); ang = math.radians(180 + 180 * v)
    d.line((cx, cy, cx + math.cos(ang) * r * .84, cy + math.sin(ang) * r * .84), fill=(0, 0, 0), width=8); d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(0, 0, 0))

def timer(d, cx, cy, r, frac, secs):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=CREAM, outline=(0, 0, 0), width=7)
    if frac > 0: d.pieslice((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), -90, -90 + 360 * frac, fill=RED)
    stroke_text(d, (cx, cy + 2), str(max(0, int(math.ceil(secs)))), F(int(r * .95)), fill=(255, 255, 255), sw=7)

def board(img, t, flips):
    d = ImageDraw.Draw(img, 'RGBA'); y0 = 170
    for ri, row in enumerate(SENT):
        ws = [len(w) * 36 + 36 for w in row]; tot = sum(ws) + 14 * (len(row) - 1); x = (W - tot) / 2; yy = y0 + ri * 86
        for w, wd in zip(row, ws):
            ft = flips.get(w)
            if ft is None: pill(d, (x, yy, x + wd, yy + 70), (24, 28, 44, 235), (0, 0, 0), 6, 16); stroke_text(d, (x + wd / 2, yy + 34), '?' * 1, F(40), (120, 125, 150), 5)
            else:
                k = ease((t - ft) / .45); hh = abs(math.cos(math.pi * k)) if k < 1 else 1
                if k < .5: pill(d, (x, yy + 35 - 35 * hh, x + wd, yy + 35 + 35 * hh), (24, 28, 44, 235), (0, 0, 0), 6, 16)
                else: pill(d, (x, yy + 35 - 35 * hh, x + wd, yy + 35 + 35 * hh), YEL + (255,), (0, 0, 0), 6, 16); d.text((x + wd / 2, yy + 35), w if hh > .6 else '', font=F(36), fill=INK, anchor='mm')
            x += wd + 14

def caption(d, a, b, l1, l2, t):
    k = ease((t - a) / .15)
    if k <= 0: return
    y = 1420 if not l2 else 1380
    stroke_text(d, (W / 2, y), l1, F(58 if len(l1) < 26 else 46), (255, 255, 255), 9)
    if l2: stroke_text(d, (W / 2, y + 80), l2, F(66 if len(l2) < 22 else 50), YEL if l1.endswith(':') or 'WORD' in l1 or l2.isupper() else (255, 255, 255), 9)

def shot_at(t):
    for s in SEGS:
        if s[0] <= t < s[1]: return s
    return SEGS[-1]

def frame(t):
    a, b, name, z0, z1, cx, cy = shot_at(t); k = ease((t - a) / (b - a)); z = z0 + (z1 - z0) * k
    im = base(name); cw, ch = W / z, H / z; x0 = min(max(cx * W - cw / 2, 0), W - cw); y0 = min(max(cy * H - ch / 2, 0), H - ch)
    img = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA')
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    flips = {}
    for i, R in enumerate(ROUNDS):
        if t >= REVEAL_AT[i]: flips[R['word']] = REVEAL_AT[i]
    if t >= 4: board(ov, t, flips)
    kind = META.get(name, {}).get('kind', '')
    heads = META.get(name, {}).get('heads', {})
    def tx(p): return ((p[0] - W / 2) - (cx * W - W / 2) + W / 2) * 0 + (p[0] - x0) * z, (p[1] - y0) * z
    # round UI
    for i, R in enumerate(ROUNDS):
        r = R0[i]
        if r + 3.8 <= t < r + 19:
            frac = 1 - (t - (r + 3.8)) / 15; timer(d, 930, 470, 66, frac, 15 * frac)
            gv = {n: R['gauge'][n] * ease((t - (r + 3.8)) / 14) for n in R['gauge']}
            if kind == 'wide':
                for n, p in heads.items():
                    if n == 'MAX': continue
                    gx, gy = tx(p); gauge(d, gx, gy - 105 * z * .9, 46 * z * .9 + 18, gv[n], t)
            elif kind.startswith('c_'):
                n = kind[2:]; gauge(d, 190, 560, 92, gv[n], t); stroke_text(d, (190, 610), NAMES[n], F(34), (255, 255, 255), 6)
        if r + 3.8 <= t < r + 8:     # question card options
            for j, o in enumerate(R['opts']):
                yy = 1110 + j * 78; pill(d, (140, yy, 940, yy + 64), CREAM + (255,), (0, 0, 0), 6, 18)
                d.ellipse((152, yy + 8, 200, yy + 56), fill=YEL, outline=(0, 0, 0), width=5); d.text((176, yy + 33), 'ABC'[j], font=F(34), fill=INK, anchor='mm'); d.text((230, yy + 33), o, font=F(34), fill=INK, anchor='lm')
        if r + 8 <= t < r + 16 and kind.startswith('c_'):    # the pick chip
            n = kind[2:]
            if n in R['picks']:
                j = R['picks'][n]; pill(d, (130, 1230, 950, 1310), YEL + (255,), (0, 0, 0), 7, 30); d.text((540, 1270), f"{'ABC'[j]}  {R['opts'][j]}", font=F(44), fill=INK, anchor='mm')
        if r + 19 <= t < r + 30 and kind == 'wide':      # padlocks
            for n, p in heads.items():
                if n == 'MAX': continue
                gx, gy = tx(p); res = t >= r + 22; st = 'idle' if not res else ('open' if n == R['winner'] else 'closed')
                if not res: st = 'closed';
                padlock(d, gx, gy - 130 * z * .9, 120 * z * .8 + 40, st, t)
        if r + 27 <= t < r + 30:      # winner banner
            pill(d, (200, 1050, 880, 1170), GREEN + (255,), (0, 0, 0), 8, 34); stroke_text(d, (540, 1110), 'LOCKED IN!', F(70), (255, 255, 255), 8)
    if 4.2 <= t < 10 and kind == 'wide':      # names at the intro
        for n, p in heads.items():
            if n == 'MAX': continue
            gx, gy = tx(p); pill(d, (gx - 150, gy + 330 * z * .6, gx + 150, gy + 330 * z * .6 + 72), COL[n] + (255,), (0, 0, 0), 7, 20); stroke_text(d, (gx, gy + 330 * z * .6 + 36), NAMES[n], F(40), (255, 255, 255), 6)
    if t < 4:      # logo slam
        k = ease(t / .3); sc_ = 1.6 - .6 * k;
        stroke_text(d, (540, 560), 'LOCKED IN', F(int(150 * sc_ / 1.6 * 1.6)), YEL, 14)
    for (a_, b_, l1, l2) in CAPS:
        if a_ <= t < b_: caption(d, a_, b_, l1, l2, t)
    if t >= 100 and kind == 'wide' or t >= 103: stroke_text(d, (540, 1000), 'NEXT EPISODE: ONE MORE HINT', F(48), YEL, 8) if t > 106.5 else None
    return Image.alpha_composite(img, ov).convert('RGB')

n0, n1 = int(T0 * FPS), int(T1 * FPS)
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', OUT], stdin=subprocess.PIPE)
for f in range(n0, n1):
    ff.stdin.write(frame(f / FPS).tobytes())
    if f % 150 == 0: print('frame', f, flush=True)
ff.stdin.close(); ff.wait(); print('done', OUT)
