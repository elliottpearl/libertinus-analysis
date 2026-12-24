# font_patching_corneranchors.py
"""
Corner rule for the left angle above U+031A (IPA unreleased stop, p̚), stage
7d of the patching pipeline (after the rounded letter rule, before the derived
letters). Decided 2026-12-23.

U+031A is the only mark of the top-right corner class (the designer's
"right"; class 3 in regular, italic and semibold italic). The designer gave it
base anchors in regular (48 bases) and semibold italic (39, most of them
regular's verbatim) but only f and w in italic, and semibold has no such class
(the designer put U+031A in top_punkt, which stage 1 merges into above).

The rule gives each lowercase stop of STOPS a corner anchor that places the
mark as regular's designer anchors do on the lowercase letters (A-z with a
corner anchor, measured on their ink, 2026-12-23):

    Y  the foot of the mark's ink on the x-height (the top of x's ink): the
       designer's lowercase anchors all put it there (7 below it), the
       ascender letters b d h included.
    X  the mark as far left as it can go while its ink stays MIN_DISTANCE
       (100) from the letter's ink, as the nearest distance between the two
       outlines (the designer's lowercase median is 106, capitals 90; the
       single letters range from 42 on d to 216 on q).

So the mark's horizontal stroke may overhang a short letter (it is well above
it), and the mark clears an ascender, a hook at the top (ɗ ɠ ƈ) or an arm (k).
The distance is measured in the style's own coordinates, so the italics need
no slant term, and the mark's own anchor does not matter: the base anchor is
computed from it.

Semibold has no corner class. This stage adds one, as the last class of the
lookup (CORNER_CLASS: 5, so the other indices do not move), moves U+031A into
it from the above class, and gives it the mark anchor of regular's relation
to its outline (24 right of its left edge, 156 above its bottom). In semibold
U+031A then attaches only to STOPS; on other letters it is drawn after the
letter, unpositioned.

Where the mark would run into a following "]" (2026-12-24), the distance is
reduced in steps of 5, to no less than FLOOR_DISTANCE, until it clears the
bracket by BRACKET_CLEAR (t d ʔ and the letters with a hook at the top; which
ones differs by style). What still overhangs gets space from stage 9c
(font_patching_overhang.py).

The rule overrules the designer's anchors on the stops (regular b d g k p q
t) and nothing else: the other designer anchors are left. Each anchor it sets
or moves is reported.
"""

import math

from fontTools.ttLib.tables import otTables

from .font_patching_inherit import (
    ensure_base_record_for_glyph,
    find_mark_to_base_subtables,
    get_anchor_from_baserec,
    glyph_points,
    set_anchor_in_baserec,
)

MARK = "uni031A"
MIN_DISTANCE = 100  # units between the mark's ink and the letter's ink
FLOOR_DISTANCE = 45  # the least it is reduced to where the mark meets a following "]"
BRACKET_CLEAR = 25  # units between the mark's ink and that bracket's

# The class of U+031A per style (semibold: added by this stage).
CORNER_CLASS = {"regular": 3, "italic": 3, "semibold": 5, "semibold_italic": 3}
NEW_CLASS = {"semibold"}
# Semibold's mark anchor, from its outline as regular's is from its own:
# regular's outline (-6, 424)-(170, 596), anchor (18, 580).
MARK_OFFSET = (24, 156)

# Lowercase stops (plosives) of the IPA and the Latin letters used for them.
STOPS = [
    0x0062,  # b
    0x0063,  # c
    0x0064,  # d
    0x0067,  # g
    0x006B,  # k
    0x0070,  # p
    0x0071,  # q
    0x0074,  # t
    0x0261,  # ɡ script g
    0x0256,  # ɖ d with tail
    0x025F,  # ɟ dotless j with stroke
    0x0262,  # ɢ small capital G
    0x0288,  # ʈ t with retroflex hook
    0x0294,  # ʔ glottal stop
    0x02A1,  # ʡ glottal stop with stroke (epiglottal plosive)
    0x0253,  # ɓ b with hook
    0x0257,  # ɗ d with hook
    0x0260,  # ɠ g with hook
    0x029B,  # ʛ small capital G with hook
    0x0284,  # ʄ dotless j with stroke and hook
    0x0199,  # ƙ k with hook
    0x01A5,  # ƥ p with hook
    0x01AD,  # ƭ t with hook
    0x01AB,  # ƫ t with palatal hook
    0x0188,  # ƈ c with hook
    0x02A0,  # ʠ q with hook
    0x0236,  # ȶ t with curl
    0x0221,  # ȡ d with curl
]


def _ink_points(glyphset, glyph_name):
    return glyph_points(glyphset, glyph_name)


def x_height(glyphset, cmap):
    """The top of x's ink."""
    return max(y for _, y in _ink_points(glyphset, cmap[0x78]))


