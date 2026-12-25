"""
Test sheet (2026-12-25): the small capitals of semibold italic that stage 2 of the patch brings to the slant of the
others (slant.py), released and patched; and how capital Ŋ is built in the italic styles.
"""

from pathlib import Path

from fontTools.ttLib import TTFont

from .bowl_outlines_sheet import _contours, _path
from .flat_stacks_sheet import FILES
from .kerning_sheet import original, patched
from .slant import CAPITAL, MAIN, NORM, SMALL, normalize_slant, tan

# Points at half height on the stem edges that the red lines follow; else the letter's left edge
EDGES = {("semibold_italic", "eng.sc"): (None, 590), ("semibold_italic", "Eng"): (None, 739), ("italic", "Eng"): (None, 645)}


def _left_edge(contours, y):
    """The leftmost crossing of the outline at height y, on the straight edges and the chords of the curves."""
    found = []
    for contour in contours:
        last = None
        for op, points in contour:
            if not points:
                continue
            steps = [points[-1]]
            if op == "curveTo":
                a, b, c = points
                steps = [tuple((1 - t) ** 3 * last[k] + 3 * (1 - t) ** 2 * t * a[k] + 3 * (1 - t) * t * t * b[k] + t ** 3 * c[k] for k in (0, 1))
                         for t in (i / 12 for i in range(1, 13))]
            for p in steps:
                if last and op != "moveTo" and (last[1] <= y) != (p[1] <= y):
                    found.append(last[0] + (y - last[1]) * (p[0] - last[0]) / (p[1] - last[1]))
                last = p
    return min(found)


def _row(font, style, names, height, scale, step, line=True):
    out = [r"\begin{tikzpicture}", rf"\path (0,{-0.1}) rectangle ({step * len(names)},{height * scale + 0.3});"]
    slope = tan(NORM[style, height])
    for i, name in enumerate(names):
        contours = _contours(font, name)
        out += [rf"\begin{{scope}}[shift={{({i * step}cm,0)}},x={scale}cm,y={scale}cm]", rf"\fill[even odd rule] {' '.join(_path(c) for c in contours)};"]
        for x in EDGES.get((style, name), (None,)) if line else ():
            x = _left_edge(contours, height / 2) if x is None else x
            low, high = -0.62 * height, 0.62 * height
            out.append(rf"\draw[red,line width=0.5pt] ({x + low * slope:.1f},{height / 2 + low:.1f}) -- ({x + high * slope:.1f},{height / 2 + high:.1f});")
        out.append(r"\end{scope}")
    return "\n".join([*out, r"\end{tikzpicture}\par"])


def _text(words, sizes, faces, small=True):
    out, caps = [], r"\scshape" if small else ""
    for size in sizes:
        for face in faces:
            out.append(rf"{{\fontsize{{{size}}}{{{size * 1.12:.0f}}}\selectfont\{face}{caps} {words}\par}}")
        out.append(r"\smallskip")
    return out


def _bounds(contours, low=-999, high=999):
    points = [p for c in contours for _, ps in c for p in ps if low <= p[1] <= high]
    return min(x for x, _ in points), min(y for _, y in points), max(x for x, _ in points)


def _overlay(font, style, scale, step):
    """Ŋ in gray under the outlines of the style's I (blue, on the left stem) and J (red, on the tail); then I, J, ŋ."""
    eng, i, j = _contours(font, "Eng"), _contours(font, "I"), _contours(font, "J")
    dx = _left_edge(eng, 300) - _left_edge(i, 300)
    a, b = _bounds(eng, -300, -20), _bounds(j, -300, -20)
    out = [r"\begin{tikzpicture}", rf"\begin{{scope}}[x={scale}cm,y={scale}cm]", rf"\fill[black!30,even odd rule] {' '.join(_path(c) for c in eng)};",
           rf"\draw[blue,shift={{({dx:.0f},0)}}] {' '.join(_path(c) for c in i)};",
           rf"\draw[red,shift={{({a[0] - b[0]:.0f},{a[1] - b[1]:.0f})}}] {' '.join(_path(c) for c in j)};", r"\end{scope}"]
    for k, name in enumerate(("I", "J", "eng")):
        out.append(rf"\fill[shift={{({step * (k + 1)}cm,0)}},x={scale}cm,y={scale}cm,even odd rule] {' '.join(_path(c) for c in _contours(font, name))};")
    return "\n".join([*out, r"\end{tikzpicture}\par"])


