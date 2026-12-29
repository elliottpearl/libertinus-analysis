# font_patching_semibold_marks.py
"""
Heavier combining commas and a redrawn left angle above in the semibold
styles, stage 3b of the patching pipeline (2026-12-24; drafts at two weights:
tex/semibold_marks_test_sheet.pdf).

    commas  U+0312-U+0315 and U+0326: the designer drew them at the light
            style's weight (0.91-1.05 of its ink). The style's own outline is
            pushed outward evenly until its ink is COMMA_WEIGHT times the light
            style's, as the designer's semibold punctuation comma is. The mark anchors are unchanged.

    corner  U+031A: the designer's semibold outline is another drawing, wider
            than regular's and no heavier. It is replaced by the light style's
            outline, its strokes CORNER_WEIGHT times as thick (as the designer's other
            semibold above marks), placed at the old
            outline's left edge and foot, which its mark anchor is set from.

Since 2026-12-28 also (tex/mark_weight_test_sheet.pdf) every mark that is an accent too, or has a
twin on the other side of the letter, is as much bolder than the light style's as that one:

    tilde   semibold italic, patch_tildes(), before stage 3: U+0303, U+0330 and U+0342 take the taller tilde of
            the precomposed letters (ẽ), and so does Ũ, the one letter with the lower tilde.
    own     U+032C and U+032D (semibold) are the style's own caron and circumflex; U+0334 its tilde;
            U+033A its bridge U+032A turned by half; U+030E (semibold italic) semibold's, slanted.
    twins   TWINS: pushed outward to the light style's ink times the twin's ratio. The tie bar and
            the other double marks, half rings, x, arrowheads and left angle below, grave and acute below.
    small   (tex/small_marks_test_sheet.pdf) the voicing sign ˬ U+02EC takes the caron's ratio; the hooks U+0321 and
            U+0322 get HOOK_WEIGHT times the light style's ink, which makes the stroke 41, as in ɖ; U+0338 is the light
            style's long solidus, unthickened, for a drawing of the size of the short one.
    commas  the comma of ș ț ķ ... (COMMA_LETTERS) and the turned comma of ģ, at COMMA_WEIGHT as U+0326: a
            shaper composes s + U+0326, so the mark's weight does not reach them.

Regular, since 2026-12-29: U+032D is U+0302 too, as in the precomposed letters (ḓ ṱ ...); the designer's was lower
and had 13% less ink. In the italic styles the two are alike already.

Each new outline has the old one's middle, so the mark anchors stay. Left as light as in the light style:
tacks, plus, minus, bridge, square, seagull, vertical line below, low lines, stroke overlays, U+0363-036F.
"""

import math

from .font_patching_addmarks import SHIFT, _bounds, _contours, _flat, _area, _recording, _segments, _set_outline, embolden
from .font_patching_dotoutlines import _write
from .font_source import open_original

LIGHT = {"semibold": "regular", "semibold_italic": "italic"}
COMMAS = (0x0312, 0x0313, 0x0314, 0x0315, 0x0326)
CORNER = 0x031A
COMMA_WEIGHT, CORNER_WEIGHT = 1.21, 1.12
CORNER_STROKE = 42.5   # regular's U+031A: stem 44, bar 41


def ink(recording):
    return abs(sum(_area(_flat(s, 16)) for s in _segments(recording)))


