# accent_final_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the letters with one accent per side that still had an open difference: sideways 5 or more,
in height 10 or more. Built and drawn by accent_proposal.py.

Base anchors first, where they are what is off:
    N above, regular     the designer's is 7 left of the middle, where the other styles and the comparison fonts have it: metric candidate
    H below, italic      the same, 7 right
    y v above, romans    halfway between the two arms, the rule of n and u (y's upper part is v's): 7 and 13 right of the letter's
                         middle, since the left arm is the heavier. Mean distance from the comparison fonts' accents: y 6, v 7;
                         the letter's middle 15 and 14. Not w (12 either way), nor the italics, whose left arm is curved
    ae above             the middle of the top quarter of the letter, the best of seven rules (9 off in the romans, 4.5 in the italics);
                         regular's designer anchor is on it
Heights: the double grave of the capitals (drawn up to 17 apart; to that of Ȅ Ȍ), the acute of l, the tilde below (semibold italic -49 to -64), and
semibold italic's o-slash acute, italic Â's circumflex, each at the combining mark's height or that of the plain letter.
"""

from .accent_heights_sheet import Heights, _table
from .accent_proposal import ABOVE, BELOW, FONTS, Proposal, _comparison_paths, path
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLES

ROMANS, ITALICS = ("regular", "semibold"), ("italic", "semibold_italic")
NOT_SI, NOT_ITALIC = ("regular", "italic", "semibold"), ("regular", "semibold", "semibold_italic")
OFF_ANCHOR = "accent off the letter's anchor"
SHIFT = [
    ("ĺ", NOT_SI, "above", OFF_ANCHOR),   # acute accent
    ("ǿǼ", STYLES, "above", OFF_ANCHOR),   # acute accent
    ("Ý", ROMANS, "above", OFF_ANCHOR),   # acute accent
    ("ŵŝĜẐệ", STYLES, "above", OFF_ANCHOR),   # circumflex accent
    ("Ñ", NOT_ITALIC, "above", OFF_ANCHOR),   # tilde
    ("ṼỸ", ROMANS, "above", OFF_ANCHOR),   # tilde
    ("ǣḡ", STYLES, "above", OFF_ANCHOR),   # macron
    ("Ȳ", ROMANS, "above", OFF_ANCHOR),   # macron
    ("ḝ", STYLES, "above", OFF_ANCHOR),   # breve
    ("ÿẅẍ", STYLES, "above", OFF_ANCHOR),   # diaeresis
    ("Ÿ", ROMANS, "above", OFF_ANCHOR),   # diaeresis
    ("Ỷ", ROMANS, "above", OFF_ANCHOR),   # hook above
    ("ŤȞ", STYLES, "above", OFF_ANCHOR),   # caron
    ("Ň", NOT_ITALIC, "above", OFF_ANCHOR),   # caron
    ("ṃḳḤ", STYLES, "below", OFF_ANCHOR),   # dot below
    ("ṚṜ", ("italic", "semibold"), "below", OFF_ANCHOR),   # dot below
    ("ẒỰỴ", NOT_SI, "below", OFF_ANCHOR),   # dot below
    ("ḥ", ITALICS, "below", OFF_ANCHOR),   # dot below
    ("ḷịṆḹ", ROMANS, "below", OFF_ANCHOR),   # dot below
    ("ṱṋḙ", STYLES, "below", OFF_ANCHOR),   # circumflex accent below
    ("ḘṶṰ", NOT_SI, "below", OFF_ANCHOR),   # circumflex accent below
    ("ḽṊ", ROMANS, "below", OFF_ANCHOR),   # circumflex accent below
    ("ḫḪ", STYLES, "below", OFF_ANCHOR),   # breve below
    ("ḭ", ROMANS, "below", OFF_ANCHOR),   # tilde below
    ("ḛṴ", STYLES, "below", OFF_ANCHOR),   # tilde below
    ("ṯḵẖḺ", STYLES, "below", OFF_ANCHOR),   # macron below
    ("Ṉ", ROMANS, "below", OFF_ANCHOR),   # macron below
]
DELETIONS = {"regular": {("N", ABOVE)}, "italic": {("H", BELOW)}}
CURATED = {"italic": {"æ": {ABOVE: 493}}, "semibold": {"æ": {ABOVE: 368}},
           "semibold_italic": {"æ": {ABOVE: 358}}}
DOUBLE_GRAVES, TILDES_BELOW = "ȀȄȈȌȐȔ", "ḛḭṵḚḬṴ"
FOOT = [
    (DOUBLE_GRAVES, ("regular",), 680, "double grave at uneven heights"),   # Ȅ Ȍ stay
    (DOUBLE_GRAVES, ("italic", "semibold", "semibold_italic"), 681, "double grave at uneven heights"),
    ("Â", ("italic",), 696, "circumflex 5 higher than on Ê Î Ô Û"),
    *(("ĺ", (s,), y, "acute lower than the combining one over l") for s, y in zip(STYLES, (733, 737, 733, 738))),
    ("ǿ", ("semibold_italic",), 504, "acute lower than on ó"),
]
TOP = [(TILDES_BELOW, (s,), y, "tilde at uneven heights") for s, y in zip(STYLES, (-62, -66, -56, -63))]
GROUPS = (
    ("Acute", "above", "\u0301"), ("Circumflex", "above", "\u0302"), ("Tilde", "above", "\u0303"), ("Macron", "above", "\u0304"),
    ("Breve", "above", "\u0306"), ("Diaeresis", "above", "\u0308"), ("Hook above", "above", "\u0309"), ("Caron", "above", "\u030c"),
    ("Dot below", "below", "\u0323"), ("Circumflex below", "below", "\u032d"), ("Breve below", "below", "\u032e"),
    ("Tilde below", "below", "\u0330"), ("Macron below", "below", "\u0331"))
INTRO = r"""\section*{The last letters with one accent per side (proposal, 2026-12-30)}
\textbf{Recommended:}\begin{enumerate}\itemsep0pt
\item \textbf{Five base anchors:} N above in regular and H below in italic to the middle of the letter; y and v above in the romans halfway between the two arms, as n and u; æ above over the middle of the letter's top quarter in italic and the semibold styles, as in regular.
\item \textbf{@ACCENTS@ accents sideways to the anchors}, at most @LARGEST@ units: every one still 5 or more off, common or not.
\item \textbf{Heights}, where 10 or more off: the double grave of the capitals, the acute of ĺ, the tilde below, semibold italic ǿ and italic Â.
\end{enumerate}
The accents of y that are at the anchor already (ý ỳ ŷ ȳ …) and semibold ṽ move with it, in regular by up to 7, in semibold by up to 14.

Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added.

