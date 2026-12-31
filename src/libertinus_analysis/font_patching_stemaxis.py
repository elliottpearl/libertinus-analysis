# font_patching_stemaxis.py
"""
Stem-axis rule for central-stem letters, stage 7b of the patching pipeline
(after the human-curated anchors, before the derived letters).

A central-stem letter (CENTRAL_STEM: i, ı, j, ȷ, l, m by its middle stem, I,
T, ɪ; Y below only, Ⅎ above only; the basest letters with a central stem and no
curl, never the letters derived from them, which stage 8 moves with their base
letter) has its above anchor, and all but j and ȷ their below anchor, on the
axis of its stem:

    X = m(y_ref) + (Y - y_ref) tan(theta) - K

One-foot letters (ONE_FOOT: r, ɾ, F, and f in the upright styles) have their below
anchor, never the above one, on the axis of their stem by the same formula. Their stem is
not in the middle of the letter, but it is all that stands on the baseline (2026-12-31).

where m is the midline of the stem (stem_line in font_patching_inherit.py:
the mean of the stem's two straight edges, from the control points), y_ref is
the top of the straight part for the above anchor and its bottom for the
below anchor, theta is the style's slant and K the style's shift for the class
(150 above and -12 below in semibold italic, else 0). Y is not touched.

The stem is taken where it ends and carried to the anchor at the style's
slant, not at the stem's own angle: the italic stems are drawn steeper than
the declared slant (italic i 12.9 degrees, semibold italic i 13.4, against 12
and 11.5), and the mark, whose axis runs at the declared slant, is seen
against the end of the stem. Carried at the stem's own angle, the above
anchor would move 5-8 units right in italic and 11-17 in semibold italic
(decided 2026-11-12).

In the italic styles curls move the optical centre off the stem: dotted i and
j take the centre of the dot (DOT_CENTRED), ı and ȷ the axis of that dot
(DOT_AXIS_OF), the below anchors of i ı l (CURL_FOOT) go under the middle of the
foot, from the stem's left edge to the tip of the curl (foot_centre_x), and the above
anchor of m (CURL_ABOVE, the arches) is left out, to be curated.

There is no threshold, and the rule overrules every earlier anchor, the
designer's and the curated ones (stage 7) alike, in X; each curated X it
changes is reported. Letters missing from the font, without the anchor, or
whose stem is not found are reported and left.
"""

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

from .fontmetrics_helpers import SHIFT_K, SLOPE
from .font_patching_anchors import load_human_anchors
from .font_patching_inherit import (
    find_mark_to_base_subtables,
    get_anchor_from_baserec,
    get_base_record_for_glyph,
    glyph_segments,
    intervals,
    set_anchor_in_baserec,
    stem_line,
)

ITALIC_STYLES = ("italic", "semibold_italic")
UPRIGHT_STYLES = ("regular", "semibold")

