"""KennyDE display font (working name "Kenny Sans"), drawn letter by letter.

Wide, squared, geometric capitals with rounded-rectangle curves, plus a real lowercase.
Every letter is our own drawing built from the rules below (Punoer is only a visual reference
for the general feel; none of its outlines are used).

Each glyph function returns (advance width, shapely geometry) in font units.
"""
from shapely.geometry import LineString, Polygon, box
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
        d = s * 0.95
        cross = rrect(xc - d / 2, bar_y, xc + d / 2, bar_y + d, R_IN)
    else:
        cross = bar(0, bar_y, w, bar_y + bar_s).intersection(legs.convex_hull)
    return clip(unary_union([legs, top, cross]), 0, h)


@glyph("A")
def A():
    """Wide stance and a narrow flat top (the look Jeff picked), with a dot in place of the crossbar."""
    w = 1000
    return w, a_shape(w, CAP, S * 1.12, apex=S * 0.85, bar_y=CAP * 0.2, bar_s=0, dot=True)


@glyph("a", "single-storey")
def a_one():
    """Geometric single-storey a: a rounded bowl and a straight right stem."""
    w = 640
    bowl = rring(0, 0, w, XH, s=S, ro=R_OUT * 0.85, ri=R_IN)
    stem = bar(w - S, 0, w, XH)
    return w, unary_union([bowl, stem])


@glyph("a", "small-cap")
def a_smallcap():
    """The capital A drawn at x-height, dot included."""
    w = 760
    return w, a_shape(w, XH, S * 1.08, apex=S * 0.8, bar_y=XH * 0.16, bar_s=0, dot=True)
