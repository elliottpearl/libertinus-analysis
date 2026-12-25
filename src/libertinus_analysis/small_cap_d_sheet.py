"""
Test sheet (2026-12-25): the left serifs of semibold italic small-cap D. The designer drew them with straight edges
and corners, as in italic; every other small capital of the style with a stem has round, bracketed serifs. The patch
gives D, and the letters built on it, those of the style's own P (stage 2, round_d_serifs in font_patching_redraw.py).
"""

from pathlib import Path

from fontTools.ttLib import TTFont

from .bowl_outlines_sheet import _contours, _path
from .kerning_sheet import original, patched


def _row(letters, scale, step):
    out = [r"\begin{tikzpicture}"]
    for i, (contours, label) in enumerate(letters):
        out += [rf"\begin{{scope}}[shift={{({i * step}cm,0)}},x={scale}cm,y={scale}cm]", rf"\fill[even odd rule] {' '.join(_path(c) for c in contours)};",
                rf"\node[anchor=north west,font=\small] at (20,-20) {{{label}}};", r"\end{scope}"]
    return "\n".join([*out, r"\end{tikzpicture}\par"])


def write_sheet():
    released, font, italic = TTFont(original("semibold_italic")), TTFont(patched("semibold_italic")), TTFont(patched("italic"))
    old, get = (lambda n: _contours(released, n)), (lambda n: _contours(font, n + ".sc"))
    out = [r"\documentclass[10pt]{article}", r"\usepackage{fontspec}\usepackage{geometry}\usepackage{tikz}",
           r"\geometry{a4paper,landscape,left=0.9cm,right=0.9cm,top=0.8cm,bottom=0.6cm}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}\raggedright",
           r"\setmainfont[Path=../fonts/,BoldFont=LibertinusSerif-Semibold-patch.otf]{LibertinusSerif-Regular-patch.otf}",
           r"\newfontfamily\released[Path=../fonts/]{LibertinusSerif-SemiboldItalic.otf}", r"\newfontfamily\patched[Path=../fonts/]{LibertinusSerif-SemiboldItalic-patch.otf}",
           r"\begin{document}", r"\section*{Semibold italic, small capital D: the left serifs}",
           r"In the released font D is the only small capital of this style whose left serifs have straight edges and corners, and almost no curve where they join the stem; they are built like italic's. "
           r"The patch gives it P's serifs. The bowl, the counter and the straight part of the stem are unchanged. "
           r"The letters built on D follow: Ð, Đ, Ď, Ḑ, and Ḍ and the like, which are D with a mark.\par\medskip",
           _row([(old("d.sc"), "D released"), (get("d"), "D patched"), (get("p"), "P")], 0.0135, 8.8), r"\medskip",
           _row([(get("b"), "B"), (get("d"), "D"), *((get(n), n.upper()) for n in "efikl")], 0.0056, 3.45), r"\medskip",
           _row([(old("eth.sc"), "Ð released"), (get("eth"), "Ð patched"), (old("dcaron.sc"), "Ď released"), (get("dcaron"), "Ď patched"), (get("uni1E11"), "Ḑ patched")], 0.0056, 3.9),
           r"\newpage\section*{Text: released, and patched}", r"The released font also sets D too close to the next letter; the patch gives it more width.\par"]
    for size in (36, 20, 11):
        for face in ("released", "patched"):
            out.append(rf"{{\fontsize{{{size}}}{{{size * 1.15:.0f}}}\selectfont\{face}\scshape bed deed dried hidden Dedekind field ḍaḍ ðað\par}}")
        out.append(r"\medskip")
    out.append(r"\end{document}")
    Path("tex/small_cap_d_test_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
