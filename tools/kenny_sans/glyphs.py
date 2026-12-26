"""KennyDE display font (working name "Kenny Sans"), drawn letter by letter.

Wide, squared, geometric capitals with rounded-rectangle curves. The lowercase is the capitals
drawn again at x-height (small capitals), every letter.
Every letter is our own drawing built from the rules below (Punoer is only a visual reference
for the general feel; none of its outlines are used).

Each glyph function returns (advance width, shapely geometry) in font units.
"""
import os
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

# ---- the rules ----
UPM = 1000
CAP = 640          # capital height
XH = 470           # x-height
ASC = 700
DESC = -180
S = int(os.environ.get("KENNY_SANS_STROKE", 124))   # stroke (Regular 124, Bold 156)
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


# ---- B ----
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


@glyph("B")
def B():
    """B: two stacked bowls rounded on the right; the back stem closes only the lower bowl, so the
    top bowl is open on the left (picked from the creative options as "half stem")."""
    w, h, s = 820, CAP, S * 1.08
    g, mid, hs = _b_base(w, h, s, CAP * 0.36)
    return w, g.difference(box(-1, mid + hs / 2, s + 1, h - s))


@glyph("b")
def b():
    w, h, s = 640, XH, S * 1.0
    g, mid, hs = _b_base(w, h, s, XH * 0.36)
    return w, g.difference(box(-1, mid + hs / 2, s + 1, h - s))


# ---- C ----
def c_shape(w, h, s, ro):
    """C: rounded on the left like the O; the top and bottom arms run straight out to the right and
    end square (no curve down at the ends)."""
    outer = rbox(0, 0, w, h, tl=ro, bl=ro)
    inner = rbox(s, s, w + 10, h - s, tl=R_IN, bl=R_IN)
    return outer.difference(inner)


@glyph("C")
def C():
    return 800, c_shape(800, CAP, S * 1.08, CAP * 0.3)


@glyph("c")
def c():
    return 620, c_shape(620, XH, S * 1.0, XH * 0.3)


# ---- D ----
def d_shape(w, h, s, ro, variant=""):
    """D: a square back and a bowl rounded on the right."""
    outer = rbox(0, 0, w, h, tr=ro, br=ro)
    inner = rbox(s, s, w - s, h - s, tr=R_IN * 1.6, br=R_IN * 1.6)
    g = outer.difference(inner)
    if variant == "half stem":                       # like the B: the stem stops halfway up
        g = g.difference(box(-1, h / 2 + s * 0.44, s + 1, h - s))
    elif variant == "dot":
        d = s * 0.95
        g = g.union(Point(w * 0.5, h / 2).buffer(d / 2, quad_segs=32))
    return g


@glyph("D")
def D():
    """D: square back that stops halfway up (like the B), bowl rounded on the right."""
    return 820, d_shape(820, CAP, S * 1.08, CAP * 0.33, "half stem")


@glyph("d")
def d():
    return 640, d_shape(640, XH, S * 1.0, XH * 0.33, "half stem")


# ---- E ----
def e_shape(w, h, s, ro, variant=""):
    """E: built on the C (rounded on the left, straight arms), with a slightly shorter middle bar."""
    mid = h / 2
    hs = s * 0.88
    if variant == "bars":                            # three bars and no stem
        g = unary_union([bar(0, 0, w, s), bar(0, mid - hs / 2, w * 0.86, mid + hs / 2), bar(0, h - s, w, h)])
        return g
    g = c_shape(w, h, s, ro).union(bar(s - 1, mid - hs / 2, w * 0.86, mid + hs / 2))
    if variant == "half stem":                       # like B and D: the stem stops at the middle bar,
        low = rbox(0, 0, w, mid + hs / 2, bl=ro * 0.8).difference(   # the top bar floats free
            rbox(s, s, w + 10, mid - hs / 2, bl=R_IN))
        low = low.difference(box(w * 0.86, mid - hs / 2 - 1, w + 11, mid + hs / 2 + 1))
        return unary_union([low, bar(0, h - s, w, h)])
    return g


@glyph("E")
def E():
    """E: the stem stops at the middle bar and the top bar floats free (like B and D)."""
    return 760, e_shape(760, CAP, S * 1.08, CAP * 0.3, "half stem")


@glyph("e")
def e():
    return 600, e_shape(600, XH, S * 1.0, XH * 0.3, "half stem")


# ---- F ----
def f_shape(w, h, s, ro, variant=""):
    mid = h / 2
    hs = s * 0.88
    top = bar(0, h - s, w, h)
    midbar = bar(0, mid - hs / 2, w * 0.82, mid + hs / 2)
    if variant == "classic":                         # on the C: rounded top-left, full stem
        outer = rbox(0, 0, w, h, tl=ro)
        g = outer.difference(rbox(s, -10, w + 10, h - s, tl=R_IN))
        return g.union(midbar)
    if variant == "half stem":                       # like E: stem from the baseline to the middle bar
        return unary_union([top, midbar, bar(0, 0, s, mid + hs / 2)])
    if variant == "floating top":                    # full stem, the top bar floats above it
        gap = s * 0.42
        return unary_union([top, midbar, bar(0, 0, s, h - s - gap)])


@glyph("F")
def F():
    """F: rounded top-left like the C, a full stem, a slightly shorter middle bar."""
    return 740, f_shape(740, CAP, S * 1.08, CAP * 0.3, "classic")


@glyph("f")
def f():
    return 580, f_shape(580, XH, S * 1.0, XH * 0.3, "classic")


# ---- G ----
def g_shape(w, h, s, ro, variant=""):
    """G: the C (rounded left, straight arms) whose bottom arm turns up the right side to the middle,
    with a bar reaching back in."""
    mid = h / 2
    hs = s * 0.88
    g = c_shape(w, h, s, ro).union(bar(w - s, 0, w, mid + hs / 2))
    xin = w * 0.52                                   # how far the inner bar reaches back
    if variant == "bar":
        g = g.union(bar(xin, mid - hs / 2, w, mid + hs / 2))
    elif variant == "floating bar":
        g = g.union(bar(xin, mid - hs / 2, w - s - s * 0.4, mid + hs / 2))
        g = g.union(bar(w - s, mid - hs / 2, w, mid + hs / 2))
    elif variant == "dot":
        d = hs
        g = g.union(Point(w * 0.6, mid).buffer(d / 2, quad_segs=32))
        g = g.union(bar(w - s, mid - hs / 2, w, mid + hs / 2))
    return g


