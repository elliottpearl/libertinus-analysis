# font_patching_roundedletters.py
"""
The rounded letter rule, stage 7c of the patching pipeline (after the stem-axis rule, before the derived
letters, which inherit from these letters). Approved 2026-12-17 (tex/rounded_letter_rule_test_sheet.pdf).

One rule for the letters drawn from o's bowl, with a method for each kind. Positions are taken across the
slant: the letter is sheared upright about half the x-height by the style's declared slant (SLOPE), and the
anchor is carried back at the slant to its own height. Y is not touched.

    closed  (o, b d p q, ɑ ꭤ ɒ; a above, in the romans also below, s below): the ink centroid of the letter cut to o's band (o's bbox, bottom to top,
            overshoots included);
    open    (c e ɔ ə ǝ ɘ): the halfway rule, halfway between o's middle (a copy of o set against the letter's
            bowl side, edge to edge; the bowl side is the side where o covers more of the letter's ink) and
            the letter's bbox middle.

n and u above (since 2026-12-30), no round letters but set in the same pass: halfway between the middles of the two stems, at
half the letter's height, so that the serifs do not count. v and y the same, in the roman styles only.

No lean: above and below alike. The target is where a symmetric mark's ink lands (the middle of its de-slanted
ink bounds), measured with the circumflex U+0302 above and the macron below U+0331 below, so the anchor
moves by (target - where that mark lands now); this holds in every style whatever the shift K.

Classes: the bowl's side (o, ɑ ꭤ ɒ and the open letters above and below; b d below; p q above). b and d above
take the same X as below, carried at the slant, as the counter axis did (decided 2026-12-17; the comparison
fonts follow no convention above b d). p q below keep their own decisions (p the metric candidate, q the
stem's axis).

In italic, where stage 8 cannot fit b or d inside the letters built on them (drawn apart), ƀ ƃ ƌ ɖ take their
own ink centroid, measured as for b and d (ƃ ƌ below only: above they keep stage 6's candidate, which takes in
the top bar), and ȡ takes d's X moved by the shift between the two stems' midlines above o's band (its curl, in
o's band, would pull its own ink centroid 40-70 right). These run after stage 8 (derived=True), so that the X
is carried at the slant to the Y stage 8 gives them (ɖ's and ȡ's tail rule below).

The round capitals O C G Q take the peak rule (approved 2026-12-17, tex/round_capitals_test_sheet.pdf), in the
same pass: halfway between O's middle (O's bbox middle; in C and G, a copy of O set against the letter's left
edge) and the letter's peak, the mean x of its on-curve points within 2 units of its highest point (above) or its
lowest point (below), all across the slant. Q takes O's position relative to O's middle (its lowest point is the
tail). U takes the rule below (approved 2026-12-26, tex/accent_shift_test_sheet.pdf), with its own bbox middle for O's. The probe above is the circumflex's .cap form, which the capitals take.

The rule overrules the designer's anchors, stage 6's and the curated ones (stage 7) in X; each curated X it
changes is reported. Letters missing from the font or without the anchor are reported and left.
"""

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.pens.transformPen import TransformPen
from pathops import Path as SkPath, PathOp, op, simplify

from .fontmetrics_helpers import SLOPE
from .font_patching_anchors import load_human_anchors
from .font_patching_inherit import (
    find_mark_to_base_subtables,
    get_anchor_from_baserec,
    get_base_record_for_glyph,
    set_anchor_in_baserec,
)

