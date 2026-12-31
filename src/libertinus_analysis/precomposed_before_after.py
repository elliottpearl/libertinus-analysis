# precomposed_before_after.py
"""
How far the patch moved each accent of a precomposed letter: the designer's glyph (released OTF) against what the
patched font shows for the same character. Used by precomposed_redraw_report.py for the letters with nothing open.

Both sides are shaped with HarfBuzz, so a letter that ccmp splits is measured as the glyphs that stack it. In each
font the contours of the letter are told from those of its accents: by an exact copy of the plain letter where there
is one, otherwise by what lies wholly beyond the plain letter. With two accents on one side, the contours are shared
out by the number and the size of the parts of each mark. Where the number does not fit, as in an accent joined to the
letter or to the other accent, or drawn in more parts, there is no measurement.

An accent's move is measured from the letter, so that a letter that moves as a whole counts as unmoved: dx at the
middle of the accent's box, across the slant in the italics; dy at the edge next to the letter. Positive is right and
up. A move is approximate where the accent or the letter is not the same drawing in both fonts.
"""

import unicodedata
from itertools import combinations

from .font_patching_capmarks import _contours
from .precomposed_redraw_report import CGJ, _find_all, _ink_bounds, _other_form, _side


class Move:
    """One accent: dx, dy (None if it cannot be measured, as when it is joined to the letter), approx."""

    def __init__(self, char, dx=None, dy=None, approx=False):
        self.char, self.dx, self.dy, self.approx = char, dx, dy, approx

    @property
    def size(self):
        return 0 if self.dx is None else max(abs(self.dx), abs(self.dy))


def _shown(style, char):
    """The contours of the character as the font shows it, in one coordinate system."""
    return [[(x + dx, y + dy) for x, y in contour]
            for name, dx, dy in style.shape(char) for contour in _contours(style.glyphset, name)]


def _take(part, whole):
    """The contours of `whole` that an exact copy of `part` covers, or None."""
    for tx, ty in _find_all(part, whole):
        taken = []
        for points in part:
            taken.append(next(i for i, other in enumerate(whole) if i not in taken and len(other) == len(points)
                              and all(abs(b[0] - a[0] - tx) <= 1.01 and abs(b[1] - a[1] - ty) <= 1.01
                                      for a, b in zip(points, other))))
        return taken
    return None


def _split(style, char, base_names, bounds):
    """(contours of the letter, contours of the accents)."""
    whole = _shown(style, char)
    for name in base_names:
        if name in style.glyphset:
            taken = _take(_contours(style.glyphset, name), whole)
            if taken:
                return ([whole[i] for i in taken], [c for i, c in enumerate(whole) if i not in taken])
    low, high = bounds
    accents = [c for c in whole if min(y for _, y in c) >= high - 5 or max(y for _, y in c) <= low + 5]
    return [c for c in whole if c not in accents], accents


def _parts(style, contours):
    """The (width, height) of each contour, sorted; width across the slant."""
    boxes = [style._box([c], 0, 0) for c in contours]
    return sorted((right - left, high - low) for _, low, high, left, right in boxes)


def _sizes(style, mark_name):
    """The parts of the mark's forms, ordinary and capital."""
    return [_parts(style, contours) for name in (mark_name, _other_form(mark_name))
            if name in style.glyphset and (contours := _contours(style.glyphset, name))]


def _share(style, contours, marks, outward):
    """The contours of each mark, in order from the letter outward, or None if their number does not fit."""
    if len(marks) == 1:
        return [contours] if len(contours) in {len(parts) for parts in _sizes(style, marks[0])} else None
    if len(marks) != 2:
        return None
    best = None
    first, second = (_sizes(style, m) for m in marks)
    for n in {len(parts) for parts in first}:
        for chosen in combinations(range(len(contours)), n):
            groups = [[contours[i] for i in chosen], [c for i, c in enumerate(contours) if i not in chosen]]
            if not groups[1]:
                continue
            misfit = 0
            for group, sizes in zip(groups, (first, second)):
                fits = [sum(abs(w - v) + abs(h - g) for (w, h), (v, g) in zip(_parts(style, group), parts))
                        for parts in sizes if len(parts) == len(group)]
                if not fits:
                    break
                misfit += min(fits)
            else:
                middles = [sum(style._box(g, 0, 0)[1:3]) * outward for g in groups]
                misfit += middles[0] > middles[1]   # only a tie-break: a second accent beside the first can be the lower
                if best is None or misfit < best[0]:
                    best = (misfit, groups)
    return best and best[1]


def same_drawing(released, patched, char):
    """Whether the whole glyph is the same drawing in both fonts, moved at most as a whole."""
    one, two = _shown(released, char), _shown(patched, char)
    return len(one) == len(two) and bool(_find_all(one, two))


def moves(released, patched, cp, text):
    """[Move] for the accents of the letter, in decomposition order (text: the letter and its accents)."""
    char = chr(cp)
    if same_drawing(released, patched, char):
        return [Move(mark, 0, 0) for mark in text[1:]]
    unknown = [Move(mark) for mark in text[1:]]
    shaped = [g for g in patched.shape(text[0] + chr(CGJ) + text[1:])
              if g[0] in patched.glyphset and _contours(patched.glyphset, g[0])]
    if len(shaped) != len(text):
        return unknown
    base = shaped[0][0]
    names = [base, released.cmap.get(ord(text[0]))]
    _, low, _, high = _ink_bounds(patched.glyphset, base)
    sides = [_split(style, char, [n for n in names if n], (low, high)) for style in (released, patched)]
    if not all(letter and accents for letter, accents in sides):
        return unknown

    # Where the letter went, as a whole.
    (letter0, accents0), (letter1, accents1) = sides
    exact = _find_all(letter0, letter1) if len(letter0) == len(letter1) else []
    if exact:
        lx, ly = exact[0]
    else:
        lx, ly = patched._box(letter1, 0, 0)[0] - released._box(letter0, 0, 0)[0], 0
    out = {}
    for side in ("above", "below"):
        marks = [(i, name) for i, (mark, (name, *_)) in enumerate(zip(text[1:], shaped[1:]))
                 if _side(mark) == side and unicodedata.combining(mark) not in (202, 216)]
        if not marks:
            continue
        found = []
        for style, letter, accents in ((released, letter0, accents0), (patched, letter1, accents1)):
            _, b0, b1, *_ = style._box(letter, 0, 0)
            here = [c for c in accents
                    if (sum(style._box([c], 0, 0)[1:3]) > b0 + b1) == (side == "above")]
            found.append(_share(style, here, [name for _, name in marks], 1 if side == "above" else -1))
        if None in found:
            continue
        for (i, _), before, after in zip(marks, *found):
            x0, low0, high0, *_ = released._box(before, 0, 0)
            x1, low1, high1, *_ = patched._box(after, 0, 0)
            kept = len(before) == len(after) and bool(_find_all(before, after))
            dy = (low1 - low0 if side == "above" else high1 - high0) - ly
            # lx is a move of the letter along the line; the slant part of ly is taken out with it.
            dx = x1 - x0 - (lx - patched.slope * ly if exact else lx)
            out[i] = Move(text[1 + i], round(dx), round(dy), not (kept and exact))
    return [out.get(i, move) for i, move in enumerate(unknown)]
