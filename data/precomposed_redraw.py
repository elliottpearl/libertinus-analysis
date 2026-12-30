# data/precomposed_redraw.py
"""
Precomposed letters whose accents the patch moves or redraws, all in stage 9-
(src/libertinus_analysis/font_patching_accents.py, which explains the rules). Only
the accent changes; the letter and its width stay. A letter is in one list only, except
that SHIFT may have it once above and once below, LEVEL may have a letter of SHIFT (Ẅ), and FOOT, TOP and NESTED_DOT, which set heights and
sizes, may each have it too (not FOOT with NESTED_DOT, nor TOP with PLACE); run_patch_font.py --check tests it.

PLACE: {codepoint: (styles, reason)}. The accent is replaced by the mark that the patched
font sets on the letter, at the patched anchors. Decided 2026-12-19: the accents that the
designer set low, in the space right of the ascender of h and k, go above the
ascender, as in the comparison fonts and as in the designer's own ĥ outside
regular. ĥ in the other three styles was added 2026-12-26: its accent is already
above the ascender, but not where the others are redrawn to. Also 2026-12-26: Ḓ Ḙ Ḽ
Ṋ Ṱ Ṷ Ḍ in semibold italic, whose accent below the designer set 24 to 144 right of
the letter's middle, by a different amount under each. A letter that is not
listed is never redrawn.

SHIFT: [(letters, styles, side, reason)]. The designer's own accent on that side
moves sideways, across the slant, to where the patched anchors put it; its drawing
and height stay. Approved 2026-12-27 (tex/feet_below_test_sheet.pdf, the R
letters; tex/accent_shift_test_sheet.pdf, the rest). A letter's dotless form
(ị ḭ, stage 2) moves with it.

SHIFT_AS: {letter: other letter}: in the roman styles the letter moves by the other's
amount. The patched grave would stand right of where the comparison fonts have it.
SHIFT_UNFOUND: the same, only in a style where the letter's own accent is drawn apart from the combining mark, so
that its distance cannot be measured (italic).

LEVEL: {letter: (glyph or None, reference letter, reason)}. The accent, or the glyph
in its place, stands with its foot level with that of the reference letter's accent; its middle,
across the slant, stays the designer's, or where SHIFT put it. Approved 2026-12-27 (tex/capital_ring_test_sheet.pdf).

FOOT: [(letters, styles, y, reason)]. The foot of the designer's accent above goes to y,
along the slant; its drawing stays. After SHIFT, so a letter may be in both (Ỉ). Approved
2026-12-27 (tex/hook_above_test_sheet.pdf; the dot above, tex/dot_above_test_sheet.pdf).

TOP: [(letters, styles, y, reason)]. The same for an accent below: its top goes to y, along the slant. Approved
2026-12-27 (tex/dot_macron_below_test_sheet.pdf).

NESTED_DOT: [(letters, styles, size, on_axis, reason)]. The dot beside or inside another accent: size is its diameter as a
part of the style's single dot (None: the designer's stays), about its own centre; on_axis puts it on the
axis of the accent below it (the caron). It rises where it would be nearer that accent than NESTED_GAP.
Approved 2026-12-27 (tex/stacked_dot_test_sheet.pdf). Dots that stand alone over the letter
(Ǡ ǡ Ȱ ȱ, split in ccmp) keep their full size, as in mark-to-mark stacks.

Sheet for PLACE: tex/precomposed_redraw_sheet.pdf.
"""

ALL = ("regular", "italic", "semibold", "semibold_italic")
SEMIBOLD_ITALIC = ("semibold_italic",)

BESIDE_ASCENDER = "accent beside the ascender, not above it"
CONSISTENT = "accent placed like the other redrawn letters"
OFF_CENTRE = "accent below too far right of the letter's middle"