# Central-stem letters and the classes (0 above, 2 below) set on the stem's axis.
# j and ȷ below are left out: their below anchor is under the hook, not the stem.
CENTRAL_STEM = {
    0x0069: (0, 2),  # i
    0x0131: (0, 2),  # ı dotless i
    0x006A: (0,),    # j
    0x0237: (0,),    # ȷ dotless j
    0x006C: (0, 2),  # l
    0x006D: (0, 2),  # m: its middle stem (above in the upright styles only, CURL_ABOVE)
    0x0049: (0, 2),  # I
    0x0054: (0, 2),  # T
    0x0059: (2,),    # Y: below, its stem (2026-12-26); above, its arms' bisector (designer and curated)
    0x026A: (0, 2),  # ɪ small capital I
    0x2132: (0,),    # Ⅎ turned F: above, where its top is the bare stem (as Noto Serif; 2026-11-14)
}
# Letters that stand on one foot, a stem at the side of the letter, and the styles where they do: their below anchor (only)
# is on the axis of that stem (2026-12-31). Not p and q, whose marks go below the descender, under the middle of the letter
# (the metric candidate; tex/q_below_test_sheet.pdf), nor f in the italic styles (its marks go under the hook, curated),
# nor P (curated at the middle of its foot, 5 to 10 right of the stem's axis).
ONE_FOOT = {
    0x0072: UPRIGHT_STYLES + ITALIC_STYLES,  # r
    0x027E: UPRIGHT_STYLES + ITALIC_STYLES,  # ɾ
    0x0046: UPRIGHT_STYLES + ITALIC_STYLES,  # F
    0x0066: UPRIGHT_STYLES,                  # f
}
# Letters whose stem is found as the one nearest the centre of the glyph, not the tallest.
CENTRAL = (0x006D,)
# Letters whose stem is found as the one that reaches lowest: Y, whose arms are taller.
FOOT = (0x0059,)
# Not central-stem letters (2026-11-12, test sheets): ɾ U+027E (below: ONE_FOOT) and ɿ U+027F, whose hooked top puts
# the optical centre 40-55 units off the stem; never letters derived from the basest ones.
CLASS_NAMES = {0: "above", 2: "below"}
# In the italic styles the above anchor of dotted i and j is centred on the dot, which is
# drawn 11-13 left of the stem's axis: only U+033F attaches there, right over the dot (2026-11-12).
DOT_CENTRED = (0x0069, 0x006A)
# ... and the above anchor of dotless ı and ȷ on the axis of the dot of i and j: the accent takes the
# dot's place. Their curved entry stroke at the top left pulls the optical centre left of the stem;
# the precomposed ì í î … ĵ ǰ put their accents left of it too (2026-11-12).
DOT_AXIS_OF = {0x0131: 0x0069, 0x0237: 0x006A}
# In the italic styles the foot of i, ı and l curls right, and the optical centre under it is
# right of the stem's axis, by 30-36: their below anchors go under the middle of the foot (2026-12-27), as L's.
CURL_FOOT = (0x0069, 0x0131, 0x006C)
# How the stem's midline is carried from the end of its straight part to the anchor:
# "declared" at the style's slant, "stem" at the stem's own angle (the midline extended).
# "stem" was tested and rejected (2026-11-12): the designer's dots and precomposed accents
# sit left of the line at the declared slant, and the steeper stems would move anchors right.
# In the italic styles the arches of m curl over its middle stem, and the optical centre above is
# off the stem: m above is left out of the rule there, for curation (2026-11-12).
CURL_ABOVE = (0x006D,)
ANGLE = "declared"


def stem_axis_x(ttfont, font_key, glyph_name, anchor_class, y, angle=ANGLE, central=False, foot=False):
    """The anchor X on the stem's axis at height y, or None if the stem is not found."""
    found = stem_line(ttfont.getGlyphSet(), glyph_name, central=central, foot=foot)
    if found is None:
        return None
    midline, y_bottom, y_top = found
    k = SHIFT_K.get(font_key, {}).get(str(anchor_class), 0)
    if angle == "stem":
        return midline(y) - k
    y_ref = y_top if anchor_class == 0 else y_bottom
    return midline(y_ref) + (y - y_ref) * SLOPE[font_key] - k


def dot_centre_x(ttfont, font_key, glyph_name, y):
    """The above anchor X over the centre of the dot (contours above the stem), at height y, less K."""
    glyphset = ttfont.getGlyphSet()
    slope = SLOPE[font_key]
    _, _, y_top = stem_line(glyphset, glyph_name)
    pen = RecordingPen()
    glyphset[glyph_name].draw(pen)
    boxes, contour = [], []
    for op, args in pen.value:
        contour.append((op, args))
        if op in ("closePath", "endPath"):
            bp = BoundsPen(None)
            tp = TransformPen(bp, (1, 0, -slope, 1, 0, 0))
            for o, a in contour:
                getattr(tp, o)(*a)
            if bp.bounds and bp.bounds[1] > y_top + 100:
                boxes.append(bp.bounds)
            contour = []
    if not boxes:
        return None
    centre = (min(b[0] for b in boxes) + max(b[2] for b in boxes)) / 2
    return centre + y * slope - SHIFT_K.get(font_key, {}).get("0", 0)


