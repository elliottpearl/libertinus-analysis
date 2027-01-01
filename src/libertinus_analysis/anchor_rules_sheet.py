# anchor_rules_sheet.py
"""
Test sheet, open (2027-01-01): every outline rule for base anchors, with its construction drawn on a letter, the letters it
sets, and the reason; the proposals that are left, for letters still set by hand or by the designer; and a test of each rule on
the outlines of six other fonts (place, misses): does it predict where they put the mark on their own letters?

The constructions are computed by the patch's own functions on the patched fonts. The lists of letters come from the
stages' tables (stem axis 7b, letter rules 7b2, rounded letters 7c), so a new letter appears by itself.

fonts/*-anchorrules.otf, test fonts: copies of the patched fonts with the proposed anchors (the letters' own only;
the accented letters and the letters that inherit follow when the patch does it). Brill is measured in memory, never drawn.
"""

import json
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from statistics import median

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

from data.ipa.ipa_unicode import unicode_groups

from .cap_anchors_sheet import COMPARISON, _comparison_paths, _head
from .config import TEX_DIR
from .curated_check_sheet import NAMES, _lined, _off, _ours, _range, _read, _set, _signed
from .curated_part3_sheet import Part3Rules
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_inherit import glyph_segments, intervals, set_anchor_in_baserec, get_base_record_for_glyph, stem_line
from .font_patching_letterrules import (
    TABLE, _bounds, _upright_box, counter_apex, first_extremes, first_split, lower_bowl, shared_stroke,
    stroke_axes,
)
from .font_patching_roundedletters import (
    CAPITALS, CLOSED, ITALIC_CLOSED, OPEN, ROMAN_ARMS, ROMAN_CLOSED, STEM_MIDDLE, _mark_anchor, _path, _rect, peak,
    stem_middle,
)
from .font_patching_stemaxis import CENTRAL_STEM, CURL_ABOVE, ONE_FOOT, stem_axis_x
from .font_patching import PROVENANCE_DIR
from .fontmetrics_helpers import SHIFT_K
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLES

NAME = "anchorrules"
TEX_PATH = TEX_DIR / "anchor_rules_sheet.tex"
SIDE = {0: "above", 2: "below"}
ABOVE, BELOW = 0, 2


def path(style):
    return f"fonts/LibertinusSerif-{FILES[style]}-{NAME}.otf"


# ------------------------------------------------------------
# The proposed rules
# ------------------------------------------------------------
def centroid(glyphs, glyph, slope, low=0.0, high=1.0):
    """(x sheared to the baseline, y) of the centre of gravity of the ink between two shares of the letter's height."""
    from fontTools.pens.statisticsPen import StatisticsPen
    from pathops import PathOp, op, simplify
    ink = _path(glyphs, glyph, (1, 0, -slope, 1, 0, 0))
    _, y0, _, y1 = ink.bounds
    pen = StatisticsPen()
    simplify(op(ink, _rect(-9999, 9999, y0 + low * (y1 - y0), y0 + high * (y1 - y0)), PathOp.INTERSECTION)).draw(pen)
    return pen.meanX, pen.meanY


def upright_middle(glyphs, glyph, slope, low=0.0, high=1.0):
    """The middle of the ink's box between two shares of the height, across the slant."""
    _, y0, _, y1 = _bounds(glyphs, glyph)
    h = y1 - y0
    return sum(_upright_box(glyph_segments(glyphs, glyph), slope, y0 + low * h, y0 + high * h - 1)) / 2


