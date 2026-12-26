#!/usr/bin/env python3
"""Set lines of text with the chosen letters, to see them together.

    python3 sample.py -o out.png "LINE ONE" "Line two" ...
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyphs as G  # noqa: E402

BG, INK = (10, 12, 20), (228, 234, 246)
SPACE = 320


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lines", nargs="+")
    ap.add_argument("-o", default="/tmp/kenny-sans-sample.png")
    ap.add_argument("--scale", type=float, default=0.09)
    a = ap.parse_args()
    sc = a.scale
    cache = {}
    widths = []
    for ln in a.lines:
        x = 0
        for ch in ln:
            if ch == " ":
                x += SPACE
            elif (ch, "") in G.GLYPHS:
                if ch not in cache:
                    cache[ch] = G.GLYPHS[(ch, "")]()
                x += cache[ch][0] + 2 * G.SB
        widths.append(x)
    lh = (G.ASC - G.DESC) * sc * 1.35
    img = Image.new("RGB", (int(max(widths) * sc) + 60, int(lh * len(a.lines)) + 40), BG)
    dr = ImageDraw.Draw(img)
    y = 20 + G.ASC * sc
    for ln in a.lines:
        x = 30
        for ch in ln:
            if ch == " ":
                x += SPACE * sc
                continue
            if (ch, "") not in G.GLYPHS:
                continue
            w, geom = cache[ch]
            ox = x + G.SB * sc
            polys = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
            for p in polys:
                if p.geom_type != "Polygon" or p.is_empty:
                    continue
                tr = lambda pts: [(ox + px * sc, y - py * sc) for px, py in pts]
                dr.polygon(tr(p.exterior.coords), fill=INK)
                for hole in p.interiors:
                    dr.polygon(tr(hole.coords), fill=BG)
            x += (w + 2 * G.SB) * sc
        y += lh
    img.save(a.o)
    print(a.o)


if __name__ == "__main__":
    main()
