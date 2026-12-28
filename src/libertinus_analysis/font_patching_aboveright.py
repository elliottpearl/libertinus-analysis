# font_patching_aboveright.py
"""
Above-right anchors (class 1), stage 7e of the patching pipeline (after the
left angle above U+031A). Decided 2026-12-24.

The class holds three marks that hardly share a base: the horn U+031B (O U,
always precomposed in practice), the dot above right U+0358 (Taiwanese o͘) and
the comma above right U+0315 (glottalized consonants: t̕ č̕ ƛ̕). One base
anchor places all three, so each letter's anchor is set for its own mark.

    comma  U+0315 on CONSONANTS and CAPITALS, in every style: where it is drawn, at the
           letter's advance, if its ink is then at least MIN_GAP from the
           letter's; otherwise moved right until it is (l č t ...). The height
           is always the drawn one. The designer's few anchors on
           these letters (d; C Q in regular, which raised the mark 210) are
           overruled.

    dot    U+0358 on O o with and without a tone mark. O and o keep the
           designer's anchor; semibold, which had none, gets regular's
           relation to the letter's right edge. The accented forms take the
           plain letter's anchor, moved with the letter's right edge: in
           italic the designer had left regular's anchors on them, 71-110
           units left of o's and O's.

Semibold: the designer put U+0315 in top_punkt with an anchor for that class;
it gets regular's relation to its outline, and U+0358 joins the class. The
horn is left without an anchor there: U+031B is not useful as a mark, since
shapers compose ơ ư.
"""

import math

from fontTools.ttLib.tables import otTables

from .font_patching_inherit import (
    ensure_base_record_for_glyph,
    find_mark_to_base_subtables,
    get_anchor_from_baserec,
    get_base_record_for_glyph,
    glyph_points,
    set_anchor_in_baserec,
)

CLASS = 1
COMMA, DOT = 0x0315, 0x0358
MIN_GAP = 22   # units between the comma's ink and the letter's

# Consonant letters of Americanist notation and North American orthographies.
CONSONANTS = "ptcčkqƛλlłɬmnŋrsšxywzžʒǯgɡbdhjǰ"
# Their capitals, by the same rule (2026-12-24): the comma keeps its lowercase height, beside the capital.
CAPITALS = "PTCČKQLŁMNŊSŠXYWZŽ"

# Taiwanese o͘: the plain letter and its forms with a tone mark (Õ õ as the designer had them).
DOT_LETTERS = {"O": "ÒÓÔÕŌŎǑŐ", "o": "òóôõōŏǒő"}
# The height up to which the plain letter's right edge is measured, below any accent.
BODY_TOP = {"O": 600, "o": 400}
# Regular's anchors, relative to the right edge of O and o: (dx, y).
DOT_RELATION = {"O": (-46, 606), "o": (-43, 396)}

# Semibold's mark anchors, from the outline's left and bottom edges, as regular's.
SEMIBOLD_MARKS = {COMMA: (26, -62), DOT: (0, 0)}


def leftmost_shift(letter, mark, dist):
    """The leftmost shift of the mark, scanning in from the right, that keeps its points dist from the letter's."""
    best = -math.inf
    letter = sorted(letter, reverse=True)   # from the right, so that the rest can be skipped once none can exceed best
    for mx, my in mark:
        for bx, by in letter:
            if bx - mx + dist <= best:
                break
            dy = by - my
            if -dist < dy < dist:
                best = max(best, bx - mx + math.sqrt(dist * dist - dy * dy))
    return best


def ink_distance(letter, mark, dx=0):
    return min(math.hypot(bx - mx - dx, by - my) for mx, my in mark for bx, by in letter)


def _anchor(x, y):
    a = otTables.Anchor()
    a.Format, a.XCoordinate, a.YCoordinate = 1, round(x), round(y)
    return a


def _set_semibold_marks(sub, glyphset, cmap):
    lines = []
    for cp, (dx, dy) in SEMIBOLD_MARKS.items():
        glyph = cmap[cp]
        pts = glyph_points(glyphset, glyph)
        anchor = _anchor(min(x for x, _ in pts) + dx, min(y for _, y in pts) + dy)
        if glyph in sub.MarkCoverage.glyphs:
            rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(glyph)]
        else:
            rec = otTables.MarkRecord()
            sub.MarkCoverage.glyphs.append(glyph)
            sub.MarkArray.MarkRecord.append(rec)
            sub.MarkArray.MarkCount = len(sub.MarkArray.MarkRecord)
        rec.Class, rec.MarkAnchor = CLASS, anchor
        lines.append(f"above right: mark {glyph} class {CLASS} ({anchor.XCoordinate}, {anchor.YCoordinate})")
    return lines


def patch_above_right(ttfont, font_key, lookup_index, touched=None):
    """Set the above-right anchors. Returns a report."""
    glyphset, cmap = ttfont.getGlyphSet(), ttfont.getBestCmap()
    comma = cmap[COMMA]
    subs = [s for s in find_mark_to_base_subtables(ttfont, lookup_index) if comma in s.MarkCoverage.glyphs]
    if len(subs) != 1:
        raise ValueError(f"{font_key}: {comma} in {len(subs)} subtables")
    sub = subs[0]
    lines = _set_semibold_marks(sub, glyphset, cmap) if font_key == "semibold" else []
    for cp in (COMMA, DOT):
        rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(cmap[cp])]
        if rec.Class != CLASS:
            raise ValueError(f"{font_key}: {cmap[cp]} is in class {rec.Class}, not {CLASS}")

    def put(glyph, x, y, why):
        baserec, _ = ensure_base_record_for_glyph(sub, glyph)
        old = get_anchor_from_baserec(baserec, CLASS)
        set_anchor_in_baserec(baserec, CLASS, round(x), round(y))
        if touched is not None:
            touched.add((glyph, CLASS))
        lines.append(f"above right: {glyph} {old or 'none'} -> ({round(x)}, {round(y)}) {why}")

    rec = sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(comma)]
    ax, ay = rec.MarkAnchor.XCoordinate, rec.MarkAnchor.YCoordinate
    mark = glyph_points(glyphset, comma)[::2]
    for ch in CONSONANTS + CAPITALS:
        glyph = cmap.get(ord(ch))
        if glyph is None:
            lines.append(f"above right: {ch} not in the font")
            continue
        letter = glyph_points(glyphset, glyph)[::2]
        advance = ttfont["hmtx"][glyph][0]
        if ink_distance(letter, mark, advance) >= MIN_GAP:
            shift, why = advance, "comma, as drawn"
        else:
            shift = max(advance, leftmost_shift(letter, mark, MIN_GAP))
            why = f"comma, {round(shift - advance)} right of where it is drawn"
        put(glyph, shift + ax, ay, why)

    for plain, accented in DOT_LETTERS.items():
        def edge(glyph):
            return max(x for x, y in glyph_points(glyphset, glyph) if y <= BODY_TOP[plain])

        base = cmap[ord(plain)]
        record, _ = get_base_record_for_glyph(sub, base)
        xy = get_anchor_from_baserec(record, CLASS) if record is not None else None
        if xy is None:
            dx, y = DOT_RELATION[plain]
            xy = (round(max(x for x, _ in glyph_points(glyphset, base)) + dx), y)
            put(base, *xy, "dot, regular's relation")
        for ch in accented:
            glyph = cmap.get(ord(ch))
            if glyph is not None:
                put(glyph, xy[0] + edge(glyph) - edge(base), xy[1], f"dot, as {plain}")
    return lines
