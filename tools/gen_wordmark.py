#!/usr/bin/env python3
"""The KennyDE wordmark in Kenny Sans, in brushed platinum.

    python3 tools/gen_wordmark.py [out.png]

Drawn at 4x and scaled down, so the edges stay clean. The metal is a vertical chrome
gradient (bright top, a darker band through the middle, a bright lower rim) with a fine
brushed grain and a soft shadow underneath, to sit on the dark gemstone glass.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "logo", "kennyde-wordmark.png")
FONT = os.path.join(ROOT, "fonts", "kenny-sans", "KennySans-Regular.ttf")
TEXT = "KennyDE"
K = 4                      # supersampling
SIZE = 112 * K             # font size: the word spans the logo's width
TRACK = 0.10               # extra letter spacing, in ems
PAD = 36 * K

font = ImageFont.truetype(FONT, SIZE)
asc, desc = font.getmetrics()
adv = [font.getlength(c) for c in TEXT]
track = TRACK * SIZE
width = sum(adv) + track * (len(TEXT) - 1)
W, H = int(width + 2 * PAD), int(asc + desc + 2 * PAD)

mask = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(mask)
x = PAD
for c, a in zip(TEXT, adv):
    d.text((x, PAD), c, font=font, fill=255)
    x += a + track
m = np.asarray(mask, np.float32) / 255
rows = np.where(m.max(axis=1) > 0)[0]
cap_top = PAD + asc - font.getbbox("K")[3] + font.getbbox("K")[1]   # top of the capitals
cap_top = PAD + font.getbbox("K")[1]
base = PAD + font.getbbox("K")[3]

# chrome gradient by height within the capitals
t = (np.arange(H, dtype=np.float32) - cap_top) / max(1, base - cap_top)
stops = [(-0.4, 0.80), (0.0, 0.98), (0.30, 0.90), (0.52, 0.62), (0.62, 0.70), (0.85, 0.95), (1.0, 0.84), (1.6, 0.70)]
ts, vs = zip(*stops)
lum = np.interp(t, ts, vs)[:, None] * np.ones((1, W), np.float32)
rng = np.random.default_rng(7)
grain = Image.fromarray((rng.random((H // 2, W // 8)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
lum = lum + (np.asarray(grain, np.float32) / 255 - 0.5) * 0.05
tint = np.array([0.93, 0.95, 1.00], np.float32)             # a cool platinum
rgb = np.clip(lum[..., None] * tint * 255, 0, 255)

# soft shadow under the letters
sh = mask.filter(ImageFilter.GaussianBlur(10 * K))
sh = np.roll(np.asarray(sh, np.float32) / 255, 6 * K, axis=0) * 0.55

alpha = np.clip(m + sh * (1 - m), 0, 1)
col = (rgb * m[..., None]) / np.maximum(alpha[..., None], 1e-6)   # shadow is black
out = np.dstack([col, alpha * 255]).astype(np.uint8)
im = Image.fromarray(out, "RGBA").resize((W // K, H // K), Image.LANCZOS)
im = im.crop(im.getbbox())
im.save(OUT)
print(OUT, im.size)
