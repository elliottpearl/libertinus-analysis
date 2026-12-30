# font_patching_gravekern.py
"""
Space between f ʃ ʄ and a letter with the double grave, stage 9e2 of the patching pipeline (after the Latin kerning).
Decided 2026-12-29, when the double grave had moved left, its feet evenly about the anchor, and touched these letters.

A chaining lookup in `kern` widens the first letter by what the pair needs to keep MIN_GAP, the nearest distance, between
it and the accent, on top of the pair's own kern, and by nothing where the accent clears it anyway. The composed letters
(ə̏) need the chaining, as a pair cannot see the mark; the precomposed ones (ȁ) are in the same lookup. A mark below between
the letter and the double grave is allowed for by further rules. The amounts are measured from the outlines and anchors, for
the glyph that the font's own substitutions leave before the letter: f.short before ȉ (calt), the ligature of ff.

The lookup is appended after stage 9d's, which stays the last that attaches marks.
"""

import math
import unicodedata

import uharfbuzz as hb

from .font_patching_capmarks import ABOVE
from .font_patching_inherit import find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph, glyph_points
from .font_patching_kerning import MIN_GAP, Gaps, latin_lookup
from .font_patching_overhang import BELOW_CLASS, _chain, _lookup, _mark_record, _single_pos

GRAVE = "\u030F"
FIRST = ("f", "ff", "ʃ", "ʄ")
LETTERS = "aeiourzɑæɐɒəɛɜɔɪɨʉʊʌɤɯøœɵɘʏyạẹịọụỵṛẓḛḭṵẕ"   # the vowels, r and z; those with a mark below in one glyph
STEP = 5       # units: the kerns are rounded up to it
LOW = 380      # the ink below this height is the letters', whose distance is not changed
MOST = 165     # a larger kern would mean an error


def _placed(ttfont, lookup_index, letter):
    """(glyphs after the first letter without marks below, points of the letter with its double grave), or None."""
    cmap, glyphset = ttfont.getBestCmap(), ttfont.getGlyphSet()
    char = unicodedata.normalize("NFC", letter + GRAVE)
    if len(char) == 1:
        return ([cmap[ord(char)]], glyph_points(glyphset, cmap[ord(char)])) if ord(char) in cmap else None
    base, mark = cmap.get(ord(letter)), cmap[ord(GRAVE)]
    dotless = f"{base}.dotless"
    if dotless in ttfont.getReverseGlyphMap():   # ɨ loses its dot under the accent
        base = dotless
    sub, record = _mark_record(ttfont, lookup_index, mark)
    row = get_base_record_for_glyph(sub, base)[0] if base else None
    xy = get_anchor_from_baserec(row, ABOVE) if row is not None else None
    if xy is None:
        return None
    dx, dy = xy[0] - record.MarkAnchor.XCoordinate, xy[1] - record.MarkAnchor.YCoordinate
    return [base, mark], glyph_points(glyphset, base) + [(x + dx, y + dy) for x, y in glyph_points(glyphset, mark)]


def _edge(points, side):
    """{height: x of the outermost ink at it}; side: max for the right edge, min for the left."""
    edge = {}
    for x, y in points:
        if y > LOW:
            edge[round(y)] = side(edge.get(round(y), x), x)
    return edge


def _needed(first, second):
    """How far second must move right for the nearest distance to be MIN_GAP, rounded up to STEP; 0 if it clears."""
    right, left = _edge(first, max), _edge(second, min)
    shift = max((x + math.sqrt(MIN_GAP**2 - d * d) - left[y + d] for y, x in right.items()
                 for d in range(1 - MIN_GAP, MIN_GAP) if y + d in left), default=0)
    return max(0, math.ceil(shift / STEP) * STEP)


def _before(ttfont, gaps, text, letter):
    """(last glyph of text, its advance with the kern before letter), all the font's features on."""
    buffer = hb.Buffer()
    buffer.add_str(text + letter)
    buffer.guess_segment_properties()
    hb.shape(gaps.hb, buffer)
    last = max(i for i, info in enumerate(buffer.glyph_infos) if info.cluster < len(text))
    return ttfont.getGlyphName(buffer.glyph_infos[last].codepoint), buffer.glyph_positions[last].x_advance


def grave_kerns(ttfont, lookup_index):
    """{(first glyph, following glyphs): kern}."""
    gaps, glyphset, out = Gaps(ttfont), ttfont.getGlyphSet(), {}
    for letter in LETTERS:
        placed = _placed(ttfont, lookup_index, letter)
        if placed is None:
            continue
        following, second = placed
        char = unicodedata.normalize("NFC", letter + GRAVE)
        for text in FIRST:
            # a dotless form comes from stage 10's GSUB, not yet in the font; f stays long before it, as before ı
            name, start = _before(ttfont, gaps, text, "ı" if following[0].endswith(".dotless") else char)
            kern = _needed(glyph_points(glyphset, name), [(x + start, y) for x, y in second])
            if kern > MOST:
                raise ValueError(f"{name} {char}: kern {kern}")
            if kern:
                out[name, tuple(following)] = kern
    return out


def patch_grave_kerning(ttfont, lookup_index):
    """Append the lookups and add the chaining one to `kern`. Returns a report."""
    gpos, kerns = ttfont["GPOS"].table, grave_kerns(ttfont, lookup_index)
    lookups, latin = gpos.LookupList.Lookup, latin_lookup(gpos)
    below = [g for s in find_mark_to_base_subtables(ttfont, lookup_index)
             for g, r in zip(s.MarkCoverage.glyphs, s.MarkArray.MarkRecord) if r.Class == BELOW_CLASS]
    groups, singles, chains = {}, {}, []
    for (first, following), kern in kerns.items():
        groups.setdefault((first, kern, following[1:]), []).append(following[0])
    for (first, kern, mark), letters in sorted(groups.items()):
        if (first, kern) not in singles:
            lookups.append(_single_pos(ttfont, {first: kern}))
            singles[first, kern] = len(lookups) - 1
        ahead = [[letters, list(mark)], [letters, below, list(mark)]] if mark else [[letters]]
        chains.extend(_chain(ttfont, [first], a, singles[first, kern]) for a in ahead)
    lookups.append(_lookup(8, chains))
    index = len(lookups) - 1
    gpos.LookupList.LookupCount = len(lookups)
    for record in gpos.FeatureList.FeatureRecord:
        if record.FeatureTag == "kern" and latin in record.Feature.LookupListIndex:
            record.Feature.LookupListIndex.append(index)
            record.Feature.LookupCount = len(record.Feature.LookupListIndex)
    return [f"double grave after f ʃ ʄ: {len(kerns)} pairs, kerns {min(kerns.values())} to {max(kerns.values())}; lookup {index}, {len(chains)} rules"]
