# font_patching_gsub.py
"""
GSUB-patching stage of the patching pipeline.

Rebuilds the whole GSUB: Libertinus's own feature files (data/fea/libertinus)
with the style's human-curated ccmp.fea in place of upstream's, while
preserving GPOS and GDEF. (Until 2026-11-30 only ccmp.fea was compiled, which
dropped the other 25 features from the patched fonts.)
"""

from io import StringIO

from fontTools.feaLib.builder import Builder
from fontTools.ttLib.tables import otTables

from .libertinus_features import gsub_feature_text


def _merge_mark_glyph_sets(ttfont, built_gdef):
    """
    Carry the mark glyph sets of the .fea (UseMarkFilteringSet, e.g. ccmp's
    dot removal) into the restored GDEF. The builder numbers its sets from 0,
    and the original GDEF has sets of its own (regular's set 0 is U+0305
    U+0332), so each built set is appended (or matched to an identical set)
    and the new GSUB's MarkFilteringSet indices are renumbered (2026-11-27).
    GPOS is the original's and keeps the original numbering.
    """
    built = getattr(built_gdef.table, "MarkGlyphSetsDef", None) if built_gdef is not None else None
    if built is None or not built.Coverage:
        return
    gdef = ttfont["GDEF"].table
    if getattr(gdef, "MarkGlyphSetsDef", None) is None:
        gdef.MarkGlyphSetsDef = otTables.MarkGlyphSetsDef()
        gdef.MarkGlyphSetsDef.MarkSetTableFormat = 1
        gdef.MarkGlyphSetsDef.Coverage = []
        gdef.Version = max(gdef.Version, 0x00010002)
    sets = gdef.MarkGlyphSetsDef.Coverage
    remap = {}
    for i, cov in enumerate(built.Coverage):
        glyphs = set(cov.glyphs)
        match = next((k for k, c in enumerate(sets) if set(c.glyphs) == glyphs), None)
        if match is None:
            sets.append(cov)
            match = len(sets) - 1
        remap[i] = match
    gdef.MarkGlyphSetsDef.MarkSetCount = len(sets)
    for lookup in ttfont["GSUB"].table.LookupList.Lookup:
        if lookup.LookupFlag & 0x0010:
            lookup.MarkFilteringSet = remap[lookup.MarkFilteringSet]


def _drop_feature_names(ttfont):
    """Remove the stylistic-set names of the old GSUB (ss01 ...); the builder adds them again."""
    ids = set()
    for record in ttfont["GSUB"].table.FeatureList.FeatureRecord:
        params = record.Feature.FeatureParams
        name_id = getattr(params, "UINameID", None)
        if name_id:
            ids.add(name_id)
    names = ttfont["name"]
    names.names = [rec for rec in names.names if rec.nameID not in ids]


def patch_gsub_ccmp(ttfont, font_key: str, ccmp_path="default") -> None:
    """
    Rebuild GSUB from Libertinus's features with the human-curated ccmp.fea.

    - Save original GPOS and GDEF
    - Run feaLib Builder on the whole feature text (which rebuilds GSUB and nukes GPOS and GDEF)
    - Restore original GPOS and GDEF, and merge in the new mark glyph sets

    ccmp_path=None compiles upstream's own ccmp.fea. A feature error, or a
    feature lost in the rebuild, stops the patch.
    """
    if ccmp_path == "default":
        ccmp_path = f"data/fea/{font_key}/ccmp.fea"

    def tags():
        return {r.FeatureTag for r in ttfont["GSUB"].table.FeatureList.FeatureRecord}

    before = tags()
    original_gpos = ttfont["GPOS"]
    original_gdef = ttfont["GDEF"]  # glyph classes and mark glyph sets, which GPOS lookups use

    text = gsub_feature_text(ttfont, font_key, ccmp_path)
    _drop_feature_names(ttfont)
    Builder(ttfont, StringIO(text)).build()
    built_gdef = ttfont["GDEF"] if "GDEF" in ttfont else None

    ttfont["GPOS"] = original_gpos
    ttfont["GDEF"] = original_gdef
    _merge_mark_glyph_sets(ttfont, built_gdef)

    lost = before - tags()
    if lost:
        raise ValueError(f"[{font_key}] GSUB features lost in the rebuild: {sorted(lost)}")
    print(f"Rebuilt GSUB ({len(tags())} features) with {ccmp_path}")
