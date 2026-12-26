"""
ỿ (U+1EFF, y with loop) in italic, semibold and semibold italic (2026-12-26): approved the same day and in the patch.
write_approved() puts the outlines in data/draft_glyphs/{style}.json, which stage 2 of the patch reads.

Drawn by hand, not computed. The drafts of 2026-11-14 (missing_glyphs.py: draft_y_loop, draft_y_loop_c, draft_y_pen)
took regular's loop, slanted and emboldened, or swept a nib of fixed angle round regular's counter; no fixed angle fits,
because Libertinus's y has a thin descender. Here the style's own y is kept, point by point, down to the foot of its
left arm and up from the lower end of its right edge; only the tail between them is replaced. The loop has regular's
construction (a teardrop counter whose tip lies on the descender's left edge, the upper stroke leaving the descender
level, 34-38 below the baseline) and a broad pen's weight: thinnest at the tip, heaviest at the left, thin again at
the bottom, growing into the descender. Points at the extremes and at the corners only.

Its anchors, approved the same day, are y's: above and below by stage 8, the dot below by stage 9b.
The sheet (outlines, control points, anchors, text) reads the patched fonts and writes no fonts.
"""

import json
import math
from pathlib import Path

from fontTools.ttLib import TTFont

from .bowl_outlines_sheet import _contours, _name, _path
from .flat_stacks_sheet import SWITCH
from .font_context import FONTS
from .font_patching_dotanchors import dot_lookup_index
from .font_patching_drafts import DRAFTS_DIR
from .font_patching_inherit import find_mark_to_base_subtables
from .gj_kerning_sheet import CGJ, Shaped
from .kerning_sheet import COMPARISON, family, patched

GLYPH, CODE = "uni1EFF", 0x1EFF
ABOVE = "\u0301\u0303\u0308\u0307\u030A"
BELOW = "\u0323\u0329\u0325\u0331\u0330\u032D"
FONT_NAMES = {"Junicode": 3, "Noto Serif": 1, "Gentium Plus": 0}      # index in COMPARISON

# Per style: y's segments that are kept end with `foot` (the left arm's last segment) and begin again with `arm`
# (the first after the descender's right edge; None: y's contour starts there). `new_foot`, italic only: the arm's
# last curve cut (de Casteljau, at y -34) where the loop leaves it. `right`: y's own point at the lower end of the
# right edge, where the loop's last curve arrives. `outer`: from the foot round to `right`. `counter`: a contour.
LOOPS = {
    "italic": {
        "foot": ("curveTo", ((244, 207), (274, -36), (262, -62))),
        "new_foot": ("curveTo", ((239, 223), (264, 39), (265, -34))),
        "arm": None, "right": (307, -70),
        "outer": [("curveTo", ((160, -34), (40, -92), (40, -164))), ("curveTo", ((40, -208), (72, -234), (112, -234))),
                  ("curveTo", ((174, -234), (239, -174), (307, -70)))],
        "counter": [("moveTo", ((258, -59),)), ("curveTo", ((206, -142), (159, -207), (117, -207))),
                    ("curveTo", ((96, -207), (82, -192), (82, -168))), ("curveTo", ((82, -110), (180, -59), (258, -59))),
                    ("closePath", ())]},
    "semibold": {
        "foot": ("lineTo", ((233, -12),)), "arm": None, "right": (266, -71),
        "outer": [("lineTo", ((225, -34),)), ("curveTo", ((134, -34), (27, -97), (27, -165))),
                  ("curveTo", ((27, -208), (61, -233), (106, -233))), ("curveTo", ((178, -233), (226, -170), (266, -71)))],
        "counter": [("moveTo", ((213, -63),)), ("lineTo", ((184, -137),)), ("curveTo", ((167, -180), (140, -203), (114, -203))),
                    ("curveTo", ((94, -203), (81, -189), (81, -168))), ("curveTo", ((81, -117), (154, -63), (213, -63))),
                    ("closePath", ())]},
    "semibold_italic": {
        "foot": ("curveTo", ((181, 341), (238, 101), (262, -27))), "arm": ("lineTo", ((488, 244),)), "right": (299, -67),
        "outer": [("lineTo", ((255, -38),)), ("curveTo", ((142, -38), (15, -93), (15, -165))),
                  ("curveTo", ((15, -208), (50, -233), (94, -233))), ("curveTo", ((162, -233), (232, -177), (299, -67)))],
        "counter": [("moveTo", ((238, -66),)), ("curveTo", ((187, -150), (144, -203), (103, -203))),
                    ("curveTo", ((83, -203), (70, -189), (70, -168))), ("curveTo", ((70, -112), (162, -66), (238, -66))),
                    ("closePath", ())]},
}


