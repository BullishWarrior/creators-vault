"""Compose Episode 1: rendered frames + overlays (captions, cards, locks) + audio -> mp4.
python edit_episode.py <frames_dir> <audio.wav> <out.mp4> [t0 t1]
"""
import sys, os, math, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plan
FR, AUD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
T0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0; T1 = float(sys.argv[5]) if len(sys.argv) > 5 else plan.TOTAL
W, H = 1080, 1920; FO = plan.FPS_O
FONT = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
_f = {}
def F(sz):
    if sz not in _f: _f[sz] = ImageFont.truetype(FONT, sz)
    return _f[sz]
COL = {'BIGRON': (214, 40, 57), 'DALE': (242, 194, 48), 'PRIYA': (31, 159, 168), 'MAX': (155, 77, 202)}
YEL = (255, 214, 64); RED = (255, 52, 72); GRN = (70, 220, 120); WHT = (255, 255, 255)
KEYW = {'LOCKED', 'WRONG', 'MACHINE', 'FIRE', 'BULL', 'SAFE', 'FALSE', 'MYTH', 'STOCKS', 'SCREAMS', 'NOSTRILS', 'SPIKES', 'SHAME', 'FIRE!', 'MACHINE.', 'IN.', 'LOCKED.'}

def stroke_text(d, xy, text, font, fill, sw=10, anchor='mm'):
    d.text(xy, text, font=font, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0), anchor=anchor)

def pill(d, box, fill, outline=(0, 0, 0), ow=6, r=26):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=ow)

def lock_icon(d, cx, cy, s, closed=True, col=YEL, shake=0):
    cx += shake
    d.rounded_rectangle((cx - s, cy - s * .2, cx + s, cy + s * 1.1), radius=int(s * .22), fill=col, outline=(0, 0, 0), width=max(3, int(s * .1)))
    lift = 0 if closed else s * .55
    d.arc((cx - s * .6, cy - s * 1.25 - lift, cx + s * .6, cy + s * .25 - lift), 180, 360, fill=(230, 230, 235), width=max(5, int(s * .2)))
    d.line((cx - s * .6, cy - s * .5 - lift, cx - s * .6, cy - s * .15), fill=(230, 230, 235), width=max(5, int(s * .2)))
    if closed: d.line((cx + s * .6, cy - s * .5, cx + s * .6, cy - s * .15), fill=(230, 230, 235), width=max(5, int(s * .2)))
    d.ellipse((cx - s * .14, cy + s * .22, cx + s * .14, cy + s * .5), fill=(40, 30, 10))

def check(d, cx, cy, s, col=GRN):
    d.line((cx - s, cy, cx - s * .3, cy + s * .7, cx + s, cy - s * .8), fill=(0, 0, 0), width=int(s * .6) + 8, joint='curve')
    d.line((cx - s, cy, cx - s * .3, cy + s * .7, cx + s, cy - s * .8), fill=col, width=int(s * .6), joint='curve')
def cross(d, cx, cy, s, col=RED):
    for c, w in (((0, 0, 0), int(s * .6) + 8), (col, int(s * .6))):
        d.line((cx - s, cy - s, cx + s, cy + s), fill=c, width=w); d.line((cx - s, cy + s, cx + s, cy - s), fill=c, width=w)

