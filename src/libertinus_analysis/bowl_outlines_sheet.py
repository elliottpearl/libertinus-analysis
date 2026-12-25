"""
Outline sheet (2026-12-25): the top edge of P and R beside D's: the designer's, with a point over the stem from
which the edge rises to the bowl, and one curve from the serif to the bowl. A proposal: not in the patch.
"""

from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

from .font_patching_redraw import _split_contours
from .kerning_sheet import patched

def _contours(font, name):
    glyphs = font.getGlyphSet()
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    return _split_contours(pen.value)


def _path(contour, dx=0, dy=0):
    out = []
    for op, points in contour:
        p = [f"({x + dx:.0f},{y + dy:.0f})" for x, y in points]
        out.append({"moveTo": lambda: p[0], "lineTo": lambda: f"-- {p[0]}", "closePath": lambda: "-- cycle",
                    "curveTo": lambda: f".. controls {p[0]} and {p[1]} .. {p[2]}"}[op]())
    return " ".join(out)


def _one_curve(contours):
    """The outer contour without the point over the stem: one curve from the bowl's top to the serif."""
    outer = contours[0]
    top = max(y for _, p in outer for _, y in p)
    k = next(i for i in range(1, len(outer) - 1) if outer[i][0] == outer[i + 1][0] == "curveTo" and outer[i - 1][1][-1][1] == top
             and top - 12 < outer[i][1][-1][1] < top and outer[i + 1][1][-1][1] > outer[i][1][-1][1])
    (hx, hy), (ex, ey) = outer[k - 1][1][-1], outer[k + 1][1][-1]
    curve = ("curveTo", ((round(hx - 0.33 * (hx - ex)), hy), (round(ex + 0.25 * (hx - ex)), ey + 1), (ex, ey)))
    return [[*outer[:k], curve, *outer[k + 2:]], *contours[1:]]


def _letter(contours, scale, left, label):
    path = " ".join(_path(c) for c in contours)
    return "\n".join([rf"\begin{{scope}}[shift={{({left}cm,0)}},x={scale}cm,y={scale}cm]", rf"\fill[even odd rule] {path};",
                      rf"\node[anchor=north west,font=\small,align=left] at (0,-15) {{{label}}};", r"\end{scope}"])


def _strip(contours, proposal, low, left, title):
    """The top of a letter, enlarged: 45 units high, on a grid of 10."""
    width, height, scale = 420, 45, 0.062
    out = [rf"\textbf{{{title}}}\par", rf"\begin{{tikzpicture}}[x={scale}cm,y={scale}cm]",
           rf"\clip ({left - 14},{low - 7}) rectangle ({left + width},{low + height});"]
    for a in range(low, low + height + 1, 10):
        out.append(rf"\draw[black!25,very thin] ({left},{a}) -- ({left + width},{a});\node[font=\tiny,anchor=east] at ({left},{a}) {{{a}}};")
    for a in range(left - left % 10 + 10, left + width, 10):
        out.append(rf"\draw[black!{25 if a % 50 else 45},very thin] ({a},{low}) -- ({a},{low + height});")
        if a % 50 == 0:
            out.append(rf"\node[font=\tiny,anchor=north] at ({a},{low}) {{{a}}};")
    out.append(rf"\clip ({left},{low}) rectangle ({left + width},{low + height});")
    path = " ".join(_path(c) for c in contours)
    out += [rf"\fill[black,opacity=0.15,even odd rule] {path};", rf"\draw[thick] {path};"]
    if proposal:
        out.append(rf"\draw[red,thick] {_path(proposal[0])};")
    last = None
    for op, points in contours[0]:
        if op == "curveTo":
            for a, b in ((last, points[0]), (points[1], points[2])):
                out.append(rf"\draw[blue!75!black,thin] ({a[0]},{a[1]}) -- ({b[0]},{b[1]});")
            out += [rf"\draw[blue!75!black,fill=white] ({x},{y}) circle[radius=1.1];" for x, y in points[:2]]
        if points:
            last = points[-1]
            out.append(rf"\fill[blue!75!black] ({last[0] - 1.4},{last[1] - 1.4}) rectangle ({last[0] + 1.4},{last[1] + 1.4});")
    return "\n".join([*out, r"\end{tikzpicture}\par\medskip"])


def write_sheet():
    fonts = {s: TTFont(patched(s)) for s in ("regular", "semibold", "semibold_italic")}
    out = [r"\documentclass[10pt]{article}", r"\usepackage{fontspec}\usepackage{geometry}\usepackage{tikz}",
           r"\geometry{a4paper,landscape,left=0.9cm,right=0.9cm,top=0.8cm,bottom=0.6cm}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}\raggedright",
           r"\setmainfont[Path=../fonts/,BoldFont=LibertinusSerif-Semibold-patch.otf]{LibertinusSerif-Regular-patch.otf}", r"\begin{document}",
           r"\section*{The top edge of P and R, beside D}",
           r"D too has a point over the stem, but there the edge dips only 2 units and rises 2 again, so it looks level. In P and R it rises 7 units from that point to the bowl. Proposal: leave that point out and draw one curve from the serif to the bowl, as the semibold capitals already have. "
           r"The bowl stays as it is. Not in the patch; the following pages show the edges enlarged.\par\medskip"]
    for style in ("semibold", "semibold_italic"):
        c = {n: _contours(fonts[style], n + ".sc") for n in "dpr"}
        row = [(c["d"], "D"), (c["p"], "P now"), (_one_curve(c["p"]), "P proposed"), (c["r"], "R now"), (_one_curve(c["r"]), "R proposed")]
        out += [rf"{style.replace('_', ' ').capitalize()}, small capitals\par\begin{{tikzpicture}}"]
        out += [_letter(k, 0.0094, i * 5.4, label) for i, (k, label) in enumerate(row)]
        out.append(r"\end{tikzpicture}\par\bigskip")
    legend = r"Black: the letter now, with its control points (squares on the curve, circles are handles). Red: the proposal. Grid: 10 units.\par\medskip"
    pages = [("semibold", "small capitals", ("d.sc", "p.sc", "r.sc"), 430, legend),
             ("semibold_italic", "small capitals", ("d.sc", "p.sc", "r.sc"), 430, legend),
             ("regular", "capitals", ("D", "P", "R"), 610, "Regular's capitals have the same dip, 7 units, but on a larger letter. The same curve would remove it. " + legend),
             ("semibold", "capitals", ("D", "P", "R"), 610, "The semibold capitals P and R already have one curve; no change is proposed. " + legend)]
    for style, kind, names, low, text in pages:
        out += [r"\newpage", rf"\section*{{{style.replace('_', ' ').capitalize()}, {kind}}}", text]
        for name in names:
            contours = _contours(fonts[style], name)
            changes = name[0] in "prPR" and (style, kind) != ("semibold", "capitals")
            left = round(min(x for _, p in contours[0] for x, y in p if y > low), -1) - 10
            out.append(_strip(contours, _one_curve(contours) if changes else None, low, left, name[0].upper()))
    out.append(r"\end{document}")
    Path("tex/bowl_outlines_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