O = 0x006F
CLOSED = {
    0x006F: (0, 2),  # o
    0x0062: (0, 2),  # b: below by the bowl; above the same X
    0x0064: (0, 2),  # d: below by the bowl; above the same X
    0x0070: (0,),    # p
    0x0071: (0,),    # q
    0x0251: (0, 2),  # ɑ
    0xAB64: (0, 2),  # ꭤ
    0x0252: (0, 2),  # ɒ
    0x0073: (2,),    # s: no bowl of o's, but its ink centroid (approved 2026-12-30, tex/s_t_below_test_sheet.pdf)
}
# In the italic styles a has one storey, a bowl and a stem like ɑ (approved 2026-12-29, tex/italic_a_test_sheet.pdf).
ITALIC_CLOSED = {
    0x0061: (0,),    # a
}
# The same in the roman styles, where a has two storeys (above approved 2026-12-30, tex/a_u_above_test_sheet.pdf;
# below 2027-01-01, tex/curated_part3_test_sheet.pdf; italic a below keeps the metric candidate).
ROMAN_CLOSED = {
    0x0061: (0, 2),  # a
}
# The middle between the two stems, at half the letter's height (approved 2026-12-30, tex/a_u_above_test_sheet.pdf;
# n tex/n_above_test_sheet.pdf).
STEM_MIDDLE = {
    0x006E: (0,),    # n
    0x0075: (0,),    # u
}
# The same in the roman styles only: letters with two slanted arms, whose left one is curved in the italics
# (approved 2026-12-30, tex/accent_final_test_sheet.pdf).
ROMAN_ARMS = {
    0x0076: (0,),    # v
    0x0079: (0,),    # y
}
OPEN = {
    0x0063: (0, 2),  # c
    0x0065: (0, 2),  # e
    0x0254: (0, 2),  # ɔ
    0x0259: (0, 2),  # ə
    0x01DD: (0, 2),  # ǝ
    0x0258: (0, 2),  # ɘ
}
# Italic letters built on b and d that stage 8 cannot fit: their own ink centroid ...
ITALIC_OWN = {
    0x0180: (0, 2),  # ƀ
    0x0183: (2,),    # ƃ: above keeps stage 6's candidate (the top bar)
    0x018C: (2,),    # ƌ: above keeps stage 6's candidate (the top bar)
    0x0256: (0, 2),  # ɖ
}
# ... or their base letter's, moved by the shift between the stems' midlines.
ITALIC_STEM = {
    0x0221: (0x0064, (0, 2)),  # ȡ < d: its curl lies in o's band
}
# The round capitals: the peak rule; Q takes O's.
CAPITALS = {
    0x004F: (0, 2),  # O
    0x0043: (0, 2),  # C
    0x0047: (0, 2),  # G
    0x0055: (2,),    # U: its bowl; above it is on the letter's axis (designer and curated)
}
OWN_MIDDLE = (0x0055,)  # not drawn from O: the letter's own bbox middle stands for O's
CAP_O = 0x004F
Q = 0x0051
ITALIC_STYLES = ("italic", "semibold_italic")
PROBE = {0: 0x0302, 2: 0x0331}
CLASS_NAMES = {0: "above", 2: "below"}


def _frame(ttfont, font_key):
    t = SLOPE[font_key]
    ym = ttfont["OS/2"].sxHeight / 2
    return t, ym, (1, 0, -t, 1, t * ym, 0)


def _path(glyphset, glyph_name, matrix):
    p = SkPath()
    glyphset[glyph_name].draw(TransformPen(p.getPen(glyphSet=glyphset), matrix))
    return p


def _rect(x0, x1, y0, y1):
    r = SkPath()
    pen = r.getPen()
    pen.moveTo((x0, y0)); pen.lineTo((x1, y0)); pen.lineTo((x1, y1)); pen.lineTo((x0, y1)); pen.closePath()
    return r


def _area(p):
    sp = StatisticsPen()
    p.draw(sp)
    return abs(sp.area)


def ink_centroid(ttfont, font_key, glyph_name):
    """De-slanted x of the centroid of the glyph's ink cut to o's band."""
    gs = ttfont.getGlyphSet()
    _, _, D = _frame(ttfont, font_key)
    ob = _path(gs, ttfont.getBestCmap()[O], D).bounds
    band = simplify(op(_path(gs, glyph_name, D), _rect(-9999, 9999, ob[1], ob[3]), PathOp.INTERSECTION))
    sp = StatisticsPen()
    band.draw(sp)
    return sp.meanX


def halfway(ttfont, font_key, glyph_name):
    """De-slanted x halfway between o's middle (o set against the bowl side) and the glyph's bbox middle."""
    gs = ttfont.getGlyphSet()
    _, _, D = _frame(ttfont, font_key)
    o = _path(gs, ttfont.getBestCmap()[O], D)
    ob = o.bounds
    p = _path(gs, glyph_name, D)
    b = p.bounds
    cover = {}
    for side, dx in (("left", b[0] - ob[0]), ("right", b[2] - ob[2])):
        moved = SkPath()
        o.draw(TransformPen(moved.getPen(), (1, 0, 0, 1, dx, 0)))
        cover[side] = _area(op(p, moved, PathOp.INTERSECTION))
    oh = (ob[2] - ob[0]) / 2
    xo = b[0] + oh if cover["left"] >= cover["right"] else b[2] - oh
    return (xo + (b[0] + b[2]) / 2) / 2


