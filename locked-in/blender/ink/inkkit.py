"""Engraved-ink 3D renderer for LOCKED IN.
Sculpt with signed-distance fields -> Blender ray-traces geometry passes (position, normal, id, sun) at 1 sample
-> numpy inks the frame: flat drawn colour, tapering hatching in the shade, contour lines, paper grain.
"""
import bpy, math, os, tempfile, numpy as np, cairo, OpenEXR
from mathutils import Matrix, Vector
from skimage.measure import marching_cubes
from scipy.interpolate import PchipInterpolator
from scipy import ndimage as ndi

INK = np.array([.075, .06, .065], np.float32)
def rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)

# ------------------------------------------------------------------ SDF toolbox
class G:
    """evaluation grid"""
    def __init__(s, lo, hi, h):
        s.lo, s.h = np.array(lo, np.float32), h
        ax = [np.arange(a, b + h, h, dtype=np.float32) for a, b in zip(lo, hi)]
        s.x, s.y, s.z = np.meshgrid(*ax, indexing='ij', sparse=True)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def ell(g, c, r, rot=0):
    x, y, z = g.x - c[0], g.y - c[1], g.z - c[2]
    if rot: cs, sn = math.cos(rot), math.sin(rot); x, z = x * cs + z * sn, -x * sn + z * cs
    k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-6
    k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + 1e-6
    return k0 * (k0 - 1) / k1
def cap(g, a, b, ra, rb):
    a, b = np.array(a, np.float32), np.array(b, np.float32); d = b - a; L = float(d @ d)
    t = np.clip(((g.x - a[0]) * d[0] + (g.y - a[1]) * d[1] + (g.z - a[2]) * d[2]) / L, 0, 1)
    return np.sqrt((g.x - a[0] - t * d[0]) ** 2 + (g.y - a[1] - t * d[1]) ** 2 + (g.z - a[2] - t * d[2]) ** 2) - (ra + (rb - ra) * t)
def box(g, c, b, r):
    q = [np.abs(v - o) - (s - r) for v, o, s in zip((g.x, g.y, g.z), c, b)]
    out = np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)); return out + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
def prof(g, w, yf, yb, top, bot, p=2.3):
    """body lofted from front silhouette w(z) and side silhouettes yf(z), yb(z); top/bot=(start,end) of the rounded caps"""
    z = g.z; f = lambda pts: PchipInterpolator(*zip(*sorted(pts)))(np.clip(z, min(q[0] for q in pts), max(q[0] for q in pts))).astype(np.float32)
    c = np.sqrt(np.clip(1 - np.clip((z - top[0]) / (top[1] - top[0]), 0, 1) ** 2, 1e-4, 1)) * np.sqrt(np.clip(1 - np.clip((bot[0] - z) / (bot[0] - bot[1]), 0, 1) ** 2, 1e-4, 1))
    W, F, B = f(w), f(yf), f(yb); yc = (F + B) / 2; D = (B - F) / 2 * c; W = W * c
    d = ((np.abs(g.x / W) ** p + np.abs((g.y - yc) / D) ** p) ** (1 / p) - 1) * np.minimum(W, D)
    return np.maximum(d, np.maximum(z - top[1], bot[1] - z)).astype(np.float32)
def mesh(g, f):
    v, t, n, _ = marching_cubes(np.asarray(f, np.float32), 0.0, spacing=(g.h,) * 3); return v + g.lo, t[:, ::-1]

