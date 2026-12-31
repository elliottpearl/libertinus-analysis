# font_patching_capaccents.py
"""
Stage 3c (2026-12-28, tex/capital_accents_test_sheet.pdf): heavier capital accents in the semibold styles.

The designer drew grave, acute, circumflex, caron, breves, double acute, double grave and hook of the
capitals (the .cap marks) no heavier in semibold than in regular, and in semibold italic at 8-9 degrees
instead of the design slant of 11.5.

    weight  ink = the light style's capital accent x the heavy / light ratio of the same lowercase mark;
            semibold's drawing pushed outward (to_ink).
    slant   semibold italic: semibold's drawing slanted by 11.5 degrees, instead of the designer's own.
    place   the foot and the middle of the designer's accent stay; where a letter has two accents, the upper one
            rises along the slant until it is as far from the lower as it was (RAISE at most),
            and at least MIN_GAP; a gap over WIDE may shrink to that.
    Ẳ       semibold italic: breve and hook touch and are one outline; drawn anew, placed as in semibold.

The drawings are found in every glyph: capitals, ĺ, the .cap marks themselves, Greek and Cyrillic. Tilde, macron,
diaeresis and dot are bolder already. Not reached, and never shown: Ǘ Ǚ Ǜ Ǻ Ḕ Ḗ Ḯ Ṍ Ṑ Ṓ Ṹ, which ccmp splits.

Also here: TOUCHING, the other Vietnamese letters (now only regular Ẳ) whose accents touched in the
designer's drawing. The upper accent rises along the slant to a gap of MIN_GAP; nothing else changes.

Before stage 4, which places the .cap marks by the precomposed capitals, and stage 9-, which copies them (ḱ ĥ).
"""

import math

from .font_patching_accents import _outline_points
from .font_patching_addmarks import _bounds, _contours, _points, _recording
from .font_patching_dotoutlines import _write
from .font_patching_semibold_marks import LIGHT, SEMIBOLD_ITALIC_SLANT, ink, to_ink, transformed
from .font_source import open_original

# capital form: the lowercase mark whose weight ratio it takes
ACCENTS = {"grave.cap": 0x0300, "acute.cap": 0x0301, "circumflex.cap": 0x0302, "caron.cap": 0x030C, "breve.cap": 0x0306,
           "breveinvertedcmb.cap": 0x0311, "hungarumlaut.cap": 0x030B, "uni030F.cap": 0x030F, "hookabovecomb.cap": 0x0309}
TOUCHING = {"regular": "Ẳ"}   # gap 1. Until 2026-12-31 also regular Ẵ, italic Ẩ Ố, semibold italic ố, which stage 9- (BESIDE_*) places
SLOPE = {"regular": 0, "italic": math.tan(math.radians(12)), "semibold_italic": SEMIBOLD_ITALIC_SLANT}
RAISE = 40
WIDE = 30      # a gap this wide need not be kept (semibold italic Ể 70)
NESTED = "ṤṦ"  # their dot is resized and placed later (stage 9-, NESTED_DOT)
MIN_GAP = 14   # where the designer's accents touch (gap 1: semibold Ẳ, semibold italic Ố Ẳ)
ABOVE = 600    # accents stand wholly above this
SAME = 3   # units: some letters have the accent redrawn by a point or two


def _find(contours, accent):
    """Indices of the contours that are the accent moved, or None."""
    used, shift = [], None
    for part in accent:
        points = _points(part)
        for i, contour in enumerate(contours):
            other = _points(contour)
            if i in used or len(other) - len(points) not in (0, 1):
                continue
            move = shift or tuple(_bounds(contour)[k] - _bounds(part)[k] for k in (0, 1))
            # one redundant point is left out: semibold italic's second acute of ÍJ́
            forms = [other] if len(other) == len(points) else [other[:n] + other[n + 1:] for n in range(len(other))]
            if any(all(abs(b[k] - a[k] - move[k]) <= SAME for a, b in zip(points, form) for k in (0, 1)) for form in forms):
                used.append(i)
                shift = move
                break
        else:
            return None
    return used


