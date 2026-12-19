# data/precomposed_redraw.py
"""
Precomposed letters to redraw: the accent moves to where the patched anchors
put the same accent on the same letter. Read by
src/libertinus_analysis/precomposed_redraw.py.

REDRAW: {codepoint: (styles, reason)}. Decided 2026-12-19: the accents that the
designer set low, in the space right of the ascender of h and k, go above the
ascender, as in the comparison fonts and as in the designer's own ĥ outside
regular. A letter that is not listed is never redrawn.

The decision is not in the patch yet: the test sheet
(tex/precomposed_redraw_sheet.pdf) is to be reviewed first (TODO.md, "Redraw
the precomposed letters on h and k").
"""

ALL = ("regular", "italic", "semibold", "semibold_italic")

BESIDE_ASCENDER = "accent beside the ascender, not above it"

REDRAW = {
    0x0125: (("regular",), BESIDE_ASCENDER),   # ĥ; above the ascender in the other styles
    0x021F: (ALL, BESIDE_ASCENDER),            # ȟ
    0x1E27: (ALL, BESIDE_ASCENDER),            # ḧ; semibold italic: level with its top
    0x01E9: (ALL, BESIDE_ASCENDER),            # ǩ
    0x1E31: (ALL, BESIDE_ASCENDER),            # ḱ
}
