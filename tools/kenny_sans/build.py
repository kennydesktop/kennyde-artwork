#!/usr/bin/env python3
"""Build Kenny Sans TTFs from glyphs.py.

    python3 build.py            -> ../../fonts/kenny-sans/KennySans-{Regular,Bold}.ttf
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "fonts", "kenny-sans")
FAMILY = "Kenny Sans"
WEIGHTS = {"Regular": (124, 400), "Bold": (156, 700)}
# Bold gets wider letters and more room between them, so the heavier strokes do not crowd
WIDEN = {"Regular": (1.0, 0), "Bold": (1.06, 22)}
SPACE = 320


def build(style, wclass):
    sys.path.insert(0, HERE)
    import glyphs as G
    from fontTools.agl import UV2AGL
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from shapely.geometry.polygon import orient

    chars = sorted({c for (c, v) in G.GLYPHS if v == "" and len(c) == 1})
    names = {c: UV2AGL.get(ord(c), f"uni{ord(c):04X}") for c in chars}
    order = [".notdef", "space"] + [names[c] for c in chars]
    fb = FontBuilder(G.UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    cmap = {ord(c): names[c] for c in chars}
    cmap[32] = "space"
    cmap[0xA0] = "space"
    fb.setupCharacterMap(cmap)

    glyphs, hm = {}, {}
    placed = {}
    pen = TTGlyphPen(None)
    pen.moveTo((60, 0)); pen.lineTo((60, G.CAP)); pen.lineTo((440, G.CAP)); pen.lineTo((440, 0)); pen.closePath()
    pen.moveTo((140, 80)); pen.lineTo((360, 80)); pen.lineTo((360, G.CAP - 80)); pen.lineTo((140, G.CAP - 80)); pen.closePath()
    glyphs[".notdef"] = pen.glyph(); hm[".notdef"] = (500, 60)
    glyphs["space"] = TTGlyphPen(None).glyph(); hm["space"] = (SPACE, 0)

    for c in chars:
        w, g = G.GLYPHS[(c, "")]()
        kx, extra = WIDEN[style]
        if kx != 1.0:
            from shapely import affinity
            g = affinity.scale(g, kx, 1, origin=(0, 0))
            w = w * kx
        sb = G.SB + extra
        g = g.buffer(0).simplify(0.4)
        pen = TTGlyphPen(None)
        polys = [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
        xmin = None
        for p in polys:
            p = orient(p, sign=-1.0)          # TrueType: outer clockwise
            for ring in [p.exterior] + list(p.interiors):
                pts = [(round(x + sb), round(y)) for x, y in ring.coords[:-1]]
                pts = [pt for i, pt in enumerate(pts) if pt != pts[i - 1]]
                if len(pts) < 3:
                    continue
                xmin = min([xmin] + [x for x, _ in pts]) if xmin is not None else min(x for x, _ in pts)
                pen.moveTo(pts[0])
                for pt in pts[1:]:
                    pen.lineTo(pt)
                pen.closePath()
        glyphs[names[c]] = pen.glyph()
        from shapely import affinity as _aff
        placed[c] = (_aff.translate(g, sb, 0), w + 2 * sb)
        hm[names[c]] = (round(w + 2 * sb), xmin or 0)

    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(hm)
    fb.setupHorizontalHeader(ascent=950, descent=-270)
    ps = FAMILY.replace(" ", "")
    fb.setupNameTable({"familyName": FAMILY, "styleName": style,
                       "uniqueFontIdentifier": f"KennyDE:{ps}-{style}",
                       "fullName": f"{FAMILY} {style}", "psName": f"{ps}-{style}",
                       "version": "Version 1.100", "manufacturer": "KennyDE",
                       "licenseDescription": "SIL Open Font License 1.1",
                       "licenseInfoURL": "https://openfontlicense.org"})
    fb.setupOS2(sTypoAscender=G.ASC + 60, sTypoDescender=G.DESC - 40, sTypoLineGap=180,
                usWinAscent=950, usWinDescent=270, sxHeight=G.XH, sCapHeight=G.CAP,
                usWeightClass=wclass, fsSelection=(0x20 if style == "Bold" else 0x40), achVendID="KNNY")
    fb.setupPost()
    fb.font["head"].macStyle = 1 if style == "Bold" else 0
    os.makedirs(OUT, exist_ok=True)
    path = os.path.abspath(os.path.join(OUT, f"{ps}-{style}.ttf"))
    # kerning, worked out from the outlines (kern.py)
    import kern
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    kchars = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;-'\"?!" if c in placed]
    kerns = kern.kerning(placed, kchars, G.SB + WIDEN[style][1])
    addOpenTypeFeaturesFromString(fb.font, kern.feature(kerns, names))
    print(f"{style}: {len(kerns)} kerning pairs", file=sys.stderr)
    fb.save(path)
    return path


if __name__ == "__main__":
    if len(sys.argv) == 3:                     # child: one weight
        print(build(sys.argv[1], int(sys.argv[2])))
        sys.exit()
    for style, (stroke, wc) in WEIGHTS.items():
        env = dict(os.environ, KENNY_SANS_STROKE=str(stroke))
        subprocess.run([sys.executable, __file__, style, str(wc)], env=env, check=True)