@glyph("G")
def G():
    """G: the C with its bottom arm turning up the right side to the middle and a bar reaching in."""
    return 820, g_shape(820, CAP, S * 1.08, CAP * 0.3, "bar")


@glyph("g")
def g():
    return 640, g_shape(640, XH, S * 1.0, XH * 0.3, "bar")


# ---- H ----
def h_shape(w, h, s, variant=""):
    mid = h / 2
    hs = s * 0.88
    left, right = bar(0, 0, s, h), bar(w - s, 0, w, h)
    cross = bar(0, mid - hs / 2, w, mid + hs / 2)
    if variant == "half stem":                       # like B, D, E: the left stem stops at the bar
        left = bar(0, 0, s, mid + hs / 2)
    elif variant == "floating bar":
        gap = s * 0.38
        cross = bar(s + gap, mid - hs / 2, w - s - gap, mid + hs / 2)
    return unary_union([left, right, cross])


@glyph("H")
def H():
    """H: two full stems with the crossbar floating free between them."""
    return 800, h_shape(800, CAP, S * 1.08, "floating bar")


@glyph("h")
def h():
    return 640, h_shape(640, XH, S * 1.0, "floating bar")


# ---- I ----
def i_shape(h, s, variant=""):
    w = s
    if variant == "split":                           # a gap across the middle, like the floating bars
        gap = s * 0.42
        return w, unary_union([bar(0, 0, s, h / 2 - gap / 2), bar(0, h / 2 + gap / 2, s, h)])
    if variant == "dot":                             # a short stem with a round dot on top
        d = s
        return w, unary_union([bar(0, 0, s, h - d - s * 0.42), Point(s / 2, h - d / 2).buffer(d / 2, quad_segs=32)])
    return w, bar(0, 0, s, h)


@glyph("I")
def I():
    return i_shape(CAP, S * 1.08)


@glyph("i")
def i():
    return i_shape(XH, S * 1.0)


# ---- J ----
def j_shape(w, h, s, ro, variant=""):
    """J: a right stem with a hook along the baseline, rounded at the bottom-left like the C."""
    stem = bar(w - s, 0, w, h)
    if variant == "short hook":                      # the hook turns up a little at the left
        hk = h * 0.38
        hook = rbox(0, 0, w, hk, bl=min(ro, hk)).difference(rbox(s, s, w - s, hk + 10, bl=R_IN))
    elif variant == "dot":                           # a flat hook that ends in a round dot
        gap = s * 0.38
        d = s
        hook = bar(d + gap, 0, w, s).union(Point(d / 2, s / 2).buffer(d / 2, quad_segs=32))
    else:                                            # a flat hook
        hook = rbox(0, 0, w, s, bl=s * 0.5)
    return unary_union([stem, hook])


@glyph("J")
def J():
    """J: a right stem whose hook turns up a little at the left, rounded like the C."""
    return 680, j_shape(680, CAP, S * 1.08, CAP * 0.3, "short hook")


@glyph("j")
def j():
    return 540, j_shape(540, XH, S * 1.0, XH * 0.3, "short hook")


# ---- K ----
def k_shape(w, h, s, variant=""):
    mid = h / 2
    ext = h * 0.3
    stem = bar(0, 0, s, h)
    xj = s + (s * 0.42 if variant == "floating arms" else 0)      # where the arms meet the stem
    sx = xj - s * 0.6                                # start left of the joint, then trim: a clean flat joint
    up = stroke((sx, mid), (w + ext * 0.9, h + ext), s * 1.05)
    dn = stroke((sx, mid), (w + ext * 0.9, -ext), s * 1.05)
    arms = clip(unary_union([up, dn]), 0, h).intersection(box(xj, -1, w, h + 1))
    if variant == "bar":                             # the arms spring from a short middle bar
        arms = arms.union(bar(s, mid - s * 0.44, s + w * 0.22, mid + s * 0.44))
    return unary_union([stem, arms])


@glyph("K")
def K():
    """K: the arms stand free of the stem with a small gap (like the H's floating bar)."""
    return 780, k_shape(780, CAP, S * 1.08, "floating arms")


@glyph("k")
def k():
    return 620, k_shape(620, XH, S * 1.0, "floating arms")


# ---- L ----
def l_shape(w, h, s, ro, variant=""):
    if variant == "rounded":                         # rounded at the bottom-left like the C and J
        return rbox(0, 0, w, h, bl=ro).difference(rbox(s, s, w + 10, h + 10, bl=R_IN))
    if variant == "floating foot":
        gap = s * 0.42
        return unary_union([bar(0, s + gap, s, h), bar(0, 0, w, s)])
    return unary_union([bar(0, 0, s, h), bar(0, 0, w, s)])


@glyph("L")
def L():
    """L: the foot floats free of the stem."""
    return 660, l_shape(660, CAP, S * 1.08, CAP * 0.3, "floating foot")


@glyph("l")
def l():
    return 540, l_shape(540, XH, S * 1.0, XH * 0.3, "floating foot")


# ---- M ----
def m_shape(w, h, s, variant=""):
    """M: two upright stems with a V between them."""
    gap = s * 0.42 if variant == "floating V" else 0
    left, right = bar(0, 0, s, h), bar(w - s, 0, w, h)
    xm = w / 2
    yv = h * 0.5 if variant == "short V" else s * 0.0   # how low the V reaches
    vs = s * 1.0
    ext = h * 0.3
    def vline(x_top):
        dx = xm - x_top
        dy = h - yv
        k = ext / dy
        return stroke((x_top - dx * k, h + ext), (xm + dx * 0.0, yv), vs)
    a1 = stroke((s * 0.5 - (xm - s * 0.5) * 0.3, h + (h - yv) * 0.3), (xm, yv), vs)
    a2 = stroke((w - s * 0.5 + (xm - s * 0.5) * 0.3, h + (h - yv) * 0.3), (xm, yv), vs)
    v = unary_union([a1, a2, Point(xm, yv).buffer(vs * 0.5)])
    v = clip(v, max(0, yv - vs * 0.0) if yv > 0 else 0, h).intersection(box(s + gap, -1, w - s - gap, h + 1))
    if yv == 0:
        v = v.intersection(box(-1, 0, w + 1, h))
    return unary_union([left, right, v])


@glyph("M")
def M():
    """M: two upright stems with a V that reaches the baseline."""
    return 980, m_shape(980, CAP, S * 1.08)


@glyph("m")
def m():
    return 780, m_shape(780, XH, S * 1.0)


