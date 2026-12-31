# font_patching_sourceerrors.py
"""
Errors in the outlines of the Libertinus SFDs, unrelated to anchors (stage 2 of
the patching pipeline, 2026-12-28; tex/source_errors_test_sheet.pdf).

    specks          Contours of 1 to 6 units that overlap removal left behind (SPECKS). Removed.

    ƌ (U+018C)      In the semibold styles: the counter had a jog of 3 to 8 units where the stem meets
                    the bowl, below and above; and the foot ran almost square into the stem. The
                    counter closes on the stem, as in d, and the foot is semibold d's, moved to ƌ's
                    stem; in semibold italic the same, slanted as its stem.

    j ʝ, Cyrillic ј і
                    In semibold the dot was 14 units (ј 12) left of the stem's axis; i's is 1 off (2026-12-29).
                    The dot moves onto the stem, in j and the letters drawn with it (STEM_DOTS). So do
                    semibold ʝ's (6 off) and Cyrillic і's (7); regular ʝ's (16.5) goes 3.5 left of the
                    stem, as regular j's. In the italic styles ʝ's dot was a skewed oval (semibold
                    italic 140 x 102), 10 to 13 right of where j has it: j's dot replaces it (TAIL_J_DOT). The dots of semibold į ɨ ʝ і ј were 19 to 21 lower than i's.

    Ḉ (U+1E08)      In italic it was drawn without its acute, exactly as Ç. It gets Ć's (2026-12-30);
                    stage 9- then moves it to the anchor, as in the other styles.

    ë               In the semibold styles its e was drawn 4 higher than e. It goes down; the diaeresis was level with
                    ä's already (2026-12-30, tex/diaeresis_test_sheet.pdf).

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

# Semibold j and the letters drawn with it: the box of j's dot, and its move to the right
J_DOT, J_MOVE = (88, 530, 208, 650), 14
_J_DOTS = {name: ((J_DOT[0] + x, J_DOT[1], J_DOT[2] + x, J_DOT[3]), J_MOVE, 0)
          for name, x in {"j": 0, "uni0249": 0, "uni03F3": 0, "uni01C9": 229, "uni01CB": 663, "uni01CC": 498,
                          "ij": 259, "i_j": 259}.items()}  # j ɉ ϳ ǉ ǋ ǌ ĳ and the ligature of i j
# {style: {glyph: (box of the dot, move to the right, move up)}}
STEM_DOTS = {
    "regular": {"uni029D": ((96, 547, 196, 647), 13, 0)},  # ʝ
    "semibold": {**_J_DOTS,
                 "uni0458": ((93, 509, 217, 633), 12, 21),   # Cyrillic ј
                 "uni0456": ((102, 509, 226, 633), 7, 21),   # Cyrillic і
                 "uni029D": ((104, 510, 228, 634), 6, 20),  # ʝ
                 "iogonek": ((95, 511, 215, 631), 0, 19),   # į
                 "uni0268": ((95, 511, 215, 631), 0, 19)},  # ɨ
}

# ʝ in the italic styles: {style: (box of its dot, box of j's dot, ʝ's stem right of j's)}
TAIL_J_DOT = {
    "italic": ((232, 519, 333, 618), (206, 522, 302, 618), 18),
    "semibold_italic": ((227, 518, 367, 620), (225, 511, 344, 631), 0),
}

# A letter inside its accented letter that stands higher than on its own: {style: {glyph: (the letter's glyph, how much)}}
RAISED = {"semibold": {"edieresis": ("e", 4)}, "semibold_italic": {"edieresis": ("e", 4)}}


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


def _find_dot(contours, box, glyph):
    """The index of the contour with this box."""
    dots = [i for i, c in enumerate(contours) if tuple(round(v) for v in _bounds(c)) == box]
    if len(dots) != 1:
        raise ValueError(f"{glyph}: {len(dots)} dots at {box}, expected 1")
    return dots[0]


def _moved(contour, dx, dy=0):
    return [(op, tuple((x + dx, y + dy) for x, y in pts)) for op, pts in contour]


def replace_tail_j_dot(ttfont, font_key):
    """ʝ of the italic styles with j's dot, at j's distance from the stem."""
    if font_key not in TAIL_J_DOT:
        return []
    old, source, dx = TAIL_J_DOT[font_key]
    glyphs = ttfont.getGlyphSet()
    j, tail_j = (_split_contours(_recording(glyphs, g)) for g in ("j", "uni029D"))
    tail_j[_find_dot(tail_j, old, "uni029D")] = _moved(j[_find_dot(j, source, "j")], dx)
    _replace_outline(ttfont, "uni029D", [s for c in tail_j for s in c], ttfont["hmtx"]["uni029D"][0])
    return [f"uni029D: the dot of j, moved {dx}"]


def centre_dots(ttfont, font_key):
    """The dots of STEM_DOTS, moved to the stem and to the height of i's."""
    if font_key not in STEM_DOTS:
        return []
    for glyph, (box, dx, dy) in STEM_DOTS[font_key].items():
        contours = _split_contours(_recording(ttfont.getGlyphSet(), glyph))
        i = _find_dot(contours, box, glyph)
        contours[i] = _moved(contours[i], dx, dy)
        _replace_outline(ttfont, glyph, [s for c in contours for s in c], ttfont["hmtx"][glyph][0])
    return [f"dot moved to the stem, or level with i's: {', '.join(f'{g} {dx:+d} {dy:+d}' for g, (_, dx, dy) in STEM_DOTS[font_key].items())}"]


def add_ccedilla_acute(ttfont, font_key):
    """Italic Ḉ: Ç with the acute of Ć, whose C is the same."""
    if font_key != "italic":
        return []
    glyphs = ttfont.getGlyphSet()
    letter, plain, acute, c = (_recording(glyphs, g) for g in ("uni1E08", "Ccedilla", "Cacute", "C"))
    accents = [k for k in _split_contours(acute) if _bounds(k)[1] > _bounds(c)[3]]
    if letter != plain or len(accents) != 1 or sorted(map(str, _split_contours(acute))) != sorted(map(str, _split_contours(c) + accents)):
        raise ValueError("Ḉ: not Ç without an acute, or Ć not C with one")
    _replace_outline(ttfont, "uni1E08", letter + accents[0], ttfont["hmtx"]["uni1E08"][0])
    return ["uni1E08: the missing acute added, from Ć"]


def lower_letters(ttfont, font_key):
    """The letter of RAISED glyphs down to where it stands on its own; the accent stays."""
    lines = []
    for glyph, (plain, rise) in RAISED.get(font_key, {}).items():
        glyphs = ttfont.getGlyphSet()
        contours = _split_contours(_recording(glyphs, glyph))
        lowered = {str(_moved(c, 0, rise)): _moved(c, 0, 0) for c in _split_contours(_recording(glyphs, plain))}
        if sum(str(_moved(c, 0, 0)) in lowered for c in contours) != len(lowered):
            raise ValueError(f"{glyph}: not {plain} raised by {rise}")
        contours = [lowered.get(str(_moved(c, 0, 0)), c) for c in contours]
        _replace_outline(ttfont, glyph, [s for c in contours for s in c], ttfont["hmtx"][glyph][0])
        lines.append(f"{glyph}: its {plain} {rise} lower, as {plain} itself")
    return lines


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
    return remove_specks(ttfont, font_key) + redraw_topbar_d(ttfont, font_key) \
        + centre_dots(ttfont, font_key) + replace_tail_j_dot(ttfont, font_key) \
        + add_ccedilla_acute(ttfont, font_key) + lower_letters(ttfont, font_key) + zero_mark_advance(ttfont, font_key)
