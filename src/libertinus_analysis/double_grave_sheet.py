# double_grave_sheet.py
"""
Approved 2026-12-29 and in the patch; a record. Run again, or its PDF built again, it would compare the patch with itself.

Test sheet: the ordinary double grave U+030F, and the double acute U+030B with it (the forms on letters
of x-height), with their feet evenly on either side of the letter's anchor in every style, as the capital forms have since the
same day (cap_accent_offset_sheet.py). The middle of the whole ink is then OFFSET from the anchor.

The question was only semibold italic's double grave, 10 left of the anchor against 26 to 28 in the other styles. SMALLER, the
other possible answer, gives it their distance and changes nothing else.

Measure: the middle of the accent's ink, and of its feet (FEET of the way up), from the line through the letter's anchor, across
the slant, per 1000; minus is left; in semibold italic the line includes the shift K. In the comparison fonts the line is where
the letter's symmetric accents stand (median). Brill is measured in memory and never drawn.

fonts/*-doublegrave.otf (proposed) and fonts/*-doublegrave27.otf (SMALLER), test fonts: the patch with the mark-to-base anchors
moved. The precomposed letters, and the mark-to-mark and stacking anchors, are not rebuilt.
"""

import statistics
import unicodedata
from functools import cache

from fontTools.ttLib import TTFont

from .accent_shift_sheet import _number
from .cap_accent_offset_sheet import FEET, _drawn_place, _feet, _joined, _lined, _read
from .cap_anchors_sheet import CGJ, COMPARISON, STYLES, _comparison_paths, _head, _parallel, _write
from .config import TEX_DIR
from .flat_stacks_sheet import FILES
from .font_context import FONTS
from .font_naming import save_renamed
from .font_patching_accents import accent_dx
from .font_patching_addmarks import _mark_anchor, _set_mark_anchor
from .font_patching_capmarks import ABOVE, SHIFT_K
from .italic_above_sheet import _anchor
from .kerning_sheet import patched
from .precomposed_redraw_report import SLOPE, STYLE_LABEL, STYLE_TEX, Style

GRAVE, ACUTE = 0x030F, 0x030B
OFFSET = {GRAVE: -47, ACUTE: 47}
SMALLER = {"semibold_italic": -27}   # the double grave only
NAMES = {GRAVE: "Double grave", ACUTE: "Double acute"}
PRECOMPOSED = {GRAVE: "aeoru", ACUTE: "ou"}
COMPOSED = {GRAVE: "ıɪəɛɔʊʉmnŋvwyz", ACUTE: "aeıəɛɔʊʉmnŋrwy"}   # ı is what i becomes under an accent
FOLLOW = {GRAVE: "ȁȅȉȍȑȕ", ACUTE: "őű"}
SYMMETRIC = "\u0302\u0304\u0306\u0308\u030c"
TEX_PATH = TEX_DIR / "double_grave_test_sheet.tex"
PROPOSED, SMALL, NOW, PRE = ((r"\textbf{Proposed}", "doublegrave", r"\Feet"), ("As other styles", "doublegrave27", r"\Small"),
                             ("Now", "now", r"\Patch"), ("Precomposed now", "pre", r"\Patch"))


def _path(style, kind):
    return patched(style) if kind in ("now", "pre") else f"fonts/LibertinusSerif-{FILES[style]}-{kind}.otf"


@cache
def _axis(style, base):
    """Where the line through the letter's above anchor meets the baseline, from the patch."""
    x, y = _anchor(TTFont(patched(style)), style, base)
    return x - y * SLOPE[style] + SHIFT_K[style]


def _composed_place(style, kind, base, mark):
    """(middle of the ink, middle of the feet, height of the feet) of the composed accent, in the letter's coordinates."""
    m = _read(_path(style, kind), SLOPE[style])
    centre, height = m.composed(base, chr(mark), CGJ)
    centre += m.middle(base)
    bounds = _joined(m._boxes(chr(mark)))   # across the slant, in the mark's own coordinates
    x, y = _feet(m, m.cmap[mark], bounds)
    return centre, centre + x - (bounds[0] + bounds[2]) / 2, height + y - (bounds[1] + bounds[3]) / 2


def distance(style, kind, mark, base="o"):
    """(ink, feet) of the composed accent from the anchor."""
    return tuple(round(x - _axis(style, base)) for x in _composed_place(style, kind, base, mark)[:2])