def under_counter(glyphs, glyph, slope):
    """(bottom of the upper closed counter, underside of the stroke that closes it): the waist of B P R."""
    from pathops import PathOp, op, simplify
    ink = simplify(_path(glyphs, glyph, (1, 0, -slope, 1, 0, 0)))
    boxes = sorted((c.bounds for c in ink.contours), key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
    counter = max((b for b in boxes[:-1] if b[3] - b[1] > 60), key=lambda b: b[3])
    middle = (counter[0] + counter[2]) / 2
    strip = op(ink, _rect(middle - .5, middle + .5, ink.bounds[1] - 9, counter[1] + 1), PathOp.INTERSECTION)
    return counter[1], max((c.bounds for c in strip.contours), key=lambda b: b[3])[1]


def first_join(segs, slope, low, high):
    """Counting strokes from the top: the height where a letter that has split into two or more strokes is one stroke
    again. Splits shorter than 8 % of the letter's height, and joins shorter than 5 %, do not count (serifs)."""
    split = ones = 0
    for y in range(int(high) - 1, int(low), -1):
        if len(intervals(segs, slope, y + 0.5)) > 1:
            split, ones = split + 1, 0
        else:
            ones += 1
            if split > 0.08 * (high - low) and ones > 0.05 * (high - low):
                return y + ones
    return None


def natural_cut(glyphs, glyph, slope, char):
    """The height where the upper part of the letter ends."""
    if char in "BPRʀ":
        return sum(under_counter(glyphs, glyph, slope)) / 2
    _, low, _, high = _bounds(glyphs, glyph)
    segs = glyph_segments(glyphs, glyph)
    if char in "æzZʐÆ":
        return first_extremes(segs, slope, low, high)[2]
    return (first_split if char == "A" else first_join)(segs, slope, low, high)


def _share(glyphs, glyph, y):
    _, low, _, high = _bounds(glyphs, glyph)
    return (y - low) / (high - low)


def _shape(m, char):
    """(outline segments, slope, lowest, highest) of a letter of any font, per 1000."""
    k = m.scale
    segs = [((a * k, b * k), (c * k, d * k)) for (a, b), (c, d) in glyph_segments(m.glyphset, m.cmap[ord(char)])]
    ys = [y for seg in segs for _, y in seg]
    return segs, m.slope, min(ys), max(ys)


def _gravity(m, char, low=-9999, high=9999):
    """X of the centre of gravity of the ink between two heights, per 1000, across the slant."""
    from fontTools.pens.statisticsPen import StatisticsPen
    from pathops import PathOp, op, simplify
    pen = StatisticsPen()
    path = _path(m.glyphset, m.cmap[ord(char)], (m.scale, 0, -m.slope * m.scale, m.scale, 0, 0))
    simplify(op(path, _rect(-9999, 9999, low, high), PathOp.INTERSECTION)).draw(pen)
    return pen.meanX


def _flat(segs):
    """The outline upside down; with the slope reversed, X across the slant stays as it is."""
    return [((a, -b), (c, -d)) for (a, b), (c, d) in segs]


def outer_part(segs, slope, low, high, cls):
    """(left, right, end) of the upper part (above) or the lower part (below): to the first extreme on each side."""
    if cls == ABOVE:
        return first_extremes(segs, slope, low, high)
    part = first_extremes(_flat(segs), -slope, -high, -low)
    return part and (part[0], part[1], -part[2])


def _outermost(segs, slope, low, high, cls):
    """The middle of the ink at the letter's highest or lowest point (2 units in)."""
    strokes = intervals(segs, slope, low + 2.3 if cls == BELOW else high - 2.3)
    return (strokes[0][0] + strokes[-1][1]) / 2


def place(rule, m, char, cls):
    """Where a rule puts the mark on a letter of any font: its distance from the middle of the ink, per 1000. None if the
    letter has no such feature. This is how a rule is tested on the other fonts' own outlines."""
    segs, slope, low, high = _shape(m, char)
    ink = sum(_upright_box(segs, slope, low, high - 1)) / 2

    def waist():
        return sum(under_counter(m.glyphset, m.cmap[ord(char)], slope)) / 2 * m.scale

    def part():
        return outer_part(segs, slope, low, high, cls)

    def feet():
        strokes = intervals(segs, slope, 10.3)
        return (sum(strokes[0]) + sum(strokes[-1])) / 4

    rules = {
        "middle of the ink": lambda: ink,
        "upper part": lambda: sum(part()[:2]) / 2,
        "lower part": lambda: sum(part()[:2]) / 2,
        "upper storey, balance point": lambda: _gravity(m, char, waist()),
        "balance point": lambda: _gravity(m, char),
        "halfway to the lowest point": lambda: (ink + _outermost(segs, slope, low, high, cls)) / 2,
        "storey halfway": lambda: (ink + sum(_upright_box(segs, slope, first_join(segs, slope, low, high), high - 1)) / 2) / 2,
        "stroke axes": lambda: stroke_axes(segs, slope, low, high, cls == ABOVE, char == "U"),
        "apex": lambda: sum(_upright_box(segs, slope, first_split(segs, slope, low, high), high - 1)) / 2,
        "shared stroke": lambda: shared_stroke(segs, slope, low, high),
        "points": feet,
        "lower bowl": lambda: lower_bowl(segs, slope),
    }
    try:
        x = rules[rule]()
    except (ValueError, TypeError, IndexError, ZeroDivisionError):   # the letter has no such feature
        return None
    return None if x is None else x - ink


def _miss(rule, char, cls, style):
    """How far the other fonts' marks are from where the rule puts them on their own letters."""
    found = []
    for name in NAMES:
        m = _read(f"fonts/{_comparison_paths(name)[STYLES.index(style)]}")
        value = _off(m, char, cls)
        if value is not None and value in _range(style, char, cls) and (x := place(rule, m, char, cls)) is not None:
            found.append(abs(value - x))
    return found


def _measure(style):
    return {(rule, char, cls, style): _miss(rule, char, cls, style) for rule, char, cls in TESTED}


MISSES = {}


def misses(rule, char, cls, styles):
    """The median of _miss over these styles, as text."""
    if not MISSES:
        with ProcessPoolExecutor(4) as pool:
            for part in pool.map(_measure, STYLES):
                MISSES.update(part)
    found = [v for style in styles for v in MISSES[FITTED.get(rule, rule), char, cls, style]]
    return f"{median(found):.0f}" if len(found) >= 4 else "--"


def proposed_x(rule, style, char, cls):
    """The X, sheared to the baseline, of a proposed rule in our font."""
    r = _rules(style)
    if rule == "metric rule":
        y = r.anchor(char, cls)[1]
        return r.candidate(char, cls, y) + SHIFT_K.get(style, {}).get(str(cls), 0) - y * r.slope
    return upright_middle(r.glyphs, r.cmap[ord(char)], r.slope) + place(rule, _ours(style), char, cls)


# ------------------------------------------------------------
# Which rules agree
# ------------------------------------------------------------
NEAR = 4    # units: two rules agree if they are this near in every style


def _candidates(style, char, cls):
    """{rule: X sheared to the baseline} of every rule that can be computed for the letter, whether or not it is meant for it."""
    r = _rules(style)
    glyph, slope, glyphs, y = r.cmap[ord(char)], r.slope, r.glyphs, r.anchor(char, cls)[1]
    k, half = SHIFT_K.get(style, {}).get(str(cls), 0), r.font["OS/2"].sxHeight / 2 * slope
    segs, (_, low, _, high) = glyph_segments(glyphs, glyph), _bounds(glyphs, glyph)
    ink = upright_middle(glyphs, glyph, slope)

    def feet():
        rows = [s for s in (intervals(segs, slope, v + .5) for v in range(6, 30)) if s]
        return (min(s[0][0] for s in rows) + max(s[-1][1] for s in rows)) / 2

    def part(end):
        found = end(segs, slope, low, high)
        return found and sum(_upright_box(segs, slope, found, high - 1)) / 2

    def stem():
        x = stem_axis_x(r.font, style, glyph, cls, y)
        return x and x + k - y * slope

    def apex():
        found = counter_apex(glyphs, glyph, cls)
        return found and found[0] - found[1] * slope

    rules = {
        "metric candidate": lambda: r.candidate(char, cls, y) + k - y * slope,
        "middle of the ink": lambda: ink,
        "stem axis": stem,
        "between the stems": lambda: stem_middle(r.font, style, glyph) - half,
        "stroke axes": lambda: stroke_axes(segs, slope, low, high, cls == ABOVE, char == "U"),
        "centre of gravity": lambda: centroid(glyphs, glyph, slope)[0],
        "halfway to the peak": lambda: (ink + peak(r.font, style, glyph, cls) - half) / 2,
        "counter apex": apex,
    }
    if cls == BELOW:
        rules["middle of the foot"] = feet
    else:
        rules["upper part"] = lambda: sum(first_extremes(segs, slope, low, high)[:2]) / 2
        found = first_split(segs, slope, low, high)
        if found and high - found > .08 * (high - low):     # not the rounding at the top of a serif or curve
            rules["top stroke"] = lambda: part(first_split)
    if char in "ÆŒæœɶ":
        rules["shared stroke"] = lambda: shared_stroke(segs, slope, low, high)
    out = {}
    for name, rule in rules.items():
        try:
            x = rule()
        except (ValueError, TypeError, IndexError, ZeroDivisionError):   # the letter has no such feature
            continue
        if x is not None:
            out[name] = x
    return out


@cache
def _agreeing(char, cls, styles):
    """The rules that put the mark where the patch has it, within NEAR in all these styles."""
    found = None
    for style in styles:
        r = _rules(style)
        x, y = r.anchor(char, cls)
        now = x + SHIFT_K.get(style, {}).get(str(cls), 0) - y * r.slope
        here = {name for name, u in _candidates(style, char, cls).items() if abs(u - now) <= NEAR}
        found = here if found is None else found & here
    return found or set()


ROMAN, ITALICS = ("regular", "semibold"), ("italic", "semibold_italic")
EVERY = tuple(STYLES)
PROPOSALS = (       # (letters, class, rule, styles)
    ("RBPʀ", ABOVE, "upper storey, balance point", EVERY),
    ("ÆZʐ", ABOVE, "upper part", EVERY),
    ("g", ABOVE, "balance point", EVERY),
    ("S", ABOVE, "storey halfway", EVERY),
    ("R", BELOW, "balance point", EVERY),
    ("SB", BELOW, "middle of the ink", EVERY),
    ("gʒƷɮ", BELOW, "halfway to the lowest point", EVERY),
    ("xX", BELOW, "metric rule", EVERY),
    ("y", BELOW, "metric rule", ROMAN),
    ("t", BELOW, "points", EVERY),
)
FITTED = {"metric rule": "middle of the ink"}      # the same in the upright styles; the others' advance widths are not comparable
APPROVED = (       # (letters, class, rule): made rules since 2026-12-31, tried again here
    ("AHU", ABOVE, None), ("æz", ABOVE, "upper part"), ("œŒɶ", ABOVE, "shared stroke"), ("WƱƲ", ABOVE, "middle of the ink"),
    ("Aʌ", BELOW, "stroke axes"), ("VW", BELOW, "points"), ("a", BELOW, "balance point"), ("ÆæœŒɶ", BELOW, "shared stroke"),
    ("β", BELOW, "lower bowl"), ("ƱƲʍ", BELOW, "middle of the ink"),
)
_RULE_OF = {"A": "apex", "H": "stroke axes", "U": "stroke axes"}
APPROVED_LIST = [(char, cls, rule or _RULE_OF[char]) for letters, cls, rule in APPROVED for char in letters]
PROPOSED_LIST = [(char, cls, rule, styles) for letters, cls, rule, styles in PROPOSALS for char in letters]
LOWER = "SBgʒƷzZsE"     # below: the lower part tried on letters with a bowl or a bar at the foot
TESTED = sorted({(FITTED.get(rule, rule), char, cls) for char, cls, rule, *_ in [*APPROVED_LIST, *PROPOSED_LIST]}
                | {("middle of the ink", char, cls) for char, cls, *_ in [*APPROVED_LIST, *PROPOSED_LIST]}
                | {(rule, char, BELOW) for char in LOWER for rule in ("lower part", "middle of the ink")}
                | {("balance point", "D", ABOVE), ("middle of the ink", "D", ABOVE), ("balance point", "D", BELOW), ("middle of the ink", "D", BELOW)})

WHY = {
    ("R", ABOVE): "No visible change in the upright styles. \\textbf{In the italics 14 and 16 right.} The other fonts do this, more or less.",
    ("B", ABOVE): "\\textbf{Your choice, see page 1.} Visible in italic: 24 left. The other fonts centre the mark on the letter.",
    ("P", ABOVE): "\\textbf{Your choice, see page 1.} Nothing visible moves. The other fonts centre the mark on the letter, which would be 13 to 18 left of ours.",
    ("ʀ", ABOVE): "As R. At most 12. Set by hand in all four styles until now.",
    ("Æ", ABOVE): "\\textbf{Regular 11 left, the others 17 to 22 right.} The same rule as æ. Brill, Gentium Plus and STIX Two have the mark within 20 of the middle of \\emph{their} upper part, mostly within 9. Set by hand in all four styles until now.",
    ("Z", ABOVE): "As z. At most 8.",
    ("ʐ", ABOVE): "As z; the tail does not count. At most 10.",
    ("g", ABOVE): "At most 10. In an earlier sheet I tried the centre of gravity of the part between baseline and x-height, which missed semibold italic by 18. That of the whole letter, with the lower bowl, fits all four styles, and the other fonts.",
    ("S", ABOVE): "At most 9. Close call: the middle of the letter fits the other fonts equally well, but would take the italics 13 right.",
    ("R", BELOW): "No visible change in the upright styles. \\textbf{In the italics 13 and 22 left}, as the upright styles already have it.",
    ("S", BELOW): "At most 6. I proposed the balance point before; the middle of the letter is simpler and fits at least as well.",
    ("B", BELOW): "\\textbf{13 right in regular, 12 left in semibold italic.} The styles now disagree. I proposed the balance point before; the middle of the letter fits the other fonts better.",
    ("g", BELOW): "\\textbf{Italic 17 left}; the others at most 5. Now italic has the mark on the right of the middle and the upright styles on the left.",
    ("ʒ", BELOW): "\\textbf{11 to 18 right in three styles.} The styles then agree within 5.",
    ("Ʒ", BELOW): "\\textbf{Regular 15 and semibold 29 right, italic 13 left.} The styles now differ by 44, then by 3.",
    ("ɮ", BELOW): "\\textbf{11 to 20 left in three styles.} This replaces the rule approved on the last sheet, which copied ʒ: if ʒ moves right, ɮ would go even further from the other fonts.",
    ("x", BELOW): "\\textbf{Regular 21 right}, italic 10 left: two careless designer's anchors. The letter is symmetrical.",
    ("X", BELOW): "\\textbf{Regular 16 and semibold italic 22 right}: the same.",
    ("y", BELOW): "\\textbf{Regular 18 right}, as semibold has it. The italics keep the vertex rule.",
    ("t", BELOW): "At most 6. t stands on its curved foot, and the crossbar above does not count. Set by hand in the upright styles until now.",
}


def _build(style):
    font = TTFont(patched(style))
    rules = Part3Rules(font, style)
    for letters, cls, rule, styles in PROPOSALS:
        for char in letters if style in styles else "":
            glyph, y = rules.cmap[ord(char)], rules.anchor(char, cls)[1]
            x = proposed_x(rule, style, char, cls) + y * rules.slope - SHIFT_K.get(style, {}).get(str(cls), 0)
            set_anchor_in_baserec(get_base_record_for_glyph(rules.sub, glyph)[0], cls, round(x), y)
    save_renamed(font, path(style))


def build_fonts():
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(_build, STYLES))


