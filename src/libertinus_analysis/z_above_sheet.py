# z_above_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the accents of ź ž ẑ moved to the anchor above z, which stays. Built and drawn by accent_proposal.py.

The anchor: the middle of the letter in the romans (regular's designer anchor, semibold's metric candidate) and, curated the same
day, the middle of the top stroke in the italics, where the slanted letter's middle is about 13 further right. Of eight rules, those that
read the top of the letter are the closest to the comparison fonts' ž ż in the italics (8 off; the middle of the letter 22); in
the romans none is much better than the middle (9 to 10).
"""

from .accent_proposal import Proposal
from .precomposed_redraw_report import STYLES

OFF_ANCHOR = "accent off the letter's anchor"
SHIFT = [
    ("źẑ", STYLES, "above", OFF_ANCHOR),
    ("ž", ("italic", "semibold", "semibold_italic"), "above", OFF_ANCHOR),
]
GROUPS = (("Acute", "above", "\u0301"), ("Caron", "above", "\u030c"), ("Circumflex", "above", "\u0302"))
INTRO = "".join((
    r"\section*{The accents of ź ž ẑ (proposal, 2026-12-30)}" "\n",
    r"\textbf{Recommended:}\begin{enumerate}\itemsep0pt" "\n",
    r"\item \textbf{The anchor above z stays}: the middle of the letter in the roman styles, the middle of the top stroke in the italic ones (set earlier today). There the rules that read the top of the letter fit the comparison fonts' ž ż best: 8 off on average, against 22 for the middle of the letter." "\n",
    r"\item \textbf{The accents of ź ž ẑ go to it}, at most @LARGEST@ units (ż, and ž in regular, are there already)." "\n",
    r"\end{enumerate}" "\n",
    r"Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, "
    r"and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added." "\n\n",
))
PROPOSAL = Proposal("zabove", "z_above_test_sheet", "run_z_above_sheet", INTRO, SHIFT, GROUPS)