# ---- N ----
def n_shape(w, h, s, variant=""):
    """N: two upright stems joined by a diagonal from top-left to bottom-right."""
    left, right = bar(0, 0, s, h), bar(w - s, 0, w, h)
    ext = h * 0.3
    dx = (w - s) / h
    diag = stroke((s * 0.5 - dx * ext, h + ext), (w - s * 0.5 + dx * ext, -ext), s * 1.05)
    gap = s * 0.42 if variant == "floating diagonal" else 0
    diag = clip(diag).intersection(box(s + gap, -1, w - s - gap, h + 1))
    if variant == "half stem":                       # like B, D, E: the left stem stops halfway up
        left = bar(0, 0, s, h * 0.5)
    return unary_union([left, right, diag])


@glyph("N")
def N():
    return 820, n_shape(820, CAP, S * 1.08)


@glyph("n")
def n():
    return 660, n_shape(660, XH, S * 1.0)


# ---- O ----
def o_shape(w, h, s, ro, variant=""):
    if variant == "diagonal":                        # only the top-left and bottom-right corners round
        g = rbox(0, 0, w, h, tl=ro, br=ro).difference(rbox(s, s, w - s, h - s, tl=R_IN, br=R_IN))
    else:
        g = rring(0, 0, w, h, s=s, ro=ro, ri=R_IN)
    if variant == "dot":
        g = g.union(Point(w / 2, h / 2).buffer(s * 0.475, quad_segs=32))
    return g


@glyph("O")
def O():
    return 840, o_shape(840, CAP, S * 1.08, CAP * 0.3)


@glyph("o")
def o():
    return 680, o_shape(680, XH, S * 1.0, XH * 0.3)


# ---- P ----
def p_shape(w, h, s, rb, variant=""):
    """P: a stem and a bowl rounded on the right, sitting on the top half."""
    hs = s * 0.88
    yb = h / 2 - hs / 2 + s * 0.0                    # bottom of the bowl
    ri = (h - yb - s - hs) / 2
    bowl = rbox(0, yb, w, h, tr=rb, br=rb).difference(rbox(s, yb + hs, w - s, h - s, tr=ri, br=ri))
    stem = bar(0, 0, s, h)
    if variant == "open top":                        # like the B: the bowl is open on the left
        bowl = bowl.difference(box(-1, yb + hs, s + 1, h - s))
        stem = bar(0, 0, s, yb + hs)
    elif variant == "floating bowl":                 # the bowl stands free of the stem
        gap = s * 0.42
        bowl = bowl.difference(box(-1, yb - 1, s + gap, h + 1))
    return unary_union([bowl, stem])


@glyph("P")
def P():
    """P: the bowl is open on the left like the top of the B; the stem rises to the bowl's bottom bar."""
    return 780, p_shape(780, CAP, S * 1.08, CAP * 0.3, "open top")


@glyph("p")
def p():
    return 620, p_shape(620, XH, S * 1.0, XH * 0.3, "open top")


# ---- Q ----
def q_shape(w, h, s, ro, variant=""):
    g = o_shape(w, h, s, ro)
    if variant == "tail":                            # a short diagonal tail through the bottom-right corner
        t_ = stroke((w * 0.62, s * 1.6), (w + s * 0.55, -s * 0.75), s * 0.95)
        g = g.union(t_.intersection(box(-1, -s * 0.6, w + s * 0.5, h)))
    elif variant == "flat tail":                     # the bottom bar runs on past the right side
        g = g.union(bar(w * 0.5, 0, w + s * 0.9, s))
    elif variant == "dot tail":                      # a round dot just off the bottom-right corner
        d = s * 0.95
        g = g.union(Point(w + d * 0.15, -d * 0.15).buffer(d / 2, quad_segs=32))
    return g


@glyph("Q")
def Q():
    """Q: the O whose bottom bar runs on past the right side."""
    return 840, q_shape(840, CAP, S * 1.08, CAP * 0.3, "flat tail")


@glyph("q")
def q():
    return 680, q_shape(680, XH, S * 1.0, XH * 0.3, "flat tail")


# ---- R ----
def r_shape(w, h, s, rb, variant=""):
    """R: the P (bowl open on the left) with a leg."""
    g = p_shape(w, h, s, rb, "open top")
    hs = s * 0.88
    yb = h / 2 - hs / 2
    if variant == "diagonal":
        ext = h * 0.3
        x0 = w * 0.42
        leg_ = stroke((x0 - (w - s * 0.5 - x0) * 0.2, yb + hs + (yb + hs) * 0.2), (w - s * 0.5 + (w - s * 0.5 - x0) * 0.3, -(yb + hs) * 0.3), s * 1.05)
        g = g.union(leg_.intersection(box(x0, 0, w, yb + hs)))
    elif variant == "straight":                      # straight down from the right side of the bowl
        g = g.union(bar(w - s, 0, w, yb + rb))         # runs up under the curve: no notch
    elif variant == "floating leg":                  # a straight leg standing free under the bowl
        gap = s * 0.42
        g = g.union(bar(w - s, 0, w, yb - gap))
    return g


@glyph("R")
def R():
    """R: the open-top P with a diagonal leg."""
    return 800, r_shape(800, CAP, S * 1.08, CAP * 0.3, "diagonal")


@glyph("r")
def r():
    return 640, r_shape(640, XH, S * 1.0, XH * 0.3, "diagonal")


# ---- S ----
def round_corner(g, x, y, r, sx, sy):
    """Round off the convex corner of g at (x, y); (sx, sy) point from the corner into the shape."""
    sq = box(min(x, x + sx * r), min(y, y + sy * r), max(x, x + sx * r), max(y, y + sy * r))
    circ = Point(x + sx * r, y + sy * r).buffer(r, quad_segs=24)
    return g.difference(sq.difference(circ))


def s_shape(w, h, s, ro, variant=""):
    """S: two stacked bowls turned opposite ways, with straight arms that end square (like the C).
    "round" also rounds the corners where the bowls turn (lower-left of the top bowl, upper-right of
    the bottom bowl); "sharp middle" keeps those square."""
    hs = s * 0.88
    mid = h / 2
    top = rbox(0, mid - hs / 2, w, h, tl=ro).difference(rbox(s, mid + hs / 2, w + 10, h - s, tl=R_IN))
    bot = rbox(0, 0, w, mid + hs / 2, br=ro).difference(rbox(-10, s, w - s, mid - hs / 2, br=R_IN))
    g = unary_union([top, bot])
    if variant == "round":
        rm = (mid + hs / 2) * 0.42
        g = round_corner(g, 0, mid - hs / 2, rm, 1, 1)
        g = round_corner(g, w, mid + hs / 2, rm, -1, -1)
        # and soften the inside of those turns
        g = g.union(box(s, mid + hs / 2, s + R_IN * 2, mid + hs / 2 + R_IN * 2).difference(
            Point(s + R_IN * 2, mid + hs / 2 + R_IN * 2).buffer(R_IN * 2)).intersection(box(s, mid + hs / 2, w, h)))
    return g


