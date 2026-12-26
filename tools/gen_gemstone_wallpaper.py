#!/usr/bin/env python3
"""Kenny Gemstone wallpaper: the KennyDE logo and wordmark on dark glass.

Everything is drawn in floating point and dithered once at the end, so the glow fades without
bands. The glass is a few faint diagonal sheens, a fine frosted grain and darker edges. The
bottom quarter (where the dock sits) fades to pure black.

    python3 tools/gen_gemstone_wallpaper.py [WIDTHxHEIGHT] [out.jpg]
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 2560, 1600
if len(sys.argv) > 1:
    W, H = (int(v) for v in sys.argv[1].lower().split("x"))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "backgrounds", f"kennyde-gemstone-{W}x{H}.jpg")
S = H / 1600                                   # everything below is laid out for 2560x1600
rng = np.random.default_rng(1225)

y, x = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = W / 2, 671 * S                        # centre of the logo


def gauss(d, sigma):
    return np.exp(-0.5 * (d / sigma) ** 2)


def add(img, mask, rgb):
    img += mask[..., None] * np.asarray(rgb, np.float32)


# ---- base: deep blue-black, a touch lighter at the top ----
t = np.clip(y / (1000 * S), 0, 1)[..., None]
img = (np.array([8, 11, 19], np.float32) * (1 - t) + np.array([4, 5, 10], np.float32) * t)

# ---- the glow: wide, soft, blue at the heart with violet and teal at the sides ----
r = np.hypot((x - cx) / (1.35 * S), (y - cy) / S)
add(img, gauss(r, 430), (5, 11, 26))                              # broad blue
add(img, gauss(r, 190), (5, 10, 24))                              # brighter heart
add(img, gauss(np.hypot((x - cx - 150 * S) / (1.3 * S), (y - cy - 90 * S) / S), 300), (9, 3, 16))   # violet
add(img, gauss(np.hypot((x - cx + 170 * S) / (1.3 * S), (y - cy + 70 * S) / S), 280), (1, 8, 11))    # teal

# ---- glass: diagonal sheens (one broad, two thin), lit from the upper left ----
ang = np.deg2rad(-31)
d = (x * np.sin(ang) + y * np.cos(ang)) / S    # distance across the sheen direction
d0 = -60.0                                     # where the broad sheen crosses
fall = np.clip(1 - np.hypot(x - 0.3 * W, y - 0.25 * H) / (1.25 * W), 0, 1) ** 1.5   # fades away from the light
add(img, gauss(d - d0, 230) * fall, (9, 11, 15))
add(img, gauss(d - d0 - 330, 26) * fall, (6, 8, 11))
add(img, gauss(d - d0 - 390, 7) * fall, (5, 6, 8))
add(img, gauss(d - d0 + 520, 60) * fall, (3, 4, 6))

# ---- edges a little darker, like the rim of a pane ----
v = np.hypot((x - cx) / (W * 0.62), (y - H * 0.45) / (H * 0.70))
img *= np.clip(1 - 0.38 * v ** 2, 0, 1)[..., None]

# ---- frosted grain: very fine, very faint, slightly smoothed so it reads as surface, not noise ----
g = rng.standard_normal((H, W)).astype(np.float32)
g = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 0) + np.roll(g, -1, 1)) / 5
img += (g * 0.9 * (0.4 + img.mean(2) / 40))[..., None]

# ---- fade to pure black over the dock area (bottom quarter) ----
f = np.clip((1200 * S - y) / (220 * S), 0, 1)
f = f * f * (3 - 2 * f)
img *= f[..., None]


# ---- logo and wordmark ----
def paste(img, path, scale, left, top):
    im = Image.open(path).convert("RGBA")
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    h, w = a.shape[:2]
    l, tp = round(left), round(top)
    sub = img[tp:tp + h, l:l + w]
    sub[:] = sub * (1 - a[..., 3:]) + a[..., :3] * 255 * a[..., 3:]


paste(img, os.path.join(ROOT, "logo", "kennyde-logo.png"), 0.4 * S, cx - 205 * S, 465 * S)
paste(img, os.path.join(ROOT, "logo", "kennyde-wordmark.png"), S, cx - 190 * S, 898 * S)

# ---- dither once, then the dock area exactly black ----
img += 1.25 * (rng.random((H, W, 3), np.float32) - rng.random((H, W, 3), np.float32))
out = np.clip(np.round(img), 0, 255).astype(np.uint8)
out[int(np.ceil(1200 * S)):] = 0
Image.fromarray(out).save(OUT, quality=95, subsampling=0)
print(OUT)
