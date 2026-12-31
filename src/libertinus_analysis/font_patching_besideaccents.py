# font_patching_besideaccents.py
"""
Stage 9-, last: a second accent beside the first (BESIDE_WEIGHT, BESIDE_AS, BESIDE_DOT, data/precomposed_redraw.py; empty
tables change nothing). In this order:

    BESIDE_WEIGHT  the small acute and grave that the designer draws beside a circumflex or in a breve, on the capitals of the
                   semibold styles. Stage 3c, which makes the capital accents heavier, finds only the full-size drawings. Semibold's
                   small drawing is pushed outward until it has the light style's share of the single accent's ink; semibold italic
                   has it slanted, as in stage 3c. Foot and middle stay; then the accent rises along the slant until
                   the gap is as before (MIN_GAP to WIDE).
    BESIDE_DRAWING the second accent gets the drawing it has alone on the plain letter; its foot and middle stay.
    BESIDE_LEVEL   the feet of both accents go to the heights of a sister letter's, along the slant.
    BESIDE_AS      the second accent stands as far from the first, across the slant and in height, as in a sister letter.
    BESIDE_OVER    the same, sideways only; or a number, the distance itself: 0 is on the first accent's middle along the slant. Then
                   the second accent rises along the slant if it would be nearer than MIN_GAP.
    BESIDE_RISE    the second accent rises along the slant until the gap is the one given.
    BESIDE_FOOT    the foot of the second accent goes to the given height above the first's, along the slant.
    BESIDE_FIRST   both accents move along the slant until the first is as high as it is alone; the gap stays.
    BESIDE_DOT     the foot of the dot goes to the height of the single dot of the plain letter (Ṡ ṡ); then the dot moves sideways,
                   left of the acute, until the gap is the one given.
"""

from data.precomposed_redraw import BESIDE_AS, BESIDE_DOT, BESIDE_DRAWING, BESIDE_FIRST, BESIDE_FOOT, BESIDE_LEVEL, BESIDE_OVER, BESIDE_RISE, BESIDE_WEIGHT

from .font_patching_accents import SLOPE, _contour_bounds, _middle, _shifted, dot_distance, split_accent, split_dot
from .font_patching_addmarks import _recording
from .font_patching_capaccents import MIN_GAP, RAISE, WIDE, _gap, _on
from .font_patching_dotoutlines import _replay, _write
from .font_patching_semibold_marks import LIGHT, ink, to_ink, transformed
from .font_source import open_original

REACH = 80   # units the dot may move sideways


def _foot(contour):
    return _contour_bounds([contour])[1]


def _two(ttfont, char):
    """(letter contours, first accent, second accent): the second has the higher foot."""
    letter, accents = split_accent(ttfont.getBestCmap(), ttfont.getGlyphSet(), char)
    if len(accents) != 2:
        raise ValueError(f"{char}: {len(accents)} accent outlines, not 2")
    return letter, *sorted(accents, key=_foot)


def _draw(ttfont, char, contours):
    _write(ttfont, ttfont.getBestCmap()[ord(char)], lambda pen: [_replay(c)(pen) for c in contours])


def _heavier(ttfont, font_key, char, single, model):
    slope = SLOPE[font_key]
    light, semibold = open_original(LIGHT[font_key]), open_original("semibold")
    letter, low, old = _two(ttfont, char)
    share = ink(_two(light, model)[2]) / ink(_recording(light.getGlyphSet(), single))
    drawing = _two(semibold, char)[2]
    if slope:
        drawing = transformed(drawing, 1, slope, 1)
    new = _on(to_ink(drawing, share * ink(_recording(ttfont.getGlyphSet(), single))), old, slope)
    before, rise = _gap(low, old), 0
    want = min(max(before, MIN_GAP), WIDE)
    while _gap(low, _shifted(new, round(rise * slope), rise)) < want - 0.5 and rise < RAISE:
        rise += 1
    new = _shifted(new, round(rise * slope), rise)
    _draw(ttfont, char, [*letter, low, new])
    return f"beside, weight: {char} ink {ink(old):.0f} -> {ink(new):.0f}, {share:.2f} of {single}'s; raised {rise}, gap {before:.0f} -> {_gap(low, new):.0f}"


