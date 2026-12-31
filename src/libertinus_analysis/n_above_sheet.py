# n_above_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the anchor above n halfway between its two stems in every style, as above u, and the accents of n
moved to it. Built and drawn by accent_proposal.py.

Of twelve rules tried on the comparison fonts' n it is the closest to their accents in both the romans (mean 3 off, as the middle of
the letter) and the italics (mean 6; the middle of the letter 13). ŋ, curated on the midline of its counter (2026-11-18), follows
the same idea.
"""

from .accent_proposal import ABOVE, Proposal
from .precomposed_redraw_report import STYLES

OFF_ANCHOR = "accent off the letter's anchor"
SHIFT = [
    ("ñń", STYLES, "above", OFF_ANCHOR),
    ("ň", ("regular",), "above", OFF_ANCHOR),
]
GROUPS = (("Tilde", "above", "\u0303"), ("Acute", "above", "\u0301"), ("Caron", "above", "\u030c"))
INTRO = "".join((
    r"\section*{The anchor above n, and its accents (proposal, 2026-12-30)}" "\n",
    r"\textbf{Recommended:}\begin{enumerate}\itemsep0pt" "\n",
    r"\item \textbf{n in every style: halfway between the stems}, as u; ŋ is on the midline of its counter already. In regular the marks move right, in the italic styles left." "\n",
    r"\item \textbf{The accents of ñ ń ň go with the anchor} (ǹ ṅ, and ň outside regular, are in the patch's list already and follow), at most @LARGEST@ units." "\n",
    r"\end{enumerate}" "\n",
    r"Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, "
    r"and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added." "\n\n",
))
PROPOSAL = Proposal("nabove", "n_above_test_sheet", "run_n_above_sheet", INTRO, SHIFT, GROUPS, outline={"STEM_MIDDLE": {0x006E: (ABOVE,)}})
