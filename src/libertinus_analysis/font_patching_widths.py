"""
Stage 2b (2026-12-24): advance widths (tex/spacing_test_sheet.pdf). Before
the anchor stages, because the italic anchor candidates use the advance width.

1. W has empty space at its right that V, and regular's W, do not have: W_WIDTHS. The
   accented W follow (semibold italic's had semibold's 998 instead of 957).
2. Semibold italic: the accented letters whose space at the right is not the plain letter's
   get the plain letter's, measured on the ink between the baseline and the accents. The
   letter itself is the same drawing in all of them; only the width was wrong. Left alone:
   KEEP, and any letter whose own drawing differs (Ĵ, ǫ).
3. Outlines out of place in the right width, moved: MOVE (semibold italic ṟ 50 too far right,
   italic ṏ 40 too far left).
4. Italic Ǧ Ǩ Ǐ Ǡ Ą Ĵ (rebuild_italic): old drawings of the letter, up to 28 wider or, in Ĵ,
   47 too far left with a shorter tail; rebuilt from the style's own G K I A J, as the
   designer's Ĝ Î Ȧ are, with the accent or ogonek they had.
5. Semibold italic Ĵ: its J had a flat serif, no crossbar and a deeper tail; rebuilt from the
   style's J with circumflex.cap where the patched font sets it on J (J_CIRCUMFLEX).
6. Small capitals (SMALL_CAPS). Semibold italic D had italic's width, 551, around a bolder
   drawing 12 from its left edge: 608, moved 38, so that its stem stands where P's does (594 and 24
   until its serifs were redrawn, 2026-12-25). E in the semibold styles had about 20 more
   space at its right than the other small capitals suggest (the comparison fonts, and the
   light styles): 20 less, and Æ Œ the same space at the right as E.
7. Semibold italic j (2026-12-26, tex/j_f_spacing_test_sheet.pdf): 349, where its own ȷ has 280; it stood 28
   farther from every next letter than i does, unlike the other styles' j. 321; ĵ ǰ follow by 2.
"""

import unicodedata as ud

from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen

from .font_patching_kerning import Gaps
from .font_patching_redraw import _replace_outline

# {style: {glyph: (width in the source, new width)}}
W_WIDTHS = {
    "semibold": {"W": (998, 978), "W.alt": (1088, 1068)},
    "semibold_italic": {"W": (957, 938), "W.alt": (1050, 1039)},
}
J_WIDTH = (349, 321)  # semibold italic
MOVE = {"semibold_italic": ("uni1E5F", "r", -50), "italic": ("uni1E4F", "o", 40)}
# Italic: {glyph: (base letter, width in the source, shift of the accent contours)}. Caron:
# centred where the designer's circumflex is on G and I; on K, half of what the letter loses.
# Ǡ: its dot where Ȧ has it. Ĵ: J moves 47 right, and the accent with it.
REBUILD = {
    "Gcaron": ("G", 687, -15), "uni01E8": ("K", 660, -7), "uni01CF": ("I", 293, -9),
    "uni01E0": ("A", 695, 1), "Jcircumflex": ("J", 367, 47),
}
# A caron beside the letter, and the horns, need their own width.
# {style: {glyph: (width in the source, new width, shift)}}
_E = ("e.sc", "egrave.sc", "eacute.sc", "ecircumflex.sc", "edieresis.sc", "eogonek.sc", "ecaron.sc")
_AE = ("ae.sc", "aeacute.sc", "uni01E3.sc")
SMALL_CAPS = {
    "semibold": {**{n: (564, 544, 0) for n in _E}, **{n: (824, 810, 0) for n in _AE}, "oe.sc": (856, 819, 0)},
    "semibold_italic": {
        **{n: (551, 608, 38) for n in ("d.sc", "eth.sc", "dcaron.sc")}, "dcroat.sc": (569, 608, 38),
        **{n: (539, 519, 0) for n in _E}, **{n: (824, 797, 0) for n in _AE}, "oe.sc": (856, 806, 0),
    },
}
KEEP = "ďľťĽ"
HORN = "\u031b"
MIN_CHANGE = 3  # smaller differences are left
SAME_DRAWING = 2
OGONEK = "ǭ"  # the same drawing; the ogonek reaches above the baseline
BAND = {True: (31, 90), False: (31, 72)}  # Gaps bands: baseline to under the accents


def _sides(g, name, upper):
    low, high = BAND[upper]
    left, right, width = g.profile(name)
    return min(left[low:high]), width - max(right[low:high]), width


def _set(ttfont, name, width, shift=0):
    glyphs = ttfont.getGlyphSet()
    out = RecordingPen()
    record = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(record)
    record.replay(TransformPen(out, (1, 0, 0, 1, shift, 0)))
    _replace_outline(ttfont, name, out.value, width)


J_CIRCUMFLEX = (340, 404, 166)  # width in the source, position of circumflex.cap


def _contours(ttfont, name):
    glyphs = ttfont.getGlyphSet()
    record = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(record)
    out = [[]]
    for segment in record.value:
        out[-1].append(segment)
        if segment[0] == "closePath":
            out.append([])
    return out[:-1]


def _shifted(segments, dx, dy=0):
    return [(op, tuple((x + dx, y + dy) for x, y in points)) for op, points in segments]


def compose(ttfont, name, base, accents, dx, dy=0):
    """Redraw `name` as the base letter, in its width, with the contours `accents` shifted."""
    outline = [s for contour in _contours(ttfont, base) for s in contour]
    outline += [s for contour in accents for s in _shifted(contour, dx, dy)]
    _replace_outline(ttfont, name, outline, ttfont["hmtx"].metrics[base][0])


