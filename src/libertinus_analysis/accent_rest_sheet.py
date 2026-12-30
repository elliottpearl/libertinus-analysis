# accent_rest_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the accents dot below, acute, circumflex, caron, macron, macron below and grave of the
precomposed letters that are still off the patched anchors, moved sideways to them; and first the base anchors that are
themselves off, against the comparison fonts and the same letter in the other styles.

The test fonts, fonts/*-accentrest.otf, are built by the whole patch with the entries below added to its data in memory, so
they are what the patch would give. Approved entries go to data/anchor_deletions.py (DELETIONS), data/fontanchors_human/
(CURATED, DROPPED) and data/precomposed_redraw.py (SHIFT).
"""

from .accent_proposal import ABOVE, BELOW, Proposal
from .precomposed_redraw_report import STYLES

# The designer's anchor goes, for the metric candidate: {style: {(glyph, class)}}
DELETIONS = {
    "regular": {("Z", BELOW), ("K", ABOVE), ("K", BELOW), ("M", ABOVE), ("u", BELOW), ("n", BELOW), ("s", ABOVE), ("z", BELOW)},
    "italic": {("Z", ABOVE), ("K", ABOVE), ("M", ABOVE), ("y", ABOVE), ("s", ABOVE), ("u", BELOW)},
    "semibold": {("u", BELOW), ("n", BELOW)},
    "semibold_italic": {("S", BELOW), ("z", BELOW)},
}
# Where the candidate is not right either: {style: {letter: {class: X}}}; Y stays on the reference line
CURATED = {
    "regular": {"a": {BELOW: 226}, "g": {ABOVE: 242}, "t": {BELOW: 175}},
    "italic": {"z": {ABOVE: 346}},
    "semibold": {"D": {ABOVE: 325}, "R": {ABOVE: 288}, "a": {BELOW: 235}, "g": {ABOVE: 249}, "t": {BELOW: 180}},
    "semibold_italic": {"z": {ABOVE: 201}},
}
DROPPED = {"italic": {("Ʒ", ABOVE)}}   # a curated anchor that goes, for the metric candidate
OFF_ANCHOR = "accent off the letter's anchor"
# Letters with an accent 20 or more units from the anchor in some style, in every style where stage 9- does not move them yet.
# Not ò (decided 2026-12-30), nor the nested accents of Ṥ ṥ.
SHIFT = [
    ("ḄḅḍḶḸṂṛṝṢṨṿẉẓẠạẬậẶặẸỆỌọỘộỢợụự", STYLES, "below", OFF_ANCHOR),   # dot below
    ("ḌỤ", ('regular', 'italic', 'semibold'), "below", OFF_ANCHOR),   # dot below
    ("ÓéýĆĹŔŕŚśŹǴǵǽǾḉḰḾḿṕẃ", STYLES, "above", OFF_ANCHOR),   # acute
    ("Ḉ", ('regular', 'semibold', 'semibold_italic'), "above", OFF_ANCHOR),   # acute; italic Ḉ is drawn without one
    ("Ń", ('regular', 'semibold', 'semibold_italic'), "above", OFF_ANCHOR),   # acute
    ("êôĈĉĝĤĴĵŜŷếềểễốồổỗộ", STYLES, "above", OFF_ANCHOR),   # circumflex
    ("Ŷ", ('regular', 'semibold'), "above", OFF_ANCHOR),   # circumflex
    ("ČčĎŘřŽǦǧǨǮǯǰ", STYLES, "above", OFF_ANCHOR),   # caron
    ("ŌōǬǭȳḠḸḹṜṝ", STYLES, "above", OFF_ANCHOR),   # macron
    ("Ū", ('regular', 'semibold'), "above", OFF_ANCHOR),   # macron
    ("ḆḇḎḏḴṉṟṮẔẕ", STYLES, "below", OFF_ANCHOR),   # macron below
    ("ḻ", ('regular', 'semibold'), "below", OFF_ANCHOR),   # macron below
    ("Ṟ", ('semibold',), "below", OFF_ANCHOR),   # macron below
    ("Òùǹẁỳ", STYLES, "above", OFF_ANCHOR),   # grave
    ("Ǹ", ('regular', 'semibold', 'semibold_italic'), "above", OFF_ANCHOR),   # grave
    ("Ỳ", ('regular', 'semibold'), "above", OFF_ANCHOR),   # grave
    ("ṳṵṷḁț", STYLES, "below", OFF_ANCHOR),   # on a moved anchor
    ("ỹẙỷğ", STYLES, "above", OFF_ANCHOR),   # on a moved anchor
]
# An accent drawn apart from the combining mark in one style, so that it cannot be measured, moves as the other letter's
UNFOUND = {"ế": "ề"}   # semibold italic: drawn in one with its circumflex, which stands as ề's

GROUPS = (("Dot below", "below", "\u0323"), ("Acute", "above", "\u0301"), ("Circumflex", "above", "\u0302"), ("Caron", "above", "\u030c"),
          ("Macron", "above", "\u0304"), ("Macron below", "below", "\u0331"), ("Grave", "above", "\u0300"))
INTRO = "".join((
            r"\section*{Accents to the anchors: dot below, acute, circumflex, caron, macron, macron below, grave (proposal, 2026-12-30)}" "\n",
            r"\textbf{Recommended:}\begin{enumerate}\itemsep0pt" "\n",
            r"\item \textbf{@ANCHORS@ base anchors corrected first} (section 1), because the anchor was off and not only the accent." "\n",
            r"\item \textbf{@ACCENTS@ accents moved sideways to the anchors} (section 2), in every style. Drawing and height stay. "
            r"A letter is in if one of its styles is 20 or more units off; with them go the other accents that a moved anchor would leave behind." "\n",
            r"\end{enumerate}" "\n",
            r"Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, "
            r"and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added." "\n\n",
            r"\textbf{To look at:} Z below in regular was kept by eye before. Italic Ʒ above was set by the caron of Ǯ, which would now move. "
            r"u and n below in regular and semibold: the designer's own accents agree with the old anchors there; the comparison fonts, and our semibold italic, do not." "\n",
))
PROPOSAL = Proposal("accentrest", "accent_rest_test_sheet", "run_accent_rest_sheet", INTRO, SHIFT, GROUPS, DELETIONS, CURATED, DROPPED, UNFOUND)
