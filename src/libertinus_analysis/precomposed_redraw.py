# precomposed_redraw.py
"""
Stage 11b (2026-12-26): redraw precomposed letters so that their accent sits
where the patched anchors put it.

For each letter in data/precomposed_redraw.py: the letter is decomposed and
shaped with the font's own features (precomposed_redraw_report.Style), which
gives the accent's glyph (the capital form after an ascender) and its place.
The precomposed glyph keeps its letter's contours and its advance; its other
contours, the old accent, are replaced by the shaped accent's outline.

The accent may be above or below. EDGE in the data file gives an accent another
height than the anchors do (the dot of Ḍ, to stay level with Ḥ Ṭ …).

It is deliberately strict: it raises where the letter is not a copy of its base
glyph (exact, or with one redundant point less, as T in Ṱ), where there is more
than one accent, or where the glyph has an anchor of its own on the accent's side
(which would have to move with the accent).

It runs after GSUB is rebuilt (stage 10), since it shapes with the final anchors
and ccmp, and before hinting (stage 12), since the redrawn glyphs have no hints.
The stages that measure ink before it (9c, 9e) still see the old accents of these
letters; with the new ones they give the same kerning and the same space
(checked 2026-12-26, for every letter listed). Check again after adding a letter.

On a font that is already patched it changes nothing.
"""

import unicodedata

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from data.precomposed_redraw import EDGE, REDRAW
from .font_context import FONTS
from .font_patching_capmarks import _contours as _points
from .font_patching_dotoutlines import _contours, _replay, _write
from .precomposed_redraw_report import CGJ, SLOPE, STYLES, Style, _find_all, decompose


def _bounds(draw):
    pen = BoundsPen(None)
    draw(pen)
    return pen.bounds


def _one_point_less(base, points):
    """
    Where the letter's one contour is in points with one redundant point left out: [((tx, ty), index)].
    The boxes agree, and every point is a point of the base's contour.
    """
    if len(base) != 1:
        return []
    xs, ys = zip(*base[0])
    found = []
    for index, other in enumerate(points):
        ox, oy = zip(*other)
        tx, ty = min(ox) - min(xs), min(oy) - min(ys)
        if (len(other) == len(base[0]) - 1
                and abs(max(ox) - max(xs) - tx) <= 1.01 and abs(max(oy) - max(ys) - ty) <= 1.01
                and all(any(abs(x - tx - a) <= 1.01 and abs(y - ty - b) <= 1.01 for a, b in base[0])
                        for x, y in other)):
            found.append(((tx, ty), index))
    return found


def _split(glyphset, name, base_name):
    """(letter contours, other contours, (tx, ty)) of a precomposed glyph, as recorded pen operations."""
    whole = list(_contours(glyphset, name))
    points = _points(glyphset, name)
    base = _points(glyphset, base_name)
    found = _find_all(base, points)
    near = [] if found else _one_point_less(base, points)
    if len(near) == 1 and len(points) == len(whole):
        (shift, letter), = near
        return [whole[letter]], [c for i, c in enumerate(whole) if i != letter], shift
    if len(found) != 1 or len(points) != len(whole):
        raise ValueError(f"{name}: {base_name} found {len(found)} times as a copy")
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


def _contour_bounds(contours):
    return _bounds(lambda pen: [_replay(c)(pen) for c in contours])


def redraw_letter(style, cp):
    """Redraw one letter in style.ttfont. Returns what changed, as a dict."""
    text = decompose(cp)
    name = style.cmap[cp]
    if len(text) != 2:
        raise ValueError(f"{style.key} {name}: more than one accent")
    below = unicodedata.combining(text[1]) == 220
    if (2 if below else 0) in style.anchors.get(name, {}):
        raise ValueError(f"{style.key} {name}: has an anchor on the accent's side, which would have to move too")
    (base_name, bx, by), (mark_name, mx, my) = [
        g for g in style.shape(text[0] + chr(CGJ) + text[1]) if _points(style.glyphset, g[0])]
    letter, accent, (tx, ty) = _split(style.glyphset, name, base_name)
    if not accent:
        raise ValueError(f"{style.key} {name}: no accent contours")
    x, y = mx - bx + tx, my - by + ty
    if cp in EDGE:
        mark = _bounds(style.glyphset[mark_name].draw)
        rise = EDGE[cp][0] - (mark[3 if below else 1] + y)
        x, y = x + rise * SLOPE[style.key], y + rise
    record = RecordingPen()
    style.glyphset[mark_name].draw(TransformPen(record, (1, 0, 0, 1, round(x), round(y))))

    def draw(pen):
        for contour in letter:
            _replay(contour)(pen)
        record.replay(pen)

    old = _contour_bounds(accent)
    new = _bounds(record.replay)
    _write(style.ttfont, name, draw)
    return {"cp": cp, "style": style.key, "glyph": name, "mark": mark_name,
            "old": old, "new": new,
            "advance": style.ttfont["hmtx"][name][0], "base_advance": style.ttfont["hmtx"][base_name][0]}


def redraw(ttfont, style_key):
    """Redraw every letter that data/precomposed_redraw.py lists for the style, in place."""
    style = Style(style_key, ttfont)
    return [redraw_letter(style, cp) for cp, (styles, _) in REDRAW.items() if style_key in styles]


def patch_precomposed_redraw(ttfont, font_key):
    """Stage 11b. Returns report lines."""
    return [f"{c['glyph']}: accent redrawn as {c['mark']}, left {c['old'][0]:.0f} -> {c['new'][0]:.0f}, "
            f"bottom {c['old'][1]:.0f} -> {c['new'][1]:.0f}"
            for c in redraw(ttfont, font_key)]


def changes_from_released():
    """{style: changes}, as redraw() returns them, with the accents of the released fonts as the old ones."""
    changes = {}
    for style_key in STYLES:
        released = TTFont(FONTS[style_key]["path"])
        cmap, glyphset = released.getBestCmap(), released.getGlyphSet()
        # Again on the patched font, in memory: this only reads what is there.
        changes[style_key] = redraw(TTFont(FONTS[f"{style_key}_patch"]["path"]), style_key)
        for c in changes[style_key]:
            if any(abs(a - b) > 1 for a, b in zip(c["old"], c["new"])):
                raise ValueError(f"{style_key} {c['glyph']}: not redrawn in the patched font; run run_patch_font.py")
            letter = cmap[ord(decompose(c["cp"])[0])]
            c["old"] = _contour_bounds(_split(glyphset, cmap[c["cp"]], letter)[1])
    return changes
