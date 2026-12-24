"""
Review sheet for the semibold marks of stage 3b (decided 2026-12-24: commas 1.21,
left angle 1.12) (font_patching_semibold_marks.py):
the combining commas and the left angle above, now and at each draft weight,
beside the light style and Gentium Plus Bold. build() makes the draft fonts,
fonts/*-markdraft{112,121}.otf, with the whole patch; write_sheet() writes
tex/semibold_marks_test_sheet.tex from them.
"""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import font_patching

OUT = Path("tex/semibold_marks_test_sheet.tex")
WEIGHTS = (112, 121)
FILES = {"semibold": "LibertinusSerif-Semibold", "semibold_italic": "LibertinusSerif-SemiboldItalic"}
ROWS = [
    ("comma above U+0313, right U+0315", ["p\u0313", "t\u0313", "k\u0313", "č\u0313", "m\u0313", "w\u0313", "p\u0315", "t\u0315", "k\u0315", "č\u0315", "ƛ\u0315", "l\u0315", "T\u0315", "K\u0315"]),
    ("turned and reversed comma, comma below", ["g\u0312", "o\u0312", "a\u0314", "o\u0314", "ρ\u0314", "d\u0326", "l\u0326", "p\u0326", "m\u0326"]),
    ("left angle above U+031A", ["p\u031a", "t\u031a", "k\u031a", "b\u031a", "d\u031a", "ɡ\u031a", "ʔ\u031a", "ɗ\u031a", "[at\u031a]", "(ak\u031a)", "ak\u031aka"]),
    ("in a line with other marks", ["ṕ", "k\u0313", "ñ", "o\u0315n", "ȧ", "p\u031a", "ḗ", "t\u0315", "s, t; ’n’"]),
]


def _build(job):
    style, weight = job
    # the drafts must not overwrite the patch's own provenance records
    font_patching.PROVENANCE_DIR = Path("/tmp") / f"markdraft_provenance_{style}_{weight}"
    font_patching.patch_font(style, output_path=Path(f"fonts/{FILES[style]}-markdraft{weight}.otf"), mark_weight=weight / 100)


def build():
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(_build, [(s, w) for s in FILES for w in WEIGHTS]))


def _sample(items):
    return r"\hspace{0.7em} ".join("".join(c if ord(c) < 0x300 or ord(c) > 0x36F else f'\\char"{ord(c):04X} ' for c in x) for x in items)


def write_sheet():
    fonts, blocks = [], []
    for w, name in zip(WEIGHTS, ("DraftA", "DraftB")):
        fonts.append(rf"\newfontfamily\{name}[Path=../fonts/, UprightFont=LibertinusSerif-Semibold-markdraft{w}.otf, ItalicFont=LibertinusSerif-SemiboldItalic-markdraft{w}.otf]{{Draft {w}}}")
    for title, items in ROWS:
        text = _sample(items)
        blocks.append(rf"\subsection*{{{title}}}")
        for shape in ("", r"\itshape"):
            light = "italic" if shape else "regular"
            blocks.append(r"\begin{tabular}{@{}>{\footnotesize}p{3.4cm} l@{}}")
            for label, font in ((light, ""), ("in the patch", r"\bfseries"), ("draft, 1.12", r"\DraftA"), ("draft, 1.21", r"\DraftB"), ("Gentium Plus Bold", r"\FGentium\bfseries")):
                blocks.append(rf"{label} & {{{font}\LARGE{shape} {text}}} \\[5pt]")
            blocks.append(r"\end{tabular}\par\medskip")
    OUT.write_text(r"""\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{array}
\geometry{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\FGentium[Path=../fonts/, UprightFont=GentiumPlus-Regular.ttf, BoldFont=GentiumPlus-Bold.ttf, ItalicFont=GentiumPlus-Italic.ttf, BoldItalicFont=GentiumPlus-BoldItalic.ttf]{Gentium Plus}
""" + "\n".join(fonts) + r"""
\begin{document}
\section*{Semibold commas and left angle above: drafts}
In the patch since 2026-12-24: the commas at 1.21, the left angle at 1.12. \textbf{Commas} (U+0312--U+0315, U+0326): the style's own outline, pushed outward until it has 1.12 or 1.21 times the ink of the light style's; the designer's has 0.98--1.05 (comma below U+0326: 0.91 in semibold, 1.11 in semibold italic).
1.12 is how much bolder the designer made the other above marks; 1.21 is how much more ink the designer's semibold punctuation comma has than regular's.
\textbf{Left angle} (U+031A): the light style's outline with strokes 1.12 or 1.21 times as thick, in place of the wider semibold drawing.
Both draft weights are placed by the patch's own rules.
""" + "\n".join(blocks) + "\n\\end{document}\n", encoding="utf-8")
    print(f"wrote {OUT}")