# ------------------------------------------------------------
# Drawing a construction
# ------------------------------------------------------------
@cache
def _rules(style):
    return Part3Rules(TTFont(patched(style)), style)


class Figure:
    """A letter with its mark, drawn from the outlines, and construction lines over it. Coordinates are sheared to the
    baseline: (u, y) is drawn at (u + y * slope, y)."""
    SCALE = .15      # pt per unit

    def __init__(self, style, char, cls):
        self.r, self.style, self.char, self.cls = _rules(style), style, char, cls
        self.slope, self.glyph = self.r.slope, self.r.cmap[ord(char)]
        self.segs = glyph_segments(self.r.glyphs, self.glyph)
        _, self.low, _, self.high = _bounds(self.r.glyphs, self.glyph)
        self.out = [self.outline(self.glyph, "black!22")]
        self.k = SHIFT_K.get(style, {}).get(str(cls), 0)

    def at(self, u, y):
        return f"({(u + y * self.slope) * self.SCALE:.2f}pt,{y * self.SCALE:.2f}pt)"

    def outline(self, glyph, colour, dx=0, dy=0, draw=False):
        pen = DecomposingRecordingPen(self.r.glyphs)
        self.r.glyphs[glyph].draw(pen)
        xy = lambda p: f"({(p[0] + dx) * self.SCALE:.2f}pt,{(p[1] + dy) * self.SCALE:.2f}pt)"
        parts = []
        for op, args in pen.value:
            if op == "moveTo":
                parts.append(xy(args[0]))
            elif op == "lineTo":
                parts.append("-- " + xy(args[0]))
            elif op == "curveTo":
                parts.append(f".. controls {xy(args[0])} and {xy(args[1])} .. {xy(args[2])}")
            elif op in ("closePath", "endPath"):
                parts.append("-- cycle")
            else:
                raise ValueError(op)
        return rf"\{'draw' if draw else 'fill'}[{colour}{',line width=.4pt,densely dashed' if draw else ''}] {' '.join(parts)};"

    def line(self, u, y0=None, y1=None, u1=None, colour="blue"):
        y0, y1 = self.low - 15 if y0 is None else y0, self.high + 15 if y1 is None else y1
        width = ".6pt" if colour == "red" else "2pt,opacity=.45"
        self.out.append(rf"\draw[{colour},line width={width}] {self.at(u, y0)} -- {self.at(u if u1 is None else u1, y1)};")

    def dot(self, u, y, colour="blue"):
        self.out.append(rf"\fill[{colour}] {self.at(u, y)} circle[radius=2pt];")

    def level(self, y, u0, u1):
        self.out.append(rf"\draw[blue,line width=.4pt,densely dotted] {self.at(u0, y)} -- {self.at(u1, y)};")

    def span(self, a, b, y):
        """A bar from a to b, for a width whose middle is taken."""
        self.out.append(rf"\draw[blue,line width=.8pt,|-|] {self.at(a, y)} -- {self.at(b, y)};")

    def box(self, low=0.0, high=1.0):
        h = self.high - self.low
        y0, y1 = self.low + low * h, self.low + high * h
        a, b = _upright_box(self.segs, self.slope, y0, y1 - 1)
        self.out.insert(0, rf"\fill[blue!9] {self.at(a, y0)} -- {self.at(b, y0)} -- {self.at(b, y1)} -- {self.at(a, y1)} -- cycle;")
        return a, b, y0, y1

    def text(self, x=None):
        """The figure, with the mark and the red line of its axis; x: another anchor X than the patch's."""
        anchor = self.r.anchor(self.char, self.cls)
        ax, ay = (anchor[0] if x is None else x), anchor[1]
        mark = self.r.cmap[0x0304 if self.cls == ABOVE else 0x0331]
        if self.cls == ABOVE and self.high > 560 and _mark_anchor(self.r.sub, mark + ".cap"):
            mark += ".cap"
        _, (mx, my) = _mark_anchor(self.r.sub, mark)
        self.out.append(self.outline(mark, "black!55", ax - mx, ay - my))
        u = ax + self.k - ay * self.slope
        _, m0, _, m1 = _bounds(self.r.glyphs, mark)
        ends = (self.low, m1 + ay - my + 45) if self.cls == ABOVE else (m0 + ay - my - 45, self.high)
        self.line(u, *ends, colour="red")
        return r"\begin{tikzpicture}[baseline=0pt]" + "\n".join(self.out) + r"\end{tikzpicture}"


def _axis(f, interval_y):
    strokes = intervals(f.segs, f.slope, interval_y + .3)
    return strokes


def fig_metric(f):
    a, b, _, _ = f.box()
    if f.slope:     # the advance lane
        f.out.pop(0)
        a, b = 0, f.r.font["hmtx"][f.glyph][0]
        for u in (a, b):
            f.line(u)
    f.span(a, b, f.low - 30 if f.cls == ABOVE else f.high + 30)


def fig_stem(f):
    midline, y0, y1 = stem_line(f.r.glyphs, f.glyph, foot=f.char == "Y")
    f.line(midline(y0) - y0 * f.slope, y0, y1, midline(y1) - y1 * f.slope)


