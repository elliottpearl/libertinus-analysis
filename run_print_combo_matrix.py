#!/usr/bin/env python3
"""
run_print_combo_matrix.py

Edit the configuration block below to choose:
- fonts
- base groups
- mark groups
- classifier: 
- builder
- output filename

This script writes a LaTeX fragment into tex/input/, 
which can be \\input{} from the main LaTeX document. 
Run xelatex manually.
"""

from libertinus_analysis import (
    unicode_groups, 
    FONTS,
    FontContext,
    ComboMatrix
)

from libertinus_analysis.classifiers import classify_combo_sanity, classify_combo_plain
from libertinus_analysis.config import TEX_INPUT_DIR

def print_combo_matrix(
    chosen_fonts,
    chosen_base_groups,
    chosen_mark_groups,
    classifier,
    builder,
    outfile,
    cgj=False,
    model_bases=(),
):
    # Build font contexts
    font_contexts = {
        fk: FontContext.from_path(
            path=FONTS[fk]["path"],
            lookup_index=FONTS[fk]["lookup_index"],
            font_key=fk,
        )
        for fk in chosen_fonts
    }

    # Build ComboMatrix
    cm = ComboMatrix(
        base_groups={k: unicode_groups[k] for k in chosen_base_groups},
        mark_groups={k: unicode_groups[k] for k in chosen_mark_groups},
        fonts={fk: FONTS[fk] for fk in chosen_fonts},
        classifier=classifier,
        cgj=cgj,
        model_bases=model_bases,
    )

    cm.load_fonts()
    cm.classify()

    # Choose builder
    if builder == "grid":
        latex = cm.latex_grid()
    elif builder == "paragraph":
        latex = cm.latex_paragraph()
    else:
        raise ValueError(f"Unknown builder: {builder}")

    # Write to tex/input/
    outpath = TEX_INPUT_DIR / outfile
    outpath.write_text(latex)
    print(f"Wrote LaTeX fragment to {outpath}")


