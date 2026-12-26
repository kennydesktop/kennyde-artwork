#!/usr/bin/env python3
"""Kenny Edge: KennyDE's futuristic display typeface (titles, window titles, special places).

Every letter is drawn from a few rules: a constant stroke; a big 45-degree cut on the top-left
and bottom-right corners of each form while the other corners stay sharp; "stencil" gaps where
a bar would meet a stem; wide squared forms and a tall x-height. Change a rule below and the
whole font follows.

    python3 tools/gen_kenny_edge.py [outdir]      -> KennyEdge-Regular.ttf, KennyEdge-Bold.ttf

Needs: fonttools, shapely.
"""
import os
import sys

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.geometry import LineString, LinearRing, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "fonts", "kenny-edge")

# ---- the rules ----
UPM = 1000
CAP = 700          # capital height
XH = 540           # x-height (tall, for small window titles)
ASC = 740          # ascender (b, d, h, k, l)
DESC = -190        # descender (g, j, p, q, y)
SB = 55            # side bearing
FAMILY = "Kenny Edge"
WEIGHTS = {"Regular": (104, 400), "Bold": (148, 700)}     # stroke, weight class


def _inset(p0, p1, d):
    """Start a stroke d further along its line, so its square cap stays inside the bar it leaves."""
    import math
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy)
    return (p0[0] + dx / n * d, p0[1] + dy / n * d), p1


