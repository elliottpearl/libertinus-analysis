"""
Outline sheet (2026-12-25): the top edge of D, P, R and B, capitals and small capitals, in the four styles: is the
designer's edge of P and R too wavy? The edge falls from the serif to a point over the stem and rises to the top of
the bowl. In P and R (and semibold small-cap B) it rises more than in D. Shown beside it: the top of the bowl lowered,
with the counter under it, to D's height, the point over the stem kept. A question: not in the patch.

fonts/*-bowltop.otf, test fonts: the patch with the lowered letters, to set text in.
"""

from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

from .flat_stacks_sheet import FILES, SWITCH
from .font_hinting import hint_new_glyphs
from .font_naming import save_renamed
from .font_patching_redraw import _replace_outline, _split_contours
from .kerning_sheet import patched

CAPITALS, SMALL = ("D", "P", "R", "B"), ("d.sc", "p.sc", "r.sc", "b.sc")
# {style: {glyphs: how far the top of the bowl and of its counter come down}}: to the height of the style's D
# (in semibold italic, whose small-cap D is 465 with 463 over the stem, to the same 462 as in semibold).
LOWER = {"regular": {("P", "R"): 5}, "italic": {("P", "R"): 7},
         "semibold": {("p.sc", "r.sc", "b.sc"): 5}, "semibold_italic": {("p.sc", "r.sc", "b.sc"): 5}}


def _contours(font, name):
    glyphs = font.getGlyphSet()
    pen = DecomposingRecordingPen(glyphs)
    glyphs[name].draw(pen)
    return _split_contours(pen.value)


def _path(contour):
    out = []
    for op, points in contour:
        p = [f"({x:.0f},{y:.0f})" for x, y in points]
        out.append({"moveTo": lambda: p[0], "lineTo": lambda: f"-- {p[0]}", "closePath": lambda: "-- cycle",
                    "curveTo": lambda: f".. controls {p[0]} and {p[1]} .. {p[2]}"}[op]())
    return " ".join(out)


def _top(contour):
    return max(y for _, p in contour for _, y in p)


def _outer_first(contours):
    return sorted(contours, key=_top, reverse=True)


def _lower_contour(contour, by):
    """The top point `by` lower; the curves on both sides keep their other end and are scaled in height."""
    top, out, last = _top(contour), [], None

    def moved(p, foot):
        return (p[0], round(foot + (p[1] - foot) * (top - by - foot) / (top - foot)))

    for op, points in contour:
        new = points
        if op == "curveTo" and top in (last[1], points[-1][1]) and last[1] != points[-1][1]:
            foot = min(last[1], points[-1][1])
            new = tuple(moved(p, foot) for p in points)
        elif op == "moveTo" and points[0][1] == top:
            new = ((points[0][0], top - by),)
        out.append((op, new))
        last = points[-1] if points else last
    if _top(out) != top - by:
        raise ValueError(f"the top is at {_top(out)}, not {top - by}")
    return out


def lowered(contours, by):
    """The bowl's top and the top of the counter under it, both `by` lower, so the stroke keeps its thickness."""
    outer, counter = _outer_first(contours)[:2]
    return [_lower_contour(c, by) if c is outer or c is counter else c for c in contours]


def _one_curve(contours):
    """The outer contour without the point over the stem: one curve from the bowl's top to the serif."""
    outer = contours[0]
    top = _top(outer)
    k = next(i for i in range(1, len(outer) - 1) if outer[i][0] == outer[i + 1][0] == "curveTo" and outer[i - 1][1][-1][1] == top
             and top - 12 < outer[i][1][-1][1] < top and outer[i + 1][1][-1][1] > outer[i][1][-1][1])
    (hx, hy), (ex, ey) = outer[k - 1][1][-1], outer[k + 1][1][-1]
    curve = ("curveTo", ((round(hx - 0.33 * (hx - ex)), hy), (round(ex + 0.25 * (hx - ex)), ey + 1), (ex, ey)))
    return [[*outer[:k], curve, *outer[k + 2:]], *contours[1:]]


def edge(contours):
    """(serif, over the stem or None, top of the bowl), the heights of the points of the top edge."""
    outer = _outer_first(contours)[0]
    points = [p[-1] for _, p in outer if p]
    if points[0] == points[-1]:
        points.pop()
    # the bowl's top: the rightmost of the highest points (in semibold italic B the serif is 1 higher)
    i = max((k for k, p in enumerate(points) if p[1] >= _top(outer) - 2), key=lambda k: points[k][0])
    top = points[i][1]
    a, b = points[(i + 1) % len(points)], points[(i + 2) % len(points)]
    return (b[1], a[1], top) if b[1] >= a[1] else (a[1], None, top)


def _by(style, name):
    return next((by for names, by in LOWER[style].items() if name in names), 0)


