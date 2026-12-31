# font_patching_nestedcaron.py
"""
Stage 9h (2026-12-30): uni01E9.nested, an alternate ǩ (U+01E9) with the caron beside the ascender, for Skolt Sami.

The default ǩ keeps its caron above the ascender (stage 9-). The alternate has no code point; the character variant
cv01 (libertinus_features.nested_k_caron, compiled in stage 10) reaches it, so that the text stays U+01E9.
Test sheet: tex/nested_k_caron_test_sheet.pdf.

    Outline  ǩ's letter and width, and the ordinary caron, U+030C's: its foot level with č's, its distance from the stem
             the style's MIN_GAP of the dot lookup (the designer's closest dot among ḃ ḋ ḣ).
    Kerning  ǩ's, but at least MIN_GAP of stage 9e (30) from the next character: the caron stands where
             ǩ has room for V W Y, and in italic past the letter's width.
    Anchors  ǩ's, but the one above is k's, CAPITAL_CLEARANCE above the ascender, as on ḃ ḋ ḣ.

After 9g, so that the kerning is final and the glyph takes no part in the stages that measure ǩ.
"""

import math

from fontTools.otlLib.builder import buildPairPosGlyphs, buildValue

from .font_patching_accents import _contour_bounds, _shifted, split_accent
from .font_patching_addmarks import _set_outline
from .font_patching_dotanchors import min_gap
from .font_patching_dotoutlines import _contours
from .font_patching_inherit import (
    ensure_base_record_for_glyph, find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph,
    set_anchor_in_baserec,
)
from .font_patching_kerning import MIN_GAP, Gaps, latin_lookup
from .font_patching_markaxis import SLOPE
from .font_patching_redraw import _replace_outline
from .font_patching_smallcapaccents import _kern_like
from .font_patching_stacking import CAPITAL_CLEARANCE
from .libertinus_features import NESTED

LETTER = "ǩ"
ABOVE = 0
# The characters that may follow: Latin and IPA letters, modifiers, punctuation
FOLLOWING = [*range(0x21, 0x300), *range(0x1D00, 0x1DC0), *range(0x1E00, 0x1F00), *range(0x2010, 0x2060),
             *range(0x2C60, 0x2C80), *range(0xA720, 0xA800), *range(0xAB30, 0xAB70)]


def points(contours, steps=24):
    """Points along the outlines, close enough to measure distances of a few tens of units."""
    out = []
    for contour in contours:
        start = here = None
        for op, args in contour:
            if op == "moveTo":
                start = here = args[0]
                continue
            nodes = [here, *args] if args else [here, start]
            n = len(nodes) - 1
            for i in range(steps + 1):
                t = i / steps
                out.append(tuple(sum(math.comb(n, j) * (1 - t) ** (n - j) * t ** j * p[a] for j, p in enumerate(nodes)) for a in (0, 1)))
            here = nodes[-1]
    return out


def distance(a, b):
    return min(math.dist(p, q) for p in a for q in b)


def nested(ttfont, style, mark):
    """(letter contours, caron contours) of ǩ with the mark nested."""
    glyphset, cmap = ttfont.getGlyphSet(), ttfont.getBestCmap()
    letter, _ = split_accent(cmap, glyphset, LETTER)
    caron = list(_contours(glyphset, mark))
    foot = max(_contour_bounds([c])[1] for c in _contours(glyphset, cmap[ord("č")]))
    dy = round(foot - _contour_bounds(caron)[1])
    stem = [p for p in points(letter) if p[1] > foot - 50]   # not the arm, which ends lower
    need = min_gap(style)
    # from the far right, step left until the caron is as near the stem as a dot may be
    x = round(max(p[0] for p in stem) + 200 - _contour_bounds(caron)[0])
    base = points([_shifted(c, 0, dy) for c in caron])
    while distance([(px + x - 1, py) for px, py in base], stem) >= need:
        x -= 1
    return letter, [_shifted(c, x, dy) for c in caron]