def _build(style):
    """Write the style's test fonts; {(style, mark): (X now, X proposed)}."""
    moves, lookup = {}, FONTS[style + "_patch"]["lookup_index"]
    for kind, offsets in (("doublegrave", OFFSET), ("doublegrave27", {GRAVE: SMALLER[style]} if style in SMALLER else {})):
        font = TTFont(patched(style))
        for mark, offset in offsets.items():
            name = font.getBestCmap()[mark]
            x, y = _mark_anchor(font, lookup, name)[1]
            # the accent lands right of the anchor by as much as its own anchor moves left
            new = x + distance(style, "now", mark)[0] - offset
            _set_mark_anchor(font, lookup, name, ABOVE, (new, y))
            if kind == "doublegrave":
                moves[style, mark] = x, new
        save_renamed(font, _path(style, kind))
    return moves


# ------------------------------------------------------------
# The sheet
# ------------------------------------------------------------
def _table(mark, styles, bases, size, rows, gap=16):
    out = [r"\begin{tabular}{@{}ll" + rf"@{{\hspace{{{gap}pt}}}}l@{{\hspace{{3pt}}}}r" * len(bases) + "@{}}"]
    for style in styles:
        for label, kind, family in rows:
            if kind == "doublegrave27" and (mark != GRAVE or style not in SMALLER):
                continue
            m, cells = _read(_path(style, kind), SLOPE[style]), []
            for base in bases:
                line, text = _axis(style, base), rf"{base}\cgj {chr(mark)}"
                if kind == "pre":
                    place = _drawn_place(m, base, mark)
                    line, text = line + place[3], unicodedata.normalize("NFC", base + chr(mark))
                else:
                    place = _composed_place(style, kind, base, mark)
                cells.append(_lined(m, base, line, place, size, family + STYLE_TEX[style], text))
            out.append(rf"\rule{{0pt}}{{{size * 1.02:.0f}pt}}{STYLE_LABEL[style] if kind == 'doublegrave' else ''} & {label} & "
                       + " & ".join(cells) + r"\\")
        out[-1] += "[6pt]"
    return "\n".join([*out, r"\end{tabular}"])


def _symmetric_line(m, base):
    """Where the font's own symmetric accents stand on the letter."""
    places = [p for mark in SYMMETRIC if (p := _drawn_place(m, base, ord(mark)))]
    return statistics.median(p[0] - p[3] for p in places)


def _comparisons(mark, bases="ou", size=38):
    out = [r"\begin{tabular}{@{}l" + r"@{\hspace{14pt}}l@{\hspace{3pt}}r" * (4 * len(bases)) + r"@{}}\toprule & "
           + " & ".join(rf"\multicolumn{{{2 * len(bases)}}}{{l}}{{{STYLE_LABEL[s]}}}" for s in STYLES) + r"\\\midrule"]
    strut = rf"\rule{{0pt}}{{{size * 1.08:.0f}pt}}"
    for label, kind, family in (PROPOSED, NOW):
        cells = [_lined(_read(_path(s, kind), SLOPE[s]), b, _axis(s, b), _composed_place(s, kind, b, mark), size, family + STYLE_TEX[s],
                        rf"{b}\cgj {chr(mark)}") for s in STYLES for b in bases]
        out.append(f"{strut}{label} & " + " & ".join(cells) + r"\\")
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
                line = _symmetric_line(m, base)
                if family:
                    cells.append(_lined(m, base, line + place[3], place, size, family + STYLE_TEX[style], unicodedata.normalize("NFC", base + chr(mark))))
                else:
                    ink, feet = (_number(round((x - place[3] - line) * m.scale)) for x in place[:2])
                    cells.append(rf" & {{\small \shortstack[r]{{{ink}\\\textcolor{{blue}}{{{feet}}}}}}}")
        has = any("fontsize" in c for c in cells)
        out.append(f"{strut if has else ''}{name} & " + " & ".join(cells) + r"\\" + ("" if has else "[2pt]"))
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


def _follow(mark):
    """How far each precomposed letter's accent would move to agree with the proposal."""
    out = [r"\begin{tabular}{l" + "r" * len(FOLLOW[mark]) + r"}\toprule & " + " & ".join(rf"{{\Patch {c}}}" for c in FOLLOW[mark]) + r"\\\midrule"]
    for style in STYLES:
        shapes, moved = Style(style), OFFSET[mark] - distance(style, "now", mark)[0]
        out.append(f"{STYLE_LABEL[style]} & " + " & ".join(_number(round(accent_dx(shapes, c, "above") + moved)) for c in FOLLOW[mark]) + r"\\")
    return "\n".join([*out, r"\bottomrule\end{tabular}"])


