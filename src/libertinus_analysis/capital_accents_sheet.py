"""
Review sheet for the heavier capital accents of the semibold styles, approved and in the patch since
2026-12-28 (stage 3c, font_patching_capaccents.py). build() makes the patched fonts without them,
fonts/*-lightcaps.otf; write_sheet() writes tex/capital_accents_test_sheet.tex.
"""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import font_patching

OUT = Path("tex/capital_accents_test_sheet.tex")
FILES = {"semibold": "LibertinusSerif-Semibold", "semibold_italic": "LibertinusSerif-SemiboldItalic"}


def _build(style):
    # the test fonts must not overwrite the patch's own provenance records
    font_patching.PROVENANCE_DIR = Path("/tmp") / f"lightcaps_provenance_{style}"
    font_patching.patch_font(style, output_path=Path(f"fonts/{FILES[style]}-lightcaps.otf"), capital_accents=False)


def build():
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(_build, FILES))


ROWS = [
    ("1. Capitals with one accent, each before its lowercase",
     ["Áá", "Àà", "Ââ", "Čč", "Ăă", "Ȃȃ", "Őő", "Ȁȁ", "Ảả", "Ññ", "Öö", "Żż"]),
    ("2. More letters; ascenders, which have the capital form",
     ["É", "Í", "Ń", "Ś", "Ź", "Ê", "Ŵ", "Ŝ", "Ě", "Ř", "Š", "Ž", "Ğ", "Ŭ", "ĺ", "ḱ", "ĥ", "ǩ"]),
    ("3. Two accents: the upper one rises until its gap is as before (at least 14, at most 30; semibold Ẳ and semibold italic Ố Ẳ touched)",
     ["Ấ", "Ầ", "Ẩ", "Ẫ", "Ắ", "Ằ", "Ẳ", "Ẵ", "Ế", "Ề", "Ể", "Ễ", "Ố", "Ồ", "Ổ", "Ỗ", "Ṥ", "Ṧ"]),
    ("3b. Vietnamese letters with a horn (the horn is not changed)",
     ["Ơ", "Ớ", "Ờ", "Ở", "Ỡ", "Ợ", "Ư", "Ứ", "Ừ", "Ử", "Ữ", "Ự", "ớ", "ờ", "ở", "ỡ", "ứ", "ử"]),
    ("4. Combining marks on capitals, and letters split by the features",
     ["Ɛ\u0301", "Ɔ\u0300", "Ɔ\u0302", "Ŋ\u030C", "Ɓ\u0301", "M\u0300", "Ḗ", "Ṍ", "Ǘ", "Ǚ", "Ṑ", "Ḯ"]),
]
TEXT = "École Ápres ÉTÉ ÀÇÃO Čeština ŠKODA Ősz ŐRSÉG Điện ĐIỆN BIÊN PHỦ ẤN ĐỘ"


def write_sheet():
    from .mark_weight_sheet import _sample
    blocks = []
    versions = (("", "regular", "semibold"), (r"\itshape", "italic", "semibold italic"))
    for title, items, size in [(t, _sample(i), 25) for t, i in ROWS] + [("5. Text", TEXT, 14)]:
        lines = [r"\begin{minipage}{\textwidth}", rf"\subsection*{{{title}}}", r"\begin{tabular}{@{}>{\footnotesize}p{3.2cm} l@{}}"]
        for shape, light, bold in versions:
            for label, font in ((f"{bold}, patch", r"\bfseries"), (f"{bold}, before", r"\Light"), (light, "")):
                lines.append(rf"{label} & {{{font}\fontsize{{{size}}}{{{size + 6}}}\selectfont{shape} {items}}} \\[{size // 3}pt]")
            lines.append(r"\addlinespace[4pt]")
        blocks.append("\n".join(lines + [r"\end{tabular}", r"\end{minipage}\par\bigskip"]))
    OUT.write_text(r"""\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\Light[Path=../fonts/, UprightFont=LibertinusSerif-Semibold-lightcaps.otf, ItalicFont=LibertinusSerif-SemiboldItalic-lightcaps.otf]{Light}
\begin{document}
\section*{Heavier capital accents in the semibold styles}
In the patch since 2026-12-28 (stage 3c). Grave, acute, circumflex, caron, the breves, double acute, double grave and hook of the capitals get as much more ink than the light style's as the same lowercase accents have: 1.07 (hook) to 1.30 (acute) in semibold, 1.07 to 1.20 in semibold italic; before, 0.95--1.00 and 1.00--1.07. In semibold italic they also get the design slant of 11.5 degrees (before, 8--9). Foot and middle stay. Tilde, macron, diaeresis and dot are bolder already and do not change.\par\medskip
""" + "\n".join(blocks) + "\n\\end{document}\n", encoding="utf-8")
    print(f"wrote {OUT}")
