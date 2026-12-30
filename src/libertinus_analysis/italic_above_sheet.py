# italic_above_sheet.py
"""
write_sheet: approved 2026-12-29 except a, and in the patch (stages 1, 4, 6 and 9-); a record. Run again, or its PDF built
again, it would compare the patch with itself.

write_a_sheet: approved 2026-12-29 and in the patch, a record too (á à ȁ moved as well), for what was left: italic a above by the rounded letter rule, as ɑ d q, in both
italic styles; and italic N above at the metric candidate. The red line for a ɑ q is the rule's: the centroid of the ink
in o's band. fonts/*-italica.otf, tex/italic_a_test_sheet.tex.

The first sheet, three questions.

1. Semibold italic Ő Ű Ȅ Ȍ Ȑ Ȕ: their accents moved sideways to where the patched anchors put the composed ones, since the
   double acute and double grave have one distance from the anchor in every style (cap_accent_offset_sheet.py).
2. The above anchors of italic a U Y V and semibold italic Y V: the metric candidate instead of the curated anchors (a U Y:
   the median of the designer's accents; V, and semibold italic Y: the bisector of the arms, carried up to the anchor).
3. Italic's capital circumflex, breve, inverted breve and caron: on their own axis, as in the other styles, instead of the
   anchors of 2026-11-07, fitted to the designer's accents on the letter anchors of that time.

Measure: the middle of the mark's ink from the part of the letter that the mark belongs with (reference()), across the
slant, per 1000; minus is left. The comparison fonts by the same measure; Brill in memory only, never drawn.

fonts/*-italicabove.otf (italic styles), test fonts: the patch with the anchors of MOVES at the metric candidate, and in italic
those of ON_AXIS on the axis. The
precomposed letters are not moved in them: the composed letter shows where their accents would go.
"""

import statistics
import unicodedata
from functools import cache

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from pathops import Path as SkPath, PathOp, op, simplify

from .accent_shift_sheet import _number
from .cap_accent_offset_sheet import _axes, _ink_middle, _read
from .cap_anchors_sheet import CGJ, COMPARISON, STYLES, _comparison_paths, _head, _write
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_accents import accent_dx
from .font_patching_addmarks import _mark_anchor, _set_mark_anchor
from .font_patching_capmarks import ABOVE, CAP_MARKS, SHIFT_K, _ink_middle as _mark_middle
from .font_patching_inherit import (find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph, glyph_segments,
                                    intervals, set_anchor_in_baserec)
from .font_patching_roundedletters import _rect
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX, Style

IT, SI = "italic", "semibold_italic"
MOVES = {IT: "aUYV", SI: "YV"}
DOUBLES = "ŐŰȌȔȐȄ"
CIRCUMFLEX, DIAERESIS, MACRON, TILDE, ACUTE, GRAVE = "\u0302", "\u0308", "\u0304", "\u0303", "\u0301", "\u0300"
ON_AXIS = ("\u0302", "\u0306", "\u0311", "\u030c")   # italic only
ON_AXIS_PAIRS = [(b, m) for m, bases in (("\u0302", "AEOS"), ("\u0306", "AEG"), ("\u0311", "AEO"), ("\u030c", "EN")) for b in bases]
SYMMETRIC = "\u0302\u0303\u0304\u0306\u0307\u0308\u030c"
# letter -> (what the red line is, the letters whose accents would follow)
LETTERS = {
    "a": ("the middle of the letter's ink at 70\\% of its height (the bowl with the stem)", "âäāãăǎåȃȧáàảȁ"),
    "U": ("the middle between the two stems", "ÛÜŪŨŬǓȖÚÙỦŰȔ"),
    "Y": ("the middle between the two arms", "ŶŸȲỸẎÝỲỶ"),
    "V": ("the middle between the two arms", "Ṽ"),
}
TEX_PATH = TEX_DIR / "italic_above_test_sheet.tex"


def _path(style, kind):
    return f"fonts/LibertinusSerif-{FILES[style]}-italicabove.otf" if kind == "moved" and style in MOVES else patched(style)


def _font(style, kind):
    return _read(_path(style, kind), SLOPE[style])


