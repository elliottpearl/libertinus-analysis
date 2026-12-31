"""
Mark-to-mark positioning for two above marks on a letter (ɔ̃́), stage 9d of the
patching pipeline (after the overhang lookup, so that its lookup is the last in
GPOS). Decided 2026-12-24; test sheet: tex/tilde_stacks_test_sheet.pdf.

Where Unicode has the letter with the first mark (ã), the shaper composes it and
the second mark attaches to that letter: stage 9a (font_patching_stacking.py).
Where it has not (ɔ̃ ɛ̃ ɪ̃ ʊ̃ ɨ̃), the first mark stays a glyph, and without a
mark-to-mark anchor the second lands on it. The rule is stage 9a's, so that both
paths look alike:

    Y  CLEARANCE above the first mark's top; CAPITAL_CLEARANCE if either mark is a
       capital form (a flat second mark hangs lower from its anchor: Ɔ̄́ like Ā́);
    X  the first mark's own axis: its mark-to-base anchor, carried up along the slant.

The second mark attaches by its mark-to-base anchor, so it keeps the offset it has
over a letter. The lookup covers every mark of the above class but the
superscript forms (.sups), whose few anchors stay the designer's; it is the last in GPOS,
and so overrides the designer's few mark-to-mark anchors and the dot lookup.

Two marks below (d̪̥, 2026-12-28; tex/below_stacks_test_sheet.pdf): the same, mirrored, in a
second subtable: the second mark's anchor is BELOW_CLEARANCE under the first
mark's lowest point, on the first mark's axis. Precomposed letters: stage 9a.

The double acute and double grave (2026-12-29; DOUBLES) hang lower from their anchors than
the other marks: as second marks they stood 2 to 7 above the first, and in semibold the
double acute touched it. As a second mark on lowercase each now has its foot at the height
of the single acute's or grave's, moved along the slant. The first mark's anchor serves every
second mark, so it is the double accent's own anchor that differs: in the mark-to-mark
lookup, and, for stage 9a's lowercase letters (ã), in a mark-to-base lookup of these two
marks alone (add_double_accents), after the main one. Over a plain letter nothing changes.

SECOND_RAISE moves other marks in the same way, by a number of units along the slant, where a style has them nearer or
further as second marks than the other styles; on capitals and ascenders too.
"""

from fontTools.otlLib.builder import buildAnchor, buildMarkBasePosSubtable
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib.tables import otTables as ot

from .font_patching_inherit import find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph
from .font_patching_stacking import (
    ABOVE, BELOW, BELOW_CLEARANCE, CAPITAL_CLEARANCE, CLEARANCE, SLOPE, ascender_letters, capital_letters, lowercase_letters,
)


# Double accent: the single one whose foot it takes as a second mark. The capital forms have room enough.
DOUBLES = {0x030B: 0x0301, 0x030F: 0x0300}
# {style: {mark glyph: units}}: a second mark stands that much higher (negative: lower) than its anchor over a letter puts it.
# Regular's macron hangs lower from its anchor than the other styles', its capital diaeresis higher: with these the gap to the
# first mark is that of the other styles (approved 2026-12-31, tex/second_marks_test_sheet.pdf).
SECOND_RAISE = {"regular": {"uni0304": 18, "dieresis.cap": -16}}


def above_marks(ttfont, lookup_index):
    """{glyph: (x, y)}: the mark-to-base anchors of the above class."""
    acute = ttfont.getBestCmap()[0x0301]
    sub = next(s for s in find_mark_to_base_subtables(ttfont, lookup_index) if acute in s.MarkCoverage.glyphs)
    return {g: (r.MarkAnchor.XCoordinate, r.MarkAnchor.YCoordinate)
            for g, r in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord) if r.Class == ABOVE and not g.endswith(".sups")}


# Not marks below a Latin letter that others can hang from: the Hebrew meteg, the iota subscript
# (it sorts after the marks above) and the double arrow, drawn over two letters. The low line U+0332 is an
# underline: its forms as wide as the letter (uni0332.500, chosen by the font's GSUB) stand at one height, so
# that they join under a word, and have no anchor. A doubled one stays one line, as in the released fonts.
NOT_STACKED = {0x05BD, 0x0332, 0x0345, 0x0362}


def below_marks(ttfont, lookup_index):
    """{glyph: (x, y)}: the mark-to-base anchors of the below class."""
    cmap = ttfont.getBestCmap()
    left_out = {cmap.get(cp) for cp in NOT_STACKED}
    sub = next(s for s in find_mark_to_base_subtables(ttfont, lookup_index) if cmap[0x0323] in s.MarkCoverage.glyphs)
    return {g: (r.MarkAnchor.XCoordinate, r.MarkAnchor.YCoordinate)
            for g, r in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord) if r.Class == BELOW and g not in left_out}