def _on(new, old, slope):
    """Move new to the foot of old, their middles on one axis."""
    a, b = _bounds(old), _bounds(new)
    dy = round(a[1] - b[1])
    rise = (b[1] + b[3]) / 2 + dy - (a[1] + a[3]) / 2
    dx = round((a[0] + a[2] - b[0] - b[2]) / 2 + slope * rise)
    return [(op, tuple((x + dx, y + dy) for x, y in points)) for op, points in new]


def _gap(one, two):
    a, b = ([p for c in _contours(r) for p in _outline_points(c)] for r in (one, two))
    return min(math.dist(p, q) for p in a for q in b)


def _flat(contours):
    return [step for contour in contours for step in contour]


def _raised(recording, rise, slope):
    dx = round(rise * slope)
    return [(op, tuple((x + dx, y + rise) for x, y in points)) for op, points in recording]


def _breve_hook(glyphset, cmap, new, slope):
    """Semibold italic's Ẳ: A, Ă's breve, and the hook as far from it as in semibold's Ẳ."""
    letter = [c for c in _contours(_recording(glyphset, cmap[ord("Ẳ")])) if _bounds(c)[1] < ABOVE]
    breve = next(c for c in _contours(_recording(glyphset, cmap[ord("Ẵ")])) if _find([c], _contours(_recording(glyphset, "breve.cap"))))
    breve_new = _on(new["breve.cap"], breve, slope)
    model = open_original("semibold")
    low, high = sorted((_bounds(c) for c in _contours(_recording(model.getGlyphSet(), model.getBestCmap()[ord("Ẳ")])) if _bounds(c)[1] >= ABOVE),
                       key=lambda b: b[1])
    a, h = _bounds(breve), _bounds(new["hookabovecomb.cap"])
    dy = a[1] + high[1] - low[1] - h[1]
    middle = (a[0] + a[2]) / 2 + (high[0] + high[2] - low[0] - low[2]) / 2 + slope * ((h[1] + h[3]) / 2 + dy - (a[1] + a[3]) / 2)
    dx = round(middle - (h[0] + h[2]) / 2)
    hook = [(op, tuple((x + dx, y + round(dy)) for x, y in points)) for op, points in new["hookabovecomb.cap"]]
    semibold = [c for c in _contours(_recording(model.getGlyphSet(), model.getBestCmap()[ord("Ẳ")])) if _bounds(c)[1] >= ABOVE]
    want, rise = max(_gap(*semibold), MIN_GAP), 0
    while _gap(breve_new, _raised(hook, rise, slope)) < want - 0.5 and rise < RAISE:
        rise += 1
    return _flat(letter) + breve_new + _raised(hook, rise, slope)


def heavier_accents(ttfont, font_key):
    """({capital form: new drawing}, report lines)."""
    light, semibold = open_original(LIGHT[font_key]), open_original("semibold")
    of = lambda font, glyph: ink(_recording(font.getGlyphSet(), glyph))
    result, lines = {}, []
    for name, lower in ACCENTS.items():
        ratio = of(ttfont, ttfont.getBestCmap()[lower]) / of(light, light.getBestCmap()[lower])
        drawing = _recording(semibold.getGlyphSet(), name)
        if font_key == "semibold_italic":
            drawing = transformed(drawing, 1, SEMIBOLD_ITALIC_SLANT, 1)
        result[name] = to_ink(drawing, ratio * of(light, name))
        lines.append(f"capital accents: {name} ink {of(ttfont, name):.0f} -> {ink(result[name]):.0f} ({ratio:.2f} of the light style's)")
    return result, lines


