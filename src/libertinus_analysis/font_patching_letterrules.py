# font_patching_letterrules.py
"""
Letter rules, stage 7b2 of the patching pipeline (after the stem-axis rule, before the rounded letter rule and
the derived letters). Since 2026-12-31: they set the above and below anchors that were curated one by one for a
reason that can be computed. The curated values are reproduced within 6 units (most within 2).

A rule gives X, across the slant and carried at the style's declared slant to the anchor's height, less K:

    counter apex   the lowest point of a hook's upper edge (below: j ȷ ɟ ʄ ʝ ƒ, f ſ in the italics), the highest point
                   of the underside of an arch (above: f ƒ): the bottom, or top, of the cup that the hook forms
    stem           the axis of the letter's stem, as in stage 7b, where the stem stands at the side and is what the mark
                   belongs to: below ɼ ʃ ɿ, above L ʟ ɹ ɺ ɻ
    middle stem    the same, of the stem nearest the middle: ɰ
    stems          halfway between the two outer stems at half the letter's height (stem_middle, stage 7c): ŋ Ŋ, semibold italic
                   N below and ʉ
    foot           the middle of what stands on the baseline (y 6 to 30): P below, ʎ
    stroke axes    the line halfway between the axes of a letter's two strokes, followed to its top or foot: A ʌ below, H U above
    apex           the middle of the one stroke at the top, down to where it splits into two: A above
    upper part     the rule "ink" on the letter's upper part alone: from the top down to the first extreme of the outline on
                   each side, whichever is lower. TABLE says which letters have such a part: æ z above
    from ʒ         ʒ's anchor, moved by the fit of ʒ inside the letter (fit_base): ɮ below
    ink            the middle of the ink's box: the superscript letters, Ʋ Ʊ, ʍ below, W above, ȴ ɭ below (with curl or tail)
    shared stroke  the middle of the stroke that the two letters of a digraph share: Æ below, Œ œ ɶ, æ below
    outer feet     halfway between the outermost strokes at the baseline: W below; V's one vertex
    vertex         the middle of the leftmost stroke at the baseline, where the arms meet: italic y below (not the tail)
    lower bowl     the middle of the lower bowl, without the stem: β below
    as c           as far from the middle of the ink as the halfway rule (stage 7c) puts c's: ʗ above
    peak, open to the left   C's peak rule (stage 7c) mirrored, O set against the right edge: Ɔ
    halfway with O ə's halfway rule (stage 7c) with O in o's place: Ə above
    advance        the middle of the advance width: the no-break space

and a Y: a reference line of the style (ANCHOR_Y_REF_OPT), "metric" (the metric candidate's own Y: ʝ ƒ, whose
hooks end above the descender line), "tail" (the letter's fixed Y in tail_y, data/derived_letters.py, else the
metric candidate's) or "superscript" (superscript_y).

Unlike stages 7b and 7c, which move the X of an anchor that is there, this stage sets both coordinates and makes the
anchor if there is none. A letter in RULES must not be curated for the same class and style (patch_data_check.py), and
stage 8 leaves its anchor alone, as it does a curated one (rule_classes).

A rule holds in the styles listed: where a style is missing, the letter's anchor there comes from another stage and has not
been compared with the rule yet (TODO.md, "Check the curated anchors").
"""

from statistics import median

from fontTools.pens.boundsPen import BoundsPen

from data.derived_letters import tail_y

from .font_patching_inherit import (
    ensure_base_record_for_glyph,
    find_mark_to_base_subtables,
    fit_base,
    get_anchor_from_baserec,
    get_base_record_for_glyph,
    glyph_segments,
    intervals,
    set_anchor_in_baserec,
)
from .font_patching_roundedletters import CAP_O, _frame, _path, halfway, peak, stem_middle
from .font_patching_stemaxis import stem_axis_x
from .fontmetrics_helpers import ANCHOR_Y_REF_OPT, SHIFT_K, SLOPE, get_anchor_candidate

R, I, B, BI = "regular", "italic", "semibold", "semibold_italic"
ALL, ITALICS = (R, I, B, BI), (I, BI)

ABOVE, BELOW = 0, 2
CLASS_NAMES = {ABOVE: "above", BELOW: "below"}

