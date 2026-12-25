"""
Test sheet (2026-12-24): the letters rebuilt or moved in stage 2b (font_patching_widths.py):
semibold italic Ĵ ǭ, italic Ǧ Ǩ Ǐ Ą Ĵ ṏ; released fonts against the patch.
"""

from pathlib import Path

from .kerning_sheet import STYLES, family, original, patched, words


def write_sheet():
    two = (("released", r"\Orig"), ("patch", ""))
    note = lambda t: t + r"\par\medskip"
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), STYLES))
    Path("tex/odd_letters_test_sheet.tex").write_text("\n".join([
        r"\documentclass[10pt]{article}",
        r"\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{xcolor}",
        r"\geometry{a4paper,landscape,left=1cm,right=1cm,top=0.8cm,bottom=0.6cm}",
        r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}",
        rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
        family(r"\Orig", "Released", [original(s) for s in STYLES]),
        r"\begin{document}",
        r"\section*{1. Semibold italic Ĵ}",
        note(r"Its J was another letter than J: a flat serif at the top, no crossbar, a deeper tail, and 141 narrower. In the patch: the style's own J with the flat circumflex."),
        words("J Ĵ JĴ Ĵurnalo JAĴO Ĵaŭdo", 34, two, ("semibold_italic",)),
        words("J Ĵ JĴ Ĵurnalo JAĴO Ĵaŭdo", 34, two, ("italic",)),
        r"\section*{2. Semibold italic ǫ ǭ}",
        note(r"ǫ is o with o's width; only the measurement was misled, by the ogonek. ǭ was 10 wider and now has the same width."),
        words("o ǫ ō ǭ nonǫnǭn", 34, two, ("semibold_italic",)),
        r"\newpage",
        r"\section*{3. Italic Ǧ Ǩ Ǐ Ą Ĵ ṏ}",
        note(r"Ǧ Ǩ Ǐ Ą (and Ǡ) had an old drawing of the letter, up to 28 wider than G K A; Ĵ stood 47 too far left, with a shorter tail; ṏ 40 too far left. Now each is the plain letter with the accent or ogonek it had."),
        words("GǦ KǨ IǏ AĄ JĴ oṏ", 46, two, ("italic",)),
        words("HGaǦaĜa KaǨa IIǏI AnĄn HJaĴa nonṏn", 27, two, ("italic",)),
        words("Ądam KSIĄŻKA Ǧabal Ǩola Ĵurnalo", 27, two, ("italic",)),
        r"\end{document}", ""]), encoding="utf-8")
