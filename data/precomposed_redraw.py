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
the letter's middle, by a different amount under each. ẗ since 2026-12-30: its
diaeresis goes up to t's anchor, as ṫ's dot (FOOT). A letter that is not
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
2026-12-27 (tex/hook_above_test_sheet.pdf; the dot above, tex/dot_above_test_sheet.pdf); the macron 2026-12-30, and ȉ ḹ.

TOP: [(letters, styles, y, reason)]. The same for an accent below: its top goes to y, along the slant. Approved
2026-12-27 (tex/dot_macron_below_test_sheet.pdf); the comma (COMMA_BELOW) 2026-12-30 (tex/accent_heights_test_sheet.pdf).

NESTED_DOT: [(letters, styles, size, on_axis, reason)]. The dot beside or inside another accent: size is its diameter as a
part of the style's single dot (None: the designer's stays), about its own centre; on_axis puts it on the
axis of the accent below it (the caron). It rises where it would be nearer that accent than NESTED_GAP.
Approved 2026-12-27 (tex/stacked_dot_test_sheet.pdf). Dots that stand alone over the letter
(Ǡ ǡ Ȱ ȱ, split in ccmp) keep their full size, as in mark-to-mark stacks.

The accents of the horned letters (Ớ ... ữ) have no list here: the rule for them is in font_patching_horns.py.

