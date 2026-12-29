"""
Sheet for the last four drawings of "Weight of the semibold marks" (approved 2026-12-28; stage 3b): the hooks U+0321
U+0322, the voicing sign ˬ and the long solidus U+0338 of the semibold styles, patch and before, and the dot below of
the italics, left as it is.

build() writes fonts/*-smallmarks.otf, the patched fonts with the designer's outlines of those glyphs (unhinted,
seconds); write_sheet() writes tex/small_marks_test_sheet.tex.
"""

from pathlib import Path

from fontTools.ttLib import TTFont

from .font_naming import save_renamed
from .font_patching_addmarks import _contours, _set_outline
from .font_patching_semibold_marks import HOOKS, LIGHT, LONG_SOLIDUS, VOICING, _outline, _replace_contour
from .font_source import open_original
from .mark_weight_sheet import _sample

OUT = Path("tex/small_marks_test_sheet.tex")
FILES = {"semibold": "LibertinusSerif-Semibold", "semibold_italic": "LibertinusSerif-SemiboldItalic"}


def build():
    for style in LIGHT:
        font, original = TTFont(f"fonts/{FILES[style]}-patch.otf"), open_original(style)
        cmap = font.getBestCmap()
        for cp in (*HOOKS, LONG_SOLIDUS):
            _set_outline(font, cmap[cp], _outline(original, cp), 0, 0)
        _replace_contour(font, cmap[VOICING], _contours(_outline(font, VOICING))[0], _outline(original, VOICING))
        save_renamed(font, Path(f"fonts/{FILES[style]}-smallmarks.otf"))


SECTIONS = [
    ("1. Hooks below U+0321 (palatalized) and U+0322 (retroflex). Made bolder",
     "Before: the stroke of the light styles (37). Patch: 1.12 times the ink, a stroke of 41, as in the hook of the semibold ɖ (0256). LangSci uses U+0322 20 times, U+0321 once.",
     ["u\u0322", "a\u0322", "i\u0322", "t\u0322", "t\u0321", "ɖ", "ʈ", "ʂ", "ɳ"], True),
    ("2. Voicing sign ˬ U+02EC (a spacing letter). Made bolder",
     "Before: as light as in the light styles, beside ˇ and the voicing mark U+032C, which are bolder. Patch: the caron's ratio, 1.16.",
     ["ˬ", "aˬa", "ˇ", "s\u032C", "n\u032C"], True),
    ("3. Long solidus overlay U+0338. Drawing replaced",
     "Before: a solidus of the size of the short one, U+0337, which is made for x-height letters (shown on o). Patch: the light style's long one. Nobody in LangSci's books uses it, and ≠ ∉ are letters of their own.",
     ["O\u0338", "o\u0337", "≠", "∉"], True),
    ("4. Dot below U+0323 in the italics. Left as it is",
     "It leans a little (98 wide, 96 high) where the dot above is round (96), and it is the dot the designer drew in ạ ọ ṇ, so the combining and the precomposed dot agree. The difference is 2 units.",
     ["ɔ\u0323", "ạ", "ɛ\u0323", "ẹ", "ȧ", "ɔ\u0307"], False),
]


def _head(text):
    """The column's label: the marks by code point, a letter alone by its own."""
    marks = [c for c in text if 0x300 <= ord(c) <= 0x36F]
    label = f"{text[0]} + {ord(marks[0]):04X}" if marks else text if len(text) > 1 else f"{ord(text):04X}"
    return rf"\scriptsize {label}"


def write_sheet():
    blocks = []
    for title, note, items, changed in SECTIONS:
        columns = "l" * len(items)
        heads = " & ".join(_head(x) for x in items)
        lines = [r"\begin{minipage}{\textwidth}", rf"\subsection*{{{title}}}", note + r"\par\medskip", r"\begin{tabular}{@{}>{\footnotesize}p{3.4cm} " + columns + r"@{}}", rf" & {heads} \\[4pt]"]
        for shape, light, bold in (("", "regular", "semibold"), (r"\itshape", "italic", "semibold italic")):
            if not changed and not shape:
                continue
            rows = [(f"{bold}, patch", r"\bfseries"), (f"{bold}, before", r"\Before"), (light, "")] if changed else [(light, ""), (bold, r"\bfseries")]
            for label, font in rows:
                cells = " & ".join(rf"{{{font}\fontsize{{32}}{{38}}\selectfont{shape} {_sample([x])}}}" for x in items)
                lines.append(rf"{label} & {cells} \\[8pt]")
            lines.append(r"\addlinespace[5pt]")
        blocks.append("\n".join(lines + [r"\end{tabular}", r"\end{minipage}\par\bigskip"]))
    OUT.write_text(r"""\documentclass[10pt]{article}
\usepackage{fontspec}\usepackage{geometry}\usepackage{array}\usepackage{booktabs}
\geometry{a4paper,left=1.5cm,right=1.5cm,top=1cm,bottom=1.2cm}
\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}
\setmainfont{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, ItalicFont=LibertinusSerif-Italic-patch.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf]
\newfontfamily\Before[Path=../fonts/, UprightFont=LibertinusSerif-Semibold-smallmarks.otf, ItalicFont=LibertinusSerif-SemiboldItalic-smallmarks.otf]{Before}
\begin{document}
\section*{Weight of the semibold marks: the last four drawings}
Approved 2026-12-28 and in the patch. Each column is labelled with what is typed.\par\medskip
""" + "\n".join(blocks) + "\n\\end{document}\n", encoding="utf-8")
    print(f"wrote {OUT}")