def corner_offset(letter_pts, mark_pts, foot_shift, distance=MIN_DISTANCE):
    """
    The leftmost horizontal shift s of the mark (its points moved by
    (s, foot_shift)) at which every mark point is at least distance from
    every letter point, scanning in from the right: the largest
    bx - mx + sqrt(D^2 - dy^2) over pairs closer than D in height.
    """
    d2 = distance * distance
    best = -math.inf
    letter = letter_pts[::2]
    for mx, my in mark_pts[::2]:
        my += foot_shift
        for bx, by in letter:
            dy = by - my
            if -distance < dy < distance:
                s = bx - mx + math.sqrt(d2 - dy * dy)
                if s > best:
                    best = s
    return best


def fit_corner(letter_pts, mark_pts, foot_shift, limit):
    """(shift, distance): the corner rule, the distance reduced while the shift passes limit."""
    for distance in range(MIN_DISTANCE, FLOOR_DISTANCE - 1, -5):
        s = corner_offset(letter_pts, mark_pts, foot_shift, distance)
        if s <= limit:
            break
    return s, distance


def _add_corner_class(ttfont, lookup_index, glyphset):
    """Semibold: append a class to the lookup and move U+031A into it."""
    lines = []
    for sub in find_mark_to_base_subtables(ttfont, lookup_index):
        if MARK not in sub.MarkCoverage.glyphs:
            continue
        new = sub.ClassCount
        sub.ClassCount += 1
        for rec in sub.BaseArray.BaseRecord:
            rec.BaseAnchor.append(None)
        rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(MARK)]
        old = (rec.Class, rec.MarkAnchor.XCoordinate, rec.MarkAnchor.YCoordinate)
        pts = _ink_points(glyphset, MARK)
        xmin, ymin = min(x for x, _ in pts), min(y for _, y in pts)
        anchor = otTables.Anchor()
        anchor.Format = 1
        anchor.XCoordinate = round(xmin) + MARK_OFFSET[0]
        anchor.YCoordinate = round(ymin) + MARK_OFFSET[1]
        rec.Class = new
        rec.MarkAnchor = anchor
        lines.append(f"corner: new class {new}; {MARK} moved from class {old[0]} ({old[1]}, {old[2]}) "
                     f"to class {new} ({anchor.XCoordinate}, {anchor.YCoordinate})")
        return new, lines
    raise ValueError(f"{MARK} is not in the mark-to-base lookup {lookup_index}")


def patch_corner_anchors(ttfont, font_key, lookup_index, touched=None):
    """Set the corner anchors of STOPS by the corner rule. Returns a report."""
    glyphset = ttfont.getGlyphSet()
    cmap = ttfont.getBestCmap()
    cls = CORNER_CLASS[font_key]
    lines = []
    if font_key in NEW_CLASS:
        new, add = _add_corner_class(ttfont, lookup_index, glyphset)
        if new != cls:
            raise ValueError(f"{font_key}: the corner class is {new}, CORNER_CLASS says {cls}")
        lines += add

    subs = [s for s in find_mark_to_base_subtables(ttfont, lookup_index) if MARK in s.MarkCoverage.glyphs]
    if len(subs) != 1:
        raise ValueError(f"{font_key}: {MARK} in {len(subs)} subtables")
    sub = subs[0]
    rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(MARK)]
    if rec.Class != cls:
        raise ValueError(f"{font_key}: {MARK} is in class {rec.Class}, not {cls}")
    ax, ay = rec.MarkAnchor.XCoordinate, rec.MarkAnchor.YCoordinate

    mark_pts = _ink_points(glyphset, MARK)
    mark_foot = min(y for _, y in mark_pts)
    xh = x_height(glyphset, cmap)
    foot_shift = xh - mark_foot

    # With the bracket at the origin, the mark must not be right of this shift: the
    # rule itself, mirrored, with the bracket as the letter.
    bracket = -corner_offset([(-x, y) for x, y in _ink_points(glyphset, cmap[0x5D])],
                             [(-x, y) for x, y in mark_pts], foot_shift, BRACKET_CLEAR)

    for cp in STOPS:
        glyph = cmap.get(cp)
        if glyph is None:
            lines.append(f"corner: {chr(cp)} U+{cp:04X} not in the font")
            continue
        s, distance = fit_corner(_ink_points(glyphset, glyph), mark_pts, foot_shift,
                                 ttfont["hmtx"][glyph][0] + bracket)
        x, y = round(s + ax), round(foot_shift + ay)
        baserec, _ = ensure_base_record_for_glyph(sub, glyph)
        old = get_anchor_from_baserec(baserec, cls)
        set_anchor_in_baserec(baserec, cls, x, y)
        if touched is not None:
            touched.add((glyph, cls))
        lines.append(f"corner: {chr(cp)} {glyph} class {cls} {old or 'none'} -> ({x}, {y}), distance {distance}")
    return lines