def first_mark_anchors_below(ttfont, style, lookup_index, clearance=BELOW_CLEARANCE):
    """{glyph: {0: (x, y)}}: where a second mark attaches to each mark below."""
    glyphs, out = ttfont.getGlyphSet(), {}
    for g, (x, y) in below_marks(ttfont, lookup_index).items():
        pen = BoundsPen(glyphs)
        glyphs[g].draw(pen)
        if pen.bounds:
            anchor_y = round(pen.bounds[1]) - clearance
            out[g] = {0: (round(x + (anchor_y - y) * SLOPE[style]), anchor_y)}
    return out


def double_accent_anchors(ttfont, style, lookup_index):
    """{glyph: (x, y)}: the anchors of the double acute and double grave as second marks."""
    cmap, glyphs, marks, out = ttfont.getBestCmap(), ttfont.getGlyphSet(), above_marks(ttfont, lookup_index), {}

    def foot(glyph):
        pen = BoundsPen(glyphs)
        glyphs[glyph].draw(pen)
        return pen.bounds[1] - marks[glyph][1]
    for double, single in DOUBLES.items():
        x, y = marks[cmap[double]]
        rise = foot(cmap[single]) - foot(cmap[double])
        out[cmap[double]] = (round(x - rise * SLOPE[style]), round(y - rise))
    return out


def raised_anchors(ttfont, style, lookup_index):
    """{glyph: (x, y)}: the anchors of the marks of SECOND_RAISE as second marks."""
    marks = above_marks(ttfont, lookup_index)
    return {g: (round(marks[g][0] - rise * SLOPE[style]), marks[g][1] - rise) for g, rise in SECOND_RAISE.get(style, {}).items()}


def add_double_accents(ttfont, style, lookup_index):
    """Append the mark-to-base lookup of the double accents on stage 9a's lowercase letters, and of SECOND_RAISE's marks on
    all of its letters. Returns the number of letters."""
    cmap, gpos = ttfont.getBestCmap(), ttfont["GPOS"].table
    marks, raised = double_accent_anchors(ttfont, style, lookup_index), raised_anchors(ttfont, style, lookup_index)
    sub = next(s for s in find_mark_to_base_subtables(ttfont, lookup_index) if cmap[0x030B] in s.MarkCoverage.glyphs)
    bases = {}
    lowercase = {letter for letter, _ in lowercase_letters(cmap)}
    others = [letter for letter, _ in [*capital_letters(cmap), *ascender_letters(cmap)] if letter not in lowercase] if raised else []
    for letter in [*(l for l, _ in lowercase_letters(cmap)), *others]:
        record, _ = get_base_record_for_glyph(sub, cmap[ord(letter)])
        xy = get_anchor_from_baserec(record, ABOVE) if record is not None else None
        if xy:
            classes = ([0] if letter in lowercase else []) + ([1] if raised else [])
            bases[cmap[ord(letter)]] = {c: buildAnchor(*xy) for c in classes}
    main, lookup = gpos.LookupList.Lookup[lookup_index], ot.Lookup()
    lookup.LookupType, lookup.LookupFlag, lookup.SubTableCount = 4, main.LookupFlag, 1
    if hasattr(main, "MarkFilteringSet"):
        lookup.MarkFilteringSet = main.MarkFilteringSet
    lookup.SubTable = [buildMarkBasePosSubtable({g: (c, buildAnchor(*xy)) for c, group in enumerate((marks, raised)) for g, xy in group.items()}, bases, ttfont.getReverseGlyphMap())]
    gpos.LookupList.Lookup.append(lookup)
    index = len(gpos.LookupList.Lookup) - 1
    gpos.LookupList.LookupCount = index + 1
    for r in gpos.FeatureList.FeatureRecord:
        if r.FeatureTag == "mark" and lookup_index in r.Feature.LookupListIndex:
            r.Feature.LookupListIndex.append(index)
            r.Feature.LookupCount = len(r.Feature.LookupListIndex)
    return len(bases)


def is_flat(glyph):
    return glyph.endswith(".cap")


def first_mark_anchors(ttfont, style, lookup_index):
    """{glyph: {0: (x, y), 1: (x, y)}}: where an ordinary (0) and a flat (1) second mark attach to each above mark."""
    glyphs, out = ttfont.getGlyphSet(), {}
    for g, (x, y) in above_marks(ttfont, lookup_index).items():
        pen = BoundsPen(glyphs)
        glyphs[g].draw(pen)
        if pen.bounds:
            out[g] = {}
            for flat in (0, 1):
                anchor_y = round(pen.bounds[3]) + (CAPITAL_CLEARANCE if flat or is_flat(g) else CLEARANCE)
                out[g][flat] = (round(x + (anchor_y - y) * SLOPE[style]), anchor_y)
    return out