def _rounded(contour):
    return [(op, tuple((round(x), round(y)) for x, y in p)) for op, p in contour]


def draft(font, style):
    """[outer, counter] of ỿ, from the font's y. Raises if y is no longer the letter the loop was drawn on."""
    spec = LOOPS[style]
    contours = _contours(font, font.getBestCmap()[ord("y")])
    y = _rounded(contours[0])
    if len(contours) != 1 or spec["foot"] not in y or (spec["arm"] and spec["arm"] not in y):
        raise ValueError(f"{style}: y has changed")
    foot, arm = y.index(spec["foot"]), y.index(spec["arm"]) if spec["arm"] else len(y) - 1
    if y[arm - 1][1][-1] != spec["right"]:
        # italic, semibold: the descender's right edge runs from this point through closePath to the start
        raise ValueError(f"{style}: the right edge of y starts at {y[arm - 1][1][-1]}, not {spec['right']}")
    return [[*y[:foot], spec.get("new_foot", spec["foot"]), *spec["outer"], *y[arm:]], spec["counter"]]


def _points(contour):
    """The contour as points, about every 1-2 units."""
    out, last = [], None
    for op, p in [*contour, ("lineTo", (contour[0][1][0],))]:
        if op == "lineTo":
            out += [tuple(a + (b - a) * k / 100 for a, b in zip(last, p[0])) for k in range(100)]
        elif op == "curveTo":
            b = (last, *p)
            out += [tuple((1 - t) ** 3 * b[0][i] + 3 * (1 - t) ** 2 * t * b[1][i] + 3 * (1 - t) * t * t * b[2][i] + t ** 3 * b[3][i]
                          for i in (0, 1)) for t in (k / 100 for k in range(100))]
        last = p[-1] if p else last
    return out


def weights(contours):
    """(at the tip, left, bottom, descender half way down the counter): the stroke's thickness, from counter to edge."""
    outer, counter = (_points(c) for c in contours)
    low, high = min(p[1] for p in counter), max(p[1] for p in counter)
    left = min(counter)
    right = max((p for p in counter if abs(p[1] - (low + high) / 2) < 3), key=lambda p: p[0])
    return [round(min(math.dist(p, q) for q in outer))
            for p in (max(counter, key=lambda p: (p[0])), left, min(counter, key=lambda p: p[1]), right)]


def write_approved():
    """Put the outlines in data/draft_glyphs/{style}.json, marked "hand": missing_glyphs.py keeps such entries."""
    for style in LOOPS:
        font, path = TTFont(patched(style)), DRAFTS_DIR / f"{style}.json"
        entries = json.loads(path.read_text(encoding="utf-8"))
        entries[GLYPH] = {"unicode": CODE, "char": chr(CODE), "advance": font["hmtx"]["y"][0], "hand": True,
                          "decision": "2026-12-26 (y with a loop drawn by hand, y_loop_sheet.py)",
                          "outline": [[op, [list(q) for q in p]] for c in draft(font, style) for op, p in c]}
        lines = [f"  {json.dumps(n)}: {json.dumps(e, ensure_ascii=False)}" for n, e in entries.items()]
        path.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf-8")


def open_fonts():
    """The patched fonts. Raises if ỿ is not the outline drawn here."""
    fonts = {style: TTFont(patched(style)) for style in SWITCH}
    for style in LOOPS:
        if [_rounded(c) for c in _contours(fonts[style], GLYPH)] != draft(fonts[style], style):
            raise ValueError(f"{style}: the patch's ỿ is not the one drawn here; run write_approved() and the patch")
    return fonts


