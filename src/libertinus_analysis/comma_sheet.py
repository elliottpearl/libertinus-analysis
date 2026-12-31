# comma_sheet.py
"""
Approved 2026-12-30 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet (2026-12-30): the comma of the letters whose cedilla is drawn as a comma, moved sideways to the below anchor, as
Ș ș Ț ț were. Built and drawn by accent_proposal.py.

The height was set by TOP (COMMA_TOP, 2026-12-30). The sideways place was not compared until now, because Unicode encodes the comma
as a cedilla, which the report leaves out as attached (precomposed_redraw_report._canonical now reads it as U+0326).
ģ is not here: its comma is above.
"""

import statistics
from functools import cache

from .accent_proposal import FONTS, PATCH, REST, Proposal, _comparison_paths, _has, _outside, _sample, _signed, path
from .cap_anchors_sheet import COMPARISON, Letters
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLES

LETTERS = "ĢĶķĻļŅņŖŗḐḑ"
SHIFT = [(LETTERS, STYLES, "below", "accent off the letter's anchor")]
GROUPS = (("Comma below", "below", "\u0326"),)
WORDS = (
    ("Latvian", "ķirsis, ļaudis, ņemt, viņš, ceriņi, ĶIRSIS, ĻAUDIS, ŅEMT, ĢIMENE"),
    ("Latvian before 1946", "jūŗa, kaŗš, JŪŖA, KAŖŠ"),
    ("Livonian", "Līvõ kēļ, kuoŗ, ūḑ, ŪḐ, KĒĻ"),
    ("beside Ș Ț", "ȘĶȚĻȘŅȚŖȘḐȚĢ, șķțļșņțŗșḑț"),
)
INTRO = "".join((
    r"\section*{The commas of Ģ Ķ ķ Ļ ļ Ņ ņ Ŗ ŗ Ḑ ḑ to the below anchors (proposal, 2026-12-30)}" "\n",
    r"\textbf{Recommended:} move the comma of these 11 letters sideways to the letter's below anchor, as was done for Ș ș Ț ț, at most @LARGEST@ units. "
    r"Only the place changes: the comma's drawing, and its height (top at $-$54), stay. The small capitals follow their capitals, and the kerning rule opens italic Ąŗ by 4." "\n\n",
    r"\textbf{Look first at italic Ņ and Ŗ,} which move most. "
    r"\textbf{Semibold italic Ņ} hardly moves: its comma is already midway between the two stems, the anchor decided on 2026-12-27 (Ṇ Ṉ). It counts as right of the middle only because the upper left serif is long." "\n\n",
    r"Of @COMPARED@ commas (a letter in a style) that the comparison fonts also have, @BEFORE@ are outside the range of those fonts now, and @AFTER@ as proposed. "
    r"\textbf{Not in the patch.} The test fonts are the whole patch with this change added." "\n\n",
    r"\textbf{Languages.} Ģ Ķ Ļ Ņ: Latvian; Livonian has Ļ Ņ too. Ŗ: Livonian, and Latvian before 1946. Ḑ: Livonian. None is Lithuanian, which has ogoneks (Ą Ę Į Ų). "
    r"Ș Ț, already done, are Romanian; Livonian has Ț too. Marshallese also writes Ļ Ņ, but wants a real cedilla there, which this does not address." "\n\n",
))


@cache
def _fonts(style):
    i = STYLES.index(style)
    return (Letters(patched(style), SLOPE[style]), Letters(path(PROPOSAL, style), SLOPE[style]),
            [Letters(f"fonts/{_comparison_paths(name)[i]}") for name, _ in FONTS])


def _numbers():
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{22pt}}rrl" * 4 + r"@{}}\toprule & " + " & ".join(rf"\multicolumn{{3}}{{l}}{{{STYLE_LABEL[s]}}}" for s in STYLES)
           + r"\\ & " + " & ".join([r"now & \textbf{new} & others"] * 4) + r"\\\midrule"]
    for char in LETTERS:
        cells = []
        for style in STYLES:
            now, new, others = _fonts(style)
            a, b = now.offset(char, "below"), new.offset(char, "below")
            theirs = [v for m in others if (v := m.offset(char, "below")) is not None]
            red = lambda v: rf"\textcolor{{red}}{{{_signed(v)}}}" if _outside(v, theirs) else _signed(v)
            cells.append(rf"{red(a)} & \textbf{{{red(b)}}} & {_signed(round(statistics.median(theirs)))} ({_signed(min(theirs))} to {_signed(max(theirs))})")
        out.append(f"{char} & " + " & ".join(cells) + r"\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}\par\medskip"])


def _comparison(style):
    out = [r"\begin{tabular}{@{}l" + "c" * len(LETTERS) + r"@{}}"]
    for name, family in (("now", PATCH), (r"\textbf{proposed}", REST), *COMPARISON):
        has = lambda c: family in (PATCH, REST) or _has(name, style, c)
        out.append(f"{name} & " + " & ".join(_sample(family, style, c, 24) if has(c) else "--" for c in LETTERS) + r"\\")
    return "\n".join([rf"\subsection*{{{STYLE_LABEL[style]}}}", *out, r"\end{tabular}\par"])


def extra_section(p):
    words = [r"\section*{In words}" "\n"]
    for label, text in WORDS:
        words.append(rf"\begin{{minipage}}{{\linewidth}}\textbf{{{label}}}\par\begin{{tabular}}{{@{{}}lll@{{}}}}" "\n")
        for style in STYLES:
            words.append(rf"{STYLE_LABEL[style]} & now & {_sample(PATCH, style, text, 17)}\\ & \textbf{{proposed}} & {_sample(REST, style, text, 17)}\\" "\n")
        words.append(r"\end{tabular}\end{minipage}\par\medskip" "\n")
    return "".join((
        r"\section*{Beside the comparison fonts}" "\n"
        "The comma's middle from the middle of the letter's ink, across the slant, per 1000; minus is left. Others: median (range), with Brill, which is in the numbers only. "
        r"\textcolor{red}{Red}: outside that range. A letter that a font draws with a real cedilla is not counted." "\n\n",
        _numbers(), "\n\\newpage\n", "\n".join(map(_comparison, STYLES)), "\n\\newpage\n", *words, "\n\\newpage\n"))


PROPOSAL = Proposal("comma", "comma_test_sheet", "run_comma_sheet", INTRO, SHIFT, GROUPS, extra_section=extra_section)