def _forms(fonts, name, scale, step):
    out = [r"\begin{tikzpicture}"]
    for i, font in enumerate(fonts.values()):
        out.append(rf"\fill[shift={{({step * i}cm,0)}},x={scale}cm,y={scale}cm,even odd rule] {' '.join(_path(c) for c in _contours(font, name))};")
    return "\n".join([*out, r"\end{tikzpicture}\par"])


def write_sheet():
    si, it = "semibold_italic", "italic"
    released, now = TTFont(original(si)), {s: TTFont(patched(s)) for s in FILES}
    upright = TTFont(patched(si))
    normalize_slant(upright, si, ("Eng",))
    out = [r"\documentclass[10pt]{article}", r"\usepackage{fontspec}\usepackage{geometry}\usepackage{tikz}",
           r"\geometry{a4paper,landscape,left=0.9cm,right=0.9cm,top=0.8cm,bottom=0.6cm}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{3pt}\pagestyle{empty}\raggedright",
           r"\setmainfont[Path=../fonts/,BoldFont=LibertinusSerif-Semibold-patch.otf]{LibertinusSerif-Regular-patch.otf}",
           r"\newfontfamily\released[Path=../fonts/]{LibertinusSerif-SemiboldItalic.otf}", r"\newfontfamily\patched[Path=../fonts/]{LibertinusSerif-SemiboldItalic-patch.otf}",
           r"\begin{document}", r"\section*{Semibold italic small capitals: H I K U Þ Ŋ at the slant of the others}",
           r"In the released font these lean 10.2°, the other small capitals of the style 12° (in Ŋ the left stem leans 10.2°, the right 11.6°). In the patch all lean 12°. The letters are sheared about half their height: the top moves 7 to the right, the foot 7 to the left; "
           r"widths and stem widths stay. Accents move with the letter. The red lines lean 12° and touch the left edge of the stem at half height.\par\medskip",
           r"Released\par", _row(released, si, MAIN, SMALL, 0.0068, 4.5), r"Patched\par", _row(now[si], si, MAIN, SMALL, 0.0068, 4.5),
           r"Letters whose slant did not change, for comparison\par", _row(now[si], si, ("d.sc", "e.sc", "l.sc", "n.sc", "p.sc", "r.sc"), SMALL, 0.0068, 4.5),
           r"\newpage\section*{Text: released, and patched}", *_text("Hidden link, unique thing: hiking in Þing", (34, 18, 11), ("released", "patched")),
           *_text("1sg.incl.ind pl.hum.unk íì úü ïķųį ư", (34, 18, 11), ("released", "patched")), *_text("bird prerib uŋi iŋu", (34, 18), ("released", "patched")),
           r"\newpage\section*{Capital Ŋ: how it is built}",
           r"Regular, italic, semibold, semibold italic: the form used by default, and the alternative (N with a tail: Sami, and the features salt and cv). The patch has not changed any of these outlines.\par\medskip",
           r"\begin{minipage}{0.5\linewidth}", _forms(now, "Eng", 0.0040, 3.3), r"\end{minipage}\begin{minipage}{0.5\linewidth}", _forms(now, "Eng.UCStyle", 0.0040, 3.3), r"\end{minipage}\par\medskip",
           r"Gray: Ŋ. Blue: the style's I, laid on the left stem. Red: the style's J, laid on the tail. Beside them I, J and ŋ.\par\medskip",
           r"\begin{minipage}[t]{0.5\linewidth}Italic\par", _overlay(now[it], it, 0.0052, 3.8), r"\end{minipage}\begin{minipage}[t]{0.5\linewidth}Semibold italic\par", _overlay(now[si], si, 0.0052, 3.8), r"\end{minipage}\par\medskip",
           r"\begin{minipage}[t]{0.25\linewidth}Italic: both stems 11°\par", _row(now[it], it, ("Eng",), CAPITAL, 0.0052, 5), r"\end{minipage}"
           r"\begin{minipage}[t]{0.33\linewidth}Semibold italic: left 9.9°, right 12.2°\par", _row(now[si], si, ("Eng",), CAPITAL, 0.0052, 5), r"\end{minipage}"
           r"\begin{minipage}[t]{0.38\linewidth}Semibold italic with both stems at 10° (not in the patch)\par", _row(upright, si, ("Eng",), CAPITAL, 0.0052, 5), r"\end{minipage}",
           r"\end{document}"]
    Path("tex/slant_test_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