def _controls(contours, r, box, labels):
    """Handles, points and, if `labels`, the coordinates of the points on the curve, inside box."""
    x0, y0, x1, y1 = box
    inside = lambda p: x0 <= p[0] <= x1 and y0 <= p[1] <= y1
    lines, marks, seen = [], [], set()
    for c in contours:
        low = min(p[-1][1] for _, p in c if p)
        last = None
        for op, p in c:
            if op == "curveTo":
                for a, b in ((last, p[0]), (p[2], p[1])):
                    if inside(a) and inside(b):
                        lines.append(rf"\draw[blue!75!black,thin] ({a[0]},{a[1]}) -- ({b[0]},{b[1]});")
                        marks.append(rf"\draw[red!80!black,fill=white,thick] ({b[0]},{b[1]}) circle[radius={r}];")
            if p:
                last = p[-1]
                if inside(last) and last not in seen:
                    seen.add(last)
                    marks.append(rf"\fill[blue!75!black] ({last[0] - r},{last[1] - r}) rectangle ({last[0] + r},{last[1] + r});")
                    if labels:
                        inner = c is not contours[0]
                        left = not inner and (last[0] < 180 or last in LEFT)
                        anchor, dx, dy = ("east", -3, 0) if left else ("west", 3, 0)
                        if last[1] == low:      # the bottom point: its handles run left and right, so the label goes above or below
                            anchor, dx, dy = ("south", 0, 3) if inner else ("north", 0, -3)
                        elif last in START:     # its handle runs left
                            anchor, dx, dy = "south east", -2, 1
                        marks.append(rf"\node[font=\scriptsize,anchor={anchor},fill=white,fill opacity=0.8,text opacity=1,inner sep=1pt] "
                                     rf"at ({last[0] + dx},{last[1] + dy}) {{{last[0]:.0f}, {last[1]:.0f}}};")
    return lines + marks


START = {(225, -34), (255, -38), (265, -34), (220, -31)}
LEFT = {(225, -34), (233, -12), (255, -38), (262, -27), (265, -34), (220, -31), (225, 3), (208, 60)}


def _grid(box, minor):
    x0, y0, x1, y1 = box
    out = [rf"\draw[black!15,very thin] ({x},{y0}) -- ({x},{y1});" for x in range(x0, x1 + 1, minor)]
    out += [rf"\draw[black!15,very thin] ({x0},{y}) -- ({x1},{y});" for y in range(y0, y1 + 1, minor)]
    for y in range(-200, 500, 100):
        if y0 <= y <= y1:
            out.append(rf"\draw[black!{60 if y == 0 else 30},thin] ({x0},{y}) -- ({x1},{y});\node[font=\tiny,anchor=east] at ({x0},{y}) {{{y}}};")
    for x in range(x0 - x0 % 100 + (100 if x0 % 100 else 0), x1 + 1, 100):
        out.append(rf"\draw[black!30,thin] ({x},{y0}) -- ({x},{y1});\node[font=\tiny,anchor=north] at ({x},{y0}) {{{x}}};")
    return out


def _figure(contours, y, box, scale, r, labels, minor):
    x0, y0, x1, y1 = box
    path = " ".join(_path(c) for c in contours)
    out = [rf"\begin{{tikzpicture}}[x={scale}cm,y={scale}cm,baseline=(current bounding box.north)]", *_grid(box, minor),
           r"\begin{scope}", rf"\clip ({x0},{y0}) rectangle ({x1},{y1});", rf"\fill[black,opacity=0.2,even odd rule] {path};"]
    if y:
        out.append(rf"\draw[orange!90!black,dashed,thick] {' '.join(_path(c) for c in y)};")
    out += [rf"\draw[thick] {path};", r"\end{scope}", *_controls(contours, r, box, labels), r"\end{tikzpicture}"]
    return "\n".join(out)


def _outline_page(font, style):
    cmap = font.getBestCmap()
    contours = [_rounded(c) for c in _contours(font, cmap[CODE])]
    y = [_rounded(c) for c in _contours(font, cmap[ord("y")])] if style in LOOPS else None
    text = (r"Dashed orange: the style's own y. Everything above the loop is that y, unchanged." if y else
            r"The designer's letter, for comparison. It is not changed.")
    return "\n".join([r"\newpage", rf"\section*{{{_name(style)}: control points}}",
                      rf"Blue squares are points on the outline, red circles are handles. {text}\par\medskip",
                      _figure(contours, y, (0, -250, 560, 460), 0.021, 3, False, 20), r"\hfill",
                      _figure(contours, y, (0, -255, 340, 20), 0.043, 1.9, True, 10), r"\par"])


