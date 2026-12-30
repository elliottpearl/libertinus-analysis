# cap_accent_offset_sheet.py
"""
Approved 2026-12-29 and in the patch (stage 4, font_patching_capmarks.py); the sheet is a record. Run again, or its PDF built
again, it would compare the patch with itself.

Test sheet: one sideways offset per asymmetric capital accent (grave.cap, acute.cap,
hungarumlaut.cap, uni030F.cap), the same in every style, measured from the letter's own above anchor.

Stage 4 measures these accents from the middle of the letter's advance lane, though many capitals now have their anchor
on a stem, an apex or a bowl, and takes one median per style; italic's four and semibold italic's acute are curated.
OFFSET of the two double accents is a rule: their feet stand evenly on either side of the anchor, as in most of the
comparison fonts (the strokes lean, so the middle of the whole ink is then about 40 to one side). Of the acute and the
grave it is the median over the designer's precomposed capitals of all four styles together, each accent measured from
the patched letter's anchor (measure()). The double accents were first proposed at that median too (36, -31).

Measure: the middle of the accent's ink from the line through the anchor, across the slant, per 1000; minus is left. In
semibold italic the line includes the shift K, so that 0 means the same in every style.

The feet are measured FEET of the way up the accent.

fonts/*-capoffset.otf, test fonts: the patch with the four mark-to-base anchors moved. The precomposed letters and the
mark-to-mark and stacking anchors that depend on them are not rebuilt. Brill is measured in memory and never drawn.
"""

import statistics
import unicodedata
from functools import cache

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from .accent_shift_sheet import _number
from .cap_anchors_sheet import CGJ, COMPARISON, STYLES, _comparison_paths, _head, _parallel, _write
from .config import TEX_DIR
from .feet_below_sheet import Feet
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_addmarks import _mark_anchor, _set_mark_anchor
from .font_patching_capmarks import ABOVE, CAP_MARKS, SHIFT_K, _contours, _find
from .font_patching_inherit import find_mark_to_base_subtables, get_anchor_from_baserec, get_base_record_for_glyph, glyph_segments, intervals
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX

OFFSET = {0x0301: 12, 0x0300: -31, 0x030B: 40, 0x030F: -40}
FEET = .15
CAPITALS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
# mark -> (name, letters drawn, size)
MARKS = {0x030B: ("Double acute", "OU", 62), 0x030F: ("Double grave", "AEIORU", 54),
         0x0301: ("Acute", "AEIOUSW", 48), 0x0300: ("Grave", "AEIOUWY", 48)}
COMPOSED = "MƐƆŊƏbdhlɬʃβ"   # drawn composed only; none but M has a precomposed letter with these marks, l only ĺ
TEX_PATH = TEX_DIR / "cap_accent_offset_test_sheet.tex"


def _path(style, kind):
    return {"now": patched(style), "orig": f"fonts/LibertinusSerif-{FILES[style]}.otf"}.get(
        kind, f"fonts/LibertinusSerif-{FILES[style]}-{kind}.otf")


@cache
def _read(path, slope=None):
    return Feet(path, slope)


@cache
def _axes(style):
    """{letter: where the line through its above anchor meets the baseline}, from the patch."""
    font = TTFont(patched(style))
    cmap, axes = font.getBestCmap(), {}
    for table in find_mark_to_base_subtables(font, FONTS[style + "_patch"]["lookup_index"]):
        for base in CAPITALS + COMPOSED:
            record, _ = get_base_record_for_glyph(table, cmap[ord(base)])
            found = record and get_anchor_from_baserec(record, ABOVE)
            if found:
                axes[base] = found[0] - found[1] * SLOPE[style] + SHIFT_K[style]
    return axes


def _feet(m, glyph, bounds):
    """(middle of the feet, their height) of the accent with these bounds in the glyph, across the slant."""
    y = bounds[1] + FEET * (bounds[3] - bounds[1])
    spans = intervals(glyph_segments(m.glyphset, glyph), m.slope, y)
    return (spans[0][0] + spans[-1][1]) / 2, y


def _joined(boxes):
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


def _composed_place(style, kind, base, mark):
    """(middle of the ink, middle of the feet, height of the feet) of the composed accent, in the letter's coordinates."""
    m = _read(_path(style, kind), SLOPE[style])
    centre, height = m.composed(base, chr(mark), CGJ)
    centre += m.middle(base)
    pen = BoundsPen(m.glyphset)
    m.glyphset[CAP_MARKS[mark]].draw(TransformPen(pen, (1, 0, -m.slope, 1, 0, 0)))
    x, y = _feet(m, CAP_MARKS[mark], pen.bounds)
    return centre, centre + x - (pen.bounds[0] + pen.bounds[2]) / 2, height + y - (pen.bounds[1] + pen.bounds[3]) / 2