@cache
def reference(m, base):
    """X of the reference, sheared to the baseline."""
    segments = glyph_segments(m.glyphset, m.cmap[ord(base)])
    top = max(b[3] for b in m._boxes(base))
    if base == "a":
        spans = intervals(segments, m.slope, .7 * top)
        return (spans[0][0] + spans[-1][1]) / 2
    if base in "UYV":   # several heights, as a serif can reach into one of them
        middles = []
        for part in (.75, .8, .85, .9):
            spans = intervals(segments, m.slope, part * top)
            middles.append((sum(spans[0]) + sum(spans[-1])) / 4)
        return statistics.median(middles)
    return _ink_middle(m, base)


def _composed(m, base, mark):
    """The mark's middle, in the letter's coordinates."""
    return m.composed(base, mark, CGJ)[0] / m.scale + m.middle(base)


def _drawn(m, base, mark):
    """(the accent's middle, how far the letter is shifted) of the precomposed letter, or None."""
    char = unicodedata.normalize("NFC", base + mark)
    if len(char) > 1 or ord(char) not in m.cmap:
        return None
    plain, boxes = m._boxes(base), m._boxes(char)
    top = max(b[3] for b in plain) - 8 / m.scale
    accent, letter = [b for b in boxes if b[1] >= top], [b for b in boxes if b[1] < top]
    if not accent or not letter:   # drawn in one piece
        return None
    return (min(b[0] for b in accent) + max(b[2] for b in accent)) / 2, min(b[0] for b in letter) - min(b[0] for b in plain)


def usual(m, base):
    """Median distance of the precomposed letters' symmetric accents from the reference; None without any."""
    places = [p for mark in SYMMETRIC if (p := _drawn(m, base, mark))]
    return round(statistics.median(x - shift - reference(m, base) for x, shift in places) * m.scale) if places else None


def _anchor(font, style, base, x=None):
    for table in find_mark_to_base_subtables(font, FONTS[style + "_patch"]["lookup_index"]):
        record, _ = get_base_record_for_glyph(table, font.getBestCmap()[ord(base)])
        found = record and get_anchor_from_baserec(record, 0)
        if found:
            if x is not None:
                set_anchor_in_baserec(record, 0, x, found[1])
            return found
    raise ValueError(f"{style} {base}: no anchor above")


def build_font(style):
    """The style's test font; {letter: (X now, metric candidate)}."""
    font, moves = TTFont(patched(style)), {}
    for base in MOVES[style]:
        x, y = _anchor(font, style, base)
        width = font["hmtx"][font.getBestCmap()[ord(base)]][0]
        moves[base] = x, round(width / 2 + y * SLOPE[style] - SHIFT_K[style])
        _anchor(font, style, base, moves[base][1])
    for mark in ON_AXIS if style == IT else ():
        name, lookup = CAP_MARKS[ord(mark)], FONTS[style + "_patch"]["lookup_index"]
        x, y = _mark_anchor(font, lookup, name)[1]
        moves[mark] = x, round(_mark_middle(font.getGlyphSet(), name, SLOPE[style]) + y * SLOPE[style] - SHIFT_K[style])
        _set_mark_anchor(font, lookup, name, ABOVE, (moves[mark][1], y))
    save_renamed(font, _path(style, "moved"))
    return moves


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
FAMILY = {"moved": r"\Moved", "now": r"\Patch"}


def _cell(m, base, line, x, size, tex, text):
    """The text with a red line through the reference, along the slant, and the mark's distance from it."""
    k = size * m.scale / 1000
    top = max(b[3] for b in m._boxes(base)) * k
    y1 = top + size * .3
    return (rf"\mbox{{\rlap{{{{{tex}\fontsize{{{size}}}{{{size}}}\selectfont {text}}}}}\begin{{tikzpicture}}[overlay]"
            rf"\draw[red,line width=.35pt] ({line * k + top * m.slope:.2f}pt,{top:.2f}pt) -- ({line * k + y1 * m.slope:.2f}pt,{y1:.2f}pt);"
            rf"\end{{tikzpicture}}\phantom{{{tex}\fontsize{{{size}}}{{{size}}}\selectfont {base}}}}}"
            rf" & {{\small {_number(round((x - line) * m.scale))}}}")


def _made(style, kind, base, mark, size, line=None):
    m = _font(style, kind)
    return _cell(m, base, line or reference(m, base), _composed(m, base, mark), size, FAMILY[kind] + STYLE_TEX[style], rf"{base}\cgj {mark}")