@glyph("S")
def glyph_S():                                       # (not named S: that's the stroke width)
    return 800, s_shape(800, CAP, S * 1.08, CAP * 0.3, "round")


@glyph("s")
def glyph_s():
    return 640, s_shape(640, XH, S * 1.0, XH * 0.3, "round")


# ---- T ----
def t_shape(w, h, s, variant=""):
    top = bar(0, h - s, w, h)
    gap = s * 0.42 if variant == "floating stem" else 0
    return unary_union([top, bar(w / 2 - s / 2, 0, w / 2 + s / 2, h - s - gap)])


@glyph("T")
def T():
    """T: the stem stands free under the top bar."""
    return 760, t_shape(760, CAP, S * 1.08, "floating stem")


@glyph("t")
def t():
    return 600, t_shape(600, XH, S * 1.0, "floating stem")


# ---- U ----
def u_shape(w, h, s, ro, variant=""):
    if variant == "one corner":                      # only the bottom-left rounds (like C, J)
        g = rbox(0, 0, w, h, bl=ro).difference(rbox(s, s, w - s, h + 10, bl=R_IN))
    else:
        g = rbox(0, 0, w, h, bl=ro, br=ro).difference(rbox(s, s, w - s, h + 10, bl=R_IN, br=R_IN))
    if variant == "half stem":                       # the right stem stops halfway up
        g = g.difference(box(w - s - 1, h * 0.5, w + 1, h + 1))
    return g


@glyph("U")
def U():
    return 800, u_shape(800, CAP, S * 1.08, CAP * 0.3)


@glyph("u")
def u():
    return 640, u_shape(640, XH, S * 1.0, XH * 0.3)


# ---- V ----
def v_shape(w, h, s, variant=""):
    """V: the A turned upside down (wide, a narrow flat bottom), without the dot."""
    g = a_shape(w, h, s, apex=s * 0.85, bar_y=0, bar_s=0)
    g = g.difference(Point(-999, -999).buffer(1))
    from shapely import affinity
    g = affinity.scale(g, 1, -1, origin=(w / 2, h / 2))
    if variant == "split":                           # a slit where the arms meet
        g = g.difference(box(w / 2 - s * 0.2, -1, w / 2 + s * 0.2, h * 0.5))
    return g


@glyph("V")
def V():
    return 980, v_shape(980, CAP, S * 1.12)


@glyph("v")
def v():
    return 760, v_shape(760, XH, S * 1.08)


# ---- W ----
def w_shape(w, h, s, variant=""):
    from shapely import affinity
    if variant == "double V":                        # two Vs side by side
        half = w * 0.56
        v1 = v_shape(half, h, s)
        v2 = affinity.translate(v_shape(half, h, s), w - half, 0)
        return unary_union([v1, v2])
    g = affinity.scale(m_shape(w, h, s, "floating V" if variant == "floating" else ""), 1, -1, origin=(w / 2, h / 2))
    return g


@glyph("W")
def W():
    """W: two of our Vs side by side."""
    return 1180, w_shape(1180, CAP, S * 1.08, "double V")


@glyph("w")
def w():
    return 920, w_shape(920, XH, S * 1.04, "double V")


# ---- X ----
def x_shape(w, h, s, variant=""):
    ext = h * 0.3
    k = w / h
    d1 = stroke((-ext * k, -ext), (w + ext * k, h + ext), s * 1.05)
    d2 = stroke((-ext * k, h + ext), (w + ext * k, -ext), s * 1.05)
    g = clip(unary_union([d1, d2])).intersection(box(0, -1, w, h + 1))
    if variant == "dot":                             # the crossing opens round a dot
        r = s * 1.15
        g = g.difference(Point(w / 2, h / 2).buffer(r, quad_segs=32))
        g = g.union(Point(w / 2, h / 2).buffer(s * 0.5, quad_segs=32))
    return g


@glyph("X")
def X():
    return 860, x_shape(860, CAP, S * 1.08)


@glyph("x")
def x():
    return 680, x_shape(680, XH, S * 1.0)


# ---- Y ----
def y_shape(w, h, s, variant=""):
    from shapely import affinity
    ym = h * 0.46                                    # where the arms meet the stem
    if variant == "cup":                             # a U-shaped cup on a stem (echoes the U)
        cup = u_shape(w, h - ym + s * 0.5, s, (h - ym) * 0.55)
        cup = affinity.translate(cup, 0, ym - s * 0.5)
        stem = bar(w / 2 - s / 2, 0, w / 2 + s / 2, ym + s * 0.5)
        return unary_union([cup, stem])
    import math
    xm = w / 2
    sa = s * 1.04
    run = xm - s / 2                                 # each arm: from the top corner down to the stem
    theta = math.atan2(h - ym, run)
    aw = sa / math.sin(theta)                        # the arm's width measured across the top
    yi = h - (xm - aw) * math.tan(theta)             # inner point of the V, parallel to the outside
    arms = Polygon([(0, h), (aw, h), (xm, yi), (w - aw, h), (w, h), (xm + s / 2, ym), (xm - s / 2, ym)])
    gap = s * 0.42 if variant == "floating stem" else 0
    stem = bar(xm - s / 2, 0, xm + s / 2, ym - gap)
    return unary_union([arms, stem])


@glyph("Y")
def Y():
    """Y: the V sits on a flat base with the stem standing free underneath (like the T)."""
    return 900, y_shape(900, CAP, S * 1.08, "floating stem")


@glyph("y")
def y():
    return 720, y_shape(720, XH, S * 1.0, "floating stem")


# ---- Z ----
def z_shape(w, h, s, gap_k=0.42, diag_k=1.05):
    """Z: top and bottom bars with a floating diagonal between them. The diagonal runs the full width,
    so its points line up with the ends of the bars: bottom-left under the bar's left end, top-right
    under the bar's right end."""
    import math
    top, bot = bar(0, h - s, w, h), bar(0, 0, w, s)
    gap = s * gap_k
    y0, y1 = s + gap, h - s - gap
    sa = s * diag_k
    aw = sa
    for _ in range(20):                              # horizontal width that gives a stroke of sa
        theta = math.atan2(y1 - y0, w - aw)
        aw = sa / math.sin(theta)
    diag = Polygon([(0, y0), (aw, y0), (w, y1), (w - aw, y1)])
    return unary_union([top, bot, diag])


