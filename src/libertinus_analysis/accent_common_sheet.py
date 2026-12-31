# accent_common_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: common letters whose accent is 5 to 19 units from an anchor that has a geometric rule. Built and
drawn by accent_proposal.py.

The anchor is set by a rule (rounded letter rule, metric candidate) or is within 3 units of the metric candidate; the letter, or
one of its family, is in 20 or more LangSci books. Left out: è (as ò: the comparison fonts have the grave left of the middle), and the letters
whose own anchor is still to be settled (a and u above; regular n above, so regular ň; t below; italic s below; semibold italic z above;
h below in the italic styles).
"""

from .accent_proposal import PATCH, REST, Proposal
from .precomposed_redraw_report import STYLES

ROMANS = ("regular", "semibold")
OFF_ANCHOR = "accent off the letter's anchor"
SHIFT = [
    ("šćěēĕǒŏȏ", STYLES, "above", OFF_ANCHOR),
    ("ÖÔǑŎȎ", STYLES, "above", OFF_ANCHOR),
    ("ỐỒỔỖỘ", STYLES, "above", "accents to stand as those of Ô"),
    ("ň", ("italic", "semibold", "semibold_italic"), "above", OFF_ANCHOR),
    ("ž", ("regular",), "above", OFF_ANCHOR),
    ("ẹệṇ", STYLES, "below", OFF_ANCHOR),
    ("ḥ", ROMANS, "below", OFF_ANCHOR),
]
GROUPS = (("Caron", "above", "\u030c"), ("Acute", "above", "\u0301"), ("Diaeresis", "above", "\u0308"), ("Circumflex", "above", "\u0302"),
          ("Macron", "above", "\u0304"), ("Breve", "above", "\u0306"), ("Inverted breve", "above", "\u0311"), ("Dot below", "below", "\u0323"))
INTRO = "".join((
    r"\section*{Common letters with a small difference: the accents to the anchors (proposal, 2026-12-30)}" "\n",
    r"\textbf{Recommended:} move @ACCENTS@ accents sideways to the anchors, at most @LARGEST@ units. In all of them the anchor has a geometric rule, and the letter or one of its family is in 20 or more LangSci books." "\n\n",
    r"\textbf{Look at two closely:} ć in the italic styles and ẹ in italic move away from the middle of the comparison fonts, but stay within or at the edge of their range." "\n\n",
    r"Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, "
    r"and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added." "\n\n",
))
PROPOSAL = Proposal("accentcommon", "accent_common_test_sheet", "run_accent_common_sheet", INTRO, SHIFT, GROUPS)