def _anchors(font, lookup_index, glyph):
    """{class: (x, y)} of a base in a mark-to-base lookup."""
    sub = find_mark_to_base_subtables(font, lookup_index)[0]
    if glyph not in sub.BaseCoverage.glyphs:
        return {}
    record = sub.BaseArray.BaseRecord[sub.BaseCoverage.glyphs.index(glyph)]
    return {i: (a.XCoordinate, a.YCoordinate) for i, a in enumerate(record.BaseAnchor) if a is not None}


def anchors(font, style, glyph):
    """(above, below, dot below)."""
    main = FONTS[style + "_patch"]["lookup_index"]
    a, dot = _anchors(font, main, glyph), _anchors(font, dot_lookup_index(font, main), glyph)
    return a[0], a[2], dot[1]


def _anchor_figure(font, style, scale=0.0108):
    cross = lambda p, colour, label, side: (
        rf"\draw[{colour},thick] ({p[0] - 14},{p[1]}) -- ({p[0] + 14},{p[1]}) ({p[0]},{p[1] - 14}) -- ({p[0]},{p[1] + 14});"
        rf"\node[font=\scriptsize,{colour},anchor={side}] at ({p[0] + (18 if side == 'west' else -18)},{p[1]}) {{{label} {p[0]}, {p[1]}}};")
    new, y = anchors(font, style, GLYPH), _contours(font, "y")
    out = [rf"\begin{{tikzpicture}}[x={scale}cm,y={scale}cm]", r"\useasboundingbox (-10,-350) rectangle (590,690);",
           *(rf"\draw[black!30,thin] (0,{h}) -- (560,{h});" for h in (0, 429)),
           rf"\fill[black!30,even odd rule] {' '.join(_path(c) for c in _contours(font, GLYPH))};",
           rf"\draw[orange!90!black,dashed] {' '.join(_path(c) for c in y)};",
           cross(new[0], "blue!75!black", "above", "west"), cross(new[1], "blue!75!black", "below", "west"),
           cross(new[2], "red!80!black", "dot", "west"), r"\end{tikzpicture}"]
    return "\n".join(out)


def _rows(letters, marks, size, switch=""):
    return "\n".join(rf"{_name(s)} & " + " & ".join(rf"{{\fontsize{{{size}}}{{{size * 1.25:.0f}}}\selectfont{switch}{SWITCH[s]} "
                                                    + " ".join(f"{c}{CGJ if c == 'y' else ''}{m}" for c in letters) + "}" for m in marks) + r"\\[10ex]" for s in SWITCH)