@glyph("Z")
def Z():
    return 800, z_shape(800, CAP, S * 1.08)


@glyph("z")
def z():
    # at x-height there is little room between the bars: smaller gaps and a slightly lighter diagonal
    return 640, z_shape(640, XH, S * 1.0, gap_k=0.24, diag_k=0.8)


# ================= figures =================
FW = 680                 # figure width
FS = S * 1.08            # figure stroke
FR = CAP * 0.3           # big outer radius


def zero_dot():
    """0: a narrower O with a round dot in the middle (so it never reads as O)."""
    w = 620
    return w, o_shape(w, CAP, FS, FR, "dot")


@glyph("0")
def zero_slash():
    w = 620
    g = o_shape(w, CAP, FS, FR)
    sl = stroke((w * 0.32, CAP * 0.3), (w * 0.68, CAP * 0.7), FS * 0.8)
    return w, g.union(sl)


def _one(w, h, s, variant):
    xs = w - s                                       # the stem stands on the right
    g = bar(xs, 0, w, h)
    if variant == "flag":                            # a short flag to the left at the top
        g = g.union(bar(xs - s * 1.6, h - s, xs, h))
    elif variant == "floating flag":
        gap = s * 0.42
        g = g.union(bar(xs - gap - s * 1.4, h - s, xs - gap, h))
    elif variant == "slanted flag":
        g = g.union(Polygon([(xs, h), (xs, h - s * 1.2), (xs - s * 1.5, h - s * 2.4), (xs - s * 1.5, h - s * 1.2)]))
    return g


def one_flag():
    return 420, _one(420, CAP, FS, "flag")


@glyph("1")
def one_float():
    return 440, _one(440, CAP, FS, "floating flag")


def one_slant():
    return 420, _one(420, CAP, FS, "slanted flag")


@glyph("2")
def two():
    """2: a top bowl rounded on the right, a middle bar, then down the left to a bottom bar."""
    w, h, s = FW, CAP, FS
    hs = s * 0.88
    mid = h / 2
    top = rbox(0, mid - hs / 2, w, h, tr=FR).difference(rbox(-10, mid + hs / 2, w - s, h - s, tr=R_IN))
    bot = rbox(0, 0, w, mid + hs / 2).difference(rbox(s, s, w + 10, mid - hs / 2, tl=R_IN))
    g = unary_union([top, bot])
    return w, round_corner(g, 0, mid + hs / 2, (mid + hs / 2) * 0.42, 1, -1)   # round where it turns down


@glyph("3")
def three():
    """3: two bowls rounded on the right, open on the left, with a shorter middle bar
    (no stem at all, which keeps it apart from our B)."""
    w, h, s = FW, CAP, FS
    g, mid, hs = _b_base(w, h, s, CAP * 0.36, stem=False)
    return w, g.difference(box(-1, mid - hs / 2 - 1, w * 0.3, mid + hs / 2 + 1))


def _four(w, h, s, variant):
    hs = s * 0.88
    yb = h * 0.36                                    # the crossbar
    xs = w - s * 1.9                                 # the upright
    g = unary_union([bar(0, yb, w, yb + hs), bar(xs, 0, xs + s, h)])
    if variant == "open":                            # left arm comes down to the bar
        g = g.union(bar(0, yb, s, h))
    elif variant == "floating":                      # the left arm floats above the bar
        g = g.union(bar(0, yb + hs + s * 0.42, s, h))
    elif variant == "diagonal":
        d = stroke((xs + s * 0.5 + (xs) * 0.25, h + h * 0.25), (s * 0.5 - xs * 0.25, yb - (h - yb) * 0.25), s * 1.02)
        g = g.union(d.intersection(box(0, yb, xs + s, h)))
    return g


def four_open():
    return FW, _four(FW, CAP, FS, "open")


@glyph("4")
def four_float():
    return FW, _four(FW, CAP, FS, "floating")


def four_diag():
    return FW, _four(FW, CAP, FS, "diagonal")


@glyph("5")
def five():
    """5: top bar, down the left to the middle, then a bowl rounded on the right."""
    w, h, s = FW, CAP, FS
    hs = s * 0.88
    mid = h / 2
    top = bar(0, h - s, w, h).union(bar(0, mid - hs / 2, s, h))
    bowl = rbox(0, 0, w, mid + hs / 2, tr=(mid + hs / 2) * 0.42, br=FR).difference(
        rbox(-10, s, w - s, mid - hs / 2, tr=R_IN, br=R_IN))
    return w, unary_union([top, bowl])


def _seven(w, h, s, variant):
    top = bar(0, h - s, w, h)
    if variant == "straight":                        # straight down the right side
        return unary_union([top, bar(w - s, 0, w, h)])
    if variant == "floating":                        # a diagonal that floats under the bar
        import math
        y1 = h - s - s * 0.42
        aw = s * 1.6
        return unary_union([top, Polygon([(w * 0.2, 0), (w * 0.2 + aw, 0), (w, y1), (w - aw, y1)])])
    import math
    aw = s * 1.5
    return unary_union([top, Polygon([(w * 0.2, 0), (w * 0.2 + aw, 0), (w, h - s), (w - aw, h - s)])])


def seven_diag():
    return FW, _seven(FW, CAP, FS, "diagonal")


def seven_straight():
    return FW, _seven(FW, CAP, FS, "straight")


@glyph("7")
def seven_float():
    return FW, _seven(FW, CAP, FS, "floating")


# ---- 6, 8, 9 (options) ----
def _six(w, h, s, variant):
    hs = s * 0.88
    mid = h / 2
    rb = (mid + hs / 2) * 0.42
    bowl = rbox(0, 0, w, mid + hs / 2, br=rb, tr=rb).difference(
        rbox(s, s, w - s, mid - hs / 2, br=R_IN, tr=R_IN))
    if variant == "stem":                            # a tall straight back, no top arm (like a b)
        return unary_union([bowl, bar(0, 0, s, h)])
    if variant == "floating arm":                    # the top arm floats above the back
        gap = s * 0.42
        back = rbox(0, 0, s + 1, h - s - gap)
        return unary_union([bowl, back, bar(0, h - s, w, h)])
    if variant == "round":                           # all-round: a rounded top-left and full bowl
        top = rbox(0, 0, w, h, tl=FR).difference(rbox(s, s, w + 10, h - s, tl=R_IN))
        top = top.difference(box(w * 0.66, h - s - 1, w + 1, h + 1))   # a shorter top arm
        return unary_union([top, bowl])


