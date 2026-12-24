"""Compose the ink look from the Blender passes: flat colour + object-ID outlines + shade hatching + paper grain.

Usage: python compose_ink.py <render_dir>
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

D = sys.argv[1]
INK = np.array([0x13, 0x0F, 0x11], dtype=np.float32)
BG = np.array([0x17, 0x13, 0x1A], dtype=np.float32)
rng = np.random.default_rng(7)


def load(name):
    return np.asarray(Image.open(f"{D}/{name}.png").convert("RGB")).astype(np.float32)


def smooth_noise(shape, sigma):
    n = ndi.gaussian_filter(rng.standard_normal(shape).astype(np.float32), sigma)
    n -= n.min()
    return n / max(n.max(), 1e-6)


def compose(view):
    flat = load(f"flat_{view}")
    ids = load(f"id_{view}")
    shade = load(f"shade_{view}").mean(axis=2) / 255.0
    h, w, _ = flat.shape

    obj = np.abs(flat - BG).max(axis=2) > 8
    obj = ndi.binary_opening(obj, iterations=1)

    # Outlines from object-ID boundaries (internal) and the silhouette (heavier)
    idb = np.zeros((h, w), bool)
    for ax in (0, 1):
        d = np.abs(np.diff(ids, axis=ax)).max(axis=2) > 6
        if ax == 0:
            idb[:-1] |= d
            idb[1:] |= d
        else:
            idb[:, :-1] |= d
            idb[:, 1:] |= d
    sil = obj & ~ndi.binary_erosion(obj, iterations=2)
    inner = idb & obj & ~sil

    taper = 0.55 + 0.9 * smooth_noise((h, w), 45)  # thickness swells and thins along the line
    d_sil = ndi.distance_transform_edt(~sil)
    d_in = ndi.distance_transform_edt(~inner)
    line = np.clip(3.6 * taper - d_sil + 0.5, 0, 1)
    line = np.maximum(line, np.clip(2.1 * taper - d_in + 0.5, 0, 1))

    # Hatching only in the shade: ~52 degrees, ~8 px apart, thicker where darker, bending with the form
    dark = np.clip((0.8 - shade) / 0.55, 0, 1) * obj
    bend = ndi.gaussian_filter(shade, 7) * 5.0
    ang = np.deg2rad(52)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx * np.cos(ang) + yy * np.sin(ang)) / 8.0 + bend
    dist_px = np.abs(((u + 0.5) % 1.0) - 0.5) * 8.0
    width = 0.9 + 3.6 * dark
    hatch = np.clip(width / 2 - dist_px + 0.5, 0, 1) * (dark > 0.04) * obj

    img = flat.copy()
    for cov in (hatch, line):
        img = img * (1 - cov[..., None]) + INK * cov[..., None]

    # Subtle paper grain
    grain = ndi.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 0.8) * 5.0
    img = np.clip(img + grain[..., None], 0, 255)
    out = Image.fromarray(img.astype(np.uint8))
    out.save(f"{D}/ink_{view}.png")
    return out


views = ["front", "three_quarter", "side", "face"]
imgs = [compose(v) for v in views]
th = 960
tiles = [im.resize((int(im.width * th / im.height), th), Image.LANCZOS) for im in imgs]
sheet = Image.new("RGB", (sum(t.width for t in tiles), th), (0x17, 0x13, 0x1A))
x = 0
for t in tiles:
    sheet.paste(t, (x, 0))
    x += t.width
sheet.save(f"{D}/../ferdie_ink_sheet.png")
print("sheet", sheet.size)
