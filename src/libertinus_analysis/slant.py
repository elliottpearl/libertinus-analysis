"""
Slant outliers of the italic styles (2026-12-25): capitals and small capitals whose stems lean otherwise than the
rest of their set, sheared to the set's slant. Stage 2 of the patch does this to MAIN, the small capitals H I K U Þ Ŋ of
semibold italic (10.2 degrees, the others 12). The others in OUTLIERS were looked at and left as the
designer drew them (Æ Œ, italic J, capital Ŋ).

A shear about half the letter's height, so that it keeps its place between its neighbours. Accents are moved, not
sheared, by the shear at their own height, and the glyph's mark anchors likewise. In Ŋ the two stems lean differently:
the shear changes evenly from one stem to the other.
"""

import math

from fontTools.pens.recordingPen import DecomposingRecordingPen

from .font_patching_redraw import _replace_outline, _split_contours

tan = lambda degrees: math.tan(math.radians(degrees))
SMALL, CAPITAL = 460, 645
PIVOT = 2  # above half height: with it the ends of the straight stems (y 122, 338) round so that they lean 12.0
NORM = {("italic", CAPITAL): 11.0, ("italic", SMALL): 12.0, ("semibold_italic", CAPITAL): 10.0, ("semibold_italic", SMALL): 12.0}
# {style: {glyph: (height, slant now, or ((position, slant) of the left stem, of the right stem))}}. Position: x at the baseline.
OUTLIERS = {
    "semibold_italic": {
        "h.sc": (SMALL, 10.2), "i.sc": (SMALL, 10.2), "k.sc": (SMALL, 10.2), "u.sc": (SMALL, 10.3), "thorn.sc": (SMALL, 10.2),
        "eng.sc": (SMALL, ((130, 10.2), (542, 11.6))), "ae.sc": (SMALL, 11.1), "oe.sc": (SMALL, 11.1),
        "Eng": (CAPITAL, ((140, 10.0), (670, 12.2))),
    },
    "italic": {"J": (CAPITAL, 9.5), "ae.sc": (SMALL, 13.0)},
}
MAIN = ("h.sc", "i.sc", "k.sc", "u.sc", "thorn.sc", "eng.sc")


def _record(glyphs, name):
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    return _split_contours(pen.value)


def _relative(contour):
    x0, y0 = contour[0][1][0]
    return [(op, tuple((x - x0, y - y0) for x, y in points)) for op, points in contour]


def _shear(style, glyph):
    """(function of a point: how far it moves right)."""
    height, now = OUTLIERS[style][glyph]
    norm = tan(NORM[style, height])
    if not isinstance(now, tuple):
        return lambda x, y: (norm - tan(now)) * (y - height / 2 - PIVOT)
    (left, a), (right, b) = now

    def move(x, y):
        t = min(1, max(0, (x - y * norm - left) / (right - left)))
        return (norm - tan(a) * (1 - t) - tan(b) * t) * (y - height / 2 - PIVOT)
    return move


def normalize_slant(ttfont, style, only=MAIN):
    """Shear the outliers named in `only` and the letters built on them. {glyph: the outlier it follows}"""
    glyphs = ttfont.getGlyphSet()
    order = ttfont.getGlyphOrder()
    records = {g: _record(glyphs, g) for g in order if g.endswith(".sc") or g[0] in "JE" or g in ("AE", "uni0248")}
    done = {}
    for base in (b for b in OUTLIERS.get(style, ()) if b in only):
        move, body = _shear(style, base), [_relative(c) for c in records[base]]
        for name, contours in records.items():
            letter = [_relative(c) in body for c in contours]
            if sum(letter) < len(body):
                continue
            # the letter may stand elsewhere in the glyph than on its own
            first = next(c for c, own in zip(contours, letter) if own)
            dx = first[0][1][0][0] - next(c for c in records[base] if _relative(c) == _relative(first))[0][1][0][0]
            new = []
            for contour, own in zip(contours, letter):
                points = [p for _, ps in contour for p in ps]
                y0, y1 = min(y for _, y in points), max(y for _, y in points)
                mark = not own and (y0 > OUTLIERS[style][base][0] - 30 or y1 < 0)
                if not own and not mark:  # another letter: J of Ĳ
                    new.append(contour)
                    continue
                shift = round(move(0, (y0 + y1) / 2)) if mark else None
                new.append([(op, tuple((round(x + (shift if mark else move(x - dx, y))), y) for x, y in ps)) for op, ps in contour])
            _replace_outline(ttfont, name, [s for c in new for s in c], ttfont["hmtx"][name][0])
            done[name] = base
    for lookup in ttfont["GPOS"].table.LookupList.Lookup:
        for table in lookup.SubTable:
            table = getattr(table, "ExtSubTable", table)
            if table.LookupType == 4:
                for name, record in zip(table.BaseCoverage.glyphs, table.BaseArray.BaseRecord):
                    if name in done:
                        for anchor in filter(None, record.BaseAnchor):
                            anchor.XCoordinate = round(anchor.XCoordinate + _shear(style, done[name])(anchor.XCoordinate, anchor.YCoordinate))
    return done