def _eight(w, h, s, variant):
    hs = s * 0.88
    mid = h / 2
    rb = (mid + hs / 2) * 0.48
    ri = (mid - s - hs / 2) / 2
    if variant == "narrow top":                      # the classic 8: a smaller bowl on a bigger one
        inset = s * 0.45
        top = rbox(inset, mid - hs / 2, w - inset, h, tl=rb, tr=rb, bl=rb * 0.7, br=rb * 0.7)
        top = top.difference(rbox(inset + s, mid + hs / 2, w - inset - s, h - s, tl=ri, tr=ri, bl=ri, br=ri))
        bot = rbox(0, 0, w, mid + hs / 2, bl=rb, br=rb, tl=rb * 0.7, tr=rb * 0.7)
        bot = bot.difference(rbox(s, s, w - s, mid - hs / 2, tl=ri, tr=ri, bl=ri, br=ri))
        return unary_union([top, bot])
    if variant == "waists":                          # like our B and 3 on both sides: two bowls, waists
        top = rbox(0, mid - hs / 2, w, h, tl=rb, tr=rb, bl=rb, br=rb)
        bot = rbox(0, 0, w, mid + hs / 2, tl=rb, tr=rb, bl=rb, br=rb)
        g = unary_union([top, bot])
        g = g.difference(rbox(s, mid + hs / 2, w - s, h - s, tl=ri, tr=ri, bl=ri, br=ri))
        return g.difference(rbox(s, s, w - s, mid - hs / 2, tl=ri, tr=ri, bl=ri, br=ri))
    if variant == "floating bar":                    # the middle bar floats free of both sides
        g = o_shape(w, h, s, FR)
        gap = s * 0.42
        return g.union(bar(s + gap, mid - hs / 2, w - s - gap, mid + hs / 2))


def _rot(g, w):
    from shapely import affinity
    return affinity.rotate(g, 180, origin=(w / 2, CAP / 2))


@glyph("6")
def six_stem():
    return FW, _six(FW, CAP, FS, "stem")


def six_float():
    return FW, _six(FW, CAP, FS, "floating arm")


def six_round():
    return FW, _six(FW, CAP, FS, "round")


@glyph("9")
def nine_stem():
    return FW, _rot(_six(FW, CAP, FS, "stem"), FW)


def nine_float():
    return FW, _rot(_six(FW, CAP, FS, "floating arm"), FW)


def nine_round():
    return FW, _rot(_six(FW, CAP, FS, "round"), FW)


def eight_narrow():
    return FW, _eight(FW, CAP, FS, "narrow top")


@glyph("8")
def eight_waists():
    return FW, _eight(FW, CAP, FS, "waists")


def eight_float():
    return FW, _eight(FW, CAP, FS, "floating bar")


# ================= punctuation and symbols =================
PS = S * 1.0                                         # stroke for marks
D = S * 1.05                                         # dot diameter


def dot(cx, cy, d=D):
    return Point(cx, cy).buffer(d / 2, quad_segs=32)


def mark(ch, w):
    def deco(fn):
        GLYPHS[(ch, "")] = lambda: (w, fn(w))
        return fn
    return deco


@mark(".", 2 * D * 0.75)
def _period(w):
    return dot(w / 2, D / 2)


@mark(",", 2 * D * 0.75)
def _comma(w):
    tail = Polygon([(w / 2 + D * 0.15, D * 0.3), (w / 2 + D * 0.5, D * 0.3), (w / 2 - D * 0.25, -D * 1.05), (w / 2 - D * 0.6, -D * 1.05)])
    return dot(w / 2, D / 2).union(tail)


@mark(":", 2 * D * 0.75)
def _colon(w):
    return dot(w / 2, D / 2).union(dot(w / 2, XH - D / 2))


@mark(";", 2 * D * 0.75)
def _semicolon(w):
    return _comma(w).union(dot(w / 2, XH - D / 2))


@mark("!", 2 * D * 0.75)
def _exclam(w):
    gap = PS * 0.42                                  # the stem floats over the dot, like everything else
    return bar(w / 2 - PS / 2, D + gap, w / 2 + PS / 2, CAP).union(dot(w / 2, D / 2))


@mark("'", 2 * PS)
def _quote(w):
    return bar(w / 2 - PS / 2, CAP - PS * 1.7, w / 2 + PS / 2, CAP)


@mark('"', 3.6 * PS)
def _dquote(w):
    return bar(PS * 0.5, CAP - PS * 1.7, PS * 1.5, CAP).union(bar(w - PS * 1.5, CAP - PS * 1.7, w - PS * 0.5, CAP))


GLYPHS[("\u2019", "")] = GLYPHS[("'", "")]
GLYPHS[("\u2018", "")] = GLYPHS[("'", "")]
GLYPHS[("\u201c", "")] = GLYPHS[('"', "")]
GLYPHS[("\u201d", "")] = GLYPHS[('"', "")]


@mark("-", 440)
def _hyphen(w):
    return bar(0, XH / 2 - PS * 0.44, w, XH / 2 + PS * 0.44)


@mark("\u2013", 640)
def _endash(w):
    return bar(0, XH / 2 - PS * 0.44, w, XH / 2 + PS * 0.44)


@mark("\u2014", 1000)
def _emdash(w):
    return bar(0, XH / 2 - PS * 0.44, w, XH / 2 + PS * 0.44)


@mark("_", 700)
def _underscore(w):
    return bar(0, -PS * 1.3, w, -PS * 0.4)


def _paren(w, left=True):
    lo, hi = DESC * 0.75, CAP + 50
    r = FR * 0.9
    g = rbox(0, lo, w, hi, tl=r, bl=r).difference(rbox(PS, lo + PS, w + 10, hi - PS, tl=R_IN, bl=R_IN))
    if not left:
        from shapely import affinity
        g = affinity.scale(g, -1, 1, origin=(w / 2, 0))
    return g


@mark("(", 300)
def _lparen(w):
    return _paren(w)


@mark(")", 300)
def _rparen(w):
    return _paren(w, False)


@mark("[", 300)
def _lbrack(w):
    lo, hi = DESC * 0.75, CAP + 50
    return box(0, lo, w, hi).difference(box(PS, lo + PS, w + 10, hi - PS))


@mark("]", 300)
def _rbrack(w):
    lo, hi = DESC * 0.75, CAP + 50
    return box(0, lo, w, hi).difference(box(-10, lo + PS, w - PS, hi - PS))


