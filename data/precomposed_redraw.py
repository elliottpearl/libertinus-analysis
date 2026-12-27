# data/precomposed_redraw.py
"""
Precomposed letters to redraw: the accent moves to where the patched anchors
put the same accent on the same letter. Read by
src/libertinus_analysis/precomposed_redraw.py.

REDRAW: {codepoint: (styles, reason)}. Decided 2026-12-19: the accents that the
designer set low, in the space right of the ascender of h and k, go above the
ascender, as in the comparison fonts and as in the designer's own ĥ outside
regular. ĥ in the other three styles was added 2026-12-26: its accent is already
above the ascender, but not where the others are redrawn to. Also 2026-12-26: Ḓ Ḙ Ḽ
Ṋ Ṱ Ṷ Ḍ in semibold italic, whose accent below the designer set 24 to 144 right of
the letter's middle, by a different amount under each. A letter that is not
listed is never redrawn.

EDGE: {codepoint: (y, reason)}: a height for the edge of the accent that faces the
letter, where the patched anchors' height is not wanted; the accent then moves along
the slant.

In the patch since 2026-12-26 (stage 11b). Only the accent is replaced; the
letter and its width stay as they are. Sheet: tex/precomposed_redraw_sheet.pdf.
"""

ALL = ("regular", "italic", "semibold", "semibold_italic")
SEMIBOLD_ITALIC = ("semibold_italic",)

BESIDE_ASCENDER = "accent beside the ascender, not above it"
CONSISTENT = "accent placed like the other redrawn letters"
OFF_CENTRE = "accent below too far right of the letter's middle"

REDRAW = {
    0x0125: (ALL, CONSISTENT),                 # ĥ; in regular also beside the ascender
    0x021F: (ALL, BESIDE_ASCENDER),            # ȟ
    0x1E27: (ALL, BESIDE_ASCENDER),            # ḧ; semibold italic: level with its top
    0x01E9: (ALL, BESIDE_ASCENDER),            # ǩ
    0x1E31: (ALL, BESIDE_ASCENDER),            # ḱ
    0x1E0C: (SEMIBOLD_ITALIC, OFF_CENTRE),     # Ḍ
    0x1E12: (SEMIBOLD_ITALIC, OFF_CENTRE),     # Ḓ
    0x1E18: (SEMIBOLD_ITALIC, OFF_CENTRE),     # Ḙ
    0x1E3C: (SEMIBOLD_ITALIC, OFF_CENTRE),     # Ḽ
    0x1E4A: (SEMIBOLD_ITALIC, OFF_CENTRE),     # Ṋ
    0x1E70: (SEMIBOLD_ITALIC, OFF_CENTRE),     # Ṱ
    0x1E76: (SEMIBOLD_ITALIC, OFF_CENTRE),     # Ṷ
}

EDGE = {
    0x1E0C: (-60, "the dot's top in the designer's Ḅ Ḥ Ḳ Ḷ Ṣ Ṭ Ẓ …, which are not redrawn (Ḍ's was at -48)"),
}