def _add_to_feature(gpos, index):
    """Append the lookup to every mkmk feature; give one to each language system that has none."""
    records = gpos.FeatureList.FeatureRecord
    for r in records:
        if r.FeatureTag == "mkmk":
            r.Feature.LookupListIndex = [*r.Feature.LookupListIndex, index]
            r.Feature.LookupCount = len(r.Feature.LookupListIndex)
    systems = []
    for s in gpos.ScriptList.ScriptRecord:
        systems += [ls for ls in [s.Script.DefaultLangSys, *(l.LangSys for l in s.Script.LangSysRecord)] if ls]
    without = [ls for ls in systems if not any(records[i].FeatureTag == "mkmk" for i in ls.FeatureIndex)]
    if not without:
        return
    new = ot.FeatureRecord()
    new.FeatureTag, new.Feature = "mkmk", ot.Feature()
    new.Feature.FeatureParams, new.Feature.LookupListIndex, new.Feature.LookupCount = None, [index], 1
    records.append(new)
    for ls in without:
        ls.FeatureIndex.append(len(records) - 1)
    order = sorted(range(len(records)), key=lambda k: records[k].FeatureTag)     # records stay sorted by tag
    place = {old: k for k, old in enumerate(order)}
    gpos.FeatureList.FeatureRecord = [records[k] for k in order]
    gpos.FeatureList.FeatureCount = len(records)
    for ls in systems:
        ls.FeatureIndex = sorted(place[k] for k in ls.FeatureIndex)
        ls.FeatureCount = len(ls.FeatureIndex)
        if ls.ReqFeatureIndex != 0xFFFF:
            ls.ReqFeatureIndex = place[ls.ReqFeatureIndex]


def _mark_mark_subtable(ttfont, second, first):
    """second: {glyph: (class, (x, y))}; first: {glyph: {class: (x, y)}}."""
    built = buildMarkBasePosSubtable({g: (c, buildAnchor(*xy)) for g, (c, xy) in second.items()},
                                     {g: {c: buildAnchor(*xy) for c, xy in a.items()} for g, a in first.items()}, ttfont.getReverseGlyphMap())
    sub = ot.MarkMarkPos()      # MarkBasePos's layout under other names
    sub.Format, sub.ClassCount = 1, built.ClassCount
    sub.Mark1Coverage, sub.Mark1Array, sub.Mark2Coverage = built.MarkCoverage, built.MarkArray, built.BaseCoverage
    sub.Mark2Array = ot.Mark2Array()
    sub.Mark2Array.Mark2Record = []
    for record in built.BaseArray.BaseRecord:
        r = ot.Mark2Record()
        r.Mark2Anchor = record.BaseAnchor
        sub.Mark2Array.Mark2Record.append(r)
    sub.Mark2Array.Mark2Count = len(sub.Mark2Array.Mark2Record)
    return sub


def add_mark_to_mark(ttfont, style, lookup_index):
    """Append the lookup. Returns first_mark_anchors() and first_mark_anchors_below()."""
    above = first_mark_anchors(ttfont, style, lookup_index)
    below = first_mark_anchors_below(ttfont, style, lookup_index)
    second = {**above_marks(ttfont, lookup_index), **double_accent_anchors(ttfont, style, lookup_index),
              **raised_anchors(ttfont, style, lookup_index)}
    subtables = [
        _mark_mark_subtable(ttfont, {g: (int(is_flat(g)), xy) for g, xy in second.items()}, above),
        _mark_mark_subtable(ttfont, {g: (0, xy) for g, xy in below_marks(ttfont, lookup_index).items()}, below),
    ]
    lookup = ot.Lookup()
    lookup.LookupType, lookup.LookupFlag, lookup.SubTable, lookup.SubTableCount = 6, 0, subtables, len(subtables)
    gpos = ttfont["GPOS"].table
    gpos.LookupList.Lookup.append(lookup)
    gpos.LookupList.LookupCount = len(gpos.LookupList.Lookup)
    _add_to_feature(gpos, len(gpos.LookupList.Lookup) - 1)
    return above, below


def patch_mark_to_mark(ttfont, style, lookup_index):
    """Stage 9d. Returns report lines."""
    old = above_marks(ttfont, lookup_index)
    new = {**double_accent_anchors(ttfont, style, lookup_index), **raised_anchors(ttfont, style, lookup_index)}
    count = add_double_accents(ttfont, style, lookup_index)     # before the mark-to-mark lookup, which must be the last
    above, below = add_mark_to_mark(ttfont, style, lookup_index)
    index = len(ttfont["GPOS"].table.LookupList.Lookup) - 1
    return [f"double accents as second marks, lookup {index - 1}, {count} letters: " + ", ".join(f"{g} {old[g]} -> {xy}" for g, xy in new.items()),
            f"mark-to-mark lookup {index}: {len(above)} above marks, each over any other; {len(below)} below marks, each under any other"]