PLACE = {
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
OFF_VERTEX = "dot off the letter's vertex, or the middle between W's two"
ROMANS, ITALICS = ("regular", "semibold"), ("italic", "semibold_italic")

SHIFT = [
    ("ṚṜ", ("regular", "semibold_italic"), "below", OFF_CENTRE),
    ("Ṟ", ("regular", "italic", "semibold_italic"), "below", OFF_CENTRE),
    ("ṆṈ", ITALICS, "below", OFF_ANCHOR),
    ("Ṋ", ("italic",), "below", OFF_ANCHOR),   # semibold italic: PLACE
    ("ḚỴṬẒỤỰ", SEMIBOLD_ITALIC, "below", OFF_CENTRE),
    ("ÌÍÎÏĨĪĬǏȈȊỈḮ", ALL, "above", ON_STEM),
    ("ỊḬ", ALL, "below", ON_STEM),
    ("ìíîïĩīĭǐȉȋỉḯ", ALL, "above", ON_STEM),   # in the italics on the axis of i's dot
    ("ịḭḷḹḻḽ", ITALICS, "below", "accent off the middle of the foot"),
    ("ĺ", SEMIBOLD_ITALIC, "above", OFF_ANCHOR),
    ("Ḓ", ROMANS, "below", OFF_ANCHOR),        # semibold italic: PLACE
    ("ḓ", ALL, "below", OFF_ANCHOR),
    # approved 2026-12-29 (tex/cap_anchors_test_sheet.pdf)
    ("ṾẈ", ALL, "below", OFF_VERTEX),
    ("ṔṖ", ALL, "above", OFF_ANCHOR),
    ("ÀÁÂÃÄÅĀĂǍȀȂȦẢ", ALL, "above", OFF_ANCHOR),
    ("ẤẦẨẪẬẮẰẲẴẶ", ALL, "above", "accents to stand as those of Â and Ă"),
    ("ŴẄẆẂẀḞ", ALL, "above", OFF_ANCHOR),      # approved 2026-12-29 (tex/cap_above_test_sheet.pdf); Ẅ also in LEVEL
    # The dot above, approved 2026-12-29 (tex/dot_reconcile_test_sheet.pdf). Not ḃ ḋ ḣ, which give the dot lookup its place.
    ("ḂĊḊĖĠḢİṀṄȮṘṠṨṪẊẎŻ", ALL, "above", OFF_ANCHOR),
    ("ȧċėḟġṁṅȯṗṙṡṩṫẇẋẏżẛ", ALL, "above", OFF_ANCHOR),
    # approved 2026-12-29 (tex/italic_above_test_sheet.pdf); Ÿ also in LEVEL, Ủ Ỷ in FOOT
    ("ŐŰȄȌȐȔ", SEMIBOLD_ITALIC, "above", OFF_ANCHOR),
    ("ÙÚÛÜŨŪŬǓȖỦ", ITALICS, "above", OFF_ANCHOR),
    ("ŰȔ", ("italic",), "above", OFF_ANCHOR),
    ("ÝŶŸȲỲỶỸ", ITALICS, "above", OFF_ANCHOR),
    ("Ṽ", ITALICS, "above", OFF_ANCHOR),
    # approved 2026-12-29 (tex/italic_a_test_sheet.pdf); Ů also in LEVEL
    ("Ů", ITALICS, "above", OFF_ANCHOR),
    ("ŃǸŇÑ", ("italic",), "above", OFF_ANCHOR),
    ("àáâãäåāăǎȁȃả", ITALICS, "above", OFF_ANCHOR),
    ("ấầẩẫắằẳẵậặ", ITALICS, "above", "accents to stand as those of â and ă"),
    # approved 2026-12-29 (tex/double_grave_test_sheet.pdf); ȁ in the italic styles and ȉ above
    ("ȅȍȑȕőű", ALL, "above", OFF_ANCHOR),
    ("ȁ", ROMANS, "above", OFF_ANCHOR),
]

SHIFT_AS = {"ì": "î", "À": "Â", "Ȁ": "Â"}
SHIFT_UNFOUND = {"Ấ": "Ầ", "ấ": "ầ", "Ẳ": "Ằ"}

LEVEL = {
    "Ů": (None, "Û", "ring below the top of the U, between its serifs"),
    "Ÿ": ("dieresis.cap", "Ü", "lowercase diaeresis on a capital"),
    "Ẅ": ("dieresis.cap", "Ü", "lowercase diaeresis on a capital"),
}

DOT_TIGHT = "dot too close to the letter"
AS_I, AS_COMBINING = "level with the dot of i", "where the combining dot stands on t"
DOTTED = "ȧḃċḋėġḣṁṅȯṗṙṡṩẇẋẏż"

# 666: the foot of the designer's hook on Ả Ẻ Ỉ Ủ Ỷ Ở Ử in regular, italic and semibold
FOOT = [
    ("ẢẺỈỦỶỞỬ", SEMIBOLD_ITALIC, 666, "hook 32 higher than in the other styles"),
    ("Ỏ", ALL, 666, "hook higher than on Ở (24; semibold italic: as its other capitals)"),
    # The dot above. Capitals at 712; dotaccent.cap, curated in fontanchors_human, has the same height.
    ("ȦḂĊḊĖḞĠḢİṀṄȮṖṘṠṨṪẆẊẎŻ", ALL, 712, DOT_TIGHT),
    # Lowercase: level with i's, as U+0307 is since 2026-12-29 (curated in fontanchors_human).
    (DOTTED, ("regular",), 547, AS_I),
    (DOTTED, ("italic",), 522, AS_I),
    (DOTTED, ("semibold",), 530, AS_I),
    (DOTTED, SEMIBOLD_ITALIC, 511, AS_I),
    # where the combining dot stands on the same letter
    ("ḟẛ", ROMANS, 747, DOT_TIGHT),
    ("ṫ", ("regular",), 671, AS_COMBINING),
    ("ṫ", ("italic",), 652, AS_COMBINING),
    ("ṫ", ("semibold",), 667, AS_COMBINING),
    ("ṫ", SEMIBOLD_ITALIC, 631, AS_COMBINING),
    ("ḟ", ITALICS, 752, DOT_TIGHT),
    ("ẛ", SEMIBOLD_ITALIC, 765, DOT_TIGHT),
]

# Where the combining marks have it on a baseline letter. Not semibold italic's Ḍ, which PLACE sets there.
TOP = [
    ("ẠẬẶḄẸỆḤỊḲḶḸṂṆỢỌỘṚṜṢṨṬỰỤṾẈỴẒạậặḅḍẹệḥịḳḷḹṃṇợọộṛṝṣṩṭựụṿẉỵẓ", ALL, -70, "dot at another height in each style (-52 to -109)"),
    ("Ḍ", ("regular", "italic", "semibold"), -70, "the same"),
    ("Ṳṳ", ALL, -70, "as the dot (it was at -59 to -67)"),
    ("ḆḎḴḺṈṞṮẔḇḏẖḵḻṉṟṯẕ", ("semibold", "semibold_italic"), -87, "macron at uneven heights (-41 to -70); -87 in regular and italic"),
]

DOT_SIZE = "dot too heavy beside the accent, or of another size than in the other letters"
DOT_AXIS = "dot left of the caron's axis"
NESTED_DOT = [
    ("Ṥṥ", ("semibold", "semibold_italic"), 0.9, False, DOT_SIZE),
    ("Ṧṧ", ("semibold", "semibold_italic"), 0.9, True, DOT_SIZE),
    ("Ṧṧ", ("italic",), None, True, DOT_AXIS),
]
NESTED_GAP = 16   # semibold Ṧ's, as the designer drew it