def _as_sister(ttfont, font_key, char, sister, sideways=False):
    slope, model, model_slope = SLOPE[font_key], ttfont, SLOPE[font_key]
    wanted = sister if isinstance(sister, int) else None
    if wanted is not None:
        sister = char
    if isinstance(sister, tuple):
        sister, style = sister
        model, model_slope = open_original(style), SLOPE[style]
    letter, low, old = _two(ttfont, char)
    _, model_low, model_high = _two(model, sister)
    new = old if sideways else _shifted(old, 0, round(_foot(low) + _foot(model_high) - _foot(model_low) - _foot(old)))
    offset = _middle([model_high], model_slope) - _middle([model_low], model_slope) if wanted is None else wanted
    new = _shifted(new, round(_middle([low], slope) + offset - _middle([new], slope)), 0)
    if wanted is not None:
        flat, rise = new, 0
        while _gap(low, new) < MIN_GAP - 0.5 and rise < RAISE:
            rise += 1
            new = _shifted(flat, round(rise * slope), rise)
    if _gap(low, new) < MIN_GAP - 0.5:
        raise ValueError(f"{font_key} {char}: gap {_gap(low, new):.0f} with the distance of {sister}")
    _draw(ttfont, char, [*letter, low, new])
    return (f"beside, {'at' if wanted is not None else 'as'} {sister if wanted is None else wanted}: {char} {_middle([old], slope) - _middle([low], slope):+.0f} -> {offset:+.0f} from the first accent, "
            f"foot {_foot(old):.0f} -> {_foot(new):.0f}, gap {_gap(low, old):.0f} -> {_gap(low, new):.0f}")


def _rise(ttfont, font_key, char, gap):
    letter, low, old = _two(ttfont, char)
    before, rise = _gap(low, old), 0
    while _gap(low, _shifted(old, round(rise * SLOPE[font_key]), rise)) < gap - 0.5 and rise < RAISE:
        rise += 1
    new = _shifted(old, round(rise * SLOPE[font_key]), rise)
    _draw(ttfont, char, [*letter, low, new])
    return f"beside, rise: {char} {rise}, foot {_foot(old) - _foot(low):.0f} -> {_foot(new) - _foot(low):.0f} above the first's, gap {before:.0f} -> {_gap(low, new):.0f}"


def _to_foot(contour, foot, slope):
    dy = round(foot - _foot(contour))
    return _shifted(contour, round(dy * slope), dy)


def _own_drawing(ttfont, font_key, char, plain):
    slope = SLOPE[font_key]
    letter, low, old = _two(ttfont, char)
    single, = split_accent(ttfont.getBestCmap(), ttfont.getGlyphSet(), plain)[1]
    new = _to_foot(single, _foot(old), slope)
    new = _shifted(new, round(_middle([old], slope) - _middle([new], slope)), 0)
    _draw(ttfont, char, [*letter, low, new])
    size = lambda c: "{2:.0f}x{3:.0f}".format(0, 0, *(b - a for a, b in zip(_contour_bounds([c])[:2], _contour_bounds([c])[2:])))
    return f"beside, drawing: {char} as {plain}, {size(old)} -> {size(new)}"


def _level(ttfont, font_key, char, sister):
    slope = SLOPE[font_key]
    letter, low, high = _two(ttfont, char)
    new = [_to_foot(c, _foot(model), slope) for c, model in zip((low, high), _two(ttfont, sister)[1:])]
    _draw(ttfont, char, [*letter, *new])
    return f"beside, level: {char} as {sister}, feet {_foot(low):.0f} {_foot(high):.0f} -> {_foot(new[0]):.0f} {_foot(new[1]):.0f}"


