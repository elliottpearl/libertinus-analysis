# a_u_above_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the anchors above a (regular, semibold) and u (every style), by a geometric rule, and their
accents moved to them. Built and drawn by accent_proposal.py.

    a       the ink centroid, the rounded letter rule for closed letters, which italic a, d, q ... already have. Of twelve rules tried
            on the comparison fonts' roman a it is the closest to their accents (mean 6 off; the middle of the letter 14).
    u       halfway between the two stems, at half the letter's height, as U in semibold. The closest of the twelve in every
            style (mean 5 off in the romans, 7 in the italics; the middle of the letter 7 and 18): the serifs, at the top left and
            at the bottom right, do not count.
"""

from .accent_proposal import ABOVE, PATCH, REST, Proposal
from .precomposed_redraw_report import STYLES

ROMANS = ("regular", "semibold")
OFF_ANCHOR = "accent off the letter's anchor"
SHIFT = [
    ("àáâãäåāăǎȃả", ROMANS, "above", OFF_ANCHOR),
    ("ấầẩẫậắằẳẵặ", ROMANS, "above", "accents to stand as those of â and ă"),
    ("úûüũūůǔȗủ", STYLES, "above", OFF_ANCHOR),
    ("ǘǚǜ", STYLES, "above", "accents to stand as those of ü"),
]
GROUPS = (("Acute", "above", "\u0301"), ("Diaeresis", "above", "\u0308"), ("Grave", "above", "\u0300"), ("Circumflex", "above", "\u0302"),
          ("Tilde", "above", "\u0303"), ("Macron", "above", "\u0304"), ("Breve", "above", "\u0306"), ("Caron", "above", "\u030c"),
          ("Ring", "above", "\u030a"), ("Hook above", "above", "\u0309"), ("Inverted breve", "above", "\u0311"))
INTRO = "".join((
    r"\section*{The anchors above a and u, and their accents (proposal, 2026-12-30)}" "\n",
    r"\textbf{Recommended:}\begin{enumerate}\itemsep0pt" "\n",
    r"\item \textbf{a in regular and semibold: the ink centroid}, the rule that a in the italic styles, d and q already have. The marks move right." "\n",
    r"\item \textbf{u in every style: halfway between the stems}, as U in semibold. The marks move right." "\n",
    r"\item \textbf{The accents of á ä ü \ldots{} go with the anchors} (@ACCENTS@ letters listed; ȁ ȧ ù ŭ ű ȕ and ǻ are in the patch's lists already and follow), at most @LARGEST@ units." "\n",
    r"\end{enumerate}" "\n",
    r"Each is the closest to the comparison fonts of twelve rules tried. "
    r"Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, "
    r"and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added." "\n\n",
))
PROPOSAL = Proposal("auabove", "a_u_above_test_sheet", "run_a_u_above_sheet", INTRO, SHIFT, GROUPS,
                    outline={"ROMAN_CLOSED": {0x0061: (ABOVE,)}, "STEM_MIDDLE": {0x0075: (ABOVE,)}})