def foot_centre_x(ttfont, font_key, glyph_name, y):
    """The below anchor X under the middle of the foot (its outermost ink, y 6-30, across the slant), at height y, less K."""
    segs, slope = glyph_segments(ttfont.getGlyphSet(), glyph_name), SLOPE[font_key]
    spans = [s for height in (6, 12, 20, 30) for s in intervals(segs, slope, height)]
    middle = (min(a for a, _ in spans) + max(b for _, b in spans)) / 2
    return middle + y * slope - SHIFT_K.get(font_key, {}).get("2", 0)


def patch_stem_axis(ttfont, font_key, lookup_index):
    """Move the X of each central-stem letter's above/below anchor, and each one-foot letter's below anchor, onto its stem's axis."""
    report = []
    subtables = find_mark_to_base_subtables(ttfont, lookup_index)
    if not subtables:
        return [f"No MarkToBase (LookupType 4) subtables found in lookup {lookup_index}; SKIPPED"]
    sub = subtables[0]
    cmap = ttfont.getBestCmap()
    human = load_human_anchors(font_key)

    letters = {**CENTRAL_STEM, **{cp: (2,) for cp, styles in ONE_FOOT.items() if font_key in styles}}
    for cp, classes in letters.items():
        glyph_name = cmap.get(cp)
        if glyph_name is None:
            report.append(f"U+{cp:04X}: not in the font; SKIPPED")
            continue
        for anchor_class in classes:
            name = f"U+{cp:04X} {glyph_name} {CLASS_NAMES[anchor_class]}"
            curated = (human.get("bases", {}).get(cp, {}).get(anchor_class)
                       or human.get("bases_by_name", {}).get(glyph_name, {}).get(anchor_class))
            baserec, _ = get_base_record_for_glyph(sub, glyph_name)
            xy = get_anchor_from_baserec(baserec, anchor_class) if baserec is not None else None
            if xy is None:
                report.append(f"{name}: no anchor; SKIPPED")
                continue
            italic = font_key in ITALIC_STYLES
            if italic and anchor_class == 0 and cp in CURL_ABOVE:
                report.append(f"{name}: curls over the stem, left out of the rule; anchor {xy} kept, for curation")
                continue
            if italic and anchor_class == 2 and cp in CURL_FOOT:
                x, where = foot_centre_x(ttfont, font_key, glyph_name, xy[1]), "middle of the foot"
            elif italic and anchor_class == 0 and cp in DOT_CENTRED:
                x, where = dot_centre_x(ttfont, font_key, glyph_name, xy[1]), "dot"
            elif italic and anchor_class == 0 and cp in DOT_AXIS_OF:
                dotted = cmap[DOT_AXIS_OF[cp]]
                x, where = dot_centre_x(ttfont, font_key, dotted, xy[1]), f"axis of the dot of {dotted}"
            else:
                x, where = stem_axis_x(ttfont, font_key, glyph_name, anchor_class, xy[1],
                                       central=cp in CENTRAL, foot=cp in FOOT), "stem's axis"
            if x is None:
                report.append(f"{name}: stem not found; anchor {xy} left; SKIPPED")
                continue
            source = "curated (stage 7)" if curated is not None else "designer or stage 6"
            if round(x) != xy[0]:
                set_anchor_in_baserec(baserec, anchor_class, round(x), xy[1])
                report.append(f"{name}: {source} anchor {xy} -> ({round(x)}, {xy[1]}), "
                              f"on the {where} ({x:.1f})" + ("; CURATED X OVERRULED" if curated else ""))
    return report
