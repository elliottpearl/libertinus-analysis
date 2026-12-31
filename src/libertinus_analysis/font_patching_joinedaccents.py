# font_patching_joinedaccents.py
"""
Stage 9-, last: letters whose two accents the designer drew as one outline (JOINED, data/precomposed_redraw.py).
raise_touching_accents (stage 3c) separates accents that touch, but needs two outlines.

The joined outline is replaced by the plain letter's accent, where the plain letter has it, and the upper accent of
a sister letter in the same style. The upper one stands as far from the lower as in the model: its middle across the
slant, and its foot. Then it rises along the slant until the gap is the model's (MIN_GAP to WIDE, as in stage 3c).
"""

from data.precomposed_redraw import JOINED

from .accent_pairs import MIN_GAP, WIDE, _foot, _gap, raise_to_gap, split_accents
from .font_patching_accents import SLOPE, _contour_bounds, _middle, _shifted
from .font_patching_dotoutlines import _replay, _write
from .font_source import open_original


def patch_joined_accents(ttfont, font_key):
    """Returns report lines."""
    slope, report, drawn = SLOPE[font_key], [], {}
    for char, (plain, sister, model_style) in JOINED.get(font_key, {}).items():
        letter, _ = split_accents(ttfont, char, 1)
        _, low = split_accents(ttfont, plain, 1)
        _, sister_low, high = split_accents(ttfont, sister)
        model_low, model_high, model_slope = sister_low, high, slope
        if model_style != font_key:
            _, model_low, model_high = split_accents(open_original(model_style), char)
            model_slope = SLOPE[model_style]
        placed = _shifted(high, 0, round(_foot(low) + _foot(model_high) - _foot(model_low) - _foot(high)))
        distance = _middle([model_high], model_slope) - _middle([model_low], model_slope)
        placed = _shifted(placed, round(_middle([low], slope) + distance - _middle([placed], slope)), 0)
        want = min(max(_gap(model_low, model_high), MIN_GAP), WIDE)
        placed, rise = raise_to_gap(low, placed, want, slope)
        name = ttfont.getBestCmap()[ord(char)]
        drawn[name] = [*letter, low, placed]
        report.append(f"joined accents: {char} {name} separated, upper accent of {sister} {distance:+.0f} from the lower, "
                      f"raised {rise}, gap {_gap(low, placed):.0f}, top {_contour_bounds([placed])[3]:.0f}")
    for name, contours in drawn.items():
        _write(ttfont, name, lambda pen, contours=contours: [_replay(c)(pen) for c in contours])
    return report