def _letter(contours, scale, left, label):
    path = " ".join(_path(c) for c in contours)
    return "\n".join([rf"\begin{{scope}}[shift={{({left}cm,0)}},x={scale}cm,y={scale}cm]", rf"\fill[even odd rule] {path};",
                      rf"\node[anchor=north west,font=\small,align=left] at (0,-15) {{{label}}};", r"\end{scope}"])


def _strip(contours, proposal, low, left, title):
    """The top of a letter, enlarged, on a grid of 10; the same scale across and up."""
    width, height, scale = 440, 55, 0.058
    out = [rf"{title}\par\nointerlineskip\vspace{{1pt}}", rf"\begin{{tikzpicture}}[x={scale}cm,y={scale}cm]",
           rf"\clip ({left - 14},{low - 6}) rectangle ({left + width},{low + height});"]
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
        out += [rf"\draw[red,thick] {_path(c)};" for c in _outer_first(proposal)[:2]]
    last = None
    for op, points in _outer_first(contours)[0]:
        if op == "curveTo":
            for a, b in ((last, points[0]), (points[1], points[2])):
                out.append(rf"\draw[blue!75!black,thin] ({a[0]},{a[1]}) -- ({b[0]},{b[1]});")
            out += [rf"\draw[blue!75!black,fill=white] ({x},{y}) circle[radius=1.1];" for x, y in points[:2]]
        if points:
            last = points[-1]
            out.append(rf"\fill[blue!75!black] ({last[0] - 1.4},{last[1] - 1.4}) rectangle ({last[0] + 1.4},{last[1] + 1.4});")
    return "\n".join([*out, r"\end{tikzpicture}\par\medskip"])


def build_fonts():
    for style, groups in LOWER.items():
        font = TTFont(patched(style))
        for names, by in groups.items():
            for name in names:
                contours = lowered(_contours(font, name), by)
                _replace_outline(font, name, [s for c in contours for s in c], font["hmtx"][name][0])
        font, _ = hint_new_glyphs(font)
        save_renamed(font, f"fonts/LibertinusSerif-{FILES[style]}-bowltop.otf")


def _name(style):
    return style.replace("_", " ").capitalize()


def _table(fonts):
    out = [r"\begin{tabular}{@{}l*{4}{l}@{\qquad}*{4}{l}@{}}", r"& \multicolumn{4}{@{}l}{\textbf{Capitals}} & \multicolumn{4}{@{}l}{\textbf{Small capitals}}\\",
           " & " + " & ".join(["D", "P", "R", "B"] * 2) + r"\\\hline\rule{0pt}{2.6ex}"]
    for style, font in fonts.items():
        cells = []
        for name in CAPITALS + SMALL:
            _, stem, top = edge(_contours(font, name))
            cells.append(f"{top}, no point" if stem is None else (rf"\textbf{{{stem} → {top}: {top - stem}}}" if top - stem > 4 else f"{stem} → {top}: {top - stem}"))
        out.append(f"{_name(style)} & " + " & ".join(cells) + r"\\")
    return "\n".join([*out, r"\end{tabular}\par"])


