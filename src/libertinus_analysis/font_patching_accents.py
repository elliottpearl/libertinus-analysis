# font_patching_accents.py
"""
Stage 9-: the accents of precomposed letters (one stage since 2026-12-27; before, three modules
at 9- and 11b). Every accent that the patch puts elsewhere than the designer did is moved here, by
one of six rules, each with its list in data/precomposed_redraw.py:

    PLACE   the accent is replaced by the mark that the patched font sets on the same letter
            (the capital form after an ascender), where the patched anchors put it.
    SHIFT   the designer's own accent moves sideways, across the slant, to where the patched
            anchors put it; its drawing and height stay, so that it stays level with the letters
            that are not moved (Ī with Ā Ē Ō Ū, Ṭ with Ḥ Ṣ).
    FOOT    the foot of the designer's accent goes to a given height, along the slant; its drawing stays
            (the hook of the capitals; the dot above). The accent is the
            contour with the highest foot, so that the dot of ḃ ḋ ḣ is found beside the ascender.
    TOP     the same for an accent below: its top goes to a given height (dot, diaeresis and macron below, level
            with the combining marks on a baseline letter).
    LEVEL   the designer's accent, or another drawing of it, gets its foot level with the foot of
            the accent of a reference letter: the ring of Ů with Û's circumflex, the diaeresis of
            Ÿ Ẅ, drawn as dieresis.cap, with Ü's. Its middle, across the slant, stays the designer's, or where SHIFT put it.
    NESTED_DOT  the dot beside or inside another accent (Ṥ Ṧ ṥ ṧ) gets a size, a part of the single
            dot's, and in Ṧ ṧ the caron's axis.

The accents of the horned letters (Ớ ... ữ) then go where the plain letters have them (font_patching_horns.py).

The letter and its width always stay. A letter is in one list only, but FOOT, TOP and LEVEL may follow SHIFT (Ẅ), and TOP may go with
any rule for an accent above (patch_data_check.py).
Drawings that are faulty in themselves are repaired earlier, in stages 2 and 2b.

Why here: PLACE and SHIFT need the letters' final anchors (stages 1 to 9), and the stacking anchors
(9a), the space after overhangs (9c) and the kerning (9e) measure the accents. The places are found
by shaping with the final features (dotless i, capital forms), which stage 10 compiles only later,
so they are measured on a copy of the font in memory that has them.

The dot anchors (9b) come later still. So check_accents, before hinting, measures PLACE and SHIFT again
on the finished font, and raises if a later stage would have put an accent elsewhere.

It raises where a placed letter is not a copy of its base glyph (exact, or with one redundant
point less, as T in Ṱ) or has more than one accent, and where a glyph has an anchor on the accent's
side that stage 9a will not set again, since that anchor would have to move with the accent.
"""

import math
import unicodedata
from io import BytesIO

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from data.precomposed_redraw import BREVE_BELOW, CIRCUMFLEX_BELOW, COMMA_BELOW, FOOT, HORNED_DRAWING, LEVEL, NESTED_ACUTE, NESTED_DOT, NESTED_GAP, PLACE, ROMANS, SHIFT, SHIFT_AS, SHIFT_UNFOUND, TOP
from .font_context import FONTS
from .font_patching_capmarks import _contours as _points
from .font_patching_dotless import DOTLESS
from .font_patching_dotoutlines import _contours, _replay, _write
from .font_patching_gsub import patch_gsub_ccmp
from .font_patching_horns import ACCENTED, horned_accents
from .font_patching_sortcoverage import sort_mark_to_base_coverage
from .font_patching_stacking import ascender_letters, capital_letters, lowercase_letters
from .precomposed_redraw_report import CGJ, SLOPE, STYLES, Style, _find_all, decompose

TOLERANCE = 1   # units, from rounding


def _bounds(draw):
    pen = BoundsPen(None)
    draw(pen)
    return pen.bounds


def _contour_bounds(contours):
    return _bounds(lambda pen: [_replay(c)(pen) for c in contours])


# ------------------------------------------------------------
# PLACE
# ------------------------------------------------------------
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


