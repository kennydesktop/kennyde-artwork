#!/usr/bin/env python3
"""Show one letter for review: our drafts (capital and lowercase options) with guide lines,
and optionally the reference font's letter beside them.

    python3 preview.py A [--ref /path/to/reference.otf] [-o out.png]
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyphs as G  # noqa: E402

BG, INK, GUIDE, LABEL, REFINK = (10, 12, 20), (228, 234, 246), (40, 60, 95), (61, 130, 230), (120, 130, 150)
SCALE = 0.34          # pixels per font unit
TOP = G.ASC + 60
BOT = G.DESC - 40


def draw_geom(dr, geom, ox, oy):
    polys = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    for p in polys:
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        tr = lambda pts: [(ox + x * SCALE, oy - y * SCALE) for x, y in pts]
        dr.polygon(tr(p.exterior.coords), fill=INK)
        for hole in p.interiors:
            dr.polygon(tr(hole.coords), fill=BG)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("letter")
    ap.add_argument("--ref")
    ap.add_argument("-o", default=None)
    a = ap.parse_args()
    up, lo = a.letter.upper(), a.letter.lower()
    items = [(k, fn) for k, fn in G.GLYPHS.items() if k[0] in (up, lo)]
    items.sort(key=lambda kv: (kv[0][0].islower(), kv[0][1]))
    cells = []
    for (ch, var), fn in items:
        w, geom = fn()
        cells.append((f"{ch}" + (f"  ({var})" if var else ""), w, geom))
    H = int((TOP - BOT) * SCALE) + 90
    W = int(sum((w + 2 * G.SB) * SCALE + 40 for _, w, _ in cells)) + 40
    ref_font = None
    if a.ref:
        ref_font = ImageFont.truetype(a.ref, int(G.CAP * SCALE / 0.6))      # reference cap height matched
        W += 2 * int(ref_font.getlength(up) + 60) + 40
    img = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(img)
    base = 50 + int(TOP * SCALE)
    for yv in (0, G.XH, G.CAP, G.DESC):
        dr.line([(0, base - yv * SCALE), (W, base - yv * SCALE)], fill=GUIDE, width=1)
    try:
        lf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    except OSError:
        lf = ImageFont.load_default()
    x = 30
    for label, w, geom in cells:
        draw_geom(dr, geom, x + G.SB * SCALE, base)
        dr.text((x, 12), label, font=lf, fill=LABEL)
        x += int((w + 2 * G.SB) * SCALE) + 40
    if ref_font:
        dr.text((x, 12), "reference (Punoer)", font=lf, fill=REFINK)
        asc = ref_font.getbbox("H")[3]
        for ch in (up, lo):
            dr.text((x, base - asc), ch, font=ref_font, fill=REFINK)
            x += int(ref_font.getlength(ch)) + 50
    out = a.o or f"/tmp/letter-{up}.png"
    img.save(out)
    print(out)


if __name__ == "__main__":
    main()
