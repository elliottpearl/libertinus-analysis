# font_patching_sourceerrors.py
"""
Errors in the outlines of the Libertinus SFDs, unrelated to anchors (stage 2 of
the patching pipeline, 2026-12-28; tex/source_errors_test_sheet.pdf).

    specks          Contours of 1 to 6 units that overlap removal left behind (SPECKS). Removed.

    ƌ (U+018C)      In the semibold styles: the counter had a jog of 3 to 8 units where the stem meets
                    the bowl, below and above; and the foot ran almost square into the stem. The
                    counter closes on the stem, as in d, and the foot is semibold d's, moved to ƌ's
                    stem; in semibold italic the same, slanted as its stem.

    dotaccent.cap   In regular and semibold it had an advance of 291, the only mark with one. 0.

Each fix checks the source's points and raises if they have changed.
"""

from .font_patching_redraw import _bounds, _recording, _replace_outline, _split_contours

# {style: {glyph: a point of the speck}}
SPECKS = {
    "regular": {"uniE3EB": (327, 367), "uniE3ED": (188, 116)},
    "italic": {"aleph": (403, 207)},
    "semibold": {"uni20A8": (177, 550)},
    "semibold_italic": {"beta": (359, 402), "uni20A8": (289, 550), "uni216D": (612, 542), "f_t": (457, 58)},
}
SPECK_MAX = 6

# Semibold d's foot from its lower left end to the stem, checked against d; ƌ's stem is D_TO_TOPBAR right of d's.
D_FOOT = [("lineTo", ((368, -12),)), ("curveTo", ((401, 5), (444, 21), (510, 28))), ("lineTo", ((508, 59),)),
          ("curveTo", ((455, 64), (444, 85), (444, 115)))]
D_TO_TOPBAR = -15
# {style: ((slant of the stem, shift) of the foot, first and last source points of the foot,
#          the jogs of the counter: (first point, point after it), (last curve's end, point after it))}
TOPBAR = {
    "semibold": ((0, 0), ((369, -12), (429, 122)), ((312, 92), (319, 95)), ((315, 346), (312, 348))),
    "semibold_italic": ((0.228, 1.2), ((366, -12), (458, 122)), ((333, 92), (341, 95)), ((396, 346), (393, 348))),
}


def remove_specks(ttfont, font_key):
    removed = []
    for glyph, point in SPECKS[font_key].items():
        contours = _split_contours(_recording(ttfont.getGlyphSet(), glyph))
        specks = [c for c in contours if point in [p for _, pts in c for p in pts]
                  and max(_bounds(c)[2] - _bounds(c)[0], _bounds(c)[3] - _bounds(c)[1]) <= SPECK_MAX]
        if len(specks) != 1:
            raise ValueError(f"{glyph}: {len(specks)} specks at {point}, expected 1")
        _replace_outline(ttfont, glyph, [s for c in contours if c is not specks[0] for s in c], ttfont["hmtx"][glyph][0])
        removed.append(glyph)
    return [f"specks removed: {', '.join(removed)}"]


def redraw_topbar_d(ttfont, font_key):
    """ƌ of the semibold styles. The foot is semibold's own d's, so D_FOOT is checked only there."""
    if font_key not in TOPBAR:
        return []
    (slant, shift), (foot_start, foot_end), (low, low_jog), (high_jog, high) = TOPBAR[font_key]
    glyphs = ttfont.getGlyphSet()
    if font_key == "semibold":
        d = _recording(glyphs, "d")
        at = d.index(D_FOOT[0])
        if d[at:at + len(D_FOOT)] != D_FOOT:
            raise ValueError("semibold d: the foot is not as expected")
    outer, counter = _split_contours(_recording(glyphs, "uni018C"))
    start = outer.index(("lineTo", (foot_start,)))
    if outer[-2][1][-1] != foot_end or outer[-1][0] != "closePath":
        raise ValueError("ƌ: the foot is not as expected")
    foot = [(op, tuple((round(x + D_TO_TOPBAR + y * slant + shift), y) for x, y in pts)) for op, pts in D_FOOT]
    if counter[0] != ("moveTo", (low,)) or counter[1] != ("lineTo", (low_jog,)) \
            or counter[-3][1][-1] != high_jog or counter[-2] != ("lineTo", (high,)):
        raise ValueError("ƌ: the counter is not as expected")
    last = counter[-3]
    counter = [counter[0], *counter[2:-3], (last[0], (*last[1][:-1], high)), counter[-1]]
    advance = ttfont["hmtx"]["uni018C"][0]
    _replace_outline(ttfont, "uni018C", outer[:start] + foot + [outer[-1]] + counter, advance)
    return ["uni018C: counter closed on the stem, foot as d's"]


def zero_mark_advance(ttfont, font_key):
    if font_key not in ("regular", "semibold"):
        return []
    advance = ttfont["hmtx"]["dotaccent.cap"][0]
    if advance != 291:
        raise ValueError(f"dotaccent.cap: advance {advance}, expected 291")
    _replace_outline(ttfont, "dotaccent.cap", _recording(ttfont.getGlyphSet(), "dotaccent.cap"), 0)
    return ["dotaccent.cap: advance 291 -> 0"]


def fix_source_errors(ttfont, font_key):
    """Stage 2. Returns report lines."""
    return remove_specks(ttfont, font_key) + redraw_topbar_d(ttfont, font_key) + zero_mark_advance(ttfont, font_key)
