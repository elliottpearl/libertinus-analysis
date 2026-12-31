# diaeresis_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: ë Ä Š. Built and drawn by accent_proposal.py.

    diaeresis   one height per style for the lowercase letters and one for the capitals, drawn and combining: the designer's on
                ä ö ü and on Ö Ü. The combining one moves to it, and the few drawn ones that are off.
    ë           in the semibold styles its e is drawn 4 higher than e; it goes down (the diaeresis is level with ä's already).
    Š           the caron to the anchor above S, which in italic moves to the middle of S's upper half, 12 left: semibold italic's
                designer anchor is there already, as the comparison fonts' Š Ŝ Ṡ (medians -7 -11 -17 italic, -18 -13 -15 semibold italic).
"""

from .accent_heights_sheet import Heights, _table
from .accent_proposal import ABOVE, FONTS, Proposal, _comparison_paths, _signed, path
from .kerning_sheet import patched
from .precomposed_redraw_report import ALL, SLOPE, STYLES

LOWERCASE = "äëïöüÿẅẍ"
CAPITALS = "ÄËÏÖÜẌḦ"   # Ÿ Ẅ are level with Ü (LEVEL)
UNEVEN = "diaeresis at uneven heights"
LOW = {"regular": 528, "italic": 527, "semibold": 518, "semibold_italic": 518}
CAP = {"regular": 710, "italic": 696, "semibold": 694, "semibold_italic": 695}
MARKS = {"regular": {"\u0308": {ABOVE: (-210, 643)}}, "semibold": {"\u0308": {ABOVE: (-186, 647)}},
         "semibold_italic": {"\u0308": {ABOVE: (-247, 651)}}}
MARKS_BY_NAME = {"regular": {"dieresis.cap": {ABOVE: (-238, 849)}}, "semibold": {"dieresis.cap": {ABOVE: (-238, 849)}}}
RAISED = {"semibold": {"edieresis": ("e", 4)}, "semibold_italic": {"edieresis": ("e", 4)}}
SHIFT = [("Š", ALL, "above", "accent off the letter's anchor")]
GROUPS = (("Caron, and the other accents of S", "above", "\u030c"), ("Acute", "above", "\u0301"), ("Circumflex", "above", "\u0302"),
          ("Dot above", "above", "\u0307"))
INTRO = r"""\section*{ë, Ä and Š (proposal, 2026-12-30)}
\textbf{Recommended:}\begin{enumerate}\itemsep0pt
\item \textbf{Diaeresis: one height for the lowercase letters and one for the capitals in each style}, drawn and combining (U+0308): the height the designer has on ä ö ü and on Ö Ü. The combining one moves to it by 1 to 9; of the drawn ones, ẅ ẍ and in some styles Ä Ï Ẍ Ḧ, by at most 11.
\item \textbf{ë in the semibold styles:} its e is drawn 4 higher than e itself, an error of the source. It goes down; the diaeresis stays, level with ä's.
\item \textbf{S above in italic: 12 left}, over the middle of the upper half of the letter, where semibold italic has it and the comparison fonts put Š Ŝ Ṡ. The other styles stay.
\item \textbf{The caron of Š goes to the anchor}, as those of the other capitals.
\end{enumerate}
Of @COMPARED@ accents (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, and @AFTER@ as proposed. \textbf{Not in the patch.} The test fonts are the whole patch with these changes added.

"""


def extra_section(p):
    fonts = {style: {"Now": Heights(patched(style), SLOPE[style]), r"\textbf{Proposed}": Heights(path(p, style), SLOPE[style]),
                     **{name: Heights(f"fonts/{_comparison_paths(name)[i]}", SLOPE[style]) for name, _ in FONTS}} for i, style in enumerate(STYLES)}

    def feet(letters, above):
        def number(m):
            found = {}
            for c in letters:
                if boxes := m.contours(c):
                    found.setdefault(round(min(b[1] for b in boxes if b[1] > above)), []).append(c)
            return ", ".join(f"{y} {''.join(cs) if len(found) > 1 else ''}".strip() for y, cs in sorted(found.items())) or "--"
        return number

    combining = lambda letters: r"\,\textbar\," + r"\,".join(rf'{b}\cgj \char"0308\relax' for b in letters)
    return "".join((
        r"\newpage\section*{The diaeresis on lowercase letters}" "\n" "The number is the foot of the dots, per 1000, with the letters where they differ. After the bar: the combining diaeresis on a e o. Brill in the numbers only.\n\n",
        _table(fonts, "äëöüẅẍ", feet(LOWERCASE, 440), combining("aeo")),
        r"\newpage\section*{The diaeresis on capitals}" "\n" "As before; after the bar, the combining diaeresis on A O.\n\n",
        _table(fonts, "ÄËÏÖÜ", feet(CAPITALS + "ŸẄ", 610), combining("AO")), "\n\\newpage\n"))


PROPOSAL = Proposal("diaeresis", "diaeresis_test_sheet", "run_diaeresis_sheet", INTRO, SHIFT, GROUPS,
                    curated={"italic": {"S": {ABOVE: 390}}}, marks=MARKS, marks_by_name=MARKS_BY_NAME, raised=RAISED,
                    foot=[(LOWERCASE, (s,), y, UNEVEN) for s, y in LOW.items()] + [(CAPITALS, (s,), y, UNEVEN) for s, y in CAP.items()],
                    extra_section=extra_section)
