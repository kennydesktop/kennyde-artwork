#!/usr/bin/env python3
"""Kenny Gemstone wallpaper: the KennyDE logo and wordmark on dark glass.

Everything is drawn in floating point and dithered once at the end, so the glow fades without
bands. The glass is a few faint diagonal sheens, a fine frosted grain and darker edges. It
fades to pure black toward the bottom (the dock area), black from 7/8 of the way down.

    python3 tools/gen_gemstone_wallpaper.py [WIDTHxHEIGHT] [out.png]

Saved as PNG on purpose: JPEG smears the dither and the glow's rings come back.
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 2560, 1600
if len(sys.argv) > 1:
    W, H = (int(v) for v in sys.argv[1].lower().split("x"))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "backgrounds", f"kennyde-gemstone-{W}x{H}.png")
S = H / 1600                                   # everything below is laid out for 2560x1600
rng = np.random.default_rng(1225)

y, x = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = W / 2, 671 * S                        # centre of the logo
BIG = 1.5                                      # logo + wordmark size (1.0 = the first version)


def gauss(d, sigma):
    return np.exp(-0.5 * (d / sigma) ** 2)


def add(img, mask, rgb):
    img += mask[..., None] * np.asarray(rgb, np.float32)


# ---- base: deep blue-black, a touch lighter at the top ----
def to_lin(v):
    v = np.asarray(v, np.float32) / 255
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def to_srgb(v):
    v = np.clip(v, 0, 1)
    return 255 * np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


t = np.clip(y / (1000 * S), 0, 1)[..., None]
t = t * t * (3 - 2 * t)
lin = to_lin([8, 11, 19]) * (1 - t) + to_lin([4, 5, 10]) * t

# ---- the glow: ONE smooth falloff (no stacked layers, so no rings), worked out in linear light.
# Its colour turns slowly around the logo: teal to the upper left, violet to the lower right.
r = np.hypot((x - cx) / (1.4 * S), (y - cy) / S)
glow = (1 + (r / (240 * (1 + (BIG - 1) * 0.5))) ** 2) ** -1.15   # the glow grows with the logo, a bit less
th = np.arctan2(y - cy, x - cx)
violet = (0.5 + 0.5 * np.cos(th - np.deg2rad(35))) ** 2
teal = (0.5 + 0.5 * np.cos(th - np.deg2rad(215))) ** 2
col = (np.array([0.018, 0.045, 0.165], np.float32)
       + violet[..., None] * np.array([0.030, -0.008, 0.020], np.float32)
       + teal[..., None] * np.array([-0.008, 0.018, 0.000], np.float32))
lin = lin + glow[..., None] * col
img = to_srgb(lin).astype(np.float32)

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
f = np.clip((1400 * S - y) / (420 * S), 0, 1)
f = f * f * (3 - 2 * f)
img *= f[..., None]


# ---- logo and wordmark ----
def paste(img, path, scale, left, top):
    im = Image.open(path).convert("RGBA")
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    if left is None:                            # centred
        left = cx - im.width / 2
    a = np.asarray(im, np.float32) / 255
    h, w = a.shape[:2]
    l, tp = round(left), round(top)
    sub = img[tp:tp + h, l:l + w]
    sub[:] = sub * (1 - a[..., 3:]) + a[..., :3] * 255 * a[..., 3:]


paste(img, os.path.join(ROOT, "logo", "kennyde-logo.png"), 0.4 * BIG * S, cx - 205 * BIG * S, cy - 206 * BIG * S)
paste(img, os.path.join(ROOT, "logo", "kennyde-wordmark.png"), BIG * S / 2, None, cy + 234 * BIG * S)   # Kenny Sans (drawn at 2x), centred

# ---- dither once, then the dock area exactly black ----
img += 1.25 * (rng.random((H, W, 3), np.float32) - rng.random((H, W, 3), np.float32))
out = np.clip(np.round(img), 0, 255).astype(np.uint8)
out[int(np.ceil(1400 * S)):] = 0
Image.fromarray(out).save(OUT, compress_level=9)
print(OUT)