def stem_middle(ttfont, font_key, glyph_name):
    """De-slanted x halfway between the middles of the glyph's outer stems, at half its height (without a descender)."""
    p = _path(ttfont.getGlyphSet(), glyph_name, _frame(ttfont, font_key)[2])
    y = (max(p.bounds[1], -20) + p.bounds[3]) / 2
    boxes = sorted(c.bounds for c in op(p, _rect(-9999, 9999, y, y + 1), PathOp.INTERSECTION).contours)
    if len(boxes) < 2:
        raise ValueError(f"{font_key} {glyph_name}: no two stems at y {y:.0f}")
    return (boxes[0][0] + boxes[0][2] + boxes[-1][0] + boxes[-1][2]) / 4


def _o_middle(ttfont, font_key, glyph_name):
    """De-slanted x of O's middle in the glyph: a copy of O set against its left edge."""
    gs = ttfont.getGlyphSet()
    _, _, D = _frame(ttfont, font_key)
    ob = _path(gs, ttfont.getBestCmap()[CAP_O], D).bounds
    return _path(gs, glyph_name, D).bounds[0] + (ob[2] - ob[0]) / 2


def peak(ttfont, font_key, glyph_name, anchor_class):
    """De-slanted x of the glyph's peak: the mean x of its on-curve points within 2 units of its highest point
    (above, class 0) or its lowest (below)."""
    _, _, D = _frame(ttfont, font_key)
    rec = RecordingPen()
    ttfont.getGlyphSet()[glyph_name].draw(TransformPen(rec, D))
    pts = [args[-1] for op_, args in rec.value if args]
    if anchor_class == 0:
        top = max(y for _, y in pts)
        near = [x for x, y in pts if y >= top - 2]
    else:
        bot = min(y for _, y in pts)
        near = [x for x, y in pts if y <= bot + 2]
    return sum(near) / len(near)


def peak_rule(ttfont, font_key, glyph_name, anchor_class):
    """De-slanted target x of the peak rule: halfway between O's middle (OWN_MIDDLE: the letter's) and the peak."""
    if glyph_name in {ttfont.getBestCmap().get(cp) for cp in OWN_MIDDLE}:
        left, _, right, _ = _path(ttfont.getGlyphSet(), glyph_name, _frame(ttfont, font_key)[2]).bounds
        middle = (left + right) / 2
    else:
        middle = _o_middle(ttfont, font_key, glyph_name)
    return (middle + peak(ttfont, font_key, glyph_name, anchor_class)) / 2


def _mark_anchor(sub, mark_glyph):
    """(class, (x, y)) of mark_glyph in the subtable, or None."""
    if mark_glyph not in sub.MarkCoverage.glyphs:
        return None
    rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(mark_glyph)]
    return rec.Class, (rec.MarkAnchor.XCoordinate, rec.MarkAnchor.YCoordinate)


def landing(ttfont, font_key, sub, xy, anchor_class, cap=False):
    """De-slanted x of the middle of the probe mark's ink when attached at base anchor xy; None if no probe.
    With cap, above, the probe's .cap form where the lookup has it."""
    cmap = ttfont.getBestCmap()
    mark = cmap.get(PROBE[anchor_class])
    if cap and anchor_class == 0 and mark:
        for name in (mark + ".cap", "circumflex.cap"):
            if _mark_anchor(sub, name) is not None:
                mark = name
                break
    found = _mark_anchor(sub, mark) if mark else None
    if found is None or found[0] != anchor_class:
        return None
    _, (mx, my) = found
    t, ym, D = _frame(ttfont, font_key)
    m = (1, 0, 0, 1, xy[0] - mx, xy[1] - my)
    p = SkPath()
    ttfont.getGlyphSet()[mark].draw(TransformPen(TransformPen(p.getPen(), D), m))
    b = p.bounds
    return (b[0] + b[2]) / 2