def _drawn_place(m, base, mark):
    """The same for a precomposed letter, and how far the letter itself is shifted in it; None without the letter."""
    char = unicodedata.normalize("NFC", base + chr(mark))
    if len(char) > 1 or ord(char) not in m.cmap:
        return None
    plain = m._boxes(base)
    top = max(b[3] for b in plain) - 8 / m.scale
    boxes = m._boxes(char)
    accent = _joined([b for b in boxes if b[1] >= top])
    shift = min(b[0] for b in boxes if b[1] < top) - min(b[0] for b in plain)
    return (accent[0] + accent[2]) / 2, *_feet(m, m.cmap[ord(char)], accent), shift


def composed(style, kind, base, mark):
    """The composed accent's middle from the anchor."""
    return round(_composed_place(style, kind, base, mark)[0] - _axes(style)[base])


def drawn(style, base, mark):
    """The middle of the accent of the designer's precomposed letter from the anchor."""
    x, _, _, shift = _drawn_place(_read(_path(style, "orig"), SLOPE[style]), base, mark)
    return round(x - _axes(style)[base] - shift)


def measure():
    """{mark: {style: {capital: offset}}} of the designer's precomposed capitals that have the capital form of the accent."""
    out = {}
    for mark in OFFSET:
        for style in STYLES:
            m = _read(_path(style, "orig"), SLOPE[style])
            form, row = _contours(m.glyphset, CAP_MARKS[mark]), {}
            for base in CAPITALS:
                char = unicodedata.normalize("NFC", base + chr(mark))
                if len(char) == 1 and ord(char) in m.cmap and _find(form, _contours(m.glyphset, m.cmap[ord(char)])):
                    row[base] = drawn(style, base, mark)
            out.setdefault(mark, {})[style] = row
    return out


def _build(style):
    """Write the style's test font; {(style, mark): (X now, X proposed)}."""
    font, lookup, moves = TTFont(patched(style)), FONTS[style + "_patch"]["lookup_index"], {}
    for mark, offset in OFFSET.items():
        x, y = _mark_anchor(font, lookup, CAP_MARKS[mark])[1]
        # the accent lands right of the anchor by as much as its own anchor moves left
        moves[style, mark] = x, x + composed(style, "now", "O", mark) - offset
        _set_mark_anchor(font, lookup, CAP_MARKS[mark], ABOVE, (moves[style, mark][1], y))
    save_renamed(font, _path(style, "capoffset"))
    return moves


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
def _lined(m, base, line, place, size, tex, text):
    """The text with a red line above the letter, along the slant, and a blue dot at the middle of the accent's feet; then
    the distances of the accent's middle and (blue) of its feet from the line."""
    k = size * m.scale / 1000
    top = max(b[3] for b in m._boxes(base)) * k
    y0, y1 = top, top + size * .3
    _, feet, height = place[:3]
    return (rf"\mbox{{\rlap{{{{{tex}\fontsize{{{size}}}{{{size}}}\selectfont {text}}}}}\begin{{tikzpicture}}[overlay]"
            rf"\draw[red,line width=.35pt] ({line * k + y0 * m.slope:.2f}pt,{y0:.2f}pt) -- ({line * k + y1 * m.slope:.2f}pt,{y1:.2f}pt);"
            rf"\fill[blue] ({(feet + height * m.slope) * k:.2f}pt,{height * k:.2f}pt) circle[radius=.9pt];"
            rf"\end{{tikzpicture}}\phantom{{{tex}\fontsize{{{size}}}{{{size}}}\selectfont {base}}}}}"
            rf" & {{\small {_numbers(m, line, place)}}}")


def _numbers(m, line, place):
    ink, feet = (_number(round((x - line) * m.scale)) for x in place[:2])
    return rf"\shortstack[r]{{{ink}\\\textcolor{{blue}}{{{feet}}}}}"


ROWS = ((r"\textbf{Proposed}", "capoffset", r"\Offset"), ("Now", "now", r"\Patch"))


