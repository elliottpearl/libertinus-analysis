# font_patching_overhang.py
"""
Space after a letter with a right-hand mark, stage 9c of the patching pipeline
(after the dot lookup). Decided 2026-12-24; U+031A changed 2026-12-27.

The comma above right U+0315 and the left angle above U+031A add no width, so
they can run into a tall next glyph: t̚] l̕k. (Gentium Plus and Noto Serif
always add width for them.) A chaining lookup in `mark` widens the letter. The
advance is added to the letter, because shapers set a mark's own advance to
zero.

U+0315 belongs to its letter: the letter is widened by what the pair needs to
keep MIN_CLEAR units between the mark and the next glyph, and by nothing
before a glyph that clears it anyway. The mark's height is the same on every
letter the patch gives an anchor, so the space needed splits into a part of
the letter (how far the mark overhangs) and a part of the next glyph (how far
left its ink comes at that height). The next glyphs are grouped by that part
in steps of STEP, rounded up, one rule per group.

U+031A stands after its letter like ʰ (stage 7d), so the letter is always
widened by the mark's width (mark_widths): more before ˈ, and more before a
glyph that would still come within MIN_CLEAR (T in regular).

A mark above or below between the letter and the mark (t̪̚ ɡ̊̚) is allowed for
by further rules (U+0315: below only).
"""

import math

from fontTools.ttLib.tables import otTables

from data.ipa.ipa_unicode import unicode_groups

from .font_patching_aboveright import CLASS as COMMA_CLASS
from .font_patching_aboveright import CAPITALS, COMMA, CONSONANTS, leftmost_shift
from .font_patching_corneranchors import BASES, CORNER_CLASS, STRESS, mark_widths
from .font_patching_inherit import (
    find_mark_to_base_subtables,
    get_anchor_from_baserec,
    get_base_record_for_glyph,
    glyph_points,
)

MIN_CLEAR = 25   # units between the mark's ink and the next glyph's
STEP = 20        # units: width of a group of next glyphs
CORNER = 0x031A
ABOVE_CLASS, BELOW_CLASS = 0, 2

NEXT = (
    [ord(c) for c in "([{⟨〈‹«)]}/|\\!?'\"’”ʼˈˌːˑ⟩〉›»˥˦˧˨˩ʰʱʲʳʷˠˤˀˡⁿᵏᵖᵗ*+=0123456789"]
    + list(range(0x41, 0x5B)) + list(range(0x61, 0x7B)) + list(range(0xC0, 0x180))
    + [cp for g in ("BASE_LATIN", "BASE_IPA") for cp in unicode_groups[g]["items"]]
)


def _coverage(ttfont, glyphs):
    c = otTables.Coverage()
    c.glyphs = sorted(set(glyphs), key=ttfont.getGlyphID)
    return c


def _mark_record(ttfont, lookup_index, glyph):
    for sub in find_mark_to_base_subtables(ttfont, lookup_index):
        if glyph in sub.MarkCoverage.glyphs:
            return sub, sub.MarkArray.MarkRecord[sub.MarkCoverage.glyphs.index(glyph)]
    raise ValueError(f"{glyph} has no mark anchor")


def _overhangs(ttfont, lookup_index, mark, cls, letters):
    """{letter glyph: how far right of the letter's advance the mark's origin is placed}, and the mark's rise."""
    sub, rec = _mark_record(ttfont, lookup_index, mark)
    cmap, result, rises = ttfont.getBestCmap(), {}, set()
    for cp in letters:
        glyph = cmap.get(cp)
        record = get_base_record_for_glyph(sub, glyph)[0] if glyph else None
        xy = get_anchor_from_baserec(record, cls) if record is not None else None
        if xy is not None:
            result[glyph] = xy[0] - rec.MarkAnchor.XCoordinate - ttfont["hmtx"][glyph][0]
            rises.add(xy[1] - rec.MarkAnchor.YCoordinate)
    if len(rises) != 1:
        raise ValueError(f"{mark}: not at one height on its letters: {sorted(rises)}")
    return result, rises.pop()


def _next_groups(ttfont, mark, rise, step=STEP):
    """{limit: [glyphs]}: with the next glyph at the origin, the mark must not be right of limit."""
    glyphset, cmap = ttfont.getGlyphSet(), ttfont.getBestCmap()
    mirrored = [(-x, y + rise) for x, y in glyph_points(glyphset, mark)[::2]]
    groups = {}
    for cp in dict.fromkeys(NEXT):
        glyph = cmap.get(cp)
        pts = glyph_points(glyphset, glyph)[::2] if glyph else None
        if not pts:
            continue
        shift = leftmost_shift([(-x, y) for x, y in pts], mirrored, MIN_CLEAR)
        if shift > -math.inf:
            groups.setdefault(math.floor(-shift / step) * step, []).append(glyph)
    return groups


