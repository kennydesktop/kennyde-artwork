"""KennyDE display font (working name "Kenny Sans"), drawn letter by letter.

Wide, squared, geometric capitals with rounded-rectangle curves. The lowercase is the capitals
drawn again at x-height (small capitals), every letter.
Every letter is our own drawing built from the rules below (Punoer is only a visual reference
for the general feel; none of its outlines are used).

Each glyph function returns (advance width, shapely geometry) in font units.
"""
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

# ---- the rules ----
UPM = 1000
CAP = 640          # capital height
XH = 470           # x-height
ASC = 700
DESC = -180
S = 124            # stroke (Regular)
SB = 60            # side bearing
R_OUT = 150        # outer radius of rounded corners
R_IN = 26          # inner radius (counters stay nearly square)

GLYPHS = {}


def glyph(ch, variant=""):
    def deco(fn):
        GLYPHS[(ch, variant)] = fn
        return fn
    return deco


# ---- helpers ----
def bar(x0, y0, x1, y1):
    return box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def rrect(x0, y0, x1, y1, r):
    """Filled rectangle with rounded corners of radius r."""
    r = max(0.0, min(r, (x1 - x0) / 2 - 1, (y1 - y0) / 2 - 1))
    if r <= 0:
        return box(x0, y0, x1, y1)
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=24)


def rring(x0, y0, x1, y1, s=S, ro=R_OUT, ri=R_IN):
    """A rounded-rectangle ring: the basic O."""
    return rrect(x0, y0, x1, y1, ro).difference(rrect(x0 + s, y0 + s, x1 - s, y1 - s, ri))


def leg(xb0, xb1, xt0, xt1, yb, yt):
    """A slanted stroke as a quadrilateral: bottom edge xb0..xb1 at yb, top edge xt0..xt1 at yt."""
    return Polygon([(xb0, yb), (xb1, yb), (xt1, yt), (xt0, yt)])


def clip(g, lo=0, hi=CAP):
    return g.intersection(box(-1000, lo, 5000, hi))


# ---- A ----
def stroke(p0, p1, s=S):
    """A straight stroke of constant width s along p0-p1 (flat ends)."""
    return LineString([p0, p1]).buffer(s / 2, cap_style="flat")


def a_shape(w, h, s, apex, bar_y, bar_s, dot=False):
    """Capital-A construction: two constant-width legs, a flat apex, a crossbar trimmed to the legs."""
    xc = w / 2
    ext = h * 0.25                                   # run the legs past the top and bottom, then trim
    def along(x_bottom, x_top, y):                   # x on a leg's centre line at height y
        return x_bottom + (x_top - x_bottom) * (y / h)
    lb, lt = s * 0.62, xc - apex / 2 + s * 0.38       # left leg centre line: bottom and top x
    rb, rt = w - lb, w - lt
    legs = unary_union([
        stroke((along(lb, lt, -ext), -ext), (along(lb, lt, h + ext), h + ext), s),
        stroke((along(rb, rt, -ext), -ext), (along(rb, rt, h + ext), h + ext), s),
    ])
    legs = clip(legs, 0, h)
    top = bar(xc - apex / 2 - s * 0.2, h - s * 0.95, xc + apex / 2 + s * 0.2, h).intersection(legs.convex_hull)
    if dot:                                          # a square dot in the counter instead of a crossbar
        d = s * 0.95                                 # a perfectly round dot
        cross = Point(xc, bar_y + d / 2).buffer(d / 2, quad_segs=32)
    else:
        cross = bar(0, bar_y, w, bar_y + bar_s).intersection(legs.convex_hull)
    return clip(unary_union([legs, top, cross]), 0, h)


@glyph("A")
def A():
    """Wide stance and a narrow flat top (the look Jeff picked), with a dot in place of the crossbar."""
    w = 1000
    return w, a_shape(w, CAP, S * 1.12, apex=S * 0.85, bar_y=CAP * 0.2, bar_s=0, dot=True)


@glyph("a")
def a_smallcap():
    """The capital A drawn at x-height, dot included."""
    w = 760
    return w, a_shape(w, XH, S * 1.08, apex=S * 0.8, bar_y=XH * 0.16, bar_s=0, dot=True)


def rbox(x0, y0, x1, y1, tl=0, tr=0, br=0, bl=0):
    """Rectangle with its own radius on each corner (0 = sharp)."""
    g = box(x0, y0, x1, y1)
    for r, (cx, cy), (sx, sy) in ((tl, (x0, y1), (1, -1)), (tr, (x1, y1), (-1, -1)),
                                  (br, (x1, y0), (-1, 1)), (bl, (x0, y0), (1, 1))):
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        if r <= 0:
            continue
        sq = box(min(cx, cx + sx * r), min(cy, cy + sy * r), max(cx, cx + sx * r), max(cy, cy + sy * r))
        circ = Point(cx + sx * r, cy + sy * r).buffer(r, quad_segs=24)
        g = g.difference(sq).union(circ.intersection(sq))
    return g