def _samples(mark, styles, bases=None, size=None, rows=(*ROWS, ("Designer", "orig", r"\Orig")), gap=14):
    bases, size = bases or MARKS[mark][1], size or MARKS[mark][2]
    out = [r"\begin{tabular}{@{}ll" + rf"@{{\hspace{{{gap}pt}}}}l@{{\hspace{{3pt}}}}r" * len(bases) + "@{}}"]
    for style in styles:
        for label, kind, family in rows:
            m, cells = _read(_path(style, kind), SLOPE[style]), []
            for base in bases:
                line, text = _axes(style)[base], rf"{base}\cgj {chr(mark)}"
                if kind == "orig":
                    place = _drawn_place(m, base, mark)
                    if place is None:
                        cells.append(" & ")
                        continue
                    line, text = line + place[3], unicodedata.normalize("NFC", base + chr(mark))
                else:
                    place = _composed_place(style, kind, base, mark)
                cells.append(_lined(m, base, line, place, size, family + STYLE_TEX[style], text))
            out.append(rf"\rule{{0pt}}{{{size * 1.06:.0f}pt}}{STYLE_LABEL[style] if kind == 'capoffset' else ''} & {label} & "
                       + " & ".join(cells) + r"\\")
        out[-1] += "[6pt]"
    return "\n".join([*out, r"\end{tabular}"])


def _ink_middle(m, base):
    box = _joined(m._boxes(base))
    return (box[0] + box[2]) / 2


def _comparisons(mark, bases="OU", size=38):
    """Our proposal and the patch, then the comparison fonts' precomposed letters, all from the middle of the letter's ink."""
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{14pt}}l@{\hspace{3pt}}r" * (4 * len(bases)) + r"@{}}\toprule & "
           + " & ".join(rf"\multicolumn{{{2 * len(bases)}}}{{l}}{{{STYLE_LABEL[s]}}}" for s in STYLES) + r"\\\midrule"]
    strut = rf"\rule{{0pt}}{{{size * 1.12:.0f}pt}}"
    for label, kind, family in ROWS:
        cells = []
        for style in STYLES:
            m = _read(_path(style, kind), SLOPE[style])
            cells += [_lined(m, base, _ink_middle(m, base), _composed_place(style, kind, base, mark), size, family + STYLE_TEX[style],
                             rf"{base}\cgj {chr(mark)}") for base in bases]
        out.append(f"{strut}{label.replace('Now', 'Patch now')} & " + " & ".join(cells) + r"\\")
    out.append(r"\midrule")
    for name, family in (("Brill", None), *COMPARISON):
        cells = []
        for style, path in zip(STYLES, _comparison_paths(name)):
            m = _read(f"fonts/{path}")
            for base in bases:
                place = _drawn_place(m, base, mark)
                if place is None:
                    cells.append(r" & {\small --}")
                    continue
                line = _ink_middle(m, base) + place[3]
                cells.append(_lined(m, base, line, place, size, family + STYLE_TEX[style], unicodedata.normalize("NFC", base + chr(mark)))
                             if family else rf" & {{\small {_numbers(m, line, place)}}}")
        has = any("fontsize" in c for c in cells)
        out.append(f"{strut if has else ''}{name} & " + " & ".join(cells) + r"\\" + ("" if has else "[2pt]"))
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


