"""
Test sheet for stages 7d, 7e and 9c (font_patching_corneranchors.py,
font_patching_aboveright.py, font_patching_overhang.py): the comma above right
U+0315 on the consonants, the left angle above U+031A on the stops, the dot
above right U+0358 on O o, and the space added before the next character;
patched against original fonts and Gentium Plus, in the four styles.

Writes tex/above_right_test_sheet.tex (no fonts). Run after run_patch_font.py.
"""

from pathlib import Path

from .font_patching_aboveright import CAPITALS, CONSONANTS, DOT_LETTERS, MIN_GAP
from .font_patching_corneranchors import FLOOR_DISTANCE, MIN_DISTANCE, STOPS
from .font_patching_overhang import MIN_CLEAR

OUT = Path("tex/above_right_test_sheet.tex")
STYLES = [("regular", ""), ("italic", r"\itshape"), ("semibold", r"\bfseries"), ("semibold italic", r"\bfseries\itshape")]
FONTS = [("patched", "", r"\Large"), ("original", r"\FOrig", r"\Large"), ("Gentium Plus", r"\FGentium", r"\large")]
NEXT = [")", "]", "k", "l", "t", "ʔ", "ʰ", "a"]


def row(letters, mark):
    return r"\hspace{0.6em} ".join(f'{c}\\char"{mark:04X}' for c in letters)


def follow(letters, mark):
    return r"\hspace{0.9em} ".join(" ".join(f'{c}\\char"{mark:04X}{n}' for n in NEXT) for c in letters)


def block(text, size=None):
    lines = []
    for name, switch in STYLES:
        lines += [rf"\textbf{{{name}}}\par", r"\begin{tabular}{@{}>{\footnotesize}p{2.2cm} l@{}}"]
        lines += [rf"{label} & {{{font}{size or big}{switch} {text}}} \\[4pt]" for label, font, big in FONTS]
        lines += [r"\end{tabular}\par\medskip"]
    return "\n".join(lines)


def write_above_right_sheet():
    dots = [c for plain in ("o", "O") for c in plain + DOT_LETTERS[plain]] + ['o\\char"030D']
    OUT.write_text(rf"""\documentclass[10pt]{{article}}
\usepackage{{fontspec}}\usepackage{{geometry}}\usepackage{{array}}
\geometry{{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}}
\setlength{{\parindent}}{{0pt}}\setlength{{\parskip}}{{4pt}}
\setmainfont{{LibertinusSerif-Regular-patch.otf}}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\FOrig[Path=../fonts/, UprightFont=LibertinusSerif-Regular.otf, BoldFont=LibertinusSerif-Semibold.otf, ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]{{Libertinus original}}
\newfontfamily\FGentium[Path=../fonts/, UprightFont=GentiumPlus-Regular.ttf, BoldFont=GentiumPlus-Bold.ttf, ItalicFont=GentiumPlus-Italic.ttf, BoldItalicFont=GentiumPlus-BoldItalic.ttf]{{Gentium Plus}}
\begin{{document}}
\section*{{Comma above right U+0315, left angle above U+031A, dot above right U+0358}}

In the patch (2026-12-24). \textbf{{U+0315}}: where it is drawn, moved right only where its ink would be less than {MIN_GAP} units from the letter's.
\textbf{{U+031A}}: its foot on the x-height, {MIN_DISTANCE} units from the letter, down to {FLOOR_DISTANCE} where it would run into a following bracket.
\textbf{{Both}}: space is added after the letter where the mark would be less than {MIN_CLEAR} units from the next character.
\textbf{{U+0358}}: at one place on O and o, with every tone mark. Gentium Plus always adds width for these marks.

\subsection*{{U+0315 on the consonants}}
{block(row(CONSONANTS, 0x0315))}
\subsection*{{U+0315 on the capitals}}
{block(row(CAPITALS, 0x0315))}
\subsection*{{U+0315 before another character}}
{block(follow("tlčTK", 0x0315))}
\newpage
\subsection*{{U+031A on the stops}}
{block(row([chr(c) for c in STOPS], 0x031A))}
\subsection*{{U+031A before another character}}
{block(follow("ptkd", 0x031A))}
\newpage
\subsection*{{U+0358 on O and o}}
{block(row(dots, 0x0358))}
\end{{document}}
""", encoding="utf-8")
    print(f"wrote {OUT}")
