# font_patching_glyphclasses.py
"""
GDEF glyph-class fixes, in stage 1 of the patching pipeline (2026-12-23).

A mark that GDEF classes as a base (class 1) is a base to the shaper: a mark
after it attaches to it, or to nothing, instead of to the letter. Semibold
italic's caron.cap, which ccmp substitutes for U+030C after a capital, was
class 1 in the release: in B̌́ the acute was left at (0, 0), beside the letter,
and the dot above of Ṣ̌̇ did not take its capital form.

FIXES lists each fix with the class the release has, so a change upstream
is noticed (the stage raises) rather than overwritten unseen. Every other
glyph in a mark coverage of GPOS whose class is not mark is reported, not
changed (Hebrew patah.ganuv in every style: out of scope).
"""

MARK = 3

# font_key -> {glyph: (class in the release, class set by the patch)}
FIXES = {
    "semibold_italic": {"caron.cap": (1, MARK)},
}


def _gpos_mark_glyphs(ttfont):
    glyphs = set()
    for lookup in ttfont["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if lookup.LookupType == 9:
                sub = sub.ExtSubTable
            for attr in ("MarkCoverage", "Mark1Coverage"):
                cov = sub.__dict__.get(attr)
                if cov is not None:
                    glyphs.update(cov.glyphs)
    return glyphs


def fix_glyph_classes(ttfont, font_key):
    """Apply FIXES[font_key]; report the other marks of GPOS not classed as marks."""
    classes = ttfont["GDEF"].table.GlyphClassDef.classDefs
    report = []
    for glyph, (was, new) in FIXES.get(font_key, {}).items():
        if classes.get(glyph) != was:
            raise ValueError(f"[{font_key}] {glyph}: GDEF class {classes.get(glyph)}, expected {was}; review FIXES")
        classes[glyph] = new
        report.append(f"{glyph}: GDEF class {was} -> {new}")
    for glyph in sorted(_gpos_mark_glyphs(ttfont)):
        if classes.get(glyph) != MARK:
            report.append(f"{glyph}: GDEF class {classes.get(glyph)} but in a GPOS mark coverage (not changed)")
    return report
