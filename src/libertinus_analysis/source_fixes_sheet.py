"""
Test sheet (2026-12-28), released fonts against the patch: the space at the left of semibold italic's accented
letters (stage 2b, font_patching_widths.py) and the errors of the SFD sources (stage 2, font_patching_sourceerrors.py).
"""

from pathlib import Path

from .kerning_sheet import STYLES, family, original, patched, words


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
        r"\section*{1. Semibold italic: the space at the left of accented letters}",
        r"In 137 letters the letter stood 12 units further right than the plain one (a few 5 to 28, or 12 left). It now stands where the plain letter does, as in the other styles, and the accent with it. "
        r"The released fonts also have the uneven space at the right that the patch corrected before.\par\medskip",
        words("nhnḥnȟn nknḳnḱn nsnșnṣn ntnțnṭn", 30, two, one),
        words("HKHḲHǨH HSHȘHṢH HTHȚHṬH HUHǗHǛH", 26, two, one),
        words("HAHǠHẬH OØOǾO HƷHǮH ÆHǢHǼH næǽn HỲHỴH ƯHỮHỰH", 20, two, one),
        r"\newpage",
        r"\section*{2. ƌ in the semibold styles}",
        r"The counter had a notch where the stem meets the bowl, and the foot was square. The counter now closes as in d, and the foot is semibold d's (in semibold italic slanted; "
        r"its d has a cursive stroke instead). To decide: should semibold italic ƌ get that stroke? The width is unchanged.\par\medskip",
        words("dƌd ƌ", 90, two, ("semibold", "semibold_italic")),
        r"\newpage",
        r"\section*{3. Specks removed}",
        r"Contours of 1 to 6 units, hardly visible even at this size: ₨ (semibold styles), β Ⅽ (semibold italic), ℵ (italic).\par\medskip",
        words("₨", 80, two, ("semibold",)),
        words("β ₨ Ⅽ", 80, two, one),
        words("ℵ", 80, two, ("italic",)),
        r"\end{document}", ""]), encoding="utf-8")
