"""Episode 5 graphics + encode. python overlay_ep5.py <timing> <frames> <wav> <out.mp4> [t0 t1 | still t]"""
import sys, json, math, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
TJ, FR, WAV, OUTF = sys.argv[1:5]; TM = json.load(open(TJ)); L = TM['lines']; TOTAL = TM['total']; W, H, SF, FO = 1080, 1920, 15, 30; SH = {}
for l in L: SH.setdefault(l['shot'], [l['t0'], l['end']])[1] = l['end']
FNT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'; SER = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
@lru_cache(None)
def font(s, f=FNT): return ImageFont.truetype(f, s)
INK = (20, 15, 18); CREAM = (247, 238, 208); GOLD = (255, 205, 60); RED = (208, 52, 44); TEAL = (47, 143, 134); COL = dict(MAX=(157, 92, 192), BIGRON=(222, 82, 62), DALE=(52, 170, 158), PRIYA=(240, 178, 48), SIL=(96, 128, 104), DOG=(170, 96, 52)); NAME = dict(MAX='MAX', BIGRON='BIG RON', DALE='DALE', PRIYA='PRIYA', SIL='EL SILBÓN', DOG='SAUSAGE')
Q = dict(q1=('What does he carry in his sack?', ["His father's bones", 'Potatoes', 'Laundry'], 0, dict(BIGRON='C', PRIYA='A', DALE='A')), q2=('His whistle sounds far away. Where is he?', ['Far away', 'Right behind you', 'In the toilet'], 1, dict(BIGRON='A', PRIYA='B', DALE='B')), q3=('What scares him off?', ['Garlic', 'Chilli, or a dog', 'His manager'], 1, dict(BIGRON='A', PRIYA='C', DALE='B')))
from sync2 import Sync, pulse, POPT
SY = Sync(TM)
def back(u): u = min(max(u, 0), 1); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2
def text(d, xy, t, s, fill, stroke=0, f=FNT, anchor='mm'): d.text(xy, t, font=font(s, f), fill=fill, stroke_width=stroke, stroke_fill=INK, anchor=anchor)
def paste(im, layer, cx, cy, sc=1.0, rot=0):
    if sc <= .02: return
    if rot: layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
    if abs(sc - 1) > .004: layer = layer.resize((max(1, int(layer.width * sc)), max(1, int(layer.height * sc))), Image.LANCZOS)
    im.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)