Sheet for PLACE: tex/precomposed_redraw_sheet.pdf.
"""

ALL = ("regular", "italic", "semibold", "semibold_italic")
SEMIBOLD_ITALIC = ("semibold_italic",)

BESIDE_ASCENDER = "accent beside the ascender, not above it"
CONSISTENT = "accent placed like the other redrawn letters"
OFF_CENTRE = "accent below too far right of the letter's middle"

PLACE = {
    0x1E97: (ALL, "diaeresis 28 to 44 too low over the t"),   # ẗ; as the dot of ṫ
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
    # approved 2026-12-30 (tex/accent_snap_test_sheet.pdf); semibold italic Ȅ above
    ("ÈÉÊËẼĒĔĚȆẺḜ", ALL, "above", OFF_ANCHOR),
    ("Ȅ", ("regular", "italic", "semibold"), "above", OFF_ANCHOR),
    ("ẾỀỂỄỆ", ALL, "above", "accents to stand as those of Ê"),
    ("ó", ALL, "above", OFF_ANCHOR),
    # approved 2026-12-30 (tex/accent_rest_test_sheet.pdf): 20 or more off in some style, moved in every style. Not ò, nor the nested accents of Ṥ ṥ
    ("ḄḅḍḶḸṂṛṝṢṨṿẉẓẠạẬậẶặẸỆỌọỘộỢợụự", ALL, "below", OFF_ANCHOR),   # dot below
    ("ḌỤ", ("regular", "italic", "semibold"), "below", OFF_ANCHOR),   # dot below
    ("ÓéýĆĹŔŕŚśŹǴǵǽǾḉḰḾḿṕẃ", ALL, "above", OFF_ANCHOR),   # acute
    ("Ḉ", ALL, "above", OFF_ANCHOR),   # acute; italic's is added in stage 2
    ("Ń", ("regular", "semibold", "semibold_italic"), "above", OFF_ANCHOR),   # acute
    ("êôĈĉĝĤĴĵŜŷếềểễốồổỗộ", ALL, "above", OFF_ANCHOR),   # circumflex
    ("Ŷ", ROMANS, "above", OFF_ANCHOR),   # circumflex
    ("ČčĎŘřŽǦǧǨǮǯǰ", ALL, "above", OFF_ANCHOR),   # caron
    ("ŌōǬǭȳḠḸḹṜṝ", ALL, "above", OFF_ANCHOR),   # macron
    ("Ū", ROMANS, "above", OFF_ANCHOR),   # macron
    ("ḆḇḎḏḴṉṟṮẔẕ", ALL, "below", OFF_ANCHOR),   # macron below
    ("ḻ", ROMANS, "below", OFF_ANCHOR),   # macron below
    ("Ṟ", ("semibold",), "below", OFF_ANCHOR),   # macron below
    ("Òùǹẁỳ", ALL, "above", OFF_ANCHOR),   # grave
    ("Ǹ", ("regular", "semibold", "semibold_italic"), "above", OFF_ANCHOR),   # grave
    ("Ỳ", ROMANS, "above", OFF_ANCHOR),   # grave
    ("ṳṵṷḁț", ALL, "below", OFF_ANCHOR),   # on a moved anchor
    ("ỹẙỷğ", ALL, "above", OFF_ANCHOR),   # on a moved anchor
    # approved 2026-12-30 (tex/accent_last_test_sheet.pdf): the last letters 20 or more off in some style, the rest of U's, and the comma below
    ("ÕõṽẽĞŭëöḦẌẻỎỏẘȇȒȓ", ALL, "above", OFF_ANCHOR),
    ("ŐȌȐ", ("regular", "italic", "semibold"), "above", OFF_ANCHOR),
    ("ÙÚÛÜŨŬŮǓȖỦŰȔ", ROMANS, "above", OFF_ANCHOR),
    ("ṲḀȘșȚ", ALL, "below", OFF_ANCHOR),
    ("Ḓ", ("italic",), "below", OFF_ANCHOR),
    ("ḼḚ", ("regular", "italic", "semibold"), "below", OFF_ANCHOR),
    ("Ǣ", ("semibold", "semibold_italic"), "above", OFF_ANCHOR),   # approved 2026-12-30: 15 and 18 right of the anchor; italic is rebuilt in stage 2b
    # approved 2026-12-30 (tex/accent_common_test_sheet.pdf): common letters, 5 to 19 off an anchor with a geometric rule. Not è, as ò
    ("šćěēĕǒŏȏ", ALL, "above", OFF_ANCHOR),
    ("ÖÔǑŎȎ", ALL, "above", OFF_ANCHOR),
    ("ỐỒỔỖỘ", ALL, "above", "accents to stand as those of Ô"),
    ("ň", ("italic", "semibold", "semibold_italic"), "above", OFF_ANCHOR),
    ("ž", ("regular",), "above", OFF_ANCHOR),
    ("ẹệṇ", ALL, "below", OFF_ANCHOR),
    ("ḥ", ROMANS, "below", OFF_ANCHOR),
    # approved 2026-12-30 (tex/comma_test_sheet.pdf): the comma that Unicode calls a cedilla
    ("ĢĶķĻļŅņŖŗḐḑ", ALL, "below", OFF_ANCHOR),
    # approved 2026-12-30 (tex/a_u_above_test_sheet.pdf): with the anchors above a and u. ȁ ȧ ù ŭ ű ȕ are listed above
    ("àáâãäåāăǎȃả", ROMANS, "above", OFF_ANCHOR),
    ("ấầẩẫậắằẳẵặ", ROMANS, "above", "accents to stand as those of â and ă"),
    ("úûüũūůǔȗủ", ALL, "above", OFF_ANCHOR),
    ("ǘǚǜ", ALL, "above", "accents to stand as those of ü"),
    # approved 2026-12-30 (tex/n_above_test_sheet.pdf): with the anchor above n. ǹ ṅ, and ň outside regular, are listed above
    ("ñń", ALL, "above", OFF_ANCHOR),
    ("ň", ("regular",), "above", OFF_ANCHOR),
    # approved 2026-12-30 (tex/s_t_below_test_sheet.pdf): with the anchor below s
    ("ṣṩṭ", ALL, "below", OFF_ANCHOR),
    ("Ṭ", ("regular", "italic", "semibold"), "below", OFF_ANCHOR),
    # approved 2026-12-30 (tex/z_above_test_sheet.pdf). ż, and ž in regular, are listed above
    ("źẑ", ALL, "above", OFF_ANCHOR),
    ("ž", ("italic", "semibold", "semibold_italic"), "above", OFF_ANCHOR),
    ("Š", ALL, "above", OFF_ANCHOR),   # approved 2026-12-30 (tex/diaeresis_test_sheet.pdf)
    # approved 2026-12-30 (tex/accent_final_test_sheet.pdf): the last ones, all that were 5 or more off
    ("ĺ", ("regular", "italic", "semibold"), "above", OFF_ANCHOR),   # acute accent
    ("ǿǼ", ALL, "above", OFF_ANCHOR),   # acute accent
    ("Ý", ROMANS, "above", OFF_ANCHOR),   # acute accent
    ("ŵŝĜẐệ", ALL, "above", OFF_ANCHOR),   # circumflex accent
    ("Ñ", ("regular", "semibold", "semibold_italic"), "above", OFF_ANCHOR),   # tilde
    ("ṼỸ", ROMANS, "above", OFF_ANCHOR),   # tilde
    ("ǣḡ", ALL, "above", OFF_ANCHOR),   # macron
    ("Ȳ", ROMANS, "above", OFF_ANCHOR),   # macron
    ("ḝ", ALL, "above", OFF_ANCHOR),   # breve
    ("ÿẅẍ", ALL, "above", OFF_ANCHOR),   # diaeresis
    ("Ÿ", ROMANS, "above", OFF_ANCHOR),   # diaeresis
    ("Ỷ", ROMANS, "above", OFF_ANCHOR),   # hook above
    ("ŤȞ", ALL, "above", OFF_ANCHOR),   # caron
    ("Ň", ("regular", "semibold", "semibold_italic"), "above", OFF_ANCHOR),   # caron
    ("ṃḳḤ", ALL, "below", OFF_ANCHOR),   # dot below
    ("ṚṜ", ("italic", "semibold"), "below", OFF_ANCHOR),   # dot below
    ("ẒỰỴ", ("regular", "italic", "semibold"), "below", OFF_ANCHOR),   # dot below
    ("ḥ", ITALICS, "below", OFF_ANCHOR),   # dot below
    ("ḷịṆḹ", ROMANS, "below", OFF_ANCHOR),   # dot below
    ("ṱṋḙ", ALL, "below", OFF_ANCHOR),   # circumflex accent below
    ("ḘṶṰ", ("regular", "italic", "semibold"), "below", OFF_ANCHOR),   # circumflex accent below
    ("ḽṊ", ROMANS, "below", OFF_ANCHOR),   # circumflex accent below
    ("ḫḪ", ALL, "below", OFF_ANCHOR),   # breve below
    ("ḭ", ROMANS, "below", OFF_ANCHOR),   # tilde below
    ("ḛṴ", ALL, "below", OFF_ANCHOR),   # tilde below
    ("ṯḵẖḺ", ALL, "below", OFF_ANCHOR),   # macron below
    ("Ṉ", ROMANS, "below", OFF_ANCHOR),   # macron below
]

SHIFT_AS = {"ì": "î", "À": "Â", "Ȁ": "Â"}
SHIFT_UNFOUND = {"Ấ": "Ầ", "ấ": "ầ", "Ẳ": "Ằ", "ế": "ề"}

LEVEL = {
    "Ů": (None, "Û", "ring below the top of the U, between its serifs"),
    "Ÿ": ("dieresis.cap", "Ü", "lowercase diaeresis on a capital"),
    "Ẅ": ("dieresis.cap", "Ü", "lowercase diaeresis on a capital"),
}

DOT_TIGHT = "dot too close to the letter"
AS_I, AS_COMBINING = "level with the dot of i", "where the combining dot stands on t"
MACRON_UNEVEN = "macron at uneven heights; level with the combining macron on a letter of that height"
MACRON_ON_L = "macron off the combining one's height over l"
MACRON_CAPITALS = "ĀĒĪŌŪȲḠǢǬḸṜ"
MACRON_LOWERCASE = "āēīōūȳḡǣǭṝ"   # ḹ, over an ascender, has its own height
DOTTED = "ȧḃċḋėġḣṁṅȯṗṙṡṩẇẋẏż"

# The hook above of the capitals: 24 above the designer's 666 (semibold italic 698), which left 8 to the O; 690 was the
# designer's Ỏ. Approved 2026-12-30 (tex/horn_caron_test_sheet.pdf); hookabovecomb.cap, curated, has the same height.
DIAERESIS_UNEVEN = "diaeresis at uneven heights"
FOOT = [
    ("ẢẺỈỎỦỶỞỬ", ALL, 690, "hook too close to the letter, and uneven between letters and styles"),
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
    # The macron, approved 2026-12-30 (tex/accent_snap_test_sheet.pdf)
    (MACRON_CAPITALS, ("regular",), 723, MACRON_UNEVEN),
    (MACRON_CAPITALS, ("italic",), 743, MACRON_UNEVEN),
    (MACRON_CAPITALS, ("semibold",), 740, MACRON_UNEVEN),
    (MACRON_CAPITALS, SEMIBOLD_ITALIC, 741, MACRON_UNEVEN),
    (MACRON_LOWERCASE, ("regular",), 518, MACRON_UNEVEN),
    (MACRON_LOWERCASE, ("italic",), 538, MACRON_UNEVEN),
    (MACRON_LOWERCASE, ("semibold",), 535, MACRON_UNEVEN),
    (MACRON_LOWERCASE, SEMIBOLD_ITALIC, 536, MACRON_UNEVEN),
    # approved 2026-12-30 (tex/accent_heights_test_sheet.pdf)
    ("ȉ", ("regular", "italic", "semibold_italic"), 482, "double grave 27 higher than on ȅ ȍ"),
    ("ȉ", ("semibold",), 481, "double grave 27 higher than on ȅ ȍ"),
    ("ḹ", ("regular",), 758, MACRON_ON_L),
    ("ḹ", ("italic",), 783, MACRON_ON_L),
    ("ḹ", ("semibold",), 775, MACRON_ON_L),
    ("ḹ", SEMIBOLD_ITALIC, 781, MACRON_ON_L),
    # approved 2026-12-30 (tex/ring_height_test_sheet.pdf); U+030A, curated in fontanchors_human, has the same height
    ("åůẘẙ", ALL, 500, "ring at uneven heights"),
    # approved 2026-12-30 (tex/diaeresis_test_sheet.pdf): the designer's height on ä ö ü and on Ö Ü; U+0308 and dieresis.cap, curated in fontanchors_human, have the same.
    # Ü is not listed: it stands there already, and Ÿ Ẅ are level with it (LEVEL)
    ("äëïöüÿẅẍ", ("regular",), 528, DIAERESIS_UNEVEN),
    ("äëïöüÿẅẍ", ("italic",), 527, DIAERESIS_UNEVEN),
    ("äëïöüÿẅẍ", ("semibold", "semibold_italic"), 518, DIAERESIS_UNEVEN),
    ("ÄËÏÖẌḦ", ("regular",), 710, DIAERESIS_UNEVEN),
    ("ÄËÏÖẌḦ", ("italic",), 696, DIAERESIS_UNEVEN),
    ("ÄËÏÖẌḦ", ("semibold",), 694, DIAERESIS_UNEVEN),
    ("ÄËÏÖẌḦ", SEMIBOLD_ITALIC, 695, DIAERESIS_UNEVEN),
    # approved 2026-12-30 (tex/accent_final_test_sheet.pdf)
    ("ȀȄȈȌȐȔ", ("regular",), 680, "double grave at uneven heights"),   # Ȅ Ȍ stay
    ("ȀȄȈȌȐȔ", ("italic", "semibold", "semibold_italic"), 681, "double grave at uneven heights"),
    ("Â", ("italic",), 696, "circumflex 5 higher than on Ê Î Ô Û"),
    ("ĺ", ("regular", "semibold"), 733, "acute lower than the combining one over l"),
    ("ĺ", ("italic",), 737, "acute lower than the combining one over l"),
    ("ĺ", SEMIBOLD_ITALIC, 738, "acute lower than the combining one over l"),
    ("ǿ", SEMIBOLD_ITALIC, 504, "acute lower than on ó"),
]

# Where the combining marks have it on a baseline letter. Not semibold italic's Ḍ, which PLACE sets there.
COMMA_TOP = -54   # also of the small capitals (stage 9g)
COMMA_BELOW = "șțȘȚķļņŗḑĢĶĻŅŖḐ"   # drawn with one comma, also where Unicode has a cedilla; ģ has it above

CIRCUMFLEX_BELOW = "ḒḓḘḙḼḽṊṋṰṱṶṷ"

TOP = [
    ("ẠẬẶḄẸỆḤỊḲḶḸṂṆỢỌỘṚṜṢṨṬỰỤṾẈỴẒạậặḅḍẹệḥịḳḷḹṃṇợọộṛṝṣṩṭựụṿẉỵẓ", ALL, -70, "dot at another height in each style (-52 to -109)"),
    ("Ḍ", ("regular", "italic", "semibold"), -70, "the same"),
    ("Ṳṳ", ALL, -70, "as the dot (it was at -59 to -67)"),
    ("ḆḎḴḺṈṞṮẔḇḏẖḵḻṉṟṯẕ", ("semibold", "semibold_italic"), -87, "macron at uneven heights (-41 to -70); -87 in regular and italic"),
    # approved 2026-12-30 (tex/accent_heights_test_sheet.pdf); U+0326, curated in fontanchors_human, has the same height
    (COMMA_BELOW, ALL, COMMA_TOP, "comma at uneven heights (-20 to -62), and higher than the combining one"),
    # approved 2026-12-30 (tex/ring_circumflex_test_sheet.pdf); in semibold italic PLACE has the capitals at the same height
    ("ḒḘḼṊṰṶ", ("regular", "italic", "semibold"), -59, "circumflex at another height than the combining one"),
    ("ḓḙḽṋṱṷ", ALL, -59, "circumflex at another height than the combining one"),
    # approved 2026-12-30 (tex/accent_final_test_sheet.pdf): the height of the combining tilde below
    ("ḛḭṵḚḬṴ", ("regular",), -62, "tilde at uneven heights"),
    ("ḛḭṵḚḬṴ", ("italic",), -66, "tilde at uneven heights"),
    ("ḛḭṵḚḬṴ", ("semibold",), -56, "tilde at uneven heights"),
    ("ḛḭṵḚḬṴ", SEMIBOLD_ITALIC, -63, "tilde at uneven heights"),
]

DOT_SIZE = "dot too heavy beside the accent, or of another size than in the other letters"
DOT_AXIS = "dot left of the caron's axis"
# {letter: (plain letter, distance)}: the ring where the plain letter has it, and the acute above it with its middle
# that far right of the ring's middle, across the slant; its drawing and its gap to the ring stay.
# Approved 2026-12-30 (tex/ring_circumflex_test_sheet.pdf): the ring of å was moved on 2026-12-29 without that of ǻ. 14 as the designer has it in the romans.
NESTED_ACUTE = {"ǻ": ("å", 14)}

# {style: letters}: the grave beside the circumflex goes where semibold has it (font_patching_gravecircumflex.py).
# Approved 2026-12-30 (tex/grave_circumflex_test_sheet.pdf): the designer had it on the right in this style only, and the lowercase grave on the capitals.
GRAVE_BY_SEMIBOLD = {"semibold_italic": "ẦỀỒầềồ"}

# {style: {letter: (plain letter, sister letter, style)}}: two accents that the designer drew as one outline, separated: the
# plain letter's accent, and the sister's upper accent, as far from it as in the sister, or as in the letter itself in another
# style (font_patching_joinedaccents.py). Approved 2026-12-30 (tex/joined_accents_test_sheet.pdf).
JOINED = {"italic": {"Ấ": ("Â", "Ế", "italic"), "ấ": ("â", "ế", "italic"), "Ẳ": ("Ă", "Ẩ", "regular")},
          "semibold_italic": {"ế": ("ê", "ấ", "semibold_italic")}}

# Differences from the anchors that stay, by decision: (letters, side, axis, reason). Only for the order of
# tex/precomposed_redraw_sheet.pdf; the patch does not read it.
LEFT = [
    ("ò", "above", "x", "within 15; stays (2026-12-30)"),
    ("è", "above", "x", "within 12; stays, as ò: the comparison fonts have the grave left of the middle (2026-12-30)"),
    ("ṤṥṦṧ", "above", "x", "the accent makes room for the dot (2026-12-27)"),
    ("ẪẴỄỖẲ", "above", "y", "the lower accent makes room for the upper (2026-12-26)"),
]

NESTED_DOT = [
    ("Ṥṥ", ("semibold", "semibold_italic"), 0.9, False, DOT_SIZE),
    ("Ṧṧ", ("semibold", "semibold_italic"), 0.9, True, DOT_SIZE),
    ("Ṧṧ", ("italic",), None, True, DOT_AXIS),
]
NESTED_GAP = 16   # semibold Ṧ's, as the designer drew it
