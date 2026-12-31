# s_t_below_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the anchor below s on its ink centroid in every style, as above a, and the dots of ṣ ṩ ṭ Ṭ
moved to the anchors. t's anchors stay. Built and drawn by accent_proposal.py.

The ink centroid is the closest of eight rules to the comparison fonts' dot and macron below on s in the romans (mean 3 off; the
middle of the letter 5) and as good as the others in the italics (10, 9 to 11), where those fonts scatter.
For t the nearest rule is halfway between the foot and the middle of the letter; it gives 4, 2, 7, -4 from the middle where the
anchors have 12, 10, 12, 5, set earlier the same day in the romans from the comparison fonts. Too small a difference to replace them.
"""

from .accent_proposal import BELOW, Proposal
from .precomposed_redraw_report import STYLES

OFF_ANCHOR = "accent off the letter's anchor"
SHIFT = [
    ("ṣṩṭ", STYLES, "below", OFF_ANCHOR),
    ("Ṭ", ("regular", "italic", "semibold"), "below", OFF_ANCHOR),
]
GROUPS = (("Dot below", "below", "\u0323"),)
INTRO = "".join((
    r"\section*{The anchor below s, and the dots of ṣ and ṭ (proposal, 2026-12-30)}" "\n",
    r"\textbf{Recommended:}\begin{enumerate}\itemsep0pt" "\n",
    r"\item \textbf{s below in every style: the ink centroid}, the rule of a above." "\n",
    r"\item \textbf{t below stays:} regular and semibold were set earlier today from the comparison fonts, and the italics agree with them." "\n",
    r"\item \textbf{The dots of ṣ ṩ ṭ Ṭ go to the anchors}, at most @LARGEST@ units. The comma of ș is in the patch's list already and follows, as does the hooked ʂ in the romans." "\n",
    r"\end{enumerate}" "\n",
    r"Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, "
    r"and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added." "\n\n",
))
PROPOSAL = Proposal("stbelow", "s_t_below_test_sheet", "run_s_t_below_sheet", INTRO, SHIFT, GROUPS, outline={"CLOSED": {0x0073: (BELOW,)}})
