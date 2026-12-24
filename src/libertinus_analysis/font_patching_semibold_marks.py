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
"""

from .font_patching_addmarks import _bounds, _flat, _area, _recording, _segments, _set_outline, embolden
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
