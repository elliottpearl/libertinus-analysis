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

SHIFT: [(letters, styles, side, reason)]. The designer's own accent on that side
moves sideways, across the slant, to where the patched anchors put it; its drawing
and height stay. Read by font_patching_accentshift.py (between stages 9 and 9a, before the stages
that measure the accents). Approved 2026-12-27 (tex/feet_below_test_sheet.pdf, the R
letters; tex/accent_shift_test_sheet.pdf, the rest). A letter's dotless form
(ị ḭ, stage 2) moves with it.

SHIFT_AS: {letter: other letter}: in the roman styles the letter moves by the other's
amount. The patched grave would stand right of where the comparison fonts have it.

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

ON_STEM = "accent off the stem, where the comparison fonts have it"
OFF_ANCHOR = "accent off the letter's anchor"
ROMANS, ITALICS = ("regular", "semibold"), ("italic", "semibold_italic")

SHIFT = [
    ("ṚṜ", ("regular", "semibold_italic"), "below", OFF_CENTRE),
    ("Ṟ", ("regular", "italic", "semibold_italic"), "below", OFF_CENTRE),
    ("ṆṈ", ITALICS, "below", OFF_ANCHOR),
    ("Ṋ", ("italic",), "below", OFF_ANCHOR),   # semibold italic: REDRAW
    ("ḚỴṬẒỤỰ", SEMIBOLD_ITALIC, "below", OFF_CENTRE),
    ("ÌÍÎÏĨĪĬǏȈȊỈḮ", ALL, "above", ON_STEM),
    ("ỊḬ", ALL, "below", ON_STEM),
    ("ìíîïĩīĭǐȉȋỉḯ", ALL, "above", ON_STEM),   # in the italics on the axis of i's dot
    ("ịḭḷḹḻḽ", ITALICS, "below", "accent off the middle of the foot"),
    ("ĺ", SEMIBOLD_ITALIC, "above", OFF_ANCHOR),
    ("Ḓ", ROMANS, "below", OFF_ANCHOR),        # semibold italic: REDRAW
    ("ḓ", ALL, "below", OFF_ANCHOR),
]

SHIFT_AS = {"ì": "î", "ȉ": "î"}

EDGE = {
    0x1E0C: (-60, "the dot's top in the designer's Ḅ Ḥ Ḳ Ḷ Ṣ Ṭ Ẓ …, which are not redrawn (Ḍ's was at -48)"),
}