# ------------------------------------------------------------------ vector drawing (cairo) mapped on the forms
class Art:
    """drawing surface in object units: x to the right, z up"""
    def __init__(s, x0, x1, z0, z1, base, ppu=420):
        s.e = (x0, x1, z0, z1); s.ppu = ppu; s.w, s.h = int((x1 - x0) * ppu), int((z1 - z0) * ppu)
        s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, s.w, s.h); c = s.c = cairo.Context(s.sf)
        c.scale(ppu, -ppu); c.translate(-x0, -z1); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(*map(float, rgb(base))); c.paint()
    def col(s, h, a=1): s.c.set_source_rgba(*map(float, INK if h is None else rgb(h)), a)
    @staticmethod
    def smooth(pts, n=28, closed=False):
        P = np.array(pts, float); m = len(P)
        if m < 3 and not closed: return P[0] + (P[-1] - P[0]) * np.linspace(0, 1, n)[:, None]
        out = []; rng = range(m if closed else m - 1)
        for i in rng:
            if closed: a, b, c, d = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
            else: b, c = P[i], P[i + 1]; a = P[i - 1] if i else 2 * b - c; d = P[i + 2] if i + 2 < m else 2 * c - b
            t = np.linspace(0, 1, n, endpoint=False)[:, None]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
        if not closed: out.append(P[-1:])
        return np.concatenate(out)
    def path(s, q, close=True):
        s.c.new_path(); s.c.move_to(*q[0]); [s.c.line_to(*p) for p in q[1:]]
        if close: s.c.close_path()
    def fill(s, pts, h, line=0, curved=True, a=1):
        q = s.smooth(pts, closed=True) if curved else np.array(pts, float); s.path(q); s.col(h, a)
        if line: s.c.fill_preserve(); s.col(None); s.c.set_line_width(line); s.c.stroke()
        else: s.c.fill()
    def ink(s, pts, w=.018, t0=.15, t1=.15, h=None, a=1, curved=True):
        """brush stroke: swells in the middle, tapers to t0/t1 of the width at its ends"""
        q = s.smooth(pts) if curved else s.smooth(pts, 2) if len(pts) > 2 else s.smooth(pts)
        d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; nrm = np.stack([-d[:, 1], d[:, 0]], 1)
        u = np.linspace(0, 1, len(q)); ww = w / 2 * np.minimum(t0 + (1 - t0) * np.clip(u / .4, 0, 1) ** .7, t1 + (1 - t1) * np.clip((1 - u) / .4, 0, 1) ** .7)
        s.path(np.concatenate([q + nrm * ww[:, None], (q - nrm * ww[:, None])[::-1]])); s.col(h, a); s.c.fill()
    def dot(s, x, z, r, h=None, rz=None, line=0):
        s.c.save(); s.c.translate(x, z); s.c.scale(r, rz or r); s.c.new_path(); s.c.arc(0, 0, 1, 0, 2 * math.pi); s.c.restore(); s.col(h)
        if line: s.c.fill_preserve(); s.col(None); s.c.set_line_width(line); s.c.stroke()
        else: s.c.fill()
    def arr(s):
        s.sf.flush(); a = np.ndarray((s.h, s.w, 4), np.uint8, s.sf.get_data(), strides=(s.h and s.sf.get_stride(), 4, 1)); return a[..., 2::-1].astype(np.float32) / 255
    def sampler(s, back=None, ycut=None):
        a = s.arr(); x0, x1, z0, z1 = s.e; b = None if back is None else rgb(back)
        def fn(p, n):
            u = (p[:, 0] - x0) * s.ppu - .5; v = (z1 - p[:, 2]) * s.ppu - .5
            o = np.stack([ndi.map_coordinates(a[..., k], [v, u], order=1, mode='nearest') for k in range(3)], 1)
            if b is not None: o[p[:, 1] > ycut] = b
            return o
        return fn
def flat(h):
    c = rgb(h); return lambda p, n: np.broadcast_to(c, (len(p), 3))