def _a_ogonek(ttfont):
    """Italic Ą: A, with the ogonek of the old Ą (part of its outline) under the right foot."""
    old, a = _contours(ttfont, "Aogonek")[0], _contours(ttfont, "A")
    ogonek, foot = old[36:43], a[0][12]
    if old[35] != ("lineTo", ((593, 1),)) or ogonek[-1][1][-1] != (686, -1) or foot[1][-1] != (662, -2) or a[0][11][1][-1] != (549, 0):
        raise ValueError("Aogonek or A: not the outline of the source")
    a[0][12:13] = [("lineTo", ((566, 0),)), *_shifted(ogonek, -27, -1), ("lineTo", ((662, -2),))]
    _replace_outline(ttfont, "Aogonek", [s for contour in a for s in contour], ttfont["hmtx"].metrics["A"][0])


def rebuild_italic(ttfont):
    metrics = ttfont["hmtx"].metrics
    lines = []
    for name, (base, width, dx) in REBUILD.items():
        if metrics[name][0] != width:
            raise ValueError(f"{name}: width {metrics[name][0]}, expected {width}")
        accents = _contours(ttfont, name)[len(_contours(ttfont, base)):]
        if not accents:
            raise ValueError(f"{name}: no accent contours")
        compose(ttfont, name, base, accents, dx)
        lines.append(f"{name}: rebuilt from {base}, width {width} -> {metrics[name][0]}")
    old = metrics["Aogonek"][0]
    _a_ogonek(ttfont)
    lines.append(f"Aogonek: rebuilt from A, width {old} -> {metrics['Aogonek'][0]}")
    return lines


def _shift_anchors(ttfont, name, shift, lookup_index):
    for st in ttfont["GPOS"].table.LookupList.Lookup[lookup_index].SubTable:
        st = getattr(st, "ExtSubTable", st)
        if name in st.BaseCoverage.glyphs:
            for anchor in st.BaseArray.BaseRecord[st.BaseCoverage.glyphs.index(name)].BaseAnchor:
                if anchor is not None:
                    anchor.XCoordinate += shift


def _move(ttfont, style, lookup_index):
    """A glyph of MOVE, and its base anchors, to where the plain letter stands."""
    name, base, shift = MOVE[style]
    g = Gaps(ttfont)
    off = round(_sides(g, name, False)[0] - _sides(g, base, False)[0])
    if off != -shift:
        raise ValueError(f"{name}: stands {off} from {base}'s place, expected {-shift}")
    _set(ttfont, name, ttfont["hmtx"].metrics[name][0], shift)
    _shift_anchors(ttfont, name, shift, lookup_index)
    return f"{name}: outline moved {shift}"


def patch_widths(ttfont, style, lookup_index):
    lines = []
    if style in MOVE:
        lines.append(_move(ttfont, style, lookup_index))
    if style == "italic":
        lines += rebuild_italic(ttfont)
    if style not in W_WIDTHS:
        return lines
    metrics = ttfont["hmtx"].metrics
    if style == "semibold_italic":
        width, x, y = J_CIRCUMFLEX
        if metrics["Jcircumflex"][0] != width:
            raise ValueError(f"Jcircumflex: width {metrics['Jcircumflex'][0]}, expected {width}")
        compose(ttfont, "Jcircumflex", "J", _contours(ttfont, "circumflex.cap"), x, y)
        lines.append(f"Jcircumflex: rebuilt from J, width {width} -> {metrics['Jcircumflex'][0]}")
    narrower = {**W_WIDTHS[style], **({"j": J_WIDTH} if style == "semibold_italic" else {})}
    for name, (old, new) in narrower.items():
        if metrics[name][0] != old:
            raise ValueError(f"{name}: width {metrics[name][0]}, expected {old}")
        _set(ttfont, name, new)
        lines.append(f"{name}: width {old} -> {new}")
    for name, (old, new, shift) in SMALL_CAPS[style].items():
        if metrics[name][0] != old:
            raise ValueError(f"{name}: width {metrics[name][0]}, expected {old}")
        _set(ttfont, name, new, shift)
        _shift_anchors(ttfont, name, shift, lookup_index)
    lines.append(f"small capitals, width: {', '.join(f'{n} {o}->{w}' for n, (o, w, _) in SMALL_CAPS[style].items())}")

    g = Gaps(ttfont)
    changed = []
    for code, name in sorted(g.cmap.items()):
        d = ud.normalize("NFD", chr(code))
        if not (0xC0 <= code < 0x250 or 0x1E00 <= code < 0x1F00) or len(d) < 2 or not d[0].isascii():
            continue
        if chr(code) in KEEP or HORN in d or (style == "semibold" and d[0] != "W"):
            continue
        upper = d[0].isupper()
        base = g.cmap[ord("ǫ" if chr(code) in OGONEK else d[0])]
        (left, right, width), (left0, right0, width0) = _sides(g, name, upper), _sides(g, base, upper)
        ink, ink0 = width - left - right, width0 - left0 - right0
        extra = round(right - right0)
        if abs(extra) >= MIN_CHANGE and (abs(ink - ink0) <= SAME_DRAWING or chr(code) in OGONEK):
            old = metrics[name][0]
            _set(ttfont, name, old - extra)
            changed.append(f"{chr(code)} {old}->{old - extra}")
    lines.append(f"width as the plain letter, {len(changed)}: {', '.join(changed)}")
    return lines
