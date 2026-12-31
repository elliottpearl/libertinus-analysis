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

from .accent_pairs import MIN_GAP, WIDE, _foot, _gap, raise_to_gap, split_accents
from .font_patching_accents import SLOPE, _middle, _shifted
from .font_patching_dotoutlines import _replay, _write
from .font_source import open_original


def patch_circumflex_graves(ttfont, font_key):
    """Returns report lines."""
    chars = GRAVE_BY_SEMIBOLD.get(font_key, "")
    if not chars:
        return []
    cmap, slope = ttfont.getBestCmap(), SLOPE[font_key]
    semibold = open_original("semibold")
    report, drawn = [], {}
    for char in chars:
        _, model_low, model_high = split_accents(semibold, char)
        letter, low, old = split_accents(ttfont, char)
        new = [(op, tuple((round(x + slope * y), y) for x, y in points)) for op, points in model_high] if char.isupper() else old
        dy = round(_foot(low) + _foot(model_high) - _foot(model_low) - _foot(new))
        distance = _middle([model_high], 0) - _middle([model_low], 0)
        placed = _shifted(new, 0, dy)
        placed = _shifted(placed, round(_middle([low], slope) + distance - _middle([placed], slope)), 0)
        want = min(max(_gap(model_low, model_high), MIN_GAP), WIDE)
        placed, rise = raise_to_gap(low, placed, want, slope)
        drawn[cmap[ord(char)]] = [*letter, low, placed]
        report.append(f"grave by semibold: {char} {cmap[ord(char)]} {_middle([old], slope) - _middle([low], slope):+.0f} -> "
                      f"{_middle([placed], slope) - _middle([low], slope):+.0f} from the circumflex, raised {rise}, gap {_gap(low, placed):.0f}")
    for name, contours in drawn.items():
        _write(ttfont, name, lambda pen, contours=contours: [_replay(c)(pen) for c in contours])
    return report
