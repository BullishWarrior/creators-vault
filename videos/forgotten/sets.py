"""Sets for the "everyone forgot you" video: town, market, cafe, theatre, house.
Shares the modelling helpers and the light baker with ../frozen-time/sets.py.   python sets.py <name> [samples] [size]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, '..', 'frozen-time', 'sets.py')).read()
CUT = SRC.index("\n{'bus': bus")
exec(compile(SRC[:CUT], 'helpers', 'exec'), globals())
HP = math.pi / 2
_light = light
def room_light(ox, kind, x, y, z, e, c, size, tgt):  # light() ignores place(), so shift it by hand
    _light(kind, x + ox, y, z, e, c, size, (tgt[0] + ox, tgt[1], tgt[2]))
R = random.Random(11); base_pendant = pendant

def disc(x, y, z, r, d, c, n=28, emit=False): cyl(x, y, z, r, r, d, c, n, (HP, 0, 0), emit)
def rod(x0, y0, z0, x1, y1, z1, r, c, n=8):
    a, b = Vector((x0, y0, z0)), Vector((x1, y1, z1)); v = b - a; L = v.length
    m = Matrix.Translation((a + b) / 2) @ Vector((0, 1, 0)).rotation_difference(v).to_matrix().to_4x4() @ Matrix.Rotation(-HP, 4, 'X')
    t = bmesh.new(); bmesh.ops.create_cone(t, cap_ends=True, segments=n, radius1=r, radius2=r, depth=L); add(t, m, c)
def wall(x0, x1, H, z, c, step=1.5, cap=None, y0=0):
    n = max(1, round((x1 - x0) / step)); w = (x1 - x0) / n
    for i in range(n): box(x0 + w * (i + .5), y0 + H / 2, z - .1, w - .006, H, .2, c, 0)
def tiles(x0, x1, z0, z1, s, cols, gap):
    box((x0 + x1) / 2, -.06, (z0 + z1) / 2, x1 - x0, .1, z1 - z0, gap, 0)
    for i in range(round((x1 - x0) / s)):
        for j in range(round((z1 - z0) / s)): box(x0 + (i + .5) * s, -.006, z0 + (j + .5) * s, s - .014, .02, s - .014, cols[(i + j) % len(cols)], 0)
def metro(x0, x1, y0, y1, z, cols, w=.2, h=.1):
    j = 0; y = y0
    while y < y1 - .01:
        x = x0 - (w / 2 if j % 2 else 0)
        while x < x1 - .01:
            a, b = max(x, x0), min(x + w, x1)
            if b - a > .02: box((a + b) / 2, y + h / 2, z, b - a - .012, h - .012, .02, R.choice(cols), .003)
            x += w
        y += h; j += 1

# ---------------------------------------------------------------- town
def sash(x, y, w, h, wall_c, trim='#ece6d2', lit=False, curtain=None, box_=False):
    box(x, y, -.1, w, h, .04, '#ffd48a' if lit else '#33485a', 0, emit=lit)
    if curtain:
        for s in (-1, 1): box(x + s * w * .36, y, -.07, w * .24, h, .02, curtain, 0)
    if not lit:
        for k in (-.12, .1): box(x + k * w, y + .1 * h, -.055, .06, h * .62, .006, '#7f9bad', 0, (0, 0, -.5))
    for s in (-1, 1): box(x + s * w / 2, y, -.02, .07, h + .08, .12, trim, .01)
    for yy in (-.5, 0, .5): box(x, y + yy * h, -.02 + (.03 if yy == 0 else 0), w, .065, .1, trim, .01)
    box(x, y, -.03, .035, h, .05, trim, 0)
    box(x, y + h / 2 + .13, .03, w + .3, .17, .12, tint(trim, .92), .015); box(x, y + h / 2 + .13, .06, .14, .22, .13, trim, .015)
    box(x, y - h / 2 - .09, .08, w + .28, .09, .26, trim, .015)
    if box_:
        box(x, y - h / 2 + .03, .2, w + .06, .16, .2, '#7a4a2a', .01)
        for i in range(7): blob(x - w / 2 + .06 + i * w / 6.6, y - h / 2 + .17, .2 + .03 * (i % 2), .085, ['#e8486a', '#ffd24a', '#3f8f5a', '#f2f0e6'][i % 4], 1, 1)

def terrace(cx, w, floors, c, shop=None, roof='gable', lights=(), kerb=True):
    """one building; front face at local z=0 looking toward +z"""
    g = 3.3 if shop else 3.0; H = g + (floors - 1) * 2.7 + .35; trim = '#ece6d2'
    box(cx, H / 2, -2.2, w, H, 4, c, .01)
    for i in range(int(w * H * .9)):  # loose bricks catch the light
        box(cx + R.uniform(-w / 2 + .15, w / 2 - .15), R.uniform(g, H - .2), .004, .26, .1, .03, tint(c, R.choice([.86, .92, 1.1, 1.18])), 0)
    for s in (-1, 1):
        for j in range(int(H / .42)): box(cx + s * (w / 2 - (.12 if j % 2 else .17)), .2 + j * .42, .012, .24 if j % 2 else .34, .38, .04, tint(c, 1.16), .008)
    box(cx, H - .12, .12, w + .1, .14, .34, trim, .015); box(cx, H + .02, .16, w + .16, .1, .44, tint(trim, .9), .015)
    for i in range(int(w / .3)): box(cx - w / 2 + .18 + i * (w - .2) / max(1, int(w / .3)), H - .26, .09, .1, .14, .16, trim, .006)
    n = max(2, round(w / 1.55))
    for f in range(1, floors):
        for i in range(n):
            q = f * 10 + i; sash(cx + (i - (n - 1) / 2) * w / n, g + .15 + (f - 1) * 2.7 + 1.3, .92, 1.55 if f < 3 else 1.25, c, trim, q in lights, R.choice([None, '#d9c9a8', '#b8564a', '#6f93a8']), f == 1 and i % 2 == 0)
        box(cx, g + .15 + (f - 1) * 2.7, .03, w, .1, .1, tint(c, 1.2), .01)
    rod(cx + w / 2 - .12, .1, .1, cx + w / 2 - .12, H - .1, .1, .05, '#20303c')
    if roof == 'gable':
        for s, a in ((1, .62), (-1, -.62)): box(cx, H + .72, -1.9 + s * 1.05, w, .12, 2.55, '#4a5868', .01, (a, 0, 0))
        for j in range(7):
            for i in range(int(w / .4)): box(cx - w / 2 + .22 + i * .4, H + .12 + j * .19, .22 - j * .29, .37, .03, .33, R.choice(['#53626f', '#46545f', '#5d6d7b']), 0, (.62, 0, 0))
        for q in (-1, 1):
            box(cx + q * w * .36, H + 1.75, -1.9, .62, 1.1, .5, tint(c, .85), .02); box(cx + q * w * .36, H + 2.3, -1.9, .72, .1, .6, trim, .01)
            for k in (-.16, .16): cyl(cx + q * w * .36 + k, H + 2.5, -1.9, .09, .07, .34, '#b8603a', 12)
    else:
        box(cx, H + .3, -.05, w, .5, .22, c, .02); box(cx, H + .58, -.03, w + .1, .09, .34, trim, .01); cyl(cx - w * .2, H + 1.0, -2.2, .55, .55, 1.3, '#8a5a34', 18); cyl(cx - w * .2, H + 1.85, -2.2, .62, .02, .5, '#5b3a22', 18)
    if shop:
        k, sign, aw = shop
        box(cx, 1.5, .02, w - .1, 3.0, .1, '#121b27', 0); box(cx, .3, .12, w - .1, .6, .2, k, .015)
        for i in range(4): box(cx - w * .36 + i * w * .24, .3, .23, w * .19, .36, .03, tint(k, 1.25), .01)
        dx = cx + w * .3; gw = w * .6 - .3; gx = cx - w * .17
        box(gx, 1.55, .08, gw, 1.75, .04, '#ffdca0', 0, emit=True)
        for i in range(6):  # stock in the window
            box(gx - gw / 2 + .22 + i * (gw - .3) / 5.4, .86 + .1 * (i % 3), .12, .24, .34 + .2 * (i % 3), .03, ['#d9562f', '#1f7f8f', '#e2a93a', '#7763a8', '#2b815a', '#c23f2f'][i], .004, emit=True)
        box(gx, 1.62, .11, gw, .05, .03, '#a5764a', 0); [box(gx - gw * .36 + i * gw * .18, 1.76, .115, .15, .22, .02, ['#1f7f8f', '#e2a93a', '#c23f2f', '#2b815a', '#7763a8'][i], 0, emit=True) for i in range(5)]
        for i in range(4): box(gx - gw / 2 + i * gw / 3, 1.55, .15, .07, 1.85, .08, k, .01)
        box(gx, 2.42, .15, gw, .07, .08, k, .01)
        box(dx, 1.22, .08, .98, 2.4, .06, '#8a5230', .01); box(dx, 1.5, .115, .7, 1.45, .03, '#ffe2ae', 0, emit=True); box(dx, 1.5, .135, .05, 1.45, .02, '#8a5230', 0); box(dx, .5, .12, .7, .4, .02, '#a5683a', .01)
        for s in (-1, 1): box(dx + s * .53, 1.25, .12, .1, 2.5, .2, k, .012)
        cyl(dx - .41, 1.1, .16, .025, .025, .4, '#e3b260', 8); box(dx, .04, .3, 1.2, .1, .5, '#b9b3a2', .015)
        for s in (-1, 1): box(cx + s * (w / 2 - .12), 1.55, .16, .22, 3.1, .26, tint(k, .9), .015); box(cx + s * (w / 2 - .12), 3.0, .26, .3, .34, .3, trim, .02)
        box(cx, 2.84, .24, w - .36, .5, .16, sign, .015); box(cx, 3.14, .3, w - .1, .1, .34, trim, .015)
        if aw:
            m = max(6, round(w / .42))
            for i in range(m): box(cx - w * .46 + (i + .5) * w * .92 / m, 2.36, .86, w * .92 / m, .035, 1.4, aw if i % 2 else '#f4efe0', 0, (.36, 0, 0)); box(cx - w * .46 + (i + .5) * w * .92 / m, 2.02, 1.51, w * .92 / m, .24, .03, aw if i % 2 else '#f4efe0', .004)
    else:
        dx = cx - w * .28; dc = R.choice(['#1f6e7c', '#b8322c', '#e0a030', '#274b7a'])
        box(dx, 1.35, .02, 1.15, 2.7, .08, trim, .02); box(dx, 1.22, .06, .92, 2.2, .06, dc, .012)
        for s in (-1, 1):
            for yy, hh in ((.62, .6), (1.5, .8)): box(dx + s * .2, yy, .1, .28, hh, .03, tint(dc, 1.2), .012)
        box(dx, 2.47, .08, .86, .26, .04, '#ffe2ae', 0, emit=True); disc(dx + .3, 1.15, .14, .045, .06, '#e3b260', 12); box(dx, 1.05, .12, .22, .05, .02, '#e3b260', .004)
        box(dx, 2.86, .22, 1.5, .14, .56, trim, .02); [box(dx, .1 + j * -.0 + (.0 if j else .1), .35 + j * .34, 1.3, .2 if j else .4, .36, '#c4bdac', .015) for j in (0, 1)]
        for i in range(n - 1 if n > 2 else 1): sash(cx + w * .2 + (i - (n - 2) / 2) * 1.35 * (n > 2), 1.75, 1.1, 1.6, c, trim, True if i == 0 else False, '#d9c9a8')
        for i in range(int(w * .55 / .14)): rod(cx - w * .02 + i * .14, .1, 1.25, cx - w * .02 + i * .14, .92, 1.25, .014, '#141d28', 6)
        box(cx + w * .24, .86, 1.25, w * .54, .04, .05, '#141d28', .005); box(cx + w * .24, .08, 1.25, w * .54, .16, .2, '#b9b3a2', .01)
        for i in range(5): blob(cx + i * w * .1, .34, .8 + .1 * (i % 2), .27, ['#3f7d5c', '#4c8f69', '#356e52'][i % 3], 1, 2)

def car(x, z, c, d=1):
    place(x, 0, z, 0 if d > 0 else math.pi)
    box(0, .62, 0, 4.0, .56, 1.7, c, .14); box(-.15, 1.12, 0, 2.2, .62, 1.5, c, .16)
    box(-.15, 1.14, 0, 1.9, .42, 1.56, '#1b2a3a', .03); box(-.15, 1.14, 0, .1, .5, 1.58, c, .01); box(-.15, 1.13, 0, 2.26, .4, 1.3, '#24374a', .03)
    for q in (-1, 1): box(-.15 + q * .5, 1.18, .785, .08, .34, .006, '#6d8799', 0, (0, 0, -.5))
    for a in (-1.2, 1.25):
        for s in (-1, 1): cyl(a, .33, s * .74, .34, .34, .24, '#10151d', 24, (HP, 0, 0)); cyl(a, .33, s * .87, .2, .2, .03, '#c4ccd2', 18, (HP, 0, 0)); cyl(a, .33, s * .89, .06, .06, .02, '#5a6670', 10, (HP, 0, 0))
    box(0, .4, 0, 4.1, .14, 1.74, '#222c36', .03); box(0, .72, .86, 3.4, .03, .01, tint(c, 1.25), 0)
    for s in (-1, 1): box(2.0, .68, s * .56, .04, .18, .34, '#fff2c8', .01, emit=True); box(-2.0, .68, s * .56, .04, .18, .3, '#ff5a4a', .01, emit=True); box(.05, .8, s * .87, .2, .035, .03, '#d8dde0', .005)
    box(2.03, .45, 0, .02, .13, .5, '#f6f4e6', 0); place()

def lamp(x, z, d):
    cyl(x, .25, z, .17, .11, .5, '#17242f', 14); cyl(x, 2.0, z, .055, .045, 3.4, '#17242f', 12); cyl(x, 1.2, z, .08, .08, .06, '#c9a052', 12)
    rod(x, 3.5, z, x, 3.75, z + d * .5, .03, '#17242f'); cyl(x, 3.72, z + d * .55, .24, .1, .16, '#17242f', 16); cyl(x, 3.6, z + d * .55, .17, .2, .1, '#fff0c0', 16, emit=True)

def tree(x, z, k=1):
    box(x, .13, z, .95, .05, .95, '#5a4632', .01); cyl(x, 1.1 * k, z, .13 * k, .08 * k, 2.2 * k, '#6a4a30', 10)
    for i in range(3): rod(x, 1.7 * k, z, x + math.cos(i * 2.1) * .6 * k, 2.5 * k, z + math.sin(i * 2.1) * .5 * k, .04, '#6a4a30')
    for i in range(16): a = i * 2.4; r = .28 + .42 * (i % 3) / 2; blob(x + math.cos(a) * r * k, (2.35 + (i % 5) * .3) * k, z + math.sin(a) * r * k, (.52 - .03 * (i % 4)) * k, ['#4c9a63', '#5cad70', '#3d8455', '#73bd78'][i % 4], .92, 2)

def town():
    box(0, -.06, 0, 76, .1, 9.4, '#46525f', 0)
    for i in range(90): box(R.uniform(-30, 30), -.004, R.uniform(-4, 4), R.uniform(.05, .3), .006, R.uniform(.03, .12), R.choice(['#3d4854', '#525f6c']), 0, (0, R.random() * 3, 0))
    for s in (-1, 1):
        box(0, .05, s * 4.75, 76, .22, .22, '#b9b8ae', .02); box(0, .04, s * 7.4, 76, .2, 5.1, '#8f8d85', 0)
        for i in range(84):
            for j in range(4):
                if abs(i * .9 - 37.4) < 30: box(-37.4 + i * .9, .145, s * (5.45 + j * 1.2), .885, .02, 1.185, R.choice(['#b3b0a5', '#aba89c', '#bcb9ae', '#a5a297']), 0)
        for q in (0, .16): box(0, -.004, s * (4.36 - q), 76, .012, .07, '#e8c23a', 0)
    for x in range(-34, 35, 3):
        if not 2 < x < 9: box(x, -.003, 0, 1.6, .012, .1, '#ece9dc', 0)
    for i in range(9): box(5.4, -.002, -3.9 + i * .98, 3.0, .014, .52, '#f0ede2', 0)
    for s in (-1, 1):
        for k in range(5): cyl(3.5, .25 + k * .5, s * 5.0, .055, .055, .5, '#f4f2ea' if k % 2 else '#1a2028', 12)
        cyl(3.5, 2.85, s * 5.0, .2, .2, .38, '#ffb43a', 20, emit=True)
    cyl(-6.5, -.002, 1.2, .38, .38, .02, '#2f3943', 28); cyl(-6.5, .003, 1.2, .3, .3, .02, '#3f4b57', 28)
    # north side: the one we look at
    teal, red, sand, blue = '#2c6b74', '#b4543e', '#cba36f', '#56738c'
    row = [(5.2, 3, red, None, 'gable', (11,)), (4.6, 3, sand, None, 'gable', (20,)), (5.6, 4, blue, ('#17455a', '#0f3a4d', '#e2a93a'), 'flat', (12, 21)), (5.0, 3, '#a8483a', None, 'gable', (10,)),
           (6.4, 3, '#c9784f', ('#1f6b4d', '#17573e', '#2f9466'), 'flat', (11, 13)), (4.4, 3, '#8c9a86', None, 'gable', (21,)), (5.6, 4, red, ('#8c2f3f', '#6f2030', '#d9562f'), 'flat', (10, 22)), (4.8, 3, sand, None, 'gable', (11,)), (5.2, 3, blue, None, 'gable', (20,)), (5.4, 4, '#a8483a', ('#274b7a', '#1d3a60', '#56a0c8'), 'flat', ())]
    x = -29.5
    for w, f, c, shop, roof, li in row: place(0, .14, -9.9); terrace(x + w / 2, w, f, c, shop, roof, li); x += w + .05
    x = -27
    for w, f, c, shop, roof, li in row[::-1]: place(-0, .14, 9.9, math.pi); terrace(x + w / 2, w, f, tint(c, .97), shop, roof, li); x += w + .05
    place()
    for ex in (-36, 36):  # street ends
        place(ex, 0, 0, HP if ex < 0 else -HP); terrace(-3.2, 6, 4, '#8c7a72', None, 'gable', (11, 20)); terrace(3.2, 6, 3, '#6f8590', None, 'flat', (12,)); place()
    for lx in (-19, -9.5, .8, 11.5, 21): lamp(lx, -5.4, 1); lamp(lx + 3, 5.4, -1)
    for tx in (-14.4, -3.6, 9.6, 17.5): tree(tx, -6.3, 1.0 + .1 * (tx % 2)); tree(tx + 3, 6.6, 1.05)
    car(-16.2, -3.35, '#d8a32f'); car(13.6, -3.35, '#2f86a8'); car(-3.5, 3.4, '#b8423a', -1); car(19.5, 3.4, '#6f7f5a', -1)
    # post box, bench, bins, planters, cafe board
    cyl(-6.6, .75, -5.7, .27, .27, 1.2, '#d8322c', 22); cyl(-6.6, 1.4, -5.7, .31, .2, .16, '#d8322c', 22); cyl(-6.6, .22, -5.7, .3, .3, .16, '#141a22', 22); box(-6.6, 1.15, -5.42, .3, .05, .02, '#141a22', 0); box(-6.6, .9, -5.425, .2, .24, .01, '#f4efe0', 0)
    for bx in (-11.6, 14.9):
        for j in range(4): box(bx, .62, -6.35 + j * .13, 1.7, .05, .11, '#a5683a', .01)
        for j in range(3): box(bx, .82 + j * .15, -6.45 - j * .03, 1.7, .11, .05, '#a5683a', .01)
        for s in (-1, 1): box(bx + s * .7, .4, -6.2, .07, .5, .5, '#17242f', .01)
    for bx in (-1.5, 8.0, -17.6): cyl(bx, .55, -5.6, .24, .27, .84, '#23483c', 18); cyl(bx, 1.02, -5.6, .29, .24, .14, '#1a372e', 18); cyl(bx, .98, -5.6, .285, .285, .03, '#e3b260', 18)
    for px in (-13.4, 0.2, 6.6): box(px, .42, -8.9, .9, .5, .42, '#6b4a30', .02); [blob(px - .3 + i * .15, .78, -8.9 + .06 * (i % 2), .15, ['#4c9a63', '#e8486a', '#5cad70', '#ffd24a', '#4c9a63'][i], 1, 1) for i in range(5)]
    world('#bfdcf2', 1.75); light('SUN', 11, 20, 13, 4.2, (1, .88, .68), .025, (0, 0, -4))

# ---------------------------------------------------------------- market
def market():
    H, B = 3.5, -4.6
    tiles(-7, 7, B, 6.4, .7, ['#e3e5dc', '#d3d9d4'], '#9aa5a4')
    wall(-7, 7, H, B, '#e8dcc0')
    for s in (-1, 1): place(s * 7, 0, .9, -s * HP); wall(-5.6, 5.6, H, 0, '#dccfb2'); box(0, 3.1, .02, 11.2, .36, .05, '#1f6b4d', .01); box(0, .08, .02, 11.2, .16, .04, '#4a5a58', 0); place()
    box(0, H + .1, .9, 14, .2, 11.2, '#e9e8e0', 0)
    for i in range(12):  # suspended ceiling grid
        box(-6.4 + i * 1.17, H - .01, .9, .035, .03, 11, '#bcbfba', 0)
    for j in range(9): box(0, H - .01, B + .6 + j * 1.2, 14, .03, .035, '#bcbfba', 0)
    for x in (-4.1, .58, 4.1):
        for z in (-2.6, 1.0): box(x, H - .03, z, 1.12, .04, 1.14, '#f9fffc', 0, emit=True)
    box(0, 3.1, B + .03, 14, .36, .05, '#1f6b4d', .01); box(0, 2.89, B + .04, 14, .06, .05, '#e2a93a', 0)
    # glass-door fridges along the back wall
    for i in range(6):
        x = -6.1 + i * 1.02
        box(x, 1.35, B + .1, 1.0, 2.5, .1, '#dff4fb', 0, emit=True)
        for s in (-1, 1): box(x + s * .5, 1.4, B + .42, .05, 2.6, .74, '#27323c', .008)
        for l in range(5):
            y = .3 + l * .46; box(x, y, B + .42, .94, .025, .6, '#c6d2d6', 0)
            for q in range(6):
                k = (i + l) % 4; c = ['#e5402f', '#3aa55a', '#f0b02e', '#3a8fd0', '#8a5ac0', '#f07a2e'][(i * 2 + l + q // 3) % 6]; xx = x - .39 + q * .156
                for zz in (.56, .36):
                    if k == 0: bottle(xx, y + .01, B + zz, .92)
                    elif k == 1: cyl(xx, y + .12, B + zz, .058, .058, .22, c, 12); cyl(xx, y + .235, B + zz, .05, .05, .01, '#d5dde0', 12)
                    elif k == 2: box(xx, y + .15, B + zz, .125, .28, .12, c, .01); box(xx, y + .2, B + zz + .062, .09, .1, .004, '#fbf6e6', 0)
                    else: cyl(xx, y + .14, B + zz, .055, .055, .26, c, 10); cyl(xx, y + .31, B + zz, .03, .022, .1, '#f4f0e2', 10)
        box(x, 2.68, B + .5, 1.02, .16, .82, '#27323c', .01); box(x, .1, B + .5, 1.02, .2, .82, '#27323c', .01); box(x + .4, 1.4, B + .82, .03, .7, .05, '#dfe6e8', .006); box(x, .24, B + .8, .94, .04, .03, '#5b6b75', 0); box(x, 2.56, B + .8, .94, .04, .03, '#5b6b75', 0)
    # snacks wall on the left, gondolas on the floor
    def gondola(x, z, ry, L=4, T=1.55, W=2.3, seed=1, two=True):
        r = random.Random(seed); place(x, 0, z, ry); box(0, T / 2, 0 if two else -.2, W, T, .05, '#e7e9e2', 0); box(0, .08, 0 if two else .05, W, .16, .8 if two else .5, '#5a6a68', .01)
        for a in (-1, 1): box(a * W / 2, T / 2 + .02, 0 if two else 0, .05, T + .04, .78 if two else .46, '#f1f2ec', .01)
        for d in ((1, -1) if two else (1,)):
            for l in range(L):
                y = .18 + l * (T - .12) / L; hh = (T - .12) / L - .09; z0 = d * .2 if two else .03
                box(0, y, z0, W - .04, .03, .36, '#f4f4ee', .004); box(0, y + .005, z0 + d * .185, W - .04, .055, .012, '#ffd23a', 0)
                n = int(W / .185); 
                for t in range(4): box(-W * .38 + t * W * .25, y + .005, z0 + d * .193, .11, .045, .004, '#ffffff', 0)
                for q in range(n):
                    if r.random() < .05: continue
                    k = (l * 2 + q // 4 + seed) % 5; c = ['#e5402f', '#3aa55a', '#f0b02e', '#3a8fd0', '#8a5ac0', '#f07a2e', '#e85a8a'][(q // 2 + l * 3 + seed) % 7]; xx = -W / 2 + .13 + q * (W - .2) / n; h = hh * r.uniform(.72, .95)
                    if k == 0: cyl(xx, y + .02 + .11, z0 + d * .08, .07, .07, .2, c, 12); cyl(xx, y + .13, z0 + d * .08, .072, .072, .08, '#f6efdc', 12)
                    elif k == 1: box(xx, y + .02 + h / 2, z0 + d * .08, .14, h, .1, c, .02, (0, r.uniform(-.1, .1), 0)); box(xx, y + .03 + h * .6, z0 + d * .135, .09, h * .3, .004, '#fdf8ea', 0)
                    elif k == 2: box(xx, y + .02 + h / 2, z0 + d * .06, .155, h, .15, c, .006); disc(xx, y + .02 + h * .55, z0 + d * .137, .045, .004, '#fdf8ea', 14)
                    elif k == 3: cyl(xx, y + .02 + h * .42, z0 + d * .08, .055, .055, h * .84, c, 12); cyl(xx, y + .02 + h * .9, z0 + d * .08, .04, .04, .04, '#2a2a30', 10)
                    else: blob(xx, y + .09, z0 + d * .06, .075, c, 1, 1); blob(xx + .03, y + .09, z0 + d * .14, .07, tint(c, 1.1), 1, 1)
        place()
    gondola(-1.75, -1.55, 0, 4, 1.45, 2.4, 2); gondola(-4.4, -1.55, 0, 4, 1.45, 2.4, 5); gondola(-6.72, -1.2, HP, 5, 2.2, 2.4, 3, False); gondola(-6.72, 1.35, HP, 5, 2.2, 2.4, 9, False)
    # counter and the wall behind it, right-hand side
    box(3.9, .52, -1.5, 3.2, 1.0, .75, '#1f6b4d', .02); box(3.9, 1.06, -1.5, 3.36, .07, .9, '#b9793f', .02); box(3.9, .08, -1.1, 3.2, .16, .03, '#12281f', 0)
    for i in range(5): box(2.62 + i * .64, .56, -1.11, .54, .7, .03, '#2b8a64', .012)
    box(5.35, .52, -2.7, .5, 1.0, 1.7, '#1f6b4d', .02); box(5.35, 1.06, -2.7, .6, .07, 1.8, '#b9793f', .02)
    box(4.55, 1.2, -1.55, .5, .2, .46, '#2a333d', .03); box(4.55, 1.48, -1.65, .46, .36, .07, '#2a333d', .02, (-.2, 0, 0)); box(4.55, 1.48, -1.61, .4, .29, .01, '#6fd6ea', 0, (-.2, 0, 0), emit=True); [box(4.42 + (i % 4) * .085, 1.31, -1.42 + (i // 4) * .07, .06, .02, .05, ['#e8ecec', '#e8ecec', '#3aa55a', '#e5402f'][i % 4], .003) for i in range(12)]
    box(3.1, 1.13, -1.35, .55, .05, .34, '#7a4a26', .01); [box(2.9 + (i % 4) * .13, 1.2, -1.42 + (i // 4) * .15, .1, .12, .1, ['#e5402f', '#f0b02e', '#3a8fd0', '#8a5ac0'][(i + i // 4) % 4], .01) for i in range(8)]
    cyl(3.7, 1.23, -1.65, .1, .13, .28, '#e8f3f5', 16); [blob(3.7 + math.cos(i) * .05, 1.2 + .03 * (i % 4), -1.65 + math.sin(i) * .05, .035, ['#e5402f', '#f0b02e', '#3aa55a'][i % 3], 1, 1) for i in range(9)]
    for l in range(5):
        y = 1.05 + l * .42; box(3.9, y, B + .24, 3.6, .035, .38, '#9a6636', .006)
        for q in range(19):
            c = ['#e5402f', '#3a8fd0', '#f0b02e', '#3aa55a', '#8a5ac0', '#f4efe0'][(q // 3 + l * 2) % 6]; h = [.3, .24, .34][(q // 3 + l) % 3]
            if (q // 3 + l) % 3 == 1: cyl(2.22 + q * .187, y + .02 + h / 2, B + .26, .066, .066, h, c, 12); cyl(2.22 + q * .187, y + .04 + h, B + .26, .045, .045, .05, '#20262e', 10)
            else: box(2.22 + q * .187, y + .02 + h / 2, B + .26, .15, h, .16, c, .008); box(2.22 + q * .187, y + .02 + h * .6, B + .345, .1, h * .3, .004, '#fdf8ea', 0)
    for s in (-1, 1): box(3.9 + s * 1.82, 1.9, B + .24, .06, 2.1, .4, '#7a4a26', .01)
    box(3.9, .5, B + .24, 3.6, .95, .4, '#7a4a26', .01)
    # the camera that never forgets, and its little screen
    box(6.62, 3.05, -3.9, .16, .16, .3, '#20262e', .02); rod(6.62, 3.05, -3.9, 6.3, 2.8, -3.5, .035, '#cfd6da'); rod(6.34, 2.84, -3.58, 6.06, 2.65, -3.2, .135, '#eef1f2', 32); rod(6.1, 2.677, -3.254, 6.03, 2.63, -3.159, .15, '#c4ced2', 32); rod(6.06, 2.65, -3.2, 6.02, 2.623, -3.146, .115, '#0d1218', 32); rod(6.03, 2.63, -3.159, 6.012, 2.618, -3.135, .07, '#3a6f9a', 28); rod(6.012, 2.618, -3.135, 6.008, 2.615, -3.13, .035, '#0a1626', 24)
    # cheese table: barrel, cloth, board
    cyl(.95, .45, .1, .36, .36, .9, '#8a5a34', 22); [cyl(.95, y, .1, .375, .375, .06, '#3a4650', 22) for y in (.18, .72)]; cyl(.95, .92, .1, .5, .5, .04, '#a8703c', 30)
    # door, mat, baskets, crates of fruit
    box(6.92, 1.25, 2.2, .06, 2.5, 1.3, '#7a4a26', .01); box(6.88, 1.45, 2.2, .04, 1.7, .95, '#d9f1fa', 0, emit=True); cyl(6.82, 1.15, 1.72, .025, .025, .5, '#e3b260', 8); box(6.0, .012, 2.2, 1.5, .02, 1.3, '#3b4a48', 0)
    for i in range(4): box(5.9, .1 + i * .1, 3.6, .5, .09, .36, '#d8322c', .02)
    for j, (x, c) in enumerate(((-3.7, '#e5402f'), (-2.9, '#f0b02e'), (-2.1, '#7fb03a'))):
        box(x, .42, 1.05, .74, .06, .6, '#8a5a34', .01, (.28, 0, 0)); [box(x + a * .36, .32, 1.05, .04, .62, .6, '#a5703f', .008) for a in (-1, 1)]; box(x, .3, 1.35, .74, .34, .04, '#a5703f', .008)
        [blob(x - .26 + (q % 5) * .13, .5 + (q // 5) * .035 * -1 + .06, 1.24 - (q // 5) * .13, .078, tint(c, R.uniform(.9, 1.1)), 1, 1) for q in range(20)]
    world('#f4f6ee', .9)
    for x in (-3.8, 2.6): light('AREA', x, H - .15, -.6, 210, (1, .97, .9), 2.6, (x, 0, -1.2))
    light('AREA', -3.5, 1.6, B + 1.0, 45, (.75, .93, 1), 2, (-3.5, .6, 0)); light('AREA', 0, 3, 6.6, 330, (1, .94, .84), 5, (0, 1, B)); light('SPOT', 6.7, 1.9, 2.4, 160, (1, .9, .7), .3, (3.4, 0, .6), 1.1)

# ---------------------------------------------------------------- cafe, open all night
def cafe():
    global pendant
    def pendant(x, y, z, top, k=3.0):
        base_pendant(x, y, z, top); light('POINT', x, y - .25, z, 44 * k, (1, .76, .46), .2)
    H, B = 3.7, -4.4
    planks(-6.6, 6.6, B, 6, ['#a86a3c', '#b8794a', '#96592f', '#c08552'], .32, '#5a3218')
    metro(-6.6, -1.2, 0, H, B + .0, ['#a34e3a', '#96432f', '#b05c46', '#8c3d2c', '#aa5540'], .34, .13); box(-3.9, H / 2, B - .12, 5.5, H, .2, '#d0b49a', 0)
    wall(-1.2, 6.6, H, B, '#1f4a4c')
    for s in (-1, 1): place(s * 6.6, 0, .8, -s * HP); wall(-5.4, 5.4, H, 0, '#1f4a4c' if s > 0 else '#8a4a36'); box(0, .55, .03, 10.8, 1.1, .05, '#6b3d20', 0); [box(-5 + i * .5, .55, .06, .03, 1.0, .02, '#4d2a14', 0) for i in range(21)]; box(0, 1.12, .06, 10.8, .07, .12, '#8a5230', .01); place()
    box(0, H + .1, .8, 13.2, .2, 10.8, '#3a2a22', 0); [box(-5.4 + i * 1.8, H - .12, .8, .2, .24, 10.6, '#5a3218', .015) for i in range(7)]
    # big street windows with the night behind them
    for wx in (-5.0, -2.75):
        box(wx, 1.95, B + .04, 1.9, 1.9, .02, '#13254a', 0, emit=True)
        for i in range(5):
            bw = .34; hh = [.9, 1.25, .7, 1.1, .8][i]; bx = wx - .76 + i * .38; box(bx, 1.0 + hh / 2, B + .056, bw, hh, .006, ['#1c3560', '#182d54'][i % 2], 0, emit=True)
            for r in range(5):
                for q in (-1, 1):
                    if (i * 7 + r * 3 + q) % 3 and .18 + r * .2 < hh: box(bx + q * .08, 1.16 + r * .2, B + .062, .07, .1, .004, '#ffd27a' if (i + r + q) % 4 else '#7fc4ff', 0, emit=True)
        disc(wx + .5, 2.65, B + .06, .13, .006, '#fdf3cf', 24, True)
        for s in (-1, 0, 1): box(wx + s * .95, 1.95, B + .1, .08, 2.0, .12, '#3d2212', .012)
        for y in (.98, 2.35, 2.92): box(wx, y, B + .1, 1.98, .08, .12, '#3d2212', .012)
        box(wx, .92, B + .2, 2.2, .08, .4, '#8a5230', .015); plant(wx + .6, B + .24, .42, .96)
    # counter, cake case, coffee machine, menu boards
    box(3.3, .54, -2.1, 4.6, 1.06, .8, '#7a4424', .02); [box(1.3 + i * .57, .54, -1.69, .48, .84, .03, '#94582f', .015) for i in range(8)]; box(3.3, 1.1, -2.1, 4.8, .08, .98, '#e0c9a4', .02); box(3.3, .08, -1.66, 4.6, .16, .02, '#2a160a', 0)
    box(1.75, 1.4, -2.1, 1.3, .03, .62, '#e8f2f2', 0); [box(1.75 + a * .66, 1.42, -2.1 + b * .32, .04, .62, .04, '#c9a052', .005) for a in (-1, 1) for b in (-1, 1)]; box(1.75, 1.74, -2.1, 1.36, .04, .7, '#c9a052', .006)
    for i, c in enumerate(['#6b3420', '#f2d0b0', '#c23f5a', '#e8b04a']):
        cyl(1.28 + i * .32, 1.2, -2.0, .12, .12, .11, c, 18); cyl(1.28 + i * .32, 1.265, -2.0, .125, .125, .025, tint(c, 1.25) if i else '#f6ead6', 18); blob(1.28 + i * .32, 1.31, -2.0, .03, '#d8322c', 1, 1); cyl(1.28 + i * .32, 1.47, -2.05, .1, .08, .08, ['#e8b04a', '#a8683a', '#f2d0b0', '#8a4a2a'][i], 14)
    box(3.6, 1.44, -2.25, 1.1, .56, .55, '#c23f2f', .05); box(3.6, 1.75, -2.25, 1.14, .08, .6, '#e6eaec', .02); box(3.6, 1.3, -1.95, .96, .1, .1, '#20262e', .01); box(3.6, 1.17, -1.93, 1.0, .03, .3, '#aeb7bb', .005)
    for s in (-1, 1): cyl(3.6 + s * .24, 1.33, -1.9, .06, .05, .07, '#20262e', 14); rod(3.6 + s * .24, 1.34, -1.88, 3.6 + s * .24, 1.31, -1.68, .02, '#20262e'); cyl(3.6 + s * .24, 1.22, -1.9, .05, .035, .07, '#fbf6ea', 14)
    for i in range(9): cyl(3.2 + (i % 5) * .2, 1.83 + (i // 5) * .07, -2.25, .07, .05, .07, '#fbf6ea', 14)
    cyl(4.6, 1.3, -2.2, .1, .1, .22, '#20262e', 16); cyl(4.6, 1.52, -2.2, .13, .08, .22, '#8a5a34', 16); box(5.2, 1.25, -2.0, .36, .22, .3, '#2a333d', .03); box(5.2, 1.42, -2.08, .3, .2, .03, '#6fd6ea', 0, (-.3, 0, 0), emit=True)
    for i in range(3): box(.7 + i * 1.95, 2.65, B + .06, 1.78, 1.05, .07, '#7a4424', .012); box(.7 + i * 1.95, 2.65, B + .1, 1.64, .91, .01, '#1b2422', 0)
    for l in range(2):
        box(2.8, 1.35 + l * .42, B + .2, 5.4, .05, .34, '#94582f', .01)
        for q in range(22): c = ['#e0c9a4', '#c23f2f', '#2b815a', '#e2a93a', '#f6efe0'][(q // 3 + l) % 5]; (cyl(.25 + q * .24, 1.38 + l * .42 + .12, B + .2, .075, .075, .22, c, 14) if (q // 3 + l) % 2 else cyl(.25 + q * .24, 1.38 + l * .42 + .06, B + .2, .08, .055, .1, c, 14))
    # tables, chairs, booth
    def table(x, z, r=.5):
        cyl(x, .92, z, r, r, .06, '#b8743c', 32); cyl(x, .88, z, r * .93, r, .03, '#7a4424', 32); cyl(x, .47, z, .05, .05, .86, '#1d2329', 12); cyl(x, .04, z, .3, .07, .08, '#1d2329', 20)
        cyl(x + r * .5, 1.0, z - r * .3, .035, .045, .1, '#f6efe0', 12); blob(x + r * .5, 1.12, z - r * .3, .05, '#e8486a', 1, 1)
    for x, z in ((-2.0, -.6), (.6, .5), (3.6, .9)): table(x, z)
    table(-5.3, -1.6, .55); table(-5.3, 1.3, .55)
    for x, z, a in ((-2.95, -.6, HP), (-1.05, -.6, -HP), (-.35, .5, HP), (1.55, .5, -HP), (2.65, .9, HP), (4.55, .9, -HP)): chair(x, z, a, '#c23f2f' if x < 0 else '#e2a93a', '#5a3218')
    for z in (-3.0, -.15, 2.7):
        box(-5.5, .3, z, 1.9, .6, .5 if z != -.15 else .95, '#5a3218', .02); box(-5.5, .58, z, 1.86, .16, .62 if z != -.15 else 1.0, '#a8342c', .05); box(-5.5, 1.0, z + (0 if z == -.15 else (-.2 if z < 0 else .2)), 1.86, .8, .16, '#a8342c', .06)
        for i in range(5): box(-6.2 + i * .35, 1.0, z + (0 if z == -.15 else (-.2 if z < 0 else .2)), .025, .7, .19, '#7d211c', 0)
    for x, z in ((-2.0, -.6), (.6, .5), (3.6, .9), (-5.0, -1.6)): pendant(x, 2.55, z, H)
    for x in (1.6, 3.2, 4.8): pendant(x, 2.6, -2.0, H)
    # wall clock at three
    disc(6.0, 2.9, B + .06, .28, .08, '#3d2212', 30); disc(6.0, 2.9, B + .105, .23, .02, '#f6efe0', 30); box(6.0, 2.98, B + .12, .02, .17, .008, '#1b1410', 0); box(6.06, 2.9, B + .12, .13, .026, .008, '#1b1410', 0)
    plant(6.1, -.3, 1.6); plant(-.75, B + .5, 1.35)
    world('#6a6a90', .95); light('AREA', 0, 3.2, 6, 420, (1, .82, .6), 5, (0, 1, B)); light('AREA', -3.9, 2, B + .4, 60, (.45, .62, 1), 2.4, (-3, 0, 1))

# ---------------------------------------------------------------- operating theatre
def theatre():
    H, B = 3.6, -3.9; aqua, steel = '#b8dcd8', '#c4d0d6'
    tiles(-5.4, 5.4, B, 5.9, .9, ['#9cc4c4', '#a6cccb'], '#7fa8aa')
    for i in range(9): box(-4.8 + i * 1.2, H / 2, B - .1, 1.19, H, .2, aqua, 0); [box(-4.8 + i * 1.2, .6 + j * 1.2, B + .006, 1.17, 1.17, .02, tint(aqua, [1.05, 1.0][(i + j) % 2]), .004) for j in range(3)]
    for s in (-1, 1): place(s * 5.4, 0, 1, -s * HP); wall(-4.9, 4.9, H, 0, '#a5ccca', 1.2); box(0, 1.05, .03, 9.8, .16, .05, '#5fa3a6', .01); place()
    box(0, H + .1, 1, 10.8, .2, 9.8, '#e8f2f1', 0); box(0, .06, B + .06, 10.8, .14, .12, '#7fa8aa', .02)
    for x in (-3.4, 3.4):
        for z in (-2.4, 1.6): box(x, H - .02, z, 1.2, .04, .6, '#f8ffff', 0, emit=True)
    box(0, H - .03, -.2, 3.4, .05, 2.6, '#d2e2e2', .01)
    # double doors with portholes
    for s in (-1, 1): box(-3.7 + s * .52, 1.3, B + .06, 1.0, 2.6, .08, '#5fa3a6', .012); disc(-3.7 + s * .52, 1.85, B + .11, .22, .03, '#e8f6fb', 28, True); disc(-3.7 + s * .52, 1.85, B + .1, .27, .03, steel, 28); box(-3.7 + s * .52, .4, B + .11, .92, .55, .02, steel, .005); box(-3.7 + s * .12, 1.15, B + .13, .05, .4, .05, '#eef4f5', .008)
    box(-3.7, 2.68, B + .08, 2.3, .14, .14, steel, .012); box(-3.7, 2.95, B + .08, 1.0, .26, .1, '#d8322c', .015)
    # glass cabinets
    for i in range(3):
        x = .75 + i * 1.05; box(x, 1.95, B + .2, 1.0, 1.5, .36, '#f2f7f7', .012); box(x, 1.95, B + .385, .88, 1.36, .01, '#84b4ba', 0)
        for l in range(3):
            box(x, 1.45 + l * .45, B + .4, .88, .025, .03, '#f2f7f7', 0)
            for q in range(6): box(x - .35 + q * .14, 1.56 + l * .45, B + .4, .1, .16 + .05 * (q % 3), .02, ['#f6fafa', '#6fc3d8', '#e8f0f0', '#f0b02e', '#8fd6c0', '#e87a6a'][(q + l * 2 + i) % 6], .004)
        box(x, .52, B + .3, 1.0, 1.0, .56, '#f2f7f7', .012); [box(x, .28 + j * .3, B + .59, .9, .27, .02, '#dfeaea', .008) for j in range(3)]; [box(x, .33 + j * .3, B + .61, .3, .025, .03, '#8fa3aa', .004) for j in range(3)]
        box(x, 1.05, B + .32, 1.05, .05, .62, steel, .01)
    [cyl(.5 + i * .3, 1.18, B + .3, .07, .07, .2, ['#f6fafa', '#6fc3d8', '#f0b02e', '#f6fafa'][i % 4], 14) for i in range(6)]; box(3.0, 1.2, B + .3, .5, .24, .3, '#6fc3d8', .02)
    # x-ray light box, clock, sink
    box(-1.2, 2.05, B + .07, 1.5, 1.05, .1, '#e8eef0', .015); box(-1.2, 2.05, B + .125, 1.36, .9, .01, '#bfe6f6', 0, emit=True)
    for sx in (-.34, .34):
        box(-1.2 + sx, 2.05, B + .135, .58, .78, .006, '#1d3a50', 0, emit=True); box(-1.2 + sx, 2.05, B + .14, .035, .66, .004, '#a8dcf0', 0, emit=True)
        for j in range(5): box(-1.2 + sx, 2.27 - j * .1, B + .141, .36 - .02 * j, .025, .004, '#8fcbe4', 0, (0, 0, 0), emit=True)
    disc(-1.2, 3.0, B + .06, .24, .08, '#4a6670', 30); disc(-1.2, 3.0, B + .105, .2, .02, '#fbfdfd', 30); box(-1.2, 3.06, B + .12, .016, .14, .006, '#1a2430', 0); box(-1.15, 3.0, B + .12, .1, .02, .006, '#1a2430', 0)
    # operating table: patient lies along x, head at the left
    cyl(0, .45, 0, .2, .16, .8, '#8fa3aa', 20); box(0, .08, 0, 1.1, .14, .6, '#6d8088', .03); [cyl(a * .48, .06, b * .26, .06, .06, .05, '#20262e', 14, (HP, 0, 0)) for a in (-1, 1) for b in (-1, 1)]
    box(0, .88, 0, 2.7, .08, .82, steel, .015); [box(-1.0 + i * .92, .965, 0, .88, .11, .76, '#2f4a56', .03) for i in range(3)]; [box(0, .87, s * .44, 2.6, .05, .03, '#8fa3aa', .006) for s in (-1, 1)]
    # surgical lights on ceiling arms
    cyl(0, H - .1, -.5, .2, .2, .16, '#dfe8ea', 24); cyl(0, H - .4, -.5, .05, .05, .6, '#dfe8ea', 14)
    for lx, ly, lz, rx, rz in ((-.75, 2.62, -.25, .15, .2), (.85, 2.75, -.35, .15, -.25)):
        rod(0, H - .55, -.5, lx * 1.2, H - .5, lz - .1, .035, '#dfe8ea'); rod(lx * 1.2, H - .5, lz - .1, lx, ly + .1, lz, .03, '#dfe8ea'); cyl(lx, ly, lz, .5, .42, .13, '#eef5f6', 36, (rx, 0, rz)); cyl(lx, ly - .07, lz, .45, .45, .02, '#f0fbff', 36, (rx, 0, rz), emit=True)
    # anaesthetic machine at the head (left)
    place(-2.5, 0, -.55, .35); box(0, .75, 0, .74, 1.3, .6, '#eef3f4', .03); [box(0, .35 + j * .24, .31, .64, .21, .02, '#cfdcde', .008) for j in range(3)]; box(0, 1.42, .05, .8, .06, .7, steel, .01); box(-.12, 1.78, -.1, .5, .4, .08, '#20303c', .02); box(-.12, 1.78, -.055, .43, .33, .01, '#0e2b3a', 0, emit=True)
    [box(-.12, 1.88 - j * .1, -.048, .36, .022, .004, ['#5cf08a', '#ffd23a', '#5cd6ff'][j], 0, emit=True) for j in range(3)]; [cyl(-.2 + i * .2, 1.14, .33, .05, .05, .16, ['#8a5ac0', '#f0b02e', '#3a8fd0'][i], 14) for i in range(3)]; cyl(.46, .7, -.1, .1, .1, 1.1, '#2f8a5a', 18); cyl(.46, 1.3, -.1, .05, .03, .12, '#8fa3aa', 12)
    [cyl(a * .3, .07, b * .22, .07, .07, .05, '#20262e', 14, (HP, 0, 0)) for a in (-1, 1) for b in (-1, 1)]; place()
    rod(-2.25, 1.35, -.35, -1.75, 1.45, -.2, .03, '#6fc3d8'); rod(-1.75, 1.45, -.2, -1.45, 1.2, 0, .03, '#6fc3d8')
    # heart monitor, drip, instrument trolley
    cyl(2.15, .85, -1.15, .03, .03, 1.7, steel, 12); cyl(2.15, .06, -1.15, .3, .3, .06, '#8fa3aa', 20); box(2.15, 1.85, -1.12, .74, .54, .16, '#eef3f4', .03); box(2.15, 1.87, -1.03, .64, .42, .01, '#0b1f2a', 0, emit=True)
    cyl(-1.55, 1.1, -.85, .02, .02, 2.2, steel, 10); rod(-1.75, 2.18, -.85, -1.35, 2.18, -.85, .014, steel); box(-1.72, 1.92, -.85, .2, .32, .05, '#d8f0f8', .02); box(-1.72, 1.84, -.822, .15, .14, .006, '#6fc3d8', 0)
    box(1.65, .98, 1.0, 1.1, .035, .55, steel, .01); box(1.65, .4, 1.0, 1.0, .03, .5, steel, .01); [rod(1.65 + a * .5, .06, 1.0 + b * .23, 1.65 + a * .5, .98, 1.0 + b * .23, .018, '#8fa3aa') for a in (-1, 1) for b in (-1, 1)]; box(1.65, 1.003, 1.0, 1.02, .012, .48, '#4fa8b0', 0)
    for i in range(8): box(1.24 + i * .115, 1.016, 1.0 + .02 * (i % 2), .022, .012, .28 + .05 * (i % 3), '#f4f8fa', .003); (blob(1.24 + i * .115, 1.02, 1.17, .024, '#dfe8ec', .5, 1) if i % 2 else box(1.24 + i * .115, 1.018, 1.15, .05, .012, .03, '#dfe8ec', .003))
    cyl(4.4, .4, -.2, .26, .3, .8, '#f0b02e', 20); cyl(4.4, .82, -.2, .31, .29, .06, '#c98a1c', 20); cyl(-4.5, .3, .8, .22, .26, .6, steel, 20)
    world('#dff2f4', .85); light('AREA', 0, 2.6, .1, 210, (1, .98, .92), .9, (0, .9, .1)); light('AREA', 0, 3.3, 5.2, 260, (.9, 1, 1), 5, (0, 1, B)); light('AREA', -3.4, H - .1, -1, 70, (.92, 1, 1), 1.4, (-3, 0, -1)); light('AREA', 3.4, H - .1, -1, 70, (.92, 1, 1), 1.4, (3, 0, -1))

# ---------------------------------------------------------------- mum's house: kitchen, and the hall through the door
def house():
    H, B = 3.6, -3.7; cab, top_, tile = '#3f8f8a', '#c98f56', ['#f2ead6', '#e8dfc8', '#f7f1e0']
    planks(2.6, 7.4, B - 1.5, 6, ['#b8743c', '#c4824a', '#a8683a'], .3, '#6b3d1c')
    tiles(-6.4, 2.6, B, 6.2, .75, ['#f0e2c4', '#d98a5a'], '#a8835c')
    wall(-6.4, 2.5, H, B, '#f0c98a', 1.6); place(-6.4, 0, 1, HP); wall(-5, 5, H, 0, '#e6bb7c'); box(0, .1, .03, 10, .2, .05, '#fbf4e2', .01); place()
    box(-2.0, H - .1, B + .04, 9, .16, .1, '#fbf4e2', .02); box(-2, H + .1, 1, 9.2, .2, 10, '#faf3e2', 0); box(5, H + .1, .3, 5, .2, 11, '#efe4cc', 0)
    # hall: striped wallpaper, stairs, front door
    for i in range(16): box(2.8 + i * .3, H / 2, B - 1.6, .295, H, .2, ['#6f93a0', '#7da2ae'][i % 2], 0)
    box(5, .12, B - 1.48, 4.8, .24, .06, '#fbf4e2', .01); box(5, 1.15, B - 1.47, 4.8, .06, .06, '#fbf4e2', .01)
    box(7.4, H / 2, .2, .2, H, 11, '#6f93a0', 0); box(2.55, H / 2, B - .8, .16, H, 1.6, '#7da2ae', 0)
    # opening between kitchen and hall
    box(2.55, 3.05, B + .5, .2, 1.1, 1.0, '#f0c98a', 0); box(2.55, H / 2, B + .1, .2, H, .3, '#f0c98a', 0); [box(2.55, 1.28, B + .3 + q, .3, 2.56, .14, '#fbf4e2', .015) for q in (0,)]
    for i in range(9): box(6.2, .1 + i * .19, .2 - i * .3 - .6, 1.6, .2, .32, '#fbf4e2', .008); box(6.2, .205 + i * .19, .2 - i * .3 - .6, .95, .02, .33, '#b8423a', .004); (rod(5.44, .3 + i * .19, -.4 - i * .3, 5.44, 1.15 + i * .19, -.4 - i * .3, .022, '#fbf4e2'), rod(5.44, .3 + i * .19, -.55 - i * .3, 5.44, 1.2 + i * .19, -.55 - i * .3, .022, '#fbf4e2'))
    rod(5.44, 1.18, -.3, 5.44, 2.85, -2.95, .045, '#8a4a26', 12); cyl(5.44, .65, -.25, .07, .07, 1.25, '#8a4a26', 14); blob(5.44, 1.33, -.25, .09, '#8a4a26')
    box(3.9, 1.35, B - 1.44, 1.15, 2.6, .08, '#fbf4e2', .015); box(3.9, 1.28, B - 1.4, .95, 2.4, .07, '#b8322c', .012); [box(3.9 + a * .2, y, B - 1.355, .3, h, .03, '#d04a40', .012) for a in (-1, 1) for y, h in ((.6, .7), (1.35, .5))]; box(3.9, 2.05, B - 1.355, .7, .5, .02, '#d9f1fa', 0, emit=True); disc(4.25, 1.15, B - 1.33, .04, .06, '#e3b260', 12); box(3.9, .02, B - .7, 1.0, .03, .6, '#7a5a34', .005)
    for i in range(3): rod(2.9 + i * .14, 2.1, B - 1.44, 2.9 + i * .14, 2.04, B - 1.3, .015, '#e3b260')
    box(2.86, 1.65, B - 1.32, .24, .85, .14, '#d8a32f', .05); box(3.1, 1.68, B - 1.3, .22, .75, .12, '#2f6a8a', .05)
    # fitted units with a proper sink run and cooker
    def unit(x, w=.88, d=False):
        box(x, .12, B + .38, w, .22, .62, '#26403e', 0); box(x, .58, B + .4, w, .74, .72, cab, .01)
        if d: [box(x, .33 + j * .245, B + .775, w - .06, .225, .03, tint(cab, 1.14), .01) or box(x, .33 + j * .245, B + .81, .3, .03, .035, '#e3b260', .006) for j in range(3)]
        else:
            for s in ((-1, 1) if w > .7 else (0,)): box(x + s * w * .245, .58, B + .775, w * .46 if s else w - .06, .7, .03, tint(cab, 1.14), .01); box(x + s * w * .245, .58, B + .79, w * .32 if s else w - .22, .52, .02, tint(cab, .97), .008); disc(x + s * .06, .82, B + .82, .024, .04, '#e3b260', 10)
    for x, d in ((-5.9, 0), (-5.0, 1), (-4.1, 0), (-3.2, 0), (-1.38, 1), (-.62, 0)): unit(x, .88 if x < -1 else .62, d)
    box(-4.0, .985, B + .41, 4.75, .07, .84, top_, .015); box(-1.05, .985, B + .41, 1.55, .07, .84, top_, .015)
    metro(-6.4, 1.0, 1.04, 1.72, B + .015, tile, .3, .15); box(-2.7, 1.75, B + .03, 7.4, .05, .06, '#3f8f8a', .008)
    # window over the sink, garden outside
    wx, wy, ww, wh = -3.65, 2.35, 1.9, 1.1; box(wx, wy, B + .02, ww, wh, .02, '#a5dcf5', 0, emit=True); box(wx, wy - .36, B + .035, ww, .38, .01, '#7cc06a', 0, emit=True); [disc(wx - .7 + i * .35, wy - .12 + .05 * (i % 2), B + .045, .2, .006, ['#5aa85a', '#4c9a50'][i % 2], 20, True) for i in range(5)]; box(wx + .45, wy - .02, B + .055, .5, .4, .006, '#e8dcc0', 0, emit=True); box(wx + .45, wy + .24, B + .056, .64, .14, .006, '#b8564a', 0, emit=True)
    for s in (-1, 0, 1): box(wx + s * ww / 2, wy, B + .07, .08, wh + .1, .1, '#fbf4e2', .012)
    for s in (-1, 1): box(wx, wy + s * wh / 2, B + .07, ww + .1, .08, .1, '#fbf4e2', .012); [box(wx + s * (ww / 2 + .04 + i * .07), wy - .02, B + .14 + .03 * (i % 2), .08, wh + .3, .05, ['#e8605a', '#f2857a'][i % 2], .015) for i in range(4)]
    rod(wx - 1.35, wy + .72, B + .16, wx + 1.35, wy + .72, B + .16, .022, '#8a4a26'); box(wx, wy - .62, B + .12, ww + .2, .06, .24, '#fbf4e2', .012); plant(wx - .6, B + .15, .3, wy - .59); cyl(wx + .55, wy - .5, B + .15, .05, .06, .16, '#e2a93a', 12)
    box(wx, 1.0, B + .42, .9, .05, .55, '#d5dde0', .01); box(wx, 1.028, B + .44, .72, .012, .4, '#7f9097', .02); rod(wx, 1.02, B + .14, wx, 1.36, B + .14, .022, '#e6edf0'); rod(wx, 1.36, B + .14, wx, 1.32, B + .4, .02, '#e6edf0')
    # cooker and extractor
    box(-2.25, .52, B + .4, .92, .98, .76, '#eceff0', .015); box(-2.25, .5, B + .79, .78, .56, .03, '#1c242c', .012); box(-2.25, .5, B + .808, .62, .36, .01, '#4a2a18', 0); box(-2.25, .82, B + .84, .74, .035, .035, '#b9c4c8', .008); box(-2.25, 1.01, B + .4, .92, .03, .76, '#20262e', .006); [cyl(-2.25 + a * .22, 1.03, B + .4 + b * .19, .13 if a * b > 0 else .1, .13 if a * b > 0 else .1, .015, '#0c1014', 22) for a in (-1, 1) for b in (-1, 1)]; [disc(-2.56 + i * .155, .93, B + .8, .034, .04, '#20262e', 14) for i in range(5)]
    cyl(-2.47, 1.14, B + .22, .15, .15, .2, '#e8605a', 22); cyl(-2.47, 1.25, B + .22, .155, .1, .03, '#e8605a', 22); blob(-2.47, 1.29, B + .22, .025, '#20262e', 1, 1); rod(-2.33, 1.17, B + .24, -2.05, 1.19, B + .34, .02, '#20262e')
    box(-2.25, 2.0, B + .32, .92, .1, .6, '#d5dde0', .012); box(-2.25, 2.7, B + .2, .36, 1.4, .34, '#d5dde0', .012); box(-2.25, 2.12, B + .28, .7, .16, .5, '#d5dde0', .03); box(-2.25, 1.945, B + .34, .5, .01, .2, '#fff4d8', 0, emit=True)
    for x in (-5.65, -1.2, -.6):
        box(x, 2.35, B + .2, .58 if x > -2 else 1.3, 1.0, .38, cab, .01); [box(x + s * (.0 if x > -2 else .325), 2.35, B + .4, .52 if x > -2 else .62, .92, .03, tint(cab, 1.14), .01) or box(x + s * (.0 if x > -2 else .325), 2.35, B + .415, .36 if x > -2 else .44, .72, .02, tint(cab, .97), .008) for s in ((1,) if x > -2 else (-1, 1))]
    # clutter: toaster, kettle, bread, jars, knives, tea towel
    box(-1.2, 1.17, B + .4, .46, .28, .26, '#e8605a', .06); [box(-1.2, 1.315, B + .4 + s * .055, .34, .012, .035, '#20262e', 0) for s in (-1, 1)]; box(-.955, 1.2, B + .4, .03, .05, .07, '#20262e', .006); box(-1.2, 1.04, B + .4, .42, .03, .24, '#8f9ca2', .006)
    cyl(-5.1, 1.17, B + .4, .14, .11, .28, '#d5dde0', 20); cyl(-5.1, 1.33, B + .4, .1, .03, .06, '#20262e', 16); rod(-4.99, 1.28, B + .4, -4.9, 1.1, B + .4, .02, '#20262e')
    for i, c in enumerate(['#f0b02e', '#e8605a', '#3a8fb0']): cyl(-6.1 + i * .23, 1.13 + .02 * i, B + .25, .09, .09, .22 + .04 * i, c, 16); cyl(-6.1 + i * .23, 1.26 + .04 * i, B + .25, .095, .095, .03, '#a8683a', 16)
    box(-.66, 1.1, B + .4, .34, .16, .2, '#c98a4a', .05); box(-.66, 1.03, B + .4, .44, .02, .28, '#8a5a34', .004); box(-2.25, .7, B + .87, .3, .3, .02, '#f7f1e0', .004); box(-2.25, .64, B + .885, .3, .04, .006, '#3a8fb0', 0)
    # fridge with magnets and a drawing
    fx = .42; box(fx, 1.2, B + .46, 1.0, 2.36, .82, '#f7ead0', .06); box(fx, 1.62, B + .885, .96, .03, .02, '#b8a988', 0); [box(fx - .38, y, B + .91, .045, h, .06, '#b9c4c8', .012) for y, h in ((1.9, .4), (1.15, .6))]
    box(fx + .12, 1.95, B + .88, .34, .28, .01, '#ffffff', 0); disc(fx + .06, 1.94, B + .888, .06, .005, '#19a7e8', 18); box(fx + .2, 1.92, B + .888, .03, .14, .004, '#e8605a', 0); box(fx + .12, 1.85, B + .888, .28, .02, .004, '#5aa85a', 0); [disc(fx + a, y, B + .892, .025, .015, c, 10) for a, y, c in ((.12, 2.08, '#e8605a'), (-.1, 1.4, '#f0b02e'), (.22, 1.42, '#3a8fb0'))]; box(fx + .1, 1.3, B + .88, .2, .24, .01, '#ffe45c', 0)
    # wall clock, radiator, dining table with four chairs, cloth, rug, lamp
    disc(1.75, 2.75, B + .05, .3, .08, '#e8605a', 32); disc(1.75, 2.75, B + .095, .25, .02, '#fffaf0', 32); [box(1.75 + math.sin(i * math.pi / 6) * .21, 2.75 + math.cos(i * math.pi / 6) * .21, B + .11, .016, .04, .006, '#26403e', 0, (0, 0, -i * math.pi / 6)) for i in range(12)]; box(1.75, 2.84, B + .115, .02, .18, .006, '#26403e', 0); box(1.68, 2.71, B + .115, .026, .15, .006, '#26403e', 0, (0, 0, 2.09))
    for i in range(9): box(1.38 + i * .1, .55, B + .1, .075, .7, .09, '#fbf4e2', .02)
    box(-2.6, .94, .55, 2.3, .07, 1.15, '#b8743c', .02); box(-2.6, .985, .55, 1.5, .012, 1.17, '#f7f1e0', 0); [box(-3.2 + i * .3, .993, .55, .1, .004, 1.17, '#e8605a', 0) for i in range(5)]; [cyl(-2.6 + a * 1.0, .46, .55 + b * .42, .045, .055, .9, '#94582f', 12) for a in (-1, 1) for b in (-1, 1)]
    for x, z, a in ((-4.15, .55, HP), (-1.05, .55, -HP), (-3.1, -.45, 0), (-2.1, -.45, 0)): chair(x, z, a, '#e8a03a', '#94582f')
    cyl(-2.95, 1.01, .75, .17, .11, .03, '#fbfdfd', 24); cyl(-2.25, 1.01, .4, .17, .11, .03, '#fbfdfd', 24); cyl(-2.6, 1.08, .3, .06, .05, .15, '#e8605a', 16); cyl(-2.05, 1.09, .85, .055, .045, .16, '#ff9a2e', 16); box(-3.35, 1.14, .35, .22, .32, .09, '#f0b02e', .008); box(-3.35, 1.18, .397, .15, .14, .004, '#e8605a', 0); cyl(-2.62, 1.05, .62, .07, .06, .1, '#7a2a4a', 14)
    pendant(-2.6, 2.6, .5, H); pendant(4.4, 2.8, -1.8, H)
    world('#ffe9c8', .9); light('AREA', wx, wy, B + .4, 120, (.85, .95, 1), 1.8, (-3, 0, 2)); light('AREA', -1, 3.3, 5, 330, (1, .92, .78), 5, (-1, .8, -2)); light('SPOT', -6, 3.3, 5.5, 750, (1, .86, .62), .3, (-1.6, .4, -2.4), 1.2); light('AREA', 5, 3.2, 2, 90, (1, .86, .64), 2, (4.6, .6, -4))

# ---------------------------------------------------------------- police station: interview desk, cell doors, the big screen
def police():
    H, B = 3.5, -4.0; cream, blue = '#e9e3d0', '#2f5a8a'
    tiles(-6.2, 6.2, B, 6, .62, ['#8b9aa6', '#93a2ae'], '#6e7c88')
    wall(-6.2, 6.2, H, B, cream, 1.55); box(0, .58, B + .02, 12.4, 1.16, .05, blue, 0); box(0, 1.2, B + .04, 12.4, .09, .07, '#f0c23a', .01); box(0, .07, B + .06, 12.4, .14, .06, '#1b2f48', .01)
    for s in (-1, 1): place(s * 6.2, 0, 1, -s * HP); wall(-5, 5, H, 0, tint(cream, .95), 1.6); box(0, .58, .02, 10, 1.16, .05, blue, 0); box(0, 1.2, .04, 10, .09, .07, '#f0c23a', .01); place()
    box(0, H + .1, 1, 12.6, .2, 10.2, '#f2f0e8', 0)
    for i in range(9): box(-6.2 + i * 1.55, H - .01, 1, .04, .03, 10, '#cfcabb', 0)
    for j in range(6): box(0, H - .01, -3.4 + j * 1.55, 12.4, .03, .04, '#cfcabb', 0)
    for x in (-3.9, 0, 3.9):
        for z in (-1.9, 1.4): box(x, H - .03, z, 1.44, .05, .72, '#f7fcff', 0, emit=True)
    # cell doors: solid steel, viewing hatch, big number plate, lock
    for k, x in enumerate((-5.1, -3.35)):
        box(x, 1.2, B + .05, 1.42, 2.46, .14, '#7f8b95', .015); box(x, 1.16, B + .14, 1.2, 2.26, .1, '#3f79b5', .02)
        for s in (-1, 1):
            for j in range(8): blob(x + s * .54, .18 + j * .28, B + .19, .024, '#9fc0e0', 1, 1)
        box(x, 1.72, B + .2, .56, .3, .05, '#1c2a3a', .02); box(x, 1.72, B + .23, .44, .18, .02, '#9fb7c6', 0); [box(x - .15 + i * .1, 1.72, B + .245, .02, .18, .015, '#1c2a3a', 0) for i in range(4)]
        box(x, .98, B + .2, .5, .2, .04, '#2d5c8e', .012); box(x, .9, B + .235, .2, .03, .04, '#dfe6ea', .006)
        box(x + .44, 1.14, B + .21, .13, .34, .06, '#c8d0d6', .012); cyl(x + .44, 1.2, B + .26, .035, .035, .05, '#5b666f', 14, (HP, 0, 0)); box(x + .44, 1.06, B + .26, .05, .1, .05, '#5b666f', .008)
        box(x, 2.62, B + .06, .5, .3, .06, '#f0c23a', .015); box(x + .72, 2.6, B + .1, .12, .12, .1, '#d8322c' if k else '#4fc06a', .03)
    # the big screen
    box(0, 2.36, B + .08, 3.24, 1.86, .12, '#141a22', .03); box(0, 2.36, B + .15, 3.04, 1.66, .02, '#0a2230', 0, emit=True); box(0, 1.33, B + .1, .5, .16, .08, '#141a22', .01); box(1.42, 1.5, B + .16, .06, .02, .01, '#4fe08a', 0, emit=True)
    # interview table, recorder, microphone, papers
    box(0, .9, .45, 1.55, .08, .95, '#c9a57a', .02); box(0, .84, .45, 1.45, .05, .85, '#5b666f', .01); [rod(a * .66, 0, .45 + b * .36, a * .66, .84, .45 + b * .36, .035, '#4a545d', 12) for a in (-1, 1) for b in (-1, 1)]
    box(0, 1.02, .16, .62, .17, .26, '#1c232c', .02); box(-.12, 1.03, .295, .28, .09, .01, '#f2c14a', 0, emit=True); [cyl(.12 + i * .07, 1.03, .297, .022, .022, .012, '#d8dee2' if i else '#e8483a', 12, (HP, 0, 0)) for i in range(3)]
    for i in range(3): box(.36 + .01 * i, .95 + i * .008, .62, .24, .007, .32, '#fbf8ec', 0, (0, .1 * i, 0))
    # suspect's plastic chair (left), the boss chair (right)
    chair(-1.32, .45, HP, '#d9702a', '#4a545d')
    place(1.36, 0, .45, 0); [rod(0, .1, 0, C5 * .36, .06, S5 * .36, .03, '#20262e') for C5, S5 in ((math.cos(q * 1.2566), math.sin(q * 1.2566)) for q in range(5))]; cyl(0, .28, 0, .04, .05, .4, '#8f9aa3', 14); box(0, .5, 0, .62, .13, .62, '#23282f', .05); box(.34, 1.12, 0, .14, 1.2, .64, '#23282f', .06, (0, 0, -.1)); box(.27, 1.1, 0, .04, .9, .46, '#343b45', .02, (0, 0, -.1)); [box(0, .74, s * .34, .42, .06, .08, '#20262e', .02) for s in (-1, 1)]; place()
    # notice board, height chart
    box(2.75, 2.2, B + .06, 1.56, 1.3, .06, '#8a5a34', .015); box(2.75, 2.2, B + .095, 1.42, 1.16, .02, '#c99a62', 0)
    for i, (x, y, c) in enumerate(((2.35, 2.45, '#fbf8ec'), (2.85, 2.5, '#ffe45c'), (3.22, 2.42, '#fbf8ec'), (2.4, 1.92, '#9fd4ee'), (2.95, 1.94, '#fbf8ec'))): box(x, y, B + .115, .36, .44, .006, c, 0, (0, 0, .06 * (i % 3 - 1))); blob(x, y + .19, B + .125, .022, ['#d8322c', '#2f9a4a', '#2c7cb4'][i % 3], 1, 1); box(x, y + .04, B + .121, .2, .2, .004, tint(c, .72), 0, (0, 0, .06 * (i % 3 - 1)))
    # cabinets with the kettle, mugs and biscuits; window with blinds
    for i in range(3):
        x = 4.05 + i * .74; box(x, .68, B + .42, .7, 1.36, .66, '#8d9aa4', .015)
        for j in range(3): box(x, .28 + j * .43, B + .76, .62, .38, .03, '#a3b0ba', .012); box(x, .36 + j * .43, B + .79, .2, .035, .04, '#4a545d', .006); box(x, .24 + j * .43, B + .78, .22, .08, .01, '#fbf8ec', 0)
    cyl(4.0, 1.5, B + .42, .15, .11, .28, '#d5dce0', 22); cyl(4.0, 1.67, B + .42, .1, .13, .06, '#20262e', 18); rod(4.15, 1.42, B + .42, 4.24, 1.62, B + .42, .025, '#20262e')
    [cyl(4.45 + i * .2, 1.45, B + .5, .075, .065, .16, c, 16) for i, c in enumerate(['#d8322c', '#fbf6ea', '#2c7cb4', '#ffd23a'])]; box(5.4, 1.43, B + .4, .34, .12, .26, '#c98f52', .02)
    box(4.95, 2.45, B + .03, 1.7, 1.1, .02, '#a9d0e6', 0, emit=True); [box(4.95, 1.95 + i * .1, B + .1, 1.7, .055, .05, '#f4f1e6', 0, (.5, 0, 0)) for i in range(11)]; [box(4.95 + s * .9, 2.45, B + .08, .1, 1.24, .14, '#f4f1e6', .012) for s in (-1, 1)]; [box(4.95, 2.45 + s * .6, B + .08, 1.9, .1, .16, '#f4f1e6', .012) for s in (-1, 1)]
    disc(-1.95, 2.95, B + .06, .26, .07, '#1b2f48', 30); disc(-1.95, 2.95, B + .1, .215, .02, '#fbfdfd', 30); box(-1.95, 3.02, B + .115, .018, .14, .006, '#1a2430', 0); box(-1.9, 2.95, B + .115, .1, .022, .006, '#1a2430', 0)
    # water cooler, bin, bench, plant
    place(-5.55, 0, -1.7, HP); box(0, .5, 0, .42, 1.0, .4, '#eef2f4', .03); cyl(0, 1.24, 0, .17, .17, .44, '#8fd0ee', 20); cyl(0, 1.02, 0, .17, .08, .06, '#8fd0ee', 20); box(0, .8, .21, .28, .2, .02, '#5b666f', .008); place()
    box(5.5, .46, .6, .6, .09, 2.2, '#2f5a8a', .03); [box(5.5, .22, .6 + s * .85, .5, .42, .08, '#4a545d', .012) for s in (-1, 1)]; plant(5.5, -1.4, 1.25); cyl(3.1, .2, B + .5, .17, .14, .4, '#4a545d', 18)
    world('#e6eef6', .75); light('AREA', 0, 3.2, 4.6, 330, (1, .97, .92), 5, (0, .9, -2)); light('AREA', 0, 3.3, .3, 90, (.95, .98, 1), 2.4, (0, 0, .3)); light('AREA', 4.9, 2.4, B + .5, 60, (.8, .92, 1), 1.5, (2, 0, 2))

# ---------------------------------------------------------------- airliner: 3-3 cabin (x 0), galley and toilet door (x 14), toilet (x 26), flight deck (x 38)
def seat(x, z, c):
    box(x, .47, z, .66, .16, .6, c, .05); box(x, .92, z - .31, .64, .92, .15, c, .05, (-.1, 0, 0)); box(x, 1.36, z - .345, .5, .26, .17, tint(c, 1.18), .05, (-.1, 0, 0)); box(x, 1.37, z - .25, .4, .22, .012, '#f3f6f8', 0, (-.1, 0, 0)); box(x, .72, z - .42, .5, .34, .03, tint(c, .72), .01, (-.1, 0, 0)); box(x, .22, z - .02, .5, .34, .3, '#454e58', .02)
def cabin():
    white, blue, trim = '#eef1f2', '#2f5f9e', '#c5ced4'
    # --- seats, rows run along the aisle; everyone faces the camera
    Z0, Z1 = -9.4, 4.6; mid, L = (Z0 + Z1) / 2, Z1 - Z0
    box(0, -.05, mid, 5.9, .1, L, '#33557f', 0); [box(s * .56, .012, mid, .05, .02, L, '#f6f0c8', 0, emit=True) for s in (-1, 1)]; [box(0, .004, Z0 + .3 + i * .5, 1.0, .012, .05, '#3e669a', 0) for i in range(27)]
    for s in (-1, 1):
        box(s * 2.93, .8, mid, .12, 1.6, L, white, 0); box(s * 2.84, 2.0, mid, .12, .95, L, white, 0, (0, 0, s * .2)); box(s * 2.86, .16, mid, .08, .32, L, trim, .02)
        for r in range(12):
            z = 3.6 - r * 1.1; W1 = s * 2.835
            box(W1, 1.36, z, .03, .74, .54, '#d3dade', .14); box(W1 - s * .012, 1.36, z, .03, .6, .4, '#8fd0f6', .12, (0, 0, 0), emit=True); box(W1 - s * .03, 1.6, z, .02, .12, .44, white, .01)
            box(s * 2.86, .8, z + .55, .02, 1.5, .02, trim, 0)
        # lockers with a rounded lip, reading lights, air vents
        box(s * 2.05, 2.55, mid, 1.35, .46, L, white, .12); box(s * 1.43, 2.44, mid, .16, .34, L, '#f8fafa', .06, (0, 0, s * .22)); box(s * 2.0, 2.29, mid, 1.2, .06, L, trim, .01); box(s * 1.36, 2.82, mid, .1, .05, L, '#fff4dc', 0, emit=True)
        for r in range(12):
            z = 4.1 - r * 1.1; box(s * 1.345, 2.46, z, .03, .34, .02, '#9fabb3', 0); box(s * 1.335, 2.35, z - .55, .04, .05, .22, '#7d8a93', .008); box(s * 1.7, 2.25, z - .4, .5, .03, .2, '#aab5bc', .008); [cyl(s * (1.55 + q * .13), 2.235, z - .4, .035, .035, .02, '#fff2cc', 12, emit=True) for q in range(3)]
    box(0, 2.96, mid, 2.9, .1, L, '#f7f9fa', 0); [box(0, 2.89, 3.9 - r * 1.1, .7, .03, .7, '#fbfdff', .0, emit=True) for r in range(12)]
    for r in range(8):
        for s in (-1, 1):
            for q in range(3): seat(s * (.98 + q * .7), -.2 - r * 1.1, blue if (r + q) % 5 else '#3a6fb4')
            [box(s * (.98 + q * .7 - s * 0) - .35, .74, -.2 - r * 1.1, .07, .06, .5, '#39424c', .015) for q in range(3)]
    box(0, 1.5, Z0 + .05, 5.9, 3, .1, '#dfe5e8', 0); box(0, 1.15, Z0 + .13, 1.0, 2.2, .06, '#f4f6f7', .03); box(-.0, 1.15, Z0 + .17, .84, 2.02, .02, '#cfd8dd', .01); box(0, 2.42, Z0 + .14, .5, .16, .04, '#4fc06a', .01, emit=True)
    for s in (-1, 1): [box(s * (.85 + i * .14), 1.2, Z0 + .22 + .04 * (i % 2), .15, 2.3, .06, ['#274b86', '#2f5f9e'][i % 2], .02) for i in range(8)]
    light('AREA', 0, 2.8, 2.4, 150, (1, .97, .92), 1.6, (0, 0, .5)); light('AREA', 0, 2.8, -2.4, 150, (1, .97, .92), 1.6, (0, 0, -3)); light('AREA', 0, 2.8, -6.4, 140, (1, .97, .92), 1.6, (0, 0, -7)); light('AREA', 0, 2.2, 4.4, 130, (1, .96, .9), 2, (0, 1, -3))
    # --- galley and doors
    place(14, 0, 0, 0); b = -1.6
    tiles(-3.4, 3.4, b, 4, .4, ['#5b6875', '#63707d'], '#47525d'); box(0, 1.45, b - .06, 6.9, 2.9, .12, white, 0); box(0, 2.95, 1.2, 6.9, .1, 5.8, '#f7f9fa', 0); [box(s * 3.4, 1.45, 1.2, .1, 2.9, 5.8, white, 0) for s in (-1, 1)]; box(0, 2.88, .6, 3.6, .04, .5, '#fbfdff', 0, emit=True)
    # exit door with its window and big handle
    box(-2.2, 1.25, b + .03, 1.36, 2.46, .08, '#cdd6db', .1); box(-2.2, 1.25, b + .08, 1.18, 2.28, .08, '#f2f5f6', .1); box(-2.2, 1.78, b + .13, .34, .44, .03, '#aeb9c0', .1); box(-2.2, 1.78, b + .15, .24, .34, .02, '#8fd0f6', .08, emit=True); box(-2.2, 1.12, b + .16, .62, .1, .08, '#d8322c', .03, (0, 0, .25)); box(-2.2, .5, b + .16, 1.0, .5, .14, '#dfe6ea', .06); box(-2.2, 2.68, b + .05, .6, .2, .06, '#d8322c', .01, emit=True)
    # toilet door, folding, with the occupied lock
    box(-.25, 1.2, b + .02, 1.3, 2.4, .08, '#9fabb3', .02); [box(-.25 + s * .27, 1.18, b + .08, .53, 2.24, .05, '#dfe6ea', .015) for s in (-1, 1)]; box(-.25, 1.18, b + .11, .02, 2.24, .02, '#8d99a2', 0); box(.18, 1.16, b + .13, .1, .26, .05, '#8d99a2', .02); box(-.25, 1.75, b + .12, .4, .4, .015, '#2f5f9e', .02); box(.18, 1.36, b + .13, .2, .09, .03, '#e8382c', .01, emit=True); box(-.25, .2, b + .115, .7, .14, .01, '#aeb9c0', .01)
    # galley: ovens, coffee maker, lockers, trolleys
    box(2.0, 1.45, b + .35, 2.3, 2.86, .7, '#d5dce0', .02); box(2.0, 1.12, b + .42, 2.3, .07, .86, '#8d99a2', .01)
    for i in range(3): x = 1.24 + i * .76; box(x, .54, b + .74, .66, 1.0, .08, ['#e6ebed', '#dfe5e8', '#e6ebed'][i], .02); box(x, .92, b + .8, .3, .07, .05, '#d8322c', .015); box(x, .5, b + .79, .46, .6, .01, '#cbd4d9', .01); [cyl(x + s * .24, .05, b + .72, .05, .05, .04, '#20262e', 12, (0, 0, HP)) for s in (-1, 1)]
    for i in range(2): x = 1.32 + i * .7; box(x, 1.48, b + .72, .6, .52, .06, '#aeb9c0', .02); box(x, 1.5, b + .76, .42, .3, .02, '#1c232c', .02); box(x, 1.28, b + .77, .4, .04, .03, '#5b666f', .008); cyl(x + .24, 1.7, b + .76, .018, .018, .02, '#4fe08a', 10, (HP, 0, 0), emit=True)
    box(2.72, 1.48, b + .6, .5, .56, .34, '#5b666f', .02); cyl(2.72, 1.36, b + .84, .1, .11, .22, '#d5dce0', 18); box(2.72, 1.66, b + .78, .4, .1, .02, '#1c232c', .006)
    for i in range(4):
        for j in range(2): x = 1.14 + i * .575; box(x, 2.02 + j * .42, b + .71, .53, .38, .04, '#eef1f2', .015); box(x, 1.9 + j * .42, b + .74, .12, .04, .03, '#d8322c', .008)
    room_light(14, 'AREA', 0, 2.75, 1.2, 75, (1, .97, .93), 2, (0, 0, .4)); room_light(14, 'AREA', 0, 2.2, 3.7, 70, (1, .96, .9), 2, (0, 1.1, -1)); place()
    # --- inside the toilet
    place(26, 0, 0, 0); b = -1.0; be = '#dfe0d8'
    box(0, -.05, .6, 2.6, .1, 3.4, '#6b7782', 0); box(0, 1.4, b - .05, 2.6, 2.8, .1, be, 0); [box(s * 1.3, 1.4, .6, .1, 2.8, 3.4, tint(be, .96), 0) for s in (-1, 1)]; box(0, 2.8, .6, 2.6, .1, 3.4, '#f3f3ee', 0); box(0, 2.73, -.2, 1.2, .03, .4, '#fffaf0', 0, emit=True)
    box(-.25, .24, b + .42, .84, .48, .84, '#b9c0c2', .08); cyl(-.25, .5, b + .46, .36, .38, .07, '#eceff0', 30); cyl(-.25, .55, b + .46, .35, .35, .04, '#d5dadd', 30); box(-.25, .86, b + .1, .8, .66, .18, '#cfd5d6', .05, (-.1, 0, 0)); disc(-.25, 1.36, b + .02, .07, .05, '#3a7fd0', 18)
    box(.85, .5, b + .4, .84, 1.0, .74, '#c3cacc', .03); box(.85, 1.02, b + .4, .88, .06, .8, '#8d99a2', .02); cyl(.85, 1.06, b + .42, .24, .2, .03, '#eef1f2', 26); rod(.85, 1.05, b + .12, .85, 1.26, b + .14, .025, '#dfe6ea'); rod(.85, 1.26, b + .14, .85, 1.22, b + .34, .022, '#dfe6ea')
    box(.75, 1.82, b + .03, 1.0, .9, .05, '#8d99a2', .02); box(.75, 1.82, b + .06, .9, .8, .01, '#b9d6e2', 0); [box(.55 + i * .25, 1.85, b + .068, .06, .74, .004, '#dcecf2', 0, (0, 0, -.4)) for i in range(2)]
    cyl(-1.05, 1.0, b + .25, .11, .11, .16, '#fbf8f0', 20, (0, 0, HP)); box(-.75, 1.9, b + .02, .42, .3, .02, '#ffd23a', .01); box(-.75, 1.9, b + .035, .3, .05, .01, '#1c232c', 0); box(-1.1, .5, b + .24, .26, .3, .3, '#8d99a2', .02)
    room_light(26, 'AREA', 0, 2.65, .6, 34, (1, .97, .9), 1, (0, 0, 0)); room_light(26, 'AREA', 0, 1.9, 2.2, 26, (1, .95, .9), 1, (0, 1, -1)); place()
    # --- flight deck, seen from the windscreen looking back
    place(38, 0, 0, 0); b = -1.75; g1, g2, g3 = '#7c8a90', '#66747b', '#2b343b'
    box(0, -.05, .4, 4.6, .1, 4.4, '#3c4650', 0); box(0, 1.45, b - .05, 4.6, 2.9, .1, g1, 0); box(0, 2.85, .3, 4.6, .1, 4.4, g2, 0)
    box(0, 1.2, b + .03, 1.0, 2.36, .08, '#5b6970', .03); box(0, 1.18, b + .08, .86, 2.2, .05, '#8b999f', .02); cyl(0, 1.75, b + .12, .03, .03, .04, '#141a20', 12, (HP, 0, 0)); box(.32, 1.1, b + .13, .1, .22, .06, '#c5ced4', .015)
    for s in (-1, 1):
        box(s * 1.42, 1.5, b + .06, 1.4, 2.0, .1, g3, .02)
        for r in range(11):
            for q in range(9): cyl(s * 1.42 - .56 + q * .14, .7 + r * .16, b + .13, .026, .026, .05, ['#0c1014', '#0c1014', '#e8ecee', '#f0b02e'][(r * 5 + q * 3) % 4], 8, (HP, 0, 0))
        # sloping side walls with real side windows
        box(s * 2.3, .55, .4, .12, 1.1, 4.4, g2, 0); box(s * 2.2, 2.5, .4, .3, .7, 4.4, g1, 0)
        for z, w in ((-.85, 1.0), (.4, 1.15), (1.6, .9)): box(s * 2.3, 1.62, z, .05, .96, w, '#8fd0f6', 0, emit=True)
        for z, r_, ww in ((-.9, .16, .9), (.5, .13, 1.0), (1.5, .12, .6)): box(s * 2.27, 1.34 + r_, z, .02, .16, ww * .7, '#ffffff', .05, emit=True)
        for z in (-1.42, -.26, 1.06, 2.1): box(s * 2.27, 1.62, z, .14, 1.0, .13, g3, .02)
        box(s * 2.26, 1.12, .4, .22, .1, 4.4, g3, .03); box(s * 1.95, .78, .3, .42, .1, 1.5, g3, .03); [box(s * 1.95, .84, -.2 + i * .28, .2, .03, .16, ['#8d99a2', '#f0b02e', '#8d99a2', '#5cd6ff'][i], .008) for i in range(4)]
        # sheepskin seats, headrests, belts
        x = s * .98; box(x, .5, -.35, .74, .18, .7, '#b99a6a', .06); box(x, 1.02, -.74, .74, .96, .18, '#b99a6a', .07, (-.08, 0, 0)); box(x, 1.62, -.8, .46, .26, .15, '#2b343b', .05); box(x, .22, -.4, .5, .4, .5, g3, .02); [box(x + q * .42, .78, -.4, .08, .08, .5, g3, .025) for q in (-1, 1)]
        # yoke
        rod(x, 0, .5, x, .84, .38, .045, g3, 12); box(x, .88, .37, .3, .12, .1, '#141a20', .02); [box(x + q * .2, .96, .37, .08, .26, .09, '#141a20', .025, (0, 0, -q * .3)) for q in (-1, 1)]
    # pedestal with thrust levers, radios
    box(0, .4, .0, .62, .8, 1.5, g3, .03); box(0, .82, 0, .56, .05, 1.42, '#4a565e', .01)
    for i in (-1, 1): rod(i * .09, .84, .42, i * .09, 1.08, .34, .022, '#c5ced4'); box(i * .09, 1.1, .33, .13, .08, .09, '#eef1f2', .02)
    for r in range(4):
        for q in range(5): cyl(-.2 + q * .1, .86, -.15 - r * .13, .026, .026, .04, ['#c5ced4', '#f0b02e', '#c5ced4', '#5cf08a'][(r + q) % 4], 10)
    # overhead panel
    box(0, 2.62, .15, 1.7, .1, 1.7, g3, .02, (.22, 0, 0))
    for r in range(9):
        for q in range(13): X, Zz = -.72 + q * .12, -.55 + r * .17; yy = 2.555 - (Zz - .15) * math.tan(.22); (box(X, yy, Zz, .06, .03, .06, ['#ffcf5a', '#7df0a0', '#7cd6ff'][(q + r) % 3], 0, emit=True) if (q * 7 + r * 3) % 5 == 0 else cyl(X, yy, Zz, .022, .022, .07, '#dfe6ea', 8))
    # glareshield edge, seen from behind at the bottom of the picture
    box(0, .5, 1.45, 4.3, .5, .3, '#2b343b', .08); box(0, .78, 1.4, 4.3, .07, .5, '#38444d', .03)
    room_light(38, 'AREA', 0, 2.3, 2.5, 80, (.92, .97, 1), 2.4, (0, 1.1, -1)); room_light(38, 'AREA', 0, 2.4, -.6, 14, (1, .93, .8), .8, (0, 0, -.6)); [room_light(38, 'AREA', s * 2.15, 1.7, .4, 26, (.8, .92, 1), 1.3, (0, .8, 0)) for s in (-1, 1)]; place()
    world('#cfe2f2', .5)

{'town': town, 'market': market, 'cafe': cafe, 'theatre': theatre, 'house': house, 'police': police, 'cabin': cabin}[NAME]()
__file__ = os.path.join(HERE, 'sets.py'); OUT = os.path.join(HERE, 'sets'); os.makedirs(OUT, exist_ok=True)
exec(compile(SRC[SRC.index('\n', CUT + 1):], 'bake', 'exec'), globals())
