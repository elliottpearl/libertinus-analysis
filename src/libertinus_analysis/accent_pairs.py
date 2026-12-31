# accent_pairs.py
"""
Two accents on one letter: finding them, and keeping the upper one clear of the lower. Used by stages 3c
(font_patching_capaccents.py) and 9- (font_patching_besideaccents.py, _gravecircumflex.py, _joinedaccents.py).
"""

import math

from .font_patching_accents import _contour_bounds, _outline_points, _shifted, split_accent
from .font_patching_addmarks import _contours

RAISE = 40     # the most an accent rises
MIN_GAP = 14   # where the designer's accents touch (gap 1: semibold Ẳ, semibold italic Ố Ẳ)
WIDE = 30      # a gap this wide need not be kept (semibold italic Ể 70)


def _foot(contour):
    return _contour_bounds([contour])[1]


def _gap(one, two):
    a, b = ([p for c in _contours(r) for p in _outline_points(c)] for r in (one, two))
    return min(math.dist(p, q) for p in a for q in b)


def split_accents(ttfont, char, count=2):
    """(letter contours, *accents), the accent with the lowest foot first; an error if there are not `count`."""
    letter, accents = split_accent(ttfont.getBestCmap(), ttfont.getGlyphSet(), char)
    if len(accents) != count:
        raise ValueError(f"{char}: {len(accents)} accent outlines, not {count}")
    return letter, *sorted(accents, key=_foot)


def raise_to_gap(low, high, want, slope):
    """(high raised along the slant until its gap to low is `want`, the rise). It stops at RAISE, even if the gap is
    smaller there; the caller checks where that matters."""
    raised, rise = high, 0
    while _gap(low, raised) < want - 0.5 and rise < RAISE:
        rise += 1
        raised = _shifted(high, round(rise * slope), rise)
    return raised, rise