def _set_foot(ttfont, font_key, char, height):
    letter, low, old = _two(ttfont, char)
    new = _to_foot(old, _foot(low) + height, SLOPE[font_key])
    if _gap(low, new) < MIN_GAP - 0.5:
        raise ValueError(f"{font_key} {char}: gap {_gap(low, new):.0f} at {height}")
    _draw(ttfont, char, [*letter, low, new])
    return f"beside, foot: {char} {_foot(old) - _foot(low):.0f} -> {height} above the first's, gap {_gap(low, old):.0f} -> {_gap(low, new):.0f}"


def _first_as_alone(ttfont, font_key, char, plain):
    letter, *accents = _two(ttfont, char)
    single, = split_accent(ttfont.getBestCmap(), ttfont.getGlyphSet(), plain)[1]
    size = lambda c: [b - a for a, b in zip(_contour_bounds([c])[:2], _contour_bounds([c])[2:])]
    first = min(accents, key=lambda c: sum(abs(a - b) for a, b in zip(size(c), size(single))))     # Ṥ: the dot can be the lower one
    dy = round(_foot(single) - _foot(first))
    _draw(ttfont, char, [*letter, *(_shifted(c, round(dy * SLOPE[font_key]), dy) for c in accents)])
    return f"beside, first: {char} both {dy:+d}, the first as on {plain}, foot {_foot(first):.0f} -> {_foot(first) + dy:.0f}"


def _level_dot(ttfont, font_key, char, plain, gap):
    slope, cmap, glyphset = SLOPE[font_key], ttfont.getBestCmap(), ttfont.getGlyphSet()
    others, old = split_dot(cmap, glyphset, char)
    _, single = split_dot(cmap, glyphset, plain)
    acute = max(others, key=_foot)
    dy = round(_foot(single) - _foot(old))
    base = round(slope * dy)
    # from the left; the last place where the gap is not yet less than wanted
    fits = [dx for dx in range(-REACH, REACH + 1) if dot_distance([acute], _shifted(old, base + dx, dy)) >= gap
            and _middle([old], slope) + dx < _middle([acute], slope)]
    if not fits or max(fits) == REACH:
        raise ValueError(f"{font_key} {char}: no place for the dot")
    dx = max(fits)
    new = _shifted(old, base + dx, dy)
    _draw(ttfont, char, others + [new])
    return (f"beside, dot: {char} foot {_foot(old):.0f} -> {_foot(new):.0f}, sideways {dx:+d}, "
            f"gap {dot_distance([acute], old)} -> {dot_distance([acute], new)}")


def patch_beside_accents(ttfont, font_key):
    """Returns report lines."""
    report = [_heavier(ttfont, font_key, char, single, model)
              for letters, single, model in BESIDE_WEIGHT.get(font_key, ()) for char in letters]
    report += [_own_drawing(ttfont, font_key, char, plain) for char, plain in BESIDE_DRAWING.items()]
    report += [_level(ttfont, font_key, char, sister) for char, sister in BESIDE_LEVEL.items()]
    report += [_as_sister(ttfont, font_key, char, sister) for char, sister in BESIDE_AS.get(font_key, {}).items()]
    report += [_as_sister(ttfont, font_key, char, sister, sideways=True) for char, sister in BESIDE_OVER.get(font_key, {}).items()]
    report += [_rise(ttfont, font_key, char, gap) for char, gap in BESIDE_RISE.get(font_key, {}).items()]
    report += [_set_foot(ttfont, font_key, char, height) for char, height in BESIDE_FOOT.get(font_key, {}).items()]
    report += [_first_as_alone(ttfont, font_key, char, plain) for char, plain in BESIDE_FIRST.get(font_key, {}).items()]
    return report + [_level_dot(ttfont, font_key, char, plain, gap) for char, (plain, gap) in BESIDE_DOT.items()]
