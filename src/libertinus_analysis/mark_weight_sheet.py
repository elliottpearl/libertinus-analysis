"""
Review sheet for the marks of the semibold styles that were as light as the light style's: the tie bar
and other double marks, the caron and circumflex below, below marks whose twin above is bolder, single
cases; and the precomposed letters that are models or needed redrawing. Approved and in the patch since
2026-12-28 (stage 3b, font_patching_semibold_marks.py). build() makes the patched fonts without the
change, fonts/*-lightmarks.otf; write_sheet() writes tex/mark_weight_test_sheet.tex.
"""

import re
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import font_patching

OUT = Path("tex/mark_weight_test_sheet.tex")
FILES = {"semibold": "LibertinusSerif-Semibold", "semibold_italic": "LibertinusSerif-SemiboldItalic"}


def _build(style):
    # the test fonts must not overwrite the patch's own provenance records
    font_patching.PROVENANCE_DIR = Path("/tmp") / f"lightmarks_provenance_{style}"
    font_patching.patch_font(style, output_path=Path(f"fonts/{FILES[style]}-lightmarks.otf"), twin_weights=False)


def build():
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(_build, FILES))


PROPOSED = [
    ("1. Tie bar U+0361, and the other double marks",
     "Copies of the light style's (stage 3), made bolder. Ink as the single inverted breve, breve and tilde: 1.18--1.20 in semibold, 1.09--1.25 in semibold italic.",
     ["t͡ʃ", "d͡ʒ", "t͡s", "k͡p", "ɡ͡b", "ŋ͡m", "ȏ", "t͜s", "o͝o", "n͠ɡ"]),
    ("2. Caron and circumflex below, U+032C U+032D",
     "Semibold only: the style's own caron and circumflex. Semibold italic has them already. Model: the precomposed ṱ ḓ ḽ ṋ, last.",
     ["s̬", "t̬", "k̬", "n̬", "k̭", "s̭", "p̭", "ɔ̭", "ṱ", "ḓ", "ḽ", "ṋ"]),
    ("3. Below marks whose twin above is bolder",
     "Half rings, x, arrowheads, left angle, grave and acute below: ink of the twin above (the twins on o at the end).",
     ["ɔ̹", "ɔ̜", "e̽", "n͓", "s͔", "s͕", "t͉", "a̖", "a̗", "o͗", "o͑", "o̽", "ò", "ó"]),
    ("4. Single cases",
     "Tilde overlay U+0334: the style's own tilde (model: ɫ). Inverted bridge U+033A: the style's own bridge turned over. Double line above U+030E: semibold's, slanted, in semibold italic.",
     ["n̴", "m̴", "z̴", "ɫ", "t̺", "t̪", "s̺", "a̎", "o̎"]),
    ("5. Tilde above and below, semibold italic only",
     "The precomposed ẽ ã õ ñ have a taller tilde (114, the combining one 102), so ɛ̃ does not match ẽ. The combining tildes take it.",
     ["ɛ̃", "ẽ", "ɔ̃", "õ", "ɑ̃", "ã", "ŋ̃", "ñ", "ə̃", "a̰", "ḛ", "ɔ̰"]),
]

PRECOMPOSED = [
    ("6. Commas below",
     "The comma of these letters had 0.91 of regular's ink (semibold italic 1.11 of italic's), the turned comma of ģ 0.99 (1.05). They have 1.21 now, as U+0326 in the composed d̦ m̦ p̦.",
     ["Ș", "ș", "Ț", "ț", "Ģ", "ģ", "Ķ", "ķ", "Ļ", "ļ", "Ņ", "ņ", "Ŗ", "ŗ", "Ḑ", "ḑ", "d̦", "m̦", "p̦"]),
    ("7. Accents of the capitals (see tex/capital\\_accents\\_test\\_sheet.pdf)",
     "Grave, acute, circumflex, caron, breves, double acute, double grave and hook had 0.95--1.00 of the light style's ink in semibold and 1.00--1.07 in semibold italic; since 2026-12-28 (stage 3c) they are as heavy as the lowercase accents. In Gentium Plus, Noto Serif, STIX Two, Brill and Junicode the bold makes both cases about equally heavier.",
     ["Áá", "Èè", "Ââ", "Čč", "Ăă", "Ȃȃ", "Őő", "Ȁȁ", "Ảả", "Ññ", "Āā", "Öö", "Żż"]),
    ("8. Ũ in semibold italic; the horns",
     "Ũ had the lower tilde (102); it has that of Õ Ñ Ĩ ũ (114) now. The horns are fine as they are (Elliott, 2026-12-28).",
     ["Ũ", "ũ", "Õ", "Ñ", "Ĩ", "Ơ", "ơ", "Ư", "ư"]),
]


def _sample(items):
    return r"\hspace{0.6em} ".join(
        "".join(c if not 0x300 <= ord(c) <= 0x36F else f'\\char"{ord(c):04X} ' for c in x) for x in items)


ONLY = {"2": "semibold", "5": "semibold italic"}   # sections where the other style does not change


def _block(title, note, items, changed):
    note = re.sub(r'(\\char"[0-9A-F]{4}) {2,}', r"\1\\ ", _sample([note]))
    lines = [r"\begin{minipage}{\textwidth}", rf"\subsection*{{{title}}}", note + r"\par\medskip",
             r"\begin{tabular}{@{}>{\footnotesize}p{3.2cm} l@{}}"]
    for shape, light, bold in (("", "regular", "semibold"), (r"\itshape", "italic", "semibold italic")):
        if ONLY.get(title[0], bold) != bold:
            continue
        rows = [(f"{bold}, patch", r"\bfseries")]
        rows += ([(f"{bold}, before", r"\Light")] if changed else []) + [(light, "")]
        for label, font in rows:
            lines.append(rf"{label} & {{{font}\fontsize{{25}}{{30}}\selectfont{shape} {_sample(items)}}} \\[6pt]")
        lines.append(r"\addlinespace[4pt]")
    return "\n".join(lines + [r"\end{tabular}", r"\end{minipage}\par\bigskip"])


def write_sheet():
    blocks = [_block(*b, True) for b in PROPOSED] + [r"\clearpage\section*{Precomposed letters}"]
    blocks += [_block(*b, b[0][0] in "68") for b in PRECOMPOSED]
    OUT.write_text(r"""\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{booktabs}
\geometry{a4paper,landscape,left=1cm,right=1cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\Light[Path=../fonts/, UprightFont=LibertinusSerif-Semibold-lightmarks.otf, ItalicFont=LibertinusSerif-SemiboldItalic-lightmarks.otf]{Light}
\begin{document}
\section*{Weight of the semibold marks}
In the patch since 2026-12-28 (stage 3b). A mark that is also an accent, or has a twin on the other side of the letter, is as much bolder as that accent or twin. Marks left as light as in the light style: tacks, plus, minus, bridges, square, seagull, vertical line below, low lines and stroke overlays (ɨ's bar is 40 in regular, 39 in semibold).\par\medskip
""" + "\n".join(blocks) + "\n\\end{document}\n", encoding="utf-8")
    print(f"wrote {OUT}")