def _single_pos(ttfont, values):
    sub = otTables.SinglePos()
    sub.Format, sub.LookupType, sub.ValueFormat = 2, 1, 4   # XAdvance
    sub.Coverage = _coverage(ttfont, values)
    sub.Value = []
    for g in sub.Coverage.glyphs:
        v = otTables.ValueRecord()
        v.XAdvance = values[g]
        sub.Value.append(v)
    sub.ValueCount = len(sub.Value)
    return _lookup(1, [sub])


def _lookup(kind, subtables):
    lk = otTables.Lookup()
    lk.LookupType, lk.LookupFlag, lk.SubTable, lk.SubTableCount = kind, 0, subtables, len(subtables)
    return lk


def _chain(ttfont, letters, ahead, target):
    sub = otTables.ChainContextPos()
    sub.Format, sub.LookupType = 3, 8
    sub.BacktrackCoverage, sub.BacktrackGlyphCount = [], 0
    sub.InputCoverage, sub.InputGlyphCount = [_coverage(ttfont, letters)], 1
    sub.LookAheadCoverage, sub.LookAheadGlyphCount = [_coverage(ttfont, g) for g in ahead], len(ahead)
    rec = otTables.PosLookupRecord()
    rec.SequenceIndex, rec.LookupListIndex = 0, target
    sub.PosLookupRecord, sub.PosCount = [rec], 1
    return sub


def patch_overhang(ttfont, font_key, lookup_index):
    """Append the lookups and add the chaining one to `mark`. Returns a report."""
    gpos, cmap = ttfont["GPOS"].table, ttfont.getBestCmap()
    lookups, lines, chains = gpos.LookupList.Lookup, [], []
    main = find_mark_to_base_subtables(ttfont, lookup_index)
    above, below = ([g for s in main for g, r in zip(s.MarkCoverage.glyphs, s.MarkArray.MarkRecord) if r.Class == c]
                    for c in (ABOVE_CLASS, BELOW_CLASS))

    def add_rules(values, contexts):
        lookups.append(_single_pos(ttfont, values))
        chains.extend(_chain(ttfont, values, ahead, len(lookups) - 1) for ahead in contexts)

    mark = cmap[COMMA]
    overhang, rise = _overhangs(ttfont, lookup_index, mark, COMMA_CLASS, [ord(c) for c in CONSONANTS + CAPITALS])
    rules, widest = 0, (0, "", "")
    for limit, following in sorted(_next_groups(ttfont, mark, rise).items()):
        values = {g: round(o - limit) for g, o in overhang.items() if o > limit}
        if not values:
            continue
        add_rules(values, ([[mark], following], [below, [mark], following]))
        rules += 1
        top = max(values, key=values.get)
        widest = max(widest, (values[top], top, following[0]))
    lines.append(f"overhang: {mark}: {rules} groups of next glyphs; most space {widest[0]} ({widest[1]} before {widest[2]})")

    # U+031A: its width after every letter. The first rule that matches wins, so the plain width comes last.
    mark = cmap[CORNER]
    push, rise = _overhangs(ttfont, lookup_index, mark, CORNER_CLASS[font_key], BASES)
    width, before_stress = mark_widths(ttfont)
    stress = cmap[STRESS]
    more = {}   # the space, in steps of STEP over the width: the glyphs that need it
    for limit, following in _next_groups(ttfont, mark, rise, step=1).items():
        if -limit > width:
            more.setdefault(width + math.ceil((-limit - width) / STEP) * STEP, []).extend(g for g in following if g != stress)
    groups = [(before_stress, [stress])] + [(space, more[space]) for space in sorted(more) if more[space]]
    for space, following in groups + [(width, None)]:
        after = [following] if following else []
        add_rules({g: round(space + p) for g, p in push.items()},
                  [ahead + after for ahead in ([[mark]], [below, [mark]], [above, [mark]])])
    lines.append(f"overhang: {mark}: width {width}, before the stress mark {before_stress}; more for: "
                 + (", ".join(f"{' '.join(f)} ({s})" for s, f in groups[1:]) or "none"))

    lookups.append(_lookup(8, chains))
    index = len(lookups) - 1
    gpos.LookupList.LookupCount = len(lookups)
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag == "mark" and lookup_index in fr.Feature.LookupListIndex:
            fr.Feature.LookupListIndex.append(index)
            fr.Feature.LookupCount = len(fr.Feature.LookupListIndex)
    lines.append(f"overhang lookup {index}: {len(chains)} rules")
    return lines