def fig_stems(f):
    y = (max(f.low, -20) + f.high) / 2
    strokes = _axis(f, y)
    f.level(y, strokes[0][0] - 20, strokes[-1][1] + 20)
    for a, b in (strokes[0], strokes[-1]):
        f.dot((a + b) / 2, y)


def fig_axes(f):
    for side in (0, -1):
        rows = []
        for share in (range(45, 90) if f.char == "U" else range(12, 88)):
            y = f.low + (f.high - f.low) * share / 100
            strokes = _axis(f, y)
            if len(strokes) == 2 and max(b - a for a, b in strokes) < .45 * (f.high - f.low):
                rows.append((y, sum(strokes[side]) / 2))
        f.line(rows[0][1], rows[0][0], rows[-1][0], rows[-1][1])


def fig_feet(f):
    strokes = _axis(f, 10)
    for a, b in (strokes[0], strokes[-1]):
        f.dot((a + b) / 2, 10)


def fig_foot(f):
    a, b = _upright_box(f.segs, f.slope, 6, 30)
    f.span(a, b, 18)


def fig_vertex(f):
    a, b = _axis(f, .5)[0]
    f.dot((a + b) / 2, 5)


def fig_shared(f):
    rows = [(y, strokes[1]) for share in range(15, 86)
            if len(strokes := _axis(f, y := f.low + (f.high - f.low) * share / 100)) >= 3]
    for y, (a, b) in rows[::6]:
        f.dot((a + b) / 2, y)


def fig_ink(f):
    a, b, _, _ = f.box()
    f.span(a, b, f.low - 30 if f.cls == ABOVE else f.high + 30)


def _centroid(f, low=0.0, high=1.0):
    f.dot(*centroid(f.r.glyphs, f.glyph, f.slope, low, high))


def fig_closed(f):
    o = _bounds(f.r.glyphs, f.r.cmap[ord("o")])
    h = f.high - f.low
    low, high = max(0, (o[1] - f.low) / h), min(1, (o[3] - f.low) / h)
    f.box(low, high)
    _centroid(f, low, high)


def _ghost(f, other, right):
    """Another letter's outline set against the letter's left or right edge; the u of its middle."""
    g = f.r.cmap[ord(other)]
    o = _path(f.r.glyphs, g, (1, 0, -f.slope, 1, 0, 0)).bounds
    own = _path(f.r.glyphs, f.glyph, (1, 0, -f.slope, 1, 0, 0)).bounds
    dx = own[2] - o[2] if right else own[0] - o[0]
    f.out.append(f.outline(g, "blue", dx, draw=True))
    return (o[0] + o[2]) / 2 + dx, (own[0] + own[2]) / 2


def fig_open(f):
    middle, own = _ghost(f, "o", f.char in "ɔəǝ")
    y = f.low - 30 if f.cls == ABOVE else f.high + 30
    f.span(min(middle, own), max(middle, own), y)


def fig_peak(f):
    middle, _ = _ghost(f, "O", f.char == "Ɔ") if f.char in "CGƆ" else (upright_middle(f.r.glyphs, f.glyph, f.slope), 0)
    xheight = f.r.font["OS/2"].sxHeight
    tip = peak(f.r.font, f.style, f.glyph, f.cls) - xheight / 2 * f.slope
    f.line(middle)
    f.dot(tip, f.high if f.cls == ABOVE else f.low)


def fig_counter(f):
    x, y = counter_apex(f.r.glyphs, f.glyph, f.cls)
    f.dot(x - y * f.slope, y)


