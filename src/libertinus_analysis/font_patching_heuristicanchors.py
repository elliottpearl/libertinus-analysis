# font_patching_heuristicanchors.py
"""
Heuristic-anchor stage of the Libertinus patching pipeline (stage 6).

Gives every base in BASE_LATIN and BASE_IPA that lacks an above (class 0) or
below (class 2) anchor the anchor candidate of the anchor model
(get_anchor_candidate in fontmetrics_helpers.py; ANCHOR-HEURISTICS.md):
    Y: the ideal bounding box edge plus the clearance (get_aya / get_bya);
    X: roman → bbox midpoint; italic → W/2 + Y tan(theta) - K.

Only missing anchors are added; an existing anchor is never moved. The
candidates are computed from the patched font's own outlines (bbox and
advance, measured as fontmetrics_extractor measures them), so that glyphs
redrawn in stage 2 (ʅ) get the candidate of their new outline; for every
other glyph this equals the original font's fontmetrics.

Skipped:
    - glyphs with a canonical Unicode decomposition: stage 8 lets them
      inherit the anchors of their base;
    - glyphs missing from the font or from the fontmetrics.

Human-curated anchors (stage 7) overrule the anchors added here.
"""

import unicodedata

from libertinus_analysis import unicode_groups
from .fontmetrics_extractor import get_glyph_bbox
from .fontmetrics_helpers import get_anchor_candidate
from .font_patching_inherit import (
    ensure_base_record_for_glyph,
    find_mark_to_base_subtables,
    get_anchor_from_baserec,
    get_base_record_for_glyph,
    set_anchor_in_baserec,
)

BASE_GROUPS = ["BASE_LATIN", "BASE_IPA"]
ANCHOR_CLASSES = {0: "above", 2: "below"}

# Letters outside those groups that take the candidate too (2026-12-31): {codepoint: (classes, styles, None for all)}.
# ư and its toned forms in semibold italic: stage 9 cannot inherit u's anchor there, since the bowl was redrawn (fit 75%).
EXTRA_BASES = {
    0x01B1: ((0, 2), None),  # Ʊ
    0x01A3: ((0,), None),    # ƣ: below it is curated
    **{cp: ((2,), ("semibold_italic",)) for cp in (0x01B0, 0x1EE9, 0x1EEB, 0x1EED, 0x1EEF)},  # ư ứ ừ ử ữ
}

def _is_canonically_decomposed(cp: int) -> bool:
    raw = unicodedata.decomposition(chr(cp))
    return bool(raw) and not raw.startswith("<")

def patch_anchors_heuristic(ttfont, font_key, lookup_index):
    """
    Add the candidate above/below anchor to each base lacking one.

    font_key: "regular", "italic", "semibold" or "semibold_italic"; the
    fontmetrics and the style tables are keyed by it.

    Returns: list of report lines.
    """
    report = []

    subtables = find_mark_to_base_subtables(ttfont, lookup_index)
    if not subtables:
        return [f"No MarkToBase (LookupType 4) subtables found in lookup {lookup_index}; SKIPPED"]
    sub = subtables[0]

    cmap = ttfont.getBestCmap()
    glyphset = ttfont.getGlyphSet()

    codepoints = sorted({cp for g in BASE_GROUPS for cp in unicode_groups[g]["items"]} | set(EXTRA_BASES))
    # The two fields get_anchor_candidate reads, from the patched font
    metrics = {"codepoint": {
        cp: {"bbox": list(get_glyph_bbox(glyphset, cmap[cp])), "width": ttfont["hmtx"][cmap[cp]][0]}
        for cp in codepoints if cp in cmap
    }}

    added = 0
    for cp in codepoints:
        classes, styles = EXTRA_BASES.get(cp, (tuple(ANCHOR_CLASSES), None))
        if cp not in cmap or (cp not in EXTRA_BASES and _is_canonically_decomposed(cp)) or (styles and font_key not in styles):
            continue
        glyph_name = cmap[cp]

        for anchor_class in classes:
            anchor_name = ANCHOR_CLASSES[anchor_class]
            baserec, _ = get_base_record_for_glyph(sub, glyph_name)
            if baserec is not None and get_anchor_from_baserec(baserec, anchor_class) is not None:
                continue

            cand = get_anchor_candidate(font_key, metrics, cp, str(anchor_class))
            if cand is None:
                report.append(f"{glyph_name}: no fontmetrics for U+{cp:04X}; {anchor_name} anchor SKIPPED")
                continue

            x, y, ideal = cand
            x, y = round(x), round(y)
            baserec, _ = ensure_base_record_for_glyph(sub, glyph_name)
            set_anchor_in_baserec(baserec, anchor_class, x, y)
            report.append(f"{glyph_name}: added heuristic {anchor_name} anchor ({x}, {y}), ideal {ideal}")
            added += 1

    report.append(f"heuristic anchors added: {added}")
    return report
