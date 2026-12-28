# font_patching_corneranchors.py
"""
The left angle above U+031A (IPA "no audible release", p̚), stage 7d of the
patching pipeline (after the rounded letter rule, before the derived letters).
Decided 2026-12-27; it replaces the corner rule of 2026-12-23, which fitted
the mark to the letter's outline (ANCHOR-MODEL-HISTORY.md).

The mark says how a stop ends, as the release marks ʰ ⁿ ˡ do, so it is placed
as they are, and as Gentium Plus and TIPA place it: after the letter, never
over it, with a width of its own.

    Height  the foot of the mark's ink on the x-height (the top of x's ink),
            on every letter.
    Left    ʰ's left side space from the letter's advance (in the italics
            measured along the slant); farther only where a hook that passes
            the advance would come within MIN_INK of the mark.
    Right   the width of the mark: stage 9c (font_patching_overhang.py) adds
            it to the letter's advance, from mark_widths() below.

The outline is moved to that place, so that a mark on a letter without an
anchor stands there too (in semibold and semibold italic it was printed over
the letter), only without the width. The mark's anchor is then
(0, x-height), and a letter's (advance, x-height), plus the push for a hook.

Only BASES get the anchor: the stops, on which the mark is used, and m n ŋ.
The designer's anchors on other letters (regular 48 bases, italic f w,
semibold italic 39, at several heights) are deleted.

U+031A is the only mark of its class: the designer's "right", class 3. The
designer's semibold has no such class (U+031A was in top_punkt, which stage 1
merges into above), so this stage adds one as the last class of the lookup
(CORNER_CLASS: 5, so the other indices do not move).
"""

import math

from fontTools.ttLib.tables import otTables

from .font_patching_inherit import (
    ensure_base_record_for_glyph,
    find_mark_to_base_subtables,
    glyph_points,
    set_anchor_in_baserec,
)
from .font_patching_semibold_marks import _recording, _set_outline

MARK = "uni031A"
MIN_INK = 45      # units between the letter's ink and the mark's
MIN_AFTER = 120   # units from the mark to a following ˈ (Gentium Plus: 122)

ASPIRATION, LATERAL, STRESS, BRACKET = 0x02B0, 0x02E1, 0x02C8, 0x5D

# The class of U+031A per style (semibold: added by this stage).
CORNER_CLASS = {"regular": 3, "italic": 3, "semibold": 5, "semibold_italic": 3}
NEW_CLASS = {"semibold"}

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

NASALS = [ord(c) for c in "mnŋ"]
BASES = STOPS + NASALS


def _moved(points, dx, dy=0):
    return [(x + dx, y + dy) for x, y in points]


def _ink(a, b):
    return min(math.dist(p, q) for p in a for q in b)


def _add_corner_class(ttfont, lookup_index):
    """Semibold: append a class to the lookup and move U+031A into it."""
    for sub in find_mark_to_base_subtables(ttfont, lookup_index):
        if MARK not in sub.MarkCoverage.glyphs:
            continue
        new = sub.ClassCount
        sub.ClassCount += 1
        for rec in sub.BaseArray.BaseRecord:
            rec.BaseAnchor.append(None)
        rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(MARK)]
        line = f"corner: new class {new}; {MARK} moved into it from class {rec.Class}"
        rec.Class = new
        return new, line
    raise ValueError(f"{MARK} is not in the mark-to-base lookup {lookup_index}")


def _place_outline(ttfont):
    """Move the mark's outline to its place after a letter. Returns (x-height, report line)."""
    glyphset, cmap = ttfont.getGlyphSet(), ttfont.getBestCmap()
    slope = math.tan(math.radians(-ttfont["post"].italicAngle))
    xh = max(y for _, y in glyph_points(glyphset, cmap[0x78]))
    mark = glyph_points(glyphset, MARK)
    dy = round(xh - min(y for _, y in mark))
    side = min(x - slope * y for x, y in glyph_points(glyphset, cmap[ASPIRATION]))
    dx = round(side - min(x - slope * (y + dy) for x, y in mark))
    _set_outline(ttfont, MARK, _recording(glyphset, MARK), dx, dy)
    return round(xh), f"corner: {MARK} outline moved by ({dx}, {dy}): side space {side:.0f}, foot on the x-height"