if __name__ == "__main__":
    # HUMAN: choose report parameters here

    # keys of FONTS of font_context.py
    # "regular", "italic", "semibold", "semibold_italic", "regular_patch"
    chosen_fonts = [
        "regular", "regular_patch", "italic", "italic_patch", 
        "semibold", "semibold_patch", "semibold_italic",  "semibold_italic_patch",
    ]

    # keys of base unicode_groups of ipa_unicode.py
    # e.g. "BASE_RARE"
    chosen_base_groups = [
        "BASE_COMMON"
    ]

    # keys of mark unicode_groups of ipa_unicode.py
    # e.g. "MARK_COMMON", "MARK_RARE"
    chosen_mark_groups = [
        "MARK_COMMON",
    ]

    # classify_combo_classic or classify_combo_sanity or classify_combo_plain
    classifier = classify_combo_sanity

    # "grid" or "paragraph"
    builder = "grid"

    # LaTeX filename in TEX_INPUT = "tex/input/"
    # e.g. "latin_above.tex" 
    outfile = "mark_base_common.tex" 

    print_combo_matrix(
        chosen_fonts=chosen_fonts,
        chosen_base_groups=chosen_base_groups,
        chosen_mark_groups=chosen_mark_groups,
        classifier=classifier,
        builder=builder,
        outfile=outfile,
    )

    chosen_base_groups = [
        "BASE_RARE"
    ]
    chosen_mark_groups = [
        "MARK_RARE",
    ]
    outfile = "mark_base_rare.tex" 
    print_combo_matrix(
        chosen_fonts=chosen_fonts,
        chosen_base_groups=chosen_base_groups,
        chosen_mark_groups=chosen_mark_groups,
        classifier=classifier,
        builder=builder,
        outfile=outfile,
    )

    # print complete grids
    classifier = classify_combo_plain
    # without the letters whose anchors stage 8 or stage 9 sets (they have their own grids)
    chosen_base_groups = [
        "BASE_LATIN_COMPLETE",
        "BASE_IPA_COMPLETE",
    ]
    chosen_mark_groups = [
        "MARK_ABOVE",
        "MARK_BELOW"
    ]
    outfile = "latin_ipa_above_below.tex" 
    print_combo_matrix(
        chosen_fonts=chosen_fonts,
        chosen_base_groups=chosen_base_groups,
        chosen_mark_groups=chosen_mark_groups,
        classifier=classifier,
        builder=builder,
        outfile=outfile,
    )

    # print cap alt grids
    classifier = classify_combo_plain
    chosen_base_groups = [
        "BASE_CAP",
    ]
    chosen_mark_groups = [
        "MARK_CAP",
    ]
    outfile = "cap_alt.tex" 
    print_combo_matrix(
        chosen_fonts=chosen_fonts,
        chosen_base_groups=chosen_base_groups,
        chosen_mark_groups=chosen_mark_groups,
        classifier=classifier,
        builder=builder,
        outfile=outfile,
    )

    # print the grids of the capital alternates on letters with an ascender
    print_combo_matrix(
        chosen_fonts=chosen_fonts,
        chosen_base_groups=["BASE_ASCENDER"],
        chosen_mark_groups=["MARK_CAP"],
        classifier=classify_combo_plain,
        builder=builder,
        outfile="cap_alt_ascenders.tex",
    )

    # print precomposed grids (above)
    classifier = classify_combo_plain
    chosen_base_groups = [
        "PRECOMPOSED_ABOVE",
    ]
    chosen_mark_groups = [
        "MARK_ABOVE",
    ]
    outfile = "precomposed_inherit_above.tex"
    print_combo_matrix(
        chosen_fonts=[fk for fk in chosen_fonts if fk.endswith("_patch")],  # what stage 9 set
        chosen_base_groups=chosen_base_groups,
        chosen_mark_groups=chosen_mark_groups,
        classifier=classifier,
        builder=builder,
        outfile=outfile,
        cgj=True,  # keep the shaper from recomposing the precomposed base with the mark
    )

    # print precomposed grids (below)
    classifier = classify_combo_plain
    chosen_base_groups = [
        "PRECOMPOSED_BELOW",
    ]
    chosen_mark_groups = [
        "MARK_BELOW",
    ]
    outfile = "precomposed_inherit_below.tex"
    print_combo_matrix(
        chosen_fonts=[fk for fk in chosen_fonts if fk.endswith("_patch")],  # what stage 9 set
        chosen_base_groups=chosen_base_groups,
        chosen_mark_groups=chosen_mark_groups,
        classifier=classifier,
        builder=builder,
        outfile=outfile,
        cgj=True,  # keep the shaper from recomposing the precomposed base with the mark
    )

    # print derived-letter grids: each base letter, then its derived letters (stage 8).
    # A base letter's cells put CGJ between letter and mark and are gray: they show the
    # donor anchor, the model for its derived letters, never a precomposed glyph.
    # A derived letter's cells have no CGJ: text gets the precomposed glyph where one
    # exists (Ø + acute = Ǿ), shown in blue, as the probable shaping of that combination
    from data.ipa.ipa_unicode import DERIVED_ABOVE_DONORS, DERIVED_BELOW_DONORS
    classifier = classify_combo_plain
    for group, marks, outfile, donors in (
        ("DERIVED_ABOVE", "MARK_ABOVE", "derived_inherit_above.tex", DERIVED_ABOVE_DONORS),
        ("DERIVED_BELOW", "MARK_BELOW", "derived_inherit_below.tex", DERIVED_BELOW_DONORS),
    ):
        print_combo_matrix(
            chosen_fonts=[fk for fk in chosen_fonts if fk.endswith("_patch")],  # what stage 8 set
            chosen_base_groups=[group],
            chosen_mark_groups=[marks],
            classifier=classifier,
            builder=builder,
            outfile=outfile,
            model_bases=donors,
        )

    # Group 4 test sheet (tex/derived-group4.tex): original and patched fonts
    for group, marks, outfile in (
        ("DERIVED_GROUP4_ABOVE", "MARK_ABOVE", "derived_group4_above.tex"),
        ("DERIVED_GROUP4_BELOW", "MARK_BELOW", "derived_group4_below.tex"),
    ):
        print_combo_matrix(
            chosen_fonts=chosen_fonts,
            chosen_base_groups=[group],
            chosen_mark_groups=[marks],
            classifier=classifier,
            builder=builder,
            outfile=outfile,
        )