def write_sheet():
    open_fonts()
    fonts = {s: Shaped(patched(s)) for s in SWITCH}
    options = ", ".join(f"{k}={Path(patched(s)).name}" for k, s in zip(("UprightFont", "ItalicFont", "BoldFont", "BoldItalicFont"), SWITCH))
    out = [r"\documentclass[10pt]{article}", r"\usepackage{fontspec}\usepackage{geometry}\usepackage{tikz}\usepackage{array}",
           r"\geometry{a4paper,landscape,left=1.1cm,right=0.9cm,top=0.9cm,bottom=0.7cm}",
           r"\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\pagestyle{empty}\raggedright",
           rf"\setmainfont[Path=../fonts/, {options}]{{LibertinusSerifPatch}}",
           *(family("\\" + n.split()[0], n.split()[0], [COMPARISON[s][k] for s in SWITCH]) for n, k in FONT_NAMES.items()), r"\begin{document}",
           r"\section*{ỿ (U+1EFF, y with loop) in italic, semibold and semibold italic}",
           r"\textbf{Approved 2026-12-26, outlines and anchors. In the patch.}\par\medskip",
           r"\begin{tabular}{@{}*{4}{p{6.6cm}}@{}}",
           " & ".join(rf"{{\fontsize{{175}}{{190}}\selectfont{SWITCH[s]} yỿ}}" for s in SWITCH) + r"\\[2ex]",
           " & ".join(_name(s) + (" (the designer's)" if s not in LOOPS else "") for s in SWITCH) + r"\\\end{tabular}\par\bigskip",
           r"\textbf{Outline.} Each new letter is the style's own y with only the tail replaced. The loop is built as regular's is: "
           r"the counter is a teardrop with its tip on the left edge of the descender, and the upper stroke leaves the descender level, just below the baseline. "
           r"The weight follows a broad pen: thin at the tip, heaviest at the left, thin at the bottom, and growing into the descender. "
           r"Regular's loop is nearly even in weight; the new ones have more contrast, as Junicode's and Noto Serif's do.\par",
           r"\textbf{Anchors.} ỿ takes the anchors of y: above, below, and the dot below of the dot lookup. The dot stays at the baseline, to the right of the descender, as in ỵ; the loop is on the other side.\par",
           r"\textbf{Kerning.} As y.\par\medskip",
           r"\begin{tabular}{@{}lrrrr@{}}Thickness of the stroke & tip & left & bottom & descender\\\hline\rule{0pt}{2.6ex}"]
    for s, f in fonts.items():
        out.append(f"{_name(s)} & " + " & ".join(map(str, weights([_rounded(c) for c in _contours(f.tt, GLYPH)]))) + r"\\")
    out.append(r"\end{tabular}\par")
    out += [_outline_page(fonts[s].tt, s) for s in ("italic", "semibold", "semibold_italic", "regular")]
    out += [r"\newpage", r"\section*{Anchors}", r"Blue: anchors of the main lookup. Red: the dot below (U+0323), in the dot lookup. Dashed: y.\par",
            r"\begin{tabular}{@{}*{4}{c}@{}}", " & ".join(_anchor_figure(fonts[s].tt, s) for s in SWITCH) + r"\\", " & ".join(_name(s) for s in SWITCH) + r"\\\end{tabular}\par"]
    gap = lambda f, c, m: "overlap" if (d := f.distance(c + CGJ + m)) is None else str(d)
    out += [r"\begin{tabular}{@{}l*{7}{l}@{}}Anchors, y → ỿ & above & below & dot below & \multicolumn{4}{l}{Distance from mark to letter, y → ỿ: dot, ring, macron, tilde below}\\\hline\rule{0pt}{2.6ex}"]
    for s, f in fonts.items():
        a, b = anchors(f.tt, s, "y"), anchors(f.tt, s, GLYPH)
        out.append(f"{_name(s)} & " + " & ".join(f"{p[0]}, {p[1]} → {q[0]}, {q[1]}" for p, q in zip(a, b))
                   + "".join(f" & {gap(f, 'y', m)} → {gap(f, 'ỿ', m)}" for m in "\u0323\u0325\u0331\u0330") + r"\\")
    out += [r"\end{tabular}\par", r"\newpage", r"\section*{Marks on y and ỿ}",
            r"\begin{tabular}{@{}l*{5}{p{4.4cm}}@{}}", _rows("yỿ", ABOVE, 50), r"\end{tabular}\par",
            r"\newpage", r"\section*{Marks below y and ỿ}", r"First column: the dot, from the dot lookup. The others are placed by the main lookup.\par",
            r"\begin{tabular}{@{}l*{6}{p{3.8cm}}@{}}", _rows("yỿ", BELOW, 46), r"\end{tabular}\par"]
    out += [r"\newpage", r"\section*{Text}"]
    for s in SWITCH:
        out.append(rf"\textbf{{{_name(s)}}}\par")
        for size, text in ((34, "hỿnnỿ llỿfỿr gỿr ỿn kỿmrỿ yỿgjỿ"), (12, "hỿnnỿ llỿfỿr gỿr ỿn kỿmrỿ, hynny llyfyr gyr yn kymry; ỿ y g j ỿ"),
                           (8, "hỿnnỿ llỿfỿr gỿr ỿn kỿmrỿ, hynny llyfyr gyr yn kymry; ỿ y g j ỿ")):
            out.append(rf"{{\fontsize{{{size}}}{{{size * 1.15:.0f}}}\selectfont{SWITCH[s]} {text}\par}}")
    out += [r"\newpage", r"\section*{Beside the comparison fonts}", r"Without marks, then with acute, dot below and macron below.\par\medskip", r"\begin{tabular}{@{}l*{4}{p{6.1cm}}@{}}",
            " & " + " & ".join(_name(s) for s in SWITCH) + r"\\[1ex]"]
    marked = "ỿ ỿ\u0301 ỿ\u0323 ỿ\u0331"
    for name in ["Libertinus", *FONT_NAMES]:
        switch = "" if name == "Libertinus" else "\\" + name.split()[0]
        out.append(f"{name} & " + " & ".join(rf"{{\fontsize{{50}}{{84}}\selectfont{switch}{SWITCH[s]} {marked}}}" for s in SWITCH) + r"\\")
    out += [r"\end{tabular}", r"\end{document}"]
    Path("tex/y_loop_test_sheet.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