def _copy_anchors(ttfont, style, lookup_index, name):
    """ǩ's anchors in every mark-to-base lookup; above, in the main one, k's over the ascender. Returns that anchor."""
    cmap, glyphset = ttfont.getBestCmap(), ttfont.getGlyphSet()
    for index, lookup in enumerate(ttfont["GPOS"].table.LookupList.Lookup):
        for sub in find_mark_to_base_subtables(ttfont, index):
            source = get_base_record_for_glyph(sub, name)[0]
            for cls in range(len(source.BaseAnchor)) if source else ():
                if (xy := get_anchor_from_baserec(source, cls)) is not None and (index, cls) != (lookup_index, ABOVE):
                    set_anchor_in_baserec(ensure_base_record_for_glyph(sub, NESTED)[0], cls, *xy)
    sub = find_mark_to_base_subtables(ttfont, lookup_index)[0]
    x, y = get_anchor_from_baserec(get_base_record_for_glyph(sub, cmap[ord("k")])[0], ABOVE)
    k = _contour_bounds(list(_contours(glyphset, cmap[ord("k")])))
    top = round(k[3] + CAPITAL_CLEARANCE)
    moved = _contour_bounds(split_accent(cmap, glyphset, LETTER)[0])[0] - k[0]
    anchor = round(x + moved + (top - y) * SLOPE[style]), top
    set_anchor_in_baserec(ensure_base_record_for_glyph(sub, NESTED)[0], ABOVE, *anchor)
    return anchor


def _kern_apart(ttfont):
    """Pairs of the nested ǩ with what follows, where its caron would come nearer than MIN_GAP. Returns {glyph: (gap, kern)}."""
    gaps = Gaps(ttfont)
    width, found = gaps.profile(NESTED)[2], {}
    for cp in FOLLOWING:
        if cp in gaps.cmap:
            name = gaps.cmap[cp]
            kern = gaps.kern(LETTER + chr(cp))
            gap = round(gaps.distance(NESTED, name, width + kern))
            # nearer than ǩ itself: not the pairs whose feet or arms are that near anyway
            if gap < min(MIN_GAP, gaps.gap(LETTER + chr(cp))):
                found[name] = gap, kern + min(MIN_GAP, gaps.gap(LETTER + chr(cp))) - gap
    pairs = {(NESTED, name): (buildValue({"XAdvance": kern}), None) for name, (_, kern) in found.items()}
    gpos = ttfont["GPOS"].table
    lookup = gpos.LookupList.Lookup[latin_lookup(gpos)]
    lookup.SubTable[:0] = buildPairPosGlyphs(pairs, ttfont.getReverseGlyphMap())
    lookup.SubTableCount = len(lookup.SubTable)
    return found


def add_nested_k_caron(ttfont, style, lookup_index):
    """Add uni01E9.nested. Returns report lines."""
    cmap = ttfont.getBestCmap()
    name = cmap[ord(LETTER)]
    letter, caron = nested(ttfont, style, cmap[0x030C])
    outline = [segment for contour in letter + caron for segment in contour]
    _set_outline(ttfont, NESTED, outline)
    _replace_outline(ttfont, NESTED, outline, ttfont["hmtx"][name][0])
    ttfont["GDEF"].table.GlyphClassDef.classDefs[NESTED] = 1   # base
    anchor = _copy_anchors(ttfont, style, lookup_index, name)
    _kern_like(ttfont, [(NESTED, name)])
    apart = _kern_apart(ttfont)
    left, foot, right, top = (round(v) for v in _contour_bounds(caron))
    return [f"{NESTED}: caron {left}..{right}, {foot}..{top}, width {ttfont['hmtx'][name][0]}; above anchor {anchor}; "
            f"{len(apart)} pairs kerned apart (closest was {min((g for g, _ in apart.values()), default=None)})"]