def place_accent(style, cp):
    """
    Where the patched anchors put the letter's accent, and which mark it is. Only reads style.
    Returns a dict; "draw" draws the letter with the accent there.
    """
    text = decompose(cp)
    name = style.cmap[cp]
    if len(text) != 2:
        raise ValueError(f"{style.key} {name}: more than one accent")
    below = unicodedata.combining(text[1]) == 220
    (base_name, bx, by), (mark_name, mx, my) = [
        g for g in style.shape(text[0] + chr(CGJ) + text[1]) if _points(style.glyphset, g[0])]
    letter, accent, (tx, ty) = _split(style.glyphset, name, base_name)
    if not accent:
        raise ValueError(f"{style.key} {name}: no accent contours")
    x, y = mx - bx + tx, my - by + ty
    record = RecordingPen()
    style.glyphset[mark_name].draw(TransformPen(record, (1, 0, 0, 1, round(x), round(y))))

    def draw(pen):
        for contour in letter:
            _replay(contour)(pen)
        record.replay(pen)

    return {"cp": cp, "style": style.key, "glyph": name, "mark": mark_name, "side": "below" if below else "above",
            "old": _contour_bounds(accent), "new": _bounds(record.replay), "draw": draw,
            "advance": style.ttfont["hmtx"][name][0], "base_advance": style.ttfont["hmtx"][base_name][0]}


def _placed(font_key):
    return [cp for cp, (styles, _) in PLACE.items() if font_key in styles]


def changes_from_released():
    """{style: [place_accent of each letter in PLACE]}, with the accents of the released fonts as the old ones."""
    changes = {}
    for style_key in STYLES:
        released = TTFont(FONTS[style_key]["path"])
        cmap, glyphset = released.getBestCmap(), released.getGlyphSet()
        style = Style(style_key)
        changes[style_key] = [place_accent(style, cp) for cp in _placed(style_key)]
        for c in changes[style_key]:
            if _apart(c):
                raise ValueError(f"{style_key} {c['glyph']}: not redrawn in the patched font; run run_patch_font.py")
            letter = cmap[ord(decompose(c["cp"])[0])]
            c["old"] = _contour_bounds(_split(glyphset, cmap[c["cp"]], letter)[1])
    return changes


def _apart(change):
    """Is the accent drawn on the letter away from its place?"""
    return any(abs(a - b) > TOLERANCE for a, b in zip(change["old"], change["new"]))


# ------------------------------------------------------------
# SHIFT
# ------------------------------------------------------------
def accent_dx(style, char, side):
    """How far right the patched anchors put the letter's accent on that side, across the slant."""
    if style.key in ROMANS:
        char = SHIFT_AS.get(char, char)
    rows = [row[2] for row in style.compare(ord(char), decompose(ord(char))).rows if row[1] == side]
    if not rows and char in SHIFT_UNFOUND:
        return accent_dx(style, SHIFT_UNFOUND[char], side)
    (dx,) = rows
    return dx


def shift_accent(style, char, side, dx, ttfont=None, name=None):
    """
    Move the accents on one side of the letter by dx, in ttfont (else style.ttfont). The rest of the glyph stays.
    name: another glyph of the same letter to move instead (its dotless form).
    """
    name, text = name or style.cmap[ord(char)], decompose(ord(char))
    base = style.shape(text[0] + chr(CGJ) + ("\u0302" if side == "above" else "\u0331"))[0][0]
    _, low, _, high = _contour_bounds(list(_contours(style.glyphset, base)))
    # from the font written to: the accent on the other side may have moved already (Ậ ộ Ṝ)
    glyphset = (ttfont or style.ttfont).getGlyphSet()
    contours = [(c, _contour_bounds([c])) for c in _contours(glyphset, name)]
    move = [b[1] >= high - 8 if side == "above" else b[3] <= low + 8 for _, b in contours]
    if not any(move):
        raise ValueError(f"{style.key} {char}: no accent {side}")

    def draw(pen):
        for (contour, _), moves in zip(contours, move):
            _replay([(op, tuple((x + dx, y) for x, y in args)) for op, args in contour] if moves else contour)(pen)
    _write(ttfont or style.ttfont, name, draw)


# ------------------------------------------------------------
# LEVEL
# ------------------------------------------------------------
def letter_top(cmap, glyphset, char):
    """The top of the letter without its accent."""
    return _contour_bounds(list(_contours(glyphset, cmap[ord(unicodedata.normalize("NFD", char)[0])])))[3]


def split_accent(cmap, glyphset, char):
    """(letter contours, accent contours): the accent's stand wholly above the letter's top - 12."""
    top = letter_top(cmap, glyphset, char)
    letter, accent = [], []
    for contour in _contours(glyphset, cmap[ord(char)]):
        (accent if _contour_bounds([contour])[1] > top - 12 else letter).append(contour)
    if not letter or not accent:
        raise ValueError(f"{char}: accent and letter not separate")
    return letter, accent