def patch_semibold_marks(ttfont, font_key, weight=None):
    """Redraw the marks; weight replaces both weights (for the test sheet). Returns a report."""
    if font_key not in LIGHT:
        return []
    comma_weight, corner_weight = weight or COMMA_WEIGHT, weight or CORNER_WEIGHT
    light = open_original(LIGHT[font_key])
    light_glyphs, light_cmap = light.getGlyphSet(), light.getBestCmap()
    glyphs, cmap = ttfont.getGlyphSet(), ttfont.getBestCmap()
    lines = []
    for cp in COMMAS:
        name = cmap[cp]
        own = _recording(glyphs, name)
        want = comma_weight * ink(_recording(light_glyphs, light_cmap[cp]))
        low, high = 0.0, 20.0
        for _ in range(30):
            mid = (low + high) / 2
            low, high = (mid, high) if ink(embolden(own, mid)) < want else (low, mid)
        before = ink(own)
        if low > 0.05:
            _set_outline(ttfont, name, embolden(own, low))
        lines.append(f"semibold marks: {name} pushed out {low:.1f}, ink {before:.0f} -> {want:.0f}")

    name = cmap[CORNER]
    old = _bounds(_recording(glyphs, name))
    new = embolden(_recording(light_glyphs, light_cmap[CORNER]), CORNER_STROKE * (corner_weight - 1) / 2)
    bounds = _bounds(new)
    _set_outline(ttfont, name, new, old[0] - bounds[0], old[1] - bounds[1])
    lines.append(f"semibold marks: {name} from {LIGHT[font_key]}, stroke x{corner_weight}; "
                 f"width {old[2] - old[0]:.0f} -> {bounds[2] - bounds[0]:.0f}")
    return lines


# ------------------------------------------------------------
# Marks as heavy as their twins (2026-12-28)
# ------------------------------------------------------------
# mark: the mark whose heavy / light ink ratio it takes
TWINS = {
    0x0361: 0x0311, 0x035C: 0x0306, 0x035D: 0x0306, 0x0360: 0x0303,
    0x0316: 0x0300, 0x0317: 0x0301, 0x031C: 0x0351, 0x0339: 0x0357, 0x0349: 0x031A,
    0x0353: 0x033D, 0x0354: 0x0350, 0x0355: 0x0350, 0x0356: 0x0350,
}
VOICING, CARON = 0x02EC, 0x030C   # ˬ is a spacing letter: place() would take its width
HOOKS, HOOK_WEIGHT = (0x0321, 0x0322), 1.12
LONG_SOLIDUS = 0x0338
SEMIBOLD_ITALIC_SLANT = math.tan(math.radians(11.5))
COMMA_LETTERS = "ȘșȚțĢĶķĻļŅņŖŗḐḑ"
COMMA_SMALL_CAPS = ("uni0219.sc", "uni021B.sc")


def _outline(font, codepoint):
    return _recording(font.getGlyphSet(), font.getBestCmap()[codepoint])


def transformed(recording, a, b, d):
    """x' = a x + b y, y' = d y."""
    return [(op, tuple((a * x + b * y, d * y) for x, y in points)) for op, points in recording]


def to_ink(recording, want):
    """Push the outline outward until it has the ink wanted."""
    low, high = 0.0, 20.0
    for _ in range(30):
        mid = (low + high) / 2
        low, high = (mid, high) if ink(embolden(recording, mid)) < want else (low, mid)
    return embolden(recording, low)


def place(ttfont, codepoint, new, top=None, foot=None):
    """Give the mark a new outline on the old one's middle; at a given top or foot, else at its middle height."""
    outline = _outline(ttfont, codepoint)
    old, box = _bounds(outline), _bounds(new)
    dy = (old[1] + old[3] - box[1] - box[3]) / 2
    if top is not None:
        dy = top - box[3]
    if foot is not None:
        dy = foot - box[1]
    _set_outline(ttfont, ttfont.getBestCmap()[codepoint], new, (old[0] + old[2] - box[0] - box[2]) / 2, dy)
    return f"semibold marks: U+{codepoint:04X} ink {ink(outline):.0f} -> {ink(new):.0f}"


def _highest(recording):
    return max(_contours(recording), key=lambda contour: _bounds(contour)[1])


def _replace_contour(ttfont, name, old, new):
    contours = [new if c == old else c for c in _contours(_recording(ttfont.getGlyphSet(), name))]

    def draw(pen):
        for contour in contours:
            for op, points in contour:
                getattr(pen, op)(*points)
    _write(ttfont, name, draw)