def patch_capital_accents(ttfont, font_key):
    """Stage 3c. Returns report lines."""
    if font_key not in LIGHT:
        return []
    new, lines = heavier_accents(ttfont, font_key)
    slope = SEMIBOLD_ITALIC_SLANT if font_key == "semibold_italic" else 0
    glyphset, cmap, names = ttfont.getGlyphSet(), ttfont.getBestCmap(), {}
    for cp, name in cmap.items():
        names.setdefault(name, chr(cp))
    old = {name: _contours(_recording(glyphset, name)) for name in ACCENTS}
    raised, drawn = [], {}
    for glyph in ttfont.getGlyphOrder():
        contours = _contours(_recording(glyphset, glyph))
        pairs = []
        for name, accent in old.items():
            free = list(range(len(contours)))
            while found := _find([contours[i] for i in free], accent):   # twice in ÍJ́
                found = [free[i] for i in found]
                free = [i for i in free if i not in found]
                before = [contours[i] for i in found]
                pairs.append((found, before, _contours(_on(new[name], _flat(before), slope))))
        if not pairs:
            continue
        taken = {i for found, _, _ in pairs for i in found}
        rest = [c for i, c in enumerate(contours) if i not in taken]
        letter = [c for c in rest if _bounds(c)[1] < ABOVE]
        extra = [c for c in rest if _bounds(c)[1] >= ABOVE]      # a tilde or dot that stays as it is
        accents = [[_flat(before), _flat(after)] for _, before, after in pairs] + ([[_flat(extra)] * 2] if extra else [])
        if len(accents) == 2 and glyph not in ACCENTS and glyph != "IJacute" and names.get(glyph, "") not in tuple(NESTED):
            accents.sort(key=lambda a: _bounds(a[0])[1] + _bounds(a[0])[3])
            (low, low_new), (high, high_new) = accents
            before, rise = _gap(low, high), 0
            want = min(max(before, MIN_GAP), WIDE)
            while _gap(low_new, _raised(high_new, rise, slope)) < want - 0.5 and rise < RAISE:
                rise += 1
            accents[1][1] = _raised(high_new, rise, slope)
            raised.append(f"{names.get(glyph, glyph)} {rise}")
        drawn[glyph] = _flat(letter) + [step for _, after in accents for step in after]
    if font_key == "semibold_italic":
        drawn[cmap[ord("Ẳ")]] = _breve_hook(glyphset, cmap, new, slope)
    for glyph, recording in drawn.items():
        def draw(pen, recording=recording):
            for op, points in recording:
                getattr(pen, op)(*points)
        _write(ttfont, glyph, draw)
    return lines + [f"capital accents: {len(drawn)} glyphs: {' '.join(names.get(g, g) for g in drawn)}",
                    f"capital accents: upper accent raised: {', '.join(raised)}"]


def raise_touching_accents(ttfont, font_key):
    """Raise the upper accent of the letters in TOUCHING. Returns report lines."""
    lines = []
    for char in TOUCHING.get(font_key, ""):
        glyph, floor = ttfont.getBestCmap()[ord(char)], ABOVE if char.isupper() else 440
        contours = _contours(_recording(ttfont.getGlyphSet(), glyph))
        accents = sorted((c for c in contours if _bounds(c)[1] > floor), key=lambda c: _bounds(c)[1] + _bounds(c)[3])
        if len(accents) != 2:
            raise ValueError(f"{font_key} {char}: {len(accents)} accents")
        low, high = accents
        before, rise = _gap(low, high), 0
        while _gap(low, _raised(high, rise, SLOPE[font_key])) < MIN_GAP - 0.5 and rise < RAISE:
            rise += 1
        recording = _flat([_raised(c, rise, SLOPE[font_key]) if c is high else c for c in contours])

        def draw(pen, recording=recording):
            for op, points in recording:
                getattr(pen, op)(*points)
        _write(ttfont, glyph, draw)
        lines.append(f"touching accents: {char} {glyph} gap {before:.0f}, upper accent raised {rise}")
    return lines