def make_glyphs(S):
    """Return {char: (advance, [shapes])} for stroke width S. A shape is ('s', points) for an
    open stroke, ('c', points) for a closed stroke or ('f', points) for a filled polygon.
    Stroke points are centre lines; square caps carry ends out to the full edge."""
    h = S / 2
    c = round(S * 1.05)            # corner cut on the centre line
    G = {}

    def glyph(ch, w, *shapes, desc=False, asc=None):
        G[ch] = (w, shapes, desc, asc)

    def frame(w, top):
        return h, w - h, h, top - h                # x0, x1, y0, y1 (centre lines)

    def oct_(x0, y0, x1, y1, k=c):
        return [(x0, y0 + k), (x0, y1 - k), (x0 + k, y1), (x1 - k, y1), (x1, y1 - k), (x1, y0 + k), (x1 - k, y0), (x0 + k, y0)]

    s = lambda *p: ("s", list(p))
    cl = lambda p: ("c", list(p))
    f = lambda p: ("f", list(p))

    def dot(cx, cy, r=None):
        r = r or h * 1.08
        k = r * 0.45
        return f([(cx - r, cy - r + k), (cx - r, cy + r - k), (cx - r + k, cy + r), (cx + r - k, cy + r),
                  (cx + r, cy + r - k), (cx + r, cy - r + k), (cx + r - k, cy - r), (cx - r + k, cy - r)])

    # The futuristic rules: a big 45-degree cut on the top-left and bottom-right corners of every
    # form (the other two corners stay sharp), and "stencil" gaps where a bar would meet a stem.
    K = round(S * 1.7)              # the big corner cut
    g = round(S * 0.55)             # stencil gap

    def box4(x0, y0, x1, y1, tl, br, tr=0, bl=0):
        pts = []
        pts += [(x0, y1 - tl), (x0 + tl, y1)] if tl else [(x0, y1)]
        pts += [(x1 - tr, y1), (x1, y1 - tr)] if tr else [(x1, y1)]
        pts += [(x1, y0 + br), (x1 - br, y0)] if br else [(x1, y0)]
        pts += [(x0 + bl, y0), (x0, y0 + bl)] if bl else [(x0, y0)]
        return pts

    # ---------------- capitals ----------------
    W = 680
    x0, x1, y0, y1 = frame(W, CAP); ym = CAP / 2; xm = W / 2
    yb = ym - h * 0.3                                   # bowl line of P, R
    kb = min(K, (y1 - yb) / 1.6)
    gs = x0 + 2 * h + g                                 # where a bar starts after a stencil gap
    gt = y1 - 2 * h - g                                 # where a stem stops under a top bar
    glyph("A", W, s((x0, y0), (x0, y1 - K), (x0 + K, y1), (x1, y1), (x1, y0)), s((gs, ym - h * 0.3), (x1, ym - h * 0.3)))
    ib = S * 0.45                                       # top bowl of B a little narrower
    glyph("B", W, cl([(x0, ym), (x0, y1 - K), (x0 + K, y1), (x1 - ib, y1), (x1 - ib, ym)]),
          cl([(x0, y0), (x0, ym), (x1, ym), (x1, y0 + K * 0.8), (x1 - K * 0.8, y0)]))
    glyph("C", W, s((x1, y1), (x0 + K, y1), (x0, y1 - K), (x0, y0), (x1, y0)))
    glyph("D", W, cl([(x0, y0), (x0, y1), (x1 - K, y1), (x1, y1 - K), (x1, y0 + K), (x1 - K, y0)]))
    glyph("E", W - 40, s((x1 - 40, y1), (x0 + K, y1), (x0, y1 - K), (x0, y0), (x1 - 40, y0)), s((gs, ym), (x1 - 90, ym)))
    glyph("F", W - 50, s((x1 - 50, y1), (x0 + K, y1), (x0, y1 - K), (x0, y0)), s((gs, ym), (x1 - 100, ym)))
    glyph("G", W, s((x1, y1), (x0 + K, y1), (x0, y1 - K), (x0, y0), (x1 - K * 0.8, y0), (x1, y0 + K * 0.8), (x1, ym), (xm + h, ym)))
    glyph("H", W, s((x0, y0), (x0, y1)), s((x1, y0), (x1, y1)), s((x0, ym), (x1, ym)))
    glyph("I", 2 * S + 30, s((S + 15, y0), (S + 15, y1)))
    glyph("J", W - 60, s((x1 - 60, y1), (x1 - 60, y0 + K), (x1 - 60 - K, y0), (x0, y0), (x0, y0 + c * 1.7)))
    glyph("K", W, s((x0, y0), (x0, y1)), s((x1, y1), (gs, ym), (x1, y0)))
    glyph("L", W - 70, s((x0, y1), (x0, y0), (x1 - 70, y0)))
    WM = W + 140
    glyph("M", WM, s((x0, y0), (x0, y1 - K), (x0 + K, y1), (WM - h, y1), (WM - h, y0)), s((WM / 2, gt), (WM / 2, y0)))
    glyph("N", W, s((x0, y0), (x0, y1), (x1, y0), (x1, y1)))
    glyph("O", W, cl(box4(x0, y0, x1, y1, K, K)))
    glyph("P", W, s((x0, y0), (x0, y1 - K), (x0 + K, y1), (x1, y1), (x1, yb + kb), (x1 - kb, yb), (gs, yb)))
    glyph("Q", W, cl(box4(x0, y0, x1, y1, K, K)), s((x1 - K * 0.55, y0 + g * 0.2), (x1 + h * 0.6, y0 - h * 1.3)), desc=True)
    glyph("R", W, s((x0, y0), (x0, y1 - K), (x0 + K, y1), (x1, y1), (x1, yb + kb), (x1 - kb, yb), (gs, yb)),
          s(*_inset((xm + h * 0.5, yb), (x1, y0), h)))
    glyph("S", W, s((x1, y1), (x0 + K, y1), (x0, y1 - K), (x0, ym), (x1, ym), (x1, y0 + K), (x1 - K, y0), (x0, y0)))
    glyph("T", W, s((x0, y1), (x1, y1)), s((xm, gt), (xm, y0)))
    glyph("U", W, s((x0, y1), (x0, y0), (x1 - K, y0), (x1, y0 + K), (x1, y1)))
    glyph("V", W + 20, s((x0, y1), ((W + 20) / 2, y0 - h * 0.15), (W + 20 - h, y1)))
    WW = W + 160
    glyph("W", WW, s((x0, y1), (x0, y0), (WW - h - K, y0), (WW - h, y0 + K), (WW - h, y1)), s((WW / 2, y0 + 2 * h + g), (WW / 2, y1 - c * 1.4)))
    glyph("X", W, s((x0, y1), (x1, y0)), s((x1, y1), (x0, y0)))
    glyph("Y", W, s((x0, y1), (x0, ym), (x1 - K * 0.6, ym), (x1, ym + K * 0.6), (x1, y1)), s((xm, ym), (xm, y0)))
    glyph("Z", W, s((x0, y1), (x1, y1), (x0, y0), (x1, y0)))

    # ---------------- lowercase ----------------
    w = 580
    x0, x1, y0, xh = frame(w, XH); a1 = ASC - h; d1 = DESC + h; xmid = XH / 2
    k = min(K, (xh - y0) / 2.3)                 # the big cut, sized for the x-height
    ka = min(k, (xmid - y0) * 0.75)             # the bowl of a
    gs = x0 + 2 * h + g
    glyph("a", w, s((x0, xh), (x1, xh), (x1, y0)), s((x1, xmid), (x0 + ka, xmid), (x0, xmid - ka), (x0, y0), (x1, y0)))
    glyph("b", w, s((x0, a1), (x0, y0)), cl([(x0, y0), (x0, xh), (x1, xh), (x1, y0 + k), (x1 - k, y0)]), asc=True)
    glyph("c", w - 30, s((x1 - 30, xh), (x0 + k, xh), (x0, xh - k), (x0, y0), (x1 - 30, y0)))
    glyph("d", w, s((x1, a1), (x1, y0)), cl([(x1, y0), (x1, xh), (x0 + k, xh), (x0, xh - k), (x0, y0)]), asc=True)
    glyph("e", w, s((x0, xmid), (x1, xmid), (x1, xh), (x0 + k, xh), (x0, xh - k), (x0, y0), (x1, y0)))
    wf = 420
    glyph("f", wf, s((wf - h, a1), (h + k, a1), (h, a1 - k), (h, y0)), s((h, xh), (wf - h - 40, xh)), asc=True)
    glyph("g", w, s((x1, xh), (x1, d1 + k * 0.8), (x1 - k * 0.8, d1), (x0, d1)), cl([(x1, y0), (x1, xh), (x0 + k, xh), (x0, xh - k), (x0, y0)]), desc=True)
    glyph("h", w, s((x0, a1), (x0, y0)), s((x0, xh), (x1, xh), (x1, y0)), asc=True)
    wi = 2 * S
    glyph("i", wi, s((S, y0), (S, xh)), dot(S, XH + S * 1.15))
    glyph("j", wi + 90, s((S + 90, xh), (S + 90, d1 + k * 0.8), (S + 90 - k * 0.8, d1), (h, d1)), dot(S + 90, XH + S * 1.15), desc=True)
    glyph("k", w - 20, s((x0, a1), (x0, y0)), s((x1 - 20, xh), (gs, xmid), (x1 - 20, y0)), asc=True)
    wl = 2 * S + 40
    glyph("l", wl, s((S, a1), (S, y0), (wl - h, y0)), asc=True)
    wm = w + 220
    glyph("m", wm, s((x0, y0), (x0, xh - k), (x0 + k, xh), (wm - h, xh), (wm - h, y0)), s((wm / 2, xh - 2 * h - g), (wm / 2, y0)))
    glyph("n", w, s((x0, y0), (x0, xh - k), (x0 + k, xh), (x1, xh), (x1, y0)))
    glyph("o", w, cl(box4(x0, y0, x1, xh, k, k)))
    glyph("p", w, s((x0, d1), (x0, xh)), cl([(x0, y0), (x0, xh), (x1, xh), (x1, y0 + k), (x1 - k, y0)]), desc=True)
    glyph("q", w, s((x1, d1), (x1, xh)), cl([(x1, y0), (x1, xh), (x0 + k, xh), (x0, xh - k), (x0, y0)]), desc=True)
    wr = 440
    glyph("r", wr, s((h, y0), (h, xh - k), (h + k, xh), (wr - h, xh)))
    glyph("s", w, s((x1, xh), (x0 + k, xh), (x0, xh - k), (x0, xmid), (x1, xmid), (x1, y0 + k), (x1 - k, y0), (x0, y0)))
    wt = 440
    glyph("t", wt, s((h + 40, XH + 150), (h + 40, y0), (wt - h, y0)), s((h, xh), (wt - h, xh)))
    glyph("u", w, s((x0, xh), (x0, y0), (x1, y0)), s((x1, xh), (x1, y0)))
    glyph("v", w, s((x0, xh), (w / 2, y0 - h * 0.15), (x1, xh)))
    ww = w + 200
    glyph("w", ww, s((x0, xh), (x0, y0), (ww - h - k, y0), (ww - h, y0 + k), (ww - h, xh)), s((ww / 2, y0 + 2 * h + g), (ww / 2, xh - c)))
    glyph("x", w, s((x0, xh), (x1, y0)), s((x1, xh), (x0, y0)))
    glyph("y", w, s((x0, xh), (x0, y0), (x1, y0)), s((x1, xh), (x1, d1 + k * 0.8), (x1 - k * 0.8, d1), (x0, d1)), desc=True)
    glyph("z", w, s((x0, xh), (x1, xh), (x0, y0), (x1, y0)))

    # ---------------- figures ----------------
    W = 600
    x0, x1, y0, y1 = frame(W, CAP); ym = CAP / 2; xm = W / 2
    kf = min(K, (ym - y0) / 1.5)                  # cuts on half-height bowls
    glyph("0", W, cl(box4(x0, y0, x1, y1, K, K)), s((xm - 70, ym - 90), (xm + 70, ym + 90)))
    glyph("1", W, s((xm - K * 0.75 + 30, y1 - K * 0.75), (xm + 30, y1), (xm + 30, y0)))
    glyph("2", W, s((x0, y1), (x1, y1), (x1, ym), (x0 + kf, ym), (x0, ym - kf), (x0, y0), (x1, y0)))
    glyph("3", W, s((x0, y1), (x1, y1), (x1, y0 + K), (x1 - K, y0), (x0, y0)), s((x0 + 2 * h + g + 40, ym), (x1, ym)))
    glyph("4", W, s((x0, y1), (x0, ym - h * 0.3), (x1, ym - h * 0.3)), s((x1 - 130, y1 - 2 * h - g), (x1 - 130, y0)))
    glyph("5", W, s((x1, y1), (x0, y1), (x0, ym), (x1, ym), (x1, y0 + kf), (x1 - kf, y0), (x0, y0)))
    glyph("6", W, s((x1, y1), (x0 + K, y1), (x0, y1 - K), (x0, y0), (x1 - kf, y0), (x1, y0 + kf), (x1, ym), (x0, ym)))
    glyph("7", W, s((x0, y1), (x1, y1), (x0 + 150, y0)))
    glyph("8", W, cl(box4(x0, y0, x1, y1, K, K)), s((x0, ym), (x1, ym)))
    glyph("9", W, s((x0, y0), (x1 - K, y0), (x1, y0 + K), (x1, y1), (x0 + kf, y1), (x0, y1 - kf), (x0, ym), (x1, ym)))

    # ---------------- punctuation ----------------
    p = lambda w_: w_
    glyph(" ", 300)
    glyph(".", 2 * S, dot(S, S * 1.0))
    glyph(",", 2 * S, dot(S, S * 1.0), f([(S - h * 1.08, S * 0.2), (S + h * 1.08, S * 0.2), (S - h * 0.3, -S * 1.1), (S - h * 1.08, -S * 1.1)]), desc=True)
    glyph(":", 2 * S, dot(S, S * 1.0), dot(S, XH - S * 1.0))
    glyph(";", 2 * S, dot(S, XH - S * 1.0), dot(S, S * 1.0), f([(S - h * 1.08, S * 0.2), (S + h * 1.08, S * 0.2), (S - h * 0.3, -S * 1.1), (S - h * 1.08, -S * 1.1)]), desc=True)
    glyph("!", 2 * S, s((S, CAP - h), (S, S * 2.4)), dot(S, S * 1.0))
    glyph("?", 520, s((h, CAP - h), (520 - h - c, CAP - h), (520 - h, CAP - h - c), (520 - h, CAP * 0.62), (520 - h - c * 0.6, CAP * 0.55), (260, CAP * 0.55), (260, S * 2.4)), dot(260, S * 1.0))
    glyph("'", 2 * S, s((S, CAP - h), (S, CAP - 190)))
    glyph('"', 3 * S + 40, s((S, CAP - h), (S, CAP - 190)), s((2 * S + 40, CAP - h), (2 * S + 40, CAP - 190)))
    glyph("-", 400, s((h + 20, CAP * 0.42), (400 - h - 20, CAP * 0.42)))
    glyph("\u2013", 560, s((h, CAP * 0.42), (560 - h, CAP * 0.42)))
    glyph("\u2014", 900, s((h, CAP * 0.42), (900 - h, CAP * 0.42)))
    glyph("_", 560, s((h, -110), (560 - h, -110)), desc=True)
    glyph("/", 460, s((h, -60), (460 - h, CAP + 20)), desc=True)
    glyph("\\", 460, s((h, CAP + 20), (460 - h, -60)), desc=True)
    glyph("|", 2 * S, s((S, DESC + h), (S, ASC - h)), desc=True, asc=True)
    glyph("(", 300, s((300 - h, CAP + 40), (h + c, CAP + 40 - c), (h, CAP + 40 - 2 * c), (h, -60 + 2 * c), (h + c, -60 + c), (300 - h, -60)), desc=True, asc=True)
    glyph(")", 300, s((h, CAP + 40), (300 - h - c, CAP + 40 - c), (300 - h, CAP + 40 - 2 * c), (300 - h, -60 + 2 * c), (300 - h - c, -60 + c), (h, -60)), desc=True, asc=True)
    glyph("[", 300, s((300 - h, CAP + 40), (h, CAP + 40), (h, -60), (300 - h, -60)), desc=True, asc=True)
    glyph("]", 300, s((h, CAP + 40), (300 - h, CAP + 40), (300 - h, -60), (h, -60)), desc=True, asc=True)
    glyph("+", 540, s((270, 120), (270, 520)), s((h + 40, 320), (540 - h - 40, 320)))
    glyph("=", 540, s((h + 40, 400), (540 - h - 40, 400)), s((h + 40, 230), (540 - h - 40, 230)))
    glyph("<", 500, s((500 - h - 30, 560), (h + 40, 330), (500 - h - 30, 100)))
    glyph(">", 500, s((h + 30, 560), (500 - h - 40, 330), (h + 30, 100)))
    glyph("*", 480, s((240, CAP - h), (240, CAP - 300)), s((h + 20, CAP - 110), (480 - h - 20, CAP - 230)), s((h + 20, CAP - 230), (480 - h - 20, CAP - 110)))
    glyph("#", 640, s((210, y0), (250, y1)), s((430, y0), (470, y1)), s((h + 20, 460), (640 - h - 20, 460)), s((h, 240), (640 - h - 40, 240)))
    glyph("%", 720, cl(oct_(h, CAP - 260, 280, CAP - h, c * 0.6)), cl(oct_(720 - 280, h, 720 - h, 260, c * 0.6)), s((120, y0), (600, y1)))
    glyph("&", 660, s((620 - h, y0), (h + c, CAP * 0.52), (h, CAP * 0.52 + c), (h, y1 - c), (h + c, y1), (380 - c, y1), (380, y1 - c), (380, CAP * 0.66), (h, CAP * 0.30), (h, y0 + c), (h + c, y0), (420, y0), (620 - h, CAP * 0.42)))
    glyph("@", 820, s((560, 230), (560, 470), (330, 470), (300, 440), (300, 260), (330, 230), (680, 230), (760, 310), (760, 600), (700, 660), (h + c, 660), (h, 660 - c), (h, h + c), (h + c, h), (720, h)))
    glyph("$", 640, s((x1 if False else 640 - h, y1 - 20), (h + c, y1 - 20), (h, y1 - 20 - c), (h, ym + c * 0.55), (h + c * 0.55, ym), (640 - h - c * 0.55, ym), (640 - h, ym - c * 0.55), (640 - h, y0 + 20 + c), (640 - h - c, y0 + 20), (h, y0 + 20)),
          s((320, y1 + 60), (320, y1 - 20)), s((320, y0 + 20), (320, y0 - 80)), desc=True, asc=True)
    glyph("~", 560, s((h, 300), (h + 120, 380), (280, 300), (560 - h - 120, 380 - 160 + 80), (560 - h, 380)))
    glyph("^", 520, s((h + 20, 430), (260, CAP - h), (520 - h - 20, 430)))
    glyph("`", 320, s((80, CAP), (220, CAP - 130)))
    glyph("{", 320, s((320 - h, CAP + 40), (160 + c, CAP + 40), (160, CAP + 40 - c), (160, 360), (h, 330), (160, 300), (160, -60 + c), (160 + c, -60), (320 - h, -60)), desc=True, asc=True)
    glyph("}", 320, s((h, CAP + 40), (160 - c, CAP + 40), (160, CAP + 40 - c), (160, 360), (320 - h, 330), (160, 300), (160, -60 + c), (160 - c, -60), (h, -60)), desc=True, asc=True)
    # typographic quotes and the like, drawn as their plain forms
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"'), ("\u2212", "-"), ("\u00b7", ".")):
        G[a] = G[b]
    G["\u2026"] = (6 * S, [dot(S, S), dot(3 * S, S), dot(5 * S, S)], False, None)
    return G, h


