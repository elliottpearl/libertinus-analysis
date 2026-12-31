# font_patching_gravecircumflex.py
"""
Stage 9-, last: the grave of Ầ Ề Ồ ầ ề ồ (GRAVE_BY_SEMIBOLD, data/precomposed_redraw.py).

Semibold italic has the grave right of the circumflex, the other three styles left of it, and on the capitals it is
the lowercase grave. The grave goes where semibold's own letter has it: its middle as far from the circumflex's middle,
measured across the slant, and its foot as far above the circumflex's foot; then up the slant until the gap is
semibold's (MIN_GAP to WIDE, as in stage 3c). The capitals get semibold's grave, slanted: the low one that the
designer draws beside a circumflex, lower than grave.cap. The lowercase letters keep the drawing of their own.
"""

from data.precomposed_redraw import GRAVE_BY_SEMIBOLD

from .font_patching_accents import SLOPE, _contour_bounds, _middle, _shifted, split_accent
from .font_patching_capaccents import MIN_GAP, RAISE, WIDE, _flat, _gap
from .font_patching_dotoutlines import _replay, _write
from .font_source import open_original


def _two(cmap, glyphset, char):
    """(letter, circumflex, grave): the grave has the higher foot."""
    letter, accents = split_accent(cmap, glyphset, char)
    if len(accents) != 2:
        raise ValueError(f"{char}: {len(accents)} accents, not a circumflex and a grave")
    return letter, *sorted(accents, key=lambda c: _contour_bounds([c])[1])


def patch_circumflex_graves(ttfont, font_key):
    """Returns report lines."""
    chars = GRAVE_BY_SEMIBOLD.get(font_key, "")
    if not chars:
        return []
    cmap, glyphset, slope = ttfont.getBestCmap(), ttfont.getGlyphSet(), SLOPE[font_key]
    semibold = open_original("semibold")
    report, drawn = [], {}
    for char in chars:
        _, model_low, model_high = _two(semibold.getBestCmap(), semibold.getGlyphSet(), char)
        letter, low, old = _two(cmap, glyphset, char)
        new = [(op, tuple((round(x + slope * y), y) for x, y in points)) for op, points in model_high] if char.isupper() else old
        foot = lambda c: _contour_bounds([c])[1]
        dy = round(foot(low) + foot(model_high) - foot(model_low) - foot(new))
        distance = _middle([model_high], 0) - _middle([model_low], 0)
        placed = _shifted(new, 0, dy)
        placed = _shifted(placed, round(_middle([low], slope) + distance - _middle([placed], slope)), 0)
        want, rise = min(max(_gap(model_low, model_high), MIN_GAP), WIDE), 0
        while _gap(low, _shifted(placed, round(rise * slope), rise)) < want - 0.5 and rise < RAISE:
            rise += 1
        placed = _shifted(placed, round(rise * slope), rise)
        drawn[cmap[ord(char)]] = [*letter, low, placed]
        report.append(f"grave by semibold: {char} {cmap[ord(char)]} {_middle([old], slope) - _middle([low], slope):+.0f} -> "
                      f"{_middle([placed], slope) - _middle([low], slope):+.0f} from the circumflex, raised {rise}, gap {_gap(low, placed):.0f}")
    for name, contours in drawn.items():
        _write(ttfont, name, lambda pen, contours=contours: [_replay(c)(pen) for c in contours])
    return report
