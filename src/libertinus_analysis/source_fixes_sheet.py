"""
Test sheet (2026-12-28), released fonts against the patch: the space at the left of semibold italic's accented
letters (stage 2b, font_patching_widths.py) and the errors of the SFD sources (stage 2, font_patching_sourceerrors.py). All decided 2026-12-28.
"""

from pathlib import Path

from .kerning_sheet import STYLES, SWITCH, family, original, patched, tex, words


def topbar_table():
    """One row per style: d, ƌ as released, ƌ in the patch, and the patch's ƌ between two d's."""
    def cell(style, text, font=""):
        return rf"{{{font}\fontsize{{80}}{{88}}\selectfont{SWITCH[style]} {tex(text)}}}"

    out = [r"\begin{tabular}{@{}>{\footnotesize}p{3cm} p{4.6cm} p{4.6cm} p{4.6cm} l@{}}",
           r" & \textbf{d}, for comparison & \textbf{ƌ released} & \textbf{ƌ in the patch} & \textbf{d ƌ d in the patch}, for the spacing \\"]
    for s in STYLES:
        note = "changed" if s.startswith("semibold") else "not changed"
        out.append(" & ".join([rf"{s.replace('_', ' ')} ({note})", cell(s, "d"), cell(s, "ƌ", r"\Orig"), cell(s, "ƌ"), cell(s, "dƌd")]) + r" \\")
    return "\n".join([*out, r"\end{tabular}\par"])


def write_sheet():
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), STYLES))
    two = (("released", r"\Orig"), ("patch", ""))
    one = ("semibold_italic",)
    Path("tex/source_fixes_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
        family(r"\Orig", "Released", [original(s) for s in STYLES]),
        r"\begin{document}",
        r"\section*{1. Semibold italic: the space at the left of accented letters (approved 2026-12-28)}",
        r"In 137 letters the letter stood 12 units further right than the plain one (a few 5 to 28, or 12 left). It now stands where the plain letter does, as in the other styles, and the accent with it. "
        r"The released fonts also have the uneven space at the right that the patch corrected before.\par\medskip",
        words("nhnḥnȟn nknḳnḱn nsnșnṣn ntnțnṭn", 30, two, one),
        words("HKHḲHǨH HSHȘHṢH HTHȚHṬH HUHǗHǛH", 26, two, one),
        words("HAHǠHẬH OØOǾO HƷHǮH ÆHǢHǼH næǽn HỲHỴH ƯHỮHỰH", 20, two, one),
        r"\newpage",
        r"\section*{2. ƌ (U+018C, d with topbar): the foot of the stem}",
        r"Only the semibold styles were changed: a notch in the counter, where the stem meets the bowl, was closed, and the square foot was replaced by the foot of semibold d (slanted in semibold italic). "
        r"Semibold ƌ also has d's space at both sides, instead of 22 and 18 less. Regular and italic ƌ are the designer's, unchanged, and are here for comparison.\par",
        r"\textbf{Decided 2026-12-28:} the d of both italics ends in a cursive stroke, but the designer's ƌ has a serif foot in both. Semibold italic keeps the serif foot, as italic does.\par\medskip",
        topbar_table(),
        r"\newpage",
        r"\section*{3. Specks removed (approved 2026-12-28)}",
        r"Contours of 1 to 6 units, hardly visible even at this size: ₨ (semibold styles), β Ⅽ (semibold italic), ℵ (italic).\par\medskip",
        words("₨", 80, two, ("semibold",)),
        words("β ₨ Ⅽ", 80, two, one),
        words("ℵ", 80, two, ("italic",)),
        r"\end{document}", ""]), encoding="utf-8")