@lru_cache(64)
def arrow(name, col):
    w = max(150, int(font(46).getlength(name)) + 54); A = Image.new('RGBA', (w * 2 + 20, 440), (0,) * 4); d = ImageDraw.Draw(A); c = w + 10
    d.rounded_rectangle((c - w + 12, 12, c + w - 12, 140), 26, fill=INK); d.rounded_rectangle((c - w + 22, 22, c + w - 22, 130), 18, fill=col); d.text((c, 77), name, font=font(84), fill=CREAM, stroke_width=7, stroke_fill=INK, anchor='mm')
    p = [(c - 46, 160), (c + 46, 160), (c + 46, 270), (c + 104, 270), (c, 400), (c - 104, 270), (c - 46, 270)]; d.polygon(p, fill=col); d.line(p + p[:2], fill=INK, width=16, joint='curve'); d.line([(c - 24, 180), (c - 24, 285)], fill=(255, 255, 255, 150), width=12); return A.resize((A.width // 2, A.height // 2), Image.LANCZOS)
@lru_cache(8)
def qcard(k, hl):
    q, op, ok, _ = Q[k]; A = Image.new('RGBA', (980, 520), (0,) * 4); d = ImageDraw.Draw(A); d.rounded_rectangle((10, 40, 970, 236), 26, fill=INK); d.rounded_rectangle((18, 48, 962, 228), 20, fill=CREAM)
    t = {'q1': 'QUESTION 1', 'q2': 'QUESTION 2', 'q3': 'FINAL QUESTION  x2 POINTS'}[k]; w = font(38).getlength(t) + 50; d.rounded_rectangle((490 - w / 2, 8, 490 + w / 2, 74), 16, fill=RED if k == 'q3' else TEAL, outline=INK, width=6); text(d, (490, 41), t, 38, CREAM)
    s = 58
    while font(s).getlength(q) > 890: s -= 1
    text(d, (490, 152), q, s, INK)
    for i, o in enumerate(op):
        y = 252 + i * 86; g = hl and i == ok; d.rounded_rectangle((20, y, 740, y + 76), 20, fill=INK); d.rounded_rectangle((27, y + 7, 733, y + 69), 15, fill=(66, 160, 84) if g else (52, 40, 58) if not hl else (92, 80, 88)); d.ellipse((36, y + 11, 90, y + 65), fill=GOLD, outline=INK, width=4); text(d, (63, y + 38), 'ABC'[i], 38, INK); text(d, (114, y + 38), o, 44, CREAM, f=FNT, anchor='lm')
    return A
@lru_cache(4)
def banner(k):
    q, op, ok, _ = Q[k]; t = op[ok].upper(); fs = 82
    while font(fs).getlength(t) > 760: fs -= 2
    w = int(font(fs).getlength(t)) + 230; A = Image.new('RGBA', (w, 170), (0,) * 4); d = ImageDraw.Draw(A); d.rounded_rectangle((4, 4, w - 5, 165), 38, fill=INK); d.rounded_rectangle((16, 16, w - 17, 153), 28, fill=(66, 160, 84)); d.ellipse((34, 32, 140, 138), fill=GOLD, outline=INK, width=7); text(d, (87, 85), 'ABC'[ok], 72, INK); text(d, (166, 85), t, fs, CREAM, 6, anchor='lm'); return A
@lru_cache(4)
def clockface():
    A = Image.new('RGBA', (400, 420), (0,) * 4); d = ImageDraw.Draw(A)
    for s in (-1, 1): d.ellipse((200 + s * 118 - 52, 20, 200 + s * 118 + 52, 124), fill=INK)
    d.rectangle((188, 8, 212, 70), fill=INK); d.ellipse((30, 50, 370, 390), fill=INK); d.ellipse((56, 76, 344, 364), fill=CREAM); return A
def clock(u, n):
    A = clockface().copy(); d = ImageDraw.Draw(A); d.pieslice((64, 84, 336, 356), -90, -90 + 360 * u, fill=RED)
    for i in range(12): a = i * math.pi / 6; d.line([(200 + 122 * math.sin(a), 220 - 122 * math.cos(a)), (200 + 138 * math.sin(a), 220 - 138 * math.cos(a))], fill=INK, width=9)
    text(d, (200, 220), str(n), 170, INK if u < .5 else CREAM, 0 if u < .5 else 10); return A.resize((200, 210), Image.LANCZOS)
def painm(v):
    A = Image.new('RGBA', (560, 420), (0,) * 4); d = ImageDraw.Draw(A); hot = v >= 6; d.pieslice((20, 20, 540, 540), 180, 360, fill=INK); d.pieslice((32, 32, 528, 528), 180, 360, fill=(222, 165, 52)); d.pieslice((56, 56, 504, 504), 180, 360, fill=CREAM)
    for i in range(10): a0 = 180 + i * 18; c = [(120, 176, 110)] * 3 + [(240, 190, 60)] * 3 + [(232, 120, 48)] * 2 + [RED] * 2; d.pieslice((72, 72, 488, 488), a0 + 1, a0 + 17, fill=c[i])
    d.pieslice((140, 140, 420, 420), 180, 360, fill=CREAM); d.rectangle((20, 278, 540, 294), fill=INK); a = math.radians(180 + 18 * min(v, 10)); d.line([(280, 280), (280 + 190 * math.cos(a), 280 + 190 * math.sin(a))], fill=INK, width=15); d.ellipse((252, 252, 308, 308), fill=INK)
    d.rounded_rectangle((110, 306, 450, 404), 18, fill=RED if hot else INK); text(d, (280, 354), f'PAIN {min(int(v), 10)}', 64, CREAM, f=SER); return A.resize((300, 225), Image.LANCZOS)
@lru_cache(32)
def chip(letter, good):
    A = Image.new('RGBA', (180, 180), (0,) * 4); d = ImageDraw.Draw(A); c = GOLD if good is None else (66, 160, 84) if good else RED; d.rounded_rectangle((8, 8, 172, 172), 40, fill=INK); d.rounded_rectangle((20, 20, 160, 160), 30, fill=c); text(d, (90, 90), letter, 110, INK if good is None else CREAM); return A
KEY = {'LOCKED', 'IN!', 'WHISTLE?', 'SILBÓN!', 'WHISTLER!', 'GHOST', 'VENEZUELA!', 'LONELY.', 'SACK?', 'BONES!', 'LAUNDRY.', 'BEHIND', 'YOU!', 'YOU.', 'DOUBLE', 'POINTS!', 'CHILLI!', 'DOG!', 'DOG?!', 'MANAGER.', 'FIGHTING', 'FINALLY.', 'KILLED', 'FATHER.', 'CURSED', 'FOREVER!', 'FIGHT!', 'CLOSE,', 'AWAY.', 'AWAY', 'BAG!', 'SAUSAGE!', 'SAUSAGE', 'BAG?', 'BREAKING', 'WHEEL,', 'CATAPULT?', 'COMMENT', 'TOOL', 'PAGE.'}
CH = []
for l in L:
    if not l['who']: continue
    ws = l['text'].upper().split(); g, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= 3 or len(' '.join(cur)) > 13 or w[-1] in '.!?,': g.append(cur); cur = []
    if cur: g.append(cur)
    i = 1
    while i < len(g):      # no lonely one-word leftovers
        if len(g[i]) == 1 and len(g[i][0]) < 8 and g[i-1][-1][-1] not in '.!?,' and len(' '.join(g[i-1] + g[i])) <= 21: g[i-1] = g[i-1] + g.pop(i)
        else: i += 1
    wt = [sum(len(x) for x in c) + 2 + 3 * (c[-1][-1] in '.!?,') for c in g]; s = sum(wt); t = l['t0']; d = l['t1'] - l['t0']
    if 'w0' in l:                                        # real word times from the recording
        n0 = np.cumsum([0] + [len(c) for c in g]); st = [l['t0'] if j == 0 else l['w0'][n0[j]] for j in range(len(g))] + [l['t1'] + .12]
        for j, c in enumerate(g): CH.append((st[j], max(st[j + 1], st[j] + .2), ' '.join(c).replace('...', ''), l['who']))
        continue
    for c, x in zip(g, wt): CH.append((t, t + d * x / s, ' '.join(c).replace('...', ''), l['who'])); t += d * x / s
BIGC = {'MISS!', 'BONK!', 'WOOF!'}
for p, q, w in zip(POPT, POPT[1:] + (1.5,), ('MISS!', 'MISS!', 'BONK!')): CH.append((SH['pops'][0] + p, SH['pops'][0] + q - .11, w, 'POP'))
for p in (.10, .62, 1.10): CH.append((SH['tilt'][0] + p, SH['tilt'][0] + p + .30, 'WOOF!', 'POP'))
@lru_cache(128)
def cap(t, who, big):
    s = 122 if big else 92
    while font(s).getlength(t) > 730: s -= 2      # stay clear of TikTok's buttons on the right
    w = int(font(s).getlength(t)) + 60; A = Image.new('RGBA', (w, s + 70), (0,) * 4); d = ImageDraw.Draw(A); x = 30
    for q in t.split(): c = GOLD if q in KEY or big else (255, 255, 255); d.text((x, A.height / 2), q, font=font(s), fill=c, stroke_width=13, stroke_fill=INK, anchor='lm'); x += font(s).getlength(q + ' ')
    return A
yy, xx = np.mgrid[0:H, 0:W]; VG = (1 - .38 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .68)) ** 2 - .32, 0, 1))[..., None].astype(np.float32)
CUT = sorted(v[0] for v in SH.values()); NF = int(TOTAL * SF); _m = {}
def meta(i):
    i = min(max(i, 0), NF - 1)
    if i not in _m: _m[i] = json.load(open(f'{FR}/{i:05d}.json'))
    return _m[i]
