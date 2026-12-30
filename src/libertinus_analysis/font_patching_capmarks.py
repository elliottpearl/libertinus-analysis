# font_patching_capmarks.py
"""
Capital-mark anchor stage of the Libertinus patching pipeline.

Sets the mark anchor of each capital form of an above mark (grave.cap,
acute.cap, ...), using the designer's precomposed capitals as the guide.

For each capital form, the mark's contours are found inside every
precomposed glyph that is a capital A-Z plus that one mark. That gives, per
precomposed glyph, how far the mark was moved from its own glyph.

    y   the capital anchor reference height (CAP_ANCHOR_Y) minus the
        vertical move, median over the precomposed glyphs. Attached to a
        capital whose above-anchor is at the reference height, the mark
        then sits at the height it has in the precomposed glyphs.

    x   a symmetric mark: the centre of its outline on its own axis,
        X = C + Y tan(theta), as in the anchor model.
        An asymmetric mark (OFFSET): the same, less the distance at which the
        middle of its ink is to stand from the letter's anchor, one distance
        for every style (approved 2026-12-29,
        tex/cap_accent_offset_test_sheet.pdf).
        In semibold italic both are moved left by K, as in the semibold
        italic anchor model.

Until 2026-12-29 the x of an asymmetric mark was the median, per style, of
its place in the precomposed glyphs relative to the midline of the base's
advance lane. Many capitals no longer have their anchor there.

This stage runs before the human-curated anchors, which overrule it.
"""

import math
import statistics
import unicodedata

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

from .font_patching_addmarks import _mark_anchor, _set_mark_anchor

ABOVE = 0

# Combining mark -> its capital form.
CAP_MARKS = {
    0x0300: "grave.cap",
    0x0301: "acute.cap",
    0x0302: "circumflex.cap",
    0x0303: "tildecomb.cap",
    0x0306: "breve.cap",
    0x0307: "dotaccent.cap",
    0x0308: "dieresis.cap",
    0x0309: "hookabovecomb.cap",
    0x030B: "hungarumlaut.cap",
    0x030C: "caron.cap",
    0x030F: "uni030F.cap",
    0x0311: "breveinvertedcmb.cap",
}

# Marks without an axis of symmetry: how far right of the letter's anchor the middle of the ink stands, in every style.
# The double accents: their feet stand evenly on either side of the anchor. The acute and the grave, which have one foot:
# the designer's median over the precomposed capitals of the four styles, measured from the letters' final anchors.
OFFSET = {"acute.cap": 12, "grave.cap": -31, "hungarumlaut.cap": 40, "uni030F.cap": -40}

# Above-anchor reference height of capitals. The designer's semibold capitals
# are near 805; stage 5 moves them to 850.
CAP_ANCHOR_Y = {"regular": 850, "italic": 850, "semibold": 850, "semibold_italic": 850}

SLOPE = {
    "regular": 0.0,
    "italic": math.tan(math.radians(12)),
    "semibold": 0.0,
    "semibold_italic": math.tan(math.radians(11.5)),
}

# Semibold italic anchor model: anchors are left of the axis by this shift.
SHIFT_K = {"regular": 0, "italic": 0, "semibold": 0, "semibold_italic": 150}


# ------------------------------------------------------------
# Outlines
# ------------------------------------------------------------

def _contours(glyphset, glyph_name):
    """Contours of a glyph as lists of points (control points included)."""
    pen = RecordingPen()
    glyphset[glyph_name].draw(pen)
    contours, current = [], []
    for operator, operands in pen.value:
        if operator in ("closePath", "endPath"):
            if current:
                contours.append(current)
            current = []
        else:
            current.extend(operands)
    return contours


def _find(mark, whole):
    """Translation (tx, ty) that puts every contour of `mark` on one of `whole`, or None."""
    if not mark:
        return None
    first = mark[0]
    for candidate in whole:
        if len(candidate) != len(first):
            continue
        tx, ty = candidate[0][0] - first[0][0], candidate[0][1] - first[0][1]
        used = set()
        for points in mark:
            for index, other in enumerate(whole):
                if index in used or len(other) != len(points):
                    continue
                if all(abs(b[0] - a[0] - tx) <= 1.01 and abs(b[1] - a[1] - ty) <= 1.01
                       for a, b in zip(points, other)):
                    used.add(index)
                    break
            else:
                break
        else:
            return tx, ty
    return None


def _axis(contours, slope):
    """Where the axis of the outline meets the baseline: its centre, unslanted."""
    xs = [x - slope * y for points in contours for x, y in points]
    return (min(xs) + max(xs)) / 2


def _ink_middle(glyphset, glyph_name, slope):
    """The middle of the ink, unslanted (_axis counts control points off the outline too)."""
    pen = BoundsPen(glyphset)
    glyphset[glyph_name].draw(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
    return (pen.bounds[0] + pen.bounds[2]) / 2


# ------------------------------------------------------------
# Stage
# ------------------------------------------------------------

def cap_mark_anchors(ttfont, font_key):
    """
    The anchor of each capital form: {glyph name: details}, where details
    has x, y, the number of precomposed glyphs used, the spread of their
    implied x, and the precomposed capitals that did not match.
    """
    slope = SLOPE[font_key]
    reference_y = CAP_ANCHOR_Y[font_key]
    shift = SHIFT_K[font_key]
    glyphset = ttfont.getGlyphSet()
    cmap = ttfont.getBestCmap()
    hmtx = ttfont["hmtx"]

    results = {}
    for mark_cp, cap_name in CAP_MARKS.items():
        if cap_name not in glyphset:
            continue
        mark = _contours(glyphset, cap_name)

        moves, bases, unmatched = [], [], []
        for cp, glyph_name in sorted(cmap.items()):
            decomposition = unicodedata.normalize("NFD", chr(cp))
            if (len(decomposition) != 2 or ord(decomposition[1]) != mark_cp
                    or not "A" <= decomposition[0] <= "Z"):
                continue
            move = _find(mark, _contours(glyphset, glyph_name))
            if move is None:
                unmatched.append(decomposition[0])
                continue
            moves.append((move, hmtx[glyph_name][0]))
            bases.append(decomposition[0])
        if not moves:
            continue

        y = statistics.median(reference_y - ty for (_, ty), _ in moves)
        implied_x = sorted(width / 2 + slope * reference_y - shift - tx
                           for (tx, _), width in moves)
        if cap_name in OFFSET:
            x = _ink_middle(glyphset, cap_name, slope) + slope * y - shift - OFFSET[cap_name]
        else:
            x = _axis(mark, slope) + slope * y - shift

        results[cap_name] = {
            "x": round(x),
            "y": round(y),
            "bases": "".join(bases),
            "implied_x": (round(implied_x[0]), round(statistics.median(implied_x)), round(implied_x[-1])),
            "unmatched": "".join(unmatched),
        }
    return results


def patch_cap_mark_anchors(ttfont, font_key, lookup_index):
    """Set the mark anchor of every capital form. Returns a report."""
    report = []
    for cap_name, found in cap_mark_anchors(ttfont, font_key).items():
        before = _mark_anchor(ttfont, lookup_index, cap_name)
        _set_mark_anchor(ttfont, lookup_index, cap_name, ABOVE, (found["x"], found["y"]))
        low, median, high = found["implied_x"]
        line = (
            f"{cap_name}: anchor ({found['x']}, {found['y']}), was {before[1] if before else None}; "
            f"from {len(found['bases'])} precomposed ({found['bases']}), "
            f"implied x {low}..{high}, median {median}"
        )
        if found["unmatched"]:
            line += f"; not matched: {found['unmatched']}"
        report.append(line)
    return report