def _precomposed(m, tex, base, mark, size, line=None):
    found = _drawn(m, base, mark)
    if not found:
        return " & "
    x, shift = found
    return _cell(m, base, (line or reference(m, base)) + shift, x, size, tex, unicodedata.normalize("NFC", base + mark))


def _rows(pairs, styles, rows, size, from_anchor=False):
    """from_anchor: the red line is the letter's anchor. pairs: (base, mark); rows: (label, kind), kind 'pre' the patch's precomposed letters."""
    def line(style, pair):
        return _axes(style)[pair[0]] if from_anchor else None

    out = [r"\begin{tabular}{@{}ll" + r"@{\hspace{16pt}}l@{\hspace{3pt}}r" * len(pairs) + "@{}}"]
    for style in styles:
        for number, (label, kind) in enumerate(rows):
            cells = [_precomposed(_font(style, "now"), r"\Patch" + STYLE_TEX[style], *pair, size, line(style, pair)) if kind == "pre" else _made(style, kind, *pair, size, line(style, pair))
                     for pair in pairs]
            out.append(rf"\rule{{0pt}}{{{size * 1.08:.0f}pt}}{'' if number else STYLE_LABEL[style]} & {label} & " + " & ".join(cells) + r"\\")
        out[-1] += "[8pt]"
    return "\n".join([*out, r"\end{tabular}"])