def fig_bowl(f):
    rows = [row for row in (_axis(f, y) for y in range(120)) if len(row) >= 2]
    f.span(sorted(r[0][1] for r in rows)[len(rows) // 2], max(r[-1][1] for r in rows), 60)


def fig_storey(f):
    low = _share(f.r.glyphs, f.glyph, natural_cut(f.r.glyphs, f.glyph, f.slope, f.char))
    f.box(low, 1)
    _centroid(f, low, 1)


def fig_balance(f):
    f.box()
    _centroid(f)


def fig_halfway_storey(f):
    cut = natural_cut(f.r.glyphs, f.glyph, f.slope, f.char)
    a, b, _, _ = f.box(_share(f.r.glyphs, f.glyph, cut), 1)
    f.line((a + b) / 2, cut, f.high)
    f.line(upright_middle(f.r.glyphs, f.glyph, f.slope), f.low, cut)


def fig_lowest(f):
    a, b, _, _ = f.box()
    f.dot((a + b) / 2, f.low)
    f.dot(_outermost(f.segs, f.slope, f.low, f.high, f.cls), f.low)


def fig_part(f):
    a, b, y0, _ = f.box(_share(f.r.glyphs, f.glyph, natural_cut(f.r.glyphs, f.glyph, f.slope, f.char)), 1)
    f.span(a, b, y0)


def fig_base(f):
    """ƈ: c inside it."""
    c = f.r.cmap[ord("c")]
    from .font_patching_derivedanchors import outline_shift
    f.out.append(f.outline(c, "blue", outline_shift(f.r.font, f.glyph, c)[0], draw=True))


# ------------------------------------------------------------
# The catalogue
# ------------------------------------------------------------
def _listed(*names):
    """[(letters, class, styles)] of the letter rules (stage 7b2) with these names."""
    return [(letters, cls, styles) for letters, cls, rule, _, styles in TABLE if rule in names]


def _of(table, styles=tuple(STYLES)):
    """The same from a table {codepoint: classes} of another stage."""
    return [("".join(chr(cp) for cp, classes in table.items() if cls in classes), cls, styles) for cls in (ABOVE, BELOW)]




def _metric_letters():
    """The base letters whose anchor is the metric candidate in every style (data/anchor_provenance)."""
    owners = [json.loads((PROVENANCE_DIR / f"{style}.json").read_text(encoding="utf-8")) for style in STYLES]
    letters = sorted({c for name in ("BASE_LATIN", "BASE_IPA") for cp in unicode_groups[name]["items"] if (c := chr(cp) if isinstance(cp, int) else cp).isalpha()})
    return [("".join(c for c in letters if all(ord(c) in _rules(s).cmap and o.get(_rules(s).cmap[ord(c)], {}).get(str(cls)) == "heuristic"
                                               for s, o in zip(STYLES, owners))), cls, EVERY) for cls in (ABOVE, BELOW)]


def catalogue():
    """(name, what it does, why, limits, letters, figures)"""
    return [
        ("Metric candidate", "The default. The middle of the letter's box; in the italics the middle of its advance width, along the slant. It reads only the letter's measurements, never its outline.",
         "A letter that is symmetrical, or nearly, is seen as centred on its middle.",
         "Wrong wherever something sticks out on one side only: a tail, an ear, a hook, a leg. The letters below are those of A--Z, a--z and the IPA that have it in all four styles.",
         _metric_letters(), ((fig_metric, "regular", "x", 0), (fig_metric, "italic", "x", 0))),
        ("Stem axis", "The middle line of the letter's one stem, carried to the mark along the font style's slant (not the actual slant of the letter).",
         "The letter is one stroke, and the eye takes the stroke for the letter. Below r ɾ F and upright f the stem is not in the middle, but it is all that stands on the line.",
         "Not above r or f, where the arm or hook counts too. In the italics the marks over i j ı ȷ follow the dot, and those under i ı l the middle of the curled foot.",
         [*_of({cp: tuple(c for c in classes if c or cp not in CURL_ABOVE) for cp, classes in CENTRAL_STEM.items()}), ("m", ABOVE, ROMAN), *(("".join(chr(cp) for cp, s in ONE_FOOT.items() if set(s) == set(styles)), BELOW, styles)
           for styles in (EVERY, ROMAN)), *_listed("stem", "middle stem")],
         ((fig_stem, "regular", "T", 0), (fig_stem, "regular", "r", 2), (fig_stem, "italic", "L", 0))),
        ("Between the stems", "Halfway between the middles of the two outer stems, at half the letter's height.",
         "The stems carry the letter. Serifs lie on different sides at the top and at the foot, so the box is off the middle; the stems are not.",
         "For stems of the same weight and direction. Where they differ, see the next rule.",
         [*_of(STEM_MIDDLE), *_of(ROMAN_ARMS, ROMAN), *_listed("stems")],
         ((fig_stems, "regular", "n", 0), (fig_stems, "italic", "ŋ", 2), (fig_stems, "regular", "v", 0))),
        ("Stroke axes", "For a letter of two strokes, at its open end: the line halfway between the axes of the strokes, followed to the end where the mark is.",
         "A stroke is seen as a line along its middle, whatever its weight. If one stroke is thicker, the line between the axes lies off the middle of the box, towards the thin one.",
         "Only at the open end. At the pointed end (A above, V below) the strokes merge and the mark goes to the point.",
         _listed("stroke axes"), ((fig_axes, "semibold", "A", 2), (fig_axes, "regular", "U", 0), (fig_axes, "italic", "ʌ", 2), (fig_axes, "italic", "H", 0))),
        ("Upper part", "The letter is labelled as having an upper part that counts. It runs from the top down to the first extreme of the outline on each side, where it has swelled out and turns back. The mark is centred on the tight box of that part, slanted in the italics: the middle of the ink (rule 8), for the part alone.",
         "The mark is read with the part under it: in æ the ball terminal on the left and the bowl of e on the right, in z the serif and the end of the bar. What sticks out further down (the bowl of a, the foot of z) does not count.",
         "That a letter has such a part is a person's judgement; the rule only finds where it ends, with no fraction of the height. Not where the weight is uneven, as in R (heavy stem, light bowl): there the centre of gravity is proposed.",
         _listed("upper part"), ((fig_part, "regular", "æ", 0), (fig_part, "regular", "z", 0), (fig_part, "italic", "z", 0))),
        ("Feet and points", "The middle of the part that comes to the mark: one foot (P ʎ), one point (V, italic y), halfway between two points (W); above A, the apex, down to where it splits into two strokes.",
         "The mark stands at the end of the letter, and that end is a foot or a point.",
         "Italic y: the point where the arms meet; the tail does not count. Regular A has its apex cut at an angle, so the middle of the apex is 16 right of the letter's middle.",
         _listed("foot", "outer feet", "vertex", "apex"), ((fig_part, "regular", "A", 0), (fig_foot, "regular", "P", 2), (fig_feet, "regular", "W", 2), (fig_vertex, "italic", "y", 2))),
        ("Shared stroke", "The stroke that the two letters of a digraph have in common.",
         "It is the seam: a mark there belongs to both halves. The middle of the box moves with the wider half.",
         "Not Æ above, whose slanting A leaves the top left empty (section 2), nor æ above (upper part, 5 to 8 to the right of the letter's middle).",
         _listed("shared stroke"), ((fig_shared, "regular", "œ", 0), (fig_shared, "regular", "Æ", 2))),
        ("Middle of the ink", "The middle of the ink's box, whatever the advance width.",
         "For a letter that is balanced but does not stand in the middle of its advance width, which matters in the italics; and for l with a curl or tail, which spreads to both sides.",
         "As the metric candidate.",
         _listed("ink"), ((fig_ink, "italic", "Ʊ", 0), (fig_ink, "regular", "ɭ", 2))),
        ("Rounded letters, closed", "The centre of gravity of the ink within the height of o.",
         "The point where the shape would balance. A bowl and a stem pull the mark according to their weight, so it stands between the middle of the bowl and the middle of the box. Ascenders and descenders do not count.",
         "s and the two-storey a have no bowl of o's, but balance the same way. Not for open letters: the eye closes the gap, the ink does not.",
         [*_of(CLOSED), *_of(ROMAN_CLOSED, ROMAN), *_of(ITALIC_CLOSED, ITALICS)],
         ((fig_closed, "regular", "b", 2), (fig_closed, "regular", "a", 2), (fig_closed, "italic", "d", 2))),
        ("Rounded letters, open", "Halfway between the middle of o, set against the letter's round side (dashed), and the middle of the letter's box.",
         "The eye completes the circle, but not entirely. The mark stands between the circle that is meant and the letter that is there.",
         "ʗ takes c's distance; Ə the same rule with O.",
         [*_of(OPEN), *_listed("halfway with O", "as c")], ((fig_open, "regular", "c", 0), (fig_open, "regular", "ə", 0))),
        ("Peak", "For the round capitals: halfway between the middle of O (in C and G set against the left edge, dashed) and the letter's highest or lowest point.",
         "The round strokes are thickest off the axis, as with a broad pen, so the top of the curve is off the middle. The mark goes halfway with it.",
         "Q takes O's place. U only below, at its bowl.",
         [*_of(CAPITALS), ("Q", ABOVE, EVERY), ("Q", BELOW, EVERY), *_listed("peak, open to the left")],
         ((fig_peak, "regular", "O", 0), (fig_peak, "regular", "C", 0), (fig_peak, "regular", "U", 2))),
        ("Counter apex", "The deepest point of the cup that a hook forms; under an arch, its highest point.",
         "A mark under a hook that curls left would stand beside it if it followed the stem, and too far left if it followed the box. The turn of the curve is its visual centre.",
         "Upright f stands on a foot and has the stem axis below.",
         _listed("counter apex"), ((fig_counter, "regular", "j", 2), (fig_counter, "italic", "f", 2), (fig_counter, "regular", "f", 0))),
        ("Lower bowl", "The middle of the lower bowl, without the stem.",
         "The stem goes on below the line, so the mark has only the bowl to stand under.",
         "β alone.",
         _listed("lower bowl"), ((fig_bowl, "regular", "β", 2), (fig_bowl, "italic", "β", 2))),
        ("Inherited", "A letter made from another by a hook, tail or bar takes the other's anchor, moved with the shape.",
         "The reader sees c with a hook, not a new shape. So the hook does not pull the mark to its side.",
         "Only where the base letter is found in the outline, and the added part is out of the mark's way. About 100 letters (\\texttt{DERIVED-LETTERS.md}); a few examples here.",
         [("ƈɚɝøłŧɓ", ABOVE, EVERY), ("ɮȿɖɳøʂ", BELOW, EVERY)], ((fig_base, "regular", "ƈ", 0),)),
    ]


NEW = (     # (name, what, why, limits, figures, [(class, letters)])
    ("Upper part", "For Æ Z ʐ above, as æ and z have it: from the top down to the first extreme on each side; the mark goes on the middle of that box.",
     "In Æ the upper part is the E and the tip of the A. The A's leg starts far to the left, but low down, so it does not pull the mark. This is the whole reason why Æ has its mark towards the E.",
     "Only where the lower part is wider on one side, and the upper part is a shape of its own.",
     ((fig_part, "regular", "Æ", 0, "upper part"), (fig_part, "regular", "Z", 0, "upper part"), (fig_part, "italic", "ʐ", 0, "upper part")), ((ABOVE, "ÆZʐ"),)),
    ("Upper storey, balance point", "For R ʀ above, and perhaps B P: the part down to the stroke that closes the upper bowl; the mark goes on its centre of gravity.",
     "The part is found from the closed counter. Its weight is uneven, a heavy stem and a light bowl, so the middle of the box is not the middle of the weight.",
     "R's leg is what makes this necessary: it widens the letter to the right, far below the mark. P and B have no such leg, and there the other fonts use the middle of the letter.",
     ((fig_storey, "regular", "R", 0, "upper storey, balance point"), (fig_storey, "regular", "ʀ", 0, "upper storey, balance point"),
      (fig_storey, "regular", "B", 0, "upper storey, balance point"), (fig_storey, "regular", "P", 0, "upper storey, balance point")), ((ABOVE, "RʀBP"),)),
    ("Balance point", "For R below and g above: the centre of gravity of the whole letter, as s below has now.",
     "R's leg reaches far right but is light; stem and bowl outweigh it. In g the ear does the same at the top right.",
     "No part is singled out. It fits these two and not D (section 3).",
     ((fig_balance, "regular", "R", 2, "balance point"), (fig_balance, "italic", "R", 2, "balance point"), (fig_balance, "regular", "g", 0, "balance point")), ((BELOW, "R"), (ABOVE, "g"))),
    ("Halfway to the lowest point", "For g ʒ Ʒ ɮ below: halfway between the middle of the letter and its lowest point. It is the peak rule of O C G U, for other letters with a round foot.",
     "The lower bowl is round and its lowest point is off the middle. The eye sees both: the bowl as a whole, and the point nearest to the mark.",
     "Here a lower part alone does not help: the lower bowl is as wide as the letter.",
     ((fig_lowest, "regular", "g", 2, "halfway to the lowest point"), (fig_lowest, "regular", "ʒ", 2, "halfway to the lowest point"),
      (fig_lowest, "regular", "Ʒ", 2, "halfway to the lowest point"), (fig_lowest, "regular", "ɮ", 2, "halfway to the lowest point")), ((BELOW, "gʒƷɮ"),)),
    ("Middle of the letter", "For S B below the middle of the ink; for x X, and y in the upright styles, below, the metric rule, which there is the same within 3.",
     "The lower half of S and B is the wider half, so the lower part's box is the letter's box. x and X are symmetrical.",
     "These letters need no outline rule, only the removal of uneven designer's anchors.",
     ((fig_ink, "regular", "S", 2, "middle of the ink"), (fig_ink, "regular", "B", 2, "middle of the ink"), (fig_ink, "regular", "x", 2, "metric rule")), ((BELOW, "SBxXy"),)),
    ("Foot", "For t below: halfway between the outer edges of what stands on the baseline, as V and W have it.",
     "The foot is the lower part of t. The crossbar reaches further left, but it is high up.",
     "A lower part found by extremes would include the crossbar, because the stem never turns back before it.",
     ((fig_feet, "regular", "t", 2, "points"), (fig_feet, "italic", "t", 2, "points")), ((BELOW, "t"),)),
    ("Storey halfway", "For S above: halfway between the middle of the upper storey and the middle of the letter. The storey ends at the spine.",
     "S's upper storey is narrower than the lower and stands a little to the left. The mark belongs to it but is read with the whole letter.",
     "A weak rule, for one letter. It is here because the italics need something.",
     ((fig_halfway_storey, "regular", "S", 0, "storey halfway"), (fig_halfway_storey, "italic", "S", 0, "storey halfway")), ((ABOVE, "S"),)),
)


def _figures(figures):
    cells = []
    for draw, style, char, cls, *rule in figures:
        f = Figure(style, char, cls)
        draw(f)
        x = None
        if rule:
            y = f.r.anchor(char, cls)[1]
            x = proposed_x(rule[0], style, char, cls) + y * f.slope - f.k
        cells.append(rf"\begin{{tabular}}[b]{{@{{}}c@{{}}}}{f.text(x)}\\[3pt]{{\scriptsize {char} {SIDE[cls]}, {STYLE_LABEL[style].lower()}}}\end{{tabular}}")
    return r"\mbox{}\hfill " + r"\hfill ".join(cells) + r"\hfill\mbox{}\par"


MARKS = {ABOVE: "\u0304\u0303\u0302\u0301\u0308\u030c\u0300\u030a", BELOW: "\u0331\u0325\u0330\u032a\u0324\u032f\u031f\u032c"}
MARK_NAMES = {ABOVE: "macron, tilde, circumflex, acute, diaeresis, caron, grave, ring", BELOW: "macron, ring, tilde, bridge, diaeresis, inverted breve, plus, caron"}
ROOM = 34       # glyphs in a line


def _merged(rows):
    """[(class, [(styles, letters)])] of what a rule sets, without the no-break space and private letters."""
    merged = {}
    for letters, cls, styles in rows:
        letters = [c for c in letters if c != "\u00a0" and not 0xE000 <= ord(c) < 0xF900]
        if letters:
            merged.setdefault((cls, tuple(s for s in STYLES if s in styles)), []).extend(letters)
    return [(cls, found) for cls in (ABOVE, BELOW) if (found := [(styles, chars) for (c, styles), chars in merged.items() if c == cls])]


def _in_styles(styles):
    return "" if len(styles) == 4 else " (" + ", ".join(STYLE_LABEL[s].lower() for s in styles) + ")"


def _letters_of(rows):
    """What the rule sets, in words, and the letters in the four styles, each with as many marks as there is room for."""
    out = []
    for cls, entries in _merged(rows):
        out.append(rf"\textbf{{{SIDE[cls].capitalize()}:}} " + "; ".join(" ".join(chars) + _in_styles(styles) for styles, chars in entries) + r"\par")
        most = max(sum(len(chars) for styles, chars in entries if style in styles) for style in STYLES)
        marks = MARKS[cls][:max(1, min(8, ROOM // most))]
        for style in STYLES:
            groups = ["\\ ".join(c + "\\cgj " + mark for mark in marks) for styles, chars in entries if style in styles for c in chars if ord(c) in _rules(style).cmap]
            if groups:
                gap = r"\hspace{13pt plus 2pt} " if len(marks) > 1 else r"\ \ "
                sample = _set(r"\Patch", style, gap.join(groups) + r"\par", 19)
                out.append(rf"\rule[-7pt]{{0pt}}{{22pt}}\hspace*{{5mm}}\makebox[2.6cm][l]{{\scriptsize {STYLE_LABEL[style]}}}"
                           rf"\parbox[t]{{22.5cm}}{{\raggedright {sample}}}\par")
    return "\n".join(out)


# The rule's own name among those of _candidates
OWN = {"Metric candidate": "metric candidate", "Stem axis": "stem axis", "Between the stems": "between the stems", "Stroke axes": "stroke axes", "Upper part": "upper part",
       "Feet and points": "middle of the foot", "Shared stroke": "shared stroke", "Middle of the ink": "middle of the ink",
       "Rounded letters, closed": "centre of gravity", "Peak": "halfway to the peak", "Counter apex": "counter apex"}
SUPERSCRIPTS = "".join(chr(cp) for cp in (*range(0x2B0, 0x2B9), *range(0x2E0, 0x2E5), *range(0x1D2C, 0x1D6B)))


def _also(name, rows):
    """The other rules that give the same place, and the letters for which they do."""
    found = {}
    for cls, entries in _merged(rows):
        for styles, chars in entries:
            for char in chars:
                if char in SUPERSCRIPTS:
                    continue
                for rule in _agreeing(char, cls, styles) - {OWN.get(name), "top stroke" if char == "A" else None}:
                    found.setdefault(rule, {}).setdefault((cls, styles), []).append(char)
    if not found:
        return ""
    parts = [rf"\emph{{{rule}}} for " + ", ".join(" ".join(chars) + f" {SIDE[cls]}{_in_styles(styles)}" for (cls, styles), chars in where.items())
             for rule, where in sorted(found.items())]
    return r"\textbf{Another rule gives the same:} " + "; ".join(parts) + r".\par" + "\n"


def _card(number, name, what, why, limits, letters, figures):
    return (rf"\subsection*{{{number}. {name}}}" + "\n" rf"\textbf{{Rule:}} {what}\par \textbf{{Why:}} {why}\par \textbf{{Limits:}} {limits}\par" + "\n" + _also(name, letters) + "\\medskip\n"
            + _figures(figures) + r"\medskip" + "\n" + _letters_of(letters))


# ------------------------------------------------------------
# Measurements
# ------------------------------------------------------------
def _after(style):
    return _read(path(style), SLOPE[style])


def _sample(m, family, style, char, cls, size, bold=False, theirs=False):
    value = _off(m, char, cls)
    if value is None or theirs and value not in _range(style, char, cls):
        return r"\textcolor{gray}{--}"
    return rf"{_lined(m, family, style, char, cls, size)}\hspace{{4pt}}" + (rf"\textbf{{{_signed(value)}}}" if bold else _signed(value))


def _comparison(char, cls, rule, styles):
    rows = []
    for i, style in enumerate(STYLES):
        cells = [_sample(_ours(style), r"\Patch", style, char, cls, 33), _sample(_after(style), r"\Check", style, char, cls, 33, True),
                 _signed(_off(_read(f"fonts/{_comparison_paths('Brill')[i]}"), char, cls))]
        cells += [_sample(_read(f"fonts/{_comparison_paths(name)[i]}"), family, style, char, cls, 22, theirs=True) for name, family in COMPARISON]
        low, high = (-10, 41) if cls == ABOVE else (-20, 36)
        rows.append(rf"\rule[{low}pt]{{0pt}}{{{high}pt}}{STYLE_LABEL[style]} & " + " & ".join(cells) + r"\\")
    head = ["now", r"\textbf{proposed}", "Brill", *(name for name, _ in COMPARISON)]
    return "\n".join([r"\begin{minipage}{\textwidth}" + rf"\subsection*{{{char} {SIDE[cls]} \quad {{\normalfont\normalsize \textbf{{Proposal: {rule}, {'all' if len(styles) == 4 else 'upright'} styles}}}}}}",
                      WHY[char, cls] + r"\par\smallskip",
                      r"{\small\begin{tabular}{@{}lp{2.9cm}p{2.9cm}p{1.1cm}" + "p{2.5cm}" * 5 + r"@{}}\toprule & " + " & ".join(head) + r"\\\midrule",
                      *rows, r"\bottomrule\end{tabular}}\end{minipage}\par\bigskip"])


def _pair(rule, char, cls, styles=None):
    """Upright and italic misses of a rule."""
    return " & ".join(misses(rule, char, cls, group) if not styles or set(group) <= set(styles) else "" for group in (ROMAN, ITALICS))


def _by_hand():
    """{(letter, class)} that are curated in some style."""
    from importlib import import_module
    found = set()
    for style in STYLES:
        bases = next(v["bases"] for v in vars(import_module(f"data.fontanchors_human.{style}")).values() if isinstance(v, dict) and "bases" in v)
        found |= {(chr(cp), cls) for cp, anchors in bases.items() for cls in anchors}
    return found


def _overview():
    """Every proposal in a line: what moves, and how well the rule predicts the other fonts."""
    hand = _by_hand()
    out = [r"\begin{longtable}{@{}lllrrrr@{\qquad}rr@{\qquad}rr@{}}\toprule"
           r"& & & \multicolumn{4}{c@{\qquad}}{moves (minus: left)} & \multicolumn{2}{c@{\qquad}}{rule misses} & \multicolumn{2}{c}{middle misses}\\"
           r"letter & rule & by hand now & reg. & it. & semib. & s. it. & upright & italic & upright & italic\\\midrule\endhead"]
    for char, cls, rule, styles in PROPOSED_LIST:
        moves = [_off(_after(st), char, cls) - _off(_ours(st), char, cls) for st in STYLES]
        cells = " & ".join(rf"\textbf{{{_signed(v)}}}" if abs(v) > 10 else _signed(v) if v else "0" for v in moves)
        out.append(rf"{char} {SIDE[cls]} & {rule} & {'yes' if (char, cls) in hand else ''} & {cells} & {_pair(FITTED.get(rule, rule), char, cls, styles)} & {_pair('middle of the ink', char, cls, styles)}\\")
    return "\n".join([*out, r"\bottomrule\end{longtable}"])


def _approved():
    """The rules approved since 2026-12-31, on the other fonts."""
    out = [r"\begin{tabular}[t]{@{}llrr@{\qquad}rr@{}}\toprule & & \multicolumn{2}{c@{\qquad}}{rule misses} & \multicolumn{2}{c}{middle misses}\\"
           r"letter & rule & upright & italic & upright & italic\\\midrule"]
    halves = [APPROVED_LIST[:len(APPROVED_LIST) // 2], APPROVED_LIST[len(APPROVED_LIST) // 2:]]
    return r"\hspace{1.5cm}".join("\n".join([*out, *(rf"{char} {SIDE[cls]} & {rule} & {_pair(rule, char, cls)} & {_pair('middle of the ink', char, cls)}\\" for char, cls, rule in half),
                                  r"\bottomrule\end{tabular}"]) for half in halves)


def _lower_parts():
    """The mirrored rule (lower part, to the first extremes), tried on letters with a bowl or bar at the foot."""
    out = [r"\begin{tabular}{@{}lrrrr@{\qquad}rrrr@{\qquad}rr@{\qquad}rr@{}}\toprule & \multicolumn{4}{c@{\qquad}}{now} & \multicolumn{4}{c@{\qquad}}{with a lower part rule} "
           r"& \multicolumn{2}{c@{\qquad}}{rule misses} & \multicolumn{2}{c}{middle misses}\\"
           r"below & reg. & it. & semib. & s. it. & reg. & it. & semib. & s. it. & upright & italic & upright & italic\\\midrule"]
    for char in LOWER:
        now = " & ".join(_signed(_off(_ours(st), char, BELOW)) for st in STYLES)
        new = " & ".join("--" if (x := place("lower part", _ours(st), char, BELOW)) is None else _signed(round(x)) for st in STYLES)
        out.append(rf"{char} & {now} & {new} & {_pair('lower part', char, BELOW)} & {_pair('middle of the ink', char, BELOW)}\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


INTRO = r"""\section*{The rules for base anchors: recommendations and open decisions}
This sheet replaces all earlier versions. Nothing proposed here is in the patch.

\textbf{What is new}
\begin{itemize}\itemsep0pt
\item \textbf{A lower part rule.} I tried it on nine letters with a bowl or bar at the foot. None needs it under that name, because the lower part is either the widest part, so that its box is the letter's box (S B Z), or a foot, a point or a bowl, which have rules already (section 1).
\item \textbf{A test on other fonts.} Each rule was applied to the \emph{outlines of six other fonts}, and the place compared with where those fonts put the mark. ``Misses'' is the median distance. That is better evidence than comparing places, because every font draws its letters differently.
\item \textbf{Each anchor gets two labels: which part, and which centre.} This is the second pass of \texttt{ANCHOR-HEURISTICS.md}, section 6.
\end{itemize}

\textbf{To decide}
\begin{enumerate}\itemsep1pt
\item \textbf{Hardly anything moves (at most 12): approve?} ʀ Z ʐ g S above, t S below.
\item \textbf{Visible moves: approve?} Æ above, R above and below, B g ʒ Ʒ ɮ below, and the careless designer's anchors of x X y below.
\item \textbf{B and P above: which of the two?} Until now I proposed the upper storey, as for R. But the other fonts simply use the middle of the letter: for P it misses them by 2 to 4, the upper storey by more than 20. \emph{Upper storey:} only italic B moves visibly, 24 left, and P stays where you approved it on 2026-12-29. \emph{Middle:} P moves 13 to 18 left, and B 6 to 23. I recommend the upper storey, for continuity and because R has it, but the other fonts are against it.
\item \textbf{Heights of italic Ʒ below and ɖ ʔ ʕ above by script: approve?} Nothing moves (section 7).
\item \textbf{Stay by hand: agree?} D above and below, ɽ and ƴ above, Ƣ ƣ below. No rule fits them (section 3).
\end{enumerate}
With all of these, 17 of the 40 base anchors that are set by hand would be left.

\textbf{Rules you approved in the last days:} all but one stay (section 4). The exception is ɮ below.

\subsection*{How to read the drawings}
\textcolor{red}{Red}: the line that the rule gives, along the slant of the style; the mark is centred on it. \textcolor{blue}{Blue}: what the rule measures. \textbf{Numbers} are the distance of the macron's middle from the middle of the letter's ink, per 1000 of the type size; minus is left. Under about 10 is hard to see.

\textbf{Samples} in section 5: each letter has as many marks as there is room for, in this order. Above: @ABOVE@. Below: @BELOW@. The dots are left out, because on tall letters they have a lookup of their own.

\textbf{The other fonts:} Brill (measured only), Gentium Plus, STIX Two, Pagella, Junicode, Noto Serif. Places far from all the others, and letters without an anchor, are left out.
"""

PARTS = r"""\newpage\section*{1. Two labels: which part, and which centre}
Every rule answers two questions. \textbf{Which part of the letter does the mark belong to?} That is a person's label, and it can differ above and below. \textbf{What is the centre of that part?} That is computed from the outline.\par\medskip
\begin{tabular}{@{}lp{6.2cm}p{7.2cm}p{7.2cm}@{}}\toprule
part & how it is found & above & below\\\midrule
whole letter & -- & most letters (metric rule); W Ʊ Ʋ (middle of the ink); O C G Q (peak); a o b d p q (balance point) & most letters (metric rule); O C G Q U (peak); a o b d s (balance point). \textbf{New:} S B x X y; R; g ʒ Ʒ ɮ\\[3pt]
upper or lower part & to the first extreme on each side & æ z. \textbf{New:} Æ Z ʐ & no letter needs it\\[3pt]
upper storey & to the stroke that closes the counter & \textbf{New:} R ʀ, perhaps B P & --\\[3pt]
point or foot & the strokes at the letter's end & A & V W, italic y, P ʎ. \textbf{New:} t\\[3pt]
one stem & its two straight edges & i l I T L … & i l I T Y F r f …\\[3pt]
two strokes & their axes & H U, n u & A ʌ, ŋ\\[3pt]
one bowl & without the stem, or the deepest point of a hook & f ƒ & β; j ȷ ɟ ʄ …\\[3pt]
shared stroke & the stroke that two letters share & Œ œ ɶ & Æ Œ æ œ ɶ\\[3pt]
another letter & its outline inside this one & ƈ ɚ ɝ … & ȿ …\\\bottomrule
\end{tabular}\par\medskip
\textbf{So there are lower part rules,} in the lines for points, feet, stems and bowls. What does not exist is a letter for which the mirror image of the æ rule is the best one. The table below shows the letters where it could have been: it either gives the middle of the letter, or fits the other fonts less well.\par\medskip
"""

KEEP = r"""\newpage\section*{3. What stays by hand}
\textbf{D, above and below.} D has no waist, so by its outline the whole letter counts. Its middle is 23 to 30 right of our marks above, and so, nearly, is its centre of gravity. The other fonts are no help: both centres miss them by about 20, because they disagree with each other (from 48 left to 11 right). Keep.\par\smallskip
\textbf{ɽ above, italics.} Ours is 28 right of the middle, between the stem and the ball. The other fonts are near the middle (they miss it by about 12). Keep for now, but this is the one I would look at next.\par\smallskip
\textbf{ƴ above, semibold styles.} The hook at the top right pulls every computed centre away from the arms.\par\smallskip
\textbf{Ƣ ƣ below.} The mark stands left of the descending stem, where there is room. That is a decision about collisions, not about a centre.\par
"""

CHECKED = r"""\section*{4. The approved rules, tried on the other fonts}
These have been made rules since 2026-12-31, in the place of anchors set by hand.\par\medskip
"""

VERDICT = r"""\par\medskip
\textbf{Confirmed} (the rule misses by less than the middle does, or both by little): A H V W, U in the upright styles, z, a; Æ below, clearly. \textbf{No difference in our font:} æ above, where rule and middle are at most 9 apart.\par\smallskip
\textbf{Not confirmed, but I would keep them:} Œ and ɶ, above and below, and œ below in the italics. The other fonts do not use the stroke that the two letters share; they stay closer to the middle. Ours are 4 to 27 right of it, and the shared stroke keeps the mark above and the mark below in line. If that looks too far right to you, the semibold œ is the one to look at.\par\smallskip
\textbf{β below:} the other fonts disagree with each other in the upright styles; in the italics the lower bowl fits better than the middle.\par\smallskip
\textbf{ʌ ʍ below, italics:} neither fits, because most other fonts draw another italic letter.\par\smallskip
\textbf{To change:} ɮ below (section 2). \textbf{Not tried here,} because they depend on another letter or on few fonts: ȴ ɭ ʗ, and ƈ ɚ ɝ ȿ.\par
"""


AGREE = r'''\newpage\section*{6. Anchors that fit two or more rules}
Yes, there are many. Every rule was tried on every letter of section 5, whether or not it is meant for it (except the open rounded letter rule and the lower bowl, which only make sense for their own shapes). Two rules ``agree'' if they are within 4 of each other in every style that the rule covers. Each rule's page lists the cases (``Another rule gives the same''). They are of three kinds:\par\medskip
\textbf{1. The letter is symmetrical, so every rule finds the same axis.} o (five rules), O, ɪ, I, H, m, W. Here the choice of a rule means nothing, and the letter is no evidence for it.\par\medskip
\textbf{2. Two rules look at the same stroke under two names.} Below r ɾ F ʃ the stem's axis is the middle of the foot. Above L ʟ ɻ it is the one stroke that reaches the top. In roman v, half the height between the arms and the line between their axes are the same.\par\medskip
\textbf{3. Two different features fall together.} These are the interesting ones, since two arguments support one place, or one of them is chance; the outline cannot say which:
\begin{itemize}\itemsep0pt
\item e above, and ə ǝ below: halfway between o and the letter (the rule), and the deepest point of the counter.
\item C below: halfway to the lowest point of the curve (the rule), and the deepest point of the counter.
\item a above in the upright styles: the centre of gravity (the rule), and halfway to the peak. In the italics, where a has another shape, the centre of gravity and the stroke axes.
\item æ below: the shared stroke (the rule), and the middle of the ink.
\end{itemize}
\medskip
\textbf{What decides then?} The rule that also fits the letter's relatives, where the rules differ. æ below has the shared stroke because œ and Æ need it: there the middle of the ink is off.\par\medskip
\textbf{Where only one rule fits}, the rule carries the whole weight: A ʌ below and U above (stroke axes), n u above (between the stems), ɑ ɒ (centre of gravity), œ ɶ (shared stroke), j ȷ ɟ ʄ below and f above (counter apex).
'''


INTRO = INTRO.replace("@ABOVE@", MARK_NAMES[ABOVE]).replace("@BELOW@", MARK_NAMES[BELOW])


HEIGHTS = r"""
\newpage\section*{7. ``Only the height is by hand''}
For four italic letters the X is what a rule already gives, and only the Y is a number typed in. A script can set all four, and nothing moves:\par\medskip
\begin{tabular}{@{}llll@{}}\toprule
& Y now & why & as a rule\\\midrule
Ʒ below & $-$319 & the candidate has $-$296, where five marks touch the tail & the descender line, $-$319, as the other three styles have\\
ɖ above & 899 & italic ɖ is 9 taller than d & d's height (890) plus the difference between the two tops\\
ʔ above & 867 & the top is 27 above the capital height & capital line (850) plus the excess over an ordinary overshoot (27 $-$ 10)\\
ʕ above & 878 & the top is 38 above the capital height & the same (38 $-$ 10)\\\bottomrule
\end{tabular}\par
"""


def write_sheet():
    print("tested on the other fonts:", len(TESTED), misses("apex", "A", ABOVE, ROMAN))
    body = [_head((r"\Check", NAME)).replace("run_cap_anchors_sheet", "run_anchor_rules_sheet").replace(
        r"\begin{document}", "\\usepackage{longtable}\n\\begin{document}\\raggedright", 1), INTRO,
        PARTS, "{\\small " + _lower_parts() + "}\n",
        "\\newpage\\section*{2. Proposals}\nMoves over 10 are bold. Where the rule misses by less than the middle of the letter does, the other fonts support it.\\par\\medskip\n{\\small " + _overview() + "}\n"]
    for i, (name, what, why, limits, figures, samples) in enumerate(NEW):
        body.append("\\newpage\n" + _card("abcdefgh"[i], name, what, why, limits, [], figures) + "\n")
        for cls, letters in samples:
            for char in letters:
                rule, styles = next((rule, styles) for c, k, rule, styles in PROPOSED_LIST if (c, k) == (char, cls))
                body.append(_comparison(char, cls, rule, styles) + "\n")
    body += [KEEP, CHECKED, "{\\small " + _approved() + "}\n", VERDICT]
    body.append("\\newpage\\section*{5. The rules in the patch}\n")
    for i, (name, what, why, limits, rows, figures) in enumerate(catalogue(), 1):
        if i > 1:
            body.append("\\newpage\n")
        body.append(_card(i, name, what, why, limits, rows, figures) + "\n")
    body.append(AGREE)
    body.append(HEIGHTS)
    body.append("\n\\end{document}\n")
    TEX_PATH.write_text("".join(body), encoding="utf-8")
    print(f"wrote {TEX_PATH.name}")