"""


def extra_section(p):
    fonts = {style: {"Now": Heights(patched(style), SLOPE[style]), r"\textbf{Proposed}": Heights(path(p, style), SLOPE[style]),
                     **{name: Heights(f"fonts/{_comparison_paths(name)[i]}", SLOPE[style]) for name, _ in FONTS}} for i, style in enumerate(STYLES)}

    def spread(letters, value):
        def number(m):
            found = sorted({value(m.contours(c)) for c in letters if ord(c) in m.cmap})
            return "--" if not found else str(found[0]) if len(found) == 1 else f"{found[0]} to {found[-1]}"
        return number

    foot = lambda boxes: round(min(b[1] for b in boxes if b[1] > max(c[1] for c in boxes) - 15))
    top = lambda boxes: round(max(b[3] for b in boxes if b[3] < 0))
    return "".join((
        r"\newpage\section*{Heights: the double grave of the capitals, and ĺ}" "\n" "The number is the foot of the double grave, per 1000. After the bar: ĺ and l with the combining acute. Brill in the numbers only.\n\n",
        _table(fonts, DOUBLE_GRAVES, spread(DOUBLE_GRAVES, foot), r'\,\textbar\,ĺ\,l\cgj \char"0301\relax'),
        r"\newpage\section*{Heights: the tilde below}" "\n" "The number is the top of the tilde. After the bar: the combining one on e u.\n\n",
        _table(fonts, TILDES_BELOW, spread(TILDES_BELOW, top), r'\,\textbar\,e\cgj \char"0330\relax\,u\cgj \char"0330\relax'), "\n\\newpage\n"))


PROPOSAL = Proposal("accentfinal", "accent_final_test_sheet", "run_accent_final_sheet", INTRO, SHIFT, GROUPS, DELETIONS, CURATED,
                    outline={"ROMAN_ARMS": {0x0079: (ABOVE,), 0x0076: (ABOVE,)}}, foot=FOOT, top=TOP, extra_section=extra_section)