# ------------------------------------------------------------------ scene
class Scene:
    def __init__(s):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.parts = [None]
        m = bpy.data.materials.new('w'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, 1, 1, 1); b.inputs['Roughness'].default_value = 1
        b.inputs['Specular IOR Level'].default_value = 0; s.m = m; s.light((.62, -.80, .66))
    def light(s, L):
        s.L = np.array(L, np.float32) / np.linalg.norm(L)
        for o in [o for o in s.sc.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
        d = bpy.data.lights.new('sun', 'SUN'); d.energy = math.pi; d.angle = 0; o = bpy.data.objects.new('sun', d); s.sc.collection.objects.link(o)
        o.rotation_euler = Vector([-v for v in s.L.tolist()]).to_track_quat('-Z', 'Y').to_euler()
    def add(s, vf, M, colour, hatch=1.0, line=1.0, group=None, smooth=True, bend=1.0):
        """hatch: shade amount multiplier; line: contour weight; parts in the same group get no id-line between them"""
        v, f = vf; me = bpy.data.meshes.new('p'); me.from_pydata(v.tolist() if hasattr(v, 'tolist') else v, [], f.tolist() if hasattr(f, 'tolist') else f); me.materials.append(s.m)
        me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); o = bpy.data.objects.new('p', me); s.sc.collection.objects.link(o)
        o.matrix_world = M; i = len(s.parts); o.pass_index = i
        s.parts.append(dict(ob=o, fn=colour, hatch=hatch, line=line, group=group if group is not None else i, Mi=np.array(M.inverted(), np.float32), R=np.array(M.to_3x3().normalized(), np.float32), bend=bend)); return i
    def block(s, c, b, colour, M=Matrix(), **k):
        v = [(c[0] + x * b[0], c[1] + y * b[1], c[2] + z * b[2]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return s.add((v, f), M, flat(colour) if isinstance(colour, str) else colour, smooth=False, **k)
    def camera(s, loc, tgt, lens, w, h, ss=2):
        cd = bpy.data.cameras.new('c'); cd.lens = lens; cd.sensor_fit = 'HORIZONTAL'; o = bpy.data.objects.new('c', cd); s.sc.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.clip_end = 500; s.sc.camera = o; s.cam = np.array(loc, np.float32); s.size = (w, h, ss)
    def passes(s):
        sc = s.sc; w, h, ss = s.size; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; c.max_bounces = 0
        c.pixel_filter_type = 'BOX'; c.filter_width = .01; r.resolution_x, r.resolution_y, r.resolution_percentage = w * ss, h * ss, 100
        vl = sc.view_layers[0]; vl.use_pass_position = vl.use_pass_normal = vl.use_pass_object_index = vl.use_pass_diffuse_direct = vl.use_pass_diffuse_color = True
        im = r.image_settings
        try: im.media_type = 'MULTI_LAYER_IMAGE'
        except Exception: pass
        im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; im.exr_codec = 'NONE'
        fn = os.path.join(tempfile.gettempdir(), f'ink_{os.getpid()}.exr'); r.filepath = fn; r.use_file_extension = False
        bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
        ex = OpenEXR.File(fn, separate_channels=True); ch = {k: v for pt in ex.parts for k, v in pt.channels.items()}; os.remove(fn)
        if os.environ.get('INKDBG'): print('CHANS', list(ch))
        def get(nm, comps):
            out = []
            for cc in comps:
                k = next(k for k in ch if k.endswith(f'{nm}.{cc}')); out.append(ch[k].pixels)
            return np.stack(out, -1).astype(np.float32) if len(out) > 1 else out[0].astype(np.float32)
        return get('Position', 'XYZ'), get('Normal', 'XYZ'), np.rint(get('Object Index', 'X')).astype(np.int32), get('Diffuse Direct', 'RGB')[..., 0]
    def render(s, out, bg='#dcd8bd', period=7.4, angle=52, weight=3.4, night=0.0):
        P, N, I, D = s.passes(); w, h, ss = s.size; H, W = I.shape; bgc = rgb(bg)
        n = N / (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9); depth = np.linalg.norm(P - s.cam, axis=-1); depth[I == 0] = 1e4
        col = np.empty((H, W, 3), np.float32); col[:] = bgc; hm = np.zeros((H, W), np.float32); lw = np.ones((H, W), np.float32); bm = np.ones((H, W), np.float32); grp = np.zeros((H, W), np.int32)
        for i in np.unique(I):
            if i == 0: continue
            q = s.parts[i]; k = I == i; p = P[k]; lp = p @ q['Mi'][:3, :3].T + q['Mi'][:3, 3]
            col[k] = q['fn'](lp, n[k] @ q['R']); hm[k] = q['hatch']; lw[k] = q['line']; bm[k] = q['bend']; grp[k] = q['group']
        # ---- tone: form shade that ramps in, plus flat cast shadow
        ndl = n @ s.L; form = np.clip((.30 - ndl) / .75, 0, 1) ** .8
        cast = ((ndl > .10) & (D < .35 * ndl)).astype(np.float32); cast = ndi.median_filter(cast, 3 * ss // 2 * 2 + 1) if ss > 1 else cast
        for v in (1, 0):                                                                # drop specks: they read as dirt
            lab, m = ndi.label(cast == v)
            if m: sz = np.bincount(lab.ravel()); sz[0] = 1 << 30; cast[(sz < (15 * ss * w / 1080) ** 2)[lab]] = 1 - v
        cast = ndi.gaussian_filter(cast, .9 * ss)
        rim = np.clip(1 - np.abs(np.einsum('ijk,ijk->ij', n, (s.cam - P) / depth[..., None])), 0, 1) ** 5 * (ndl < .55)
        d = np.maximum(form, cast * .60) + rim * .16; d = np.clip(d, 0, 1) * hm
        if night: d = np.clip(d + night * hm, 0, 1)
        # ---- hatching: diagonal engraving lines that bend round the form and swell with the shade
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rng = np.random.default_rng(3)
        wob = ndi.zoom(rng.standard_normal((H // (40 * ss) + 3, W // (40 * ss) + 3)).astype(np.float32), 40 * ss, order=3)[:H, :W]
        a = math.radians(angle); per = period * ss * w / 1080
        sg = 9 * ss * w / 1080; bend = ndi.gaussian_filter(n[..., 2], sg) * 2.2 - ndi.gaussian_filter(n[..., 0], sg) * 1.6
        ph = (xx * math.cos(a) + yy * math.sin(a)) / per + bend * (I > 0) * bm + wob * .10
        tri = np.abs((ph % 1) - .5) * 2                                                 # 0 at line centre .. 1 between lines
        width = np.where(d > .03, .10 + .80 * d, 0); g = np.maximum(np.hypot(*np.gradient(ph)), 1e-3) * 2; g = np.minimum(g, 1.2)
        ht = np.clip((width - tri) / g + .5, 0, 1) * (d > .03)
        # ---- contours from id, depth and crease discontinuities
        e = np.zeros((H, W), bool)
        for ax in (0, 1):
            sl = [slice(None)] * 2; sr = [slice(None)] * 2; sl[ax] = slice(None, -1); sr[ax] = slice(1, None); sl, sr = tuple(sl), tuple(sr)
            dz = np.abs(depth[sl] - depth[sr]); slope = 1 - np.abs(np.einsum('ijk,ijk->ij', n, (s.cam - P) / depth[..., None]))[sl]
            t = (grp[sl] != grp[sr]) & (lw[sl] * lw[sr] > 0) | ((I[sl] != I[sr]) & (dz > .12)) | (dz > .10 + .10 * slope) & (I[sl] > 0)
            t |= (np.einsum('ijk,ijk->ij', n[sl], n[sr]) < .62) & (I[sl] == I[sr])
            e[sl] |= t
        e = ndi.binary_opening(ndi.binary_dilation(e, iterations=1), iterations=1) | e
        dist = ndi.distance_transform_edt(~e); r = weight * ss * w / 1080 / 2 * (1 + .30 * wob); ln = np.clip(r - dist + .5, 0, 1)
        # ---- print: ink on paper
        col = col * (1 - .10 * np.clip(d, 0, 1))[..., None]
        k = 1 - (1 - ht * .90) * (1 - ln); img = col * (1 - k[..., None]) + INK * k[..., None]
        img = img.reshape(h, ss, w, ss, 3).mean((1, 3)); s.idmap = I[::ss, ::ss]
        gr = ndi.gaussian_filter(rng.standard_normal((h, w)), .7) * .022 + ndi.gaussian_filter(rng.standard_normal((h, w)), 5) * .10
        img = np.clip(img * (1 + gr[..., None]), 0, 1)
        from PIL import Image
        im = Image.fromarray((img * 255).astype(np.uint8)); im.save(out) if out else None; return im
