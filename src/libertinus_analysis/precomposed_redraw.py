# precomposed_redraw.py
"""
Redraw precomposed letters so that their accent sits where the patched anchors
put it. NOT a stage of the patch: run_precomposed_redraw_report.py uses it to
build test fonts (fonts/*-patch-redrawn.otf) for review.

For each letter in data/precomposed_redraw.py: the letter is decomposed and
shaped with the font's own features (precomposed_redraw_report.Style), which
gives the accent's glyph (the capital form after an ascender) and its place.
The precomposed glyph keeps its letter's contours and its advance; its other
contours, the old accent, are replaced by the shaped accent's outline.

It is deliberately strict: it raises where the letter is not an exact copy of
its base glyph, where there is more than one accent, or where the glyph has an
above anchor of its own (which would have to move with the accent).

If it becomes a stage, it must run after GSUB is rebuilt (stage 10), since it
shapes with the final anchors and ccmp, and before hinting (stage 12), since
the redrawn glyphs have no hints.
"""

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from data.precomposed_redraw import REDRAW
from .config import ROOT
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_capmarks import _contours as _points
from .font_patching_dotoutlines import _contours, _replay, _write
from .precomposed_redraw_report import CGJ, STYLES, Style, _find_all, decompose


def _bounds(draw):
    pen = BoundsPen(None)
    draw(pen)
    return pen.bounds


def _split(style, name, base_name):
    """(letter contours, other contours, (tx, ty)) of a precomposed glyph, as recorded pen operations."""
    whole = list(_contours(style.glyphset, name))
    points = _points(style.glyphset, name)
    base = _points(style.glyphset, base_name)
    found = _find_all(base, points)
    if len(found) != 1 or len(points) != len(whole):
        raise ValueError(f"{style.key} {name}: {base_name} found {len(found)} times as an exact copy")
    tx, ty = found[0]
    letter = set()
    for contour in base:
        for index, other in enumerate(points):
            if index not in letter and len(other) == len(contour) and all(
                    abs(b[0] - a[0] - tx) <= 1.01 and abs(b[1] - a[1] - ty) <= 1.01
                    for a, b in zip(contour, other)):
                letter.add(index)
                break
    return ([c for i, c in enumerate(whole) if i in letter],
            [c for i, c in enumerate(whole) if i not in letter], (tx, ty))


def redraw_letter(style, cp):
    """Redraw one letter in style.ttfont. Returns what changed, as a dict."""
    text = decompose(cp)
    name = style.cmap[cp]
    if len(text) != 2:
        raise ValueError(f"{style.key} {name}: more than one accent")
    if 0 in style.anchors.get(name, {}):
        raise ValueError(f"{style.key} {name}: has an above anchor, which would have to move too")
    (base_name, bx, by), (mark_name, mx, my) = [
        g for g in style.shape(text[0] + chr(CGJ) + text[1]) if _points(style.glyphset, g[0])]
    letter, accent, (tx, ty) = _split(style, name, base_name)
    if not accent:
        raise ValueError(f"{style.key} {name}: no accent contours")
    record = RecordingPen()
    style.glyphset[mark_name].draw(
        TransformPen(record, (1, 0, 0, 1, round(mx - bx + tx), round(my - by + ty))))

    def draw(pen):
        for contour in letter:
            _replay(contour)(pen)
        record.replay(pen)

    old = _bounds(lambda pen: [_replay(c)(pen) for c in accent])
    new = _bounds(record.replay)
    _write(style.ttfont, name, draw)
    return {"cp": cp, "style": style.key, "glyph": name, "mark": mark_name,
            "old": old, "new": new, "letter_top": _bounds(lambda pen: [_replay(c)(pen) for c in letter])[3],
            "advance": style.ttfont["hmtx"][name][0], "base_advance": style.ttfont["hmtx"][base_name][0]}


def redraw(ttfont, style_key):
    """Redraw every letter that data/precomposed_redraw.py lists for the style, in place."""
    style = Style(style_key, ttfont)
    return [redraw_letter(style, cp) for cp, (styles, _) in REDRAW.items() if style_key in styles]


def test_font_path(style_key):
    path = FONTS[f"{style_key}_patch"]["path"]
    return path.with_name(path.stem + "-redrawn.otf")


def build_test_fonts():
    """The patched fonts with the letters redrawn -> fonts/*-patch-redrawn.otf. Returns {style: changes}."""
    changes = {}
    for style_key in STYLES:
        ttfont = TTFont(FONTS[f"{style_key}_patch"]["path"])
        changes[style_key] = redraw(ttfont, style_key)
        path = test_font_path(style_key)
        save_renamed(ttfont, path)
        print(f"wrote {path.relative_to(ROOT)}: {len(changes[style_key])} letters redrawn")
    return changes