def write_sheet():
    build_fonts()
    fonts = {s: TTFont(patched(s)) for s in SWITCH}
    family = lambda build: ",".join(["Path=../fonts/", f"ItalicFont=LibertinusSerif-Italic-{build}.otf", f"BoldFont=LibertinusSerif-Semibold-{build}.otf",
                                     f"BoldItalicFont=LibertinusSerif-SemiboldItalic-{build}.otf"])
    out = [r"\documentclass[10pt]{article}", r"\usepackage{fontspec}\usepackage{geometry}\usepackage{tikz}",
           r"\geometry{a4paper,landscape,left=0.9cm,right=0.9cm,top=0.8cm,bottom=0.6cm}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}\raggedright",
           rf"\setmainfont[{family('patch')}]{{LibertinusSerif-Regular-patch.otf}}",
           rf"\newfontfamily\lowered[{family('bowltop')}]{{LibertinusSerif-Regular-bowltop.otf}}", r"\begin{document}",
           r"\section*{Is the top edge of P and R too wavy?}",
           r"The top edge runs from the serif at the left to a point over the stem, a little lower, and rises again to the top of the bowl. "
           r"The table gives the height over the stem, the height of the bowl's top, and the rise between them, in units (1000 to the em; at 10 pt, 7 units are 0.025 mm).\par\medskip", _table(fonts),
           r"\medskip",
           r"\textbf{What is uneven.} The point over the stem is not the difference: most of these letters have one, D and B too. The difference is the top of the bowl. "
           r"Where the edge rises 2, it looks level. The larger rises (bold) are in regular's and italic's capitals P and R, and in the small capitals P, R and B of the semibold styles, where only D is level. "
           r"The small capitals of regular and italic are level. The capitals D, P and R of semibold and semibold italic have no point over the stem, so nothing dips there, but P and R are 8 higher than D.\par",
           r"\textbf{Can the top be lowered, with the point over the stem kept? Yes.} The bowl's top comes down to D's height: 5 units in regular's capitals and in the semibold small capitals, 7 in italic's capitals. "
           r"The top of the counter comes down as much, so the stroke keeps its thickness. The curves on both sides are scaled in height only; the right side of the bowl, its lower half and all widths stay. "
           r"The result has D's heights, inside and out (within 1 unit), except that the small-cap D of semibold italic is 3 higher and its stroke thinner.\par",
           r"\textbf{Pages.} 2–3: the letters now, without marks or lines, to judge whether there is a problem. 4–5: now, lowered, and with the point over the stem removed (yesterday's proposal, one curve). "
           r"6: text. 7–14: the edges enlarged, with control points.\par",
           r"“Now” is the patch. Its top edges are the designer's in all these letters; what the patch changed in the semibold styles is the right shoulder of small-cap P and the corner of the counter in P and R. Nothing on this sheet is in the patch.\par"]
    for names, kind, scale in ((CAPITALS, "capitals", 0.0062), (SMALL, "small capitals", 0.0087)):
        out += [r"\newpage", rf"\section*{{The letters now: {kind}}}", r"\begin{tikzpicture}"]
        for row, (style, font) in enumerate(fonts.items()):
            out.append(rf"\begin{{scope}}[yshift={-4.5 * row}cm]\node[anchor=west] at (0,2) {{{_name(style)}}};")
            out += [_letter(_contours(font, n), scale, 3.5 + i * 5.6, "") for i, n in enumerate(names)]
            out.append(r"\end{scope}")
        out.append(r"\end{tikzpicture}")
    for styles, kind, names, scale in ((("semibold", "semibold_italic"), "small capitals", SMALL, 0.0086), (("regular", "italic"), "capitals", CAPITALS, 0.0061)):
        out += [r"\newpage", rf"\section*{{Now, lowered, one curve: {kind}}}", r"\begin{tikzpicture}"]
        row = 0
        for style in styles:
            for n in names[1:3]:
                c = _contours(fonts[style], n)
                out.append(rf"\begin{{scope}}[yshift={-4.6 * row}cm]\node[anchor=west] at (0,2) {{{_name(style)}}};")
                cells = [(_contours(fonts[style], names[0]), "D"), (c, "now"), (lowered(c, _by(style, n)), "lowered"), (_one_curve(c), "one curve")]
                out += [_letter(k, scale, 3.5 + i * 5.6, label) for i, (k, label) in enumerate(cells)]
                out.append(r"\end{scope}")
                row += 1
        out.append(r"\end{tikzpicture}")
    out += [r"\newpage", r"\section*{Text: now, and lowered}", r"In each pair the first line is the letter now, the second lowered.\par"]
    for style, text in (("semibold", r"\scshape properd bard drip brer"), ("semibold_italic", r"\scshape properd bard drip brer"),
                        ("regular", "DPRB PRDPB Proto-Dravidian"), ("italic", "DPRB PRDPB Proto-Dravidian")):
        out.append(rf"\textbf{{{_name(style)}}}\par")
        for size in (32, 12):
            for font in ("", r"\lowered"):
                out.append(rf"{{\fontsize{{{size}}}{{{size * 1.05:.0f}}}\selectfont{font}{SWITCH[style]} {text}\par}}")
    legend = r"Black: the letter now, with the control points of its outline (squares are on the curve, circles are handles). Red: lowered. Grid: 10 units. The serif is at the left, the stem to its right."
    for names, kind, low in ((SMALL, "small capitals", 415), (CAPITALS, "capitals", 603)):
        for style in ("semibold", "semibold_italic", "regular", "italic"):
            out += [r"\newpage", rf"\textbf{{\large {_name(style)}, {kind}}}\par", legend + ("" if any(_by(style, n) for n in names) else " No change is shown for this style.") + r"\par"]
            for n in names:
                c = _contours(fonts[style], n)
                serif, stem, top = edge(c)
                left = round(min(x for _, p in _outer_first(c)[0] for x, y in p if y > low), -1) - 10
                heights = f"serif {serif}, " + (f"over the stem {stem}, " if stem is not None else "no point over the stem, ") + f"top of the bowl {top}"
                by = _by(style, n)
                out.append(_strip(c, lowered(c, by) if by else None, low, left, rf"\textbf{{{n[0].upper()}}}: {heights}" + (f"; lowered {top - by}" if by else "")))
    out.append(r"\end{document}")
    Path("tex/bowl_outlines_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
