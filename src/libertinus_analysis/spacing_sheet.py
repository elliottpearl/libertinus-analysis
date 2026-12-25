"""
Test sheet (2026-12-24): the spacing changes that followed the kerning review, all approved and
in the patch: the spreading of capitals made symmetrical and more kerned pairs (stage 9e,
font_patching_kerning.py), the width of W in the semibold styles and of semibold italic's
accented letters (stage 2b, font_patching_widths.py). Released fonts against the patch.
"""

from pathlib import Path

from .kerning_sheet import STYLES, family, original, patched, words


def write_sheet():
    two = (("released", r"\Orig"), ("patch", ""))
    three = (*two, ("STIX Two", r"\Stix"))
    semibolds, light = ("semibold", "semibold_italic"), ("regular", "italic")
    page = r"\newpage"
    note = lambda t: t + r"\par\medskip"
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), STYLES))
    Path("tex/spacing_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
        family(r"\Orig", "Released", [original(s) for s in STYLES]),
        family(r"\Stix", "Stix", [f"STIXTwoText-{x}.ttf" for x in ("Regular", "Italic", "SemiBold", "SemiBoldItalic")]),
        r"\begin{document}",
        r"\section*{1. H I N and the other straight capitals: the designer's inconsistencies}",
        r"\textbf{A. Regular and italic: spread in one order only.} H T gets 37 and H V 24, but T H and V H get nothing, though the shapes are mirror images. "
        r"In regular the ink of H V was 45 apart and of V H 17; in italic V H was 5 apart and W H 2, almost touching. "
        r"In the patch: T 37 and U V W Y 24 before B D E F H I K L N P R.\par\medskip",
        words("THE HT TIME IT VIEW IV UN NU WHY VP", 26, two, light),
        r"\medskip\textbf{B. Semibold and semibold italic: M is left out.} H H and H N are spread by 24, H M and M H were not; K X before straight letters 37, before M nothing. "
        r"In the patch: the same values for M (not N M, which is wide already).\par\medskip",
        words("HIM HIN IMMINENT MIME MEN KM KN", 26, two, semibolds),
        page,
        r"\section*{2. Pairs the other fonts tighten}",
        note(r"F before e o a: −40 (released 0; median of the other fonts −40). P before e o a: −25 (−28). A U: −45 in regular and italic (semibold has −59). "
             r"Only in the semibold styles: A before v w −55 (released −34), A y −50, A u −30, K y −40 (released 0, though regular has −54 and more)."),
        words("Fon Fe Fante Persian Polish Palau AUX", 25, three, light),
        words("Fon Fe Fante Polish Avar Aymara Awa Aux Kyrgyz", 25, three, semibolds),
        page,
        r"\section*{3. The width of W}",
        note(r"Semibold W had 20 units of empty space at its right, semibold italic's 19; V has none, nor has regular's W. In semibold italic Ẃ Ẁ Ŵ Ẅ had semibold's width, 998, where W had 957. "
             r"The kerns of W before e o a A and a full stop are 10 less tight than V's (We −65, Ve −75), so that both letters stand equally near."),
        words("Will Vim Which Write ŴV Ẃi We Ve Wo Vo WAVA W.V.", 24, two, semibolds),
        r"\section*{4. Accented letters of semibold italic that are wider or narrower than the letter: corrected}",
        note(r"209 letters, with the plain letter's space at the right again: Ź was 715 and is 598, Ń 809 and 742, Ŕ 680 and 584, ŕ 404 and 444."),
        words("ZIŹI ZaŹaŻa NINŃIŃ RIRŔI SaŚaŠa rorŕo CaĆa KaĶa EIÉI", 23, two, ("semibold_italic",)),
        r"\end{document}", ""]), encoding="utf-8")
