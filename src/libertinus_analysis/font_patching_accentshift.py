# font_patching_accentshift.py
"""
Accents of precomposed letters moved sideways, a stage between 9 and 9a of the
patching pipeline (2026-12-27).

For each letter in SHIFT (data/precomposed_redraw.py), the designer's own accent moves
sideways, across the slant, to where the patched anchors put the same accent on the same
letter. Its drawing and height stay, so that it stays level with the letters that are not
moved (Ī with Ā Ē Ō Ū, Ṭ with Ḥ Ṣ); the letter and its width stay too.

It runs before the stacking anchors (9a), which follow the accent drawn on the letter, the
space after overhangs (9c) and the kerning (9e), which measure it. The place is found by
shaping with the final features (dotless i, capital forms), which stage 10 compiles only
later, so it is measured on a copy of the font in memory that has them.

It raises where the glyph has an anchor on the accent's side that stage 9a will not set
again, since that anchor would have to move with the accent. On a patched font every
distance is 0, except ì ȉ in the roman styles (SHIFT_AS).
"""

from io import BytesIO

from fontTools.ttLib import TTFont

from data.precomposed_redraw import ROMANS, SHIFT, SHIFT_AS
from .font_patching_dotless import DOTLESS
from .font_patching_dotoutlines import _contours, _replay, _write
from .font_patching_gsub import patch_gsub_ccmp
from .font_patching_sortcoverage import sort_mark_to_base_coverage
from .font_patching_stacking import capital_letters, lowercase_letters
from .precomposed_redraw import _contour_bounds
from .precomposed_redraw_report import CGJ, Style, decompose


def accent_dx(style, char, side):
    """How far right the patched anchors put the letter's accent on that side, across the slant."""
    if style.key in ROMANS:
        char = SHIFT_AS.get(char, char)
    (dx,) = [row[2] for row in style.compare(ord(char), decompose(ord(char))).rows if row[1] == side]
    return dx


def shift_accent(style, char, side, dx, ttfont=None, name=None):
    """
    Move the accents on one side of the letter by dx, in ttfont (else style.ttfont). The rest of the glyph stays.
    name: another glyph of the same letter to move instead (its dotless form).
    """
    name, text = name or style.cmap[ord(char)], decompose(ord(char))
    base = style.shape(text[0] + chr(CGJ) + ("\u0302" if side == "above" else "\u0331"))[0][0]
    _, low, _, high = _contour_bounds(list(_contours(style.glyphset, base)))
    contours = [(c, _contour_bounds([c])) for c in _contours(style.glyphset, name)]
    move = [b[1] >= high - 8 if side == "above" else b[3] <= low + 8 for _, b in contours]
    if not any(move):
        raise ValueError(f"{style.key} {char}: no accent {side}")

    def draw(pen):
        for (contour, _), moves in zip(contours, move):
            _replay([(op, tuple((x + dx, y) for x, y in args)) for op, args in contour] if moves else contour)(pen)
    _write(ttfont or style.ttfont, name, draw)


def _finished_copy(ttfont, font_key, lookup_index):
    """A copy of the font with the final GSUB, for shaping."""
    data = BytesIO()
    ttfont.save(data)
    copy = TTFont(BytesIO(data.getvalue()))
    patch_gsub_ccmp(copy, font_key)
    sort_mark_to_base_coverage(copy, lookup_index)
    return copy


def patch_accent_shift(ttfont, font_key, lookup_index):
    """Move the accents that SHIFT lists for the style. Returns report lines."""
    style = Style(font_key, _finished_copy(ttfont, font_key, lookup_index))
    restacked = {letter for letter, _ in lowercase_letters(style.cmap) + capital_letters(style.cmap)}
    report = []
    for letters, styles, side, _ in SHIFT:
        for char in letters if font_key in styles else "":
            name = style.cmap[ord(char)]
            if (2 if side == "below" else 0) in style.anchors.get(name, {}) and not (side == "above" and char in restacked):
                raise ValueError(f"{font_key} {char}: has an anchor {side}, which would have to move with the accent")
            dx = accent_dx(style, char, side)
            if dx:
                shift_accent(style, char, side, dx, ttfont)
                if side == "below" and name in DOTLESS:
                    shift_accent(style, char, side, dx, ttfont, DOTLESS[name])
            report.append(f"accent shift: {char} {name} {side} {dx:+d}")
    return report