# (letters, class, X rule, Y, styles)
TABLE = [
    ("jȷɟʄ", BELOW, "counter apex", "desc", ALL),
    ("fſ", BELOW, "counter apex", "desc", ITALICS),    # upright f stands on one foot (stage 7b)
    ("ʝƒ", BELOW, "counter apex", "metric", ALL),
    ("fƒ", ABOVE, "counter apex", "asc", ALL),

    ("ɼʃ\ue27f", BELOW, "stem", "desc", ALL),          # U+E27F: ɿ with descender
    ("ɰ", BELOW, "middle stem", "base", ALL),
    ("L", ABOVE, "stem", "cap", (I, B, BI)),
    ("ʟɹ", ABOVE, "stem", "xh", ALL),
    ("ɻ", ABOVE, "stem", "xh", (R, I)),
    ("ɺ", ABOVE, "stem", "asc", ALL),

    ("Ŋ", ABOVE, "stems", "cap", ALL),
    ("ŋ", ABOVE, "stems", "xh", ALL),
    ("Ŋŋ", BELOW, "stems", "desc", ALL),
    ("N", BELOW, "stems", "base", (BI,)),
    ("ʉ", ABOVE, "stems", "xh", (BI,)),
    ("ʉ", BELOW, "stems", "base", (BI,)),

    # Approved 2026-12-31 (tex/curated_check_test_sheet.pdf)
    ("Ʋ", ABOVE, "ink", "cap", ALL),
    ("Ʋʍ", BELOW, "ink", "base", ALL),
    ("Ɔ", ABOVE, "peak, open to the left", "cap", ALL),
    ("Ɔ", BELOW, "peak, open to the left", "base", ALL),
    ("Ə", ABOVE, "halfway with O", "cap", ALL),

    # Approved 2027-01-01 (tex/curated_part2_test_sheet.pdf)
    ("ȴɭ", BELOW, "ink", "tail", ALL),
    ("ʗ", ABOVE, "as c", "xh", ALL),
    ("β", BELOW, "lower bowl", "base", ALL),
    ("Œ", ABOVE, "shared stroke", "cap", ALL),
    ("œɶ", ABOVE, "shared stroke", "xh", ALL),
    ("ÆŒæœɶ", BELOW, "shared stroke", "base", ALL),
    ("VW", BELOW, "outer feet", "base", ALL),
    ("y", BELOW, "vertex", "desc", ITALICS),
    ("W", ABOVE, "ink", "cap", ALL),

    # Approved 2027-01-01 (tex/curated_part3_test_sheet.pdf)
    # (until later that day by the top quarter of the height, an arbitrary cut; tex/anchor_rules_sheet.pdf)
    ("A", ABOVE, "apex", "cap", ALL),
    ("æz", ABOVE, "upper part", "xh", ALL),
    ("Aʌ", BELOW, "stroke axes", "base", ALL),
    ("HU", ABOVE, "stroke axes", "cap", ALL),
    ("Ʊ", ABOVE, "ink", "cap", ALL),
    ("Ʊ", BELOW, "ink", "base", ALL),
    ("ɮ", BELOW, "from ʒ", "desc", ALL),

    ("P", BELOW, "foot", "base", ALL),
    ("ʎ", ABOVE, "foot", "asc", ALL),
    ("ʎ", BELOW, "foot", "base", (BI,)),

    ("ʰʱʲʳʴʵʶʷʸˠˡˤᵇᵏᵐᵖᵗᵚᵜᵝᵞᵟ", ABOVE, "ink", "superscript", (R,)),

    ("\u00a0", ABOVE, "advance", "xh", ALL),
    ("\u00a0", BELOW, "advance", "base", ALL),
]

RULES = {}      # {(codepoint, class, style): (X rule, Y)}
for _letters, _cls, _rule, _y, _styles in TABLE:
    for _char in _letters:
        for _style in _styles:
            if (ord(_char), _cls, _style) in RULES:
                raise ValueError(f"{_char} {CLASS_NAMES[_cls]} is twice in TABLE for {_style}")
            RULES[(ord(_char), _cls, _style)] = (_rule, _y)