def outline(shapes, h, desc, asc):
    geoms = []
    for kind, pts in shapes:
        if kind == "f":
            geoms.append(Polygon(pts))
        elif kind == "c":
            geoms.append(LinearRing(pts).buffer(h, join_style=2, mitre_limit=2.0))
        else:
            geoms.append(LineString(pts).buffer(h, cap_style=3, join_style=2, mitre_limit=2.0))
    if not geoms:
        return None
    g = unary_union(geoms)
    lo = DESC - 40 if desc else 0
    hi = (ASC + 60) if asc else CAP + 80
    g = g.intersection(box(-500, lo, 5000, hi)).simplify(0.6)
    return g


def draw(pen, g):
    polys = [g] if g.geom_type == "Polygon" else [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]
    for p in polys:
        p = orient(p, sign=-1.0)        # TrueType: outer contours clockwise, holes counter-clockwise
        for ring in [p.exterior] + list(p.interiors):
            pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            clean = [pt for i, pt in enumerate(pts) if pt != pts[i - 1]]
            if len(clean) < 3:
                continue
            pen.moveTo(clean[0])
            for pt in clean[1:]:
                pen.lineTo(pt)
            pen.closePath()


def build(style, stroke, wclass):
    G, h = make_glyphs(stroke)
    order = [".notdef"] + sorted(set(ch for ch in G))
    from fontTools.agl import UV2AGL
    names = {ch: UV2AGL.get(ord(ch), f"uni{ord(ch):04X}") for ch in G}
    glyph_order = [".notdef"] + [names[ch] for ch in sorted(G)]
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap({ord(ch): names[ch] for ch in G})
    glyphs, metrics = {}, {}
    pen = TTGlyphPen(None)
    pen.moveTo((60, 0)); pen.lineTo((60, CAP)); pen.lineTo((440, CAP)); pen.lineTo((440, 0)); pen.closePath()
    pen.moveTo((140, 80)); pen.lineTo((360, 80)); pen.lineTo((360, CAP - 80)); pen.lineTo((140, CAP - 80)); pen.closePath()
    glyphs[".notdef"] = pen.glyph(); metrics[".notdef"] = (500, 60)
    for ch in sorted(G):
        w, shapes, desc, asc = G[ch]
        pen = TTGlyphPen(None)
        g = outline(shapes, h, desc, asc)
        if g is not None and not g.is_empty:
            draw(pen, g)
        gl = pen.glyph()
        glyphs[names[ch]] = gl
        nm = names[ch]
        metrics[nm] = (round(w + 2 * SB), 0)
    fb.setupGlyf(glyphs)
    # recompute: translate coordinates in place
    glyf = fb.font["glyf"]
    for nm in glyph_order:
        if nm == ".notdef":
            continue
        gl = glyf[nm]
        if gl.numberOfContours > 0:
            gl.coordinates.translate((SB, 0))
            gl.recalcBounds(glyf)
    hm = {}
    for nm in glyph_order:
        gl = glyf[nm]
        lsb = gl.xMin if getattr(gl, "numberOfContours", 0) > 0 else 0
        hm[nm] = (metrics[nm][0], lsb)
    fb.setupHorizontalMetrics(hm)
    fb.setupHorizontalHeader(ascent=950, descent=-270)
    fb.setupNameTable({"familyName": FAMILY, "styleName": style,
                       "uniqueFontIdentifier": f"KennyDE:{FAMILY}-{style}",
                       "fullName": f"{FAMILY} {style}", "psName": f"KennyEdge-{style}",
                       "version": "Version 1.000", "manufacturer": "KennyDE",
                       "licenseDescription": "SIL Open Font License 1.1",
                       "licenseInfoURL": "https://openfontlicense.org"})
    fb.setupOS2(sTypoAscender=ASC + 60, sTypoDescender=DESC - 40, sTypoLineGap=180,
                usWinAscent=950, usWinDescent=270, sxHeight=XH, sCapHeight=CAP,
                usWeightClass=wclass, fsSelection=(0x20 if style == "Bold" else 0x40),
                achVendID="KNNY")
    fb.setupPost()
    fb.font["head"].macStyle = 1 if style == "Bold" else 0
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"KennyEdge-{style}.ttf")
    fb.save(path)
    return path


if __name__ == "__main__":
    for style, (stroke, wc) in WEIGHTS.items():
        print(build(style, stroke, wc))