@mark("/", 520)
def _slash(w):
    import math
    lo, hi = DESC * 0.6, CAP + 30
    aw = PS / math.sin(math.atan2(hi - lo, w - PS * 1.3))
    return Polygon([(0, lo), (aw, lo), (w, hi), (w - aw, hi)])


@mark("\\", 520)
def _bslash(w):
    from shapely import affinity
    return affinity.scale(_slash(w), -1, 1, origin=(w / 2, 0))


@mark("|", 2 * PS)
def _bar(w):
    return bar(w / 2 - PS / 2, DESC * 0.75, w / 2 + PS / 2, CAP + 50)


@mark("+", 600)
def _plus(w):
    c = XH / 2
    return bar(0, c - PS / 2, w, c + PS / 2).union(bar(w / 2 - PS / 2, c - w / 2, w / 2 + PS / 2, c + w / 2))


@mark("=", 600)
def _equal(w):
    c = XH / 2
    return bar(0, c + PS * 0.4, w, c + PS * 1.3).union(bar(0, c - PS * 1.3, w, c - PS * 0.4))


@mark("<", 560)
def _less(w):
    c = XH / 2
    up = stroke((PS * 0.2, c), (w + PS, c + w * 0.55 + PS * 0.6), PS)
    dn = stroke((PS * 0.2, c), (w + PS, c - w * 0.55 - PS * 0.6), PS)
    return unary_union([up, dn]).intersection(box(0, c - w * 0.6, w, c + w * 0.6))


@mark(">", 560)
def _greater(w):
    from shapely import affinity
    return affinity.scale(_less(w), -1, 1, origin=(w / 2, 0))


@mark("*", 560)
def _star(w):
    c = CAP - w / 2
    g = bar(w / 2 - PS / 2, c - w / 2, w / 2 + PS / 2, c + w / 2)
    from shapely import affinity
    return unary_union([g, affinity.rotate(g, 60, origin=(w / 2, c)), affinity.rotate(g, -60, origin=(w / 2, c))]).intersection(
        box(0, c - w / 2, w, c + w / 2))


@mark("#", 760)
def _hash(w):
    s = PS * 0.92
    return unary_union([bar(w * 0.28 - s / 2, 0, w * 0.28 + s / 2, CAP), bar(w * 0.72 - s / 2, 0, w * 0.72 + s / 2, CAP),
                        bar(0, CAP * 0.62 - s / 2, w, CAP * 0.62 + s / 2), bar(0, CAP * 0.3 - s / 2, w, CAP * 0.3 + s / 2)])


@mark("%", 860)
def _percent(w):
    q = 300
    a = rring(0, CAP - q, q, CAP, s=PS * 0.9, ro=q * 0.3, ri=R_IN)
    b = rring(w - q, 0, w, q, s=PS * 0.9, ro=q * 0.3, ri=R_IN)
    import math
    aw = PS / math.sin(math.atan2(CAP, w - PS))
    sl = Polygon([(w * 0.12, 0), (w * 0.12 + aw, 0), (w * 0.88, CAP), (w * 0.88 - aw, CAP)])
    return unary_union([a, b, sl])


@mark("$", 760)
def _dollar(w):
    gs = s_shape(w, CAP, PS * 1.05, CAP * 0.3, "round")
    stub = PS * 0.9
    return unary_union([gs, bar(w / 2 - stub / 2, CAP - 1, w / 2 + stub / 2, CAP + 110),
                        bar(w / 2 - stub / 2, -110, w / 2 + stub / 2, 1)])


@mark("^", 560)
def _caret(w):
    from shapely import affinity
    v = v_shape(w, CAP * 0.42, PS)
    return affinity.translate(affinity.scale(v, 1, -1, origin=(w / 2, CAP * 0.21)), 0, CAP * 0.58)


@mark("`", 320)
def _grave(w):
    return Polygon([(0, CAP), (w * 0.55, CAP), (w, CAP - 160), (w * 0.45, CAP - 160)])


@mark("\u2026", 6 * D * 0.75 + 2 * D * 0.5)
def _ellipsis(w):
    return unary_union([dot(D / 2 + i * (w - D) / 2, D / 2) for i in range(3)])


# ---- ?, &, ~, @ (options) ----
def opt(ch, var, w):
    def deco(fn):
        GLYPHS[(ch, var)] = lambda: (w, fn(w))
        return fn
    return deco


def _q(w, variant):
    h, s = CAP, PS
    hs = s * 0.88
    mid = h * 0.50
    gap = s * 0.42
    sx = w * 0.46
    if variant == "hook":                            # a rounded hook with a short left tip
        top = rbox(0, mid - hs / 2, w, h, tl=FR, tr=FR).difference(rbox(s, mid + hs / 2, w - s, h - s, tl=R_IN, tr=R_IN))
        top = top.difference(box(-1, mid - hs / 2 - 1, w - s - 1, h * 0.72))      # keep a short left tip
        top = top.union(bar(sx - s / 2, mid - hs / 2, w - s / 2, mid + hs / 2))
    elif variant == "floating":                      # the hook, with the stem floating under the bar
        mid = h * 0.6
        top = rbox(0, mid - hs / 2, w, h, tl=FR, tr=FR).difference(rbox(s, mid + hs / 2, w - s, h - s, tl=R_IN, tr=R_IN))
        top = top.difference(box(-1, mid - hs / 2 - 1, w - s - 1, h * 0.72))
        top = top.union(bar(sx - s / 2, mid - hs / 2, w - s / 2, mid + hs / 2))
        stem = bar(sx - s / 2, D + gap, sx + s / 2, mid - hs / 2 - gap)
        return unary_union([top, stem, dot(sx, D / 2)])
    elif variant == "slanted":                       # round top, then a diagonal down into the stem
        y1 = h * 0.64
        top = rbox(0, y1, w, h, tl=FR * 0.7, tr=FR * 0.7).difference(rbox(s, y1 - 10, w - s, h - s, tl=R_IN, tr=R_IN))
        top = top.difference(box(-1, y1 - 1, s + R_IN + 1, h - s))
        diag = Polygon([(w - s, y1 + 1), (w, y1 + 1), (sx + s / 2, h * 0.36), (sx - s / 2, h * 0.36)])
        stem = bar(sx - s / 2, D + gap, sx + s / 2, h * 0.36 + 1)
        return unary_union([top, diag, stem, dot(sx, D / 2)])
    stem = bar(sx - s / 2, D + gap, sx + s / 2, mid)
    return unary_union([top, stem, dot(sx, D / 2)])