def ease_out(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def pop(x): x = max(0, min(1, x)); return 1 + .25 * math.sin(x * math.pi) * (1 - x) if x < 1 else 1

def caption(d, T, shot):
    for (a, b, txt, who) in shot['caps_abs']:
        if a <= T < b:
            words = txt.split(); chunks = [words[i:i + 3] for i in range(0, len(words), 3)]
            k = min(len(chunks) - 1, int((T - a) / (b - a) * len(chunks))); ch = chunks[k]
            lt = (T - a) / (b - a) * len(chunks) - k; sz = int(78 * (1 + .12 * (1 - ease_out(lt * 5))))
            f = F(sz)
            while sum(d.textlength(w.upper() + ' ', font=f) for w in ch) > 900 and sz > 40: sz -= 4; f = F(sz)
            total = sum(d.textlength(w.upper() + ' ', font=f) for w in ch); x = W / 2 - total / 2
            for w in ch:
                key = w.upper().strip('.,!?') in KEYW
                stroke_text(d, (x, 1320), w.upper(), f, YEL if key else WHT, 11, 'lm'); x += d.textlength(w.upper() + ' ', font=f)
            return

def header(d, text, y=190, col=WHT, sz=34):
    stroke_text(d, (W / 2, y), '  '.join(text), F(sz), col, 6)

def chip(d, cx, cy, text, col, sz=44, tw=None, alpha=None):
    f = F(sz); w = d.textlength(text, font=f) + 70
    pill(d, (cx - w / 2, cy - sz * .9, cx + w / 2, cy + sz * .9), col + (255,), (0, 0, 0), 6, 24)
    stroke_text(d, (cx, cy), text, f, WHT, 6)

def wrapped(d, cx, y, text, sz, col=WHT, width=18, lead=1.1):
    lines = textwrap.wrap(text, width); f = F(sz)
    for i, ln in enumerate(lines): stroke_text(d, (cx, y + i * sz * lead), ln, f, col, 9)
    return y + len(lines) * sz * lead

def options(d, R, T_rel, reveal=None, picks_on=False, y0=640):
    for i, o in enumerate(R['opts']):
        y = y0 + i * 150; lab = 'ABC'[i] if len(R['opts']) == 3 else ('TF'[i])
        fill = (30, 22, 44, 235); out = (255, 255, 255)
        if reveal is not None:
            if i == R['correct']: fill = (30, 140, 80, 245); out = GRN
            else: fill = (40, 20, 30, 200); out = (120, 60, 70)
        pill(d, (110, y - 56, W - 110, y + 56), fill, out, 6, 30)
        d.ellipse((135, y - 40, 215, y + 40), fill=YEL if reveal is None else (255, 255, 255), outline=(0, 0, 0), width=5)
        stroke_text(d, (175, y), lab, F(48), (0, 0, 0), 0)
        stroke_text(d, (250, y), o, F(52), WHT, 7, 'lm')
        if picks_on:
            for j, n in enumerate(('BIGRON', 'DALE', 'PRIYA')):
                if R['picks'][n] == i: d.ellipse((W - 330 + j * 70 - 24, y - 24, W - 330 + j * 70 + 24, y + 24), fill=COL[n] + (255,), outline=(0, 0, 0), width=4)
        if reveal is not None:
            (check if i == R['correct'] else cross)(d, W - 160, y, 26)

def render_overlay(T, shot, ov_cache={}):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    t = T - shot['t0']; k = shot['kind']; R = shot.get('R'); dur = shot['dur']
    d.text((60, 120), 'LOCKED IN', font=F(30), fill=(255, 255, 255, 200), stroke_width=4, stroke_fill=(0, 0, 0, 220), anchor='lm')
    if k == 'cold':
        a = ease_out((t - .4) / .3)
        if a > 0:
            stroke_text(d, (W / 2, 290), 'TONIGHT, SOMEONE', F(88), WHT, 12); stroke_text(d, (W / 2, 385), 'GETS', F(88), WHT, 12)
            s = pop((t - 1.0) / .4) if t > 1.0 else 0
            if s: stroke_text(d, (W / 2, 520), 'LOCKED IN', F(int(170 * s)), RED, 16)
    elif k == 'logo':
        s = pop(t / .5); stroke_text(d, (W / 2, 330), 'LOCKED', F(int(230 * s)), WHT, 20); stroke_text(d, (W / 2, 530), 'IN', F(int(230 * s)), RED, 20)
        if t > 1.0: stroke_text(d, (W / 2, 700), 'THE GAME SHOW WHERE WRONG ANSWERS', F(34), YEL, 6); stroke_text(d, (W / 2, 746), 'HAVE CONSEQUENCES', F(34), YEL, 6)
    elif k == 'max_med':
        if t < 2.4: chip(d, 300, 1180, 'MAX  ·  HOST', COL['MAX'], 40)
    elif k == 'meet':
        idx = min(2, int(t // 2)); n = ('BIGRON', 'DALE', 'PRIYA')[idx]; lt = t - idx * 2
        s = ease_out(lt / .25); chip(d, W / 2, 1160, plan.NAMES[n], COL[n], int(56 * (.8 + .2 * s)))
        stroke_text(d, (W / 2, 1230), f'CONTESTANT {idx + 1}', F(28), (255, 255, 255), 5)
    elif k == 'device':
        header(d, f'ROUND {R["n"]} OF 3', 250, YEL, 40)
        s = pop(t / .45); stroke_text(d, (W / 2, 420), R['title'], F(int(118 * s)), WHT, 14)
        if t > .5: stroke_text(d, (W / 2, 520), 'WRONG ANSWER = YOU GO IN', F(34), RED, 6)
    elif k == 'question':
        header(d, f'ROUND {R["n"]}  ·  {R["title"]}', 190, YEL, 34)
        s = ease_out(t / .3); pill(d, (70, 250, W - 70, 560), (20, 14, 34, 235), (255, 255, 255), 6, 34)
        wrapped(d, W / 2, 330, R['q'], 52, WHT, 24, 1.15) if s > 0 else None
        for i, o in enumerate(R['opts']):
            pass
        if t > .8: options(d, R, t, None, False, 690)
        # timer bar
        frac = max(0, 1 - max(0, t - 1.0) / 3.0); pill(d, (110, 1010, W - 110, 1050), (30, 30, 40, 220), (0, 0, 0), 4, 20)
        if frac > 0: pill(d, (110, 1010, 110 + (W - 220) * frac, 1050), (255, 200, 40, 255) if frac > .35 else (255, 52, 72, 255), (0, 0, 0), 4, 20)
    elif k == 'lockin':
        idx = min(2, int(t // 1.1)); n = ('BIGRON', 'DALE', 'PRIYA')[idx]; lt = t - idx * 1.1
        header(d, f'ROUND {R["n"]}  ·  LOCK YOUR ANSWER', 190, YEL, 34)
        pick = R['picks'][n]; lab = ('ABC' if len(R['opts']) == 3 else 'TF')[pick]
        s = ease_out((lt - .45) / .2); shake = 8 * math.sin(lt * 60) * max(0, .3 - (lt - .5)) / .3 if lt > .5 else 0
        chip(d, W / 2, 1100, plan.NAMES[n], COL[n], 52)
        if lt > .5:
            pill(d, (W / 2 - 330, 1170, W / 2 + 330, 1290), (20, 14, 34, 240), (255, 255, 255), 6, 30)
            stroke_text(d, (W / 2 - 110, 1230), f'{lab}  ·  {R["opts"][pick]}', F(48), WHT, 7)
            lock_icon(d, W / 2 + 255, 1225, 44, True, YEL, shake)
        else: lock_icon(d, W / 2, 1230, 52, False, (200, 200, 210))
    elif k == 'answer':
        if t < 1.2:
            header(d, f'ROUND {R["n"]}  ·  LOCKED IN', 190, YEL, 34); options(d, R, t, None, True, 470)
            stroke_text(d, (W / 2, 330), 'THE ANSWER IS...', F(58), WHT, 9)
        else:
            lo = R['loser']
            n_cu = lo; win = R['picks'][n_cu] == R['correct']
            s = pop((t - 1.2) / .4)
            options(d, R, t, True, True, 470)
            col = GRN if win else RED; txt = 'SAFE' if win else f'GOES IN THE {R["title"].replace("THE ", "")}'
            chip(d, W / 2, 1100, plan.NAMES[n_cu], COL[n_cu], 52)
            if t > 1.6: chip(d, W / 2, 1210, txt, col, int(42 * s) if t < 1.9 else 42)
    elif k == 'punish':
        lo = R['loser']
        header(d, 'HISTORICAL DRAMATIZATION', 190, (255, 255, 255), 28)
        if t < 1.8:
            s = pop(t / .4); chip(d, W / 2, 340, f'{plan.NAMES[lo]} GOES IN', RED, int(58 * s))
        elif 3.4 <= t < 5.6 and R['dev'] != 'STOCKS':
            flash = .18 + .1 * math.sin(t * 25); d.rectangle((0, 0, W, H), fill=(255, 30, 20, int(255 * flash * .6)))
        if t >= 5.3: chip(d, W / 2, 1160, R['fact_card'], (40, 30, 60), 30)
    elif k == 'outro':
        if t < 3: pass
        else:
            s = ease_out((t - 3.3) / .3)
            if s > 0:
                pill(d, (80, 520, W - 80, 840), (20, 12, 30, 235), (255, 255, 255), 6, 40)
                stroke_text(d, (W / 2, 600), 'NEXT EPISODE', F(48), YEL, 8); stroke_text(d, (W / 2, 700), 'NEW MACHINES.', F(70), WHT, 10); stroke_text(d, (W / 2, 780), 'NEW VICTIMS.', F(70), RED, 10)
    caption(d, T, shot)
    return im

def vignette():
    v = Image.new('L', (W, H), 0); d = ImageDraw.Draw(v)
    for i in range(0, 380, 4): d.rectangle((i, i, W - i, H - i), outline=int(150 * (1 - i / 380) ** 2), width=4)
    a = Image.new('RGBA', (W, H), (0, 0, 0, 0)); a.putalpha(v); return a
VIG = vignette()

def source(gf, zoom=1.0):
    fn = os.path.join(FR, f'f{gf:05d}.png')
    if not os.path.exists(fn): return Image.new('RGB', (W, H), (10, 8, 14))
    im = Image.open(fn).convert('RGB'); w, h = im.size
    if zoom > 1.0:
        cw, ch = w / zoom, h / zoom; im = im.crop(((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2))
    return im.resize((W, H), Image.LANCZOS)

# map output frame -> (shot, local) ----------------------------------------
starts = []; g = 0
for s in plan.SHOTS: starts.append(g); g += s['frames']

ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FO), '-i', '-', '-ss', str(T0), '-i', AUD,
                       '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], stdin=subprocess.PIPE)
nfo = int((T1 - T0) * FO); cache = {}
for i in range(nfo):
    T = T0 + i / FO
    si = max(j for j, s in enumerate(plan.SHOTS) if s['t0'] <= T + 1e-6)
    s = plan.SHOTS[si]; t = T - s['t0']; lf = min(s['frames'] - 1, int(t * plan.FPS_R)); gf = starts[si] + lf
    zoom = 1.0 + .06 * (t / s['dur']) if s['kind'] not in ('cold',) else 1.0 + .1 * (t / s['dur'])
    key = (gf, round(zoom, 3))
    src = source(gf, zoom)
    src = Image.alpha_composite(src.convert('RGBA'), VIG)
    ov = render_overlay(T, s)
    out = Image.alpha_composite(src, ov).convert('RGB')
    fade = min(1, T / .4, (plan.TOTAL - T) / .6)
    if fade < 1: out = Image.eval(out, lambda p: int(p * max(0, fade)))
    ff.stdin.write(out.tobytes())
ff.stdin.close(); ff.wait(); print('done', OUT)