# Superscripts: the clearance above the letter's top, and one height for the letters without an ascender,
# whose tops differ by a few units (ʴ 630, ʳ 637, ʶ 638).
SUPERSCRIPT_CLEARANCE = 175
SUPERSCRIPT_X_BAND, SUPERSCRIPT_X_Y = (625, 640), 805

APEX_REACH = 6    # units: how far on each side the edge must rise from a counter apex


def rule_classes(font_key, cp):
    """The anchor classes that this stage sets for the codepoint in the style."""
    return {cls for cls in CLASS_NAMES if (cp, cls, font_key) in RULES}


def _bounds(glyphset, glyph_name):
    pen = BoundsPen(glyphset)
    glyphset[glyph_name].draw(pen)
    return pen.bounds


def _upright_box(segs, slope, y0, y1):
    """(left, right) of the ink between the two heights, across the slant."""
    spans = [s for y in range(int(y0), int(y1) + 1) for s in intervals(segs, slope, y + 0.5)]
    return min(a for a, _ in spans), max(b for _, b in spans)


def counter_apex(glyphset, glyph_name, anchor_class):
    """
    (x, y) of the counter apex. Below: the lowest place where the upper edge of the letter's lowest ink rises on both
    sides. Above: the highest place where the lower edge of its topmost ink falls on both sides. None if there is no such place.
    """
    segs = glyph_segments(glyphset, glyph_name)
    xmin, _, xmax, _ = _bounds(glyphset, glyph_name)
    sign = 1 if anchor_class == BELOW else -1
    edge = []       # (x, height of the edge), downward for the above anchor
    for step in range(int(xmin), int(xmax) + 1):
        x = step + 0.37     # never on a vertex
        ys = sorted(y0 + (x - x0) * (y1 - y0) / (x1 - x0) for (x0, y0), (x1, y1) in segs if (x0 - x) * (x1 - x) < 0)
        if len(ys) >= 2:
            edge.append((x, ys[1] if anchor_class == BELOW else -ys[-2]))
    best = None
    for i in range(APEX_REACH, len(edge) - APEX_REACH):
        h = edge[i][1]
        around = edge[i - APEX_REACH:i + APEX_REACH + 1]
        if h <= min(v for _, v in around) and min(around[0][1], around[-1][1]) > h + 0.05 and (best is None or h < best[1]):
            best = edge[i]
    if best is None:
        return None
    flat = [x for x, h in edge if abs(h - best[1]) < 0.05 and abs(x - best[0]) < 30]
    return sum(flat) / len(flat), sign * best[1]


def _with_o(ttfont, font_key, glyph_name, anchor_class, rule):
    """The de-slanted X of the two rules that set O against the letter's right edge (its bowl side)."""
    glyphset, matrix = ttfont.getGlyphSet(), _frame(ttfont, font_key)[2]
    o, box = (_path(glyphset, g, matrix).bounds for g in (ttfont.getBestCmap()[CAP_O], glyph_name))
    o_middle = box[2] - (o[2] - o[0]) / 2
    other = (box[0] + box[2]) / 2 if rule == "halfway with O" else peak(ttfont, font_key, glyph_name, anchor_class)
    return (o_middle + other) / 2


def shared_stroke(segs, slope, low, high):
    """The second stroke from the left, where a height crosses three or more: the median over 15 to 85 % of the
    letter's height. None if there is no such height."""
    found = []
    for percent in range(15, 86):
        strokes = intervals(segs, slope, low + (high - low) * percent / 100 + 0.3)
        if len(strokes) >= 3:
            found.append(sum(strokes[1]) / 2)
    return median(found) if found else None


def lower_bowl(segs, slope):
    """β: the middle from the stem's right edge to the letter's, between the baseline and 120. None if there is no bowl."""
    rows = [row for row in (intervals(segs, slope, y + 0.5) for y in range(120)) if len(row) >= 2]
    return (median(row[0][1] for row in rows) + max(row[-1][1] for row in rows)) / 2 if rows else None