for i, v in enumerate(["hook", "floating", "slanted"], 1):
    opt("?", f"{i} {v}", 600)(lambda w, v=v: _q(w, v))


def _amp2(w, variant):
    s = PS * 1.02
    h = CAP
    if variant == "loop and leg":                    # small top loop, an open bottom loop, a leg kicking out
        top = rring(w * 0.1, h * 0.56, w * 0.6, h, s=s, ro=90, ri=R_IN)
        bw = w * 0.74
        bot = rbox(0, 0, bw, h * 0.56 + s, tl=FR * 0.6, bl=FR * 0.8, br=FR * 0.5).difference(
            rbox(s, s, bw - s, h * 0.56, tl=R_IN, bl=R_IN, br=R_IN))
        bot = bot.difference(box(bw - s - 1, h * 0.26, bw + 1, h))
        leg = stroke((w * 0.14, h * 0.6), (w - s * 0.55, s * 0.1), s).intersection(box(0, 0, w, h))
        return unary_union([top, bot, leg])
    if variant == "et":                              # the old "Et" form: a rounded E crossed by a t
        ew = w * 0.62
        e = rbox(0, 0, ew, h, tl=FR, bl=FR).difference(rbox(s, s, ew + 10, h - s, tl=R_IN, bl=R_IN))
        e = e.union(bar(s / 2, h / 2 - s * 0.44, w, h / 2 + s * 0.44))
        t = bar(w * 0.8 - s / 2, 0, w * 0.8 + s / 2, h * 0.74)
        return unary_union([e, t])
    if variant == "et floating":                     # the Et with the t floating clear of the E
        ew = w * 0.56
        gap = s * 0.42
        e = rbox(0, 0, ew, h, tl=FR, bl=FR).difference(rbox(s, s, ew + 10, h - s, tl=R_IN, bl=R_IN))
        e = e.union(bar(s / 2, h / 2 - s * 0.44, ew, h / 2 + s * 0.44))
        tx = ew + gap + s / 2
        t = unary_union([bar(tx - s / 2, 0, tx + s / 2, h * 0.74), bar(tx - s / 2, h / 2 - s * 0.44, w, h / 2 + s * 0.44)])
        return unary_union([e, t])

for i, v in enumerate(["loop and leg", "et", "et floating"], 1):
    opt("&", f"{i} {v}", 760)(lambda w, v=v: _amp2(w, v))


def _tilde2(w, variant):
    import math
    from shapely.geometry import LineString
    c = XH / 2
    a = PS * 0.75
    if variant == "wave":
        pts = [(x, c + a * math.sin((x / w) * 2 * math.pi + math.pi)) for x in [w * i / 60 for i in range(61)]]
        return LineString(pts).buffer(PS * 0.44, cap_style=2, quad_segs=16).intersection(box(0, c - 3 * a, w, c + 3 * a))
    if variant == "rounded steps":
        r = PS * 0.9
        low = rbox(0, c - a - PS * 0.44, w * 0.5 + PS * 0.44, c - a + PS * 0.44, br=PS * 0.44)
        high = rbox(w * 0.5 - PS * 0.44, c + a - PS * 0.44, w, c + a + PS * 0.44, tl=PS * 0.44)
        rise = bar(w * 0.5 - PS * 0.44, c - a, w * 0.5 + PS * 0.44, c + a)
        return unary_union([low, high, rise]).buffer(-20).buffer(20)
    if variant == "slanted":
        k = PS * 0.44
        return unary_union([bar(0, c - a - k, w * 0.36, c - a + k), bar(w * 0.64, c + a - k, w, c + a + k),
                            Polygon([(w * 0.36, c - a - k), (w * 0.36 + PS, c - a - k), (w * 0.64, c + a + k), (w * 0.64 - PS, c + a + k)])])


for i, v in enumerate(["wave", "rounded steps", "slanted"], 1):
    opt("~", f"{i} {v}", 640)(lambda w, v=v: _tilde2(w, v))


def _at2(w, variant):
    s = PS * 0.9
    lo, hi = DESC * 0.45, CAP + 20
    outer = rring(0, lo, w, hi, s=s, ro=FR, ri=R_IN)
    ix0, ix1, iy0, iy1 = w * 0.3, w - s, CAP * 0.18, CAP * 0.70
    if variant == "square spiral":                   # the inner a sits on the outer right wall
        inner = rbox(ix0, iy0, ix1, iy1, tl=70, bl=70).difference(rbox(ix0 + s, iy0 + s, ix1 - s, iy1 - s, tl=R_IN, bl=R_IN))
        g = outer.difference(box(w * 0.72, lo - 1, w + 1, iy0))      # opening below the bowl
        return unary_union([g, inner])
    if variant == "a in ring":                       # our single-story a in a closed ring
        inner = rbox(w * 0.27, CAP * 0.14, w * 0.73, CAP * 0.66, tl=60, bl=60).difference(
            rbox(w * 0.27 + s, CAP * 0.14 + s, w * 0.73 - s, CAP * 0.66 - s, tl=R_IN, bl=R_IN))
        return unary_union([outer, inner])
    if variant == "floating a":                      # open ring, the a floats inside with its tail
        g = outer.difference(box(w * 0.6, lo - 1, w + 1, lo + s + 1))
        inner = rbox(w * 0.27, CAP * 0.14, w * 0.73, CAP * 0.66, tl=60, bl=60).difference(
            rbox(w * 0.27 + s, CAP * 0.14 + s, w * 0.73 - s, CAP * 0.66 - s, tl=R_IN, bl=R_IN))
        return unary_union([g, inner])


for i, v in enumerate(["square spiral", "a in ring", "floating a"], 1):
    opt("@", f"{i} {v}", 940)(lambda w, v=v: _at2(w, v))


# ---- picks: #1 for ? & ~ @ ----
for _c in "?&~@":
    GLYPHS[(_c, "")] = next(v for (c, var), v in sorted(GLYPHS.items()) if c == _c and var.startswith("1 "))


def _brace(w):
    lo, hi = DESC * 0.75, CAP + 50
    c = (lo + hi) / 2
    x = w * 0.42
    g = rbox(x, lo, w, hi, tl=90, bl=90).difference(rbox(x + PS, lo + PS, w + 10, hi - PS, tl=R_IN, bl=R_IN))
    return g.union(bar(0, c - PS / 2, x + 1, c + PS / 2))


GLYPHS[("{", "")] = lambda: (340, _brace(340))
GLYPHS[("}", "")] = lambda: (340, __import__("shapely").affinity.scale(_brace(340), -1, 1, origin=(170, 0)))