INTRO = r"""\section*{Capital acute, grave, double acute and double grave: one place in every style (proposal, 2026-12-29)}
\textbf{Recommended:} each accent stands at one distance from the letter's anchor, the same in all four styles. How far its middle is from the anchor, now $\to$ proposed (minus is left, per 1000):\par\medskip
@MOVES@
\par\medskip
\begin{itemize}\itemsep0pt
\item \textbf{What is affected:} the four combining accents, in the flat form they take over every capital (Latin, IPA, Greek, Cyrillic) and every letter with an ascender (b d h l ɬ ʃ β \dots). No outline of a mark changes, and no letter's anchor. Letters of x-height, i, j and t are not affected.
\item \textbf{What changes to the eye} is semibold italic's double acute and double grave (sections 1 and 2). There the feet of both are now more than 30 left of the anchor; in the other styles they are nearer to it. The other moves are 27 or less.
\item \textbf{Double acute and double grave: the feet stand evenly on either side of the anchor}, as in most of the comparison fonts. The strokes lean, so the middle of the whole ink is then 40 to one side. The designer's medians (table below) are close to it: 4 and 9 away. Split evenly by the line, the ink would have its feet 40 to the other side.
\item \textbf{Acute and grave:} they have one foot, which stands beside the line, and the stroke leans across it. Their distance is the median of the designer's own capitals, all four styles together, each measured from the letter's anchor.
\item \textbf{Why not stage 4's way:} it measures from the middle of the letter's width, and many anchors are now on a stem, an apex or a bowl. The double acute has only two letters per style (Ő Ű) to be measured on.
\item \textbf{An earlier decision this would replace:} on 2026-11-08 semibold italic's distances from regular were dropped, because the fit to its own precomposed capitals agreed better with them. With this proposal a composed double acute or double grave stands about 30 to 45 right of the designer's median for Ő Ű Ȁ Ȉ Ȍ Ȕ in that style, until those are moved too.
\end{itemize}
The designer's medians, style by style, and the number of letters (middle of the ink):\par\medskip
@MEDIANS@
\par\medskip
\textcolor{red}{Red line:} the letter's anchor, along the slant (in semibold italic with the shift K, so that 0 means the same in every style); on the comparison pages, the middle of the letter's ink. \textcolor{blue}{Blue dot:} the middle of the accent's feet, 15\% of the way up it. The strokes lean more than the line, so it may cut one of them higher up. \textbf{Numbers:} black, the middle of the accent's ink from the line; blue, the middle of its feet. \textbf{Designer:} the precomposed letters of the released fonts. The test fonts move only the composed accents; in the patch, the precomposed letters that already follow the anchors (such as Á Í Ṕ Ẃ, Ì Ẁ, Ȉ) would move by the same amounts.
"""


def write_sheet():
    moves, found = _parallel(_build), measure()
    head = r"\begin{tabular}{l" + "c" * 4 + r"@{\hspace{16pt}}c}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES)
    table, medians = [head + r" & anchor X, semibold italic\\\midrule"], [head + r" & \textbf{together}\\\midrule"]
    for mark, (name, *_) in MARKS.items():
        cells = []
        for style in STYLES:
            now, new = (composed(style, kind, "O", mark) for kind in ("now", "capoffset"))
            assert abs(new - OFFSET[mark]) <= 1, (style, mark, new)   # whole units
            new = OFFSET[mark]
            cells.append(_number(new) if abs(now - new) <= 1 else rf"{_number(now)} $\to$ \textbf{{{_number(new)}}}")
        table.append(f"{name} & " + " & ".join(cells) + r" & {} $\to$ {}\\".format(*moves["semibold_italic", mark]))
        rows = found[mark]
        pooled = [v for row in rows.values() for v in row.values()]
        print(name, "pooled", statistics.median(pooled), {s: x for (s, k), x in moves.items() if k == mark})
        medians.append(f"{name} & " + " & ".join(rf"{_number(round(statistics.median(rows[s].values())))} ({len(rows[s])})" for s in STYLES)
                       + rf" & \textbf{{{_number(round(statistics.median(pooled)))}}}\\")
    end = r"\bottomrule\end{tabular}"
    body = [_head((r"\Offset", "capoffset")).replace("run_cap_anchors_sheet", "run_cap_accent_offset_sheet").replace(
                r"\begin{document}", r"\newfontfamily\Orig{LibertinusSerif-Regular.otf}[Path=../fonts/, BoldFont=LibertinusSerif-Semibold.otf, "
                r"ItalicFont=LibertinusSerif-Italic.otf, BoldItalicFont=LibertinusSerif-SemiboldItalic.otf]" + "\n" + r"\begin{document}"),
            INTRO.replace("@MOVES@", "\n".join([*table, end])).replace("@MEDIANS@", "\n".join([*medians, end]))]
    for number, (mark, (name, *_)) in enumerate(MARKS.items(), 1):
        for pair in (("semibold_italic", "italic"), ("semibold", "regular")):
            body.append(rf"\newpage\subsection*{{{number}. {name}: {STYLE_LABEL[pair[0]]}, {STYLE_LABEL[pair[1]]}}}" + "\n" + _samples(mark, pair) + "\n")
        body.append(rf"\newpage\subsection*{{{number}. {name}: composed letters, all styles}}" + "\n" + _samples(mark, STYLES, COMPOSED, 38, ROWS, 9) + "\n")
        body.append(rf"\newpage\subsection*{{{number}. {name}: the comparison fonts}}" + "\n"
                    + "Every row, ours too, is measured from the middle of the letter's ink, along the font's own slant; our anchor can be a little off that middle, so these numbers can differ from those on the pages before. Black: the middle of the accent; blue: the middle of its feet. Brill in numbers only.\\par\\medskip\n" + _comparisons(mark) + "\n")
    _write(TEX_PATH, body)
