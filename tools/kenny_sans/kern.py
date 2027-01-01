"""Automatic kerning for Kenny Sans, worked out from the outlines.

For each pair the gap between the two shapes is measured on horizontal slices where both have
ink; far-away slices (the open side of L, T, V...) are capped so they count as "open" rather than
as huge gaps. A pair is kerned towards the gap of its reference pair (HH for capitals, nn for
small letters, oo-ish in between), partly, and never so much that the shapes get too close.
"""
from shapely.geometry import box

STEP = 10


def profile(geom, lo=-200, hi=720):
    prof = {}
    for y in range(lo, hi, STEP):
        part = geom.intersection(box(-2000, y, 4000, y + STEP))
        if not part.is_empty and part.area > 1:
            x0, _, x1, _ = part.bounds
            prof[y] = (x0, x1)
    return prof


def gap(pl, advl, pr, cap):
    ds = [advl - pl[y][1] + pr[y][0] for y in pl if y in pr]
    if len(ds) < 3:
        return None, None
    return sum(min(d, cap) for d in ds) / len(ds), min(ds)


def kerning(glyphs, chars, sb):
    """glyphs: char -> (geometry placed in its advance, advance). Returns {(left, right): value}."""
    prof = {c: profile(glyphs[c][0]) for c in chars if c in glyphs}
    cap = 4.0 * sb
    ref_u = gap(prof["H"], glyphs["H"][1], prof["H"], cap)[0]
    ref_l = gap(prof["n"], glyphs["n"][1], prof["n"], cap)[0]
    out = {}
    for a in chars:
        for b in chars:
            if a not in prof or b not in prof:
                continue
            m, dmin = gap(prof[a], glyphs[a][1], prof[b], cap)
            if m is None:
                continue
            ref = ref_u if (a.isupper() and b.isupper()) else ref_l if (a.islower() and b.islower()) else (ref_u + ref_l) / 2
            k = (ref - m) * 0.6
            k = max(k, 0.8 * ref - dmin)              # the closest points stay at least 80% of normal spacing
            k = int(round(max(-160, min(40, k)) / 5) * 5)
            if abs(k) >= 30:
                out[(a, b)] = k
    return out


def feature(kerns, names):
    lines = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", "feature kern {"]
    for (a, b), k in sorted(kerns.items()):
        lines.append(f"    pos {names[a]} {names[b]} {k};")
    lines.append("} kern;")
    return "\n".join(lines)