def _comparisons(base, styles, mark, size=40):
    """Proposal and patch, composed, then the comparison fonts' precomposed letters; drawn with one mark, and the median over their symmetric accents."""
    head = r"\begin{tabular}{@{}l" + r"@{\hspace{18pt}}l@{\hspace{3pt}}r@{\hspace{6pt}}r" * len(styles) + r"@{}}\toprule & "
    out = [head + " & ".join(rf"\multicolumn{{3}}{{l}}{{{STYLE_LABEL[s]}}}" for s in styles) + r"\\\midrule"]
    strut = rf"\rule{{0pt}}{{{size * 1.12:.0f}pt}}"
    for label, kind in ((r"\textbf{Proposed}", "moved"), ("Patch now", "now")):
        out.append(f"{strut}{label} & " + " & ".join(_made(s, kind, base, mark, size) + " & " for s in styles) + r"\\")
    cells = []
    for style in styles:
        cells.append(_precomposed(_font(style, "now"), r"\Patch" + STYLE_TEX[style], base, mark, size) + rf" & {{\small ({_usual_text(_font(style, 'now'), base)})}}")
    out.append(f"{strut}Precomposed now & " + " & ".join(cells) + r"\\\midrule")
    for name, family in (("Brill", None), *COMPARISON):
        cells = []
        for style in styles:
            m = _read(f"fonts/{_comparison_paths(name)[STYLES.index(style)]}")
            if family:
                cells.append(_precomposed(m, family + STYLE_TEX[style], base, mark, size) + rf" & {{\small ({_usual_text(m, base)})}}")
            else:
                found = _drawn(m, base, mark)
                value = _number(round((found[0] - found[1] - reference(m, base)) * m.scale)) if found else "--"
                cells.append(rf" & {{\small {value}}} & {{\small ({_usual_text(m, base)})}}")
        out.append(f"{strut if family else ''}{name} & " + " & ".join(cells) + r"\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _usual_text(m, base):
    value = usual(m, base)
    return "--" if value is None else _number(value)


INTRO = r"""\section*{Above marks in the italic styles: Ő Ű Ȍ Ȕ, and the anchors of a U Y V (proposal, 2026-12-29)}
\textbf{Recommended}
\begin{enumerate}\itemsep0pt
\item \textbf{Semibold italic Ő Ű Ȍ Ȕ Ȑ Ȅ:} move their accents to where the same marks stand on composed letters (section 1). Right by: @DOUBLES@.
\item \textbf{Italic a, U, Y, V and semibold italic Y, V:} use the model's metric candidate, the middle of the letter's width along the slant, and drop the curated anchors (sections 2 to 5). Anchor X:
\end{enumerate}
@MOVES@
\begin{enumerate}\setcounter{enumi}{2}\itemsep0pt
\item \textbf{Italic's capital circumflex, breve, inverted breve and caron:} on their own axis, as in the other three styles (section 6). They stand right of it now, by @AXIS@.
\end{enumerate}
\textbf{Why}
\begin{itemize}\itemsep0pt
\item \textbf{U, Y, V:} the metric candidate puts marks within @WITHIN@ of the middle between the stems or arms in both italic styles. Regular and semibold Y and V have them within 4 of it already, so all four styles agree. The case is strongest for semibold italic Y, whose marks are 24 left, further than any comparison font usually has them (the medians in brackets). For V, and for italic Y, the present places are at the left edge of the comparison fonts' range or near it, and the proposal is nearer its right side: there the reason is one rule for every style.
\item \textbf{Y and V now:} the anchors stand on the bisector of the arms (italic Y: near it), carried up to the height of the anchor. The arms do not lean evenly, so up there the bisector is left of the letter's middle. V was not asked about; it was set by the same rule as Y.
\item \textbf{Circumflex, breve, inverted breve, caron:} their anchors were fitted on 2026-11-07 to the designer's accents, with the letter anchors of that time. They break the mark-axis rule: a circumflex and a diaeresis on one letter do not stand over the same point.
\item \textbf{a:} the least certain. The designer has the accents about 40 left of the middle of the whole letter in both italic styles, so staying (356) would be continuity. But most comparison fonts have them further right over the bowl, and semibold italic's anchor is the metric candidate already.
\end{itemize}
\textbf{The precomposed letters would follow}, so that they match the composed ones; the rows ``Proposed'' show where their accents would go. How far each would move (minus is left):\par\medskip
@FOLLOW@
\par\medskip
\textcolor{red}{Red line:} the part of the letter named in each section, along the slant. \textbf{Numbers:} the middle of the mark from the line, per 1000; minus is left. In semibold italic they are where the mark lands, so the shift K does not appear.
"""


def _follow_table(moves):
    out = []
    for style in (IT, SI):
        now = Style(style)
        for base, (_, letters) in LETTERS.items():
            old, new = moves[style].get(base, (0, 0))
            cells = []
            for char in letters:
                if style == SI and char in DOUBLES:
                    continue
                try:
                    was, will = moves[style].get(unicodedata.normalize("NFD", char)[1], (0, 0)) if base != "a" else (0, 0)
                    cells.append(rf"{char}\,{_number(round(accent_dx(now, char, 'above')) + new - old - (will - was))}")
                except ValueError:
                    continue
            out.append(rf"{STYLE_LABEL[style]} {base} & " + r"\quad ".join(cells) + r"\\")
    return "\n".join([r"\begin{tabular}{@{}ll@{}}\toprule", *out, r"\bottomrule\end{tabular}"])


def write_sheet():
    moves = {style: build_font(style) for style in MOVES}
    now = Style(SI)
    doubles = ", ".join(rf"{c} {_number(round(accent_dx(now, c, 'above')))}" for c in DOUBLES)
    table = [r"\begin{tabular}{lcccc}\toprule & a & U & Y & V\\\midrule"]
    for style in MOVES:
        table.append(f"{STYLE_LABEL[style]} & " + " & ".join(
            r"{} $\to$ \textbf{{{}}}".format(*moves[style][b]) if b in moves[style] else "unchanged" for b in "aUYV") + r"\\")
    off = {(s, b): round(_composed(_font(s, "moved"), b, DIAERESIS) - reference(_font(s, "moved"), b)) for s in MOVES for b in "UYV"}
    print("moves", moves, "\ndiaeresis from the middle", off)
    print("romans", {(s, b): round(_composed(_font(s, "now"), b, DIAERESIS) - reference(_font(s, "now"), b)) for s in ("regular", "semibold") for b in "UYV"})
    head = _head().replace("run_cap_anchors_sheet", "run_italic_above_sheet").replace(
        r"\begin{document}", r"\newfontfamily\Moved{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold-patch.otf, "
        r"ItalicFont=LibertinusSerif-Italic-italicabove.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-italicabove.otf]" + "\n" + r"\begin{document}")
    body = [head, INTRO.replace("@DOUBLES@", doubles).replace("@MOVES@", "\n".join([*table, r"\bottomrule\end{tabular}"]))
            .replace("@AXIS@", ", ".join(str(moves[IT][m][1] - moves[IT][m][0]) for m in ON_AXIS)).replace("@WITHIN@", str(max(map(abs, off.values())))).replace("@FOLLOW@", _follow_table(moves))]
    pairs = [tuple(unicodedata.normalize("NFD", c)) for c in DOUBLES]
    body.append(r"\newpage\subsection*{1. The precomposed double accents, semibold italic}" + "\n"
                r"Proposed: as composed from the letter and the mark, in the patch already. Red line: the middle of the letter's ink.\par\medskip" + "\n"
                + _rows(pairs, (SI,), ((r"\textbf{Proposed}", "now"), ("Precomposed now", "pre")), 92)
                + "\n\\par\\bigskip The other styles, for comparison: composed and precomposed as in the patch.\\par\\medskip\n"
                + _rows(pairs, (IT,), (("Composed", "now"), ("Precomposed", "pre")), 62))
    rows = ((r"\textbf{Proposed}", "moved"), ("Now", "now"), ("Precomposed now", "pre"))
    for number, (base, (what, _)) in enumerate(LETTERS.items(), 2):
        marks = (TILDE, CIRCUMFLEX, DIAERESIS, MACRON, ACUTE) if base == "V" else (CIRCUMFLEX, DIAERESIS, MACRON, ACUTE, GRAVE)
        note = rf"Red line: {what}." + ("" if base in MOVES[SI] else " Semibold italic's anchor does not change.")
        body.append(rf"\newpage\subsection*{{{number}. {base} above}}" + f"\n{note}\\par\\medskip\n" + _rows([(base, mark) for mark in marks], (IT, SI), rows, 60))
        styles = (IT, SI) if base == "a" else STYLES
        body.append(rf"\newpage\subsection*{{{number}. {base} above, the comparison fonts}}" + "\n"
                    + rf"Red line: {what}. In brackets: the median over the font's own letters with a symmetric accent.\par\medskip" + "\n"
                    + _comparisons(base, styles, TILDE if base == "V" else CIRCUMFLEX) + "\n")
    body.append(r"\newpage\subsection*{6. Italic's capital circumflex, breve, inverted breve and caron}" + "\n"
                r"Red line: the letter's anchor, which does not change here. These marks are used on every capital and on letters with an ascender.\par\medskip" + "\n"
                + _rows(ON_AXIS_PAIRS[:7], (IT,), rows, 66, True) + "\n\n\\bigskip\n" + _rows(ON_AXIS_PAIRS[7:], (IT,), rows, 66, True) + "\n")
    _write(TEX_PATH, body)


# ------------------------------------------------------------
# The second sheet: a and N
# ------------------------------------------------------------
A_TEX_PATH = TEX_DIR / "italic_a_test_sheet.tex"


def centroid(m, base):
    """X of the rounded letter rule (closed letters), sheared to the baseline: the centroid of the ink in o's band."""
    def path(char):
        out = SkPath()
        m.glyphset[m.cmap[ord(char)]].draw(TransformPen(out.getPen(glyphSet=m.glyphset), (1, 0, -m.slope, 1, 0, 0)))
        return out
    _, low, _, high = path("o").bounds
    pen = StatisticsPen()
    simplify(op(path(base), _rect(-9999, 9999, low, high), PathOp.INTERSECTION)).draw(pen)
    return pen.meanX


def stems_middle(m, base="N"):
    """The middle between N's outer stems, halfway up."""
    top = max(b[3] for b in m._boxes("H"))
    spans = intervals(glyph_segments(m.glyphset, m.cmap[ord(base)]), m.slope, top / 2)
    return (sum(spans[0]) + sum(spans[-1])) / 4


def _a_font(style):
    font = TTFont(patched(style))
    moves = {"a": (_anchor(font, style, "a")[0], round(centroid(_font(style, "now"), "a") + 645 * SLOPE[style] - SHIFT_K[style]))}
    if style == IT:
        width = font["hmtx"][font.getBestCmap()[ord("N")]][0]
        moves["N"] = _anchor(font, style, "N")[0], round(width / 2 + 850 * SLOPE[style])
    for base, (_, x) in moves.items():
        _anchor(font, style, base, x)
    save_renamed(font, f"fonts/LibertinusSerif-{FILES[style]}-italica.otf")
    return moves


def _a_cell(style, m, tex, base, mark, size, composed, line):
    if composed:
        x, shift, text = _composed(m, base, mark), 0, rf"{base}\cgj {mark}"
    elif base == "ɑ":   # no precomposed letter; as typed
        found = m.composed(base, mark) if ord(base) in m.cmap else None
        if found is None:
            return " & "
        x, shift, text = found[0] / m.scale + m.middle(base), 0, base + mark
    else:
        found = _drawn(m, base, mark)
        if not found:
            return " & "
        x, shift, text = *found, unicodedata.normalize("NFC", base + mark)
    return _cell(m, base, line(m, base) + shift, x, size, tex + STYLE_TEX[style], text)


def _a_table(rows, styles, size, line):
    """rows: (label, font of a style, family, composed, pairs)."""
    count = max(len(row[4]) for row in rows)
    out = [r"\begin{tabular}{@{}l" + (r"@{\hspace{14pt}}l@{\hspace{3pt}}r" * count + r"@{\hspace{20pt}}") * len(styles) + r"@{}}\toprule & "
           + " & ".join(rf"\multicolumn{{{2 * count}}}{{l}}{{{STYLE_LABEL[s]}}}" for s in styles) + r"\\\midrule"]
    for label, font, tex, composed, pairs in rows:
        cells = [_a_cell(s, font(s), tex, *pair, size, composed, line) if pair else " & " for s in styles for pair in [*pairs, *[None] * (count - len(pairs))]]
        out.append(rf"\rule{{0pt}}{{{size * 1.12:.0f}pt}}{label} & " + " & ".join(cells) + r"\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _outlines(names, scale=.2):
    """Letters of the released fonts, large, with their on-curve points."""
    out = []
    for label, path, char in names:
        font = TTFont(f"fonts/{path}")
        glyphset, k = font.getGlyphSet(), scale * 1000 / font["head"].unitsPerEm
        pen = RecordingPen()
        glyphset[font.getBestCmap()[ord(char)]].draw(pen)
        path_, dots, here = [], [], None
        at = lambda p: f"({p[0] * k:.2f}pt,{p[1] * k:.2f}pt)"
        for name, args in pen.value:
            if name == "moveTo":
                path_.append(at(args[0]))
            elif name == "lineTo":
                path_.append("-- " + at(args[0]))
            elif name == "curveTo":
                path_.append(f".. controls {at(args[0])} and {at(args[1])} .. {at(args[2])}")
            elif name == "closePath":
                path_.append("-- cycle")
            if args:
                dots.append(rf"\fill[red] {at(args[-1])} circle[radius=1.1pt];")
        out.append(rf"\shortstack{{\begin{{tikzpicture}}\filldraw[fill=black!20,draw=black,line width=.3pt,even odd rule] {' '.join(path_)};{''.join(dots)}\end{{tikzpicture}}\\[4pt]\small {label}}}")
    return r"\hspace{14pt}".join(out)


A_INTRO = r"""\section*{Above marks on italic a, and on italic N (proposal, 2026-12-29)}
\textbf{Recommended}
\begin{enumerate}\itemsep0pt
\item \textbf{a in both italic styles: the rounded letter rule}, which already sets ɑ, d and q. Anchor X @A@.
\item \textbf{N in italic: the metric candidate}, as U, Y and V. Anchor X @N@. The other styles do not change.
\end{enumerate}
\begin{itemize}\itemsep0pt
\item The rule was made for the letters drawn from o's bowl, and a was left out of it. Italic a has one storey, a bowl and a stem, like ɑ and q. (Regular and semibold a have two storeys; the rule is not for them.)
\item The rule puts marks at the centre of the letter's ink between the baseline and the x-height. The stem is part of that ink, so the marks stand right of the middle of the bowl's opening, by about 25.
\item The comparison fonts stand on both sides of the rule, and most treat a and ɑ alike. The designer's accents on a are about 30 left of it, in the middle of the opening.
\item The accents of the precomposed letters on a would follow, except á à ȁ, whose place depends on the ordinary acute and grave, still to be reviewed.
\end{itemize}
\textcolor{red}{Red line:} for a ɑ q the rounded letter rule; for N the middle between the two stems; along the slant. \textbf{Numbers:} the middle of the mark from the line, per 1000; minus is left. Brill is not drawn.
"""


def write_a_sheet():
    moves = {style: _a_font(style) for style in (IT, SI)}
    print(moves)
    arrow = lambda pair: r"{} $\to$ \textbf{{{}}}".format(*pair)
    ours = lambda style: _read(patched(style), SLOPE[style])
    test = lambda style: _read(f"fonts/LibertinusSerif-{FILES[style]}-italica.otf", SLOPE[style])
    other = lambda name: lambda style: _read(f"fonts/{_comparison_paths(name)[STYLES.index(style)]}")
    marks = (CIRCUMFLEX, DIAERESIS, MACRON, TILDE)
    head = _head().replace("run_cap_anchors_sheet", "run_italic_a_sheet").replace(
        r"\begin{document}", r"\newfontfamily\Moved{LibertinusSerif-Regular-patch.otf}[Path=../fonts/, "
        r"ItalicFont=LibertinusSerif-Italic-italica.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic-italica.otf]" + "\n" + r"\begin{document}")
    pairs = [("a", mark) for mark in marks]
    main = [(r"\textbf{a, proposed}", test, r"\Moved", True, pairs), ("a, now", ours, r"\Patch", True, pairs),
            ("a, precomposed now", ours, r"\Patch", False, pairs), ("ɑ, in the patch", ours, r"\Patch", True, [("ɑ", mark) for mark in marks]),
            ("q, in the patch", ours, r"\Patch", True, [("q", mark) for mark in marks])]
    fonts = [(r"Libertinus, \textbf{proposed}", test, r"\Moved", True, [("a", CIRCUMFLEX), ("ɑ", CIRCUMFLEX)]),
             ("Libertinus, now", ours, r"\Patch", True, [("a", CIRCUMFLEX), ("ɑ", CIRCUMFLEX)])]
    fonts += [(name, other(name), family, False, [("a", CIRCUMFLEX), ("ɑ", CIRCUMFLEX)]) for name, family in COMPARISON]
    brill = []
    for style in (IT, SI):
        m = other("Brill")(style)
        brill.append(f"{STYLE_LABEL[style].lower()} " + _number(round((_drawn(m, "a", CIRCUMFLEX)[0] - centroid(m, "a")) * m.scale)))
    n_pairs = [("N", mark) for mark in ("\u030c", TILDE, "\u0307", CIRCUMFLEX)]
    n_rows = [(r"\textbf{Proposed}", test, r"\Moved", True, n_pairs), ("Now", ours, r"\Patch", True, n_pairs), ("Precomposed now", ours, r"\Patch", False, n_pairs)]
    n_fonts = [(name, other(name), family, False, n_pairs[:3]) for name, family in COMPARISON]
    body = [head, A_INTRO.replace("@A@", "italic " + arrow(moves[IT]["a"]) + ", semibold italic " + arrow(moves[SI]["a"])).replace("@N@", arrow(moves[IT]["N"])),
            r"\newpage\subsection*{1. a, beside ɑ and q}" + "\n" + _a_table(main, (IT, SI), 58, centroid),
            r"\newpage\subsection*{2. a and ɑ in the comparison fonts}" + "\nBrill, â: " + ", ".join(brill) + ".\\par\\medskip\n" + _a_table(fonts, (IT, SI), 50, centroid),
            r"\newpage\subsection*{3. The outline of italic a}" + "\n" + r"The released fonts, unhinted; red: the points on the curve. In italic a the bowl runs into the top of the stem, which is flat; "
            r"Pagella's a does the same. In the others the bowl meets the stem lower, with a notch.\par\bigskip" + "\n"
            + _outlines([("Italic a", "LibertinusSerif-Italic.otf", "a"), ("Pagella a", "texgyrepagella-italic.otf", "a"), ("Italic ɑ", "LibertinusSerif-Italic.otf", "ɑ"),
                         ("Semibold italic a", "LibertinusSerif-SemiboldItalic.otf", "a"), ("Italic q", "LibertinusSerif-Italic.otf", "q")]),
            r"\newpage\subsection*{4. N, italic}" + "\n" + _a_table(n_rows, (IT, SI), 54, stems_middle) + "\n\\par\\bigskip\n" + _a_table(n_fonts, (IT, SI), 34, stems_middle) + "\n"]
    _write(A_TEX_PATH, body)