def b_shape(w, h, s, rb, ri):
    """B: two stacked bowls, each rounded on the right (radius rb), meeting in a waist, with no back
    stem (open on the left). The middle bar is a little shorter than the top and bottom bars."""
    mid = h / 2
    hs = s * 0.88                                    # middle bar
    top = rbox(0, mid - hs / 2, w, h, tr=rb, br=rb)
    bot = rbox(0, 0, w, mid + hs / 2, tr=rb, br=rb)
    top_c = rbox(s, mid + hs / 2, w - s, h - s, tr=ri, br=ri)
    bot_c = rbox(s, s, w - s, mid - hs / 2, tr=ri, br=ri)
    g = unary_union([top, bot]).difference(top_c).difference(bot_c)
    # no back stem: open on the left between the top and bottom bars
    g = g.difference(box(-1, s, s + 1, h - s))
    # and the middle bar is a little shorter than the top and bottom bars
    gap = s * 0.38
    return g.difference(box(-1, mid - hs / 2 - 1, s + gap, mid + hs / 2 + 1))


@glyph("B")
def B():
    w = 820
    s = S * 1.08
    ci = (CAP / 2 - s - s * 0.44) / 2                # counter ends: half the counter height
    return w, b_shape(w, CAP, s, rb=CAP * 0.36, ri=ci)


@glyph("b")
def b():
    w = 640
    s = S * 1.0
    ci = (XH / 2 - s - s * 0.44) / 2
    return w, b_shape(w, XH, s, rb=XH * 0.36, ri=ci)


# ---- creative B options (to choose from) ----
def _b_base(w, h, s, rb, stem=True):
    mid = h / 2
    hs = s * 0.88
    top = rbox(0, mid - hs / 2, w, h, tr=rb, br=rb)
    bot = rbox(0, 0, w, mid + hs / 2, tr=rb, br=rb)
    ri = (h / 2 - s - hs / 2) / 2
    top_c = rbox(s, mid + hs / 2, w - s, h - s, tr=ri, br=ri)
    bot_c = rbox(s, s, w - s, mid - hs / 2, tr=ri, br=ri)
    g = unary_union([top, bot]).difference(top_c).difference(bot_c)
    if not stem:
        g = g.difference(box(-1, s, s + 1, h - s))
    return g, mid, hs


def _bopt(fn):
    w, h, s = 820, CAP, S * 1.08
    return w, fn(w, h, s, CAP * 0.36)


@glyph("B", "1 floating stem")
def B_float():
    def f(w, h, s, rb):
        g, mid, hs = _b_base(w, h, s, rb)
        gap = s * 0.42                               # the stem floats free of the bowls
        return g.difference(box(s - 1, -1, s + gap, h + 1)).union(box(0, 0, s, h))
    return _bopt(f)


@glyph("B", "2 half stem")
def B_half():
    def f(w, h, s, rb):
        g, mid, hs = _b_base(w, h, s, rb)
        return g.difference(box(-1, mid + hs / 2, s + 1, h - s))   # stem only on the lower bowl
    return _bopt(f)


@glyph("B", "3 slit")
def B_slit():
    def f(w, h, s, rb):
        g, mid, hs = _b_base(w, h, s, rb)
        cut = s * 0.34                               # a vertical slit through the whole letter
        x = w * 0.5
        return g.difference(box(x - cut / 2, -1, x + cut / 2, h + 1))
    return _bopt(f)


@glyph("B", "4 orbit")
def B_orbit():
    def f(w, h, s, rb):
        g, mid, hs = _b_base(w, h, s, rb, stem=False)
        # the middle bar becomes a dot floating in one big open space; the bowls still meet at the waist
        g = g.difference(box(-1, mid - hs / 2 - 1, w - s * 1.15, mid + hs / 2 + 1))
        d = hs * 1.2
        return g.union(Point(w * 0.42, mid).buffer(d / 2, quad_segs=32))
    return _bopt(f)


@glyph("B", "5 notched")
def B_notch():
    def f(w, h, s, rb):
        g, mid, hs = _b_base(w, h, s, rb)
        k = s * 1.5                                  # cut the top-left corner at 45 degrees
        g = g.difference(Polygon([(-1, h - k), (-1, h + 1), (k, h + 1)]))
        gap = s * 0.38                               # and float the middle bar
        return g.difference(box(s, mid - hs / 2 - 1, s + gap, mid + hs / 2 + 1))
    return _bopt(f)


@glyph("B", "6 stacked rings")
def B_rings():
    def f(w, h, s, rb):
        mid = h / 2
        hs = s * 0.88
        r_top = (h - mid) / 2 + hs / 4
        top = rring(w * 0.18, mid - hs / 2, w, h, s=s, ro=r_top, ri=r_top - s)
        bot = rring(0, 0, w, mid + hs / 2, s=s, ro=r_top, ri=r_top - s)
        stem = box(0, 0, s, h * 0.78)
        return unary_union([top, bot, stem])
    return _bopt(f)
