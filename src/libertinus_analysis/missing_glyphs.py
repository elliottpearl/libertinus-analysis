# missing_glyphs.py
"""
Drafts of the base letters that the non-regular styles lack (to-do item
"Create the glyphs that are missing in the non-regular styles", 2026-11-13).

The base groups reach further than the designer's coverage: Ɇ Ɍ Ɏ ɏ ꝥ ꞓ Ɱ ꭒ
ỿ Ɋ Ỻ Ⅎ exist only in regular, Ɉ is missing in italic and semibold italic,
ẜ ẝ in semibold and semibold italic. This module drafts each of them in the
styles that lack it and writes test fonts fonts/*-draft.otf (the patched
fonts plus the drafts) for the test sheet tex/missing_glyphs_test_sheet.tex.
It is not a patch stage.

How the drafts are built (rebuilt 2026-11-13): see "Constructions" below.
Every draft is the base letter's own contours plus a part (a glyph of the
font, such as a stroke overlay mark, or one simple contour taken from the
designer's glyph), or a splice of two contours (glyph_construction.py); no
boolean operations, and the components overlap. The earlier recipes and the
rejected candidates were removed on 2026-12-31; git history has them.

The recipes that take parts from other letters are run in regular too, and
compared with the designer's glyph (PUA U+F600 and up in the regular draft
font), as a check of the recipe.
"""

import json
import math
from pathlib import Path
import statistics

import pathops
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.removeOverlaps import removeOverlaps

from . import glyph_construction as gc
from .config import FONTS_DIR, TEX_DIR
from .font_patching_addmarks import EMBOLDEN, embolden, stroke_thickness
from .font_patching_inherit import SegmentPen, intervals
from .font_patching_redraw import _replace_outline
from .fontmetrics_helpers import SLOPE
from .font_naming import save_renamed

STYLES = {
    "regular": "LibertinusSerif-Regular",
    "italic": "LibertinusSerif-Italic",
    "semibold": "LibertinusSerif-Semibold",
    "semibold_italic": "LibertinusSerif-SemiboldItalic",
}
ORDER = ["regular", "italic", "semibold", "semibold_italic"]

MIN_PIECE = 60       # units²: smaller pieces of a difference are slivers

# ------------------------------------------------------------
# Paths
# ------------------------------------------------------------

def _path(glyphset, name, matrix=(1, 0, 0, 1, 0, 0)):
    path = pathops.Path()
    glyphset[name].draw(TransformPen(path.getPen(glyphSet=glyphset), matrix))
    return path


def _moved(path, matrix):
    out = pathops.Path()
    path.draw(TransformPen(out.getPen(), matrix))
    return out


def _op(a, b, operator):
    return pathops.op(a, b, operator, fix_winding=True, keep_starting_points=False)


def _union(*paths):
    out = paths[0]
    for p in paths[1:]:
        out = _op(out, p, pathops.PathOp.UNION)
    return out


def _diff(a, b):
    return _op(a, b, pathops.PathOp.DIFFERENCE)


def _recording(path):
    pen = RecordingPen()
    path.draw(pen)
    return pen.value


def _from_recording(recording):
    path = pathops.Path()
    pen = path.getPen()
    for operator, operands in recording:
        getattr(pen, operator)(*operands)
    return path


def _contours(path):
    return [c for c in path.contours]


def _segs(path):
    pen = SegmentPen(None)
    path.draw(pen)
    return pen.segs


def _interval(path, y, slope, index):
    pairs = intervals(_segs(path), slope, y)
    return pairs[index]


def _xor_ratio(a, b):
    """Ink of a XOR b over the ink of b."""
    return abs(_op(a, b, pathops.PathOp.XOR).area) / abs(b.area)


def _shape(path):
    """Area, length along its principal axis and thickness (area / length) of a piece."""
    pts = [pt for _, operands in _recording(path) for pt in operands]
    n = len(pts)
    mx = sum(x for x, _ in pts) / n
    my = sum(y for _, y in pts) / n
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    syy = sum((y - my) ** 2 for _, y in pts)
    sxy = sum((x - mx) * (y - my) for x, y in pts)
    angle = 0.5 * math.atan2(2 * sxy, sxx - syy)
    ux, uy = math.cos(angle), math.sin(angle)
    proj = [x * ux + y * uy for x, y in pts]
    length = max(proj) - min(proj)
    area = abs(path.area)
    return area, length, area / length if length else 0.0


# ------------------------------------------------------------
# A style
# ------------------------------------------------------------

class Style:
    def __init__(self, key, font=None):
        self.key = key
        self.font = font or TTFont(FONTS_DIR / f"{STYLES[key]}-patch.otf")
        self.glyphs = self.font.getGlyphSet()
        self.cmap = self.font.getBestCmap()
        # Coverage of the original font: the patch adds the approved drafts
        # (font_patching_drafts.py), which are still drafted, not the designer's.
        self.original_font = TTFont(FONTS_DIR / f"{STYLES[key]}.otf")
        self.original = self.original_font.getBestCmap()
        self.slope = SLOPE[key]

    def name(self, char):
        return self.cmap.get(ord(char), char) if len(char) == 1 else char

    def path(self, char, dx=0.0):
        return _path(self.glyphs, self.name(char), (1, 0, 0, 1, dx, 0))

    def advance(self, char):
        return self.font["hmtx"].metrics[self.name(char)][0]

    def has(self, char):
        """The designer drew the letter (in the original font)."""
        return ord(char) in self.original


def _free(intervals_d, intervals_b, longest):
    """The intervals of the derived letter whose middle is outside the base's ink."""
    return [(a0, a1) for a0, a1 in intervals_d
            if a1 - a0 < longest and not any(b0 - 3 <= (a0 + a1) / 2 <= b1 + 3 for b0, b1 in intervals_b)]


def _bar_thickness(style, derived, base):
    """
    A horizontal bar: the median vertical ink run, over every column where
    the derived letter has ink outside its base letter's.
    """
    d = _moved(style.path(derived), (0, 1, 1, 0, 0, 0))    # x and y swapped
    b = _moved(style.path(base), (0, 1, 1, 0, 0, 0))
    runs = [a1 - a0
            for x in range(int(d.bounds[1]), int(d.bounds[3]), 4)
            for a0, a1 in _free(intervals(_segs(d), 0.0, x), intervals(_segs(b), 0.0, x), 90)]
    return statistics.median(runs)


def _diagonal_thickness(style, derived, base):
    """
    A diagonal stroke: at every height where the derived letter has exactly
    one interval outside its base letter's ink, that interval's width and
    middle; the middles give the stroke's direction, and the median width
    times the cosine of its angle from the vertical is the thickness.
    """
    d, b = style.path(derived), style.path(base)
    samples = []
    for y in range(int(d.bounds[1]), int(d.bounds[3]), 5):
        free = _free(intervals(_segs(d), 0.0, y), intervals(_segs(b), 0.0, y), 200)
        if len(free) == 1:
            samples.append((y, (free[0][0] + free[0][1]) / 2, free[0][1] - free[0][0]))
    ys = [y for y, _, _ in samples]
    xs = [x for _, x, _ in samples]
    my, mx = statistics.mean(ys), statistics.mean(xs)
    dxdy = (sum((y - my) * (x - mx) for y, x in zip(ys, xs))
            / sum((y - my) ** 2 for y in ys))
    return statistics.median(w for _, _, w in samples) * math.cos(math.atan(dxdy))


def _ref_thickness(style, ref):
    """
    Thickness of the style's own analogous stroke, measured where it lies
    outside its base letter's ink (in the italic styles Đ đ Ø ɇ … are drawn
    afresh, not built on D d O e, so the difference of the outlines is not
    the stroke alone).
    """
    derived, base = ref
    if derived in DIAGONALS:
        return _diagonal_thickness(style, derived, base)
    return _bar_thickness(style, derived, base)


# ------------------------------------------------------------
# Recipes
# ------------------------------------------------------------

def _segments(path):
    """The outline's segments: ("l", [p0, p1]) or ("c", [p0, p1, p2, p3])."""
    out, cur, start = [], None, None
    for op, pts in _recording(path):
        if op == "moveTo":
            cur = start = pts[0]
        elif op == "lineTo":
            out.append(("l", [cur, pts[0]]))
            cur = pts[0]
        elif op == "curveTo":
            out.append(("c", [cur, *pts]))
            cur = pts[-1]
        elif op == "closePath":
            if cur != start:
                out.append(("l", [cur, start]))
            cur = start
    return out