def _middle(contours, slope):
    pen = RecordingPen()
    for contour in contours:
        _replay(contour)(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
    left, _, right, _ = _contour_bounds([pen.value])
    return (left + right) / 2


def level_accents(ttfont, font_key):
    """Redraw the accents that LEVEL lists. Returns report lines."""
    cmap, glyphset, slope = ttfont.getBestCmap(), ttfont.getGlyphSet(), SLOPE[font_key]
    report, drawn = [], {}
    for char, (drawing, reference, _) in LEVEL.items():
        letter, old = split_accent(cmap, glyphset, char)
        new = list(_contours(glyphset, drawing)) if drawing else old
        level = _contour_bounds(split_accent(cmap, glyphset, reference)[1])[1]
        dy = round(level - _contour_bounds(new)[1])
        dx = round(_middle(old, slope) - _middle(new, slope) + dy * slope)
        moved = [[(op, tuple((x + dx, y + dy) for x, y in args)) for op, args in c] for c in new]
        drawn[cmap[ord(char)]] = letter + moved
        report.append(f"accent level: {char} {cmap[ord(char)]} {drawing or 'own drawing'}, foot "
                      f"{_contour_bounds(old)[1]:.0f} -> {_contour_bounds(moved)[1]:.0f} (level with {reference})")
    for name, contours in drawn.items():
        _write(ttfont, name, lambda pen, contours=contours: [_replay(c)(pen) for c in contours])
    return report


# ------------------------------------------------------------
# FOOT
# ------------------------------------------------------------
RING_STROKE = 70     # a ring's outer edge is less than this below its counter; an ascender beside a dot is not
STROKES_LEVEL = 12   # the strokes of one accent have their feet this nearly level


def foot_accent(ttfont, font_key, char, y):
    """
    Move the letter's accent above along the slant until its foot is at y. Returns the rise.
    Of two accents above (Ầ), the lower one's foot goes to y and the upper one moves with it.
    """
    cmap, glyphset = ttfont.getBestCmap(), ttfont.getGlyphSet()
    letter = list(_contours(glyphset, cmap[ord(char)]))
    feet = [_contour_bounds([c])[1] for c in letter]
    boxes = [_contour_bounds([c]) for c in letter]
    top = [b for b in boxes if b[1] > max(feet) - STROKES_LEVEL]   # both strokes of a double grave, the counter of a ring
    around = lambda b: b[1] > max(feet) - RING_STROKE and any(b[0] <= t[0] and b[1] <= t[1] and b[2] >= t[2] and b[3] >= t[3] for t in top)   # a ring's outer edge
    accent = [c for c, b in zip(letter, boxes) if around(b)]
    letter = [c for c, b in zip(letter, boxes) if not around(b)]
    if sum(unicodedata.combining(m) == 230 for m in decompose(ord(char))[1:]) > 1:
        letter, accent = split_accent(cmap, glyphset, char)
    dy = round(y - _contour_bounds(accent)[1])
    dx = round(dy * SLOPE[font_key])
    if dy:
        moved = [[(op, tuple((px + dx, py + dy) for px, py in args)) for op, args in c] for c in accent]
        _write(ttfont, cmap[ord(char)], lambda pen: [_replay(c)(pen) for c in letter + moved])
    return dy


# ------------------------------------------------------------
# TOP
# ------------------------------------------------------------
def top_accent(ttfont, font_key, name, y, tall=False):
    """
    Move the glyph's accent below along the slant until its top is at y. Returns the rise.
    The accent is every contour wholly under the baseline and no higher than a dot (not the tail of y); on the
    letters in COMMA_BELOW, CIRCUMFLEX_BELOW and BREVE_BELOW, which have no tail, the comma, circumflex or breve (tall).
    """
    contours = list(_contours(ttfont.getGlyphSet(), name))
    boxes = [_contour_bounds([c]) for c in contours]
    found = [i for i, b in enumerate(boxes) if (b[3] < -10 if tall else b[3] < -30 and b[3] - b[1] < 135)]
    if not found:
        raise ValueError(f"{font_key} {name}: no accent below")
    dy = round(y - max(boxes[i][3] for i in found))
    if dy:
        for i in found:
            contours[i] = _shifted(contours[i], round(dy * SLOPE[font_key]), dy)
        _write(ttfont, name, lambda pen: [_replay(c)(pen) for c in contours])
    return dy


# ------------------------------------------------------------
# NESTED_ACUTE
# ------------------------------------------------------------
def nest_acute(ttfont, font_key, char):
    """The ring of the letter as on its plain letter, and the acute above it (NESTED_ACUTE). Returns a report line."""
    plain, distance = NESTED_ACUTE[char]
    cmap, glyphset, slope = ttfont.getBestCmap(), ttfont.getGlyphSet(), SLOPE[font_key]
    (letter, accents), (plain_letter, ring) = (split_accent(cmap, glyphset, c) for c in (char, plain))
    if _contour_bounds(letter) != _contour_bounds(plain_letter):
        raise ValueError(f"{font_key} {char}: its letter is not that of {plain}")
    accents.sort(key=lambda c: _contour_bounds([c])[1])
    old_ring, acute = accents[:-1], accents[-1]
    dy = round(_contour_bounds(ring)[3] - _contour_bounds(old_ring)[3])
    acute_now = [_shifted(acute, dy * slope, dy)]
    dx = _middle(ring, slope) + distance - _middle(acute_now, slope)
    moved = _shifted(acute, round(dy * slope + dx), dy)
    _write(ttfont, cmap[ord(char)], lambda pen: [_replay(c)(pen) for c in [*letter, *ring, moved]])
    return (f"accent nested: {char} {cmap[ord(char)]}: ring as on {plain} "
            f"({_middle(ring, slope) - _middle(old_ring, slope):+.0f}, {dy:+d}), acute {dx:+.0f}, {dy:+d}")


# ------------------------------------------------------------
# NESTED_DOT
# ------------------------------------------------------------
def _shifted(contour, dx, dy):
    return [(op, tuple((x + dx, y + dy) for x, y in args)) for op, args in contour]


def split_dot(cmap, glyphset, char):
    """(other contours, dot) of a letter with a dot above: the dot is the contour above y 400 under 130 wide and high."""
    contours = list(_contours(glyphset, cmap[ord(char)]))
    boxes = [_contour_bounds([c]) for c in contours]
    found = [i for i, b in enumerate(boxes) if b[1] > 400 and b[2] - b[0] < 130 and b[3] - b[1] < 130]
    if len(found) != 1:
        raise ValueError(f"{char}: {len(found)} dots above")
    dot = contours.pop(found[0])
    return contours, dot


def _outline_points(contour):
    out, last = [], None
    for op, args in contour:
        if op == "curveTo":
            for t in (i / 12 for i in range(1, 13)):
                out.append(tuple((1 - t) ** 3 * last[k] + 3 * (1 - t) ** 2 * t * args[0][k] + 3 * (1 - t) * t * t * args[1][k]
                                 + t ** 3 * args[2][k] for k in (0, 1)))
        elif op == "lineTo":
            out += [tuple(last[k] + (args[0][k] - last[k]) * i / 12 for k in (0, 1)) for i in range(1, 13)]
        elif op == "moveTo":
            out.append(args[0])
        elif op != "closePath":
            raise ValueError(f"unexpected {op}")
        if args:
            last = args[-1]
    return out


def dot_distance(others, dot):
    """The nearest distance from the dot to the other contours."""
    points = _outline_points(dot)
    return round(min(math.dist(a, b) for c in others for b in _outline_points(c) for a in points))


def nest_dot(ttfont, font_key, char, size, on_axis):
    """Resize the dot of char, and centre it on the accent below it. Returns a report line."""
    cmap, glyphset, slope = ttfont.getBestCmap(), ttfont.getGlyphSet(), SLOPE[font_key]
    others, dot = split_dot(cmap, glyphset, char)
    old = _contour_bounds([dot])
    x, y = (old[0] + old[2]) / 2, (old[1] + old[3]) / 2
    if on_axis:
        # the middle of its box, not _middle: the italic carons are drawn nearly upright
        caron = max(map(_contour_bounds, ([c] for c in others)), key=lambda b: b[1])
        x = (caron[0] + caron[2]) / 2 + slope * (y - (caron[1] + caron[3]) / 2)
    if size:
        _, dot = split_dot(cmap, glyphset, "Ṡ" if char.isupper() else "ṡ")
        pen = RecordingPen()
        _replay(dot)(TransformPen(pen, (size, 0, 0, size, 0, 0)))
        dot = pen.value
    now = _contour_bounds([dot])
    start = _shifted(dot, round(x - (now[0] + now[2]) / 2), round(y - (now[1] + now[3]) / 2))
    new, rise = start, 0
    while on_axis and dot_distance(others, new) < NESTED_GAP:
        rise += 1
        new = _shifted(start, round(rise * slope), rise)
    _write(ttfont, cmap[ord(char)], lambda pen: [_replay(c)(pen) for c in others + [new]])
    box = _contour_bounds([new])
    return (f"nested dot: {char} {cmap[ord(char)]} {old[2] - old[0]:.0f}x{old[3] - old[1]:.0f} at {old[0]:.0f},{old[1]:.0f} -> "
            f"{box[2] - box[0]:.0f}x{box[3] - box[1]:.0f} at {box[0]:.0f},{box[1]:.0f}")


# ------------------------------------------------------------
# The stage, and its check
# ------------------------------------------------------------
def _finished_copy(ttfont, font_key, lookup_index):
    """A copy of the font with the final GSUB, for shaping."""
    data = BytesIO()
    ttfont.save(data)
    copy = TTFont(BytesIO(data.getvalue()))
    patch_gsub_ccmp(copy, font_key)
    sort_mark_to_base_coverage(copy, lookup_index)
    return copy


def patch_accents(ttfont, font_key, lookup_index):
    """Stage 9-. Returns report lines."""
    style = Style(font_key, _finished_copy(ttfont, font_key, lookup_index))
    restacked = {letter for letter, _ in lowercase_letters(style.cmap) + ascender_letters(style.cmap) + capital_letters(style.cmap)}

    def check_anchor(char, side):
        if (2 if side == "below" else 0) in style.anchors.get(style.cmap[ord(char)], {}) and not (side == "above" and char in restacked):
            raise ValueError(f"{font_key} {char}: has an anchor {side}, which would have to move with the accent")

    report = []
    for cp in _placed(font_key):
        c = place_accent(style, cp)
        check_anchor(chr(cp), c["side"])
        _write(ttfont, c["glyph"], c["draw"])
        report.append(f"accent place: {chr(cp)} {c['glyph']} {c['mark']}, left {c['old'][0]:.0f} -> {c['new'][0]:.0f}, "
                      f"bottom {c['old'][1]:.0f} -> {c['new'][1]:.0f}")
    for letters, styles, side, _ in SHIFT:
        for char in letters if font_key in styles else "":
            name = style.cmap[ord(char)]
            check_anchor(char, side)
            dx = accent_dx(style, char, side)
            if dx:
                shift_accent(style, char, side, dx, ttfont)
                if side == "below" and name in DOTLESS:
                    shift_accent(style, char, side, dx, ttfont, DOTLESS[name])
            report.append(f"accent shift: {char} {name} {side} {dx:+d}")
    for letters, styles, y, _ in FOOT:
        for char in letters if font_key in styles else "":
            check_anchor(char, "above")
            report.append(f"accent foot: {char} {style.cmap[ord(char)]} at {y} ({foot_accent(ttfont, font_key, char, y):+d})")
    for char in ACCENTED:
        check_anchor(char, "above")
    report += horned_accents(ttfont, SLOPE[font_key], HORNED_DRAWING.get(font_key, {}))   # after SHIFT and FOOT: they follow the plain letters' accents
    for letters, styles, y, _ in TOP:
        for char in letters if font_key in styles else "":
            check_anchor(char, "below")
            name = style.cmap[ord(char)]
            rise = top_accent(ttfont, font_key, name, y, char in COMMA_BELOW + CIRCUMFLEX_BELOW + BREVE_BELOW)
            if name in DOTLESS:
                top_accent(ttfont, font_key, DOTLESS[name], y)
            report.append(f"accent top: {char} {name} at {y} ({rise:+d})")
    for letters, styles, size, on_axis, _ in NESTED_DOT:
        for char in letters if font_key in styles else "":
            check_anchor(char, "above")
            report.append(nest_dot(ttfont, font_key, char, size, on_axis))
    for char in NESTED_ACUTE:
        check_anchor(char, "above")
        report.append(nest_acute(ttfont, font_key, char))
    return report + level_accents(ttfont, font_key)


def check_accents(ttfont, font_key):
    """
    After stage 11: raise if the finished font would put an accent of PLACE or SHIFT elsewhere than
    stage 9- did. Not SHIFT_AS, whose letters are away from their anchors on purpose. Returns a report line.
    """
    style, problems, count = Style(font_key, ttfont), [], 0
    for cp in _placed(font_key):
        c = place_accent(style, cp)
        count += 1
        if _apart(c):
            problems.append(f"{chr(cp)}: drawn at {tuple(map(round, c['old']))}, the finished font has it at {tuple(map(round, c['new']))}")
    for letters, styles, side, _ in SHIFT:
        for char in letters if font_key in styles else "":
            if font_key in ROMANS and char in SHIFT_AS:
                continue
            count += 1
            dx = accent_dx(style, char, side)
            if abs(dx) > TOLERANCE:
                problems.append(f"{char} {side}: {dx:+d} from where the finished font has it")
    if problems:
        raise ValueError(f"{font_key}: accents set in stage 9- and moved by a later stage: " + "; ".join(problems))
    return f"accents: {count} placed or shifted are where the finished font puts them"