def stroke_axes(segs, slope, low, high, at_top, over_bowl=False):
    """The line halfway between the axes of a letter's two strokes, followed to its top or foot. Fitted where a height
    crosses exactly two strokes, off the ends (serifs, apex); over_bowl: only above the bowl that joins them (U)."""
    first, last = (45, 90) if over_bowl else (12, 88)
    rows = []
    for percent in range(first, last):
        y = low + (high - low) * percent / 100 + 0.3
        strokes = intervals(segs, slope, y)
        if len(strokes) == 2 and max(b - a for a, b in strokes) < 0.45 * (high - low):
            rows.append((y, (sum(strokes[0]) + sum(strokes[1])) / 4))
    if len(rows) < 10:
        return None
    middle_y, middle_x = (sum(v) / len(rows) for v in zip(*rows))
    lean = sum((y - middle_y) * (x - middle_x) for y, x in rows) / sum((y - middle_y) ** 2 for y, _ in rows)
    return middle_x + lean * ((high if at_top else low) - middle_y)


def first_split(segs, slope, low, high):
    """The height where the one stroke at the top of the letter becomes two. None if it never does."""
    return next((y + 1 for y in range(int(high) - 7, int(low), -1) if len(intervals(segs, slope, y + 0.5)) > 1), None)


TURNED = 2     # units: a side has turned back when it is this much further in than its outermost point


def first_extremes(segs, slope, low, high):
    """
    (left, right, bottom) of the upper part of a letter: going down from the top, the first extreme of the outline on
    each side, across the slant, and the height of the lower of the two. None if a side does not turn back.
    """
    found = []
    for sign in (-1, 1):
        best = at = None
        for row in range(int(high) - 1, int(low), -1):
            y = row + 0.501       # not exactly on a node, where intervals() misses a stroke
            strokes = intervals(segs, slope, y)
            if not strokes:
                continue
            x = sign * (strokes[0][0] if sign < 0 else strokes[-1][1])
            if best is None or x > best:
                best, at = x, y
            elif x < best - TURNED:
                found.append((sign * best, at))
                break
        else:
            return None
    (left, y_left), (right, y_right) = found
    return left, right, min(y_left, y_right)


def _ink_middle(glyphset, glyph_name, slope):
    """The middle of the ink's box, across the slant."""
    _, ymin, _, ymax = _bounds(glyphset, glyph_name)
    return sum(_upright_box(glyph_segments(glyphset, glyph_name), slope, ymin, ymax - 1)) / 2


def _outline_x(ttfont, font_key, glyph_name, rule, anchor_class):
    """The X, sheared to the baseline, of the rules that read strokes or the ink's middle. None if not found."""
    glyphset, slope = ttfont.getGlyphSet(), SLOPE[font_key]
    segs = glyph_segments(glyphset, glyph_name)
    if rule == "ink":
        return _ink_middle(glyphset, glyph_name, slope)
    if rule == "foot":
        return sum(_upright_box(segs, slope, 6, 30)) / 2
    if rule == "shared stroke":
        _, ymin, _, ymax = _bounds(glyphset, glyph_name)
        return shared_stroke(segs, slope, ymin, ymax)
    if rule == "stroke axes":
        _, ymin, _, ymax = _bounds(glyphset, glyph_name)
        return stroke_axes(segs, slope, ymin, ymax, anchor_class == ABOVE, glyph_name == ttfont.getBestCmap()[ord("U")])
    if rule == "upper part":
        _, ymin, _, ymax = _bounds(glyphset, glyph_name)
        part = first_extremes(segs, slope, ymin, ymax)
        return part and (part[0] + part[1]) / 2
    if rule == "apex":
        _, ymin, _, ymax = _bounds(glyphset, glyph_name)
        end = first_split(segs, slope, ymin, ymax)
        return end and sum(_upright_box(segs, slope, end, ymax - 1)) / 2
    if rule == "outer feet":
        strokes = intervals(segs, slope, 10.5)
        return (sum(strokes[0]) + sum(strokes[-1])) / 4 if strokes else None
    if rule == "vertex":
        strokes = intervals(segs, slope, 0.5)
        return sum(strokes[0]) / 2 if strokes else None
    if rule == "lower bowl":
        return lower_bowl(segs, slope)
    if rule == "as c":      # c's own anchor is set later, in stage 7c
        c = ttfont.getBestCmap()[ord("c")]
        c_target = halfway(ttfont, font_key, c) - _frame(ttfont, font_key)[1] * slope
        return _ink_middle(glyphset, glyph_name, slope) + c_target - _ink_middle(glyphset, c, slope)
    raise ValueError(f"unknown letter rule: {rule}")