_f = [None, None]
def frame(t):
    x = t * SF + .001; i = min(int(x), NF - 1); fr = x - i; m0 = meta(i); m1 = meta(i + 1); nm = f'{i:05d}'
    if fr >= .5 and os.path.exists(f'{FR}/{nm}h.jpg'): nm += 'h'; m0 = json.load(open(f'{FR}/{nm}.json')); fr = 0      # dance shots are rendered at 30 fps
    k = m0['shot']; same = m1['shot'] == k and m0.get('cut') == m1.get('cut'); a, b = SH[k]; dt = t - a
    if _f[0] != nm: _f[:] = [nm, Image.open(f'{FR}/{nm}.jpg').convert('RGB')]
    px = np.asarray(_f[1]) * VG
    g = m0.get('sil', [0] * 5)
    if g[4] > .02:
        rr = np.random.default_rng(int(t * FO) * 7 + 1); x0, y0, x1, y1 = [int(v) for v in g[:4]]; pad = 90; x0, x1 = max(x0 - pad, 0), min(x1 + pad, W); y0, y1 = max(y0 - 40, 0), min(y1 + 40, H)
        if x1 - x0 > 20 and y1 - y0 > 20:
            px = px.copy(); R_ = px[y0:y1, x0:x1].copy(); s_ = int(10 + 34 * g[4]); R_[..., 0] = np.roll(R_[..., 0], s_, 1); R_[..., 2] = np.roll(R_[..., 2], -s_, 1); y = 0
            while y < R_.shape[0]:
                h = int(rr.uniform(8, 74)); q = rr.random()
                if q < .30 + .45 * g[4]: R_[y:y + h] = np.roll(R_[y:y + h], int(rr.normal(0, 95 * g[4])), 1)
                if q > .93: R_[y:y + min(h, 26)] = R_[y:y + min(h, 26)] * .25 + np.array((150, 245, 190)) * .75 * g[4] + R_[y:y + min(h, 26)] * .75 * (1 - g[4])
                y += h
            R_[::4] *= 1 - .30 * g[4]; f = np.clip(np.minimum(np.arange(x1 - x0) + 1, np.arange(x1 - x0)[::-1] + 1) / 50, 0, 1)[None, :, None]; px[y0:y1, x0:x1] = px[y0:y1, x0:x1] * (1 - f) + np.clip(R_, 0, 255) * f
    im = Image.fromarray(px.astype(np.uint8)); d = ImageDraw.Draw(im)
    lp = lambda p, q: [p[j] + (q[j] - p[j]) * fr if same and q else p[j] for j in range(3)]
    def arr(name, col, p, sc=1.0, phase=0):
        A = arrow(name, col); s = max(.95, min(1.55, 8.6 / max(p[2], 1))) * sc * back((dt - .12) / .35); bob = 24 * (1 - pulse(t)); h = A.height * s; y = p[1] - 14 - bob - h / 2; y = max(y, ymin + h / 2); paste(im, A, min(max(p[0], A.width * s / 2 + 8), W - A.width * s / 2 - 8), y, s)
    qk = k[:2] if k[:2] in Q else {'a1': 'q1', 'a2': 'q2', 'a3': 'q3'}.get(k[:2]) if k in ('a1', 'a2', 'a3') else None; isq = k[0] == 'q'; ymin = 130 if not qk else 690 if isq else 350
    if k in ('next2', 'plug'): ymin = 325
    if k in ('tease', 'tease2', 'tease3'): ymin = 445
    if 1:
        for j, (n, p) in enumerate(m0['heads'].items()):
            if p[2] > .3 and -60 < p[0] < W + 60 and (k not in ('strap',) or p[1] > 200) and (n != 'SIL' or k in ('intro', 'dale', 'strap', 'back', 'mummy')) and k != 'joints' and not (n == 'MAX' and k in ('a1', 'a2', 'a3')): arr(NAME[n], COL[n], lp(p, m1['heads'].get(n)), 1.0, j)
    if m0.get('label'): arr(m0['label'][0], (201, 138, 46), lp(m0['label'][1], (m1.get('label') or [0, None])[1]), 1.25)
    if qk:
        u = back(dt / .35); paste(im, qcard(qk, False), W / 2, 390 - (0 if k not in Q else (1 - u) * 500), 1 + .022 * pulse(t)) if isq else paste(im, banner(qk), W / 2, 235, back(dt / .28) * (1 + .03 * pulse(t)))
    if m0.get('lock'):
        order = m0['lock']; ans = Q[k[:2]][3]
        for n, tl in order.items():
            if dt > tl and n in m0['heads']:
                p = lp(m0['heads'][n], m1['heads'].get(n)); paste(im, chip(ans[n], None), p[0], p[1] + 465 * 6.6 / p[2] * 1.0, .72 * back((dt - tl) / .22), 5 * math.sin(t * 6 + p[0]))
        D = b - a; rem = D - dt; paste(im, clock(dt / D, max(1, math.ceil(rem / D * 3))), W - 178, 520, 1.12 + .06 * abs(math.sin(t * 9)), 3 * math.sin(t * 22))
    if k == 'next': 
        for j, (tx, c, x0, tm) in enumerate((('A: BREAKING WHEEL', GOLD, 300, .75), ('B: CATAPULT', (92, 205, 192), 540, 1.8))):
            if dt > tm: w = font(66).getlength(tx) + 70; A = Image.new('RGBA', (int(w), 124), (0,) * 4); q = ImageDraw.Draw(A); q.rounded_rectangle((0, 0, w - 1, 123), 28, fill=INK); q.rounded_rectangle((9, 9, w - 10, 114), 20, fill=c); text(q, (w / 2, 62), tx, 66, INK); paste(im, A, W / 2, 186 + j * 122, .9 * back((dt - tm) / .3), -2 + 4 * j)
    if k == 'next2':
        for j, tx in enumerate(('A: BREAKING WHEEL', 'B: CATAPULT')): w = font(50).getlength(tx) + 50; q = ImageDraw.Draw(im); y = 110 + j * 100; q.rounded_rectangle((W / 2 - w / 2, y, W / 2 + w / 2, y + 84), 22, fill=(GOLD, (92, 205, 192))[j], outline=INK, width=8); text(q, (W / 2, y + 42), tx, 50, INK)
    if k == 'plug' and dt > 2.95:
        tx = 'TOOL: ON MY PAGE'; w = font(66).getlength(tx) + 80; A = Image.new('RGBA', (int(w), 124), (0,) * 4); q = ImageDraw.Draw(A); q.rounded_rectangle((0, 0, w - 1, 123), 28, fill=INK); q.rounded_rectangle((9, 9, w - 10, 114), 20, fill=GOLD); text(q, (w / 2, 62), tx, 66, INK); paste(im, A, W / 2, 190, back((dt - 2.95) / .3) * (1 + .03 * pulse(t)), -2)
    for c0, c1, tx, who in CH:
        if c0 <= t < c1 + .10 and not any(c0 < o[0] <= t for o in CH): big = tx in BIGC; u = (t - c0) / .13; paste(im, cap(tx, who, big), W / 2 + (8 * math.sin(t * 90) if big else 0), 1640 if k in ('tie', 'turn', 'fact', 'joints', 'after') else 1550 if isq or k == 'scores' else 1405, .72 + .28 * back(u), 2 * math.sin(t * 40) if big else 0)
    if t < SH['tease3'][1] - .05:                      # hook: says what is going on before anybody can swipe
        for j, tx in enumerate(('IF HIS WHISTLE SOUNDS', 'FAR AWAY... RUN')): w = font(62).getlength(tx) + 60; y = 236 + j * 100; d.rounded_rectangle((W / 2 - w / 2, y, W / 2 + w / 2, y + 92), 20, fill=CREAM if j == 0 else GOLD, outline=INK, width=8); text(d, (W / 2, y + 46), tx, 62, INK)
    if os.environ.get('HOOK') and t < float(sys.argv[5]) + 5.5: text(d, (W / 2, 78), os.environ['HOOK'], 58, GOLD, 12)
    fl = max((1 - (t - c) / .10 for c in (SH['tease3'][1] - .02, SH['pops'][0] + POPT[-1]) if 0 <= t - c < .10), default=0)
    if fl > 0: im = Image.blend(im, Image.new('RGB', im.size, (255, 244, 214)), .55 * fl)
    return im
if __name__ == '__main__':
    if len(sys.argv) > 6 and sys.argv[5] == 'still':
        for s in sys.argv[6].split(','): frame(float(s)).save(f'{OUTF}_{float(s):06.2f}.jpg', quality=90)
        sys.exit()
    t0, t1 = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (0, TOTAL)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FO), '-i', '-', '-ss', str(t0), '-i', WAV, '-c:v', 'libx264', '-preset', 'fast', '-crf', '24', '-maxrate', '4M', '-bufsize', '8M', '-pix_fmt', 'yuv420p', '-af', 'volume=-2dB,aresample=176400,alimiter=limit=0.70:level=false:attack=2:release=60,aresample=44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUTF], stdin=subprocess.PIPE)
    for i in range(int(t0 * FO), int(t1 * FO)): p.stdin.write(frame(i / FO).tobytes())
    p.stdin.close(); p.wait(); print('wrote', OUTF)