def patch_tildes(ttfont, font_key):
    """Semibold italic: one tilde, that of the precomposed letters. Before stage 3, which copies U+0303."""
    if font_key != "semibold_italic":
        return []
    tilde = _highest(_outline(ttfont, ord("ẽ")))
    lines = [place(ttfont, 0x0303, tilde, foot=_bounds(_outline(ttfont, 0x0303))[1]),
             place(ttfont, 0x0330, tilde, top=_bounds(_outline(ttfont, 0x0330))[3]),
             place(ttfont, 0x0342, tilde, foot=_bounds(_outline(ttfont, 0x0342))[1])]   # as the designer's ᾶ ῆ ῶ (115)
    old, new = _highest(_outline(ttfont, ord("Ũ"))), _highest(_outline(ttfont, ord("Ñ")))
    a, b = _bounds(old), _bounds(new)
    dx = round((a[0] + a[2] - b[0] - b[2]) / 2)
    _replace_contour(ttfont, ttfont.getBestCmap()[ord("Ũ")], old, [(op, tuple((x + dx, y) for x, y in p)) for op, p in new])
    return lines + [f"semibold marks: Ũ, tilde {a[3] - a[1]:.0f} high -> {b[3] - b[1]:.0f}, as Ñ"]


def patch_twin_weights(ttfont, font_key):
    """The second half of stage 3b. Returns a report."""
    if font_key == "regular":
        return [place(ttfont, 0x032D, _outline(ttfont, 0x0302), top=-82)]   # the top it had
    if font_key not in LIGHT:
        return []
    light = open_original(LIGHT[font_key])
    ratio = {cp: ink(_outline(ttfont, twin)) / ink(_outline(light, twin)) for cp, twin in TWINS.items()}
    lines = []
    if font_key == "semibold":
        lines.append(place(ttfont, 0x032C, _outline(ttfont, 0x030C), foot=-220))   # as semibold italic's
        lines.append(place(ttfont, 0x032D, _outline(ttfont, 0x0302), top=-82))     # the top it had
    else:
        double_line = _outline(open_original("semibold"), 0x030E)
        lines.append(place(ttfont, 0x030E, transformed(double_line, 1, SEMIBOLD_ITALIC_SLANT, 1)))
    lines.append(place(ttfont, 0x0334, _outline(ttfont, 0x0303)))
    lines.append(place(ttfont, 0x033A, transformed(_outline(ttfont, 0x032A), -1, 0, -1)))   # a half turn keeps the slant
    for cp in TWINS:
        lines.append(place(ttfont, cp, to_ink(_outline(ttfont, cp), ratio[cp] * ink(_outline(light, cp)))))
    voicing = _outline(ttfont, VOICING)
    want = ink(_outline(ttfont, CARON)) / ink(_outline(light, CARON)) * ink(_outline(light, VOICING))
    _replace_contour(ttfont, ttfont.getBestCmap()[VOICING], _contours(voicing)[0], to_ink(voicing, want))
    lines.append(f"semibold marks: U+02EC ink {ink(voicing):.0f} -> {want:.0f}")
    for cp in HOOKS:
        lines.append(place(ttfont, cp, to_ink(_outline(ttfont, cp), HOOK_WEIGHT * ink(_outline(light, cp)))))
    _set_outline(ttfont, ttfont.getBestCmap()[LONG_SOLIDUS], _outline(light, LONG_SOLIDUS),
                 SHIFT if font_key == "semibold_italic" else 0, 0)   # placed as stage 3 places U+0337
    lines.append(f"semibold marks: U+0338 from {LIGHT[font_key]}")

    # The comma's weight is measured against U+0326 of the light style, whose drawing the letters have.
    cmap, want = ttfont.getBestCmap(), COMMA_WEIGHT * ink(_outline(light, 0x0326))
    for name in [cmap[ord(c)] for c in COMMA_LETTERS] + list(COMMA_SMALL_CAPS):
        commas = [c for c in _contours(_recording(ttfont.getGlyphSet(), name)) if _bounds(c)[3] < 0]
        if len(commas) != 1:
            raise ValueError(f"{name}: {len(commas)} commas below")
        _replace_contour(ttfont, name, commas[0], to_ink(commas[0], want))
    turned = _highest(_outline(ttfont, ord("ģ")))
    _replace_contour(ttfont, cmap[ord("ģ")], turned, to_ink(turned, COMMA_WEIGHT * ink(_highest(_outline(light, ord("ģ"))))))
    return lines + [f"semibold marks: comma of {COMMA_LETTERS} {' '.join(COMMA_SMALL_CAPS)} ink -> {want:.0f}; turned comma of ģ"]