def mark_widths(ttfont):
    """
    (width, width before ˈ) of the mark, from the origin of its outline as
    placed by this stage. Before any glyph: ˡ's ink distance to a following ]
    (ˡ, like the mark, ends in an upright stem). Before ˈ: ʰ's distance to it,
    but at least MIN_AFTER, or the mark seems to belong to ˈ.
    """
    glyphset, cmap = ttfont.getGlyphSet(), ttfont.getBestCmap()

    def ink_of(cp):
        return glyph_points(glyphset, cmap[cp])

    def gap(cp, following):
        return _ink(ink_of(cp), _moved(ink_of(following), ttfont["hmtx"][cmap[cp]][0]))

    mark = glyph_points(glyphset, MARK)

    def fit(following, distance):
        points = ink_of(following)
        width = round(max(x for x, _ in mark) + 2 * distance)
        while _ink(mark, _moved(points, width - 1)) >= distance:
            width -= 1
        return width

    width = fit(BRACKET, gap(LATERAL, BRACKET))
    return width, max(width, fit(STRESS, max(MIN_AFTER, gap(ASPIRATION, STRESS))))


def patch_corner_anchors(ttfont, font_key, lookup_index, touched=None):
    """Place the mark's outline, set its anchor and those of BASES, delete the others. Returns a report."""
    cls, lines = CORNER_CLASS[font_key], []
    if font_key in NEW_CLASS:
        new, line = _add_corner_class(ttfont, lookup_index)
        if new != cls:
            raise ValueError(f"{font_key}: the corner class is {new}, CORNER_CLASS says {cls}")
        lines.append(line)

    subs = [s for s in find_mark_to_base_subtables(ttfont, lookup_index) if MARK in s.MarkCoverage.glyphs]
    if len(subs) != 1:
        raise ValueError(f"{font_key}: {MARK} in {len(subs)} subtables")
    sub = subs[0]
    rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(MARK)]
    if rec.Class != cls:
        raise ValueError(f"{font_key}: {MARK} is in class {rec.Class}, not {cls}")

    xh, line = _place_outline(ttfont)
    lines.append(line)
    rec.MarkAnchor = otTables.Anchor()
    rec.MarkAnchor.Format, rec.MarkAnchor.XCoordinate, rec.MarkAnchor.YCoordinate = 1, 0, xh

    glyphset, cmap = ttfont.getGlyphSet(), ttfont.getBestCmap()
    bases = {cp: cmap[cp] for cp in BASES if cp in cmap}
    lines += [f"corner: {chr(cp)} U+{cp:04X} not in the font" for cp in BASES if cp not in cmap]

    deleted = []
    for glyph, record in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
        if record.BaseAnchor[cls] is not None and glyph not in bases.values():
            deleted.append(glyph)
        record.BaseAnchor[cls] = None
    lines.append(f"corner: {len(deleted)} designer anchors deleted: {' '.join(deleted) or 'none'}")

    mark, pushed = glyph_points(glyphset, MARK)[::2], []
    for cp, glyph in bases.items():
        advance, letter, push = ttfont["hmtx"][glyph][0], glyph_points(glyphset, glyph)[::2], 0
        while _ink(letter, _moved(mark, advance + push)) < MIN_INK:
            push += 5
        if push:
            pushed.append(f"{chr(cp)} {push}")
        baserec, _ = ensure_base_record_for_glyph(sub, glyph)
        set_anchor_in_baserec(baserec, cls, advance + push, xh)
        if touched is not None:
            touched.add((glyph, cls))
    lines.append(f"corner: {len(bases)} anchors at (advance, {xh}); farther right for a hook: {', '.join(pushed) or 'none'}")
    return lines
