"""
Test sheet (2026-12-25): the capitals A-Z of the patched fonts aligned in pairs at their anchors, above and below, one
page per style and class. It replaces the left panel of a figure of the main report (regular, original font, above only).
"""

from pathlib import Path
from string import ascii_uppercase as LETTERS

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from .flat_stacks_sheet import FILES, SWITCH
from .font_context import FONTS
from .font_patching_inherit import find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph
from .font_patching_markaxis import SHIFT_K, SHIFT_K_BELOW, SLOPE
from .kerning_sheet import patched

CLASSES = {"above": (0, 850), "below": (2, -110)}
SIZE, CELL_X, CELL_Y = 20, 28.4, 18.6  # pt


def positions(style, side):
    """{letter: (anchor X carried along the slant to the class's reference height, its distance from the middle of
    the letter's ink, de-slanted, K taken out; anchor Y)}"""
    index, reference = CLASSES[side]
    font, slope = TTFont(patched(style)), SLOPE[style]
    k = (SHIFT_K if side == "above" else SHIFT_K_BELOW)[style]
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    tables = list(find_mark_to_base_subtables(font, FONTS[f"{style}_patch"]["lookup_index"]))
    out = {}
    for letter in LETTERS:
        name = cmap[ord(letter)]
        found = [get_anchor_from_baserec(r, index) for r, _ in (get_base_record_for_glyph(t, name) for t in tables) if r is not None]
        x, y = next(xy for xy in found if xy)
        pen = BoundsPen(glyphs)
        glyphs[name].draw(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
        middle = (pen.bounds[0] + pen.bounds[2]) / 2
        out[letter] = (x + (reference - y) * slope, round(x + k - y * slope - middle), y)
    return out


def _page(style, side):
    places = positions(style, side)
    at = {c: p[0] * SIZE / 1000 for c, p in places.items()}
    title = f"{style.replace('_', ' ').capitalize()}, {side}"
    out = [r"\newpage", rf"\textbf{{\large {title}}}\hfill row gray, column black, aligned at the anchor\par\vspace{{2pt}}",
           rf"\begin{{picture}}({26 * CELL_X:.0f},{27 * CELL_Y + 6:.0f})"]
    out.append(rf"\fontsize{{{SIZE}}}{{{SIZE}}}\selectfont{SWITCH[style]}")
    for r, row in enumerate(LETTERS):
        y = (26 - r) * CELL_Y + 1
        line = []
        for c, column in enumerate(LETTERS):
            x = (c + 0.5) * CELL_X
            line.append(rf"\put({x - at[row]:.2f},{y:.2f}){{\g{{{row}}}}}\put({x - at[column]:.2f},{y:.2f}){{{column}}}")
        out.append("".join(line))
    out.append(r"\normalfont\footnotesize")
    for c, column in enumerate(LETTERS):
        out.append(rf"\put({(c + 0.5) * CELL_X:.2f},4){{\makebox(0,0)[b]{{${places[column][1]:+d}$}}}}")
    out.append(r"\end{picture}\par")
    return "\n".join(out)


def write_sheet():
    out = [r"\documentclass[10pt]{article}", r"\usepackage{fontspec}\usepackage{geometry}\usepackage{xcolor}",
           r"\geometry{a4paper,landscape,left=1.6cm,right=1.6cm,top=0.7cm,bottom=0.5cm}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{3pt}\setlength{\unitlength}{1pt}\pagestyle{empty}\raggedright",
           r"\setmainfont[" + ",".join(["Path=../fonts/", "Kerning=Off", "ItalicFont=LibertinusSerif-Italic-patch.otf", "BoldFont=LibertinusSerif-Semibold-patch.otf",
                                       "BoldItalicFont=LibertinusSerif-SemiboldItalic-patch.otf"]) + "]{LibertinusSerif-Regular-patch.otf}",
           r"\newcommand{\g}[1]{\textcolor{black!30}{#1}}", r"\begin{document}",
           r"\section*{A–Z aligned at their anchors}",
           r"Each cell sets two capitals of the patched font on top of each other, the row's letter in gray and the column's in black, so that their above anchors (or below anchors) coincide sideways. "
           r"A mark would stand on the common line through both, so an anchor too far left or right pushes its letter to one side of all the others: a black column, and a gray row, that look off centre. "
           r"The letters stay on the baseline; where an anchor stands at another height than the others (J and Q below), it is carried there along the slant.\par",
           r"The numbers under the columns are the distance of the anchor from the middle of the letter's ink, in units (1000 to the em; at the size shown, 10 units are 0.07 mm), measured across the slant; plus is right. "
           r"In semibold italic the shift K common to all the anchors is taken out. "
           r"A large number is not an error in itself: in letters such as F, J, L and P the middle of the ink is not where a mark belongs.\par"]
    for side in CLASSES:
        rows = {s: positions(s, side) for s in FILES}
        out += [rf"\medskip\textbf{{{side.capitalize()}}}\par{{\footnotesize\setlength{{\tabcolsep}}{{3.2pt}}\begin{{tabular}}{{l*{{26}}{{r}}}}", " & " + " & ".join(LETTERS) + r"\\\hline\rule{0pt}{2.4ex}"]
        for s, p in rows.items():
            out.append(f"{s.replace('_', ' ')} & " + " & ".join(f"${p[c][1]:+d}$" for c in LETTERS) + r"\\")
        out.append(r"\end{tabular}}\par")
    out += [_page(style, side) for style in FILES for side in CLASSES]
    out.append(r"\end{document}")
    Path("tex/anchor_grid_test_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
