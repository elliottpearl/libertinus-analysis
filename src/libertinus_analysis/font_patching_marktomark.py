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
"""

from fontTools.otlLib.builder import buildAnchor, buildMarkBasePosSubtable
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib.tables import otTables as ot

from .font_patching_inherit import find_mark_to_base_subtables
from .font_patching_stacking import ABOVE, BELOW, BELOW_CLEARANCE, CAPITAL_CLEARANCE, CLEARANCE, SLOPE


def above_marks(ttfont, lookup_index):
    """{glyph: (x, y)}: the mark-to-base anchors of the above class."""
    acute = ttfont.getBestCmap()[0x0301]
    sub = next(s for s in find_mark_to_base_subtables(ttfont, lookup_index) if acute in s.MarkCoverage.glyphs)
    return {g: (r.MarkAnchor.XCoordinate, r.MarkAnchor.YCoordinate)
            for g, r in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord) if r.Class == ABOVE and not g.endswith(".sups")}


# Not marks below a Latin letter that others can hang from: the Hebrew meteg, the iota subscript
# (it sorts after the marks above) and the double arrow, drawn over two letters.
NOT_STACKED = {0x05BD, 0x0345, 0x0362}


def below_marks(ttfont, lookup_index):
    """{glyph: (x, y)}: the mark-to-base anchors of the below class."""
    cmap = ttfont.getBestCmap()
    left_out = {cmap.get(cp) for cp in NOT_STACKED}
    sub = next(s for s in find_mark_to_base_subtables(ttfont, lookup_index) if cmap[0x0323] in s.MarkCoverage.glyphs)
    anchors = {g: (r.MarkAnchor.XCoordinate, r.MarkAnchor.YCoordinate)
               for g, r in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord) if r.Class == BELOW and g not in left_out}
    # The low lines as wide as their letter (uni0332.450, chosen by the font's GSUB) have no anchor: at their middle, as high as U+0332's.
    glyphs = ttfont.getGlyphSet()
    for g in ttfont.getGlyphOrder():
        if g.startswith("uni0332.") and g not in anchors:
            pen = BoundsPen(glyphs)
            glyphs[g].draw(pen)
            anchors[g] = (round((pen.bounds[0] + pen.bounds[2]) / 2), anchors["uni0332"][1])
    return anchors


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
    subtables = [
        _mark_mark_subtable(ttfont, {g: (int(is_flat(g)), xy) for g, xy in above_marks(ttfont, lookup_index).items()}, above),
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
    above, below = add_mark_to_mark(ttfont, style, lookup_index)
    index = len(ttfont["GPOS"].table.LookupList.Lookup) - 1
    return [f"mark-to-mark lookup {index}: {len(above)} above marks, each over any other; {len(below)} below marks, each under any other"]