def _bezier(p, t):
    if len(p) == 2:
        return tuple(p[0][k] + (p[1][k] - p[0][k]) * t for k in (0, 1))
    a, b, c, d = p
    return tuple((1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * b[k] + 3 * (1 - t) * t * t * c[k]
                 + t ** 3 * d[k] for k in (0, 1))


def _segment_at(path, y, x):
    """The segment of the outline that crosses height y nearest x."""
    best = None
    for kind, p in _segments(path):
        pts = [_bezier(p, i / 40) for i in range(41)]
        for a, b in zip(pts, pts[1:]):
            if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
                xx = a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
                if best is None or abs(xx - x) < best[0]:
                    best = (abs(xx - x), kind, p)
    return best[1], best[2]


def _straight_end(path, y, x, down):
    """
    Where the straight edge through (x, y) ends, going down (or up): the end
    of that line, or, if the outline there is already a curve, where the
    curve begins.
    """
    kind, p = _segment_at(path, y, x)
    ys = (p[0][1], p[-1][1])
    if kind == "l":
        return min(ys) if down else max(ys)
    return max(ys) if down else min(ys)


def _stem_width(style, char="I", y=300):
    x0, x1 = _interval(style.path(char), y, style.slope, 0)
    return x1 - x0


def copied(dst, src, char):
    """src's glyph, slanted to dst's angle and pushed outward by half the stems' difference."""
    path = src.path(char)
    shear = dst.slope - src.slope
    path = _moved(path, (1, 0, shear, 1, 0, 0))
    grow = (_stem_width(dst) - _stem_width(src)) / 2
    if abs(grow) > 0.5:
        top = path.bounds[3]
        path = _from_recording(embolden(_recording(path), grow))
        # Pushing outward raises the top by `grow` too: scale back to the same
        # height above the baseline (x by the shear, so the slant is kept).
        k = top / (top + grow)
        path = _moved(path, (1, 0, (k - 1) * dst.slope, k, grow, 0))
    return path, src.advance(char) + 2 * max(grow, 0), (
        f"{src.key}'s {char}" + (f" slanted (tan {shear:.3f})" if shear else "")
        + (f", pushed outward by {grow:.1f} (stem I {_stem_width(dst):.0f} vs {_stem_width(src):.0f})"
           if abs(grow) > 0.5 else ""))


def turned(style, letter):
    """
    The style's letter turned 180°, as the designer turned regular's Ⅎ Ɐ Ʌ:
    its highest point comes down to the bottom of the flat serifs (H's lowest
    point, -2 in regular), so that a pointed top (A's apex) does not
    overshoot below the baseline; across, about the middle of the advance lane
    at that height, so the sidebearings swap.
    """
    w = style.advance(letter)
    top = style.path(letter).bounds[3]
    bottom = style.path("H").bounds[1]
    cy = (top + bottom) / 2
    cx = w / 2 + cy * style.slope
    path = _path(style.glyphs, style.name(letter), (-1, 0, 0, -1, 2 * cx, 2 * cy))
    return path, w, f"{style.key}'s {letter} turned about ({cx:.0f}, {cy:.1f})"


# ------------------------------------------------------------
# The letters
# ------------------------------------------------------------

JOINS = {}     # (char, style) -> joining height of the grafts, for the sheet's figures
OVERLAYS = {}  # (char, style) -> the donor glyph as placed by its graft, drawn under the figure


U_HOOK_LSB = 10


def _hull(points):
    """Convex hull (monotone chain), counter-clockwise."""
    pts = sorted(set((round(x, 3), round(y, 3)) for x, y in points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _line_through(path, y1, y2, index, side):
    """The straight edge (side 0 left, 1 right) of interval `index`, through y1 and y2: x(y)."""
    a = intervals(_segs(path), 0.0, y1)[index][side]
    b = intervals(_segs(path), 0.0, y2)[index][side]
    return lambda y: a + (b - a) * (y - y1) / (y2 - y1)


HOOK_DONORS = ("ʈ", "ɽ")   # the hooks whose stem runs straight closest to their bottom


def _crossbar_band(style, glyph="J"):
    """
    (y0, y1) of the crossbar across the stem of the italic J (None if it has
    none): the heights between 150 and 480 where the ink is wider than the
    stem by more than 4 units.
    """
    path, sl = style.path(glyph), style.slope
    rows = []
    for y in [150.5 + 2 * i for i in range(165)]:
        iv = intervals(_segs(path), sl, y)
        if len(iv) == 1:
            rows.append((y, iv[0][1] - iv[0][0]))
    stem = statistics.median(w for _, w in rows)
    wide = [y for y, w in rows if w > stem + 4]
    return (min(wide) - 2, max(wide) + 2) if wide else None


# Regular Ɇ is regular E with the combining long solidus overlay U+0338 over
# it, moved right 610 (the stroke's ends are U+0338's to the unit): the
# solidus crosses half E's height 23 units left of E's centre.
SOLIDUS_OFFSET = -23.0

# The long solidus U+0338 of semibold and semibold italic is the short one
# (it spans -28..454, U+0337's size): redrawn as the matching style's, moved
# as that style's U+0337 is (semibold's U+0337 is regular's to the unit;
# semibold italic's is italic's moved right 12, as stage 3 copies italic marks).
LONG_SOLIDUS_SOURCE = {"semibold": ("regular", 0), "semibold_italic": ("italic", 12)}


def _long_solidus(style, styles):
    """The style's long solidus U+0338 (redrawn for semibold and semibold italic). Returns (path, note)."""
    if style.key in LONG_SOLIDUS_SOURCE:
        src, dx = LONG_SOLIDUS_SOURCE[style.key]
        return _moved(styles[src].path("\u0338"), (1, 0, 0, 1, dx, 0)), f"U+0338 redrawn from {src}'s"
    return style.path("\u0338"), f"{style.key}'s U+0338"


def _de_slanted_centre(path, slope, y):
    """The middle of a glyph at height y: the centre of its de-slanted bounding box, at y."""
    xs = [x - yy * slope for seg in _segs(path) for x, yy in seg]
    return (min(xs) + max(xs)) / 2 + y * slope


def _placed_solidus(style, styles):
    """
    The long solidus over the style's E: its centreline crosses half E's
    height SOLIDUS_OFFSET left of E's middle there (the de-slanted centre,
    so that in the italics the middle follows the slant).
    """
    sol, src = _long_solidus(style, styles)
    e = style.path("E")
    ym = (e.bounds[1] + e.bounds[3]) / 2
    a, b = intervals(_segs(sol), 0.0, ym)[0]
    dx = _de_slanted_centre(e, style.slope, ym) + SOLIDUS_OFFSET - (a + b) / 2
    return _moved(sol, (1, 0, 0, 1, dx, 0)), src


# ============================================================
# Constructions (rebuilt 2026-11-13): components, not boolean operations
# ============================================================
#
# Every draft is built the way a font source builds a glyph: the base letter's
# own contours (a reference, under a plain transform), plus a part that is
# either a glyph of the font (an overlay mark U+0335-U+0338, a turned or moved
# letter) or one simple contour taken once from the designer's own glyph; or a
# splice of two contours, cut where they cross a line and joined there. The
# drafts keep the components' own points and overlap where the components
# overlap (font generation merges them). Boolean operations are used only to
# measure (fits, mismatches) and to take a part out of a designer's glyph once.
#
# In regular the designer built most of these letters the same way (fits by
# translation, ink mismatch): Ɇ = E + U+0338 (0.2%), ɇ = e + U+0337 (0.3%),
# Ƚ = L + U+0336 (0.2%), Ɍ = R + U+0335 (1.1%), ẝ = ſ + U+0335 (1.5%),
# Ɨ = I + U+0335, ƚ = l + U+0335, Đ đ = D d + U+0335, Ɉ = J + U+0336 (3.2%),
# ꞓ = c + U+0335 (4.2%), Ħ Ɏ = H Y + U+0336 (4.5%, 5.5%).


def _cs(style, char, matrix=(1, 0, 0, 1, 0, 0)):
    """The style's glyph as contours (decomposed), transformed."""
    return gc.contours_of(style.glyphs, style.name(char), matrix)


def _as_path(contours):
    """Contours as one pathops path, overlaps resolved: for measuring only."""
    p = pathops.Path()
    gc.draw(contours, p.getPen())
    return pathops.simplify(p, keep_starting_points=False)


def _path_contours(path):
    """A pathops path's contours (no boolean operation: its own points)."""
    return gc._from_recording(_recording(path))


def _ref_x(style, base_path, ref, y):
    """
    Where a part is placed across, at height y: "centre", the base's
    de-slanted centre; ("stem", i), the middle of its i-th ink interval;
    "pair", halfway between the middles of its first two intervals.
    """
    if ref == "centre":
        return _de_slanted_centre(base_path, style.slope, y)
    pairs = intervals(_segs(base_path), 0.0, y)
    if ref == "extent":
        return (pairs[0][0] + pairs[-1][1]) / 2
    if ref == "pair":
        return (sum(pairs[0]) + sum(pairs[1])) / 4
    return sum(pairs[ref[1]]) / 2


# ---------- bars: the base and a stroke overlay mark ----------

# char: (base letters [(letter, dx)], overlay mark, reference, the style's own
# analogous stroke for its thickness)
BAR_SPECS = {
    "Ɍ": ([("R", 0)], "\u0335", ("stem", 0), ("Đ", "D")),
    "Ɏ": ([("Y", 0)], "\u0336", "centre", ("Ƚ", "L")),
    "ɏ": ([("y", 0)], "\u0336", "extent", ("đ", "d")),
    "Ɉ": ([("J", 50)], "\u0336", ("stem", 0), ("Đ", "D")),
    "ẝ": ([("ſ", 0)], "\u0335", ("stem", 0), ("đ", "d")),
    "ꞓ": ([("c", 85)], "\u0335", "centre", ("đ", "d")),
    "ỻ": ([("l", 10), ("l", "advance")], "\u0336", "pair", ("đ", "d")),
    "Ʉ": ([("U", 0)], "\u0336", "pair", ("Đ", "D")),
}
_FITS = {}


def _base_parts(style, spec):
    """The base letters of a spec, placed: [(letter, dx)] with "advance" for the first's advance."""
    return [(b, style.advance(spec[0][0]) if dx == "advance" else dx) for b, dx in spec]


def _mark_box(path):
    x0, y0, x1, y1 = path.bounds
    return (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0


def _fit_bar(src, char):
    """
    The overlay mark's placement in src's own glyph: its centre (cx, cy) and
    scale (sx, sy), fitted to the designer's glyph by least ink mismatch
    (coordinate descent). Returns ((cx, cy, sx, sy), mismatch).
    """
    key = (src.key, char)
    if key in _FITS:
        return _FITS[key]
    bases, mark, _, _ = BAR_SPECS[char]
    d = src.path(char)
    b = _union(*(src.path(l, dx) for l, dx in _base_parts(src, bases)))
    m = src.path(mark)
    mcx, mcy, _, _ = _mark_box(m)
    add = _diff(d, b)
    ab = add.bounds
    p = [(ab[0] + ab[2]) / 2, (ab[1] + ab[3]) / 2, 1.0, 1.0]

    def err(q):
        cx, cy, sx, sy = q
        return _xor_ratio(_union(b, _moved(m, (sx, 0, 0, sy, cx - sx * mcx, cy - sy * mcy))), d)
    e = err(p)
    steps = [16.0, 16.0, 0.2, 0.2]
    for _ in range(6):
        for i in range(4):
            for sign in (1, -1):
                while True:
                    q = list(p)
                    q[i] += sign * steps[i]
                    if q[2] <= 0.1 or q[3] <= 0.1:
                        break
                    e2 = err(q)
                    if e2 < e - 1e-6:
                        p, e = q, e2
                    else:
                        break
        steps = [s / 2 for s in steps]
    _FITS[key] = (p, e)
    return p, e


def draft_bar(style, styles, char, src_key="regular", base_contours=None, base_path=None):
    """
    A letter that is its base with a stroke overlay mark (U+0335 or U+0336)
    across it. The mark's placement in the designer's glyph (fitted in
    src_key's style) gives the rule: its centre's height, its offset across
    from the reference (a stem's middle, or the base's de-slanted centre)
    at that height, and the bar's length; the thickness is the fitted one
    scaled by the style's own analogous stroke (Đ, Ƚ, đ) against src's. The
    style's own mark is scaled to that length and thickness. base_contours,
    base_path: a base other than the plain letters (J without its crossbar).
    """
    bases, mark, ref, tref = BAR_SPECS[char]
    src = styles[src_key]
    (cx, cy, sx, sy), fit = _fit_bar(src, char)
    src_base = _union(*(src.path(l, dx) for l, dx in _base_parts(src, bases)))
    offset = cx - _ref_x(src, src_base, ref, cy)
    _, _, w_src, h_src = _mark_box(src.path(mark))
    width = sx * w_src
    thick = sy * h_src * _ref_thickness(style, tref) / _ref_thickness(src, tref)
    m = style.path(mark)
    mcx, mcy, w, h = _mark_box(m)
    placed = _base_parts(style, bases)
    if base_contours is None:
        base_contours = [c for l, dx in placed for c in _cs(style, l, (1, 0, 0, 1, dx, 0))]
        base_path = _union(*(style.path(l, dx) for l, dx in placed))
    x = _ref_x(style, base_path, ref, cy) + offset
    k_x, k_y = width / w, thick / h
    bar = _cs(style, mark, (k_x, 0, 0, k_y, x - k_x * mcx, cy - k_y * mcy))
    # The designer's semibold Ɉ has J's advance width (380) without the shift of J in BAR_SPECS: the
    # revision has the shift, so it takes the rule's advance width, J's + 82 as in the other styles (2026-12-31).
    if style.has(char) and char != "Ɉ":
        advance = style.advance(char)
    else:
        advance = src.advance(char) + sum(style.advance(l) - src.advance(l) for l, _ in bases)
    return base_contours + bar, advance, (
        f"{' + '.join(l for l, _ in bases)} + U+{ord(mark):04X} (the style's own), placed as in {src_key}'s"
        f" {char} (fit {100 * fit:.1f}%): centre at y {cy:.0f}, {offset:+.0f} across from the"
        f" {'de-slanted centre' if ref == 'centre' else 'stems' if ref == 'pair' else 'outer edges' if ref == 'extent' else 'stem'},"
        f" {width:.0f} long,"
        f" {thick:.0f} thick (own {tref[0]})")


def _middle_bar_bottom(style, r_path):
    """The lower edge of R's own middle bar (where the lower bowl meets the stem): scanned just right of the stem."""
    sl = style.slope
    a, b = intervals(_segs(r_path), sl, 200.5)[0]
    ink = [y10 / 10 for y10 in range(2000, 4800, 5) if r_path.contains((b + y10 / 10 * sl + 12, y10 / 10))]
    return ink[0], b


R_BAR_OVERHANG = 86   # regular Ɍ: the bar sticks out 86 left of the stem (18 to 104)


def draft_R_bar(style, styles):
    """
    Ɍ: R and the left half of a stroke overlay U+0335: the style's own mark,
    scaled to run from R_BAR_OVERHANG left of the stem into the stem's middle
    (its right end hidden in the stem), its lower edge on the lower edge of
    R's own middle bar (as regular's: 291 both), as thick as the style's Đ bar.
    """
    r = style.path("R")
    bottom, _ = _middle_bar_bottom(style, r)
    thick = _ref_thickness(style, ("Đ", "D"))
    yc = bottom + thick / 2
    # The stem's edges at the bar's height: measured below the middle bar (at
    # y 200, de-slanted, where the stem stands alone) and carried up the slant.
    sa, sb = intervals(_segs(r), style.slope, 200.5)[0]
    a, b = sa + yc * style.slope, sb + yc * style.slope
    middle = (a + b) / 2
    # The mark scaled to run from the overhang to the stem's right edge, then
    # cut along the stem's centre line (parallel to the stem) and closed there
    # by one straight edge: its left half only, nothing right of the stem.
    left, right = a - R_BAR_OVERHANG, b
    m = style.path("\u0335")
    mcx, mcy, w, h = _mark_box(m)
    kx, ky = (right - left) / w, thick / h
    mark = _cs(style, "\u0335", (kx, 0, 0, ky, (left + right) / 2 - kx * mcx, yc - ky * mcy))[0]
    sl = style.slope
    line = (middle + (0 - yc) * sl, 0.0, middle + (1000 - yc) * sl, 1000.0)    # upward: left of it is kept
    cr = sorted(gc.crossings(mark, line), key=lambda c: c[2][1])
    half = gc.join(_path_on_side(mark, cr[-1], cr[0], line, 1))
    if gc.signed_area(half) < 0:
        half = gc.reverse(half)
    return _cs(style, "R") + [half], style.advance("R"), (
        f"R + the left half of U+0335 (the style's own, cut along the stem's centre line and closed"
        f" there): from {R_BAR_OVERHANG} left of the stem to the stem's middle, lower edge on R's middle"
        f" bar ({bottom:.0f}), {thick:.0f} thick (own Đ); {len(half)} points")


def draft_ll(style, styles):
    """
    ỻ: two l's and regular's tie bar, blunt as regular's (the bar is a tie
    making the two l's one letter, as in Middle Welsh manuscripts; not a
    stroke overlay, whose ends are rounded): one four-point contour, as
    high as regular's, as thick as regular's times the style's own đ bar
    against regular's, overhanging the two l's outer edges as regular's
    does (measured at its middle, in de-slanted coordinates), its ends
    parallel to the stems.
    """
    src = styles["regular"]

    def pair(st, path_only=True):
        return [("l", 10), ("l", st.advance("l"))]

    def outer_edges(st, y):
        b = _union(*(st.path(l, dx) for l, dx in pair(st)))
        pairs = intervals(_segs(b), st.slope, y)
        return pairs[0][0], pairs[-1][1]
    d = src.path("ỻ")
    base = _union(*(src.path(l, dx) for l, dx in pair(src)))
    pieces = [c for c in _contours(_diff(d, base)) if abs(c.area) > MIN_PIECE]
    x0, y0 = min(c.bounds[0] for c in pieces), min(c.bounds[1] for c in pieces)
    x1, y1 = max(c.bounds[2] for c in pieces), max(c.bounds[3] for c in pieces)
    yc = (y0 + y1) / 2
    a, b = outer_edges(src, yc)
    over_l, over_r = a - x0, x1 - b
    t = (y1 - y0) * _ref_thickness(style, ("đ", "d")) / _ref_thickness(src, ("đ", "d"))
    sa, sb = outer_edges(style, yc)
    sl = style.slope
    left, right = sa - over_l, sb + over_r
    lo, hi = yc - t / 2, yc + t / 2
    bar = [((left + lo * sl, lo), (right + lo * sl, lo)), ((right + lo * sl, lo), (right + hi * sl, hi)),
           ((right + hi * sl, hi), (left + hi * sl, hi)), ((left + hi * sl, hi), (left + lo * sl, lo))]
    ls = [c for l, dx in pair(style) for c in _cs(style, l, (1, 0, 0, 1, dx, 0))]
    advance = src.advance("ỻ") + 2 * (style.advance("l") - src.advance("l"))
    return ls + [bar], advance, (
        f"two l's and regular's tie bar as one blunt contour: {right - left:.0f} long (overhanging the"
        f" l's outer edges {over_l:.0f} and {over_r:.0f}, as regular's), {t:.0f} thick (own đ), centre at y {yc:.0f}")


def _bar_rows(st, char, base):
    """Heights where the designer's char reaches more than 20 left of its base (the bar), with both intervals."""
    d, b = st.path(char), st.path(base)
    rows = []
    for y10 in range(4000, 7000, 5):
        y = y10 / 10 + 0.05
        di, bi = intervals(_segs(d), st.slope, y), intervals(_segs(b), st.slope, y)
        if di and bi and di[0][0] < bi[0][0] - 20:
            rows.append((y, di[0], bi[0]))
    return rows


def draft_s_bar(style, styles):
    """
    ẝ: ſ and a blunt bar (as the designer's regular and italic ẝ, and as
    ỻ's tie bar; not U+0335, whose ends are rounded) as one four-point
    contour, its ends parallel to the stem. One rule in every style
    (2026-11-14): regular's height and overhangs, measured at the bar's
    middle in de-slanted coordinates (left 77, right 92 of the stem: about
    45% / 55%), so that the bar is as long as the stem is wide plus
    regular's overhangs; thickness regular's times the style's own đ bar
    against regular's. Italic's designer ẝ is reversed (101 / 71); the
    rule's italic is a revision beside it.
    """
    src = styles["regular"]
    rows = _bar_rows(src, "ẝ", "ſ")
    y0, y1 = rows[0][0] - 0.05, rows[-1][0] + 0.05
    yc = (y0 + y1) / 2
    (x0, x1), = [r[1] for r in rows if abs(r[0] - yc) < 3][:1]
    a, b = intervals(_segs(src.path("ſ")), 0.0, yc)[0]
    over_l, over_r = a - x0, x1 - b
    t = (y1 - y0) * _ref_thickness(style, ("đ", "d")) / _ref_thickness(src, ("đ", "d"))
    sl = style.slope
    sa, sb = intervals(_segs(style.path("ſ")), sl, yc)[0]
    left, right = sa - over_l, sb + over_r
    lo, hi = yc - t / 2, yc + t / 2
    bar = [((left + lo * sl, lo), (right + lo * sl, lo)), ((right + lo * sl, lo), (right + hi * sl, hi)),
           ((right + hi * sl, hi), (left + hi * sl, hi)), ((left + hi * sl, hi), (left + lo * sl, lo))]
    return _cs(style, "ſ") + [bar], style.advance("ſ"), (
        f"ſ + a blunt bar as one contour: {right - left:.0f} long (overhanging the stem {over_l:.0f} left"
        f" and {over_r:.0f} right, as regular's), {t:.0f} thick (own đ), centre at y {yc:.0f}")


# ---------- parts taken once from the designer's glyph ----------

def _hull_polygon(points, tol=1.5):
    hull = _hull(points)
    segs = gc.merge_lines([(hull[i], hull[(i + 1) % len(hull)]) for i in range(len(hull))], tol)
    return segs


def _part(src, char, base, base_dx, convex):
    """
    The part a designer's letter adds to its base, as one contour: the pieces
    of the glyph outside the base, with the base's ink between them (the
    stroke's middle, across the stem). convex: a straight stroke, taken as
    the convex hull of the pieces (ẜ's is a rectangle); else the pieces
    joined through the base inside their hull (ꝥ's swelling ends kept).
    Returns contours.
    """
    d, b = src.path(char), src.path(base, base_dx)
    pieces = [c for c in _contours(_diff(d, b)) if abs(c.area) > MIN_PIECE]
    pts = [p for c in pieces for seg in _segs(c) for p in seg]
    hull = _hull_polygon(pts)
    if convex:
        return [hull]
    return [_stroke_from_terminals(pieces, b)]


def _stroke_from_terminals(pieces, base):
    """
    A stroke through a stem, from the two pieces that stick out on either
    side (its terminals): each piece without its edge along the stem, the
    two joined by straight lines across the stem, points left on a straight
    edge dropped. (Not the stem's ink inside the stroke: that left a square
    "buckle" of stem edges in the middle of the stroke.)
    """
    def on_stem(p):
        return base.contains((p[0] - 2, p[1])) != base.contains((p[0] + 2, p[1]))

    ends = []
    for c in pieces:
        segs = gc._from_recording(_recording(c))[0]
        n = len(segs)
        cut = [all(on_stem(q) for q in (sg[0], gc._point(sg, 0.5), sg[-1])) for sg in segs]
        i = next(k for k in range(n) if cut[k] and not cut[k - 1])
        j = i
        while cut[(j + 1) % n]:
            j = (j + 1) % n
        open_path = [segs[(j + 1 + k) % n] for k in range(n - ((j - i) % n + 1))]
        ends.append(open_path)
    p, q = ends
    best = None
    for qq in (q, gc.reverse_path(q)):
        c = gc.join(p, qq)
        a = abs(gc.signed_area(c))
        if best is None or a > best[0]:
            best = (a, c)
    contour = best[1]
    if gc.signed_area(contour) < 0:
        contour = gc.reverse(contour)
    return gc.merge_lines(contour, 2.0)


PART_SPECS = {
    # char: (base, base dx, convex, the style's own analogous stroke, reference)
    "ẜ": ("ſ", 0, True, ("ɇ", "e"), ("stem", 0)),
    "ꝥ": ("þ", 30, False, ("đ", "d"), ("stem", 0)),
}


def draft_part(style, styles, char, src_key="regular"):
    """
    The base with a part taken from src's glyph: placed at the same height and
    offset across from the stem, slanted to the style's angle about its own
    centre, thickened as the style's own analogous stroke is thicker.
    """
    base, bdx, convex, tref, ref = PART_SPECS[char]
    src = styles[src_key]
    part = _part(src, char, base, bdx, convex)
    x0, y0, x1, y1 = gc.bounds(part)
    cy = (y0 + y1) / 2
    src_path = _as_path(part)
    cx = _de_slanted_centre(src_path, src.slope, cy)
    offset = cx - _ref_x(src, src.path(base, bdx), ref, cy)
    shear = style.slope - src.slope
    part = gc.transform(part, (1, 0, shear, 1, -shear * cy, 0))
    ratio = _ref_thickness(style, tref) / _ref_thickness(src, tref)
    thickness = _shape(_as_path(part))[2]
    grow = (ratio - 1) * thickness / 2
    if abs(grow) > 0.25:
        rec = []
        for c in part:
            sub = []
            gc.draw([c], _ListPen(sub))
            rec += embolden(sub, grow)
        part = gc._from_recording(rec)
    base_path = style.path(base, bdx)
    x = _ref_x(style, base_path, ref, cy) + offset
    now = _de_slanted_centre(_as_path(part), style.slope, cy)
    part = gc.transform(part, (1, 0, 0, 1, x - now, 0))
    advance = style.advance(base) + src.advance(char) - src.advance(base)
    return _cs(style, base, (1, 0, 0, 1, bdx, 0)) + part, advance, (
        f"{style.key}'s {base} + {src_key}'s {char} stroke as one contour"
        f" ({gc.on_curve_count(part)} points), {offset:+.0f} across from the stem at y {cy:.0f},"
        + (f" slanted (tan {shear:.3f})," if shear else "") + f" × {ratio:.2f} thick (own {tref[0]})")


class _ListPen:
    """A pen recording into a list (moveTo/lineTo/curveTo/closePath tuples)."""

    def __init__(self, out):
        self.out = out

    def moveTo(self, p):
        self.out.append(("moveTo", (p,)))

    def lineTo(self, p):
        self.out.append(("lineTo", (p,)))

    def curveTo(self, *pts):
        self.out.append(("curveTo", pts))

    def closePath(self):
        self.out.append(("closePath", ()))


# ---------- references ----------

# Semibold italic only (in semibold the thick stroke may close the small
# counters; in semibold italic they are wanted, but not wide open): the stroke
# is shifted right until the counter at the lower left (between the stroke
# and E's foot) is as large as regular Ɇ's, 1523 units²; the counter under
# the middle arm then opens, and the one above it stays open.
SOLIDUS_SHIFTED = {"semibold_italic"}
REGULAR_LOWER_COUNTER = 1523


def _small_counters(contours, big=20000):
    """The areas of the merged letter's small counters (holes under `big`)."""
    p = _as_path(contours)
    return [abs(c.area) for c in p.contours if abs(c.area) < big and c.clockwise != p.clockwise]


def _shift_to_regular_counter(e, sol, limit=24):
    """The rightward shift (0..limit) that brings the largest small counter nearest regular's lower-left one."""
    best = None
    for dx in range(0, limit + 1):
        holes = _small_counters(e + _path_contours(_moved(sol, (1, 0, 0, 1, dx, 0))))
        if len(holes) < 3:
            continue
        err = abs(max(holes) - REGULAR_LOWER_COUNTER)
        if best is None or err < best[0]:
            best = (err, dx, holes)
    return best[1], best[2]


def draft_E_solidus_c(style, styles):
    """Ɇ: the style's E and its long solidus U+0338, as regular's Ɇ is built."""
    sol, src = _placed_solidus(style, styles)
    e = _cs(style, "E")
    note = ""
    if style.key in SOLIDUS_SHIFTED:
        dx, holes = _shift_to_regular_counter(e, sol)
        sol = _moved(sol, (1, 0, 0, 1, dx, 0))
        note = (f"; shifted right {dx}, the lower-left counter as large as regular's ({REGULAR_LOWER_COUNTER} units²):"
                f" small counters {', '.join(str(round(h)) for h in sorted(holes))} units²")
    return e + _path_contours(sol), style.advance("E"), (
        f"{style.key}'s E + {src} (long solidus overlay), crossing half E's height"
        f" {-SOLIDUS_OFFSET:.0f} left of E's de-slanted centre, as in regular Ɇ" + note)


def turned_c(style, letter):
    path, w, note = turned(style, letter)
    return _path_contours(path), w, note


LL_SERIF_OVERLAP = 17  # regular Ỻ: I's right serifs reach 282, L's left serifs (L at +250) start at 265 (their extremes)


def _path_on_side(segs, ca, cb, line, side):
    """The path along the contour from crossing ca to crossing cb lying wholly on one side of the line."""
    p = gc.path_between(segs, ca, cb)
    if gc.wholly(p, line, side):
        return p
    q = gc.path_between(segs, cb, ca)
    if gc.wholly(q, line, side):
        return gc.reverse_path(q)
    raise ValueError("neither path between the crossings lies on one side of the line")


def _join_straight(a, b):
    """
    One closed contour from two open paths cut at a line, joined as regular
    Ỻ joins I and L: at each join, the pieces from each path's last on-curve
    point to its cut point go, and one straight line runs from one path's
    last on-curve point to the other's first; points then left on a straight
    line are dropped (as L's foot point).
    """
    p0, p1 = a[0][-1], a[-1][0]          # a's first and last on-curve points (after and before its cuts)
    q0, q1 = b[0][-1], b[-1][0]
    segs = list(a[1:-1]) + [(p1, q0)] + list(b[1:-1]) + [(q1, p0)]
    return gc.merge_lines(segs, 1.5)


LL_BRACKET = 0.315   # regular Ỻ: the brackets end 55 and 54 in from the stems, of a counter 173 wide
LL_BOX = 0.8         # regular Ỻ's brackets: 44 tall for 55 wide
LL_HANDLE = 0.73     # regular Ỻ's bracket handles: 0.64-0.82 of their box, 0.73 on average
LL_SHORT = 0.4       # a fitted bracket handle shorter than this (of its box) is a pinch


def _join_counter(a, b):
    """
    The counter between two stems from their inner paths cut at a line, as
    regular Ỻ's is drawn (8 points): each stem's straight edge, four brackets
    and two level lines. A bracket is one cubic from the end of the stem's
    straight edge, leaving along the stem, to a point LL_BRACKET of the
    counter's width in from the stem, arriving level, fitted to the original
    bracket and serif underside there (Schneider's fit with end tangents);
    the level lines run between the brackets at the mean height of the cut.
    a: the first stem's path, from the bottom cut up to the top cut; b: the
    other's, from the top cut down to the bottom cut.
    """
    def split_at_stem(path):
        s = max(range(len(path)), key=lambda i: math.dist(path[i][0], path[i][-1]))
        return path[:s], path[s], path[s + 1:]
    a_low, a_stem, a_high = split_at_stem(a)
    b_high, b_stem, b_low = split_at_stem(b)
    y_top = (a[-1][-1][1] + b[0][0][1]) / 2
    y_bottom = (a[0][0][1] + b[-1][-1][1]) / 2
    w_top = b_stem[0][0] - a_stem[-1][0]
    w_bottom = b_stem[-1][0] - a_stem[0][0]
    e_it = (a_stem[-1][0] + LL_BRACKET * w_top, y_top)
    e_lt = (b_stem[0][0] - LL_BRACKET * w_top, y_top)
    e_ib = (a_stem[0][0] + LL_BRACKET * w_bottom, y_bottom)
    e_lb = (b_stem[-1][0] - LL_BRACKET * w_bottom, y_bottom)

    def pts_between(run, x0, x1):
        lo, hi = min(x0, x1), max(x0, x1)
        return [q for seg in run for q in [seg[0]] + gc.sample(seg) + [seg[-1]] if lo <= q[0] <= hi]
    left, right = (-1.0, 0.0), (1.0, 0.0)
    br_ib = gc.fit_cubic(e_ib, left, a_stem[0], gc.tangent_out(a_stem),
                         pts_between(a_low, e_ib[0], a_stem[0][0]))
    br_it = gc.fit_cubic(a_stem[-1], gc.tangent_in(a_stem), e_it, right,
                         pts_between(a_high, a_stem[-1][0], e_it[0]))
    br_lt = gc.fit_cubic(e_lt, right, b_stem[0], gc.tangent_out(b_stem),
                         pts_between(b_high, e_lt[0], b_stem[0][0]))
    br_lb = gc.fit_cubic(b_stem[-1], gc.tangent_in(b_stem), e_lb, left,
                         pts_between(b_low, b_stem[-1][0], e_lb[0]))
    # A fitted bracket with a handle shorter than LL_SHORT of its box (where
    # the donor's bracket is a long sweep, as semibold italic I's top right)
    # falls back to regular Ỻ's proportions: a box LL_BOX as tall as wide,
    # the stem's straight edge running on to meet it, handles LL_HANDLE of the box.
    def handles_ok(br):
        p0, p1, p2, p3 = br
        w, h = abs(p3[0] - p0[0]), abs(p3[1] - p0[1])
        r = [math.dist(p0, p1), math.dist(p2, p3)]
        boxes = [h if abs(p1[1] - p0[1]) > abs(p1[0] - p0[0]) else w,
                 w if abs(p1[1] - p0[1]) > abs(p1[0] - p0[0]) else h]
        return all(rr >= LL_SHORT * bb for rr, bb in zip(r, boxes))

    def on_stem(stem, y):
        (x0, y0), (x1, y1) = stem[0], stem[-1]
        return (x0 + (x1 - x0) * (y - y0) / (y1 - y0), y)

    def designed(stem_pt_y, end, up_from_stem):
        """A bracket from the stem (at the height LL_BOX of the width from `end`) to `end`."""
        w = abs(end[0] - on_stem(stem_ref, end[1])[0])
        start = on_stem(stem_ref, end[1] - LL_BOX * w if up_from_stem else end[1] + LL_BOX * w)
        u = gc.tangent_out(stem_ref) if up_from_stem else gc.tangent_in(stem_ref)
        if not up_from_stem:
            u = (-u[0], -u[1])
        h = abs(end[1] - start[1])
        lvl = (1.0 if end[0] > start[0] else -1.0, 0.0)
        return (start, (start[0] + u[0] * LL_HANDLE * h, start[1] + u[1] * LL_HANDLE * h),
                (end[0] - lvl[0] * LL_HANDLE * w, end[1]), end)
    if not handles_ok(br_it):
        stem_ref = a_stem
        br_it = designed(None, e_it, True)
        a_stem = (a_stem[0], br_it[0])
    if not handles_ok(br_ib):
        stem_ref = a_stem
        d = designed(None, e_ib, False)
        br_ib = tuple(reversed(d))
        a_stem = (d[0], a_stem[-1])
    if not handles_ok(br_lt):
        stem_ref = (b_stem[-1], b_stem[0])
        d = designed(None, e_lt, True)
        br_lt = tuple(reversed(d))
        b_stem = (d[0], b_stem[-1])
    if not handles_ok(br_lb):
        stem_ref = (b_stem[-1], b_stem[0])
        br_lb = designed(None, e_lb, False)
        b_stem = (b_stem[0], br_lb[0])
    return [br_ib, a_stem, br_it, (e_it, e_lt), br_lt, b_stem, br_lb, (e_lb, e_ib)]


def draft_LL_c(style, styles):
    """
    Ỻ as regular's is drawn: I and L merged where their serifs overlap. L is
    placed so that its left serifs overlap I's right serifs by
    LL_SERIF_OVERLAP (at the top); both are cut along the line through the
    middle of the overlap at the top and at the foot, and joined: I's left
    part and L's right part make the outline (its top and foot running on
    across), I's stem's right side and L's stem's left side make the counter
    between the stems (its corners the serifs' brackets). No bar is added;
    the serif ends between the stems go.
    """
    i_path = style.path("I")
    i_cs = _cs(style, "I")[0]
    top = i_path.bounds[3]
    y_top, y_foot = top - 12, 12

    def reach(path, y, right, span=40):
        """How far the serif reaches (right or left), at its extreme within `span` of the edge."""
        ys = [y + (k if y < 100 else -k) for k in range(-12, span - 12, 2)]
        xs = []
        for yy in ys:
            pairs = intervals(_segs(path), 0.0, yy + 0.5)
            if pairs:
                xs.append(pairs[-1][1] if right else pairs[0][0])
        return max(xs) if right else min(xs)
    l0 = style.path("L")
    dx = reach(i_path, y_top, True) - LL_SERIF_OVERLAP - reach(l0, y_top, False)
    l_path = style.path("L", dx)
    l_cs = _cs(style, "L", (1, 0, 0, 1, dx, 0))[0]
    # The cutting line through the middle of the overlap, at the top and at the foot.
    x_t = (reach(i_path, y_top, True) + reach(l_path, y_top, False)) / 2
    x_f = (reach(i_path, y_foot, True) + reach(l_path, y_foot, False)) / 2
    line = (x_f, y_foot, x_t, y_top)                   # running up: left of it is I's side
    ci = sorted(gc.crossings(i_cs, line), key=lambda c: c[2][1])
    cl = sorted(gc.crossings(l_cs, line), key=lambda c: c[2][1])
    if len(ci) != 4 or len(cl) != 4:
        raise ValueError(f"Ỻ: the serifs do not overlap on the cutting line ({len(ci)}, {len(cl)} crossings)")
    # Crossings from the bottom: foot's underside, foot's top, top serif's underside, top edge.
    outer = _join_straight(_path_on_side(i_cs, ci[3], ci[0], line, 1), _path_on_side(l_cs, cl[0], cl[3], line, -1))
    counter = _join_counter(_path_on_side(i_cs, ci[1], ci[2], line, 1), _path_on_side(l_cs, cl[2], cl[1], line, -1))
    if gc.signed_area(outer) < 0:
        outer = gc.reverse(outer)
    if gc.signed_area(counter) > 0:
        counter = gc.reverse(counter)
    src = styles["regular"]
    advance = dx + style.advance("L") + (src.advance("Ỻ") - 250 - src.advance("L"))
    return [outer, counter], advance, (
        f"{style.key}'s I and L at {dx:+.0f} (L's left serifs overlapping I's right serifs by"
        f" {LL_SERIF_OVERLAP}, as in regular), cut along the middle of the overlap and joined: one outline"
        f" ({len(outer)} points) and the counter between the stems ({len(counter)} points); no bar")


# ---------- splices ----------

def _outer(contours):
    """The index of the largest contour (the outline, as opposed to counters)."""
    return max(range(len(contours)), key=lambda i: abs(gc.signed_area(contours[i])))


def _stem_align(base_path, b_idx, donor_path, d_idx, h1, h2):
    """
    The transform that puts the donor's stem (interval d_idx) on the base's
    (interval b_idx): centre lines through h1 and h2, scaled across to the
    base's width at h1. x' = k x + cy y + c.
    """
    (b0, b1), (d0, d1) = intervals(_segs(base_path), 0.0, h1)[b_idx], intervals(_segs(donor_path), 0.0, h1)[d_idx]
    (B0, B1), (D0, D1) = intervals(_segs(base_path), 0.0, h2)[b_idx], intervals(_segs(donor_path), 0.0, h2)[d_idx]
    k = (b1 - b0) / (d1 - d0)
    c1 = (b0 + b1) / 2 - k * (d0 + d1) / 2
    c2 = (B0 + B1) / 2 - k * (D0 + D1) / 2
    cy = (c2 - c1) / (h2 - h1)
    return (k, 0, cy, 1, c1 - cy * h1, 0), k


def _splice_at(base_cs, donor_cs, y, b_idx, d_idx, keep_base_above, donor_y=None):
    """
    Splice the base's outline and the donor's at height y (the donor's own
    at donor_y), where interval b_idx of the base and d_idx of the donor
    cross it; the base's other contours kept, the donor's kept if they lie
    wholly on its kept side. Points left on a straight edge at the join are
    dropped.
    """
    donor_y = y if donor_y is None else donor_y
    bo, do = _outer(base_cs), _outer(donor_cs)
    bp, dp = _as_path([base_cs[bo]]), _as_path([donor_cs[do]])
    probe_b = y + (0.5 if keep_base_above else -0.5)
    probe_d = donor_y + (-0.5 if keep_base_above else 0.5)
    ba = intervals(_segs(bp), 0.0, probe_b)[b_idx]
    da = intervals(_segs(dp), 0.0, probe_d)[d_idx]
    spliced = gc.splice(base_cs[bo], donor_cs[do], gc.horizontal(y), ba, da,
                        keep_base_left=keep_base_above, donor_line=gc.horizontal(donor_y))
    near = lambda p: min(abs(p[1] - y), abs(p[1] - donor_y)) < 1.5
    spliced = gc.merge_lines(spliced, 1.5, near)
    others = [c for i, c in enumerate(base_cs) if i != bo]
    for i, c in enumerate(donor_cs):
        if i == do:
            continue
        _, cy0, _, cy1 = gc.bounds([c])
        if (keep_base_above and cy1 < donor_y) or (not keep_base_above and cy0 > donor_y):
            others.append(c)
    return [spliced] + others


def _join_height(base_path, b_idx, donor_path, d_idx, probe=250.5, down=True, cap=None):
    """Where both stems' straight edges end (see `graft`), capped below a crossbar."""
    ends = []
    for path, index in ((base_path, b_idx), (donor_path, d_idx)):
        x0, x1 = intervals(_segs(path), 0.0, probe)[index]
        ends += [_straight_end(path, probe, x0, down), _straight_end(path, probe, x1, down)]
    y = math.ceil(max(ends)) if down else math.floor(min(ends))
    return min(y, cap) if cap is not None else y


def draft_M_hook_c(style):
    """Ɱ: M spliced with J's hook where both stems are straight; the leg runs straight into the hook."""
    m_path, j_path = style.path("M"), style.path("J")
    band = _crossbar_band(style)
    y = _join_height(m_path, -1, j_path, 0, cap=None if band is None else math.floor(band[0]) - 3)
    j_cs = _cs(style, "J")
    if band is not None and y >= band[0] - 10:
        # J's stem is a curve all the way below its crossbar (semibold italic): no
        # straight stretch to join at. Take J without its crossbar (smoothed) and
        # join lower, at the lowest height where lining J's stem up with M's leg
        # shears it no more than just below the bar does (within 0.005).
        j_cs = draft_J_nobar(style)
        j_path = _as_path(j_cs)
        top_shear = _stem_align(m_path, -1, j_path, 0, y + 2.5, y + 40.5)[0][2]
        low = _join_height(m_path, -1, m_path, -1)
        for cand in range(math.ceil(low) + 10, y, 10):
            if abs(_stem_align(m_path, -1, j_path, 0, cand + 2.5, cand + 40.5)[0][2] - top_shear) <= 0.005:
                y = cand
                break
        matrix, k = _stem_align(m_path, -1, j_path, 0, y + 2.5, y + 40.5)
    else:
        matrix, k = _stem_align(m_path, -1, j_path, 0, y + 2.5, y + (60.5 if band else 100.5))
    donor = gc.transform(j_cs, matrix)
    out = _splice_at(_cs(style, "M"), donor, y, -1, 0, True)
    JOINS[("Ɱ", style.key)] = y
    OVERLAYS[("Ɱ", style.key)] = _as_path(donor)
    return out, style.advance("M"), f"{style.key}'s M spliced with J's hook at y {y}, stem × {k:.2f} across"


def draft_u_hook_c(style):
    """ꭒ: u spliced with ɿ's fishhook at y 200 (u's left stem)."""
    u_path, r_path = style.path("u"), style.path("ɿ")
    y = 200
    matrix, k = _stem_align(u_path, 0, r_path, 0, y - 2.5, y - 100.5)
    donor = _cs(style, "ɿ", matrix)
    out = _splice_at(_cs(style, "u"), donor, y, 0, 0, keep_base_above=False)
    shift = r_path.bounds[0] + U_HOOK_LSB - gc.bounds(out)[0]
    out = gc.transform(out, (1, 0, 0, 1, shift, 0))
    JOINS[("ꭒ", style.key)] = y
    OVERLAYS[("ꭒ", style.key)] = _moved(_as_path(donor), (1, 0, 0, 1, shift, 0))
    return out, round(style.advance("u") + shift), (
        f"{style.key}'s u spliced with ɿ's fishhook at y {y}, stem × {k:.2f};"
        f" moved {shift:+.0f} for ɿ's left sidebearing + {U_HOOK_LSB}")


def draft_q_tail_c(style):
    """
    ɋ: q's own straight descender spliced with a hook (ʈ's, or regular ɽ's)
    moved down to g's depth, where both are straight (`hook_tail`'s choice).
    """
    q = style.path("q")
    a, _ = intervals(_segs(q), 0.0, -50.5)[-1]
    top = _straight_end(q, -50.5, a, False)
    target = style.path("g").bounds[1]
    for donor in HOOK_DONORS:
        d = style.path(donor)
        dy = target - d.bounds[1]
        d = _moved(d, (1, 0, 0, 1, 0, dy))
        probe = 150.5 + dy
        x0, x1 = intervals(_segs(d), 0.0, probe)[0]
        y = math.ceil(max(_straight_end(d, probe, x0, True), _straight_end(d, probe, x1, True)))
        if y <= top:
            break
    y = min(y, math.floor(top) - 2)
    # The donor's stem on q's descender (lines through -40.5 and -90.5, extended).
    e_l = _line_through(q, -40.5, -90.5, -1, 0)
    e_r = _line_through(q, -40.5, -90.5, -1, 1)
    h1, h2 = y + 2.5, y + 40.5
    (d0, d1), (D0, D1) = intervals(_segs(d), 0.0, h1)[0], intervals(_segs(d), 0.0, h2)[0]
    k = (e_r(h1) - e_l(h1)) / (d1 - d0)  # noqa
    c1 = (e_l(h1) + e_r(h1)) / 2 - k * (d0 + d1) / 2
    c2 = (e_l(h2) + e_r(h2)) / 2 - k * (D0 + D1) / 2
    cy = (c2 - c1) / (h2 - h1)
    hook = _cs(style, donor, (k, 0, cy, 1, c1 - cy * h1, dy))
    out = _splice_at(_cs(style, "q"), hook, y, -1, 0, True)
    JOINS[("ɋ", style.key)] = y
    OVERLAYS[("ɋ", style.key)] = _as_path(hook)
    advance = style.advance("q") + 8          # regular ɋ: q's + 8
    return out, advance, (
        f"{style.key}'s q spliced at y {y} (its own straight descender) with {donor}'s"
        f" hook moved down {-dy:.0f} to g's depth ({target:.0f}), stem × {k:.2f}")


def _q_body_c(style, styles):
    """
    Ɋ's body: regular's Ɋ (slanted, pushed outward) with its bowl spliced from
    the style's own O, cut 3 units left of the stem's left edge: outline and
    counter each spliced, O's arcs dipped so that its outer arc crosses the
    cut where the copy's does (regular's arc dips into the notch). In
    regular, the designer's own.
    """
    if style.has("Ɋ"):
        return _cs(style, "Ɋ"), style.advance("Ɋ"), f"{style.key}'s Ɋ"
    copy, advance, note = copied(style, styles["regular"], "Ɋ")
    cc = _path_contours(copy)
    edge = _line_through(copy, 300.5, 450.5, -1, 0)
    sl = (edge(1000) - edge(0)) / 1000
    line = gc.slanted(edge(0) - 3, sl)
    o = style.path("O")
    o = _moved(o, (1, 0, 0, 1, copy.bounds[0] - o.bounds[0], 0))
    oc = _path_contours(o)
    # Where the copy's outline crosses the cut at the top.
    co = _outer(cc)
    top_c = max(gc.crossings(cc[co], line), key=lambda c: c[2][1])[2]
    o_top = o.bounds[3]
    mid = (o.bounds[1] + o_top) / 2
    pts = [p for seg in _segs(o) for p in seg]
    x_top = max(pts, key=lambda p: p[1])[0]

    def bent(dip):
        def bend(p):
            x, y = p
            if y <= mid or x <= x_top:
                return p
            u = min(1.0, (x - x_top) / (top_c[0] - x_top))
            return (x, y - dip * u * u * (y - mid) / (o_top - mid))
        return [[tuple(bend(p) for p in seg) for seg in segs] for segs in oc]

    def top_y(dip):
        b = bent(dip)
        return max(gc.crossings(b[_outer(b)], line), key=lambda c: c[2][1])[2][1]
    lo, hi = -50.0, 200.0
    for _ in range(40):
        midd = (lo + hi) / 2
        if top_y(midd) > top_c[1]:
            lo = midd
        else:
            hi = midd
    ob = bent((lo + hi) / 2)
    oo = _outer(ob)
    oi = [i for i in range(len(ob)) if i != oo][0]
    ci = [i for i in range(len(cc)) if i != co][0]

    def splice_pair(base, donor):
        cb = sorted(gc.crossings(base, line), key=lambda c: c[2][1])
        cd = sorted(gc.crossings(donor, line), key=lambda c: c[2][1])
        targets = (cb[0][2], cb[-1][2])
        dts = (cd[0][2], cd[-1][2])
        s = gc.splice(base, donor, line, targets, dts, keep_base_left=False)
        return s
    outer = splice_pair(cc[co], ob[oo])
    counter = splice_pair(cc[ci], ob[oi])
    return [outer, counter], advance, note + "; bowl spliced from own O (arc dipped into the notch)"


def _hook_donor(style, top):
    """The first hook of HOOK_DONORS, moved down to g's depth, that is straight down to at most `top`."""
    target = style.path("g").bounds[1]
    for donor in HOOK_DONORS:
        d = style.path(donor)
        dy = target - d.bounds[1]
        d = _moved(d, (1, 0, 0, 1, 0, dy))
        probe = 150.5 + dy
        x0, x1 = intervals(_segs(d), 0.0, probe)[0]
        y = math.ceil(max(_straight_end(d, probe, x0, True), _straight_end(d, probe, x1, True)))
        if y <= top:
            break
    return donor, d, dy, y, target


def _hook_on_stem(style, base_cs, e_l, e_r, y_cut, b_idx=-1):
    """
    The base's outline spliced at y_cut with a hook (ʈ's, ɽ's in regular) moved
    down to g's depth and put on the base's stem lines e_l, e_r (x(y) lines):
    the stem runs straight from the base into the hook. Returns
    (contours, donor name, hook contours as placed).
    """
    donor, d, dy, y_j, target = _hook_donor(style, y_cut - 2)
    h1, h2 = y_j + 2.5, y_j + 40.5
    (d0, d1), (D0, D1) = intervals(_segs(d), 0.0, h1)[0], intervals(_segs(d), 0.0, h2)[0]
    k = (e_r(h1) - e_l(h1)) / (d1 - d0)
    c1 = (e_l(h1) + e_r(h1)) / 2 - k * (d0 + d1) / 2
    c2 = (e_l(h2) + e_r(h2)) / 2 - k * (D0 + D1) / 2
    cy = (c2 - c1) / (h2 - h1)
    hook = _cs(style, donor, (k, 0, cy, 1, c1 - cy * h1, dy))
    out = _splice_at(base_cs, hook, y_cut, b_idx, 0, True)
    return out, donor, hook


def _tail_left_edge_one_curve(contour, edge, slack=25):
    """
    Ɋ's tail: the left edge from the cusp (where the bowl's bottom arc meets
    the stem) to the bottom of the hook made one cubic, as the designer drew
    regular's (474, 12) to (606, -192): it leaves the cusp along the edge's
    own direction there and arrives at the bottom level, its handles fitted
    to the edge as it was (the stem's straight part and the hook's curve).
    Curves that are straight become lines and lines in line are merged
    first, so that the stem's right edge is one vertical line. Returns
    (contour, the fitted curve's largest distance from the old edge).
    """
    segs = gc.merge_lines(gc.straighten(contour, 0.5), 1.0)
    n = len(segs)
    ib = min(range(n), key=lambda i: segs[i][-1][1])           # the hook's bottom point
    k = ib
    while True:
        start = segs[k][0]
        if start[0] < edge(start[1]) - slack:                  # this segment comes from the bowl
            break
        k = (k - 1) % n
        if k == ib:
            return segs, 0.0
    # Segments k+1 .. ib run from the cusp down to the bottom.
    run = [segs[(k + 1 + j) % n] for j in range(((ib - k - 1) % n) + 1)]
    if len(run) < 2:
        return segs, 0.0
    cusp, bottom = run[0][0], run[-1][-1]
    samples = [q for sg in run for q in gc.sample(sg, 16) + [sg[-1]]][:-1]
    curve = gc.fit_cubic(cusp, gc.tangent_out(run[0]), bottom, gc.tangent_in(run[-1]), samples)
    err = max(min(math.dist(q, gc._point(curve, t / 200)) for t in range(201)) for q in samples)
    out = gc.replace_run(segs, (k + 1) % n, ib, [curve])
    return out, err


def draft_Q_c(style, styles):
    """
    Ɋ in the styles that lack it, built as regular's is drawn:

      outline  the copy's stem side (regular's Ɋ slanted and pushed outward:
               stem, spur and notch) right of the stem's left edge, joined
               there to the style's O, its arcs dipped so that the outer arc
               meets the copy's at the notch; the bottom joint is the cusp;
      counter  O's counter left of the stem's left edge, closed by one
               straight line along it (curves meeting the stem at corners,
               as regular's (473, 569) and (473, 61));
      tail     the stem straight from just below the cusp into the hook ɋ
               has (ʈ's), at g's depth.
    """
    copy, advance, note = copied(style, styles["regular"], "Ɋ")
    cc = _path_contours(copy)
    co = _outer(cc)
    edge = _line_through(copy, 300.5, 450.5, -1, 0)
    edge_r = _line_through(copy, 300.5, 450.5, -1, 1)
    line = (edge(0), 0.0, edge(1000), 1000.0)              # upward: left of it is the bowl's side
    o = style.path("O")
    o = _moved(o, (1, 0, 0, 1, copy.bounds[0] - o.bounds[0], 0))
    oc = _path_contours(o)
    top_c = max(gc.crossings(cc[co], line), key=lambda c: c[2][1])[2]
    o_top = o.bounds[3]
    mid = (o.bounds[1] + o_top) / 2
    x_top = max((p for seg in _segs(o) for p in seg), key=lambda p: p[1])[0]

    def bent(dip):
        def bend(p):
            x, y = p
            if y <= mid or x <= x_top:
                return p
            u = min(1.0, (x - x_top) / (top_c[0] - x_top))
            return (x, y - dip * u * u * (y - mid) / (o_top - mid))
        return [[tuple(bend(p) for p in seg) for seg in segs] for segs in oc]

    def top_y(dip):
        b = bent(dip)
        return max(gc.crossings(b[_outer(b)], line), key=lambda c: c[2][1])[2][1]
    lo, hi = -50.0, 200.0
    for _ in range(40):
        m_ = (lo + hi) / 2
        if top_y(m_) > top_c[1]:
            lo = m_
        else:
            hi = m_
    ob = bent((lo + hi) / 2)
    oo = _outer(ob)
    oi = [i for i in range(len(ob)) if i != oo][0]
    # Outline: the copy right of the stem's left edge, O left of it.
    cb = sorted(gc.crossings(cc[co], line), key=lambda c: c[2][1])
    od = sorted(gc.crossings(ob[oo], line), key=lambda c: c[2][1])
    copy_top, copy_cusp = cb[-1], min(cb, key=lambda c: abs(c[2][1] - 0))
    o_top_c = od[-1]
    o_bottom = min(od, key=lambda c: c[2][1])
    right = _path_on_side(cc[co], copy_cusp, copy_top, line, -1)
    left = _path_on_side(ob[oo], o_top_c, o_bottom, line, 1)
    outline = gc.join(right, left)
    if gc.signed_area(outline) < 0:
        outline = gc.reverse(outline)
    # Counter: O's, left of the stem's left edge, closed along it.
    ci = sorted(gc.crossings(ob[oi], line), key=lambda c: c[2][1])
    counter = gc.join(_path_on_side(ob[oi], ci[0], ci[-1], line, 1))
    if gc.signed_area(counter) > 0:
        counter = gc.reverse(counter)
    counter = gc.merge_lines(counter, 1.0)
    # Tail: straight from just below the cusp into the hook.
    y_cusp = o_bottom[2][1]
    y_cut = math.floor(y_cusp) - 6
    out, donor, hook = _hook_on_stem(style, [outline, counter], edge, edge_r, y_cut)
    out = [gc.merge_lines(gc.drop_tiny(c), 1.0) for c in out]
    out[0], err = _tail_left_edge_one_curve(out[0], edge)
    JOINS[("Ɋ", style.key)] = y_cut
    OVERLAYS[("Ɋ", style.key)] = _as_path(hook)
    return out, advance, (
        note + f"; bowl and counter from own O (cut at the stem's left edge, the counter closed along it);"
        f" tail: the stem straight from y {y_cut} into {donor}'s hook at g's depth (as ɋ's), its left edge"
        f" one curve from the cusp (within {err:.1f} of the edge it replaces)")


def draft_Q_tail_c(style, styles):
    """
    Ɋ: the body (`_q_body_c`) with its own tail (regular's, ɖ's hook) run
    down to g's depth: the outline is cut just below the bowl and the lower
    part moved down along the stem; the stem's two edges join the parts in
    straight lines. Only the stem lengthens; the hook and its ball are kept.
    """
    body, advance, note = _q_body_c(style, styles)
    bp = _as_path(body)
    target = style.path("g").bounds[1]
    delta = bp.bounds[1] - target
    y = -14.0
    e_l = _line_through(bp, 300.5, 450.5, -1, 0)
    e_r = _line_through(bp, 300.5, 450.5, -1, 1)
    m = ((e_l(450.5) + e_r(450.5)) - (e_l(300.5) + e_r(300.5))) / 2 / 150
    lower = gc.transform(body, (1, 0, 0, 1, -delta * m, -delta))
    out = _splice_at(body, lower, y, -1, -1, True, donor_y=y - delta)
    edge = _line_through(bp, 300.5, 450.5, -1, 0)
    out[0], err = _tail_left_edge_one_curve(out[0], edge)
    note += f"; the tail's left edge one curve from the cusp (within {err:.1f} of the lowered edge)"
    JOINS[("Ɋ", style.key)] = y
    return out, advance, note + f"; tail lengthened by {delta:.0f} below y {y:.0f} (stem only)"


J_SMOOTH_REACH = (170, 210)   # how far below and above the bar the refitted edge reaches at most


def _split_at_y(seg, y):
    """A segment split where it crosses height y: (lower t part, upper t part), or None."""
    c = gc.crossings([seg], gc.horizontal(y))
    if not c:
        return None
    return gc.split(seg, c[0][1])


def draft_J_nobar(style):
    """
    Italic J without its own crossbar: on each edge of the stem, the run of
    segments round the bar (from the last on-curve point below it to the
    first above, at most J_SMOOTH_REACH away, a longer segment being split
    there) is replaced by one cubic, with the tangents of the edge it leaves
    at both ends, fitted to the edge above and below the bar and to the
    points where the bar met the stem (Schneider's fit with end tangents);
    the end tangents are the edge's own there.
    """
    contours = _cs(style, "J")
    band = _crossbar_band(style)
    if band is None:
        return contours
    y0, y1 = band
    lo, hi = y0 - J_SMOOTH_REACH[0], y1 + J_SMOOTH_REACH[1]
    o = _outer(contours)
    segs = list(contours[o])

    def touches(seg):
        return any(y0 - 12 <= p[1] <= y1 + 12 for p in (seg[0], seg[-1]))
    for _ in range(2):                         # the two edges, one run at a time
        n = len(segs)
        flags = [touches(sg) for sg in segs]
        # A run: consecutive touching segments, not wrapping through a non-touching one.
        start = next(i for i in range(n) if flags[i] and not flags[i - 1])
        end = start
        while flags[(end + 1) % n]:
            end = (end + 1) % n
        if getattr(draft_J_nobar, "_done", None) == start:
            break
        first, last = segs[start], segs[end]
        # Split end segments that reach far beyond the bar.
        for which in ("first", "last"):
            seg = first if which == "first" else last
            far = seg[0] if which == "first" else seg[-1]
            if far[1] < lo or far[1] > hi:
                cut_y = lo if far[1] < lo else hi
                parts = _split_at_y(seg, cut_y)
                if parts:
                    a, b = parts
                    if which == "first":
                        segs[start:start + 1] = [a, b]
                        if end > start:
                            end += 1
                        start += 1
                        first = b
                    else:
                        segs[end:end + 1] = [a, b]
                        last = a
        p_start, p_end = first[0], last[-1]
        # The stem edge's own directions at the two ends (its neighbours'
        # where it is smooth; at a corner, as at the flag, the edge's).
        t_start = gc.tangent_out(first)
        t_end = gc.tangent_in(last)
        samples = (gc.sample(first) + [first[-1]] + ([last[0]] if last is not first else [])
                   + (gc.sample(last) if last is not first else []))
        samples = [q for q in samples if not (y0 + 2 < q[1] < y1 - 2)] or samples
        curve = gc.fit_cubic(p_start, t_start, p_end, t_end, samples)
        segs = gc.replace_run(segs, start, end, [curve])
    contours[o] = segs
    return contours


def draft_J_bar_c(style, styles):
    """Ɉ in the italics: J without its crossbar (the tilde stroke kept), with U+0336 across the stem."""
    jn = draft_J_nobar(style)
    jp = _as_path(jn)
    contours, advance, note = draft_bar(style, styles, "Ɉ", base_contours=gc.transform(jn, (1, 0, 0, 1, 50, 0)),
                                        base_path=_moved(jp, (1, 0, 0, 1, 50, 0)))
    return contours, advance, "J without its own crossbar (spliced out); " + note


DIAGONALS = {"ɇ", "Ø"}

# ---------- phase 2 (2026-11-14) ----------

def flipped(style, letter):
    """
    The style's letter flipped top to bottom about the middle of its height,
    in de-slanted coordinates, so an italic keeps its slant. Gentium Plus's
    ꭤ (inverted alpha) is its ɑ flipped (0.1% mismatch; turned: 74%).
    """
    b = style.path(letter).bounds
    c, s = (b[1] + b[3]) / 2, style.slope
    contours = _cs(style, letter, (1, 0, -2 * s, -1, 2 * s * c, 2 * c))
    return ([gc.reverse(segs) for segs in contours], style.advance(letter),
            f"{style.key}'s {letter} flipped top to bottom about y {c:.0f}" + (" (de-slanted)" if s else ""))


# The semibold styles lack these spacing modifiers. The designer's own semibold
# modifiers (˂ ˃ ˄ ˅ ˚ ˜ ˝ ` ˇ ˆ ˘ ˈ) have 1.0-1.25 times the ink of the
# lighter style's (semibold italic's arrowheads are italic's unchanged), so
# the lighter style's outline is pushed outward as stage 3 pushes the above
# marks it copies (EMBOLDEN of the mean stroke thickness, about 12% thicker);
# copied() (by the stems' difference) gives 1.7-2.9 times.
MODIFIER_SOURCE = {"semibold": "regular", "semibold_italic": "italic"}
MODIFIERS = "˪˫˯˰˱˲˳˴˵˶˷˸˹˺˻˼˽˾˿"


def draft_modifier(style, styles, char):
    src = styles[MODIFIER_SOURCE[style.key]]
    pen = RecordingPen()
    gc.draw(_cs(src, char), pen)
    distance = EMBOLDEN * stroke_thickness(pen.value)
    contours = gc._from_recording(embolden(pen.value, distance))
    return contours, src.advance(char), f"{src.key}'s {char} pushed outward by {distance:.1f} (stage 3's rule)"


# Modifier letters ᵜ ᵝ ᵞ ᵟ (U+1D5C-1D5F), only in regular (2026-11-22).
# Regular's ᵝ ᵞ ᵟ are drawn apart from β γ δ, not reduced from them (best
# scaled fits 25%, 69%, 22% ink mismatch; ᵞ's tail is a closed teardrop, not
# γ's loop), and ᵜ is a superscript ᴥ (U+1D25), which no style has. The
# designer's own superscripts in the other styles: italic ᵛ is regular's ᵛ
# slanted (16% mismatch); semibold ᵛ is semibold's own v reduced (17%;
# regular's ᵛ pushed outward by the stems' difference: 64%); semibold ˤ is
# regular's unchanged. So ᵝ ᵞ ᵟ are the style's own β γ δ (italic's are another
# design than regular's), reduced as regular's: de-slanted, scaled to the box
# of regular's modifier, at its height and side bearings, and pushed outward
# (or inward) to the weight of regular's modifier times the style's ᵛ over
# regular's ᵛ (italic 0.89, semibold 1.13, semibold italic 1.12: the designer's
# own superscript weights; regular's ratio to the letter, ᵝ/β 0.63, ᵞ/γ 0.77,
# ᵟ/δ 0.76, made semibold ᵞ 1.5 times regular's). ᵜ is regular's, slanted (as italic
# ᵛ) and, in the semibold styles, pushed outward by stage 3's rule (EMBOLDEN;
# semibold ᵛ and semibold italic ᵛ are 1.13 and 1.12 times regular's weight).
REDUCED_FROM = {"ᵝ": "β", "ᵞ": "γ", "ᵟ": "δ"}
SUPERSCRIPTS = "ᵜᵝᵞᵟ"
_REDUCTIONS = {}


def _slanted(path, slope):
    """Shear by slope about the baseline (negative: de-slant)."""
    return _moved(path, (1, 0, slope, 1, 0, 0)) if slope else path


def _thickness(path):
    return stroke_thickness(_recording(path))


def _reduction(regular, char):
    """
    Regular's reduction of REDUCED_FROM[char] to the designer's char: scales
    sx, sy and offsets tx, ty (x' = sx x + tx, y' = sy y + ty, before pushing
    outward by d), the weight ratio (char over letter) and the extra advance.
    The scale is fitted to the box of regular's char once pushed outward to
    its weight (the ratio only serves that fit).
    """
    if char in _REDUCTIONS:
        return _REDUCTIONS[char]
    letter = REDUCED_FROM[char]
    lb, mb = regular.path(letter).bounds, regular.path(char).bounds
    ratio = _thickness(regular.path(char)) / _thickness(regular.path(letter))
    d = 0.0
    for _ in range(4):
        sx = (mb[2] - mb[0] - 2 * d) / (lb[2] - lb[0])
        sy = (mb[3] - mb[1] - 2 * d) / (lb[3] - lb[1])
        scaled = _moved(regular.path(letter), (sx, 0, 0, sy, 0, 0))
        d = (ratio * _thickness(regular.path(letter)) - _thickness(scaled)) / 2
    tx = mb[0] + d - sx * lb[0]
    ty = mb[1] + d - sy * lb[1]
    extra = regular.advance(char) - sx * regular.advance(letter)
    _REDUCTIONS[char] = (sx, sy, tx, ty, ratio, extra)
    return _REDUCTIONS[char]


def draft_reduced(style, styles, char):
    """The style's own β, γ or δ reduced as regular's to ᵝ, ᵞ or ᵟ (see REDUCED_FROM)."""
    letter = REDUCED_FROM[char]
    sx, sy, tx, ty, ratio, extra = _reduction(styles["regular"], char)
    upright = _slanted(style.path(letter), -style.slope)
    path = _slanted(_moved(upright, (sx, 0, 0, sy, tx, ty)), style.slope)
    regular = styles["regular"]
    factor = _thickness(style.path("ᵛ")) / _thickness(regular.path("ᵛ"))
    target = factor * _thickness(regular.path(char))
    d = (target - _thickness(path)) / 2
    contours = gc._from_recording(embolden(_recording(path), d))
    advance = sx * style.advance(letter) + extra
    return contours, advance, (
        f"{style.key}'s {letter}" + (" de-slanted," if style.slope else "")
        + f" scaled {sx:.3f} x {sy:.3f} and placed as regular's {char},"
        + (" slanted back," if style.slope else "")
        + f" pushed {'outward' if d >= 0 else 'inward'} by {abs(d):.1f} to {factor:.2f} times"
        + f" regular's {char}'s weight ({target:.1f}; the style's ᵛ over regular's)")


def draft_from_regular(style, styles, char):
    """Regular's char, slanted to the style and, in the semibold styles, pushed outward by stage 3's rule."""
    regular = styles["regular"]
    path = _slanted(regular.path(char), style.slope)
    rec = _recording(path)
    distance = EMBOLDEN * stroke_thickness(rec) if style.key.startswith("semibold") else 0.0
    if distance:
        rec = embolden(rec, distance)
    return gc._from_recording(rec), regular.advance(char), (
        f"regular's {char}" + (f" slanted (tan {style.slope:.3f})" if style.slope else "")
        + (f", pushed outward by {distance:.1f} (stage 3's rule)" if distance else ""))


LETTERS = [
    ("Ɇ", "reference", lambda d, S: draft_E_solidus_c(d, S)),
    ("Ɍ", "overlay", lambda d, S: draft_R_bar(d, S)),
    ("Ɏ", "overlay", lambda d, S: draft_bar(d, S, "Ɏ")),
    ("ɏ", "overlay", lambda d, S: draft_bar(d, S, "ɏ")),
    ("Ɉ", "splice + overlay", lambda d, S: draft_J_bar_c(d, S)),
    # From regular in both styles: italic's ẜ is drawn afresh (not ſ + stroke),
    # so its difference from ſ is slivers, not the stroke.
    ("ẜ", "part", lambda d, S: draft_part(d, S, "ẜ")),
    ("ẝ", "part", lambda d, S: draft_s_bar(d, S)),
    ("ꝥ", "part", lambda d, S: draft_part(d, S, "ꝥ")),
    ("ꞓ", "overlay", lambda d, S: draft_bar(d, S, "ꞓ")),
    ("Ɱ", "splice", lambda d, S: draft_M_hook_c(d)),
    ("ꭒ", "splice", lambda d, S: draft_u_hook_c(d)),
    # ỿ is drawn by hand in y_loop_sheet.py, which writes it to data/draft_glyphs (2026-12-26).
    ("Ɋ", "splice", lambda d, S: draft_Q_c(d, S)),
    ("Ỻ", "reference", lambda d, S: draft_LL_c(d, S)),
    ("Ⅎ", "turn", lambda d, S: turned_c(d, "F")),
    # Phase 2 (2026-11-14): regular's Ʉ is U + U+0336 across both stems; in BASE_LATIN since.
    ("Ʉ", "overlay", lambda d, S: draft_bar(d, S, "Ʉ")),
]

# Not in the base groups: the lowercase partners of Ɋ and Ỻ, and the other
# turned capitals, which also exist only in regular.
EXTRAS = [
    ("ɋ", "splice", lambda d, S: draft_q_tail_c(d)),
    ("ỻ", "part", lambda d, S: draft_ll(d, S)),
    ("Ɐ", "turn", lambda d, S: turned_c(d, "A")),
    ("Ʌ", "turn", lambda d, S: turned_c(d, "V")),
    # Phase 2 (2026-11-14): in Gentium Plus, not in Langscitinus.
    ("ꭤ", "flip", lambda d, S: flipped(d, "ɑ")),
    ("ⱻ", "turn", lambda d, S: turned_c(d, "e.sc")),
] + [(c, "copy", (lambda c: lambda d, S: draft_modifier(d, S, c))(c)) for c in MODIFIERS] + [
    # Modifier letters (2026-11-22): in BASE_SUPERSCRIPT_CONSONANT, only in regular.
    ("ᵜ", "copy", lambda d, S: draft_from_regular(d, S, "ᵜ")),
] + [(c, "reduced", (lambda c: lambda d, S: draft_reduced(d, S, c))(c)) for c in "ᵝᵞᵟ"]

DECISIONS = {
    "Ɇ": ("approved", "2026-11-14 (E + U+0338; semibold italic shifted 7)"),
    "Ɍ": ("approved", "2026-11-14 (R + the left half of U+0335)"),
    "Ɏ": ("approved", "2026-11-14 (Y + U+0336)"),
    "ɏ": ("approved", "2026-11-14 (y + U+0336, centred between the arms' outer edges)"),
    "Ɉ": ("approved", "2026-11-14 (italic stems refitted; semibold: bar centred on the stem, revision U+F632)"),
    "ẜ": ("approved", "2026-11-14 (ſ + regular's stroke as one contour)"),
    "ẝ": ("approved", "2026-11-14 (ſ + a blunt bar, regular's overhangs in every style; italic revision U+F633)"),
    "ꝥ": ("approved", "2026-11-14 (þ + regular's stroke from its terminals)"),
    "ꞓ": ("approved", "2026-11-14 (c + U+0335)"),
    "Ɱ": ("approved", "2026-11-14 (M and J spliced)"),
    "ꭒ": ("approved", "2026-11-14 (u and ɿ spliced)"),
    "ỿ": ("approved", "2026-12-26 (drawn by hand, y_loop_sheet.py; the recipes in this file were rejected 2026-11-14)"),
    "Ɋ": ("approved", "2026-11-14, after the tail and counter corners were smoothed as ɋ's"),
    "Ỻ": ("approved", "2026-11-14 (I and L merged where their serifs overlap, counter drawn as regular's)"),
    "Ⅎ": ("approved", "2026-11-14 (a turned reference)"),
    "ɋ": ("approved", "2026-11-14 (q's own descender spliced with ʈ's hook, ɽ's in regular)"),
    "ỻ": ("approved", "2026-11-14 (two l's and regular's tie bar, blunt)"),
    "Ɐ": ("approved", "2026-11-14 (a turned reference)"),
    "Ʌ": ("approved", "2026-11-14 (a turned reference)"),
    "ꭤ": ("approved", "2026-11-14 (ɑ flipped top to bottom, as Gentium Plus's)"),
    "ⱻ": ("approved", "2026-11-14 (the small capital e.sc turned)"),
    **{c: ("approved", "2026-11-14 (the lighter style's, emboldened as stage 3's copied marks)") for c in "˪˫˯˰˱˲˳˴˵˶˷˸"},
    # Slanted in semibold italic because italic's are: Libertinus italic slants all its spacing
    # modifiers (tan 11.5°). Gentium Plus italic keeps ˹ ˺ ˻ ˼ ˿ upright (and slants ˽ ˾), Noto Serif
    # italic all of them, Junicode italic slants them.
    **{c: ("approved", "2026-12-31 (the lighter style's, emboldened as stage 3's copied marks; semibold italic:"
                      " slanted as italic's, which the designer slanted; upright in Gentium Plus italic (˽ ˾ slanted)"
                      " and Noto Serif italic)") for c in "˹˺˻˼˽˾˿"},
    "Ʉ": ("approved", "2026-11-14 (U + U+0336 across both stems, placed as in regular's Ʉ)"),
    "ᵜ": ("approved", "2026-12-31 (regular's, slanted as italic ᵛ is regular's; pushed outward in the semibold styles)"),
    **{c: ("approved", "2026-12-31 (the style's own letter reduced as regular's; not chosen, second row: regular's"
                      " modifier slanted or pushed outward, as for ᵜ)") for c in "ᵝᵞᵟ"},
}
SECTIONS = [
    ("approved", "Approved", "Approved on 2026-11-13, 2026-11-14 and 2026-12-31 (the date follows each letter)."),
    ("changed", "Approved, but rebuilt since", "Rebuilt from components; to check again (FontForge)."),
    ("pending", "Pending", "Tentative, or redrafted after a comment."),
    ("rejected", "Rejected", ""),
]

# Other candidates for comparison: char -> [(label, recipe)], in the draft
# fonts at VARIANT_PUA[char] + i.
# Ɇ's rectangle and parallelogram candidates (draft_E_rectangle) were
# removed from the sheet on 2026-11-14, once E + U+0338 was approved.
VARIANTS = {
    c: [("regular's, slanted or pushed outward", (lambda c: lambda d, S: draft_from_regular(d, S, c))(c))]
    for c in "ᵝᵞᵟ"
}
VARIANT_PUA = {"ᵝ": 0xF640, "ᵞ": 0xF641, "ᵟ": 0xF642}

# Revisions of the designer's own regular glyph: char -> (label, recipe), in
# the regular draft font at REVISION_PUA[char].
REVISIONS = {
    "ɋ": ("revision: tail to the descender (g's depth), straight descender", lambda d, S: draft_q_tail_c(d)),
    "Ɋ": ("revision: tail to the descender (g's depth), stem lengthened", lambda d, S: draft_Q_tail_c(d, S)),
}
REVISIONS["Ɉ"] = ("revision: U+0336 centred on the stem as in regular (semibold's is off centre)",
                   lambda d, S: draft_bar(d, S, "Ɉ"))
REVISIONS["ẝ"] = ("revision: blunt bar with regular's overhangs (the designer's italic bar overhangs left)",
                   lambda d, S: draft_s_bar(d, S))
REVISION_PUA = {"ɋ": 0xF630, "Ɋ": 0xF631, "Ɉ": 0xF632, "ẝ": 0xF633}
REVISION_STYLES = {"Ɉ": {"semibold"}, "ẝ": {"italic"}}   # default: wherever the designer's glyph exists
REVISIONS_APPROVED = "2026-12-31 (replaces the designer's glyph)"   # all four


def _revised(char, key, style):
    """Is the designer's glyph for char revised in this style?"""
    return char in REVISIONS and style.has(char) and key in REVISION_STYLES.get(char, {key})


def _restore_designer(ttfont, style):
    """
    Put the designer's outline and advance back for the letters whose revision the patch
    has taken: the recipes read it, and the sheet shows it beside the revision.
    """
    designer = style.original_font
    for char in REVISIONS:
        if _revised(char, style.key, style):
            name = ttfont.getBestCmap()[ord(char)]
            pen = DecomposingRecordingPen(designer.getGlyphSet())
            source = designer.getBestCmap()[ord(char)]
            designer.getGlyphSet()[source].draw(pen)
            _replace_outline(ttfont, name, pen.value, designer["hmtx"][source][0])

# Recipes checked in regular against the designer's glyph.
CHECKS = [
    ("Ɇ", lambda S: draft_E_solidus_c(S["regular"], S)),
    ("Ɍ", lambda S: draft_R_bar(S["regular"], S)),
    ("Ɏ", lambda S: draft_bar(S["regular"], S, "Ɏ")),
    ("ɏ", lambda S: draft_bar(S["regular"], S, "ɏ")),
    ("Ɉ", lambda S: draft_bar(S["regular"], S, "Ɉ")),
    ("ẝ", lambda S: draft_s_bar(S["regular"], S)),
    ("ꞓ", lambda S: draft_bar(S["regular"], S, "ꞓ")),
    ("ỻ", lambda S: draft_ll(S["regular"], S)),
    ("ẜ", lambda S: draft_part(S["regular"], S, "ẜ")),
    ("ꝥ", lambda S: draft_part(S["regular"], S, "ꝥ")),
    ("Ɱ", lambda S: draft_M_hook_c(S["regular"])),
    ("ꭒ", lambda S: draft_u_hook_c(S["regular"])),
    ("Ỻ", lambda S: draft_LL_c(S["regular"], S)),
    ("Ⅎ", lambda S: turned_c(S["regular"], "F")),
    ("Ɐ", lambda S: turned_c(S["regular"], "A")),
    ("Ʌ", lambda S: turned_c(S["regular"], "V")),
    ("Ʉ", lambda S: draft_bar(S["regular"], S, "Ʉ")),
    ("ᵝ", lambda S: draft_reduced(S["regular"], S, "ᵝ")),
    ("ᵞ", lambda S: draft_reduced(S["regular"], S, "ᵞ")),
    ("ᵟ", lambda S: draft_reduced(S["regular"], S, "ᵟ")),
]
CHECK_PUA = 0xF600


# ------------------------------------------------------------
# Writing glyphs
# ------------------------------------------------------------

MIN_CONTOUR = 400   # units²: smaller contours are slivers of the boolean operations


def _set_mark_outline(ttfont, glyph_name, path):
    """Replace a mark's outline (zero advance; its anchors and GDEF class unchanged)."""
    top = ttfont["CFF "].cff.topDictIndex[0]
    private = top.Private
    width = None if private.defaultWidthX == 0 else 0 - private.nominalWidthX
    pen = T2CharStringPen(width, None)
    path.draw(pen)
    top.CharStrings[glyph_name] = pen.getCharString(private=private, globalSubrs=top.GlobalSubrs)
    ttfont["hmtx"].metrics[glyph_name] = (0, round(path.bounds[0]))


def _despike(path, tol=0.6):
    """
    Drop zero-length segments and spikes (a line out and straight back along
    itself) that boolean operations leave where two edges coincide.
    """
    out = []
    for contour in path.contours:
        segs = [(op, pts) for op, pts in _recording(contour) if op in ("moveTo", "lineTo", "curveTo")]
        start = segs[0][1][0]
        steps = [(op, pts) for op, pts in segs[1:]]
        changed = True
        while changed and len(steps) > 2:
            changed = False
            n = len(steps)
            ends = [start] + [st[1][-1] for st in steps]
            for i in range(n):
                a, b = ends[i], ends[i + 1]
                degenerate_curve = (steps[i][0] == "curveTo" and math.dist(a, b) < tol
                                    and all(math.dist(a, c) < 3 * tol for c in steps[i][1][:2]))
                if (steps[i][0] == "lineTo" and math.dist(a, b) < tol) or degenerate_curve:
                    del steps[i]
                    changed = True
                    break
                if i + 1 < n and math.dist(ends[i], ends[i + 2]) < tol:   # out and back (lines or curves)
                    del steps[i:i + 2]
                    changed = True
                    break
        if len(steps) < 2:
            continue
        out.append(("moveTo", (start,)))
        out.extend(steps)
        out.append(("closePath", ()))
    return _from_recording(out)





def _add_glyph(ttfont, glyph_name, codepoint, path, advance):
    top = ttfont["CFF "].cff.topDictIndex[0]
    charstrings = top.CharStrings
    private = top.Private
    advance = round(advance)
    width = None if advance == private.defaultWidthX else advance - private.nominalWidthX
    pen = T2CharStringPen(width, None)
    if isinstance(path, list):
        # A construction: its contours as they are, overlapping (no merge).
        gc.draw(path, pen)
        lsb = gc.bounds(path)[0]
    else:
        rounded = pathops.Path()
        for contour in _despike(path).contours:
            if abs(contour.area) >= MIN_CONTOUR:
                contour.draw(rounded.getPen())
        rounded.draw(pen)
        lsb = path.bounds[0]
    charstring = pen.getCharString(private=private, globalSubrs=top.GlobalSubrs)
    if glyph_name in charstrings.charStrings:
        charstrings[glyph_name] = charstring
    else:
        order = ttfont.getGlyphOrder()
        order.append(glyph_name)
        ttfont.setGlyphOrder(order)
        if top.charset is not order and glyph_name not in top.charset:
            top.charset.append(glyph_name)
        charstrings.charStrings[glyph_name] = len(charstrings.charStringsIndex)
        charstrings.charStringsIndex.append(charstring)
    ttfont["hmtx"].metrics[glyph_name] = (advance, round(lsb))
    gdef = ttfont["GDEF"].table
    if gdef.GlyphClassDef is not None:
        gdef.GlyphClassDef.classDefs[glyph_name] = 1   # base
    for table in ttfont["cmap"].tables:
        if table.isUnicode():
            table.cmap[codepoint] = glyph_name


def build_drafts(accept=()):
    """
    Draft every missing letter, write fonts/*-draft.otf, and return the
    notes: {char: {style: note}}, the checks [(char, xor ratio, note)], and
    {char: {style: "designer" | "draft"}}.
    """
    styles = {key: Style(key) for key in ORDER}
    # The recipes read the unmodified patched fonts; drafts go into copies.
    out = {key: TTFont(FONTS_DIR / f"{STYLES[key]}-patch.otf") for key in ORDER}
    for key in ORDER:
        _restore_designer(styles[key].font, styles[key])
        styles[key].glyphs = styles[key].font.getGlyphSet()
        _restore_designer(out[key], styles[key])
    notes, status = {}, {}
    for char, kind, recipe in LETTERS + EXTRAS:
        notes[char], status[char] = {}, {}
        for key in ORDER:
            style = styles[key]
            if style.has(char):
                status[char][key] = "designer"
                continue
            path, advance, note = recipe(style, styles)
            _add_glyph(out[key], f"uni{ord(char):04X}", ord(char), path, advance)
            notes[char][key] = f"[{kind}] {note}; advance {round(advance)}"
            status[char][key] = "draft"

    # The long solidus U+0338, redrawn where it is the short one.
    for key in LONG_SOLIDUS_SOURCE:
        path, _ = _long_solidus(styles[key], styles)
        _set_mark_outline(out[key], styles[key].name("\u0338"), path)

    # Revisions of the designer's own glyphs.
    for char, (label, recipe) in REVISIONS.items():
        for key in ORDER:
            if not _revised(char, key, styles[key]):
                continue
            path, advance, note = recipe(styles[key], styles)
            _add_glyph(out[key], f"uni{ord(char):04X}.rev", REVISION_PUA[char], path, advance)
            notes[char][key + "_rev"] = f"[revision] {note}; advance {round(advance)}"

    # Earlier (rejected) candidates, for comparison on the sheet.
    for char, entries in VARIANTS.items():
        for i, (label, recipe) in enumerate(entries):
            for key in ORDER:
                if status[char][key] != "draft":
                    continue
                path, advance, _ = recipe(styles[key], styles)
                _add_glyph(out[key], f"uni{ord(char):04X}.v{i + 1}", VARIANT_PUA[char] + i, path, advance)

    checks = []
    for i, (char, recipe) in enumerate(CHECKS):
        regular = styles["regular"]
        path, advance, note = recipe(styles)
        measured = _as_path(path) if isinstance(path, list) else path
        designer = regular.path(char)
        ratio = _xor_ratio(measured, designer)
        shifted, shift = min((_xor_ratio(_moved(measured, (1, 0, 0, 1, dx, 0)), designer), dx)
                             for dx in range(-40, 41))
        _add_glyph(out["regular"], f"uni{ord(char):04X}.recipe", CHECK_PUA + i, path, advance)
        checks.append((char, CHECK_PUA + i, ratio, shifted, shift, advance, regular.advance(char), note))

    anchors = {}
    for key in ORDER:
        drafted = {f"uni{ord(c):04X}" for c in status if status[c][key] == "draft"}
        anchors[key] = _draft_anchors(out[key], key, drafted)
        save_renamed(out[key], FONTS_DIR / f"{STYLES[key]}-draft.otf")
        _save_merged(key)
        _write_approved(key, status, accept)
    for char in status:
        for key in ORDER:
            if status[char][key] == "draft":
                got = anchors[key].get(f"uni{ord(char):04X}", {})
                notes[char][key] += "; anchors: " + (", ".join(
                    f"{'above' if c == 0 else 'below'} ({x}, {y}) {how}" for c, (x, y, how) in sorted(got.items()))
                    or "none")
    return notes, checks, status


def _base_anchor_table(ttfont, lookup_index):
    """{glyph: {class: (x, y)}} of the mark-to-base lookup's above (0) and below (2) classes."""
    out = {}
    lookup = ttfont["GPOS"].table.LookupList.Lookup[lookup_index]
    for sub in lookup.SubTable:
        sub = getattr(sub, "ExtSubTable", sub)
        for glyph, record in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
            for cls, anchor in enumerate(record.BaseAnchor):
                if anchor is not None and cls in (0, 2):
                    out.setdefault(glyph, {})[cls] = (anchor.XCoordinate, anchor.YCoordinate)
    return out


# Owners (font_patching.py, PROVENANCE_DIR) that set an anchor after the stages _draft_anchors runs, or, for
# "rounded", over one that stage 8 would derive.
LATER_STAGES = {"rounded", "corner", "above_right", "precomposed", "stacking", "attached"}


def _draft_anchors(ttfont, key, drafted):
    """
    Give the drafts anchors as the patch would if the designer had drawn
    them: stage 6 (the candidate, for the base groups), 7 (curated), 7b (stem
    axis), 8 (derived letters inherit their base letter's anchor), then 10
    (ccmp: the draft capitals join @capitals, as in regular's ccmp.fea, so
    that above marks take their .cap forms) and 11 (coverage sorted). The
    stages run on the whole font. An anchor outside the drafts that a later
    stage of the patch had set (LATER_STAGES, by data/anchor_provenance) is put
    back; the function checks that no other anchor moved.
    Returns {glyph: {class: (x, y, stage)}} for the drafts.
    """
    from .font_context import FONTS
    from .font_patching import PROVENANCE_DIR
    from .font_patching_anchors import patch_anchors_human
    from .font_patching_derivedanchors import patch_derived_anchors
    from .font_patching_heuristicanchors import patch_anchors_heuristic
    from .font_patching_sortcoverage import sort_mark_to_base_coverage
    from .font_patching_stemaxis import patch_stem_axis
    import contextlib
    import io

    lookup_index = FONTS[key]["lookup_index"]
    before = _base_anchor_table(ttfont, lookup_index)
    cmap = ttfont.getBestCmap()
    # Stage 1's deletions (data/anchor_deletions.py), for the sheet's own letters (the patch
    # applies them on its next run; regular Ỻ above, 2026-11-14).
    own = {cmap[ord(c)] for c, _, _ in LETTERS + EXTRAS if ord(c) in cmap}
    from .font_patching_deleteanchors import load_deletions
    deletions = load_deletions(key)
    lookup = ttfont["GPOS"].table.LookupList.Lookup[lookup_index]
    for sub in lookup.SubTable:
        sub = getattr(sub, "ExtSubTable", sub)
        for glyph, record in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
            for cls in range(len(record.BaseAnchor)):
                if glyph in own and (glyph, cls) in deletions:
                    record.BaseAnchor[cls] = None
    stages = []
    with contextlib.redirect_stdout(io.StringIO()):
        patch_anchors_heuristic(ttfont, key, lookup_index)
        stages.append(("candidate", _base_anchor_table(ttfont, lookup_index)))
        patch_anchors_human(ttfont=ttfont, font_key=key, lookup_index=lookup_index,
                            cmap=cmap, cmap_reverse={g: u for u, g in cmap.items()})
        stages.append(("curated", _base_anchor_table(ttfont, lookup_index)))
        patch_stem_axis(ttfont, key, lookup_index)
        stages.append(("stem axis", _base_anchor_table(ttfont, lookup_index)))
        patch_derived_anchors(ttfont, key, lookup_index)
        stages.append(("inherited", _base_anchor_table(ttfont, lookup_index)))
        sort_mark_to_base_coverage(ttfont, lookup_index)
    after = stages[-1][1]
    # The sheet's letters themselves may change in every style (regular's
    # designer ɋ Ɐ Ʌ: data/derived_letters.py and BASE_LATIN since
    # 2026-11-14, which the patch applies on its next run).
    owners = json.loads((PROVENANCE_DIR / f"{key}.json").read_text(encoding="utf-8"))
    changed = {(g, cls) for g in set(before) | set(after) if g not in drafted | own
               for cls in (0, 2) if before.get(g, {}).get(cls) != after.get(g, {}).get(cls)}
    back = {(g, cls) for g, cls in changed
            if cls in before.get(g, {}) and owners.get(g, {}).get(str(cls)) in LATER_STAGES}
    for sub in lookup.SubTable:
        sub = getattr(sub, "ExtSubTable", sub)
        for glyph, record in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
            for cls in (0, 2):
                if (glyph, cls) in back:
                    anchor = record.BaseAnchor[cls]
                    anchor.XCoordinate, anchor.YCoordinate = before[glyph][cls]
    moved = sorted({g for g, _ in changed - back})
    if moved:
        raise RuntimeError(f"{key}: the anchor stages moved anchors outside the drafts: {moved[:10]}")
    result = {}
    for glyph in drafted:
        for cls, xy in after.get(glyph, {}).items():
            how, prev = "", {}
            for stage, table in stages:
                if table.get(glyph, {}).get(cls) != prev.get(cls):
                    how = stage
                prev = table.get(glyph, {})
            result.setdefault(glyph, {})[cls] = (*xy, how)
    _draft_ccmp(ttfont, key, drafted)
    return result


def _draft_ccmp(ttfont, key, drafted):
    """GSUB ccmp rebuilt from the style's ccmp.fea with the draft capitals regular lists added to @capitals."""
    from fontTools.feaLib.builder import Builder
    import re

    regular = Path("data/fea/regular/ccmp.fea").read_text(encoding="utf-8")
    fea = Path(f"data/fea/{key}/ccmp.fea").read_text(encoding="utf-8")

    def capitals(text):
        m = re.search(r"@capitals\s*=\s*\[(.*?)\];", text, re.S)
        return m, {w for line in m.group(1).splitlines() for w in line.split("#")[0].split()}
    m, own = capitals(fea)
    add = sorted(g for g in capitals(regular)[1] & drafted if g not in own)
    if add:
        fea = (fea[:m.end(1)] + "    # draft capitals (missing_glyphs.py)\n    " + " ".join(add) + "\n  "
               + fea[m.end(1):])
    gpos, gdef = ttfont["GPOS"], ttfont["GDEF"]
    Builder(ttfont, io_fea(fea, f"data/fea/{key}/ccmp.fea")).build()
    ttfont["GPOS"], ttfont["GDEF"] = gpos, gdef


def io_fea(text, path):
    """A feature file as a file object with the original's name (so that include() resolves beside it)."""
    import io
    f = io.StringIO(text)
    f.name = path
    return f


APPROVED_DIR = Path("data/draft_glyphs")


def _write_approved(key, status, accept=()):
    """
    data/draft_glyphs/{style}.json: the approved drafts' outlines (merged, from
    fonts/*-draft-merged.otf) and advances, which stage 2 of the patch adds
    (font_patching_drafts.py). A recipe reads the patched font, so its result
    can change without the recipe (Ɍ and ⱻ, 2026-12-31): an approved outline
    already in the file is kept, and the difference printed, unless the letter
    is in accept.
    """
    font = TTFont(FONTS_DIR / f"{STYLES[key]}-draft-merged.otf")
    gs = font.getGlyphSet()
    # Drawn by hand elsewhere and not rebuilt here (ỿ, y_loop_sheet.py): kept as they are.
    old = APPROVED_DIR / f"{key}.json"
    held = json.loads(old.read_text(encoding="utf-8")) if old.exists() else {}
    out = {n: e for n, e in held.items() if e.get("hand")}
    for char, _, _ in LETTERS + EXTRAS:
        name = f"uni{ord(char):04X}"
        revision = f"{name}.rev" in gs
        if not revision and (status[char][key] != "draft" or DECISIONS[char][0] != "approved"):
            continue
        source = f"{name}.rev" if revision else name
        pen = RecordingPen()
        gs[source].draw(pen)
        out[name] = {"unicode": ord(char), "char": char, "advance": font["hmtx"][source][0],
                     **({"replaces": True} if revision else {}),
                     "decision": REVISIONS_APPROVED if revision else DECISIONS[char][1],
                     "outline": [[op, [[round(v, 2) for v in p] for p in pts]] for op, pts in pen.value]}
        kept = held.get(name)
        if kept and char not in accept and any(kept[k] != out[name][k] for k in ("advance", "outline")):
            print(f"{key} {char}: the recipe now gives another outline (advance {out[name]['advance']}, approved"
                  f" {kept['advance']}); the approved one is kept. To replace it: --accept {char}")
            out[name] = {**out[name], "advance": kept["advance"], "outline": kept["outline"]}
    out = {n: out[n] for n in [n for n in held if n in out] + [n for n in out if n not in held]}   # the file's order
    APPROVED_DIR.mkdir(exist_ok=True)
    lines = [f"  {json.dumps(n)}: {json.dumps(e, ensure_ascii=False)}" for n, e in out.items()]
    (APPROVED_DIR / f"{key}.json").write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")


def _save_merged(key):
    """
    fonts/*-draft-merged.otf: the draft font with the drafts' overlapping
    contours merged, as font generation does. The unmerged draft font is for
    FontForge and the control-point figures; the sheet sets text in this one,
    because some PDF renderers fill CFF glyphs with the even-odd rule and
    paint overlaps white (CFF's rule is nonzero, but fonts are expected not
    to overlap).
    """
    font = TTFont(FONTS_DIR / f"{STYLES[key]}-draft.otf")
    # Every glyph the drafts added or replaced (some names, e.g. semibold's
    # uni1EFB, exist in the patched font with another outline).
    patched = TTFont(FONTS_DIR / f"{STYLES[key]}-patch.otf").getGlyphSet()
    drafts = font.getGlyphSet()

    def outline(gs, name):
        pen = RecordingPen()
        gs[name].draw(pen)
        return pen.value
    removeOverlaps(font, [n for n in font.getGlyphOrder()
                          if n not in patched or outline(patched, n) != outline(drafts, n)])
    save_renamed(font, FONTS_DIR / f"{STYLES[key]}-draft-merged.otf")


# ------------------------------------------------------------
# The test sheet
# ------------------------------------------------------------

SHEET = TEX_DIR / "missing_glyphs_test_sheet.tex"

# Comparison fonts: family command, label, files per style.
COMPARE = [
    ("Gentium", "Gentium Plus", ["GentiumPlus-Regular.ttf", "GentiumPlus-Italic.ttf",
                                  "GentiumPlus-Bold.ttf", "GentiumPlus-BoldItalic.ttf"]),
    ("Noto", "Noto Serif", ["NotoSerif-Regular.ttf", "NotoSerif-Italic.ttf",
                            "NotoSerif-Bold.ttf", "NotoSerif-BoldItalic.ttf"]),
    ("Junicode", "Junicode Two Beta", ["JunicodeTwoBeta-Regular.otf", "JunicodeTwoBeta-Italic.otf",
                                       "JunicodeTwoBeta-Bold.otf", "JunicodeTwoBeta-BoldItalic.otf"]),
]
SHAPE = {"regular": r"\upshape\mdseries", "italic": r"\itshape\mdseries",
         "semibold": r"\upshape\bfseries", "semibold_italic": r"\itshape\bfseries"}
LABEL = {"regular": "Regular", "italic": "Italic", "semibold": "Semibold",
         "semibold_italic": "Semibold italic"}

# What each cell shows: the base letter, the letter, and a letter with the
# analogous part in the same style.
CONTEXT = {
    "Ɇ": "EɆØ", "Ɍ": "RɌĐ", "Ɏ": "YɎȽ", "ɏ": "yɏđ", "Ɉ": "JɈĐ", "ẜ": "ſẜɇ", "ẝ": "ſẝđ",
    "ꝥ": "þꝥđ", "ꞓ": "cꞓđ", "Ɱ": "MⱮJ", "ꭒ": "uꭒɿ", "ỿ": "yỿ", "Ɋ": "QɊɖ", "Ỻ": "LỺI",
    "Ⅎ": "FℲ", "ɋ": "qɋɖ", "ỻ": "lỻł", "Ɐ": "AⱯ", "Ʌ": "VɅ", "Ʉ": "UɄĐ", "ꭤ": "ɑꭤʁ", "ⱻ": "ɪⱻɐ",
    "˯": "a˯˅", "˰": "a˰˄", "˱": "a˱˂", "˲": "a˲˃", "˳": "a˳˚", "˴": "a˴`", "˵": "a˵`", "˶": "a˶˝",
    "˷": "a˷˜", "˸": "a˸:", "˿": "a˿←", "˪": "a˪ˈ", "˫": "a˫ˈ", "˹": "a˹ˈ", "˺": "a˺ˈ", "˻": "a˻ˌ",
    "˼": "a˼ˌ", "˽": "a˽ˌ", "˾": "a˾ˌ",
    "ᵜ": "ʕᵜˤ", "ᵝ": "βᵝᵛ", "ᵞ": "γᵞᵛ", "ᵟ": "δᵟᵛ",
}


def _tex(text):
    return (text.replace("\\", r"\textbackslash{}").replace("_", r"\_").replace("&", r"\&")
            .replace("%", r"\%").replace("#", r"\#"))


def _chars(text, target=None, draft=False):
    out = []
    for ch in text:
        cell = f'\\char"{ord(ch):04X}'
        if ch == target and draft:
            cell = f"\\textcolor{{draft}}{{{cell}}}"
        out.append(cell)
    return "".join(out)


def _cell(family, key, text, target, cmap, draft=False, size=None):
    shown = "".join(ch if ord(ch) in cmap else "" for ch in text)
    missing = ord(target) not in cmap
    body = _chars(shown, target, draft) + (r"\,{\normalsize\color{gray}--}" if missing else "")
    sized = f"\\fontsize{{{size}}}{{{size + 6}}}\\selectfont " if size else ""   # default: the text size
    return f"{{\\{family}{SHAPE[key]}{sized} {body}}}"


# char, joining height, cm per unit (Ɱ larger, two to a row).
# char, joining height where not in JOINS, cm per unit (Ɱ larger, two to a row).
# Underneath (light grey): "donor", the donor glyph as its graft placed it;
# "y", the style's y at the same origin.
# Every draft, in the order of the letter lists; underneath (light grey):
# "donor", the donor glyph as its splice placed it; "y", the style's y. The
# revisions of designer glyphs follow their letter. Ɱ larger, Ỻ smaller.
FIGURE_UNDER = {"Ɱ": "donor", "ꭒ": "donor", "ɋ": "donor", "Ɋ": "donor", "ỿ": "y"}
FIGURE_SCALE = {"Ɱ": 0.0098, "Ỻ": 0.0046}


def _figure_list():
    out = []
    for char, _, _ in LETTERS + EXTRAS:
        k = FIGURE_SCALE.get(char, 0.0055)
        out.append((char, None, k, FIGURE_UNDER.get(char)))
        if char in REVISIONS:
            out.append((char, "rev", k, FIGURE_UNDER.get(char)))
    return out


def _tikz_under(path, k):
    """A path drawn underneath, light grey, with its on-curve points."""
    cmds, dots = [], []
    for op, pts in _recording(path):
        if op == "moveTo":
            cmds.append(f"({pts[0][0] * k:.3f},{pts[0][1] * k:.3f})")
            dots.append(pts[0])
        elif op == "lineTo":
            cmds.append(f"-- ({pts[0][0] * k:.3f},{pts[0][1] * k:.3f})")
            dots.append(pts[0])
        elif op == "curveTo":
            a, b, c = pts
            cmds.append(f".. controls ({a[0] * k:.3f},{a[1] * k:.3f}) and ({b[0] * k:.3f},{b[1] * k:.3f})"
                        f" .. ({c[0] * k:.3f},{c[1] * k:.3f})")
            dots.append(c)
        elif op == "closePath":
            cmds.append("-- cycle")
    out = [f"\\fill[gray!10, nonzero rule] {' '.join(cmds)};",
           f"\\draw[gray!55, line width=0.3pt] {' '.join(cmds)};"]
    out += [f"\\fill[gray!55] ({x * k:.3f},{y * k:.3f}) circle (0.4pt);" for x, y in dots]
    return out


def _tikz_points(glyphs, name, y_join, label, k, under=None):
    """
    A tikz picture of a glyph's outline with its on- and off-curve points (k:
    cm per unit); `under`, a path drawn underneath in light grey.
    """
    pen = RecordingPen()
    glyphs[name].draw(pen)
    right = (glyphs[name].width + 30) * k
    path, dots, handles = [], [], []
    cur = None
    for op, pts in pen.value:
        if op == "moveTo":
            cur = pts[0]
            path.append(f"({cur[0] * k:.3f},{cur[1] * k:.3f})")
            dots.append(cur)
        elif op == "lineTo":
            cur = pts[0]
            path.append(f"-- ({cur[0] * k:.3f},{cur[1] * k:.3f})")
            dots.append(cur)
        elif op == "curveTo":
            a, b, c = pts
            path.append(f".. controls ({a[0] * k:.3f},{a[1] * k:.3f}) and ({b[0] * k:.3f},{b[1] * k:.3f})"
                        f" .. ({c[0] * k:.3f},{c[1] * k:.3f})")
            handles += [(cur, a), (c, b)]
            dots.append(c)
            cur = c
        elif op in ("closePath", "endPath"):
            path.append("-- cycle")
    on = len(dots)
    out = [r"\begin{tikzpicture}[baseline=0pt]"] + (_tikz_under(under, k) if under is not None else []) + [
           f"\\fill[gray!18, nonzero rule, fill opacity=0.75] {' '.join(path)};",
           f"\\draw[black!70, line width=0.25pt] {' '.join(path)};",
           (f"\\draw[red!60, dashed, line width=0.3pt] (-0.2,{y_join * k:.3f}) -- ({right:.3f},{y_join * k:.3f});"
            if y_join is not None else ""),
           f"\\draw[gray!50, line width=0.2pt] (-0.2,0) -- ({right:.3f},0);"]
    for (x0, y0), (x1, y1) in handles:
        out.append(f"\\draw[draft!60, line width=0.2pt] ({x0 * k:.3f},{y0 * k:.3f}) -- ({x1 * k:.3f},{y1 * k:.3f});"
                   f"\\draw[draft, line width=0.2pt, fill=white] ({x1 * k:.3f},{y1 * k:.3f}) circle (0.35pt);")
    for x, y in dots:
        out.append(f"\\fill ({x * k:.3f},{y * k:.3f}) circle (0.45pt);")
    out.append(f"\\node[anchor=north west, font=\\scriptsize, inner sep=0pt] at (0,{-270 * k:.3f}) {{{label}: {on} on-curve points}};")
    out.append(r"\end{tikzpicture}\hfill")
    return "\n".join(out)


def write_sheet(notes, checks, status):
    drafts = {key: TTFont(FONTS_DIR / f"{STYLES[key]}-draft.otf") for key in ORDER}
    lib = {key: drafts[key].getBestCmap() for key in ORDER}
    orig = {key: TTFont(FONTS_DIR / f"{STYLES[key]}.otf") for key in ORDER}
    compare = {
        fam: [TTFont(FONTS_DIR / f) for f in files] for fam, _, files in COMPARE
    }
    cmaps = {fam: [f.getBestCmap() for f in fonts] for fam, fonts in compare.items()}

    L = []
    w = L.append
    w("% Generated by run_missing_glyphs_sheet.py (missing_glyphs.py); do not edit.")
    w(r"\documentclass[10pt]{article}")
    w(r"\usepackage[table]{xcolor}")
    w(r"\usepackage{fontspec}")
    w(r"\usepackage{longtable}")
    w(r"\usepackage{tikz}")
    w(r"\usepackage{geometry}")
    w(r"\geometry{a4paper, left=1.2cm, right=1.2cm, top=1.3cm, bottom=1.3cm}")
    w(r"\setlength{\parindent}{0pt}")
    w(r"\definecolor{draft}{RGB}{20,70,190}")
    w(r"\setmainfont{Libertinus Serif}[Path = ../fonts/, UprightFont = LibertinusSerif-Regular.otf,"
      r" ItalicFont = LibertinusSerif-Italic.otf, BoldFont = LibertinusSerif-Semibold.otf,"
      r" BoldItalicFont = LibertinusSerif-SemiboldItalic.otf]")
    w(r"\newfontfamily\LibDraft[Path = ../fonts/, UprightFont = LibertinusSerif-Regular-draft-merged.otf,"
      r" ItalicFont = LibertinusSerif-Italic-draft-merged.otf, BoldFont = LibertinusSerif-Semibold-draft-merged.otf,"
      r" BoldItalicFont = LibertinusSerif-SemiboldItalic-draft-merged.otf]{Libertinus Serif Draft}")
    for fam, label, files in COMPARE:
        w(f"\\newfontfamily\\{fam}[Path = ../fonts/, UprightFont = {files[0]}, ItalicFont = {files[1]},"
          f" BoldFont = {files[2]}, BoldItalicFont = {files[3]}]{{{label}}}")
    w(r"\begin{document}")
    w(r"\section*{Test sheet: drafts of the letters missing in the non-regular styles}")
    w(r"\textbf{Decided 2026-12-31: everything on this sheet is approved and goes into the patch.} ˹--˿ in the"
      r" semibold styles are slanted in semibold italic, as italic's; ᵝ ᵞ ᵟ are the style's own letters reduced (the"
      r" main row, not regular's slanted); the revisions of regular ɋ Ɋ, semibold Ɉ and italic ẝ replace the"
      r" designer's glyphs. The advance width of semibold Ɉ is 462, not 380 (J's + 82, as in the other styles; same outline).\par\medskip")
    w(r"To-do item: ``Create the glyphs that are missing in the non-regular styles because the base groups"
      r" now reach further than the designer's coverage (Ɇ Ɍ Ɏ ɏ ꝥ ꞓ Ɱ ꭒ ỿ exist only in regular,"
      r" Ɉ ẜ ẝ not in every style, and Ɋ Ỻ Ⅎ before them), as stage 2 already does for a few.''"
      r" BASE\_IPA has no gaps; these 15 letters of BASE\_LATIN are all.")
    w("")
    w(r"\smallskip Drafts are in \textcolor{draft}{blue}; black is the designer's glyph."
      r" The drafts are in \verb|fonts/*-draft.otf| (the patched fonts plus the drafts, with the anchors the patch's stages give them;"
      r" contours unmerged, as built) and \verb|fonts/*-draft-merged.otf| (overlaps merged, as font"
      r" generation does; the text of this sheet is set in it),"
      r" written by \verb|run_missing_glyphs_sheet.py|; the recipes are in \verb|missing_glyphs.py|."
      r" Each letter is drafted from the style's own letters where the regular glyph shows how the designer built it:")
    w(r"\begin{description}\setlength\itemsep{0pt}\small")
    w(r"\item[Method (rebuilt 2026-11-13)] Every draft is built from components, as a font source builds a"
      r" glyph: the base letter's own contours, plus a part that is a glyph of the font or one simple"
      r" contour, or a splice of two contours. No boolean operations: the drafts keep the components'"
      r" own points and \emph{overlap} where the components overlap (FontForge shows them unmerged; font"
      r" generation merges them). In regular the designer built most of these letters the same way:"
      r" Ɇ\,=\,E\,+\,U+0338 (0.2\,\% mismatch), Ɍ\,=\,R\,+\,U+0335, ẝ\,=\,ſ\,+\,U+0335, Ɉ\,=\,J\,+\,U+0336, …")
    w(r"\item[overlay] Ɍ Ɏ ɏ ẝ ꞓ ỻ: the base and the style's own stroke overlay mark (U+0335 or U+0336),"
      r" scaled to the bar's length and the style's bar thickness (own Đ, Ƚ or đ), placed as the mark"
      r" fits in the designer's glyph: its height, and its offset from the stem (or the de-slanted centre).")
    w(r"\item[reference] Ɇ: E and the long solidus U+0338 (redrawn in semibold and semibold italic, where"
      r" it was the short one), crossing half E's height 23 left of E's de-slanted centre."
      r" Ⅎ Ɐ Ʌ: turned references.")
    w(r"\item[part] ẜ ꝥ: the base and the stroke of regular's glyph as one contour (ẜ's a rectangle,"
      r" ꝥ's with its swelling ends), slanted and thickened to the style.")
    w(r"\item[splice] Ɱ (M and J's hook), ꭒ (u and ɿ's fishhook), ỿ (y and regular's ỿ loop),"
      r" ɋ (q's own descender and ʈ's hook, regular ɽ's, at the descender), Ɉ (italic J, its own crossbar"
      r" spliced out, + U+0336), Ỻ (I and L cut where their serifs overlap and joined, as regular's: one"
      r" outline and the counter between the stems), Ɋ (regular's Ɋ, its bowl spliced from the style's O, its tail lengthened"
      r" by splicing it with itself moved down): the outlines are cut where they cross a line and joined"
      r" there; points left on a straight edge are dropped.")
    w(r"\item[reduced] ᵝ ᵞ ᵟ: the style's own β γ δ, de-slanted, scaled to the box of regular's modifier"
      r" at its height and side bearings, and pushed outward or inward to the weight of regular's modifier"
      r" times the style's ᵛ over regular's ᵛ (the designer's own superscript weights: italic 0.89,"
      r" semibold 1.13, semibold italic 1.12). Regular's are drawn apart from β γ δ, not reduced"
      r" (the recipe check below)."
      r" Second row: regular's modifier, slanted (as the designer's italic ᵛ is regular's) and in the"
      r" semibold styles pushed outward by stage 3's rule.")
    w(r"\item[copy] ᵜ (a superscript U+1D25 ain, which no style has): regular's, as the second row of ᵝ ᵞ ᵟ;"
      r" the spacing modifiers ˪ ˫ ˯--˿: the lighter style's, pushed outward.")
    w(r"\end{description}")
    w(r"Each cell shows the base letter, the letter, and a letter of the same style with the analogous part."
      r" Comparison rows: Gentium Plus, Noto Serif and Junicode (the medievalist font, for ẜ ẝ ꝥ ỿ Ỻ ỻ Ⅎ);"
      r" Langscitinus is left out because it has exactly Libertinus's gaps. A dash: the font lacks the letter.")

    # Overview
    w(r"\subsection*{All drafts in context}")
    w(r"Each letter after its base letter; the last four are not in the to-do item (ɋ is outside the base"
      r" groups; Ɐ Ʌ ỻ have been in BASE\_LATIN since 2026-11-14, for their anchors)."
      r" The letters follow by decision: approved, approved but changed since, then the general sections"
      r" (control points of the grafts, recipe checks, turned letters), and the pending and rejected"
      r" letters last. After ``revised:'', the designer's glyphs revised because of problems found while"
      r" drafting: the base letter, the designer's glyph (black), and the revision (\textcolor{draft}{blue}),"
      r" in the styles where the designer's glyph exists; the revisions (PUA U+F630--F633 in the draft fonts) replace"
      r" the designer's glyphs in the patch since 2026-12-31.\par\smallskip")
    for key in ORDER:
        def pairs(entries):
            return r"\ ".join(
                _chars(CONTEXT[c][0]) + _chars(c, c, status[c][key] == "draft") for c, _, _ in entries)
        revised = [c for c in REVISIONS if REVISION_PUA[c] in lib[key]]
        rev = ""
        if revised:
            rev = (f"\\par\\nopagebreak{{\\normalsize\\color{{gray}}{LABEL[key]}, revised:}}\\ " + r"\ ".join(
                _chars(CONTEXT[c][0]) + _chars(c) + f'\\textcolor{{draft}}{{\\char"{REVISION_PUA[c]:04X}}}'
                for c in revised))
        w(f"{{\\small {LABEL[key]}}}\\par\\nopagebreak{{\\LibDraft{SHAPE[key]}\\fontsize{{18}}{{24}}\\selectfont "
          + pairs(LETTERS) + r"\quad " + pairs(EXTRAS) + rev + r"}\par\smallskip")

    w(r"\medskip\noindent\begin{minipage}{\linewidth}")
    marks = '\\char"034F\\char"0303\\char"0330'
    for key in ORDER:
        def marked(entries, original):
            out = []
            for c, _, _ in entries:
                if c in MODIFIERS or c in SUPERSCRIPTS:   # modifiers: no anchors, no marks
                    continue
                base = _chars(CONTEXT[c][0]) + marks
                cell = _chars(c) + marks
                if original and status[c][key] == "draft":
                    cell = f"\\hphantom{{\\LibDraft{SHAPE[key]}{cell}}}"
                elif not original and status[c][key] == "draft":
                    cell = f"\\textcolor{{draft}}{{{cell}}}"
                out.append(base + cell)
            return r"\ ".join(out)
        for original, family, label in ((True, r"\rmfamily", "original"), (False, r"\LibDraft", "patched")):
            w(f"{{\\small {LABEL[key]}, {label}}}\\par\\nopagebreak{{{family}{SHAPE[key]}\\fontsize{{19}}{{30}}\\selectfont "
              + marked(LETTERS, original) + r"\quad " + marked(EXTRAS, original) + r"}\par"
              + (r"\smallskip" if original else r"\medskip"))
    w(r"\end{minipage}\par\medskip")

    # Per letter
    import unicodedata
    from data.ipa.ipa_unicode import unicode_groups
    in_groups = {cp for g in ("BASE_LATIN", "BASE_IPA") for cp in unicode_groups[g]["items"]}
    outside = {c for c, _, _ in EXTRAS if ord(c) not in in_groups}
    def letter_sections(states):
        for state, title, intro in [x for x in SECTIONS if x[0] in states]:
            entries = [e for e in LETTERS + EXTRAS if DECISIONS[e[0]][0] == state]
            if not entries:
                continue
            w(f"\\section*{{{title}}}")
            if intro:
                w(intro + r"\par\medskip")
            for char, kind, _ in entries:
                w(r"\begin{minipage}{\linewidth}")
                w(f"\\subsection*{{{{\\LibDraft {_chars(char)}}}\\ U+{ord(char):04X} {unicodedata.name(char).title()} ({kind})"
                  + (" (outside the base groups)" if char in outside else "")
                  + f"{{\\normalfont\\small\\quad {_tex(DECISIONS[char][1])}}}}}")
                w(r"{\renewcommand{\arraystretch}{1.5}\begin{tabular}{@{}l" + "c" * 4 + "@{}}")
                w(" & " + " & ".join(f"\\small {LABEL[k]}" for k in ORDER) + r"\\\hline")
                cells = [_cell("LibDraft", k, CONTEXT[char], char, lib[k], status[char][k] == "draft")
                         for k in ORDER]
                w(r"\small Libertinus & " + " & ".join(cells) + r"\\")
                for fam, label, _ in COMPARE:
                    cells = [_cell(fam, k, CONTEXT[char], char, cmaps[fam][i]) for i, k in enumerate(ORDER)]
                    w(f"\\small {label} & " + " & ".join(cells) + r"\\")
                if char in REVISIONS:
                    cells = []
                    for k in ORDER:
                        if REVISION_PUA[char] not in lib[k]:
                            cells.append("")
                            continue
                        body = (_chars(CONTEXT[char][0]) + f'\\textcolor{{draft}}{{\\char"{REVISION_PUA[char]:04X}}}'
                                + _chars(CONTEXT[char][2:]))
                        cells.append(f"{{\\LibDraft{SHAPE[k]} {body}}}")
                    w(f"\\parbox{{2.6cm}}{{\\footnotesize {_tex(REVISIONS[char][0])}}} & "
                      + " & ".join(cells) + r"\\")
                for i, (vlabel, _) in enumerate(VARIANTS.get(char, [])):
                    cells = []
                    for k in ORDER:
                        if status[char][k] == "draft":
                            body = (_chars(CONTEXT[char][0]) + f'\\char"{VARIANT_PUA[char] + i:04X}'
                                    + _chars(CONTEXT[char][2:]))
                            cells.append(f"{{\\LibDraft{SHAPE[k]} {body}}}")
                        else:
                            cells.append("")
                    w(f"\\parbox{{2.6cm}}{{\\footnotesize {_tex(vlabel)}}} & " + " & ".join(cells) + r"\\")
                w(r"\end{tabular}}\par\smallskip")
                w(r"{\footnotesize")
                for key in ORDER:
                    if key in notes[char]:
                        w(f"\\textit{{{LABEL[key]}}}: {_tex(notes[char][key])}.\\par")
                for key in ORDER:
                    if key + "_rev" in notes[char]:
                        w(f"\\textit{{{LABEL[key]}, revision}}: {_tex(notes[char][key + '_rev'])}.\\par")
                w(r"}")
                w(r"\end{minipage}\par\bigskip")

    letter_sections(("approved", "changed"))

    # Control points of every draft
    w(r"\section*{Control points of the drafts}")
    w(r"Every draft as compiled into \verb|fonts/*-draft.otf| (what FontForge shows on opening them),"
      r" beside the designer's regular glyph: on-curve points black, off-curve points as open circles on"
      r" their handles. The components overlap, unmerged, as in a font source. The dashed line is a"
      r" splice's joining height (on the designer's regular glyph, where the recipe joins when it is run"
      r" in regular); at a splice, points left on a straight edge are dropped.\par\medskip")
    for char, y_join, k, under_kind in _figure_list():
        revision = y_join == "rev"
        fig_key = char
        under_note = {"donor": r" (underneath, in grey: the donor glyph as the graft placed it)",
                      "y": r" (underneath, in grey: the style's y)"}.get(under_kind, "")
        w(r"\par\begin{minipage}{\linewidth}")
        w(f"{{\\LibDraft {_chars(char)}}}\\ U+{ord(char):04X}"
          + ((r" revision: " + _tex(REVISIONS[char][0].split(": ", 1)[-1])) if revision else "") + under_note + r"\par\nopagebreak")
        for key in ORDER:
            glyphs = drafts[key].getGlyphSet()
            if revision:
                if REVISION_PUA[char] not in drafts[key].getBestCmap():
                    continue
                name = drafts[key].getBestCmap()[REVISION_PUA[char]]
                label = LABEL[key] + " (revision of the designer's)"
                y = JOINS.get((char, key))
            else:
                name = drafts[key].getBestCmap()[ord(char)]
                designer = char not in status or status[char][key] == "designer"
                label = LABEL[key] + (" (designer)" if designer else " (draft)")
                y = JOINS.get((char, key), y_join)
            under = None
            if under_kind == "donor":
                under = OVERLAYS.get((fig_key, key))
            elif under_kind == "y":
                under = _path(glyphs, drafts[key].getBestCmap()[ord("y")])
            w(_tikz_points(glyphs, name, y, label, k, under))
        w(r"\par\bigskip\end{minipage}\par")

    # Checks
    w(r"\section*{Recipe checks in regular}")
    w(r"The recipes that take a part from another letter, run in regular and compared with the designer's glyph"
      r" (in the regular draft font at U+F600 and up)."
      r" Mismatch: the ink of designer XOR recipe, at the same origin, over the designer's ink;"
      r" a shift of the whole letter counts double on a thin letter (once where ink is missing, once where"
      r" it is extra), so the mismatch after the best horizontal shift is given too.\par")
    w(r"\medskip{\renewcommand{\arraystretch}{1.6}\begin{tabular}{@{}lccrrrl@{}}")
    w(r"& designer & recipe & mismatch & best shift & advances & \\\hline")
    for char, pua, ratio, shifted, shift, adv, adv_designer, note in checks:
        cell_d = f"{{\\LibDraft\\fontsize{{34}}{{40}}\\selectfont {_chars(char)}}}"
        cell_r = f"{{\\LibDraft\\fontsize{{34}}{{40}}\\selectfont\\color{{draft}}\\char\"{pua:04X}}}"
        w(f"{_chars(char)} & {cell_d} & {cell_r} & {100 * ratio:.1f}\\,\\% &"
          f" {100 * shifted:.1f}\\,\\% at {shift:+d} & {adv_designer} / {round(adv)} &"
          f" \\parbox{{5.4cm}}{{\\footnotesize {_tex(note)}}}\\\\")
    w(r"\end{tabular}}")

    letter_sections(("pending", "rejected"))
    w(r"\end{document}")
    SHEET.write_text("\n".join(L) + "\n", encoding="utf-8")
    return SHEET
