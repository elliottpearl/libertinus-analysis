#!/usr/bin/env python3
"""
Compare the fonts built from the SFDs (font_source.py) with the released OTFs, table by table.
Writes nothing.

Expected: the same outlines, metrics and character map, and the same mark placement and kerning.
GPOS numbers its kerning classes differently, so it is compared by effect, not as XML. Known difference:
one contour of semibold f_f_j starts at another point (the same contour; its SFD has a stray point there),
which also changes its hint mask.
"""

import io
import os
from itertools import accumulate

from fontTools.pens.recordingPen import DecomposingRecordingPen

from libertinus_analysis.font_source import STYLES, open_original, set_source

os.environ["LIBERTINUS_CACHE"] = "off"  # this checks the build itself
IGNORED = {"GlyphOrder", "CFF ", "GPOS"}


def xml(font, tag):
    out = io.StringIO()
    font.saveXML(out, tables=[tag], writeVersion=False)
    return "\n".join(line for line in out.getvalue().splitlines()
                     if "checkSumAdjustment" not in line and "<modified " not in line)


def subtables(lookup):
    return [getattr(sub, "ExtSubTable", sub) for sub in lookup.SubTable]


def marks_and_kerning(font):
    """({(lookup, base, mark): offset}, {(lookup, left, right): value})"""
    marks, kern = {}, {}
    for i, lookup in enumerate(font["GPOS"].table.LookupList.Lookup):
        for sub in subtables(lookup):
            if sub.LookupType == 4:
                for base, rec in zip(sub.BaseCoverage.glyphs, sub.BaseArray.BaseRecord):
                    for mark, m in zip(sub.MarkCoverage.glyphs, sub.MarkArray.MarkRecord):
                        a = rec.BaseAnchor[m.Class]
                        if a:
                            marks[i, base, mark] = (a.XCoordinate - m.MarkAnchor.XCoordinate,
                                                    a.YCoordinate - m.MarkAnchor.YCoordinate)
            elif sub.LookupType == 2 and sub.Format == 2:
                second = {}
                for g, c in sub.ClassDef2.classDefs.items():
                    second.setdefault(c, []).append(g)
                for left in sub.Coverage.glyphs:
                    record = sub.Class1Record[sub.ClassDef1.classDefs.get(left, 0)]
                    for c, cell in enumerate(record.Class2Record):
                        value = getattr(cell.Value1, "XAdvance", 0) if cell.Value1 else 0
                        for right in second.get(c, ()) if value else ():
                            kern[i, left, right] = value
            elif sub.LookupType == 2:
                for left, pairs in zip(sub.Coverage.glyphs, sub.PairSet):
                    for r in pairs.PairValueRecord:
                        kern[i, left, r.SecondGlyph] = getattr(r.Value1, "XAdvance", 0) if r.Value1 else 0
    return marks, {k: v for k, v in kern.items() if v}


def other_gpos(font):
    return [l.LookupType for l in font["GPOS"].table.LookupList.Lookup], \
        [(r.FeatureTag, tuple(r.Feature.LookupListIndex)) for r in font["GPOS"].table.FeatureList.FeatureRecord]


def hints(font):
    """{glyph: (stems, masks)}: the stems as positions, however they are encoded (a vstem may be
    implied before a hintmask), and the hint masks in order."""
    font["CFF "].cff.desubroutinize()
    strings = font["CFF "].cff.topDictIndex[0].CharStrings

    def pairs(nums):
        pos = list(accumulate(nums[len(nums) % 2:]))  # an odd count starts with the width
        return [(pos[k], pos[k + 1]) for k in range(0, len(pos), 2)]

    out = {}
    for glyph in font.getGlyphOrder():
        strings[glyph].decompile()
        program = iter(strings[glyph].program)
        h, v, masks, nums = [], [], [], []
        for token in program:
            if isinstance(token, (int, float)):
                nums.append(token)
                continue
            if token in ("hstem", "hstemhm"):
                h += pairs(nums)
            elif token in ("vstem", "vstemhm"):
                v += pairs(nums)
            elif token in ("hintmask", "cntrmask"):
                v += pairs(nums)
                masks.append((token, bytes(next(program))))
            nums = []
        out[glyph] = ((h, v), masks)
    return out


for style in STYLES:
    set_source("otf")
    release = open_original(style)
    set_source("sfd")
    built = open_original(style)

    tables = [t for t in sorted(set(release.keys()) | set(built.keys())) if t not in IGNORED
              and ((t in release) != (t in built) or xml(release, t) != xml(built, t))]
    gr, gb = release.getGlyphSet(), built.getGlyphSet()
    outlines = []
    for glyph in release.getGlyphOrder():
        p, q = DecomposingRecordingPen(gr), DecomposingRecordingPen(gb)
        gr[glyph].draw(p)
        gb[glyph].draw(q)
        if p.value != q.value:
            outlines.append(glyph)
    (m1, k1), (m2, k2) = marks_and_kerning(release), marks_and_kerning(built)
    s1, s2 = hints(release), hints(built)
    print(f"[{style}] glyph order same: {release.getGlyphOrder() == built.getGlyphOrder()}; "
          f"mark pairs same: {m1 == m2} ({len(m1)}); kerning pairs same: {k1 == k2} ({len(k1)}); "
          f"GPOS lookups and features same: {other_gpos(release) == other_gpos(built)}")
    print(f"    tables that differ (GPOS and CFF apart): {tables or 'none'}; "
          f"outlines that differ: {outlines or 'none'}; "
          f"glyphs with other stem hints: {sum(s1[g][0] != s2[g][0] for g in s1)}, other hint masks: "
          f"{sum(s1[g][1] != s2[g][1] for g in s1)} of {len(s1)}")