def ascender_stem(ttfont, font_key, glyph_name):
    """De-slanted x of the middle of the glyph's single ink interval between o's top + 40 and the glyph's
    top - 60 (median over the heights where there is exactly one), or None."""
    gs = ttfont.getGlyphSet()
    _, _, D = _frame(ttfont, font_key)
    ob = _path(gs, ttfont.getBestCmap()[O], D).bounds
    p = _path(gs, glyph_name, D)
    mids = []
    for y in range(int(ob[3]) + 40, int(p.bounds[3]) - 60, 10):
        cs = list(op(p, _rect(-9999, 9999, y, y + 1), PathOp.INTERSECTION).contours)
        if len(cs) == 1:
            b = cs[0].bounds
            mids.append((b[0] + b[2]) / 2)
    if len(mids) < 5:
        return None
    mids.sort()
    return mids[len(mids) // 2]


def rule_targets(ttfont, font_key, derived=False):
    """{codepoint: (target, method, classes)}: the de-slanted target X of every letter the rule sets (for the
    capitals a dict per class); with
    derived, only the italic letters built on b and d (run after stage 8)."""
    cmap = ttfont.getBestCmap()
    out = {}
    if not derived:
        closed = CLOSED | (ITALIC_CLOSED if font_key in ITALIC_STYLES else ROMAN_CLOSED)
        for cps, method, fn in ((closed, "ink centroid", ink_centroid), (OPEN, "halfway rule", halfway),
                                (STEM_MIDDLE | ({} if font_key in ITALIC_STYLES else ROMAN_ARMS), "middle between the stems", stem_middle)):
            for cp, classes in cps.items():
                if cp in cmap:
                    out[cp] = (fn(ttfont, font_key, cmap[cp]), method, classes)
        for cp, classes in CAPITALS.items():
            if cp in cmap:
                out[cp] = ({c: peak_rule(ttfont, font_key, cmap[cp], c) for c in classes}, "peak rule", classes)
        if Q in cmap and CAP_O in out:
            q_mid, o_mid = _o_middle(ttfont, font_key, cmap[Q]), _o_middle(ttfont, font_key, cmap[CAP_O])
            out[Q] = ({c: out[CAP_O][0][c] - o_mid + q_mid for c in (0, 2)}, "peak rule, O's", (0, 2))
    elif font_key == "italic":
        for cp, classes in ITALIC_OWN.items():
            if cp in cmap:
                out[cp] = (ink_centroid(ttfont, font_key, cmap[cp]), "own ink centroid", classes)
        for cp, (base_cp, classes) in ITALIC_STEM.items():
            if cp in cmap and base_cp in cmap:
                s_cp, s_base = ascender_stem(ttfont, font_key, cmap[cp]), ascender_stem(ttfont, font_key, cmap[base_cp])
                if s_cp is not None and s_base is not None:
                    out[cp] = (ink_centroid(ttfont, font_key, cmap[base_cp]) + s_cp - s_base,
                               f"U+{base_cp:04X}'s ink centroid, moved with the stem ({s_cp - s_base:+.0f})", classes)
    return out


def patch_rounded_letters(ttfont, font_key, lookup_index, touched=None, derived=False):
    """Move the X of the rounded letters' above/below anchors to the rounded letter rule (with derived, the
    italic letters built on b and d, after stage 8). touched (a set) receives the (glyph, class) of every
    anchor the rule sets, changed or not."""
    report = []
    subtables = find_mark_to_base_subtables(ttfont, lookup_index)
    if not subtables:
        return [f"No MarkToBase (LookupType 4) subtables found in lookup {lookup_index}; SKIPPED"]
    sub = subtables[0]
    cmap = ttfont.getBestCmap()
    human = load_human_anchors(font_key)
    for cp, (target, method, classes) in rule_targets(ttfont, font_key, derived).items():
        glyph_name = cmap[cp]
        baserec, _ = get_base_record_for_glyph(sub, glyph_name)
        for anchor_class in classes:
            name = f"U+{cp:04X} {glyph_name} {CLASS_NAMES[anchor_class]}"
            xy = get_anchor_from_baserec(baserec, anchor_class) if baserec is not None else None
            if xy is None:
                report.append(f"{name}: no anchor; SKIPPED")
                continue
            cap = isinstance(target, dict)
            now = landing(ttfont, font_key, sub, xy, anchor_class, cap=cap)
            if now is None:
                report.append(f"{name}: no probe mark U+{PROBE[anchor_class]:04X}; SKIPPED")
                continue
            x = round(xy[0] + (target[anchor_class] if cap else target) - now)
            curated = (human.get("bases", {}).get(cp, {}).get(anchor_class)
                       or human.get("bases_by_name", {}).get(glyph_name, {}).get(anchor_class))
            if touched is not None:
                touched.add((glyph_name, anchor_class))
            if x != xy[0]:
                set_anchor_in_baserec(baserec, anchor_class, x, xy[1])
                report.append(f"{name}: {xy} -> ({x}, {xy[1]}), {method}"
                              + ("; CURATED X OVERRULED" if curated is not None else ""))
    return report