def superscript_y(top):
    """The above anchor's Y for a superscript letter with its top at this height."""
    lo, hi = SUPERSCRIPT_X_BAND
    return SUPERSCRIPT_X_Y if lo <= top <= hi else round(top + SUPERSCRIPT_CLEARANCE)


def rule_anchor(ttfont, font_key, cp, anchor_class, lookup_index):
    """The (x, y) that the letter's rule gives. Raises ValueError if the outline has no such feature."""
    rule, y = RULES[(cp, anchor_class, font_key)]
    glyphset, glyph_name = ttfont.getGlyphSet(), ttfont.getBestCmap()[cp]
    slope = SLOPE[font_key]
    k = SHIFT_K.get(font_key, {}).get(str(anchor_class), 0)

    if y == "superscript":
        y = superscript_y(_bounds(glyphset, glyph_name)[3])
    elif y == "tail" and font_key in tail_y.get(cp, {}):
        y = tail_y[cp][font_key]
    elif y in ("metric", "tail"):
        entry = {"bbox": list(_bounds(glyphset, glyph_name)), "width": ttfont["hmtx"][glyph_name][0]}
        y = round(get_anchor_candidate(font_key, {"codepoint": {cp: entry}}, cp, str(anchor_class))[1])
    else:
        y = ANCHOR_Y_REF_OPT[font_key][y]

    if rule == "counter apex":
        apex = counter_apex(glyphset, glyph_name, anchor_class)
        x = apex and apex[0] + (y - apex[1]) * slope - k
    elif rule in ("stem", "middle stem"):
        x = stem_axis_x(ttfont, font_key, glyph_name, anchor_class, y, central=rule == "middle stem")
    elif rule in ("stems", "halfway with O", "peak, open to the left"):
        upright = stem_middle(ttfont, font_key, glyph_name) if rule == "stems" else _with_o(ttfont, font_key, glyph_name, anchor_class, rule)
        x = upright + (y - _frame(ttfont, font_key)[1]) * slope - k
    elif rule == "from ʒ":
        base = ttfont.getBestCmap()[ord("ʒ")]
        xy = get_anchor_from_baserec(get_base_record_for_glyph(find_mark_to_base_subtables(ttfont, lookup_index)[0], base)[0], anchor_class)
        x = xy[0] + fit_base(ttfont, font_key, glyph_name, base, anchor_class, xy)[0] + (y - xy[1]) * slope
    elif rule == "advance":
        x = ttfont["hmtx"][glyph_name][0] / 2 + y * slope - k
    else:
        x = _outline_x(ttfont, font_key, glyph_name, rule, anchor_class)
        x = x and x + y * slope - k
    if x is None:
        raise ValueError(f"{font_key} {glyph_name}: no {rule} found")
    return round(x), y


def patch_letter_rules(ttfont, font_key, lookup_index, touched=None):
    """Set the anchors of RULES for the style. touched (a set) receives the (glyph name, class) of each.
    Returns the report lines."""
    sub = find_mark_to_base_subtables(ttfont, lookup_index)[0]
    cmap = ttfont.getBestCmap()
    report = []
    for cp, anchor_class, style in RULES:
        if style != font_key:
            continue
        name = f"U+{cp:04X} {CLASS_NAMES[anchor_class]}"
        if cp not in cmap:
            report.append(f"{name}: not in the font; SKIPPED")
            continue
        x, y = rule_anchor(ttfont, font_key, cp, anchor_class, lookup_index)
        record, _ = ensure_base_record_for_glyph(sub, cmap[cp])
        was = get_anchor_from_baserec(record, anchor_class)
        set_anchor_in_baserec(record, anchor_class, x, y)
        if touched is not None:
            touched.add((cmap[cp], anchor_class))
        report.append(f"{name} {cmap[cp]}: ({x}, {y}), {RULES[(cp, anchor_class, style)][0]}; was {was}")
    return report