INTRO = r"""\section*{Double grave on x-height letters, and the double acute with it (proposal, 2026-12-29)}
\textbf{Recommended:} the feet of the double grave stand evenly on either side of the letter's anchor in all four styles, the rule approved for the capital forms. The double acute already nearly does; the same rule would make it exact. Middle of the whole ink from the anchor, now $\to$ proposed, and in \textcolor{blue}{blue} the middle of the feet now (proposed: 0); minus is left, per 1000:\par\medskip
@MOVES@
\par\medskip
\begin{itemize}\itemsep0pt
\item \textbf{The question was semibold italic's double grave,} which stands about 17 right of where the other styles have it. But in those its feet are also right of the anchor, by 20 or 21.
\item \textbf{The smaller answer:} give semibold italic the distance of the other styles ($-27$) and change nothing else. It is drawn as ``As other styles'' in section 1. The styles then agree, but the feet stay about 20 right of the anchor in all of them.
\item \textbf{Why the feet rule:} it is the rule of the capital forms, so \mbox{{\Patch Ȍ}} and \mbox{{\Patch ȍ}} would have the accent in the same place, and most of the comparison fonts are near it (section 3).
\item \textbf{Continuity:} in regular \mbox{{\Patch ȅ ȍ ȕ}} and semibold \mbox{{\Patch ȅ ȕ}} the designer's own accents already stand within 3 of the rule (table below). The designer's other letters differ one by one.
\item \textbf{What is affected:} the ordinary forms of the two marks, on letters of x-height and on i, j and t. The forms on capitals and ascenders stay, and so do the outlines and the letters' anchors.
\item \textbf{The precomposed letters} would follow. How far their accents would move (minus is left):
\end{itemize}
@FOLLOW@
\par\medskip
\textcolor{red}{Red line:} the letter's anchor, along the slant (in semibold italic with the shift K); in the comparison fonts, where the letter's symmetric accents stand. \textcolor{blue}{Blue dot:} the middle of the feet, 15\% of the way up. The strokes lean more than the line, so it may cut one of them higher up. \textbf{Numbers:} black, the middle of the ink from the line; blue, the middle of the feet. The test fonts move only composed accents, not the precomposed letters or second marks in a stack.
"""


def write_sheet():
    moves = _parallel(_build)
    table = [r"\begin{tabular}{l" + "c" * 4 + r"}\toprule & " + " & ".join(STYLE_LABEL[s] for s in STYLES) + r"\\\midrule"]
    for mark, name in NAMES.items():
        cells = []
        for style in STYLES:
            (ink, feet), new = distance(style, "now", mark), distance(style, "doublegrave", mark)
            assert abs(new[0] - OFFSET[mark]) <= 1 and abs(new[1]) <= 3, (style, mark, new)
            cells.append(rf"{_number(ink)} $\to$ \textbf{{{_number(OFFSET[mark])}}} \textcolor{{blue}}{{({_number(feet)})}}")
        table.append(f"{name} & " + " & ".join(cells) + r"\\")
    print({k: v for k, v in moves.items()})
    families = _head((r"\Feet", "doublegrave"), (r"\Small", "doublegrave27")).replace("run_cap_anchors_sheet", "run_double_grave_sheet")
    follow = r"\hspace*{2em}" + _follow(GRAVE) + r"\hspace{30pt}" + _follow(ACUTE)
    body = [families, INTRO.replace("@MOVES@", "\n".join([*table, r"\bottomrule\end{tabular}"])).replace("@FOLLOW@", follow)]
    for number, (mark, first) in enumerate(((GRAVE, 1), (ACUTE, 4))):
        rows = (PROPOSED, SMALL, NOW, PRE)
        for pair in (("semibold_italic", "italic"), ("semibold", "regular")):
            body.append(rf"\newpage\subsection*{{{first}. {NAMES[mark]}: {STYLE_LABEL[pair[0]]}, {STYLE_LABEL[pair[1]]}}}" + "\n"
                        + _table(mark, pair, PRECOMPOSED[mark], 54, rows) + "\n")
        body.append(rf"\newpage\subsection*{{{first + 1}. {NAMES[mark]}: composed letters, all styles}}" + "\n"
                    + "ı stands for i, which loses its dot under an accent.\\par\\medskip\n" + _table(mark, STYLES, COMPOSED[mark], 34, (PROPOSED, NOW), 7) + "\n")
        body.append(rf"\newpage\subsection*{{{first + 2}. {NAMES[mark]}: the comparison fonts}}" + "\n"
                    + "Measured from where each font's symmetric accents stand on the letter; ours, from the anchor, where they stand too. Brill in numbers only.\\par\\medskip\n"
                    + _comparisons(mark) + "\n")
    _write(TEX_PATH, body)
