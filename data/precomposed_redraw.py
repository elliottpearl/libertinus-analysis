# data/precomposed_redraw.py
"""
Precomposed letters to redraw: the accent moves to where the patched anchors
put the same accent on the same letter. Read by
src/libertinus_analysis/precomposed_redraw.py.

REDRAW: {codepoint: (styles, reason)}. Decided 2026-12-19: the accents that the
designer set low, in the space right of the ascender of h and k, go above the
ascender, as in the comparison fonts and as in the designer's own ĥ outside
regular. ĥ in the other three styles was added 2026-12-26: its accent is already
above the ascender, but not where the others are redrawn to. A letter that is
not listed is never redrawn.

In the patch since 2026-12-26 (stage 11b). Only the accent is replaced; the
letter and its width stay as they are. Sheet: tex/precomposed_redraw_sheet.pdf.
"""

ALL = ("regular", "italic", "semibold", "semibold_italic")

BESIDE_ASCENDER = "accent beside the ascender, not above it"
CONSISTENT = "accent placed like the other redrawn letters"

REDRAW = {
    0x0125: (ALL, CONSISTENT),                 # ĥ; in regular also beside the ascender
    0x021F: (ALL, BESIDE_ASCENDER),            # ȟ
    0x1E27: (ALL, BESIDE_ASCENDER),            # ḧ; semibold italic: level with its top
    0x01E9: (ALL, BESIDE_ASCENDER),            # ǩ
    0x1E31: (ALL, BESIDE_ASCENDER),            # ḱ
}
